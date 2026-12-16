#!/usr/bin/env python3
"""Read-only compatibility check. Never import Hermes or initialize a user home."""
import argparse
from bisect import bisect_left
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys

SHA256 = re.compile(r"[0-9a-f]{64}")


def git(root, *args):
    # A caller's repository settings can override even an explicit git -C.
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0",
               GIT_TERMINAL_PROMPT="0")
    for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"):
        env.pop(key, None)
    result = subprocess.run(
        ["git", "--no-pager", "--no-optional-locks", "-c", "core.fsmonitor=false",
         "-C", str(root), *args],
        capture_output=True, check=True, env=env,
    )
    # Keep Git path bytes intact, including whitespace and line breaks.
    return os.fsdecode(result.stdout).removesuffix("\n")


def changed_paths(root):
    # Porcelain v1 reports index and worktree changes separately in each XY
    # prefix, even when the working bytes match HEAD. Disable rename pairing
    # so every NUL-delimited record contains exactly one checkout path.
    records = git(root, "status", "--porcelain=v1", "-z", "--no-renames",
                  "--untracked-files=all", "--ignore-submodules=none")
    paths = set()
    for record in records.split("\0"):
        if not record:
            continue
        # An installed target may be staged, but matching working bytes
        # cannot resolve a conflict. Both-added and both-deleted lack a U.
        if record[:2] in {"DD", "AU", "UD", "UA", "DU", "AA", "UU"}:
            raise ValueError("checkout contains unmerged paths")
        paths.add(record[3:])
    return paths


def stacked_rows(manifests):
    """One row per path for a layer stack applied in order: a path's base image comes
    from the first layer that lists it, its installed image from the last one."""
    base, installed = {}, {}
    for manifest in manifests:
        rows = manifest.get("files")
        if not isinstance(rows, list):
            raise ValueError("invalid manifest target list")
        seen = set()
        for row in rows:
            path = row.get("path") if isinstance(row, dict) else None
            # Match verify_release before indexing layers. PurePosixPath
            # would silently collapse aliases such as "./file" and "file/".
            if (not isinstance(path, str) or "\0" in path or "\\" in path or ":" in path
                    or any(part.casefold() in ("", ".", "..", ".git") for part in path.split("/"))):
                raise ValueError("invalid manifest target")
            if path in seen:
                raise ValueError("duplicate manifest target")
            seen.add(path)
            # Only one endpoint is read from disk. Validate both images
            # before matching intermediate hashes, as verify_release does.
            before, after = row.get("before_sha256", ""), row.get("after_sha256", "")
            for digest in (before, after):
                if digest is not None and (not isinstance(digest, str) or not SHA256.fullmatch(digest)):
                    raise ValueError("invalid manifest target digest")
            if before is None and after is None:
                raise ValueError("target absent on both sides of a patch")
            if path in installed and installed[path] != before:
                raise ValueError("patch layers do not match at their boundary")
            base.setdefault(path, before)
            installed[path] = after
    # The offline doctor permits an empty overlay, but a stack that
    # checked no paths cannot establish checkout compatibility.
    if not base:
        raise ValueError("empty manifest target list")
    # Later layers can introduce paths that already exist upstream. Start
    # with all first inputs, then replay whole layers so a file can become
    # a directory in either row order, but never occupy both at once.
    check_tree_layout(base)
    if len(manifests) > 1:
        tree = base.copy()
        for manifest in manifests[:-1]:
            for row in manifest["files"]:
                tree[row["path"]] = row["after_sha256"]
            check_tree_layout(tree)
    check_tree_layout(installed)
    return base, installed


def check_tree_layout(tree):
    # As in verify_release, sort with a trailing slash so a sibling such
    # as pkg.py cannot separate pkg from pkg/icon.
    previous = None
    for name in sorted(path + "/" for path, digest in tree.items() if digest is not None):
        if previous is not None and name.startswith(previous):
            raise ValueError("target parent is both a file and directory")
        previous = name


def check_replaced_directory(path, prefix, present):
    """A directory replaced by a file must contain only planned children."""
    directories = {}
    # Search only this subtree, even when many directories change type.
    start = prefix + "/"
    for index in range(bisect_left(present, start), len(present)):
        name = present[index]
        if not name.startswith(start):
            break
        parent = path
        for part in PurePosixPath(name).relative_to(prefix).parts:
            if part == "..":
                raise ValueError("invalid manifest target")
            directories.setdefault(parent, set()).add(part)
            parent /= part
    if not directories:
        raise ValueError("new target already exists")
    # Parents precede children. Check names even for ignored files and empty
    # directories, which Git status omits. The main loop checks leaf hashes.
    for directory, children in directories.items():
        if not stat.S_ISDIR(directory.lstat().st_mode):
            raise ValueError("expected a directory in target subtree")
        if set(os.listdir(directory)) != children:
            raise ValueError("unexpected contents in target subtree")


def existing_target(root, rel, targets, present):
    """Inspect parents first, including files hidden from Git status."""
    path = root
    for depth, part in enumerate(rel.parts, 1):
        path /= part
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            return None
        if stat.S_ISLNK(mode):
            raise ValueError("symlink target refused")
        if depth == len(rel.parts):
            if stat.S_ISDIR(mode):
                name = rel.as_posix()
                # The file may exist only between layers. In that case
                # both endpoints can contain a directory at this path.
                if targets[name] is None:
                    check_replaced_directory(path, name, present)
                    return None
            if not stat.S_ISREG(mode):
                raise ValueError("target is not a regular file")
            return path
        if not stat.S_ISDIR(mode):
            # Layout validation proves the descendant is absent in this
            # phase. The main loop verifies the parent file separately.
            parent = path.relative_to(root).as_posix()
            if targets.get(parent) is not None:
                return None
            raise ValueError("target parent is not a directory")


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


def target_sha256(path):
    """Keep memory bounded even when a local target grew unexpectedly."""
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(64 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def verify(root, manifest, phase):
    """``manifest``: one patch manifest, or a list of layer manifests applied in order."""
    manifests = manifest if isinstance(manifest, list) else [manifest]
    if not manifests:
        raise ValueError("no manifest")
    root = root.resolve(strict=True)
    # Split only the final line so checkout names may contain newlines.
    toplevel, head = git(root, "rev-parse", "--show-toplevel", "HEAD").rsplit("\n", 1)
    if Path(toplevel).resolve() != root:
        raise ValueError("target must be the checkout root")
    require_overlay(root, manifests, phase)
    if any(head != item["upstream_commit"] for item in manifests):
        raise ValueError("unsupported upstream revision")
    base, installed = stacked_rows(manifests)
    targets = base if phase == "base" else installed
    present = sorted(name for name, digest in targets.items() if digest is not None)
    for name, want in targets.items():
        rel = PurePosixPath(name)
        path = existing_target(root, rel, targets, present)
        if want is None:
            if path is not None:
                raise ValueError("new target already exists")
        elif path is None or target_sha256(path) != want:
            raise ValueError("target content differs from manifest")
    changes = changed_paths(root)
    if (phase == "base" and changes) or (changes - targets.keys()):
        raise ValueError("checkout contains unrelated changes")
    return len(targets)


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
