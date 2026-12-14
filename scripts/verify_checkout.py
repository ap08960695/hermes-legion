#!/usr/bin/env python3
"""Read-only compatibility check. Never import Hermes or initialize a user home."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys


def git(root, *args):
    result = subprocess.run(
        ["git", "--no-pager", "--no-optional-locks", "-c", "core.fsmonitor=false",
         "-C", str(root), *args],
        capture_output=True, check=True, text=True,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0",
             "GIT_TERMINAL_PROMPT": "0"},
    )
    return result.stdout.strip()


def stacked_rows(manifests, phase):
    """One row per path for a layer stack applied in order: a path's base image comes
    from the first layer that lists it, its installed image from the last one."""
    base, installed = {}, {}
    for manifest in manifests:
        seen = set()
        for row in manifest["files"]:
            path = row["path"]
            if path in seen:
                raise ValueError("duplicate manifest target")
            seen.add(path)
            if path in installed and installed[path] != row["before_sha256"]:
                raise ValueError("patch layers do not match at their boundary")
            base.setdefault(path, row["before_sha256"])
            installed[path] = row["after_sha256"]
    return base if phase == "base" else installed


MAIN_TS = "apps/desktop/electron/main.ts"
# main.ts wiring that only the overlay layer adds: stable-full ships these modules but
# does not call them, so stable-full alone is not a working Desktop (audit V36).
OVERLAY_WIRING = ("recentUserInput:", "{ scheme: PREVIEW_PROTOCOL",
                  "protocol.handle(PREVIEW_PROTOCOL")


def require_overlay(root, manifests, phase):
    """stable-full ships only together with stable-overlay (docs/stable-overlay.md)."""
    layers = [str(item.get("patch_file", "")) for item in manifests]
    if not any("patches/stable-full/" in name for name in layers):
        return
    if not any("patches/stable-overlay/" in name for name in layers):
        raise ValueError("stable-full ships only with stable-overlay")
    if phase == "installed":
        text = (root / MAIN_TS).read_text(encoding="utf-8")
        if any(marker not in text for marker in OVERLAY_WIRING):
            raise ValueError("overlay wiring missing from main.ts")


def verify(root, manifest, phase):
    """``manifest``: one patch manifest, or a list of layer manifests applied in order."""
    manifests = manifest if isinstance(manifest, list) else [manifest]
    if not manifests:
        raise ValueError("no manifest")
    root = root.resolve(strict=True)
    if Path(git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("target must be the checkout root")
    require_overlay(root, manifests, phase)
    head = git(root, "rev-parse", "HEAD")
    if any(head != item["upstream_commit"] for item in manifests):
        raise ValueError("unsupported upstream revision")
    expected = set()
    for name, want in stacked_rows(manifests, phase).items():
        rel = PurePosixPath(name)
        if rel.is_absolute() or ".." in rel.parts or not rel.parts or rel.parts[0] == ".git":
            raise ValueError("invalid manifest target")
        expected.add(name)
        path = root.joinpath(*rel.parts)
        if any(p.is_symlink() for p in [path, *path.parents] if p != root and root in p.parents):
            raise ValueError("symlink target refused")
        if want is None:
            if path.exists():
                raise ValueError("new target already exists")
        elif not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != want:
            raise ValueError("target content differs from manifest")
    changes = set(git(root, "diff", "--no-ext-diff", "--no-textconv", "--name-only", "HEAD").splitlines())
    untracked = set(git(root, "ls-files", "--others", "--exclude-standard").splitlines())
    if (phase == "base" and (changes or untracked)) or ((changes | untracked) - expected):
        raise ValueError("checkout contains unrelated changes")
    return len(expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--phase", required=True, choices=["base", "installed"])
    parser.add_argument("--manifest", type=Path, action="append",
                        help="patch manifest; repeat for a layer stack in apply order "
                             "(stable-full, then stable-overlay)")
    args = parser.parse_args()
    paths = args.manifest or [Path(__file__).resolve().parents[1] / "patches/manifest.json"]
    try:
        manifests = [json.loads(path.read_text()) for path in paths]
        count = verify(args.checkout, manifests if len(manifests) > 1 else manifests[0], args.phase)
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError):
        print("REFUSED: checkout, revision, manifest or source-state check failed", file=sys.stderr)
        return 1
    print(f"PASS: {args.phase} compatibility, {count} targets; no changes made")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
