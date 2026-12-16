#!/usr/bin/env python3
"""Prepare the pinned Desktop source from a local Git store or bundle."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zlib


KIT_ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path("patches/stable-full/manifest.json")
OVERLAY_MANIFEST = Path("patches/stable-overlay/manifest.json")
RELEASE_MANIFEST = Path("RELEASE-MANIFEST.json")
LEGACY_CRLF_PATH = "scripts/desktop-update/windows.ps1"
DESKTOP_ASSET_PATCH = "patches/stable-full/desktop-assets.patch.gz"
MAX_ASSET_PATCH_BYTES = 8 * 1024 * 1024
ASSET_NUMSTAT = re.compile(r"-	-	apps/desktop/(?:assets|public|packaging)/[\w./@-]+\.(?:png|ico|icns)",
                           re.ASCII)


def git_invocation(directory, *args):
    return (
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(directory), *args],
        {
            "PATH": os.environ.get("PATH", os.defpath),
            "GIT_ALLOW_PROTOCOL": "",
            "GIT_ATTR_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_NO_LAZY_FETCH": "1",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_TERMINAL_PROMPT": "0",
        },
    )


def git(directory, *args, patch=None, ceiling=None):
    command, env = git_invocation(directory, *args)
    if ceiling is not None:
        env["GIT_CEILING_DIRECTORIES"] = os.fspath(ceiling)
    result = subprocess.run(command, env=env, input=patch, capture_output=True, check=True)
    return os.fsdecode(result.stdout).rstrip("\r\n")


def hash_blob(batch, oid, *, checkout_crlf=False):
    object_id = oid.encode("ascii")
    batch.stdin.write(object_id + b"\n")
    batch.stdin.flush()
    header = batch.stdout.readline().split()
    if len(header) != 3 or header[:2] != [object_id, b"blob"]:
        raise ValueError("stable-full target is not a readable Git blob")

    remaining = int(header[2])
    digest = hashlib.sha256()
    previous_cr = b""
    while remaining > 0:
        chunk = batch.stdout.read(min(remaining, 64 * 1024))
        if not chunk:
            raise ValueError("incomplete stable-full target blob")
        remaining -= len(chunk)
        if checkout_crlf:
            converted = re.sub(rb"(?<!\r)\n", b"\r\n", previous_cr + chunk)
            digest.update(converted[len(previous_cr):])
            previous_cr = b"\r" if chunk.endswith(b"\r") else b""
        else:
            digest.update(chunk)
    if batch.stdout.read(1) != b"\n":
        raise ValueError("incomplete stable-full target blob")
    return digest.hexdigest()


def matches_legacy_crlf_checksum(store, batch, tree, oid, expected):
    # Resolve attributes from this side of the patch using the disposable index.
    git(store, "read-tree", tree)
    _, _, eol, _, _, text, _ = git(
        store, "-c", f"core.attributesFile={os.devnull}", "check-attr", "--cached", "-z",
        "eol", "text", "--", LEGACY_CRLF_PATH,
    ).split("\0")
    return (eol == "crlf" and text != "unset"
            and hash_blob(batch, oid, checkout_crlf=True) == expected)


def verify_targets(store, base, candidate, rows):
    if not isinstance(rows, list):
        raise ValueError("invalid stable-full target manifest")
    targets = {}
    for row in rows:
        path = row["path"]
        if not isinstance(path, str):
            raise ValueError("invalid stable-full target path")
        if path in targets:
            raise ValueError("duplicate stable-full manifest target")
        targets[path] = (row["before_sha256"], row["after_sha256"])

    # Raw NUL-delimited paths preserve names verbatim and expand renames into add/delete pairs.
    diff = git(store, "diff-tree", "--raw", "--no-abbrev", "--no-renames", "-r", "-z", base, candidate)
    changes = diff.split("\0")[:-1]
    if set(changes[1::2]) != targets.keys():
        raise ValueError("stable-full manifest target paths differ from the patch")

    command, env = git_invocation(store, "cat-file", "--batch")
    hashes = {"0" * 40: None}
    with subprocess.Popen(command, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as batch:
        for record, path in zip(changes[::2], changes[1::2]):
            base_mode, patched_mode, before, after, _ = record[1:].split()
            for phase, tree, mode, oid, expected in zip(
                ("base", "patched"), (base, candidate), (base_mode, patched_mode),
                (before, after), targets[path],
            ):
                if oid not in hashes:
                    hashes[oid] = hash_blob(batch, oid)
                if hashes[oid] == expected:
                    continue
                if (path == LEGACY_CRLF_PATH and mode in ("100644", "100755") and expected is not None
                        and matches_legacy_crlf_checksum(store, batch, tree, oid, expected)):
                    print(f"Verified legacy CRLF checksum for {phase} {path}.", file=sys.stderr)
                    continue
                raise ValueError(f"{phase} SHA-256 differs for stable-full target {path!r}")
        batch.stdin.close()
        if batch.wait():
            raise ValueError("cannot read stable-full target blobs")


def verify_materialized_paths(store, tree, source):
    listing = git(store, "ls-tree", "--full-tree", "--name-only", "-r", "-t", "-z", tree)
    expected = set(listing.split("\0")[:-1])

    def refuse_scan(error):
        raise ValueError("cannot enumerate materialized Desktop source") from error

    for directory, dirs, files in os.walk(source, onerror=refuse_scan, followlinks=False):
        relative = Path(directory).relative_to(source)
        for name in dirs + files:
            path = (relative / name).as_posix()
            if path not in expected:
                raise ValueError(f"materialized paths differ from the patched Git tree: unexpected {path!r}")
            expected.remove(path)
    if expected:
        raise ValueError(f"materialized paths differ from the patched Git tree: missing {min(expected)!r}")


def read_release_patch(kit_root, manifest):
    kit_root = kit_root.resolve(strict=True)
    patch_path = (kit_root / manifest["patch_file"]).resolve(strict=True)
    if not patch_path.is_relative_to(kit_root):
        raise ValueError("patch is outside the kit")
    patch = patch_path.read_bytes()
    if hashlib.sha256(patch).hexdigest() != manifest["patch_sha256"]:
        raise ValueError("stable-full patch SHA-256 differs from the manifest")

    if "asset_patch_file" not in manifest and "asset_patch_sha256" not in manifest:
        return patch
    if manifest.get("asset_patch_file") != DESKTOP_ASSET_PATCH:
        raise ValueError("invalid stable-full asset patch path")
    asset_path = (kit_root / DESKTOP_ASSET_PATCH).resolve(strict=True)
    if not asset_path.is_relative_to(kit_root):
        raise ValueError("asset patch is outside the kit")
    with asset_path.open("rb") as stream:
        compressed = stream.read(MAX_ASSET_PATCH_BYTES + 1)
    if len(compressed) > MAX_ASSET_PATCH_BYTES:
        raise ValueError("stable-full asset patch is too large")
    if hashlib.sha256(compressed).hexdigest() != manifest.get("asset_patch_sha256"):
        raise ValueError("stable-full asset patch SHA-256 differs from the manifest")
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(compressed)) as stream:
            assets = stream.read(MAX_ASSET_PATCH_BYTES + 1)
    except (OSError, EOFError, zlib.error) as exc:
        raise ValueError("cannot decompress stable-full asset patch") from exc
    if len(assets) > MAX_ASSET_PATCH_BYTES:
        raise ValueError("expanded stable-full asset patch is too large")
    try:
        paths = git(kit_root, "apply", "--numstat", "-z", "-", patch=assets,
                    ceiling=kit_root.parent).split("\0")[:-1]
    except subprocess.CalledProcessError as exc:
        raise ValueError("invalid stable-full asset patch") from exc
    if not paths or any(
        not ASSET_NUMSTAT.fullmatch(path) or ".." in path.split("/") for path in paths
    ):
        raise ValueError("stable-full asset patch must contain only binary Desktop images")
    return patch + assets


def desktop_layers(kit_root):
    stable = json.loads((kit_root / MANIFEST).read_text(encoding="utf-8"))
    layers = [stable]
    release = kit_root / RELEASE_MANIFEST
    registered = json.loads(release.read_text(encoding="utf-8")) if release.exists() else {}
    manifests = registered.get("additional_patch_manifests", [])
    if not isinstance(manifests, list):
        raise ValueError("invalid release patch inventory")
    if OVERLAY_MANIFEST.as_posix() in manifests:
        overlay = json.loads((kit_root / OVERLAY_MANIFEST).read_text(encoding="utf-8"))
        if (overlay.get("requires_manifest") != MANIFEST.as_posix()
                or overlay.get("upstream_commit") != stable["upstream_commit"]
                or "asset_patch_file" in overlay or "asset_patch_sha256" in overlay):
            raise ValueError("invalid stable-overlay manifest")
        layers.append(overlay)
    elif (kit_root / OVERLAY_MANIFEST).exists():
        raise ValueError("stable-overlay is outside the release inventory")
    return layers


def apply_verified_layer(store, base, patch, rows, label):
    try:
        git(store, "read-tree", base)
        git(store, "apply", "--cached", "--whitespace=nowarn", "-", patch=patch)
    except subprocess.CalledProcessError as exc:
        raise ValueError(f"cannot apply {label} from the pinned local objects") from exc
    try:
        candidate = git(store, "write-tree")
    except subprocess.CalledProcessError as exc:
        raise ValueError(f"cannot write the patched tree for {label}") from exc
    try:
        git(store, "apply", "--cached", "--reverse", "--whitespace=nowarn", "-", patch=patch)
    except subprocess.CalledProcessError as exc:
        raise ValueError(f"cannot reverse {label} from the pinned local objects") from exc
    if git(store, "write-tree") != base:
        raise ValueError(f"reversed {label} does not reproduce its input tree")
    verify_targets(store, base, candidate, rows)
    return candidate


def prepare(donor, destination, kit_root=KIT_ROOT):
    kit_root = kit_root.resolve(strict=True)
    layers = desktop_layers(kit_root)
    pin = layers[0]["upstream_commit"]
    if not isinstance(pin, str) or not re.fullmatch(r"[0-9a-f]{40}", pin):
        raise ValueError("invalid pinned upstream commit")
    patches = [read_release_patch(kit_root, manifest) for manifest in layers]

    destination = destination.parent.resolve(strict=True) / destination.name
    if destination.exists() or destination.is_symlink():
        raise ValueError("destination already exists")
    try:
        donor = donor.resolve(strict=True)
        objects = None if donor.is_file() else git(
            donor, "rev-parse", "--path-format=absolute", "--git-path", "objects"
        )
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        raise ValueError("supply an existing local Git checkout, bare store, or bundle") from exc
    if objects is not None and ("\n" in objects or "\r" in objects or not Path(objects).is_dir()):
        raise ValueError("local Git object directory is unavailable")

    with tempfile.TemporaryDirectory(prefix=".legion-source-", dir=destination.parent) as scratch:
        scratch = Path(scratch)
        store, source = scratch / "git", scratch / "source"
        git(scratch, "init", "--bare", "--template=", str(store))
        if objects is None:
            try:
                git(store, "bundle", "verify", str(donor))
                git(store, "bundle", "unbundle", str(donor))
            except subprocess.CalledProcessError as exc:
                raise ValueError("cannot import a self-contained local Git bundle") from exc
        else:
            (store / "objects/info/alternates").write_bytes(os.fsencode(objects) + b"\n")
        try:
            if git(store, "cat-file", "-t", pin) != "commit":
                raise ValueError("pinned upstream commit is unavailable in the local store")
            base = git(store, "rev-parse", f"{pin}^{{tree}}")
        except subprocess.CalledProcessError as exc:
            raise ValueError("pinned upstream commit or tree is unavailable in the local store") from exc

        candidate = base
        for manifest, patch, label in zip(layers, patches, ("stable-full", "stable-overlay")):
            candidate = apply_verified_layer(store, candidate, patch, manifest.get("files"), label)

        git(store, "read-tree", candidate)
        source.mkdir(mode=0o700)
        # Keep the verified blob bytes even when tracked attributes request conversions.
        attributes = store / "info" / "attributes"
        attributes.parent.mkdir(exist_ok=True)
        attributes.write_text("* -text !eol !filter -ident !working-tree-encoding\n", encoding="ascii")
        try:
            git(store, "--work-tree", str(source), "checkout-index", "--all", f"--prefix={source}{os.sep}")
        except subprocess.CalledProcessError as exc:
            raise ValueError("cannot materialize the patched tree from the local objects") from exc
        # A case-insensitive filesystem can merge Git directories without failing checkout-index.
        verify_materialized_paths(store, candidate, source)

        # Reserve the result path exclusively, then publish the complete tree.
        destination.mkdir(mode=0o700)
        try:
            source.rename(destination)
        except OSError:
            if destination.is_dir() and not any(destination.iterdir()):
                destination.rmdir()
            raise
    return pin, candidate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("donor", nargs="?", type=Path,
                        help="local Git checkout, bare store, or self-contained bundle containing the pin")
    parser.add_argument("destination", nargs="?", type=Path, help="new directory in an existing scratch parent")
    emit = parser.add_mutually_exclusive_group()
    emit.add_argument("--emit-patch", action="store_true", help="write the verified stable-full patch including assets")
    emit.add_argument("--emit-overlay", action="store_true", help="write the verified patch that applies after stable-full")
    args = parser.parse_args()
    emitting = args.emit_patch or args.emit_overlay
    if emitting and (args.donor is not None or args.destination is not None):
        parser.error("patch emission does not take donor or destination")
    if not emitting and (args.donor is None or args.destination is None):
        parser.error("donor and destination are required unless emitting a patch")
    try:
        if emitting:
            kit_root = KIT_ROOT.resolve(strict=True)
            if args.emit_overlay:
                layers = desktop_layers(kit_root)
                if len(layers) != 2:
                    raise ValueError("no registered stable-overlay")
                manifest = layers[1]
            else:
                manifest = json.loads((kit_root / MANIFEST).read_text(encoding="utf-8"))
            sys.stdout.buffer.write(read_release_patch(kit_root, manifest))
            return 0
        pin, tree = prepare(args.donor, args.destination)
    except (KeyError, TypeError, OSError, ValueError, subprocess.SubprocessError) as exc:
        print(f"Desktop source preparation refused: {exc}", file=sys.stderr)
        return 1
    print(f"Prepared offline Desktop source at {args.destination}")
    print(f"Pinned commit {pin}")
    print(f"Patched tree {tree}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
