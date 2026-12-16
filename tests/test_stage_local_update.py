"""Exercise the Local update staging boundary with synthetic source kits."""
import errno
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import warnings
import zipfile

from scripts import stage_local_update as stage


class StageLocalUpdateTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.parent = self.root / "staging"
        self.parent.mkdir(mode=0o700)
        self.installed = self.root / "installed.txt"
        self.installed.write_text("Current installation")
        self.files = {
            "docs/guide.md": b"# Guide\n",
            "patches/stable.patch": b"fixture patch\n",
        }
        self.files["patches/manifest.json"] = json.dumps({
            "patch_file": "patches/stable.patch",
            "patch_sha256": self.sha(self.files["patches/stable.patch"]),
        }).encode()
        self.files["RELEASE-MANIFEST.json"] = json.dumps({
            "files": [{"path": name, "sha256": self.sha(data)} for name, data in self.files.items()],
        }).encode()
        self.digest = self.sha(self.files["RELEASE-MANIFEST.json"])
        self.entries = [(name, data, "file") for name, data in self.files.items()]

    @staticmethod
    def sha(data):
        return hashlib.sha256(data).hexdigest()

    def archive_bytes(self, kind, entries):
        output = io.BytesIO()
        if kind == "zip":
            with warnings.catch_warnings(), zipfile.ZipFile(output, "w") as archive:
                warnings.filterwarnings("ignore", message=r"^Duplicate name:", category=UserWarning)
                for name, data, member_kind in entries:
                    info = zipfile.ZipInfo(name)
                    info.create_system = 3
                    info.external_attr = ({
                        "file": stat.S_IFREG, "directory": stat.S_IFDIR, "link": stat.S_IFLNK,
                    }[member_kind] | 0o7777) << 16
                    archive.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
            return output.getvalue()
        with tarfile.open(fileobj=output, mode="w", format=tarfile.USTAR_FORMAT) as archive:
            for name, data, member_kind in entries:
                info = tarfile.TarInfo(name)
                info.mode = 0o7777
                info.type = {
                    "file": tarfile.REGTYPE, "directory": tarfile.DIRTYPE,
                    "link": tarfile.SYMTYPE, "hardlink": tarfile.LNKTYPE,
                    "fifo": tarfile.FIFOTYPE, "pax": tarfile.XGLTYPE,
                }[member_kind]
                info.size = len(data)
                if member_kind in {"link", "hardlink"}:
                    info.linkname = "docs/guide.md"
                archive.addfile(info, io.BytesIO(data))
        return gzip.compress(output.getvalue(), mtime=0)

    def stage_bytes(self, kind, data, expected=None):
        archive_path = self.root / "snapshot"
        archive_path.write_bytes(data)
        with archive_path.open("rb") as archive:
            return stage.stage_verified_kit(
                archive.fileno(), kind, self.parent, self.digest if expected is None else expected,
            )

    def assert_clean(self):
        self.assertEqual(list(self.parent.iterdir()), [])
        self.assertEqual(self.installed.read_text(), "Current installation")

    def test_both_formats_stage_exact_kit_with_owner_only_modes(self):
        for kind in ("zip", "tar.gz"):
            with self.subTest(kind=kind):
                entries = [*self.entries, ("docs/", b"", "directory")]
                directory = self.stage_bytes(kind, self.archive_bytes(kind, entries))
                self.assertEqual(directory.parent, self.parent.resolve())
                self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o700)
                self.assertEqual(stat.S_IMODE((directory / "docs").stat().st_mode), 0o700)
                self.assertEqual((directory / "docs/guide.md").read_bytes(), b"# Guide\n")
                self.assertEqual(stat.S_IMODE((directory / "docs/guide.md").stat().st_mode), 0o600)
                self.assertEqual(self.installed.read_text(), "Current installation")

    def test_malformed_manifests_refuse_and_clean_up_both_formats(self):
        name = "RELEASE-MANIFEST.json"
        for kind in ("zip", "tar.gz"):
            for target in (name, "patches/manifest.json"):
                with self.subTest(kind=kind, target=target):
                    files = dict(self.files)
                    files[target] = b"[]"
                    if target != name:
                        inventory = json.loads(files[name])
                        row = next(row for row in inventory["files"] if row["path"] == target)
                        row["sha256"] = self.sha(files[target])
                        files[name] = json.dumps(inventory).encode()
                    entries = [(path, data, "file") for path, data in files.items()]
                    with self.assertRaisesRegex(ValueError, "manifest must be an object"):
                        self.stage_bytes(kind, self.archive_bytes(kind, entries), self.sha(files[name]))
                    self.assert_clean()

    def test_unlinked_readonly_fd_preserves_borrowed_offset_and_lifetime(self):
        for kind in ("zip", "tar.gz"):
            with self.subTest(kind=kind):
                data = self.archive_bytes(kind, self.entries)
                snapshot = self.root / "snapshot"
                snapshot.write_bytes(data)
                with snapshot.open("rb", buffering=0) as archive:
                    snapshot.unlink()
                    snapshot.write_bytes(b"Other bytes")
                    archive.seek(9)
                    directory = stage.stage_verified_kit(archive.fileno(), kind, self.parent, self.digest)
                    self.assertEqual(archive.tell(), 9)
                    self.assertEqual(archive.read(4), data[9:13])
                    self.assertEqual((directory / "docs/guide.md").read_bytes(), self.files["docs/guide.md"])

    def test_inherited_fd_works_through_cli(self):
        archive_path = self.root / "snapshot"
        archive_path.write_bytes(self.archive_bytes("zip", self.entries))
        with archive_path.open("rb") as archive:
            result = subprocess.run([
                sys.executable, "-B", str(Path(stage.__file__)),
                "--archive-fd", str(archive.fileno()), "--format", "zip",
                "--stage-parent", str(self.parent), "--expected-manifest-sha256", self.digest,
            ], pass_fds=(archive.fileno(),), capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((Path(result.stdout.strip()) / "RELEASE-MANIFEST.json").is_file())

    def test_writable_descriptor_is_refused(self):
        archive_path = self.root / "snapshot"
        with archive_path.open("w+b") as archive:
            archive.write(self.archive_bytes("zip", self.entries))
            archive.flush()
            with self.assertRaisesRegex(ValueError, "read-only"):
                stage.stage_verified_kit(archive.fileno(), "zip", self.parent, self.digest)
        self.assert_clean()

    def test_parent_must_be_owner_only_and_cannot_be_a_symlink(self):
        archive_path = self.root / "snapshot"
        archive_path.write_bytes(self.archive_bytes("zip", self.entries))
        alias = self.root / "alias"
        alias.symlink_to(self.parent, target_is_directory=True)
        self.parent.chmod(0o755)
        with archive_path.open("rb") as archive:
            for directory in (self.parent, alias):
                with self.subTest(directory=directory), self.assertRaisesRegex(ValueError, "private directory"):
                    stage.stage_verified_kit(archive.fileno(), "zip", directory, self.digest)
        self.assert_clean()

    def test_unsafe_names_collisions_and_file_ancestors_are_refused(self):
        names = ("../outside.md", "/absolute.md", "docs//extra.md", "docs/./extra.md",
                 "docs\\extra.md", "docs/Guide.md", "Docs/extra.md", "docs/guide.md",
                 "docs/guide.md/nested.md", ".git/config")
        for kind in ("zip", "tar.gz"):
            for name in names:
                with self.subTest(kind=kind, name=name):
                    data = self.archive_bytes(kind, [*self.entries, (name, b"fixture", "file")])
                    with self.assertRaises(ValueError):
                        self.stage_bytes(kind, data)
                    self.assert_clean()
        self.assertFalse((self.root / "outside.md").exists())

    def test_link_and_special_members_are_refused(self):
        for kind, types in (("zip", ("link",)), ("tar.gz", ("link", "hardlink", "fifo", "pax"))):
            for entry_type in types:
                with self.subTest(kind=kind, entry_type=entry_type):
                    data = self.archive_bytes(kind, [*self.entries, ("extra.md", b"", entry_type)])
                    with self.assertRaises(ValueError):
                        self.stage_bytes(kind, data)
                    self.assert_clean()

    def test_nonempty_directory_and_duplicate_directory_are_refused(self):
        for kind in ("zip", "tar.gz"):
            for entries in (
                [("docs/", b"data", "directory")],
                [("docs/", b"", "directory"), ("docs/", b"", "directory")],
            ):
                with self.subTest(kind=kind, entries=entries):
                    data = self.archive_bytes(kind, [*self.entries, *entries])
                    with self.assertRaises(ValueError):
                        self.stage_bytes(kind, data)
                    self.assert_clean()

    def test_file_count_and_input_output_limits_are_enforced(self):
        for kind in ("zip", "tar.gz"):
            data = self.archive_bytes(kind, self.entries)
            limits = (("MAX_COMPRESSED_BYTES", len(data) - 1), ("MAX_ENTRIES", 2),
                      ("MAX_STAGED_FILE_BYTES", len(self.files["patches/manifest.json"]) - 1),
                      ("MAX_STAGED_MANIFEST_BYTES", len(self.files["RELEASE-MANIFEST.json"]) - 1),
                      ("MAX_STAGED_TOTAL_BYTES", sum(map(len, self.files.values())) - 1))
            for limit, value in limits:
                limits_module = stage if limit in {"MAX_ENTRIES", "MAX_COMPRESSED_BYTES"} else stage.release
                with self.subTest(kind=kind, limit=limit), patch.object(limits_module, limit, value):
                    with self.assertRaisesRegex(ValueError, "limit"):
                        self.stage_bytes(kind, data)
                    self.assert_clean()

    def test_zip_metadata_limit_precedes_stdlib_directory_parse(self):
        data = self.archive_bytes("zip", self.entries)
        with (patch.object(stage, "MAX_ZIP_DIRECTORY_BYTES", 16),
              patch.object(stage.zipfile, "ZipFile", side_effect=AssertionError("ZIP parser reached"))):
            with self.assertRaisesRegex(ValueError, "metadata limit"):
                self.stage_bytes("zip", data)
        self.assert_clean()

    def test_zip_multidisk_and_unsupported_compression_are_refused(self):
        data = bytearray(self.archive_bytes("zip", self.entries))
        data[-18] = 1
        unsupported = io.BytesIO()
        with zipfile.ZipFile(unsupported, "w", compression=zipfile.ZIP_BZIP2) as archive:
            for name, content in self.files.items():
                archive.writestr(name, content)
        for payload in (bytes(data), unsupported.getvalue()):
            with self.subTest(size=len(payload)), self.assertRaises(ValueError):
                self.stage_bytes("zip", payload)
            self.assert_clean()

    def test_tar_requires_complete_single_gzip_stream_and_zero_trailer(self):
        data = self.archive_bytes("tar.gz", self.entries)
        for candidate in (data[:-4], data + gzip.compress(b"", mtime=0),
                          gzip.compress(gzip.decompress(data) + b"extra", mtime=0)):
            with self.subTest(size=len(candidate)), self.assertRaises(ValueError):
                self.stage_bytes("tar.gz", candidate)
            self.assert_clean()

    def test_tampered_or_unlisted_payload_and_missing_inventory_leave_no_stage(self):
        for kind in ("zip", "tar.gz"):
            modified = [(name, b"Changed" if name == "docs/guide.md" else data, member)
                        for name, data, member in self.entries]
            candidates = (
                (self.entries, "0" * 64), (modified, self.digest),
                (self.entries[:-1], self.digest), ([*self.entries, ("extra.md", b"x", "file")], self.digest),
            )
            for entries, digest in candidates:
                with self.subTest(kind=kind, size=len(entries)), self.assertRaises((ValueError, FileNotFoundError)):
                    self.stage_bytes(kind, self.archive_bytes(kind, entries), digest)
                self.assert_clean()

    def test_interrupted_verification_removes_staged_bytes(self):
        data = self.archive_bytes("tar.gz", self.entries)

        def interrupt(root, **_kwargs):
            self.assertTrue((root / "docs/guide.md").is_file())
            raise InterruptedError("Synthetic cancellation")

        with patch.object(stage.release, "verify", side_effect=interrupt), self.assertRaises(InterruptedError):
            self.stage_bytes("tar.gz", data)
        self.assert_clean()

    def test_disk_failure_removes_only_new_stage(self):
        existing_stage = self.parent / "existing"
        existing_stage.mkdir()
        retained = existing_stage / "retained"
        retained.write_text("Do not touch")
        real_open = os.open

        def no_space(path, flags, *args, **kwargs):
            if flags & os.O_CREAT and os.fspath(path).endswith("stable.patch"):
                raise OSError(errno.ENOSPC, "Synthetic disk full")
            return real_open(path, flags, *args, **kwargs)

        data = self.archive_bytes("zip", self.entries)
        with patch.object(stage.os, "open", side_effect=no_space), self.assertRaises(OSError) as failure:
            self.stage_bytes("zip", data)
        self.assertEqual(failure.exception.errno, errno.ENOSPC)
        self.assertEqual(list(self.parent.iterdir()), [existing_stage])
        self.assertEqual(retained.read_text(), "Do not touch")
