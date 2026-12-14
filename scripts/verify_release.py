#!/usr/bin/env python3
"""Verify the exact release inventory and neutral Git metadata. Not a secret scanner."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys

MANIFEST = "RELEASE-MANIFEST.json"
DESKTOP_ASSET_PATCH = "patches/stable-full/desktop-assets.patch.gz"
STABLE_FULL_MANIFEST = "patches/stable-full/manifest.json"
MAX_ASSET_PATCH_BYTES = 8 * 1024 * 1024
MAX_STAGED_MANIFEST_BYTES = 1024 * 1024
MAX_STAGED_FILE_BYTES = 32 * 1024 * 1024
MAX_STAGED_TOTAL_BYTES = 128 * 1024 * 1024
SHA256 = re.compile(r"[0-9a-f]{64}")
STAGED_PATH_PART = re.compile(r"[A-Za-z0-9._-]+")
IGNORED_DIRS = {".git", "__pycache__"}
ALLOWED_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".patch"}
SPECIAL = {"LICENSE", ".gitignore"}
IMAGE_SUFFIXES = {".webp", ".gif"}
MAX_IMAGE_BYTES = 500_000
MAX_PACK_IMAGE_BYTES = 750_000
GENERATED_PACK_DIR = Path("examples/character-pack/generated")
GENERATED_PACKS = {"copper-reed", "jellune", "mothsmith", "parcel-bug", "puddlecap", "terracotta-fern"}
PACK_IMAGES = {"spritesheet.webp", "actions.webp", "contact-sheet.png"}


def read_release_image(path, *, pack=False, read_staged=None):
    label, limit = ("character pack", MAX_PACK_IMAGE_BYTES) if pack else ("documentation", MAX_IMAGE_BYTES)
    if read_staged is None:
        with path.open("rb") as stream:
            data = stream.read(limit + 1)
    else:
        data = read_staged(limit)
    if len(data) > limit:
        raise ValueError(f"{label} image too large")
    if path.suffix == ".webp":
        valid = (data.startswith(b"RIFF") and data[8:12] == b"WEBP"
                 and int.from_bytes(data[4:8], "little") == len(data) - 8)
    elif path.suffix == ".png":
        valid = (data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR")
                 and data.endswith(b"\0\0\0\0IEND\xaeB`\x82"))
    else:
        valid = data.startswith((b"GIF87a", b"GIF89a")) and data.endswith(b";")
    if not valid:
        raise ValueError(f"invalid {label} image")
    return data


def _unique_json_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate staged JSON member")
        result[key] = value
    return result


def _read_staged_regular(path, limit):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    descriptor = os.open(path, flags)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("staged file is not a regular single-link file")
        if info.st_size > limit:
            raise ValueError("staged release byte limit exceeded")
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            data = stream.read(info.st_size + 1)
        if len(data) != info.st_size:
            raise ValueError("staged file size changed during verification")
        return data
    finally:
        os.close(descriptor)


def staged_path_parts(name):
    parts = name.split("/")
    if any(not STAGED_PATH_PART.fullmatch(part) or part.endswith(".")
           or part.casefold() in IGNORED_DIRS or part.casefold().endswith(".pyc") for part in parts):
        raise ValueError("invalid staged release path")
    return parts


def _staged_directories(expected):
    if MANIFEST in expected:
        raise ValueError("staged manifest cannot list itself")
    directories = set()
    aliases = {}
    for name in [MANIFEST, *expected]:
        parts = staged_path_parts(name)
        for index in range(1, len(parts) + 1):
            candidate = "/".join(parts[:index])
            if aliases.setdefault(candidate.casefold(), candidate) != candidate:
                raise ValueError("case-folded staged release path collision")
            if index < len(parts):
                directories.add(candidate)
    if directories.intersection(expected) or MANIFEST in directories:
        raise ValueError("staged release file and directory overlap")
    return directories


def _staged_paths(root, expected):
    directories = _staged_directories(expected)
    pending = [root]
    while pending:
        with os.scandir(pending.pop()) as entries:
            for entry in entries:
                path = Path(entry.path)
                name = path.relative_to(root).as_posix()
                info = entry.stat(follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    if name not in directories:
                        raise ValueError("unlisted staged directory")
                    pending.append(path)
                    continue
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("staged file is not a regular single-link file")
                if name != MANIFEST and name not in expected:
                    raise ValueError("unlisted staged file")
                yield path


def _patch_manifests(manifest, expected):
    additional = manifest.get("additional_patch_manifests", [])
    if not isinstance(additional, list):
        raise ValueError("additional patch manifests must be a list")
    manifests = ["patches/manifest.json", *additional]
    if any(not isinstance(name, str) or name not in expected for name in manifests):
        raise ValueError("patch manifest is outside the release inventory")
    if len(set(manifests)) != len(manifests):
        raise ValueError("duplicate patch manifest")
    return manifests


def _release_blob(path, rel, read_staged):
    name = rel.as_posix()
    pack_image = (rel.parent.parent == GENERATED_PACK_DIR and rel.parent.name in GENERATED_PACKS
                  and path.name in PACK_IMAGES)
    if name == DESKTOP_ASSET_PATCH:
        if read_staged is None:
            with path.open("rb") as stream:
                data = stream.read(MAX_ASSET_PATCH_BYTES + 1)
        else:
            data = read_staged(MAX_ASSET_PATCH_BYTES)
        if len(data) > MAX_ASSET_PATCH_BYTES or not data.startswith(b"\x1f\x8b\x08"):
            raise ValueError("invalid stable-full asset patch archive")
        return data
    if pack_image or (rel.parent == Path("docs/images") and path.suffix in IMAGE_SUFFIXES):
        return read_release_image(path, pack=pack_image, read_staged=read_staged)
    if (name not in {".gitleaksignore", ".gitleaks.toml"}
            and path.name not in SPECIAL and path.suffix not in ALLOWED_SUFFIXES):
        raise ValueError("unexpected file type")
    data = path.read_bytes() if read_staged is None else read_staged(MAX_STAGED_FILE_BYTES)
    if b"\0" in data:
        raise ValueError("binary content refused")
    data.decode("utf-8")
    return data


def verify(root, *, history=False, expected_manifest_sha256=None):
    staged = expected_manifest_sha256 is not None
    remaining = MAX_STAGED_TOTAL_BYTES
    if staged:
        if history:
            raise ValueError("history cannot be used for a staged release")
        if not isinstance(expected_manifest_sha256, str) or not SHA256.fullmatch(expected_manifest_sha256):
            raise ValueError("invalid expected manifest digest")
        if not stat.S_ISDIR(root.lstat().st_mode):
            raise ValueError("staged release root must be a directory")
    root = root.resolve(strict=True)
    if staged:
        data = _read_staged_regular(root / MANIFEST, min(MAX_STAGED_MANIFEST_BYTES, remaining))
        if hashlib.sha256(data).hexdigest() != expected_manifest_sha256:
            raise ValueError("staged release manifest digest mismatch")
        manifest = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_json_fields)
        remaining -= len(data)
    else:
        manifest = json.loads((root / MANIFEST).read_text())
    rows = manifest["files"]
    expected = {}
    for row in rows:
        rel = PurePosixPath(row["path"])
        if rel.is_absolute() or ".." in rel.parts or row["path"] in expected:
            raise ValueError("invalid or duplicate release path")
        digest = row["sha256"]
        if staged and (not isinstance(digest, str) or not SHA256.fullmatch(digest)):
            raise ValueError("invalid staged release file digest")
        expected[row["path"]] = digest
    manifests = _patch_manifests(manifest, expected)
    declarations = {}
    observed = set()
    paths = _staged_paths(root, expected) if staged else root.rglob("*")
    for path in paths:
        rel = path.relative_to(root)
        if not staged:
            if ".git" in rel.parts:
                continue
            if path.is_symlink():
                raise ValueError("symlink refused")
            if "__pycache__" in rel.parts or path.suffix == ".pyc" or path.is_dir():
                continue
        name = rel.as_posix()
        if name == MANIFEST:
            continue
        read_staged = None
        if staged:
            def read_staged(limit):
                return _read_staged_regular(path, min(limit, remaining))
        data = _release_blob(path, rel, read_staged)
        if hashlib.sha256(data).hexdigest() != expected.get(name):
            raise ValueError("unlisted or changed release file")
        if staged:
            remaining -= len(data)
        if name in manifests:
            declarations[name] = data
        observed.add(name)
    if observed != set(expected):
        raise ValueError("release inventory differs")
    asset_registered = False
    for name in manifests:
        hook = _unique_json_fields if staged else None
        patch_manifest = json.loads(declarations[name].decode("utf-8"), object_pairs_hook=hook)
        checks = [("patch_file", "patch_sha256")]
        if "upgrade_patch_file" in patch_manifest or "upgrade_patch_sha256" in patch_manifest:
            checks.append(("upgrade_patch_file", "upgrade_patch_sha256"))
        if "asset_patch_file" in patch_manifest or "asset_patch_sha256" in patch_manifest:
            if name != STABLE_FULL_MANIFEST or patch_manifest.get("asset_patch_file") != DESKTOP_ASSET_PATCH:
                raise ValueError("invalid stable-full asset patch registration")
            checks.append(("asset_patch_file", "asset_patch_sha256"))
            asset_registered = True
        for path_key, hash_key in checks:
            patch_file = patch_manifest.get(path_key)
            if not isinstance(patch_file, str) or patch_file not in expected:
                raise ValueError("patch is outside the release inventory")
            if expected[patch_file] != patch_manifest.get(hash_key):
                raise ValueError("patch hash differs")
    if asset_registered != (DESKTOP_ASSET_PATCH in expected):
        raise ValueError("stable-full asset patch registration differs from the release inventory")
    if history:
        result = subprocess.run(
            ["git", "--no-optional-locks", "-C", str(root), "log", "--all",
             "--format=%an%x00%ae%x00%cn%x00%ce"],
            check=True, capture_output=True, text=True,
        )
        allowed = ["Hermes Legion", "hermes-legion@users.noreply.github.com"] * 2
        if not result.stdout.strip() or any(line.split("\0") != allowed for line in result.stdout.splitlines()):
            raise ValueError("non-neutral Git identity")
        status = subprocess.check_output(
            ["git", "--no-optional-locks", "-c", "core.fsmonitor=false",
             "-C", str(root), "status", "--porcelain"], text=True)
        if status.strip():
            raise ValueError("release checkout is not clean")
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--history", action="store_true")
    parser.add_argument("--expected-manifest-sha256", help="check an installer-owned staged tree against a signed digest")
    args = parser.parse_args()
    try:
        count = verify(args.root, history=args.history, expected_manifest_sha256=args.expected_manifest_sha256)
    except (ValueError, OSError, KeyError, TypeError, subprocess.SubprocessError):
        print("REFUSED: release inventory or metadata differs", file=sys.stderr)
        return 1
    print(f"PASS: {count} release files; no changes made")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
