"""Exercise offline Desktop source preparation with real local Git objects."""
import base64
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "prepare_desktop_source.py"
SPEC = importlib.util.spec_from_file_location("prepare_desktop_source", SCRIPT)
PREPARE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PREPARE)


class DesktopSourcePreparationTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.donor = self.root / "donor objects"
        self.donor.mkdir()
        self.kit = self.root / "kit"
        self.destination = self.root / "prepared"
        self.manifest_dir = self.kit / "patches/stable-full"
        self.manifest_dir.mkdir(parents=True)
        # Prevent Git's apply --numstat from inheriting an enclosing checkout
        # when TMPDIR itself is inside a repository.
        subprocess.run(["git", "init", "-q", "--template=", str(self.kit)], check=True)
        self.patch_file = self.manifest_dir / "0001-stable-full.patch"
        self.git("init", "--template=")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        (self.donor / ".gitattributes").write_text("source.txt export-ignore\n")
        (self.donor / "source.txt").write_text("before\n")
        (self.donor / "unchanged.txt").write_text("unchanged donor content\n")
        self.git("add", ".")
        self.git("commit", "-m", "Pinned source")
        self.pin = self.git("rev-parse", "HEAD").decode().strip()

        (self.donor / "source.txt").write_text("patched\n")
        (self.donor / "new.txt").write_text("new file\n")
        self.git("add", ".")
        self.expected_tree = self.git("write-tree").decode().strip()
        self.patch = self.git("diff", "--cached", "--binary", "--full-index", self.pin)
        self.write_manifest()

        (self.donor / "source.txt").write_text("different current tip\n")
        (self.donor / "later.txt").write_text("unrelated later commit\n")
        self.git("add", ".")
        self.git("commit", "-m", "Current unrelated tip")
        (self.donor / "source.txt").write_text("dirty worktree\n")
        self.git("add", "source.txt")
        (self.donor / "untracked.txt").write_text("untracked donor content\n")

    def git(self, *args):
        return subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(self.donor), *args], stderr=subprocess.PIPE,
            env={**os.environ, "GIT_CONFIG_NOSYSTEM": "1",
                 "GIT_CONFIG_GLOBAL": os.devnull, "GIT_ALLOW_PROTOCOL": "file"},
        )

    def write_manifest(self, *, pin=None, patch=None, tree=None, files=None, asset_patch=None):
        patch = self.patch if patch is None else patch
        if files is None:
            tree = self.expected_tree if tree is None else tree
            paths = self.git("diff-tree", "--no-renames", "--name-only", "-r", "-z", self.pin, tree)
            files = []
            for path in os.fsdecode(paths).split("\0")[:-1]:
                row = {"path": path}
                for field, revision in (("before_sha256", self.pin), ("after_sha256", tree)):
                    try:
                        blob = self.git("cat-file", "blob", f"{revision}:{path}")
                    except subprocess.CalledProcessError:
                        row[field] = None
                    else:
                        row[field] = hashlib.sha256(blob).hexdigest()
                files.append(row)
        self.patch_file.write_bytes(patch)
        manifest = {
            "upstream_commit": self.pin if pin is None else pin,
            "patch_file": self.patch_file.relative_to(self.kit).as_posix(),
            "patch_sha256": hashlib.sha256(patch).hexdigest(),
            "files": files,
        }
        if asset_patch is not None:
            asset_file = self.manifest_dir / "desktop-assets.patch.gz"
            packed = gzip.compress(asset_patch, mtime=0)
            asset_file.write_bytes(packed)
            manifest.update(asset_patch_file=asset_file.relative_to(self.kit).as_posix(),
                            asset_patch_sha256=hashlib.sha256(packed).hexdigest())
        (self.manifest_dir / "manifest.json").write_text(json.dumps(manifest))

    def test_borrows_the_pinned_tree_without_copying_donor_state_or_history(self):
        donor_status = self.git("status", "--porcelain")
        donor_objects = self.git("count-objects", "-v")
        donor_index = self.donor / ".git/index"
        index_bytes = donor_index.read_bytes()
        donor_head = self.git("rev-parse", "HEAD")

        pin, tree = PREPARE.prepare(self.donor, self.destination, self.kit)

        self.assertEqual((pin, tree), (self.pin, self.expected_tree))
        self.assertEqual((self.destination / "source.txt").read_text(), "patched\n")
        self.assertEqual((self.destination / "new.txt").read_text(), "new file\n")
        self.assertFalse((self.destination / "later.txt").exists())
        self.assertFalse((self.destination / "untracked.txt").exists())
        self.assertFalse((self.destination / ".git").exists())
        self.assertEqual(self.git("status", "--porcelain"), donor_status)
        self.assertEqual(self.git("count-objects", "-v"), donor_objects)
        self.assertEqual(donor_index.read_bytes(), index_bytes)
        self.assertEqual(self.git("rev-parse", "HEAD"), donor_head)

    def test_registered_overlay_is_verified_against_the_stable_full_result(self):
        self.git("read-tree", self.expected_tree)
        (self.donor / "source.txt").write_text("overlaid\n")
        self.git("add", "source.txt")
        stacked_tree = self.git("write-tree").decode().strip()
        patch = self.git("diff", "--cached", "--full-index", self.expected_tree)
        overlay_path = self.kit / PREPARE.OVERLAY_MANIFEST
        overlay_path.parent.mkdir()
        patch_path = overlay_path.parent / "overlay.patch"
        patch_path.write_bytes(patch)
        overlay = {
            "upstream_commit": self.pin,
            "requires_manifest": PREPARE.MANIFEST.as_posix(),
            "patch_file": patch_path.relative_to(self.kit).as_posix(),
            "patch_sha256": hashlib.sha256(patch).hexdigest(),
            "files": [{
                "path": "source.txt",
                "before_sha256": hashlib.sha256(b"patched\n").hexdigest(),
                "after_sha256": hashlib.sha256(b"overlaid\n").hexdigest(),
            }],
        }
        overlay_path.write_text(json.dumps(overlay))
        with self.assertRaisesRegex(ValueError, "outside the release inventory"):
            PREPARE.prepare(self.donor, self.destination, self.kit)

        (self.kit / PREPARE.RELEASE_MANIFEST).write_text(json.dumps({
            "additional_patch_manifests": [PREPARE.OVERLAY_MANIFEST.as_posix()],
        }))
        pin, tree = PREPARE.prepare(self.donor, self.destination, self.kit)
        self.assertEqual((pin, tree), (self.pin, stacked_tree))
        self.assertEqual((self.destination / "source.txt").read_text(), "overlaid\n")
        self.assertEqual((self.destination / "new.txt").read_text(), "new file\n")

        overlay["files"][0]["before_sha256"] = hashlib.sha256(b"wrong bytes").hexdigest()
        overlay_path.write_text(json.dumps(overlay))
        rejected = self.root / "rejected"
        with self.assertRaisesRegex(ValueError, "base SHA-256 differs"):
            PREPARE.prepare(self.donor, rejected, self.kit)
        self.assertFalse(rejected.exists())

    def image_sidecar(self):
        icon = self.donor / "apps/desktop/assets/sample.png"
        icon.parent.mkdir(parents=True)
        icon.write_bytes(base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII="
        ))
        self.git("read-tree", self.expected_tree)
        self.git("add", "--", icon.relative_to(self.donor).as_posix())
        tree = self.git("write-tree").decode().strip()
        asset_patch = self.git("diff", "--cached", "--binary", "--full-index", self.expected_tree)
        self.assertIn(b"GIT binary patch", asset_patch)
        return icon, tree, asset_patch

    def test_verified_asset_sidecar_preserves_exact_tree_and_manual_patch(self):
        # The kit can itself be nested below a different Git checkout.
        subprocess.run(["git", "init", "--template=", str(self.root)], check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        icon, tree, asset_patch = self.image_sidecar()
        self.write_manifest(tree=tree, asset_patch=asset_patch)

        self.assertEqual(PREPARE.prepare(self.donor, self.destination, self.kit), (self.pin, tree))
        self.assertEqual((self.destination / icon.relative_to(self.donor)).read_bytes(), icon.read_bytes())
        manifest = json.loads((self.manifest_dir / "manifest.json").read_text())
        alias = self.root / "kit alias"
        alias.symlink_to(self.kit.resolve(), target_is_directory=True)
        for kit in (self.kit, alias):
            with self.subTest(kit=kit):
                self.assertEqual(PREPARE.read_release_patch(kit, manifest), self.patch + asset_patch)

    def test_asset_sidecar_refuses_an_external_symlink_through_a_kit_alias(self):
        _, tree, asset_patch = self.image_sidecar()
        self.write_manifest(tree=tree, asset_patch=asset_patch)
        manifest = json.loads((self.manifest_dir / "manifest.json").read_text())
        packed = self.kit / manifest["asset_patch_file"]
        outside = self.root / "outside-assets.patch.gz"
        packed.rename(outside)
        packed.symlink_to(outside.resolve())

        alias = self.root / "kit alias"
        alias.symlink_to(self.kit.resolve(), target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "^asset patch is outside the kit$"):
            PREPARE.read_release_patch(alias, manifest)

    def test_asset_sidecar_refuses_text_hunks_even_with_matching_hash(self):
        self.write_manifest(asset_patch=self.patch)
        with self.assertRaisesRegex(ValueError, "binary Desktop images"):
            PREPARE.prepare(self.donor, self.destination, self.kit)
        self.assertFalse(self.destination.exists())

    def test_asset_sidecar_refuses_tampering(self):
        _, tree, asset_patch = self.image_sidecar()
        self.write_manifest(tree=tree, asset_patch=asset_patch)
        packed = self.manifest_dir / "desktop-assets.patch.gz"
        packed.write_bytes(packed.read_bytes() + b"tampered")
        with self.assertRaisesRegex(ValueError, "asset patch SHA-256"):
            PREPARE.prepare(self.donor, self.destination, self.kit)
        self.assertFalse(self.destination.exists())

    def test_accepts_a_local_bare_store(self):
        bare = self.root / "bare.git"
        self.git("clone", "--bare", "--no-hardlinks", str(self.donor), str(bare))
        self.assertEqual(
            PREPARE.prepare(bare, self.destination, self.kit),
            (self.pin, self.expected_tree),
        )

    def test_accepts_a_self_contained_local_bundle(self):
        bundle = self.root / "upstream objects.bundle"
        self.git("bundle", "create", str(bundle), "--all")
        bundle_bytes = bundle.read_bytes()
        before = set(self.root.iterdir())

        self.assertEqual(
            PREPARE.prepare(bundle, self.destination, self.kit),
            (self.pin, self.expected_tree),
        )
        self.assertEqual((self.destination / "source.txt").read_text(), "patched\n")
        self.assertEqual((self.destination / "unchanged.txt").read_text(), "unchanged donor content\n")
        self.assertEqual(set(path.name for path in self.destination.iterdir()),
                         {".gitattributes", "source.txt", "unchanged.txt", "new.txt"})
        self.assertEqual(bundle.read_bytes(), bundle_bytes)
        self.assertEqual(set(self.root.iterdir()), before | {self.destination})

    def test_wrong_bundle_pin_leaves_no_output(self):
        bundle = self.root / "upstream.bundle"
        self.git("bundle", "create", str(bundle), "--all")
        self.write_manifest(pin="a" * 40)
        before = set(self.root.iterdir())

        with self.assertRaisesRegex(ValueError, "pinned upstream commit"):
            PREPARE.prepare(bundle, self.destination, self.kit)
        self.assertEqual(set(self.root.iterdir()), before)

    def test_bundle_with_missing_prerequisites_leaves_no_output(self):
        bundle = self.root / "incremental.bundle"
        self.git("bundle", "create", str(bundle), f"{self.pin}..HEAD")
        bundle_bytes = bundle.read_bytes()
        before = set(self.root.iterdir())

        with self.assertRaisesRegex(ValueError, "self-contained local Git bundle"):
            PREPARE.prepare(bundle, self.destination, self.kit)
        self.assertEqual(bundle.read_bytes(), bundle_bytes)
        self.assertEqual(set(self.root.iterdir()), before)

    def test_cli_prints_the_exact_source_identity(self):
        script = self.kit / "scripts" / SCRIPT.name
        script.parent.mkdir()
        script.write_bytes(SCRIPT.read_bytes())
        result = subprocess.run(
            [sys.executable, "-B", str(script), str(self.donor), str(self.destination)],
            check=True, capture_output=True, text=True,
        )
        self.assertEqual(result.stdout.splitlines()[-2:],
                         [f"Pinned commit {self.pin}", f"Patched tree {self.expected_tree}"])
        self.assertTrue((self.destination / "source.txt").is_file())

    def test_materializes_exact_blob_bytes_without_checkout_conversions(self):
        attributes = (
            b"source.txt export-ignore text eol=crlf ident\n"
            b"encoded.txt text working-tree-encoding=UTF-16LE\n"
        )
        (self.donor / ".gitattributes").write_bytes(attributes)
        source = self.donor / "source.txt"
        source.write_bytes(b"before $Id$\n")
        self.git("add", ".gitattributes", "source.txt")
        self.git("commit", "-m", "Pinned source with checkout attributes")
        self.pin = self.git("rev-parse", "HEAD").decode().strip()

        source.write_bytes(b"patched $Id$\n")
        (self.donor / "encoded.txt").write_bytes("encoded\n".encode("utf-16le"))
        self.git("add", "source.txt", "encoded.txt")
        patched_tree = self.git("write-tree").decode().strip()
        self.write_manifest(tree=patched_tree, patch=self.git("diff", "--cached", "--binary", "--full-index", self.pin))

        self.assertEqual(PREPARE.prepare(self.donor, self.destination, self.kit), (self.pin, patched_tree))
        for filename in (".gitattributes", "source.txt", "encoded.txt"):
            with self.subTest(filename=filename):
                expected = self.git("cat-file", "blob", f"{patched_tree}:{filename}")
                self.assertEqual((self.destination / filename).read_bytes(), expected)

    def windows_patch_manifest(self, path, before_eol, after_eol, *, text="text"):
        self.git("reset", "--hard", self.pin)
        attributes = self.donor / ".gitattributes"
        script = self.donor / path
        script.parent.mkdir(parents=True, exist_ok=True)
        attributes.write_text(f"{path} {text} eol={before_eol}\n")
        script.write_bytes(b"before\n")
        self.git("add", ".gitattributes", path)
        self.git("commit", "-m", "Pinned updater with checkout attributes")
        self.pin = self.git("rev-parse", "HEAD").decode().strip()
        attributes.write_text(f"{path} {text} eol={after_eol}\n")
        script.write_bytes(b"after\n")
        self.git("add", ".gitattributes", path)
        tree = self.git("write-tree").decode().strip()
        self.write_manifest(tree=tree, patch=self.git("diff", "--cached", "--binary", "--full-index", self.pin))
        manifest_path = self.manifest_dir / "manifest.json"
        return tree, manifest_path, json.loads(manifest_path.read_text())

    def test_legacy_windows_crlf_hash_keeps_prepared_blob_raw(self):
        path = "scripts/desktop-update/windows.ps1"
        original_pin = self.pin
        for side, before_eol, after_eol, legacy_bytes in (
            ("before", "crlf", "lf", b"before\r\n"),
            ("after", "lf", "crlf", b"after\r\n"),
        ):
            with self.subTest(side=side):
                self.pin = original_pin
                tree, manifest_path, manifest = self.windows_patch_manifest(path, before_eol, after_eol)
                target = next(row for row in manifest["files"] if row["path"] == path)
                target[f"{side}_sha256"] = hashlib.sha256(legacy_bytes).hexdigest()
                manifest_path.write_text(json.dumps(manifest))
                # Neither a dirty donor attribute nor donor Git config governs the patch tree.
                (self.donor / ".gitattributes").write_text(f"{path} -text eol=lf\n")
                self.git("config", "core.autocrlf", "false")

                destination = self.root / f"prepared-{side}"
                self.assertEqual(PREPARE.prepare(self.donor, destination, self.kit), (self.pin, tree))
                self.assertEqual((destination / path).read_bytes(), b"after\n")
                self.assertEqual((destination / ".gitattributes").read_text(), f"{path} text eol={after_eol}\n")

    def test_legacy_crlf_hash_requires_exact_path_attributes_and_digest(self):
        path = "scripts/desktop-update/windows.ps1"
        original_pin = self.pin
        for name, target_path, eol, attribute, content in (
            ("other-path", "scripts/desktop-update/other.ps1", "crlf", "text", b"before\r\n"),
            ("wrong-eol", path, "lf", "text", b"before\r\n"),
            ("unset-text", path, "crlf", "-text", b"before\r\n"),
            ("wrong-digest", path, "crlf", "text", b"different\r\n"),
        ):
            with self.subTest(case=name):
                self.pin = original_pin
                _, manifest_path, manifest = self.windows_patch_manifest(target_path, eol, eol, text=attribute)
                target = next(row for row in manifest["files"] if row["path"] == target_path)
                target["before_sha256"] = hashlib.sha256(content).hexdigest()
                manifest_path.write_text(json.dumps(manifest))
                # Worktree attrs must never rescue an ineligible pinned blob.
                (self.donor / ".gitattributes").write_text(f"{target_path} text eol=crlf\n")
                before = set(self.root.iterdir())
                with self.assertRaisesRegex(ValueError, "base SHA-256 differs"):
                    PREPARE.prepare(self.donor, self.root / f"refused-{name}", self.kit)
                self.assertEqual(set(self.root.iterdir()), before)

    def test_crlf_checksum_preserves_crlf_split_across_read_chunks(self):
        prefix = b"x" * (64 * 1024 - 1)
        raw = prefix + b"\r\nbare\ntrailing\r"
        source = self.root / "blob"
        source.write_bytes(raw)
        oid = self.git("hash-object", "-w", "--no-filters", str(source)).decode().strip()
        command, env = PREPARE.git_invocation(self.donor, "cat-file", "--batch")
        with subprocess.Popen(command, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as batch:
            self.assertEqual(PREPARE.hash_blob(batch, oid), hashlib.sha256(raw).hexdigest())
            self.assertEqual(PREPARE.hash_blob(batch, oid, checkout_crlf=True),
                             hashlib.sha256(prefix + b"\r\nbare\r\ntrailing\r").hexdigest())
            batch.stdin.close()
            self.assertEqual(batch.wait(timeout=3), 0)

    def test_missing_pin_leaves_no_checkout_or_temporary_store(self):
        self.write_manifest(pin="a" * 40)
        before = set(self.root.iterdir())
        with self.assertRaisesRegex(ValueError, "pinned upstream commit"):
            PREPARE.prepare(self.donor, self.destination, self.kit)
        self.assertEqual(set(self.root.iterdir()), before)

    def test_missing_unchanged_blob_cannot_publish_a_partial_checkout(self):
        blob = self.git("rev-parse", f"{self.pin}:unchanged.txt").decode().strip()
        (self.donor / ".git/objects" / blob[:2] / blob[2:]).unlink()
        before = set(self.root.iterdir())

        with self.assertRaisesRegex(ValueError, "cannot write the patched tree"):
            PREPARE.prepare(self.donor, self.destination, self.kit)
        self.assertEqual(set(self.root.iterdir()), before)

    def test_refuses_changed_patch_and_incompatible_patch(self):
        self.patch_file.write_bytes(self.patch + b"changed")
        with self.assertRaisesRegex(ValueError, "patch SHA-256"):
            PREPARE.prepare(self.donor, self.destination, self.kit)
        self.assertFalse(self.destination.exists())

        self.write_manifest(patch=self.patch.replace(b"-before\n", b"-different\n"))
        before = set(self.root.iterdir())
        with self.assertRaisesRegex(ValueError, "cannot apply"):
            PREPARE.prepare(self.donor, self.destination, self.kit)
        self.assertEqual(set(self.root.iterdir()), before)

    def test_target_manifest_mismatch_leaves_no_output(self):
        manifest = json.loads((self.manifest_dir / "manifest.json").read_text())
        new, changed = sorted(manifest["files"], key=lambda row: row["path"])
        cases = (
            ("missing", [new], "target paths differ"),
            ("extra", [new, changed, {**new, "path": "unchanged.txt"}], "target paths differ"),
            ("duplicate", [new, changed, new], "duplicate.*target"),
            ("base", [new, {**changed, "before_sha256": "0" * 64}], "base SHA-256 differs"),
            ("patched", [new, {**changed, "after_sha256": "0" * 64}], "patched SHA-256 differs"),
            ("expected-present", [{**new, "before_sha256": "0" * 64}, changed], "base SHA-256 differs"),
            ("expected-absent", [new, {**changed, "after_sha256": None}], "patched SHA-256 differs"),
        )
        for name, files, diagnostic in cases:
            with self.subTest(name=name):
                self.write_manifest(files=files)
                before = set(self.root.iterdir())
                with self.assertRaisesRegex(ValueError, diagnostic):
                    PREPARE.prepare(self.donor, self.root / f"prepared-{name}", self.kit)
                self.assertEqual(set(self.root.iterdir()), before)

    def test_accepts_rename_deletion_and_mode_changes(self):
        self.git("reset", "--hard", self.pin)
        renamed = "source moved\nstill source.txt"
        self.git("mv", "source.txt", renamed)
        self.git("rm", ".gitattributes")
        self.git("update-index", "--chmod=+x", "unchanged.txt")
        binary = bytes(range(256)) * 513
        (self.donor / "binary data.txt").write_bytes(binary)
        resources = self.donor / "resources"
        resources.mkdir()
        (resources / "item").write_text("resource\n")
        (self.donor / "resources-link").symlink_to("resources", target_is_directory=True)
        self.git("add", "binary data.txt", "resources", "resources-link")
        tree = self.git("write-tree").decode().strip()
        self.write_manifest(tree=tree, patch=self.git("diff", "--cached", "--binary", "--full-index", "-M", self.pin))

        self.assertEqual(PREPARE.prepare(self.donor, self.destination, self.kit), (self.pin, tree))
        self.assertEqual((self.destination / renamed).read_bytes(), b"before\n")
        self.assertEqual((self.destination / "binary data.txt").read_bytes(), binary)
        self.assertEqual(os.readlink(self.destination / "resources-link"), "resources")
        self.assertFalse((self.destination / "source.txt").exists())
        self.assertFalse((self.destination / ".gitattributes").exists())
        self.assertTrue((self.destination / "unchanged.txt").stat().st_mode & 0o100)

    def test_checkout_preserves_distinct_git_directory_names(self):
        self.git("reset", "--hard", self.pin)
        for path, original in (("Source/main.txt", "source.txt"), ("source/helper.txt", "unchanged.txt")):
            blob = self.git("rev-parse", f"{self.pin}:{original}").decode().strip()
            self.git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}")
        tree = self.git("write-tree").decode().strip()
        self.write_manifest(tree=tree, patch=self.git("diff", "--cached", "--binary", "--full-index", self.pin))

        (self.root / "Case-Probe").touch()
        before = set(self.root.iterdir())
        if (self.root / "case-probe").exists():
            with self.assertRaisesRegex(ValueError, "materialized paths differ from the patched Git tree"):
                PREPARE.prepare(self.donor, self.destination, self.kit)
            self.assertEqual(set(self.root.iterdir()), before)
        else:
            self.assertEqual(PREPARE.prepare(self.donor, self.destination, self.kit), (self.pin, tree))
            self.assertEqual((self.destination / "Source/main.txt").read_text(), "before\n")
            self.assertEqual((self.destination / "source/helper.txt").read_text(), "unchanged donor content\n")

    def test_checkout_scan_error_leaves_no_output(self):
        entries = os.scandir
        before = set(self.root.iterdir())

        def fail_once(path):
            if isinstance(path, (str, Path)) and Path(path).name == "source":
                scan.side_effect = entries
                raise PermissionError("fixture checkout directory is unreadable")
            return entries(path)

        with patch.object(PREPARE.os, "scandir", side_effect=fail_once) as scan:
            with self.assertRaisesRegex(ValueError, "cannot enumerate materialized Desktop source"):
                PREPARE.prepare(self.donor, self.destination, self.kit)
        self.assertEqual(set(self.root.iterdir()), before)

    def test_existing_destination_is_never_replaced(self):
        self.destination.mkdir()
        protected = self.destination / "keep.txt"
        protected.write_text("keep me\n")

        with self.assertRaisesRegex(ValueError, "destination already exists"):
            PREPARE.prepare(self.donor, self.destination, self.kit)
        self.assertEqual(protected.read_text(), "keep me\n")
