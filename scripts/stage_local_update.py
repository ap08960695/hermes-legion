#!/usr/bin/env python3
"""Extract a verified Local update source kit into private POSIX staging."""
import argparse
import fcntl
import io
import os
from pathlib import Path
import shutil
import signal
import stat
import struct
import sys
import tarfile
import tempfile
import zipfile
import zlib

if __package__:
    from . import verify_release as release
else:
    import verify_release as release


MAX_COMPRESSED_BYTES = 64 * 1024 * 1024
MAX_ENTRIES = 4096
MAX_ZIP_DIRECTORY_BYTES = 1024 * 1024
MAX_TAR_TRAILER_BYTES = 64 * 1024
MAX_PATH_DEPTH = 16
CHUNK_BYTES = 64 * 1024
TAR_BLOCK = b"\0" * tarfile.BLOCKSIZE
ZIP_FOOTER = struct.Struct("<4s4H2LH")


class ArchiveInput(io.RawIOBase):
    """Read through a private cursor without changing or owning the borrowed FD."""

    def __init__(self, descriptor, size):
        self.descriptor = descriptor
        self.size = size
        self.offset = 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.offset

    def seek(self, offset, whence=os.SEEK_SET):
        if whence == os.SEEK_CUR:
            offset += self.offset
        elif whence == os.SEEK_END:
            offset += self.size
        elif whence != os.SEEK_SET:
            raise ValueError("invalid archive seek")
        if offset < 0:
            raise OSError("archive seek before start")
        self.offset = offset
        return offset

    def readinto(self, target):
        length = min(len(target), self.size - self.offset)
        if length <= 0:
            return 0
        contents = os.pread(self.descriptor, length, self.offset)
        target[:len(contents)] = contents
        self.offset += len(contents)
        return len(contents)


class GzipInput(io.RawIOBase):
    """Bound each inflation call and require a single complete gzip member."""

    def __init__(self, archive):
        self.archive = archive
        self.decoder = zlib.decompressobj(wbits=31)

    def readable(self):
        return True

    def readinto(self, target):
        while len(target) and not self.decoder.eof:
            compressed = self.decoder.unconsumed_tail or self.archive.read(CHUNK_BYTES)
            if not compressed:
                raise ValueError("truncated gzip archive")
            data = self.decoder.decompress(compressed, len(target))
            if self.decoder.eof and (self.decoder.unused_data or self.archive.read(1)):
                raise ValueError("unexpected data after gzip member")
            if data:
                target[:len(data)] = data
                return len(data)
        return 0


class Stage:
    def __init__(self, root):
        self.root = root
        self.entries = set()
        self.paths = {}
        self.remaining = release.MAX_STAGED_TOTAL_BYTES

    def entry(self, name, size, directory):
        parts = release.staged_path_parts(name)
        if len(parts) > MAX_PATH_DEPTH or any(len(part) > 255 for part in parts):
            raise ValueError("staged path limit exceeded")
        if len(self.entries) >= MAX_ENTRIES:
            raise ValueError("archive entry limit exceeded")
        if name in self.entries:
            raise ValueError("duplicate archive entry")
        self.entries.add(name)
        limit = release.MAX_STAGED_MANIFEST_BYTES if name == release.MANIFEST else release.MAX_STAGED_FILE_BYTES
        if size < 0 or size > min(limit, self.remaining):
            raise ValueError("staged content byte limit exceeded")
        if directory and size:
            raise ValueError("archive directory contains data")
        self.remaining -= size
        for index in range(1, len(parts) + 1):
            path = "/".join(parts[:index])
            key = path.casefold()
            is_directory = index < len(parts) or directory
            record = (path, is_directory)
            if key in self.paths:
                if self.paths[key] != record:
                    raise ValueError("archive path collision")
            else:
                self.paths[key] = record
                if is_directory:
                    (self.root / path).mkdir(mode=0o700)
        return self.root / name

    @staticmethod
    def write(target, source, size):
        with open(target, "xb", opener=_open_private) as output:
            while size:
                chunk = source.read(min(size, CHUNK_BYTES))
                if not chunk:
                    raise ValueError("truncated archive entry")
                output.write(chunk)
                size -= len(chunk)


def _open_private(path, flags):
    return os.open(path, flags | os.O_NOFOLLOW, 0o600)


def _zip_directory(archive, size):
    start = size - ZIP_FOOTER.size
    if start < 0:
        raise ValueError("truncated ZIP footer")
    archive.seek(max(0, start - 20))
    tail = archive.read()
    marker, disk, directory_disk, disk_count, count, length, offset, comment = ZIP_FOOTER.unpack(tail[-22:])
    if marker != b"PK\x05\x06" or disk or directory_disk or disk_count != count or comment:
        raise ValueError("unsupported ZIP layout")
    if len(tail) == 42 and tail[:4] == b"PK\x06\x07":
        raise ValueError("ZIP64 is unsupported")
    if count > MAX_ENTRIES or length > MAX_ZIP_DIRECTORY_BYTES:
        raise ValueError("ZIP metadata limit exceeded")
    if offset + length != start:
        raise ValueError("invalid ZIP directory location")
    return count


def _extract_zip(archive, size, stage):
    expected = _zip_directory(archive, size)
    with zipfile.ZipFile(archive) as package:
        if len(package.infolist()) != expected:
            raise ValueError("ZIP entry count differs")
        for member in package.infolist():
            directory = member.is_dir()
            mode = stat.S_IFMT(member.external_attr >> 16)
            expected_mode = stat.S_IFDIR if directory else stat.S_IFREG
            name = member.orig_filename
            if (name != member.filename or mode not in (0, expected_mode)
                    or member.flag_bits & 1 or member.volume
                    or member.external_attr & (8 if directory else 24)
                    or member.extract_version > 20
                    or member.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                raise ValueError("unsupported ZIP entry")
            path = stage.entry(name.removesuffix("/") if directory else name, member.file_size, directory)
            with package.open(member) as source:
                if not directory:
                    stage.write(path, source, member.file_size)
                if source.read(1):
                    raise ValueError("unexpected ZIP entry content")


def _extract_tar(archive, stage):
    if archive.peek(4)[:4] != b"\x1f\x8b\x08\x00":
        raise ValueError("unsupported gzip header")
    with io.BufferedReader(GzipInput(archive)) as source:
        while (header := source.read(tarfile.BLOCKSIZE)) != TAR_BLOCK:
            if len(header) != tarfile.BLOCKSIZE:
                raise ValueError("truncated tar header")
            if (header[257:265] != tarfile.POSIX_MAGIC
                    or header[156:157] not in (tarfile.REGTYPE, tarfile.DIRTYPE)):
                raise ValueError("unsupported tar header")
            raw_name = header[:100].split(b"\0", 1)[0]
            if raw_name.endswith(b"//"):
                raise ValueError("invalid staged release path")
            member = tarfile.TarInfo.frombuf(header, encoding="ascii", errors="strict")
            if member.linkname:
                raise ValueError("unexpected tar link metadata")
            path = stage.entry(member.name, member.size, member.isdir())
            if member.isreg():
                stage.write(path, source, member.size)
                padding = -member.size % tarfile.BLOCKSIZE
                if source.read(padding) != TAR_BLOCK[:padding]:
                    raise ValueError("invalid tar entry padding")
        if source.read(tarfile.BLOCKSIZE) != TAR_BLOCK:
            raise ValueError("missing tar end marker")
        tail = source.read(MAX_TAR_TRAILER_BYTES + 1)
        if len(tail) > MAX_TAR_TRAILER_BYTES or tail.strip(b"\0"):
            raise ValueError("invalid tar trailer")


def stage_verified_kit(descriptor, format_name, stage_parent, expected_manifest_sha256):
    """Borrow an immutable native snapshot and return its verified kit directory."""
    if format_name not in ("zip", "tar.gz"):
        raise ValueError("unsupported Local update archive format")
    if not isinstance(expected_manifest_sha256, str) or not release.SHA256.fullmatch(expected_manifest_sha256):
        raise ValueError("invalid expected manifest digest")
    info = os.fstat(descriptor)
    if not stat.S_ISREG(info.st_mode) or fcntl.fcntl(descriptor, fcntl.F_GETFL) & os.O_ACCMODE != os.O_RDONLY:
        raise ValueError("archive descriptor must be read-only and regular")
    if not 0 < info.st_size <= MAX_COMPRESSED_BYTES:
        raise ValueError("archive compressed size limit exceeded")
    parent_info = stage_parent.lstat()
    if not stat.S_ISDIR(parent_info.st_mode) or parent_info.st_uid != os.geteuid() or parent_info.st_mode & 0o077:
        raise ValueError("staging parent must be a private directory owned by the installer")

    destination = None
    complete = False
    try:
        destination = Path(tempfile.mkdtemp(prefix="local-update-", dir=stage_parent.resolve(strict=True)))
        with io.BufferedReader(ArchiveInput(descriptor, info.st_size)) as archive:
            stage = Stage(destination)
            if format_name == "zip":
                _extract_zip(archive, info.st_size, stage)
            else:
                _extract_tar(archive, stage)
        release.verify(destination, expected_manifest_sha256=expected_manifest_sha256)
        complete = True
        return destination
    except (zipfile.BadZipFile, tarfile.HeaderError, struct.error, zlib.error) as exc:
        raise ValueError("invalid Local update archive") from exc
    finally:
        if destination is not None and not complete:
            shutil.rmtree(destination)


def _stop_staging(_signum, _frame):
    raise InterruptedError("staging interrupted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive-fd", type=int, required=True)
    parser.add_argument("--format", choices=("zip", "tar.gz"), required=True)
    parser.add_argument("--stage-parent", type=Path, required=True)
    parser.add_argument("--expected-manifest-sha256", required=True)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, _stop_staging)
    try:
        print(stage_verified_kit(args.archive_fd, args.format, args.stage_parent, args.expected_manifest_sha256))
    except (OSError, ValueError, RuntimeError, KeyboardInterrupt) as exc:
        print(f"Local update staging failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
