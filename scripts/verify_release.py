#!/usr/bin/env python3
"""Verify the exact release inventory and neutral Git metadata. Not a secret scanner."""
import argparse
import codecs
from contextlib import contextmanager
import gzip
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import struct
import subprocess
import sys
import unicodedata
import zlib

MANIFEST = "RELEASE-MANIFEST.json"
INTERNAL_REPORTS = {"lane-report.md", "packaging-result.md", "integration-ledger.md"}
DESKTOP_ASSET_PATCH = "patches/stable-full/desktop-assets.patch.gz"
STABLE_FULL_MANIFEST = "patches/stable-full/manifest.json"
STABLE_OVERLAY_MANIFEST = "patches/stable-overlay/manifest.json"
MAX_ASSET_PATCH_BYTES = 8 * 1024 * 1024
MAX_PATH_DEPTH = 16
MAX_COMPONENT_BYTES = 255
MAX_STAGED_ENTRIES = 4096
MAX_STAGED_MANIFEST_BYTES = 1024 * 1024
MAX_STAGED_FILE_BYTES = 32 * 1024 * 1024
MAX_STAGED_TOTAL_BYTES = 128 * 1024 * 1024
# Gzip can hold the previous chunk and multiple buffers for the next read.
ASSET_CHUNK_BYTES = 64 * 1024
# Decoding mixed-language patches can widen an entire buffer to four bytes per character.
TEXT_CHUNK_BYTES = 32 * 1024
SHA256 = re.compile(r"[0-9a-f]{64}")
STAGED_PATH_PART = re.compile(r"[A-Za-z0-9._-]+")
# Win32 recognizes device stems even with an extension, including in
# parent directories. Check on the build host regardless of its OS.
WINDOWS_DEVICE = re.compile(r"(?:con|prn|aux|nul|conin\$|conout\$|(?:com|lpt)[1-9¹²³])", re.I | re.ASCII)
WINDOWS_INVALID = re.compile(r'[\x00-\x1f<>:"/\\|?*]')
IGNORED_DIRS = {".git", "__pycache__"}
ALLOWED_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".patch"}
SPECIAL = {"LICENSE", ".gitignore"}
IMAGE_SUFFIXES = {".webp", ".gif"}
MAX_IMAGE_BYTES = 500_000
MAX_PACK_IMAGE_BYTES = 750_000
GENERATED_PACK_DIR = Path("examples/character-pack/generated")
GENERATED_PACKS = {"copper-reed", "jellune", "mothsmith", "parcel-bug", "puddlecap", "terracotta-fern"}
PACK_IMAGES = {"spritesheet.webp", "actions.webp", "contact-sheet.png"}


def _webp_pair(data, offset):
    # WebP stores canvas sizes and animation rectangles as little-endian u24s.
    return (int.from_bytes(data[offset:offset + 3], "little"),
            int.from_bytes(data[offset + 3:offset + 6], "little"))


def _webp_image_chunks(data, start, end, *, frame_size=None):
    # RIFF sizes exclude the even-byte padding. Walk offsets without
    # copying image payloads. ANMF has a 16-byte header then frame chunks.
    found = False
    canvas = None
    animated = False
    has_control = False
    expected_size = frame_size
    while start < end:
        if end - start < 8:
            return False
        kind = data[start:start + 4]
        size = int.from_bytes(data[start + 4:start + 8], "little")
        start += 8
        stop = start + size
        if stop + (size & 1) > end:
            return False
        if kind == b"VP8X":
            if found or frame_size is not None or canvas is not None or size != 10:
                return False
            animated = bool(data[start] & 0x02)
            w, h = _webp_pair(data, start + 4)
            canvas = (w + 1, h + 1)
            # A still fills the canvas. ANMF supplies its own rectangle
            # to the recursive call for each animation frame.
            expected_size = canvas
        elif kind == b"ANIM":
            # One background color and loop count precede the first frame.
            if not animated or has_control or size != 6:
                return False
            has_control = True
        elif (animated or found) and kind in (b"VP8 ", b"VP8L"):
            # One bitstream per still or ANMF. Only the outer animated
            # container may repeat frames, never raw bitstreams.
            return False
        elif kind == b"VP8 ":
            # Check key frame and sync code. Ignore the two scale bits.
            if size <= 10 or data[start] & 1 or data[start + 3:start + 6] != b"\x9d\x01\x2a":
                return False
            w, h = struct.unpack_from("<HH", data, start + 6)
            dimensions = (w & 0x3fff, h & 0x3fff)
            if 0 in dimensions or (expected_size is not None and expected_size != dimensions):
                return False
            found = True
        elif kind == b"VP8L":
            # Lossless dimensions are stored minus one. The three high
            # version bits must be zero, including in animation frames.
            if size <= 5 or data[start] != 0x2f or data[start + 4] & 0xe0:
                return False
            if expected_size is not None:
                bits, = struct.unpack_from("<I", data, start + 1)
                if expected_size != ((bits & 0x3fff) + 1, ((bits >> 14) & 0x3fff) + 1):
                    return False
            found = True
        elif kind == b"ANMF":
            if not has_control or size < 16:
                return False
            x, y = _webp_pair(data, start)
            w, h = _webp_pair(data, start + 6)
            if 2 * x + w + 1 > canvas[0] or 2 * y + h + 1 > canvas[1]:
                return False
            if not _webp_image_chunks(data, start + 16, stop, frame_size=(w + 1, h + 1)):
                return False
            found = True
        start = stop + (size & 1)
    return found


# Legal sample depths by PNG color type, in IHDR.
PNG_DEPTHS = {
    0: (1, 2, 4, 8, 16),  # grayscale
    2: (8, 16),          # truecolor
    3: (1, 2, 4, 8),     # indexed
    4: (8, 16),          # grayscale with alpha
    6: (8, 16),          # truecolor with alpha
}


def _png_image_chunks(data):
    # Verify framing and CRCs without inflating the contact sheet.
    if not data.startswith(b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR"):
        return False
    view = memoryview(data)
    offset = 8
    image_bytes = 0
    has_palette = False
    last_image_end = None
    while offset + 12 <= len(data):
        size = int.from_bytes(data[offset:offset + 4], "big")
        kind = data[offset + 4:offset + 8]
        end = offset + 8 + size
        if end + 4 > len(data):
            return False
        if zlib.crc32(view[offset + 4:end]) != int.from_bytes(data[end:end + 4], "big"):
            return False
        if kind == b"IEND":
            return size == 0 and end + 4 == len(data) and image_bytes > 0
        if kind == b"IHDR":
            if offset != 8:
                return False
            width, height, depth, color, compression, filtering, interlace = struct.unpack_from(
                ">IIBBBBB", data, offset + 8)
            if not (0 < width < 2**31 and 0 < height < 2**31):
                return False
            if depth not in PNG_DEPTHS.get(color, ()) or compression or filtering or interlace > 1:
                return False
        elif kind == b"PLTE":
            # Indexed sheets require a palette. Truecolor may suggest one.
            if has_palette or last_image_end is not None or color in (0, 4):
                return False
            limit = 1 << depth if color == 3 else 256
            if not size or size % 3 or size > 3 * limit:
                return False
            has_palette = True
        elif kind == b"IDAT":
            if color == 3 and not has_palette:
                return False
            if last_image_end is not None and offset != last_image_end:
                return False
            last_image_end = end + 4
            image_bytes += size
        elif not kind.isalpha() or not kind[:1].islower():
            # Only unknown ancillary chunks can be skipped by a PNG reader.
            return False
        offset = end + 4
    return False


def _gif_image_blocks(data):
    # Skip color tables and length-prefixed sub-blocks without decoding LZW.
    # A trailer byte inside a comment or compressed frame is ordinary data.
    if len(data) < 14 or data[:6] not in (b"GIF87a", b"GIF89a") or data[-1] != 0x3B:
        return False

    def palette_size(flags):
        return 3 << ((flags & 7) + 1) if flags & 0x80 else 0

    screen_width, screen_height = struct.unpack_from("<HH", data, 6)
    offset = 13 + palette_size(data[10])
    end = len(data) - 1
    found = False
    while offset < end:
        if data[offset] == 0x2C:  # Image descriptor and optional local palette.
            if offset + 10 > end:
                return False
            left, top, width, height = struct.unpack_from("<4H", data, offset + 1)
            if not width or not height or left + width > screen_width or top + height > screen_height:
                return False
            offset += 10 + palette_size(data[offset + 9])
            if offset + 2 > end or not 2 <= data[offset] <= 8 or not data[offset + 1]:
                return False
            offset += 1  # LZW minimum code size
            found = True
        elif data[offset] == 0x21:
            if data[offset + 1] == 0xF9:
                # Graphic control has exactly four bytes and a terminator.
                if offset + 8 > end or data[offset + 2] != 4 or data[offset + 7] != 0:
                    return False
                offset += 8
                continue
            offset += 2  # Extension introducer and label
        else:
            return False
        while offset < end and data[offset]:
            offset += 1 + data[offset]
        if offset >= end:
            return False
        offset += 1  # Zero-length terminator
    return found


def read_release_image(path, *, pack=False, read_staged=None):
    label, limit = ("character pack", MAX_PACK_IMAGE_BYTES) if pack else ("documentation", MAX_IMAGE_BYTES)
    if read_staged is None:
        data = _read_publication_file(path, limit, too_large=f"{label} image too large")
    else:
        data = read_staged(limit)
    if len(data) > limit:
        raise ValueError(f"{label} image too large")
    if path.suffix == ".webp":
        valid = (data.startswith(b"RIFF") and data[8:12] == b"WEBP"
                 and int.from_bytes(data[4:8], "little") == len(data) - 8
                 and _webp_image_chunks(data, 12, len(data)))
    elif path.suffix == ".png":
        valid = _png_image_chunks(data)
    else:
        valid = _gif_image_blocks(data)
    if not valid:
        raise ValueError(f"invalid {label} image")
    return data


def _unique_json_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate release JSON member")
        result[key] = value
    return result


def _invalid_number(_literal):
    raise ValueError("invalid JSON number")


def _parse_manifest(data, *, strict):
    # Keep legacy checkout parsing for duplicate keys. Publication and
    # signed staging must agree on a single interpretation of every field.
    try:
        manifest = json.loads(data.decode("utf-8"), parse_constant=_invalid_number,
                              object_pairs_hook=_unique_json_fields if strict else None)
    except RecursionError as exc:
        raise ValueError("manifest nesting too deep") from exc
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be an object")
    return manifest


def _read_publication_file(path, limit, *, too_large="release byte limit exceeded"):
    # Checkout files can have hard links. Only their content enters the archive.
    with path.open("rb") as stream:
        size = os.fstat(stream.fileno()).st_size
        if size > limit:
            raise ValueError(too_large)
        data = stream.read(size + 1)
        if len(data) != size:
            raise ValueError("release file size changed during verification")
        return data


@contextmanager
def _open_regular(path, *, staged):
    if not staged:
        with path.open("rb") as stream:
            yield stream, os.fstat(stream.fileno()).st_size
        return
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    descriptor = os.open(path, flags)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("staged file is not a regular single-link file")
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            yield stream, info.st_size
    finally:
        os.close(descriptor)


def _read_staged_regular(path, limit):
    with _open_regular(path, staged=True) as (stream, size):
        if size > limit:
            raise ValueError("staged release byte limit exceeded")
        data = stream.read(size + 1)
        if len(data) != size:
            raise ValueError("staged file size changed during verification")
        return data


def _windows_reserved(part):
    return (part.endswith((" ", ".")) or WINDOWS_INVALID.search(part) is not None
            or WINDOWS_DEVICE.fullmatch(part.partition(".")[0].rstrip(" ")) is not None)


def staged_path_parts(name):
    parts = name.split("/")
    if len(parts) > MAX_PATH_DEPTH or any(len(part) > MAX_COMPONENT_BYTES for part in parts):
        raise ValueError("staged path limit exceeded")
    if any(not STAGED_PATH_PART.fullmatch(part) or _windows_reserved(part)
           or part.casefold() in IGNORED_DIRS or part.casefold().endswith(".pyc") for part in parts):
        raise ValueError("invalid staged release path")
    return parts


def _staged_directories(expected):
    if MANIFEST in expected:
        raise ValueError("staged manifest cannot list itself")
    if len(expected) + 1 > MAX_STAGED_ENTRIES:
        raise ValueError("archive entry limit exceeded")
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


def _checkout_paths(root):
    # A glob may silently omit unreadable directories. Propagate scan errors
    # and prune Git metadata before walking its object database.
    pending = [(root, Path())]
    while pending:
        directory, parent = pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                if entry.name == ".git":
                    if directory != root:
                        raise ValueError("nested Git metadata in checkout")
                    continue
                if entry.is_symlink():
                    raise ValueError("symlink refused")
                if entry.is_dir(follow_symlinks=False):
                    pending.append((directory / entry.name, parent / entry.name))
                elif entry.is_file(follow_symlinks=False):
                    # Avoid building relative paths for local Python caches.
                    path = directory / entry.name
                    if path.suffix != ".pyc":
                        yield path, parent / entry.name
                else:
                    raise ValueError("non-regular checkout file")


def _staged_paths(root, expected):
    directories = _staged_directories(expected)
    pending = [(root, Path())]
    while pending:
        directory, parent = pending.pop()
        with os.scandir(directory) as entries:
            for entry in entries:
                path = directory / entry.name
                rel = parent / entry.name
                name = rel.as_posix()
                info = entry.stat(follow_symlinks=False)
                if stat.S_ISDIR(info.st_mode):
                    if name not in directories:
                        raise ValueError("unlisted staged directory")
                    pending.append((path, rel))
                    continue
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("staged file is not a regular single-link file")
                if name != MANIFEST and name not in expected:
                    raise ValueError("unlisted staged file")
                yield path, rel


def _patch_manifests(manifest, expected):
    additional = manifest.get("additional_patch_manifests", [])
    if not isinstance(additional, list):
        raise ValueError("additional patch manifests must be a list")
    primary = "patches/manifest.json"
    if manifest.get("upstream_patch_manifest", primary) != primary:
        raise ValueError("unexpected upstream patch manifest")
    manifests = [primary, *additional]
    if any(not isinstance(name, str) or name not in expected for name in manifests):
        raise ValueError("patch manifest is outside the release inventory")
    if DESKTOP_ASSET_PATCH in manifests:
        raise ValueError("asset patch cannot be a manifest")
    registered = set(manifests)
    if len(registered) != len(manifests):
        raise ValueError("duplicate patch manifest")
    # A bundled patch manifest must receive the same checksum checks even
    # when the release inventory was regenerated without updating the list.
    for name in expected:
        if name.startswith("patches/") and name.endswith("/manifest.json") and name not in registered:
            raise ValueError("unregistered patch manifest")
    return registered


def _release_inventory(manifest):
    rows = manifest.get("files")
    if not isinstance(rows, list):
        raise ValueError("release files must be a list")
    expected = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get("path"), str):
            raise ValueError("invalid release file entry")
        rel = PurePosixPath(row["path"])
        if rel.is_absolute() or ".." in rel.parts or row["path"] in expected:
            raise ValueError("invalid or duplicate release path")
        # Regenerating file hashes must not promote working notes into a release.
        if manifest.get("release") != "unreleased" and rel.name.casefold() in INTERNAL_REPORTS:
            raise ValueError("internal report in release inventory")
        digest = row.get("sha256")
        if not isinstance(digest, str) or not SHA256.fullmatch(digest):
            raise ValueError("invalid release file digest")
        expected[row["path"]] = digest
    return expected, _patch_manifests(manifest, expected)


def _is_release_text(rel):
    return (rel.as_posix() in {".gitleaksignore", ".gitleaks.toml"}
            or rel.name in SPECIAL or rel.suffix in ALLOWED_SUFFIXES)


def _read_image_or_manifest(path, rel, read_staged):
    pack_image = (rel.parent.parent == GENERATED_PACK_DIR and rel.parent.name in GENERATED_PACKS
                  and path.name in PACK_IMAGES)
    if pack_image or (rel.parent == Path("docs/images") and path.suffix in IMAGE_SUFFIXES):
        return read_release_image(path, pack=pack_image, read_staged=read_staged)
    if not _is_release_text(rel):
        raise ValueError("unexpected file type")
    # Patch manifests are decoded by _parse_manifest after checksum verification.
    return path.read_bytes() if read_staged is None else read_staged(MAX_STAGED_FILE_BYTES)


def _blob_hasher(size, algorithm):
    digest = hashlib.new(algorithm, usedforsecurity=False)
    digest.update(b"blob %d\0" % size)
    return digest


def _blob_id(data, algorithm):
    digest = _blob_hasher(len(data), algorithm)
    digest.update(data)
    return digest.hexdigest().encode("ascii")


class _DigestReader:
    """Hash exactly the on-disk bytes consumed by the text or gzip reader."""

    def __init__(self, stream, size, algorithm):
        self.stream = stream
        self.remaining = size
        self.sha = hashlib.sha256()
        self.blob = _blob_hasher(size, algorithm) if algorithm else None

    def read(self, count):
        if not self.remaining or count == 0:
            return b""
        chunk = self.stream.read(min(self.remaining, count))
        if not chunk:
            raise ValueError("release file size changed during verification")
        self.remaining -= len(chunk)
        self.sha.update(chunk)
        if self.blob is not None:
            self.blob.update(chunk)
        return chunk


def _check_asset_patch(reader):
    # Match prepare_desktop_source's expansion bound across all gzip members.
    # Reading through EOF also checks each member's CRC and length trailer.
    remaining = MAX_ASSET_PATCH_BYTES
    # Git encodes binary image diffs as text. Decode continuously across
    # gzip members so the same text checks apply as for unpacked patches.
    decoder = codecs.getincrementaldecoder("utf-8")()
    blank = True
    try:
        with gzip.GzipFile(fileobj=reader, mode="rb") as archive:
            while chunk := archive.read(min(ASSET_CHUNK_BYTES, remaining + 1)):
                remaining -= len(chunk)
                if remaining < 0:
                    raise ValueError("expanded stable-full asset patch is too large")
                if b"\0" in chunk:
                    raise ValueError("binary content in stable-full asset patch")
                text = decoder.decode(chunk)
                if blank and text:
                    blank = text.isspace()
                del text
            decoder.decode(b"", final=True)
    except UnicodeDecodeError as exc:
        raise ValueError("invalid UTF-8 in stable-full asset patch") from exc
    except (OSError, EOFError, zlib.error) as exc:
        raise ValueError("invalid stable-full asset patch archive") from exc
    if blank:
        raise ValueError("empty stable-full asset patch")


def _stream_digests(path, *, staged, limit, algorithm, asset=False):
    with _open_regular(path, staged=staged) as (stream, size):
        if limit is not None and size > limit:
            raise ValueError("release byte limit exceeded")
        reader = _DigestReader(stream, size, algorithm)
        if asset:
            if size > MAX_ASSET_PATCH_BYTES:
                raise ValueError("stable-full asset patch is too large")
            _check_asset_patch(reader)
        else:
            # A regenerated inventory can match a truncated patch. Git
            # requires input even if every registered checksum agrees.
            blank_patch = path.name.endswith(".patch")
            decoder = codecs.getincrementaldecoder("utf-8")()
            while chunk := reader.read(TEXT_CHUNK_BYTES):
                if b"\0" in chunk:
                    raise ValueError("binary content refused")
                # bytes.isspace misses Unicode spaces. The decoder may
                # buffer an incomplete character until the next read.
                text = decoder.decode(chunk)
                if blank_patch and text:
                    blank_patch = text.isspace()
                del text
            decoder.decode(b"", final=True)
            if blank_patch:
                raise ValueError("empty release patch")
        if reader.remaining or stream.read(1):
            raise ValueError("release file size changed during verification")
    oid = reader.blob.hexdigest().encode("ascii") if reader.blob is not None else None
    return size, reader.sha.hexdigest(), oid


def _verify_patch_manifest(name, data, expected, unregistered, *, strict):
    patch_manifest = _parse_manifest(data, strict=strict)
    checks = [("patch_file", "patch_sha256")]
    if "upgrade_patch_file" in patch_manifest or "upgrade_patch_sha256" in patch_manifest:
        checks.append(("upgrade_patch_file", "upgrade_patch_sha256"))
    if "asset_patch_file" in patch_manifest or "asset_patch_sha256" in patch_manifest:
        if name != STABLE_FULL_MANIFEST or patch_manifest.get("asset_patch_file") != DESKTOP_ASSET_PATCH:
            raise ValueError("invalid stable-full asset patch registration")
        checks.append(("asset_patch_file", "asset_patch_sha256"))
    for path_key, hash_key in checks:
        patch_file = patch_manifest.get(path_key)
        if not isinstance(patch_file, str) or patch_file not in expected:
            raise ValueError("patch is outside the release inventory")
        if path_key != "asset_patch_file" and not patch_file.endswith(".patch"):
            raise ValueError("invalid patch file")
        if expected[patch_file] != patch_manifest.get(hash_key):
            raise ValueError("patch hash differs")
        unregistered.discard(patch_file)
    return patch_manifest


def _verify_desktop_targets(base, overlay):
    # Match verify_checkout.stacked_rows without needing a Hermes checkout.
    # An explicit null denotes a creation or deletion. Missing fields do not.
    upstream, intermediate, installed = {}, {}, {}
    for layer in (base, overlay):
        if layer is None:
            continue
        rows = layer.get("files")
        if not isinstance(rows, list) or not rows:
            raise ValueError("invalid Desktop target list")
        seen = set()
        for row in rows:
            # Compare the exact Git names used by prepare_desktop_source.
            # Normalizing aliases here would hide a malformed patch manifest.
            path = row.get("path") if isinstance(row, dict) else None
            if (not isinstance(path, str) or "\0" in path or "\\" in path or ":" in path
                    or any(part.casefold() in ("", ".", "..", ".git") for part in path.split("/"))):
                raise ValueError("invalid Desktop target path")
            if path in seen:
                raise ValueError("duplicate Desktop target")
            seen.add(path)
            for field in ("before_sha256", "after_sha256"):
                digest = row.get(field, "")
                if digest is not None and (not isinstance(digest, str) or not SHA256.fullmatch(digest)):
                    raise ValueError("invalid Desktop target digest")
            # Git can report a mode-only change with equal hashes, but
            # every diff-tree entry has a blob on at least one side.
            if row["before_sha256"] is None and row["after_sha256"] is None:
                raise ValueError("Desktop target absent on both sides of a patch")
            if path in installed and installed[path] != row["before_sha256"]:
                raise ValueError("Desktop patch layers do not match at their boundary")
            # Overlay-only inputs are unchanged through the base patch.
            upstream.setdefault(path, row["before_sha256"])
            intermediate[path] = row["after_sha256"] if layer is base else row["before_sha256"]
            installed[path] = row["after_sha256"]

    # In each Git tree a blob cannot also be a directory. Sorting with
    # trailing slashes puts a file immediately before its first descendant
    # even when siblings like "pkg.py" would otherwise sort between them.
    for tree in (upstream, intermediate, installed):
        previous = None
        for name in sorted(path + "/" for path, digest in tree.items() if digest is not None):
            if previous is not None and name.startswith(previous):
                raise ValueError("Desktop target is both a file and directory")
            previous = name

    # Only the final tree is checked out. A case-insensitive volume can
    # silently merge two directories even when their children differ.
    # Keep each spelling scoped to its parent, including file names.
    root = {}
    for path, digest in installed.items():
        if digest is None:
            continue
        directory = root
        for part in path.split("/"):
            # Linux checkout limits apply to each encoded name, including
            # directories. Git can store longer names in an unmaterialized tree.
            if len(part.encode("utf-8")) > MAX_COMPONENT_BYTES:
                raise ValueError("Desktop target component exceeds checkout limit")
            if _windows_reserved(part):
                raise ValueError("invalid Desktop target on Windows")
            # macOS can also merge canonically equivalent Unicode names.
            # Normalize the comparison key only, preserving exact Git paths.
            key = part.casefold()
            if not part.isascii():
                key = unicodedata.normalize("NFD", unicodedata.normalize("NFD", part).casefold())
            spelling, directory = directory.setdefault(key, (part, {}))
            if spelling != part:
                raise ValueError("case-folded Desktop target collision")


def _verify_git_identities(root, env):
    # Compare fixed-size batches so neither history length nor a single
    # oversized identity determines how much log output we keep in memory.
    identity = b"Hermes Legion\0hermes-legion@users.noreply.github.com"
    row = identity + b"\0" + identity + b"\n"
    batch = row * 256
    command = ["git", "--no-optional-locks", "-C", str(root), "log", "--all",
               "--no-show-signature", "--no-notes", "--no-color",
               "--format=tformat:%an%x00%ae%x00%cn%x00%ce"]
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env) as log:
        block = log.stdout.read(len(batch))
        if not block:
            raise ValueError("non-neutral Git identity")
        while block:
            if len(block) % len(row) or block != batch[:len(block)]:
                raise ValueError("non-neutral Git identity")
            block = log.stdout.read(len(batch))
        if log.wait():
            raise subprocess.CalledProcessError(log.returncode, command)


def _verify_git_tree(root, env, verified_blobs):
    command = ["git", "--no-optional-locks", "-C", str(root), "ls-tree", "-rz", "HEAD"]
    # A valid record fits the longest inventoried path plus mode, type,
    # object ID and separators. Bound the carry even for unterminated output.
    oid_size = len(verified_blobs[os.fsencode(MANIFEST)])
    limit = max(map(len, verified_blobs)) + len(b"100644 blob \t") + oid_size
    tail = b""
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env) as tree:
        while chunk := tree.stdout.read(32768):
            records = (tail + chunk).split(b"\0")
            tail = records.pop()
            if len(tail) > limit:
                raise ValueError("committed inventory differs from release")
            for entry in records:
                metadata, name = entry.split(b"\t", 1)
                mode, kind, oid = metadata.split()
                if (mode not in (b"100644", b"100755") or kind != b"blob"
                        or verified_blobs.pop(name, None) != oid):
                    raise ValueError("committed inventory differs from release")
        if tree.wait():
            raise subprocess.CalledProcessError(tree.returncode, command)
    if tail or verified_blobs:
        raise ValueError("committed inventory differs from release")


def verify(root, *, history=False, expected_manifest_sha256=None):
    staged = expected_manifest_sha256 is not None
    publishing = history or staged
    reader = _read_staged_regular if staged else _read_publication_file
    remaining = MAX_STAGED_TOTAL_BYTES
    if staged:
        if history:
            raise ValueError("history cannot be used for a staged release")
        if not isinstance(expected_manifest_sha256, str) or not SHA256.fullmatch(expected_manifest_sha256):
            raise ValueError("invalid expected manifest digest")
        if not stat.S_ISDIR(root.lstat().st_mode):
            raise ValueError("staged release root must be a directory")
    root = root.resolve(strict=True)
    index = root / MANIFEST
    if not staged:
        # Git consults this entry before the inventory walk. A linked
        # worktree uses a regular file instead of a metadata directory.
        try:
            mode = (root / ".git").lstat().st_mode
        except FileNotFoundError:
            pass  # Source archive without Git metadata.
        else:
            if not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
                raise ValueError("invalid checkout Git metadata")
        # The inventory is read before the checkout walk. A FIFO here
        # would otherwise block verification waiting for a writer.
        if not stat.S_ISREG(index.lstat().st_mode):
            raise ValueError("non-regular checkout manifest")
    if publishing:
        data = reader(index, min(MAX_STAGED_MANIFEST_BYTES, remaining))
        if staged and hashlib.sha256(data).hexdigest() != expected_manifest_sha256:
            raise ValueError("staged release manifest digest mismatch")
        remaining -= len(data)
    else:
        data = index.read_bytes()
    manifest = _parse_manifest(data, strict=publishing)
    if history:
        # Keep every Git read on the selected kit, even inside a Git hook.
        env = os.environ.copy()
        for key in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE"):
            env.pop(key, None)
        # Neither replacement refs nor legacy grafts travel with the branch.
        # Git still reads grafted parents when replacements are disabled.
        env["GIT_NO_REPLACE_OBJECTS"] = "1"
        env["GIT_GRAFT_FILE"] = ""
        # Git walks up from an unpacked kit and stops at shallow boundaries.
        # Check both while querying the hash format, before reading payloads.
        scope = subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(root), "rev-parse",
             "--show-object-format", "--is-shallow-repository", "--show-prefix"],
            text=True, env=env).splitlines()
        if scope[1:] != ["false", ""]:
            raise ValueError("release history requires a complete checkout at the kit root")
        _verify_git_identities(root, env)
        algorithm = scope[0]
        verified_blobs = {os.fsencode(MANIFEST): _blob_id(data, algorithm)}
    # Only the indexed paths, checksums and layer names are needed while
    # reading payloads. Drop the raw index and decoded rows before that walk.
    expected, manifests = _release_inventory(manifest)
    del manifest, data
    # An upgrade may reuse a primary patch, so track coverage, not counts.
    unregistered = {name for name in expected if name.endswith(".patch")}
    desktop = {}
    observed = set()
    if history:
        # Git permits names and case aliases the Local updater cannot extract.
        _staged_directories(expected)
    paths = _staged_paths(root, expected) if staged else _checkout_paths(root)
    for path, rel in paths:
        name = rel.as_posix()
        if name == MANIFEST:
            continue
        # A checkout can contain large local artifacts. Reject unknown
        # names before opening them, just as the staged walk does.
        expected_digest = expected.get(name)
        if expected_digest is None:
            raise ValueError("unlisted release file")
        data = None
        asset = name == DESKTOP_ASSET_PATCH
        if asset or (name not in manifests and _is_release_text(rel)):
            size, checksum, oid = _stream_digests(
                path, staged=staged, limit=min(MAX_STAGED_FILE_BYTES, remaining) if publishing else None,
                algorithm=algorithm if history else None, asset=asset)
        else:
            read_staged = None
            if publishing:
                def read_staged(limit):
                    return reader(path, min(limit, remaining))
            data = _read_image_or_manifest(path, rel, read_staged)
            size = len(data)
            checksum = hashlib.sha256(data).hexdigest()
            oid = _blob_id(data, algorithm) if history else None
        if checksum != expected_digest:
            raise ValueError("unlisted or changed release file")
        if name in manifests:
            # Check each declaration against the inventory as soon as its
            # own hash matches. Only the Desktop layers need a joint check.
            declaration = _verify_patch_manifest(name, data, expected, unregistered, strict=publishing)
            if name in (STABLE_FULL_MANIFEST, STABLE_OVERLAY_MANIFEST):
                desktop[name] = declaration
            del declaration
        del data
        if history:
            verified_blobs[os.fsencode(name)] = oid
        if publishing:
            remaining -= size
        observed.add(name)
    if observed != set(expected):
        raise ValueError("release inventory differs")
    desktop_base = desktop.get(STABLE_FULL_MANIFEST)
    overlay = desktop.get(STABLE_OVERLAY_MANIFEST)
    if desktop_base is not None:
        desktop_pin = desktop_base.get("upstream_commit")
        if not isinstance(desktop_pin, str) or not re.fullmatch(r"[0-9a-f]{40}", desktop_pin):
            raise ValueError("invalid pinned upstream commit")
    asset_registered = desktop_base is not None and "asset_patch_file" in desktop_base
    # Match prepare_desktop_source.desktop_layers regardless of inventory order.
    if overlay is not None and (desktop_base is None
                                or overlay.get("requires_manifest") != STABLE_FULL_MANIFEST
                                or overlay.get("upstream_commit") != desktop_base["upstream_commit"]):
        raise ValueError("invalid stable-overlay manifest")
    _verify_desktop_targets(desktop_base, overlay)
    if unregistered:
        raise ValueError("unregistered patch file")
    if asset_registered != (DESKTOP_ASSET_PATCH in expected):
        raise ValueError("stable-full asset patch registration differs from the release inventory")
    if history:
        # Pin Git's default even when status.showUntrackedFiles is off.
        # The inventory walk skips Python caches, so it cannot replace this check.
        # A clean checkout emits no bytes. Stop at the first change even
        # when a large staged index has no corresponding files on disk.
        command = ["git", "--no-optional-locks", "-c", "core.fsmonitor=false",
                   "-C", str(root), "status", "--porcelain", "--untracked-files=normal"]
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=env) as status:
            if status.stdout.read(1):
                raise ValueError("release checkout is not clean")
            if status.wait():
                raise subprocess.CalledProcessError(status.returncode, command)
        # Status can hide ignored files and assume-unchanged edits. Compare
        # HEAD with the exact bytes already verified, including the manifest.
        _verify_git_tree(root, env, verified_blobs)
    return len(expected)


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
