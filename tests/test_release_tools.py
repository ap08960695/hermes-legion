"""Behavior checks use disposable repositories only; no Hermes or model imports."""
import base64
import gzip
import hashlib
import importlib.util
import json
import os
import re
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


checkout = load("verify_checkout")
release = load("verify_release")


class OverlayWiringTests(unittest.TestCase):
    """V36: stable-full ships only together with stable-overlay."""
    FULL = {"patch_file": "patches/stable-full/0001-stable-full.patch"}
    OVERLAY = {"patch_file": "patches/stable-overlay/0001-stable-overlay.patch"}

    def test_full_alone_is_refused_even_with_wiring_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            for phase in ("base", "installed"):
                with self.assertRaises(ValueError):
                    checkout.require_overlay(Path(tmp), [self.FULL], phase)

    def test_installed_main_ts_must_carry_the_overlay_wiring(self):
        with tempfile.TemporaryDirectory() as tmp:
            main = Path(tmp) / checkout.MAIN_TS
            main.parent.mkdir(parents=True)
            main.write_text("registerTerminalIpc({})\n")
            with self.assertRaises(ValueError):
                checkout.require_overlay(Path(tmp), [self.FULL, self.OVERLAY], "installed")
            main.write_text("\n".join(checkout.OVERLAY_WIRING))
            checkout.require_overlay(Path(tmp), [self.FULL, self.OVERLAY], "installed")

    def test_layer_free_manifests_are_not_affected(self):
        checkout.require_overlay(Path("/nonexistent"), [{"files": []}], "installed")

    def test_documented_gates_never_check_stable_full_alone(self):
        # Every gate a doc tells the operator to run must pass require_overlay.
        for doc in sorted((ROOT / "docs").glob("*.md")):
            text = doc.read_text(encoding="utf-8")
            for name, value in re.findall(r'^(\w+)="([^"\n]*)"$', text, re.M):
                text = text.replace(f'"${name}"', value)
            for command in re.split(r"(?<!\\)\n", text):
                if ("verify_checkout.py" in command or "legion_doctor.py" in command) \
                        and "stable-full/manifest.json" in command:
                    self.assertIn("stable-overlay/manifest.json", command, f"{doc.name}: {command}")

    def test_overlay_patch_adds_what_stable_full_lacks(self):
        full = (ROOT / "patches/stable-full/0001-stable-full.patch").read_text(errors="replace")
        over = (ROOT / "patches/stable-overlay/0001-stable-overlay.patch").read_text(errors="replace")
        for marker in checkout.OVERLAY_WIRING:
            self.assertTrue(any(l.startswith("+") and marker in l for l in over.splitlines()), marker)
        self.assertFalse(any(l.startswith("+") and "protocol.handle(PREVIEW_PROTOCOL" in l
                             for l in full.splitlines()))


class CheckoutTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-q", "--initial-branch=main")
        (self.root / "module.py").write_text("result = 1\n")
        self.git("add", "module.py")
        self.git("-c", "user.name=Hermes Legion", "-c",
                 "user.email=hermes-legion@users.noreply.github.com", "commit", "-qm", "Fixture")
        self.manifest = {"upstream_commit": self.git("rev-parse", "HEAD"), "files": [
            {"path": "module.py", "before_sha256": self.sha("result = 1\n"),
             "after_sha256": self.sha("result = 2\n")},
            {"path": "new.py", "before_sha256": None, "after_sha256": self.sha("new = True\n")},
        ]}

    def git(self, *args):
        return subprocess.check_output(["git", "--no-optional-locks", "-C", str(self.root), *args],
                                       text=True, stderr=subprocess.DEVNULL).strip()

    @staticmethod
    def sha(value):
        return hashlib.sha256(value.encode()).hexdigest()

    def test_clean_base_and_exact_installed_bytes(self):
        self.assertEqual(checkout.verify(self.root, self.manifest, "base"), 2)
        (self.root / "module.py").write_text("result = 2\n")
        (self.root / "new.py").write_text("new = True\n")
        self.assertEqual(checkout.verify(self.root, self.manifest, "installed"), 2)

    def test_layer_stack_uses_first_base_and_last_installed_image(self):
        overlay = {"upstream_commit": self.manifest["upstream_commit"], "files": [
            {"path": "module.py", "before_sha256": self.sha("result = 2\n"),
             "after_sha256": self.sha("result = 3\n")},
            {"path": "layer.py", "before_sha256": None, "after_sha256": self.sha("layer = True\n")},
        ]}
        stack = [self.manifest, overlay]
        self.assertEqual(checkout.verify(self.root, stack, "base"), 3)
        (self.root / "module.py").write_text("result = 2\n")
        (self.root / "new.py").write_text("new = True\n")
        self.assertEqual(checkout.verify(self.root, self.manifest, "installed"), 2)
        with self.assertRaises(ValueError):
            checkout.verify(self.root, stack, "installed")
        (self.root / "module.py").write_text("result = 3\n")
        (self.root / "layer.py").write_text("layer = True\n")
        self.assertEqual(checkout.verify(self.root, stack, "installed"), 3)
        with self.assertRaises(ValueError):
            checkout.verify(self.root, self.manifest, "installed")
        with self.assertRaises(ValueError):
            checkout.verify(self.root, [self.manifest, dict(overlay, upstream_commit="0" * 40)], "installed")
        broken = dict(overlay, files=[
            dict(overlay["files"][0], before_sha256=self.sha("incorrect intermediate image")), overlay["files"][1],
        ])
        with self.assertRaisesRegex(ValueError, "layers do not match"):
            checkout.verify(self.root, [self.manifest, broken], "installed")

    def test_readonly_verifier_does_not_run_a_checkout_fsmonitor_hook(self):
        hook = self.root / '.git' / 'monitor-hook'
        marker = self.root / '.git' / 'monitor-called'
        hook.write_text('#!/bin/sh\ntouch "' + str(marker) + '"\nexit 0\n')
        hook.chmod(0o700)
        self.git('config', 'core.fsmonitor', str(hook))
        self.assertEqual(checkout.verify(self.root, self.manifest, 'base'), 2)
        self.assertFalse(marker.exists(), 'read-only inspection executed a configured helper')

    def test_wrong_revision_refused(self):
        self.manifest["upstream_commit"] = "0" * 40
        with self.assertRaises(ValueError):
            checkout.verify(self.root, self.manifest, "base")

    def test_unrelated_work_refused_without_modification(self):
        (self.root / "other.py").write_text("private = True\n")
        with self.assertRaises(ValueError):
            checkout.verify(self.root, self.manifest, "base")
        self.assertEqual((self.root / "other.py").read_text(), "private = True\n")

    def test_preexisting_new_target_refused(self):
        (self.root / "new.py").write_text("new = True\n")
        with self.assertRaises(ValueError):
            checkout.verify(self.root, self.manifest, "base")

    def test_symlink_and_traversal_refused(self):
        (self.root / "module.py").unlink()
        (self.root / "module.py").symlink_to(ROOT / "README.md")
        with self.assertRaises(ValueError):
            checkout.verify(self.root, self.manifest, "base")
        self.manifest["files"][0]["path"] = "../outside.py"
        with self.assertRaises(ValueError):
            checkout.verify(self.root, self.manifest, "base")

    def test_subdirectory_is_not_the_checkout_root(self):
        (self.root / "sub").mkdir()
        with self.assertRaises(ValueError):
            checkout.verify(self.root / "sub", self.manifest, "base")


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "patches").mkdir()
        (self.root / "README.md").write_text("Synthetic public fixture\n")
        (self.root / "patches/change.patch").write_text("synthetic patch\n")
        (self.root / "patches/manifest.json").write_text(json.dumps({
            "patch_file": "patches/change.patch",
            "patch_sha256": hashlib.sha256(b"synthetic patch\n").hexdigest(),
        }))
        rows = [{"path": p.relative_to(self.root).as_posix(),
                 "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                for p in self.root.rglob("*") if p.is_file()]
        (self.root / release.MANIFEST).write_text(json.dumps({"files": rows}))

    def test_exact_inventory(self):
        self.assertEqual(release.verify(self.root), 3)

    def add_inventory_file(self, name, payload):
        target = self.root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        manifest = self.root / release.MANIFEST
        inventory = json.loads(manifest.read_text())
        inventory["files"].append({"path": name, "sha256": self.sha(payload)})
        manifest.write_text(json.dumps(inventory))
        return target

    def staged_digest(self):
        return self.sha((self.root / release.MANIFEST).read_bytes())

    def staged_cli(self, digest):
        return subprocess.run(
            ["python3", str(ROOT / "scripts/verify_release.py"), "--root", str(self.root),
             "--expected-manifest-sha256", digest], capture_output=True, text=True,
        )

    def test_staged_cli_accepts_the_exact_signed_inventory(self):
        result = self.staged_cli(self.staged_digest())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "PASS: 3 release files; no changes made\n")

    def test_staged_inventory_rejects_replacement_manifest_and_payload(self):
        original = self.staged_digest()
        payload = b"different but internally consistent\n"
        (self.root / "README.md").write_bytes(payload)
        path = self.root / release.MANIFEST
        manifest = json.loads(path.read_text())
        next(row for row in manifest["files"] if row["path"] == "README.md")["sha256"] = self.sha(payload)
        path.write_text(json.dumps(manifest))
        self.assertEqual(release.verify(self.root), 3)
        with self.assertRaisesRegex(ValueError, "manifest digest"):
            release.verify(self.root, expected_manifest_sha256=original)

    def test_staged_inventory_rejects_changed_payload_under_unchanged_manifest(self):
        (self.root / "README.md").write_text("changed content\n")
        with self.assertRaisesRegex(ValueError, "unlisted or changed"):
            release.verify(self.root, expected_manifest_sha256=self.staged_digest())

    def test_staged_inventory_rejects_duplicate_signed_json_keys(self):
        path = self.root / release.MANIFEST
        canonical = path.read_text()
        path.write_text('{"files": [],' + canonical[1:])
        self.assertEqual(release.verify(self.root), 3)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            release.verify(self.root, expected_manifest_sha256=self.staged_digest())

    def test_staged_inventory_rejects_files_ignored_by_legacy_and_empty_directories(self):
        digest = self.staged_digest()
        for name in (".git/config", "__pycache__/fixture.pyc", "fixture.pyc", "unexpected/"):
            with self.subTest(name=name):
                target = self.root / name
                if name.endswith("/"):
                    target.mkdir()
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(b"ignored metadata\n")
                try:
                    self.assertEqual(release.verify(self.root), 3)
                    with self.assertRaisesRegex(ValueError, "unlisted staged"):
                        release.verify(self.root, expected_manifest_sha256=digest)
                finally:
                    if target.is_dir():
                        target.rmdir()
                    else:
                        target.unlink()
                        if target.parent != self.root:
                            target.parent.rmdir()

    def test_staged_cli_rejects_case_folded_dir_collision_on_mac_or_linux(self):
        path = self.root / release.MANIFEST
        manifest = json.loads(path.read_text())
        manifest["files"].extend({"path": name, "sha256": self.sha(b"example\n")}
                                 for name in ("docs/a.md", "Docs/b.md"))
        path.write_text(json.dumps(manifest))
        result = self.staged_cli(self.staged_digest())
        self.assertEqual(result.returncode, 1)
        self.assertIn("REFUSED", result.stderr)
        with self.assertRaisesRegex(ValueError, "case-folded"):
            release.verify(self.root, expected_manifest_sha256=self.staged_digest())

    @unittest.skipUnless(os.name == "posix", "POSIX file entry types")
    def test_staged_inventory_refuses_symlinks_hardlinks_and_fifos(self):
        digest = self.staged_digest()
        payload = self.root / "README.md"
        outside = self.root.parent / (self.root.name + "-outside")
        outside.write_bytes(payload.read_bytes())
        self.addCleanup(outside.unlink)
        for create in (lambda: payload.symlink_to(outside), lambda: os.link(outside, payload),
                       lambda: os.mkfifo(payload)):
            payload.unlink(missing_ok=True)
            create()
            with self.assertRaisesRegex((ValueError, OSError), "regular single-link|staged file|symbolic link"):
                release.verify(self.root, expected_manifest_sha256=digest)
        index = self.root / release.MANIFEST
        original = outside.with_name(outside.name + "-manifest")
        index.rename(original)
        self.addCleanup(original.unlink)
        index.symlink_to(original)
        with self.assertRaises((ValueError, OSError)):
            release.verify(self.root, expected_manifest_sha256=digest)

    @unittest.skipUnless(os.name == "posix", "POSIX no-follow opens")
    def test_staged_reader_checks_opened_file_after_directory_scan(self):
        digest = self.staged_digest()
        target = self.root.resolve() / "README.md"
        with tempfile.TemporaryDirectory() as outside:
            replacement = Path(outside) / target.name
            replacement.write_bytes(target.read_bytes())
            original_read = release._read_staged_regular

            def replace_before_open(path, limit):
                if path == target:
                    path.unlink()
                    path.symlink_to(replacement)
                return original_read(path, limit)

            with patch.object(release, "_read_staged_regular", side_effect=replace_before_open):
                with self.assertRaises(OSError):
                    release.verify(self.root, expected_manifest_sha256=digest)
            self.assertTrue(target.is_symlink())

    @unittest.skipUnless(os.name == "posix", "POSIX descriptor checks")
    def test_staged_manifest_closes_descriptor_when_opened_entry_is_a_directory(self):
        digest = self.staged_digest()
        manifest = self.root / release.MANIFEST
        manifest.unlink()
        manifest.mkdir()
        actual_open = os.open
        opened = []

        def remember_open(*args):
            descriptor = actual_open(*args)
            opened.append(descriptor)
            return descriptor

        try:
            with patch.object(release.os, "open", side_effect=remember_open):
                with self.assertRaises((ValueError, OSError)):
                    release.verify(self.root, expected_manifest_sha256=digest)
            self.assertEqual(len(opened), 1)
            with self.assertRaises(OSError):
                os.fstat(opened[0])
        finally:
            for descriptor in opened:
                try:
                    os.close(descriptor)
                except OSError:
                    pass

    def test_staged_inventory_bounds_manifest_and_payload_reads(self):
        digest = self.staged_digest()
        for name, cap in (("MAX_STAGED_MANIFEST_BYTES", 10), ("MAX_STAGED_FILE_BYTES", 10),
                          ("MAX_STAGED_TOTAL_BYTES", (self.root / release.MANIFEST).stat().st_size + 10)):
            with self.subTest(name=name), patch.object(release, name, cap):
                with self.assertRaisesRegex(ValueError, "limit"):
                    release.verify(self.root, expected_manifest_sha256=digest)

    def test_staged_mode_refuses_history_and_malformed_expected_digest(self):
        with patch.object(release.subprocess, "run") as command:
            with self.assertRaisesRegex(ValueError, "history"):
                release.verify(self.root, expected_manifest_sha256=self.staged_digest(), history=True)
            command.assert_not_called()
        with self.assertRaisesRegex(ValueError, "expected manifest digest"):
            release.verify(self.root, expected_manifest_sha256="identity-from-an-untrusted-field")

    def test_screenshot_formats_in_documentation_inventory(self):
        gif = base64.b64decode("R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7")
        webp = base64.b64decode("UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAAAcQ/Y/+BwAAAA==")
        target = self.add_inventory_file("docs/images/motion.gif", gif)
        self.add_inventory_file("docs/images/still.webp", webp)
        self.assertEqual(release.verify(self.root), 5)
        target.write_bytes(gif[:-2] + b"A;")
        with self.assertRaisesRegex(ValueError, "unlisted or changed"):
            release.verify(self.root)

    def test_generated_character_pack_images_have_own_limits(self):
        png = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAASsJTYQAAAAASUVORK5CYII="
        )
        webp = bytearray(base64.b64decode("UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAAAcQ/Y/+BwAAAA=="))
        webp.extend(b"JUNK" + (500_000).to_bytes(4, "little") + b"\0" * 500_000)
        webp[4:8] = (len(webp) - 8).to_bytes(4, "little")
        folder = "examples/character-pack/generated/jellune"
        self.add_inventory_file(f"{folder}/spritesheet.webp", webp)
        self.add_inventory_file(f"{folder}/actions.webp", webp)
        self.add_inventory_file(f"{folder}/contact-sheet.png", png)
        self.assertEqual(release.verify(self.root), 6)

    def test_generated_character_pack_image_refusals(self):
        webp = base64.b64decode("UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAAAcQ/Y/+BwAAAA==")
        generated = "examples/character-pack/generated"
        for name, payload, reason in (
            (f"{generated}/unknown/actions.webp", webp, "unexpected file type"),
            (f"{generated}/jellune/extra.webp", webp, "unexpected file type"),
            (f"{generated}/jellune/nested/actions.webp", webp, "unexpected file type"),
            (f"{generated}/jellune/contact-sheet.png", webp, "invalid character pack image"),
            (f"{generated}/jellune/actions.webp", webp + b"0" * 750_000, "character pack image too large"),
        ):
            with self.subTest(name=name):
                manifest = self.root / release.MANIFEST
                original = manifest.read_bytes()
                target = self.add_inventory_file(name, payload)
                with self.assertRaisesRegex(ValueError, reason):
                    release.verify(self.root)
                target.unlink()
                manifest.write_bytes(original)

    def test_tracks_only_the_declared_desktop_asset_archive(self):
        stable_text = b"synthetic stable patch\n"
        archive = gzip.compress(b"synthetic image diff\n", mtime=0)
        self.add_inventory_file("patches/stable-full/0001-stable-full.patch", stable_text)
        self.add_inventory_file(release.DESKTOP_ASSET_PATCH, archive)
        stable_manifest = self.add_inventory_file(release.STABLE_FULL_MANIFEST, json.dumps({
            "patch_file": "patches/stable-full/0001-stable-full.patch",
            "patch_sha256": self.sha(stable_text),
            "asset_patch_file": release.DESKTOP_ASSET_PATCH,
            "asset_patch_sha256": self.sha(archive),
        }).encode())
        index = self.root / release.MANIFEST
        manifest = json.loads(index.read_text())
        manifest["additional_patch_manifests"] = [release.STABLE_FULL_MANIFEST]
        index.write_text(json.dumps(manifest))
        self.assertEqual(release.verify(self.root), 6)

        broken = json.loads(stable_manifest.read_text())
        broken["asset_patch_sha256"] = self.sha(b"unrelated")
        changed = json.dumps(broken).encode()
        stable_manifest.write_bytes(changed)
        next(row for row in manifest["files"] if row["path"] == release.STABLE_FULL_MANIFEST)["sha256"] = self.sha(changed)
        index.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "patch hash differs"):
            release.verify(self.root)

    def test_other_binary_payloads_are_still_refused(self):
        gif = base64.b64decode("R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7")
        for name, payload, error in (
            ("examples/motion.gif", gif, "unexpected file type"),
            ("docs/images/binary.md", gif, "binary content refused"),
            ("docs/images/fake.webp", gif, "invalid documentation image"),
            ("docs/images/large.gif", gif + b"\0" * 500000, "documentation image too large"),
        ):
            with self.subTest(name=name):
                manifest = self.root / release.MANIFEST
                original = manifest.read_bytes()
                target = self.add_inventory_file(name, payload)
                with self.assertRaisesRegex(ValueError, error):
                    release.verify(self.root)
                target.unlink()
                manifest.write_bytes(original)

    def git(self, *args):
        return subprocess.check_output(
            ["git", "--no-optional-locks", "-C", str(self.root), *args],
            text=True, stderr=subprocess.DEVNULL).strip()

    def commit_release(self):
        self.git("init", "-q", "--initial-branch=main")
        self.git("add", ".")
        self.git("-c", "user.name=Hermes Legion", "-c",
                 "user.email=hermes-legion@users.noreply.github.com", "commit", "-qm", "Fixture")

    def test_history_accepts_clean_neutral_repository(self):
        self.commit_release()
        self.assertEqual(release.verify(self.root, history=True), 3)
        result = subprocess.run(
            ["python3", str(ROOT / "scripts/verify_release.py"),
             "--root", str(self.root), "--history"],
            cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "PASS: 3 release files; no changes made\n")
        self.assertEqual(result.stderr, "")

    def test_history_does_not_run_a_repository_fsmonitor_hook(self):
        self.commit_release()
        hook = self.root / ".git" / "monitor-hook"
        marker = self.root / ".git" / "monitor-called"
        hook.write_text('#!/bin/sh\ntouch "$(dirname "$0")/monitor-called"\n'
                        "printf 'synthetic-token\\0'\n")
        hook.chmod(0o700)
        self.git("config", "core.fsmonitor", str(hook))
        # Prove this Git supports the hook before checking the verifier's fence.
        self.git("status", "--porcelain")
        self.assertTrue(marker.exists(), "fixture hook did not execute")
        marker.unlink()

        self.assertEqual(release.verify(self.root, history=True), 3)
        self.assertFalse(marker.exists(), "read-only release inspection executed a helper")
        self.assertEqual(self.git("config", "--get", "core.fsmonitor"), str(hook))

    def test_history_rejects_dirty_checkout_with_matching_inventory(self):
        self.commit_release()
        target = self.root / "README.md"
        target.write_text("Changed synthetic fixture\n")
        manifest = self.root / release.MANIFEST
        data = json.loads(manifest.read_text())
        for row in data["files"]:
            if row["path"] == "README.md":
                row["sha256"] = self.sha(target.read_bytes())
        manifest.write_text(json.dumps(data))
        self.assertEqual(release.verify(self.root), 3)
        with self.assertRaisesRegex(ValueError, "release checkout is not clean"):
            release.verify(self.root, history=True)

    def test_history_rejects_non_neutral_identity_on_another_branch(self):
        self.commit_release()
        self.git("checkout", "-qb", "other")
        self.git("-c", "user.name=Synthetic Author", "-c",
                 "user.email=synthetic@example.invalid", "commit", "--allow-empty", "-qm", "Other")
        self.git("checkout", "-q", "main")
        with self.assertRaisesRegex(ValueError, "non-neutral Git identity"):
            release.verify(self.root, history=True)

    def add_additional_patch(self, *, patch_file="patches/extra.patch", checksum=None):
        payload = b"additional synthetic patch\n"
        (self.root / "patches/extra.patch").write_bytes(payload)
        (self.root / "patches/extra-manifest.json").write_text(json.dumps({
            "patch_file": patch_file,
            "patch_sha256": checksum or hashlib.sha256(payload).hexdigest(),
        }))
        rows = [{"path": p.relative_to(self.root).as_posix(),
                 "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                for p in self.root.rglob("*") if p.is_file() and p.name != release.MANIFEST]
        (self.root / release.MANIFEST).write_text(json.dumps({
            "files": rows, "additional_patch_manifests": ["patches/extra-manifest.json"]}))

    def test_additional_patch_inventory(self):
        self.add_additional_patch()
        self.assertEqual(release.verify(self.root), 5)

    def test_additional_patch_checksum_mismatch_refused(self):
        self.add_additional_patch(checksum="0" * 64)
        with self.assertRaises(ValueError):
            release.verify(self.root)

    def test_additional_patch_cannot_point_outside_release(self):
        self.add_additional_patch(patch_file="../not-packaged.patch")
        with self.assertRaises(ValueError):
            release.verify(self.root)

    def add_upgrade(self, *, path="patches/change.patch", checksum=None):
        self.add_additional_patch()
        target = self.root / "patches/extra-manifest.json"
        data = json.loads(target.read_text())
        data.update(upgrade_patch_file=path,
                    upgrade_patch_sha256=checksum or self.sha(b"synthetic patch\n"))
        target.write_text(json.dumps(data))
        inventory = json.loads((self.root / release.MANIFEST).read_text())
        for row in inventory["files"]:
            if row["path"] == "patches/extra-manifest.json":
                row["sha256"] = self.sha(target.read_bytes())
        (self.root / release.MANIFEST).write_text(json.dumps(inventory))

    @staticmethod
    def sha(data):
        return hashlib.sha256(data).hexdigest()

    def test_exact_upgrade_patch(self):
        self.add_upgrade()
        self.assertEqual(release.verify(self.root), 5)

    def test_upgrade_checksum_mismatch_refused(self):
        self.add_upgrade(checksum="0" * 64)
        with self.assertRaises(ValueError):
            release.verify(self.root)

    def test_upgrade_cannot_point_outside_release(self):
        self.add_upgrade(path="../not-packaged.patch")
        with self.assertRaises(ValueError):
            release.verify(self.root)

    def test_changed_file_refused(self):
        (self.root / "README.md").write_text("Changed\n")
        with self.assertRaises(ValueError):
            release.verify(self.root)

    def test_unlisted_secret_file_refused_without_exporting_content(self):
        (self.root / ".env").write_text("SYNTHETIC=not-a-real-credential\n")
        with self.assertRaises(ValueError):
            release.verify(self.root)

    def test_missing_file_refused(self):
        (self.root / "README.md").unlink()
        with self.assertRaises(ValueError):
            release.verify(self.root)

    def test_symlink_refused(self):
        (self.root / "extra.md").symlink_to(self.root / "README.md")
        with self.assertRaises(ValueError):
            release.verify(self.root)


if __name__ == "__main__":
    unittest.main()
