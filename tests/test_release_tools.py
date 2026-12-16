"""Behavior checks use disposable repositories only; no Hermes or model imports."""
import base64
import gzip
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
from pathlib import Path
import subprocess
import struct
import tempfile
import tracemalloc
import unittest
import zlib
from unittest.mock import MagicMock, patch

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

    @unittest.skipIf(tracemalloc.is_tracing(), "preserve external allocation tracing")
    def test_installed_large_target_has_bounded_hash_memory_and_checks_tail(self):
        target = self.root / "module.py"
        block = b"x" * (1024 * 1024)
        digest = hashlib.sha256()
        with target.open("wb") as stream:
            for _ in range(8):
                stream.write(block)
                digest.update(block)
            stream.write(b"!")
            digest.update(b"!")
        self.manifest["files"][0]["after_sha256"] = digest.hexdigest()
        (self.root / "new.py").write_text("new = True\n")
        tracemalloc.start()
        try:
            self.assertEqual(checkout.verify(self.root, self.manifest, "installed"), 2)
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertLess(peak, 2 * len(block))
        with target.open("r+b") as stream:
            stream.seek(-1, os.SEEK_END)
            stream.write(b"?")
        with self.assertRaisesRegex(ValueError, "target content differs"):
            checkout.verify(self.root, self.manifest, "installed")

    def test_base_ignores_inherited_git_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            foreign = shutil.copytree(self.root / ".git", Path(tmp) / "foreign")
            self.git("rm", "--cached", "module.py")
            with patch.dict(os.environ, {"GIT_DIR": str(foreign)}):
                self.assertEqual(self.git("status", "--porcelain"), "")
                with self.assertRaisesRegex(ValueError, "unrelated changes"):
                    checkout.verify(self.root, self.manifest, "base")
                self.assertEqual(os.environ["GIT_DIR"], str(foreign))

    def test_base_uses_checkout_index_despite_inherited_index(self):
        target = self.root / "module.py"
        original = target.read_bytes()
        target.write_bytes(b"staged only\n")
        self.git("add", target.name)
        target.write_bytes(original)
        alternate = str(self.root / ".git" / "alternate-index")
        with patch.dict(os.environ, {"GIT_INDEX_FILE": alternate}):
            self.git("read-tree", "HEAD")
            self.assertEqual(self.git("status", "--porcelain"), "")
            with self.assertRaisesRegex(ValueError, "unrelated changes"):
                checkout.verify(self.root, self.manifest, "base")
            self.assertEqual(os.environ["GIT_INDEX_FILE"], alternate)
        self.assertEqual(self.git("show", ":" + target.name), "staged only")

    def test_base_refuses_staged_edit_hidden_by_restored_worktree(self):
        target = self.root / "module.py"
        target.write_text("staged\n")
        self.git("add", "module.py")
        target.write_text("result = 1\n")
        with self.assertRaisesRegex(ValueError, "unrelated changes"):
            checkout.verify(self.root, self.manifest, "base")
        self.assertEqual(self.git("show", ":module.py"), "staged")
        self.assertEqual(target.read_text(), "result = 1\n")

    def test_installed_refuses_unrelated_staged_edit_with_clean_worktree_bytes(self):
        other = self.root / "other.py"
        other.write_text("original\n")
        self.git("add", "other.py")
        self.git("-c", "user.name=Hermes Legion", "-c",
                 "user.email=hermes-legion@users.noreply.github.com", "commit", "-qm", "Other")
        self.manifest["upstream_commit"] = self.git("rev-parse", "HEAD")
        (self.root / "module.py").write_text("result = 2\n")
        (self.root / "new.py").write_text("new = True\n")
        self.git("add", "module.py", "new.py")
        self.assertEqual(checkout.verify(self.root, self.manifest, "installed"), 2)
        other.write_text("staged\n")
        self.git("add", "other.py")
        other.write_text("original\n")
        with self.assertRaisesRegex(ValueError, "unrelated changes"):
            checkout.verify(self.root, self.manifest, "installed")
        self.assertEqual(self.git("show", ":other.py"), "staged")

    def test_installed_refuses_unresolved_target_with_matching_worktree(self):
        target = self.root / "module.py"
        target.write_text("result = 2\n")
        (self.root / "new.py").write_text("new = True\n")
        ours = self.git("rev-parse", "HEAD:module.py")
        theirs = self.git("hash-object", "-w", "module.py")
        self.git("update-index", "--force-remove", "module.py")
        # Both sides added the same path. The working copy already has the
        # desired bytes, but Git still needs an explicit resolution.
        subprocess.run(
            ["git", "-C", str(self.root), "update-index", "--index-info"],
            input=f"100644 {ours} 2\tmodule.py\n100644 {theirs} 3\tmodule.py\n",
            text=True, check=True,
        )
        self.assertEqual(self.git("status", "--short", "--", "module.py"), "AA module.py")
        with self.assertRaisesRegex(ValueError, "unmerged"):
            checkout.verify(self.root, self.manifest, "installed")
        self.assertEqual(self.git("status", "--short", "--", "module.py"), "AA module.py")
        self.git("add", "module.py")
        self.assertEqual(checkout.verify(self.root, self.manifest, "installed"), 2)

    def test_installed_names_preserve_unicode_in_diff_and_untracked_lists(self):
        self.git("config", "core.quotePath", "true")
        name = "ภาษาไทย.py"
        self.manifest["files"][1]["path"] = name
        (self.root / "module.py").write_text("result = 2\n")
        (self.root / name).write_text("new = True\n")
        self.assertEqual(checkout.verify(self.root, self.manifest, "installed"), 2)
        self.git("add", "--", name)
        self.assertEqual(checkout.verify(self.root, self.manifest, "installed"), 2)

    def test_unrelated_leading_space_cannot_alias_an_installed_name(self):
        (self.root / "module.py").write_text("result = 2\n")
        (self.root / "new.py").write_text("new = True\n")
        (self.root / " new.py").write_text("unrelated")
        with self.assertRaisesRegex(ValueError, "unrelated changes"):
            checkout.verify(self.root, self.manifest, "installed")
        self.git("add", "--", " new.py")
        with self.assertRaisesRegex(ValueError, "unrelated changes"):
            checkout.verify(self.root, self.manifest, "installed")

    def test_rename_into_expected_target_still_reports_unrelated_deletion(self):
        self.git("config", "diff.renames", "true")
        (self.root / "other.py").write_text("new = True\n")
        self.git("add", "other.py")
        self.git("-c", "user.name=Hermes Legion", "-c",
                 "user.email=hermes-legion@users.noreply.github.com", "commit", "-qm", "Other file")
        self.manifest["upstream_commit"] = self.git("rev-parse", "HEAD")
        (self.root / "module.py").write_text("result = 2\n")
        self.git("mv", "other.py", "new.py")
        with self.assertRaisesRegex(ValueError, "unrelated changes"):
            checkout.verify(self.root, self.manifest, "installed")

    def test_checkout_refuses_alias_hiding_stale_overlay_input(self):
        row = self.manifest["files"][0]
        # The overlay expects the original bytes instead of the base patch's
        # output. Both spellings would resolve to the same working file.
        for alias in ("./module.py", "module.py/", "module.py/."):
            overlay = dict(self.manifest, files=[dict(row, path=alias)])
            with self.subTest(alias=alias), self.assertRaisesRegex(ValueError, "invalid manifest target"):
                checkout.verify(self.root, [self.manifest, overlay], "base")
        (self.root / "module.py").write_text("result = 2\n")
        (self.root / "new.py").write_text("new = True\n")
        overlay = dict(self.manifest, files=[dict(row, path="./module.py")])
        with self.assertRaisesRegex(ValueError, "invalid manifest target"):
            checkout.verify(self.root, [self.manifest, overlay], "installed")

    def test_checkout_validates_exact_names_even_for_absent_targets(self):
        for name in ("dir//file", "dir/./file", "dir/.Git/config", "dir\\file",
                     "dir\0file", "C:/file", None):
            self.manifest["files"][1]["path"] = name
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "invalid manifest target"):
                checkout.verify(self.root, self.manifest, "base")

    def test_empty_overlay_is_valid_only_when_the_stack_checks_targets(self):
        for rows in ([], {}, "", [None]):
            with self.subTest(rows=rows), self.assertRaisesRegex(ValueError, "manifest target"):
                checkout.verify(self.root, dict(self.manifest, files=rows), "base")
        empty = dict(self.manifest, files=[])
        with self.assertRaisesRegex(ValueError, "manifest target"):
            checkout.verify(self.root, [empty, empty], "base")
        self.assertEqual(checkout.verify(self.root, [self.manifest, empty], "base"), 2)

    def test_matching_invalid_intermediate_hashes_do_not_prove_compatibility(self):
        row = self.manifest["files"][0]
        for digest in ("a" * 63, "A" * 64, "f" * 64 + "\n", False, []):
            first = dict(self.manifest, files=[dict(row, after_sha256=digest)])
            last = dict(self.manifest, files=[dict(row, before_sha256=digest)])
            with self.subTest(digest=digest), self.assertRaisesRegex(ValueError, "digest"):
                checkout.verify(self.root, [first, last], "base")
        (self.root / "module.py").write_text("result = 2\n")
        with self.assertRaisesRegex(ValueError, "digest"):
            checkout.verify(self.root, last, "installed")

    def test_absence_requires_explicit_null_on_only_one_side_per_row(self):
        row = self.manifest["files"][1]
        del row["after_sha256"]
        with self.assertRaisesRegex(ValueError, "digest"):
            checkout.verify(self.root, self.manifest, "base")
        row["after_sha256"] = None
        with self.assertRaisesRegex(ValueError, "absent"):
            checkout.verify(self.root, self.manifest, "base")
        # A real file may keep the same digest across a mode-only patch.
        row = self.manifest["files"][0]
        row["after_sha256"] = row["before_sha256"]
        self.assertEqual(checkout.verify(self.root, dict(self.manifest, files=[row]), "base"), 1)

    def test_missing_directory_cannot_be_created_as_both_file_and_directory(self):
        row = self.manifest["files"][1]
        self.manifest["files"].extend([dict(row, path="new.py.bak"),
                                       dict(row, path="new.py/icons/icon")])
        with self.assertRaisesRegex(ValueError, "file and directory"):
            checkout.verify(self.root, self.manifest, "base")

    def test_overlay_deletion_cannot_hide_impossible_intermediate_tree(self):
        row = self.manifest["files"][1]
        child = dict(row, path="new.py/icon")
        self.manifest["files"].append(child)
        overlay = dict(self.manifest, files=[
            dict(child, before_sha256=child["after_sha256"], after_sha256=None)])
        stack = [self.manifest, overlay]
        with self.assertRaisesRegex(ValueError, "file and directory"):
            checkout.verify(self.root, stack, "base")
        (self.root / "module.py").write_text("result = 2\n")
        (self.root / "new.py").write_text("new = True\n")
        with self.assertRaisesRegex(ValueError, "file and directory"):
            checkout.verify(self.root, stack, "installed")

    def test_intermediate_layout_includes_first_inputs_from_later_layers(self):
        row = self.manifest["files"][1]
        delete = dict(row, before_sha256=row["after_sha256"], after_sha256=None)
        overlay = dict(self.manifest, files=[delete, dict(delete, path="new.py/icon")])
        # Only the intermediate tree has both names. The child was already
        # present upstream because the first patch never touched it.
        with self.assertRaisesRegex(ValueError, "file and directory"):
            checkout.stacked_rows([self.manifest, overlay])
        # Replacing the parent in one layer is valid, even with creation first.
        overlay["files"] = [dict(row, path="new.py/icon"), delete]
        _, installed = checkout.stacked_rows([self.manifest, overlay])
        self.assertIsNone(installed["new.py"])
        self.assertEqual(installed["new.py/icon"], row["after_sha256"])

        stack = [self.manifest, overlay]
        self.assertEqual(checkout.verify(self.root, stack, "base"), 3)
        (self.root / "module.py").write_text("result = 2\n")
        parent = self.root / "new.py"
        parent.mkdir()
        (parent / "icon").write_text("new = True\n")
        self.assertEqual(checkout.verify(self.root, stack, "installed"), 3)
        (self.root / ".git/info/exclude").write_text("keep\n")
        (parent / "keep").write_text("ignored\n")
        with self.assertRaisesRegex(ValueError, "unexpected contents"):
            checkout.verify(self.root, stack, "installed")

    def test_file_restored_after_temporary_subtree(self):
        parent, child = self.manifest["files"]
        parent["after_sha256"] = None
        child["path"] = "module.py/icon"
        overlay = dict(self.manifest, files=[
            dict(child, before_sha256=child["after_sha256"], after_sha256=None),
            dict(parent, before_sha256=None, after_sha256=self.sha("result = 2\n")),
        ])
        stack = [self.manifest, overlay]
        self.assertEqual(checkout.verify(self.root, stack, "base"), 2)
        (self.root / "module.py").write_text("result = 2\n")
        self.assertEqual(checkout.verify(self.root, stack, "installed"), 2)
        (self.root / "module.py").write_text("wrong\n")
        with self.assertRaisesRegex(ValueError, "content differs"):
            checkout.verify(self.root, stack, "installed")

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

    def test_ignored_file_blocks_new_target_directory(self):
        self.manifest["files"][1]["path"] = "assets/icons/new.py"
        (self.root / ".git/info/exclude").write_text("/assets\n")
        blocker = self.root / "assets"
        blocker.write_text("keep me\n")
        self.assertEqual(self.git("status", "--porcelain"), "")
        with self.assertRaisesRegex(ValueError, "parent"):
            checkout.verify(self.root, self.manifest, "base")
        self.assertEqual(blocker.read_text(), "keep me\n")
        blocker.unlink()
        self.assertEqual(checkout.verify(self.root, self.manifest, "base"), 2)
        blocker.mkdir()
        (blocker / "icons").write_text("also keep me\n")
        with self.assertRaisesRegex(ValueError, "parent"):
            checkout.verify(self.root, self.manifest, "base")

    def test_new_subtree_requires_removing_the_parent_file(self):
        self.manifest["files"][1]["path"] = "module.py/new.py"
        with self.assertRaisesRegex(ValueError, "parent"):
            checkout.verify(self.root, self.manifest, "base")
        self.manifest["files"][0]["after_sha256"] = None
        self.assertEqual(checkout.verify(self.root, self.manifest, "base"), 2)
        parent = self.root / "module.py"
        parent.unlink()
        parent.mkdir()
        (parent / "new.py").write_text("new = True\n")
        self.assertEqual(checkout.verify(self.root, self.manifest, "installed"), 2)

    def test_subtree_replaced_by_file_must_have_only_declared_children(self):
        parent = self.root / "module.py"
        parent.unlink()
        nested = parent / "nested"
        nested.mkdir(parents=True)
        child = nested / "old.py"
        child.write_text("old\n")
        self.git("add", "-A")
        self.git("-c", "user.name=Hermes Legion", "-c",
                 "user.email=hermes-legion@users.noreply.github.com", "commit", "-qm", "Subtree")
        self.manifest["upstream_commit"] = self.git("rev-parse", "HEAD")
        self.manifest["files"] = [
            dict(path="module.py", before_sha256=None, after_sha256=self.sha("new\n")),
            dict(path="module.py/nested/old.py", before_sha256=self.sha("old\n"), after_sha256=None),
        ]
        self.assertEqual(checkout.verify(self.root, self.manifest, "base"), 2)
        # The replacement can be temporary. Restore the same child in
        # the overlay, so both endpoints need to check the whole subtree.
        reverse = dict(self.manifest, files=[
            dict(row, before_sha256=row["after_sha256"], after_sha256=row["before_sha256"])
            for row in self.manifest["files"]
        ])
        stack = [self.manifest, reverse]
        for phase in ("base", "installed"):
            self.assertEqual(checkout.verify(self.root, stack, phase), 2)
        (self.root / ".git/info/exclude").write_text("keep\n")
        extra = nested / "keep"
        extra.write_text("ignored\n")
        self.assertEqual(self.git("status", "--porcelain"), "")
        with self.assertRaises(ValueError):
            checkout.verify(self.root, self.manifest, "base")
        for phase in ("base", "installed"):
            with self.assertRaisesRegex(ValueError, "unexpected contents"):
                checkout.verify(self.root, stack, phase)
        self.assertEqual(extra.read_text(), "ignored\n")
        extra.unlink()
        extra.mkdir()
        with self.assertRaises(ValueError):
            checkout.verify(self.root, self.manifest, "base")
        extra.rmdir()
        child.unlink()
        nested.rmdir()
        parent.rmdir()
        parent.write_text("new\n")
        self.assertEqual(checkout.verify(self.root, self.manifest, "installed"), 2)

    def test_empty_directory_still_blocks_new_file(self):
        (self.root / "new.py").mkdir()
        with self.assertRaises(ValueError):
            checkout.verify(self.root, self.manifest, "base")

    def test_dangling_parent_symlink_is_not_a_missing_directory(self):
        self.manifest["files"][1]["path"] = "assets/icons/new.py"
        (self.root / "assets").symlink_to("missing", target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "symlink"):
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

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires named pipes")
    def test_checkout_refuses_pipes_before_opening(self):
        for name in ("README.md", release.MANIFEST):
            with self.subTest(name=name):
                path = self.root / name
                original = path.read_bytes()
                path.unlink()
                os.mkfifo(path)
                try:
                    result = subprocess.run(
                        ["python3", str(ROOT / "scripts/verify_release.py"), "--root", str(self.root)],
                        capture_output=True, text=True, timeout=3,
                    )
                    self.assertEqual(result.returncode, 1)
                    self.assertIn("REFUSED", result.stderr)
                finally:
                    path.unlink()
                    path.write_bytes(original)

    def test_checkout_skips_git_before_descent(self):
        metadata = self.root / ".git"
        (metadata / "objects").mkdir(parents=True)
        with patch.object(os, "scandir", wraps=os.scandir) as scan:
            self.assertEqual(release.verify(self.root), 3)
        self.assertNotIn(metadata, [Path(call.args[0]) for call in scan.call_args_list])

    def test_checkout_allows_linked_worktree_git_file(self):
        (self.root / ".git").write_text("gitdir: ../metadata\n")
        self.assertEqual(release.verify(self.root), 3)

    def assert_invalid_git_metadata(self):
        for history in (False, True):
            with self.subTest(history=history), patch.object(
                subprocess, "check_output", side_effect=AssertionError("unexpected Git invocation")
            ):
                with self.assertRaisesRegex(ValueError, "invalid checkout Git metadata"):
                    release.verify(self.root, history=history)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires named pipes")
    def test_checkout_refuses_git_pipe_before_invoking_git(self):
        os.mkfifo(self.root / ".git")
        self.assert_invalid_git_metadata()

    def test_checkout_refuses_git_symlink_before_invoking_git(self):
        (self.root / ".git").symlink_to("patches", target_is_directory=True)
        self.assert_invalid_git_metadata()

    def test_checkout_refuses_nested_git_metadata_before_descent(self):
        for directory in (False, True):
            with self.subTest(directory=directory), tempfile.TemporaryDirectory(dir=self.root) as temp:
                metadata = Path(temp) / ".git"
                if directory:
                    metadata.mkdir()
                else:
                    metadata.touch()
                with patch.object(os, "scandir", wraps=os.scandir) as scan:
                    with self.assertRaisesRegex(ValueError, "nested Git metadata"):
                        release.verify(self.root)
                self.assertNotIn(metadata, [Path(call.args[0]) for call in scan.call_args_list])

    def test_checkout_cache_exemption_only_covers_bytecode(self):
        cache = self.root / "__pycache__"
        cache.mkdir()
        (cache / "module.cpython-311.pyc").touch()
        self.assertEqual(release.verify(self.root), 3)
        (cache / "extra.patch").touch()
        with self.assertRaisesRegex(ValueError, "unlisted release file"):
            release.verify(self.root)

    def test_checkout_propagates_directory_read_failure(self):
        blocked = self.root / "unexpected"
        blocked.mkdir()
        scan = os.scandir

        def read_directory(path):
            if Path(path) == blocked:
                raise PermissionError("cannot inspect directory")
            return scan(path)

        with patch.object(os, "scandir", read_directory):
            with self.assertRaises(PermissionError):
                release.verify(self.root)

    def test_internal_reports_cannot_be_promoted_with_the_inventory(self):
        path = self.root / release.MANIFEST
        for name in ("LANE-REPORT.md", "PACKAGING-RESULT.md", "INTEGRATION-LEDGER.md",
                     "docs/Integration-Ledger.md"):
            with self.subTest(report=name):
                original = path.read_bytes()
                report = self.add_inventory_file(name, b"Internal build evidence\n")
                inventory = json.loads(path.read_bytes())
                inventory["release"] = "unreleased"
                path.write_text(json.dumps(inventory))
                self.assertEqual(release.verify(self.root), 4)
                inventory["release"] = "v1.2.3"
                path.write_text(json.dumps(inventory))
                for digest in (None, self.staged_digest()):
                    with self.subTest(staged=digest is not None):
                        with self.assertRaisesRegex(ValueError, "internal report"):
                            release.verify(self.root, expected_manifest_sha256=digest)
                report.unlink()
                path.write_bytes(original)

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

    def test_walks_carry_relative_paths_through_nested_directories(self):
        self.add_inventory_file("one/two/README.md", b"nested\n")
        self.add_inventory_file("other/two/README.md", b"sibling\n")
        for digest in (None, self.staged_digest()):
            with self.subTest(staged=digest is not None), patch.object(
                Path, "relative_to", side_effect=AssertionError("rebuilt from absolute path")
            ):
                self.assertEqual(release.verify(self.root, expected_manifest_sha256=digest), 5)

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

    def test_malformed_inventory_is_a_controlled_refusal(self):
        path = self.root / release.MANIFEST
        for payload in ("null", "{}", '{"files":null}', '{"files":[null]}',
                        '{"files":[{}]}', '{"files":[{"path":42}]}',
                        '{"files":[{"path":"README.md"}]}',
                        "[" * 2000 + "]" * 2000):
            with self.subTest(payload=payload[:40]):
                path.write_text(payload)
                with self.assertRaises(ValueError):
                    release.verify(self.root)
                result = self.staged_cli(self.staged_digest())
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stderr, "REFUSED: release inventory or metadata differs\n")

    def test_staged_inventory_rejects_duplicate_signed_json_keys(self):
        path = self.root / release.MANIFEST
        canonical = path.read_text()
        path.write_text('{"files": [],' + canonical[1:])
        self.assertEqual(release.verify(self.root), 3)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            release.verify(self.root, expected_manifest_sha256=self.staged_digest())

    def test_history_refuses_duplicate_inventory_keys(self):
        path = self.root / release.MANIFEST
        path.write_text('{"files": [],' + path.read_text()[1:])
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "duplicate"):
            release.verify(self.root, history=True)

    def test_release_gates_refuse_duplicate_patch_keys_even_with_matching_digest(self):
        name = "patches/manifest.json"
        patch = self.root / name
        patch.write_text('{"patch_file": "other.patch",' + patch.read_text()[1:])
        path = self.root / release.MANIFEST
        inventory = json.loads(path.read_text())
        row = next(row for row in inventory["files"] if row["path"] == name)
        row["sha256"] = self.sha(patch.read_bytes())
        path.write_text(json.dumps(inventory))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            release.verify(self.root, expected_manifest_sha256=self.staged_digest())
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "duplicate"):
            release.verify(self.root, history=True)

    def test_release_gates_require_standard_json_numbers(self):
        path = self.root / release.MANIFEST
        original = path.read_text()
        for literal in ("NaN", "Infinity", "-Infinity"):
            path.write_text('{"value": ' + literal + ',' + original[1:])
            with self.subTest(literal=literal), self.assertRaisesRegex(ValueError, "number"):
                release.verify(self.root)
            with self.subTest(literal=literal), self.assertRaisesRegex(ValueError, "number"):
                release.verify(self.root, expected_manifest_sha256=self.staged_digest())
        path.write_text('{"value": NaN,' + original[1:])
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "number"):
            release.verify(self.root, history=True)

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

    @unittest.skipUnless(os.name == "posix", "fixture needs a literal device name")
    def test_windows_devices_refused_even_with_matching_release_inventory(self):
        index = self.root / release.MANIFEST
        manifest = json.loads(index.read_bytes())
        (self.root / "docs").mkdir(exist_ok=True)
        (self.root / "docs/AuX.guide.md").write_bytes(b"example\n")
        manifest["files"].append({"path": "docs/AuX.guide.md", "sha256": self.sha(b"example\n")})
        index.write_text(json.dumps(manifest))
        for options in ({"expected_manifest_sha256": self.staged_digest()}, {"history": True}):
            if options.get("history"):
                self.commit_release()
            with self.subTest(mode=list(options)), self.assertRaisesRegex(ValueError, "invalid staged release path"):
                release.verify(self.root, **options)

    def test_device_names_are_checked_by_component_and_stem(self):
        for name in ("NUL/readme.md", "docs/con.txt", "PRN", "com1.md", "LpT9/a.py"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "invalid staged release path"):
                release.staged_path_parts(name)
        for name in ("console.md", "com10/a.py", "lpt0.md", ".aux", "null.py"):
            self.assertEqual(release.staged_path_parts(name), name.split("/"))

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
            original_open = release._open_regular

            def replace_before_open(path, *, staged):
                if path == target:
                    path.unlink()
                    path.symlink_to(replacement)
                return original_open(path, staged=staged)

            with patch.object(release, "_open_regular", side_effect=replace_before_open):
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
        target.write_bytes(gif[:13] + b"A" + gif[14:])
        with self.assertRaisesRegex(ValueError, "unlisted or changed"):
            release.verify(self.root)

    def test_gif_frames_must_fit_logical_screen_even_with_matching_hashes(self):
        index = self.root / release.MANIFEST
        original = index.read_bytes()

        def install(screen, *frames):
            data = b"GIF89a" + struct.pack("<HH", *screen) + bytes.fromhex("80 00 00 000000 ffffff")
            for frame in frames:
                data += b"," + struct.pack("<4H", *frame) + bytes.fromhex("00 02 02 4401 00")
            index.write_bytes(original)
            self.add_inventory_file("docs/images/motion.gif", data + b";")

        first = (0, 0, 1, 1)
        edge = (256, 1, 1, 1)
        install((257, 2), first, edge)
        self.assertEqual(release.verify(self.root), 4)
        for screen, frames in (
            ((0, 2), [first]), ((257, 0), [first]),
            ((257, 2), [first, (0, 0, 0, 1)]), ((257, 2), [first, (0, 0, 1, 0)]),
            ((257, 2), [first, (257, 1, 1, 1)]), ((257, 2), [first, (256, 2, 1, 1)]),
            ((257, 2), [first, (256, 1, 2, 1)]), ((257, 2), [first, (256, 1, 1, 2)]),
        ):
            install(screen, *frames)
            for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                with self.subTest(screen=screen, frames=frames, mode=list(options)):
                    with self.assertRaisesRegex(ValueError, "invalid documentation image"):
                        release.verify(self.root, **options)
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "invalid documentation image"):
            release.verify(self.root, history=True)

    def test_gif_graphic_control_has_one_fixed_block_even_with_matching_hashes(self):
        screen = b"GIF89a" + bytes.fromhex("0100 0100 80 00 00 000000 ffffff")
        frame = bytes.fromhex("2c 0000 0000 0100 0100 00 02 02 4401 00")
        control = b"!\xf9"
        valid = control + bytes.fromhex("04 00 0a00 00 00")
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        for block in ("04 00 0a00 00 00", "00", "01 00 00", "03 00 0a00 00",
                      "05 00 0a00 00 00 00", "04 00 0a00 00 01 00 00"):
            index.write_bytes(original)
            second = control + bytes.fromhex(block)
            payload = screen + valid + frame + second + frame + b";"
            self.add_inventory_file("docs/images/motion.gif", payload)
            for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                with self.subTest(block=block, mode=list(options)):
                    if second == valid:
                        self.assertEqual(release.verify(self.root, **options), 4)
                    else:
                        with self.assertRaisesRegex(ValueError, "invalid documentation image"):
                            release.verify(self.root, **options)

    def test_gif_requires_complete_frames_even_with_matching_hashes(self):
        screen = b"GIF89a" + bytes.fromhex("0100 0100 80 00 00 000000 ffffff")
        descriptor = b"," + bytes.fromhex("0000 0000 0100 0100 00")
        pixels = bytes.fromhex("02 02 4401 00")
        frame = descriptor + pixels
        comment = b"!\xfe\x03;,!\0"
        local = descriptor[:-1] + b"\x80" + screen[-6:] + pixels
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        for payload in (screen + comment + frame + local + b";",
                        b"GIF87a" + screen[6:] + frame + b";"):
            index.write_bytes(original)
            self.add_inventory_file("docs/images/motion.gif", payload)
            self.assertEqual(release.verify(self.root), 4)
        for body in (b"", comment, b"!", b"!\xfe", descriptor, descriptor + b"\x02\0",
                     frame[:-1], frame + local[:12], frame + b";", frame + b"!\xfe\x08x\0",
                     frame + b",", frame + b"x", descriptor + b"\x02\x07a\0"):
            index.write_bytes(original)
            self.add_inventory_file("docs/images/motion.gif", screen + body + b";")
            for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                with self.subTest(body=body, mode=list(options)):
                    with self.assertRaisesRegex(ValueError, "invalid documentation image"):
                        release.verify(self.root, **options)
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "invalid documentation image"):
            release.verify(self.root, history=True)

    @staticmethod
    def webp_animation():
        # Two synthetic 1x1 lossless frames, red then blue.
        return base64.b64decode(
            "UklGRoQAAABXRUJQVlA4WAoAAAACAAAAAAAAAAAAQU5JTQYAAAAAAAAAAABBTk1G"
            "KAAAAAAAAAAAAAAAAAAAAGQAAAJWUDhMDwAAAC8AAAAABxD9j/4HIqL/AQBBTk1G"
            "KAAAAAAAAAAAAAAAAAAAAGQAAABWUDhMDwAAAC8AAAAABxDR//4HIqL/AQA=")

    def test_webp_animation_requires_flag_and_control_before_frames(self):
        image = self.webp_animation()
        header = image[12:image.index(b"ANIM")]
        control = image[len(header) + 12:image.index(b"ANMF")]
        frames = image[image.index(b"ANMF"):]
        still = image[image.index(b"VP8L"):image.rindex(b"ANMF")]
        cases = {
            "missing control": header + frames,
            "late control": header + frames + control,
            "short control": header + b"ANIM" + (4).to_bytes(4, "little") + bytes(4) + frames,
            "duplicate control": header + control * 2 + frames,
            "missing flag": header[:8] + bytes(1) + header[9:] + control + frames,
            "still instead of frames": header + control + still,
            "still after frames": header + control + frames + still,
        }
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        for name, chunks in cases.items():
            payload = b"RIFF" + (4 + len(chunks)).to_bytes(4, "little") + b"WEBP" + chunks
            index.write_bytes(original)
            self.add_inventory_file("docs/images/motion.webp", payload)
            for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                with self.subTest(case=name, mode=list(options)):
                    with self.assertRaisesRegex(ValueError, "invalid documentation image"):
                        release.verify(self.root, **options)

    def test_webp_one_bitstream_per_still_or_animation_frame(self):
        animation = self.webp_animation()
        first = animation.index(b"ANMF")
        second = animation.rindex(b"ANMF")
        red = animation[first + 24:second]
        blue = animation[second + 24:]
        lossy = base64.b64decode("UklGRiQAAABXRUJQVlA4IBgAAAAwAQCdASoBAAEAAUAmJaQAA3AA/v02aAA=")[12:]
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        for pair in (red + blue, lossy * 2, red + lossy, lossy + blue):
            frame = animation[first + 8:first + 24] + pair
            motion = (animation[12:first] + b"ANMF" + len(frame).to_bytes(4, "little")
                      + frame + animation[second:])
            for chunks in (pair, motion):
                payload = b"RIFF" + (4 + len(chunks)).to_bytes(4, "little") + b"WEBP" + chunks
                index.write_bytes(original)
                self.add_inventory_file("docs/images/ambiguous.webp", payload)
                for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                    with self.subTest(pair=pair, animated=chunks == motion, mode=list(options)):
                        with self.assertRaisesRegex(ValueError, "invalid documentation image"):
                            release.verify(self.root, **options)

    def test_webp_animation_frame_geometry_with_matching_hashes(self):
        animation = bytearray(self.webp_animation())
        first = animation.index(b"ANMF") + 8
        second = animation.rindex(b"ANMF") + 8
        # A 3x3 canvas with the second pixel exactly at its far corner.
        # Canvas dimensions are minus one, frame offsets are in pairs of pixels.
        animation[24] = animation[27] = 2
        animation[second] = animation[second + 3] = 1
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        path = "docs/images/motion.webp"
        # Replace the final lossless chunk with a 1x1 lossy one.
        lossy = base64.b64decode("UklGRiQAAABXRUJQVlA4IBgAAAAwAQCdASoBAAEAAUAmJaQAA3AA/v02aAA=")
        mixed = animation[:second + 16] + lossy[12:]
        mixed[4:8] = (len(mixed) - 8).to_bytes(4, "little")
        mixed[second - 4:second] = (len(mixed) - second).to_bytes(4, "little")
        for image in (animation, mixed):
            index.write_bytes(original)
            self.add_inventory_file(path, image)
            self.assertEqual(release.verify(self.root), 4)
            for frame in (first, second):
                for field in (0, 3, 6, 9):  # x, y, width, height
                    damaged = image.copy()
                    # Size mismatches should fail even when they fit the canvas.
                    damaged[frame + field] = 2 if field < 6 else 1
                    if field >= 6:
                        damaged[frame:frame + 6] = bytes(6)
                    index.write_bytes(original)
                    self.add_inventory_file(path, damaged)
                    for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                        with self.subTest(size=len(image), frame=frame, field=field, mode=list(options)):
                            with self.assertRaisesRegex(ValueError, "invalid documentation image"):
                                release.verify(self.root, **options)

    def test_webp_still_canvas_matches_encoded_dimensions(self):
        # Wrap a 1x1 VP8 key frame or the first lossless animation frame
        # in an extended still image. Only change the VP8X canvas.
        lossy = base64.b64decode("UklGRiQAAABXRUJQVlA4IBgAAAAwAQCdASoBAAEAAUAmJaQAA3AA/v02aAA=")
        animation = self.webp_animation()
        lossless = animation[animation.index(b"VP8L"):animation.rindex(b"ANMF")]
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        for chunk in (lossy[12:], lossless):
            body = b"WEBPVP8X" + (10).to_bytes(4, "little") + bytes(10) + chunk
            image = b"RIFF" + len(body).to_bytes(4, "little") + body
            for offset in (None, 24, 27, "late"):
                payload = bytearray(image)
                if offset == "late":
                    # A VP8X after the bitstream would evade the size check.
                    payload[12:] = chunk + image[12:30]
                    payload[-6] = 1
                elif offset is not None:
                    payload[offset] = 1
                index.write_bytes(original)
                self.add_inventory_file("docs/images/still.webp", payload)
                for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                    with self.subTest(codec=chunk[:4], offset=offset, mode=list(options)):
                        if offset is None:
                            self.assertEqual(release.verify(self.root, **options), 4)
                        else:
                            with self.assertRaisesRegex(ValueError, "invalid documentation image"):
                                release.verify(self.root, **options)

    def test_webp_requires_complete_image_chunks_even_with_matching_hashes(self):
        animation = self.webp_animation()
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        self.add_inventory_file("docs/images/motion.webp", animation)
        self.assertEqual(release.verify(self.root), 4)
        # Keep the RIFF length correct while removing the image, overrunning
        # a frame boundary, dropping padding or leaving a partial chunk.
        chunks = animation[12:]
        for body in (b"", b"JUNK" + bytes(4), b"VP8L" + bytes(4),
                     chunks[:-1], chunks + b"x", chunks.replace(b"VP8L", b"JUNK"),
                     chunks.replace(b"VP8L\x0f", b"VP8L\x11")):
            index.write_bytes(original)
            payload = b"RIFF" + (4 + len(body)).to_bytes(4, "little") + b"WEBP" + body
            self.add_inventory_file("docs/images/motion.webp", payload)
            for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                with self.subTest(body=body, mode=list(options)):
                    with self.assertRaisesRegex(ValueError, "invalid documentation image"):
                        release.verify(self.root, **options)
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "invalid documentation image"):
            release.verify(self.root, history=True)

    def test_webp_frame_headers_with_matching_inventory_hashes(self):
        lossy = base64.b64decode("UklGRiQAAABXRUJQVlA4IBgAAAAwAQCdASoBAAEAAUAmJaQAA3AA/v02aAA=")
        lossless = base64.b64decode("UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAAAcQ/Y/+BwAAAA==")
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        for image, changes in (
            (lossy, ((0, 1), (3, 1), (6, 1), (8, 1))),  # interframe, sync, zero width/height
            (lossless, ((0, 1), (4, 0x20))),  # signature, version
        ):
            index.write_bytes(original)
            self.add_inventory_file("docs/images/still.webp", image)
            self.assertEqual(release.verify(self.root), 4)
            for offset, mask in changes:
                damaged = bytearray(image)
                damaged[20 + offset] ^= mask  # RIFF header plus chunk header
                index.write_bytes(original)
                self.add_inventory_file("docs/images/still.webp", damaged)
                for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                    with self.subTest(codec=image[12:16], offset=offset, mode=list(options)):
                        with self.assertRaisesRegex(ValueError, "invalid documentation image"):
                            release.verify(self.root, **options)

    def test_small_checkout_images_do_not_allocate_the_format_limit(self):
        for pack, name, payload in (
            (False, "motion.gif", base64.b64decode("R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7")),
            (True, "actions.webp", base64.b64decode("UklGRhoAAABXRUJQVlA4TA0AAAAvAAAAAAcQ/Y/+BwAAAA==")),
        ):
            with self.subTest(name=name):
                path = self.root / name
                path.write_bytes(payload)
                tracemalloc.start()
                try:
                    self.assertEqual(release.read_release_image(path, pack=pack), payload)
                    peak = tracemalloc.get_traced_memory()[1]
                finally:
                    tracemalloc.stop()
                self.assertLess(peak, 128 * 1024)

    @staticmethod
    def png_chunk(kind, payload):
        return (len(payload).to_bytes(4, "big") + kind + payload
                + zlib.crc32(kind + payload).to_bytes(4, "big"))

    def test_contact_sheet_rejects_invalid_png_header_with_valid_crc_and_hash(self):
        chunk = self.png_chunk
        name = "examples/character-pack/generated/jellune/contact-sheet.png"
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        tail = chunk(b"IDAT", zlib.compress(bytes(3))) + chunk(b"IEND", b"")
        # Start with a 1x1 grayscale + alpha sheet. Recompute both the chunk
        # CRC and inventory hash so neither integrity check masks the error.
        for field, value in ((0, 0), (1, 0), (0, 2**31), (1, 2**31),
                             (2, 4), (3, 1), (4, 1), (5, 1), (6, 2)):
            fields = [1, 1, 8, 4, 0, 0, 0]
            fields[field] = value
            header = struct.pack(">IIBBBBB", *fields)
            index.write_bytes(original)
            self.add_inventory_file(name, b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + tail)
            for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                with self.subTest(fields=fields, mode=list(options)):
                    with self.assertRaisesRegex(ValueError, "invalid character pack image"):
                        release.verify(self.root, **options)

    def test_contact_sheet_checks_palette_even_with_matching_crc_and_hash(self):
        chunk = self.png_chunk
        name = "examples/character-pack/generated/jellune/contact-sheet.png"
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        palette = chunk(b"PLTE", bytes(6))
        pixels = chunk(b"IDAT", zlib.compress(bytes(2)))
        end = chunk(b"IEND", b"")

        def install(depth, color, body):
            header = struct.pack(">IIBBBBB", 1, 1, depth, color, 0, 0, 0)
            index.write_bytes(original)
            self.add_inventory_file(name, b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + body + end)

        # A 1-bit indexed image can have at most two RGB entries.
        install(1, 3, palette + pixels)
        self.assertEqual(release.verify(self.root), 4)
        self.assertEqual(release.verify(self.root, expected_manifest_sha256=self.staged_digest()), 4)
        rgb = chunk(b"IDAT", zlib.compress(bytes(4)))
        install(8, 2, palette + rgb)
        self.assertEqual(release.verify(self.root), 4)
        for depth, color, body in (
            (1, 3, pixels), (1, 3, pixels + palette), (1, 3, palette * 2 + pixels),
            (1, 3, chunk(b"PLTE", b"") + pixels), (1, 3, chunk(b"PLTE", bytes(4)) + pixels),
            (1, 3, chunk(b"PLTE", bytes(9)) + pixels),
            (8, 2, chunk(b"PLTE", bytes(257 * 3)) + rgb),
            (1, 0, palette + pixels), (8, 4, palette + chunk(b"IDAT", zlib.compress(bytes(3)))),
        ):
            install(depth, color, body)
            for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                with self.subTest(color=color, length=len(body), mode=list(options)):
                    with self.assertRaisesRegex(ValueError, "invalid character pack image"):
                        release.verify(self.root, **options)

    def test_contact_sheet_requires_recognized_critical_png_chunks(self):
        chunk = self.png_chunk
        header = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
        pixels = chunk(b"IDAT", zlib.compress(bytes(2)))
        end = chunk(b"IEND", b"")
        name = "examples/character-pack/generated/jellune/contact-sheet.png"
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        for kind in (b"vpAg", b"VpAg", b"v1Ag", b"vpA\xff"):
            for before in (True, False):
                extra = chunk(kind, b"data")
                body = extra + pixels if before else pixels + extra
                index.write_bytes(original)
                self.add_inventory_file(name, header + body + end)
                for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                    with self.subTest(kind=kind, before=before, mode=list(options)):
                        if kind == b"vpAg":  # Unknown ancillary metadata is optional.
                            self.assertEqual(release.verify(self.root, **options), 4)
                        else:
                            with self.assertRaisesRegex(ValueError, "invalid character pack image"):
                                release.verify(self.root, **options)

    def test_contact_sheet_requires_intact_png_chunks_even_with_matching_hashes(self):
        chunk = self.png_chunk
        header = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", bytes.fromhex("00000001 00000001 0804000000"))
        pixels = zlib.compress(bytes(3))
        first, last = chunk(b"IDAT", pixels[:4]), chunk(b"IDAT", pixels[4:])
        end = chunk(b"IEND", b"")
        name = "examples/character-pack/generated/jellune/contact-sheet.png"
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        comment = chunk(b"tEXt", b"k\0v")
        self.add_inventory_file(name, header + first + last + comment + end)
        self.assertEqual(release.verify(self.root), 4)
        for body in (b"", chunk(b"IDAT", b""), first[:-1], first + last + b"x",
                     first + end + last, first + comment + last, header[8:] + first + last,
                     first + last[:-1] + bytes([last[-1] ^ 1])):
            index.write_bytes(original)
            self.add_inventory_file(name, header + body + end)
            for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                with self.subTest(body=body, mode=list(options)):
                    with self.assertRaisesRegex(ValueError, "invalid character pack image"):
                        release.verify(self.root, **options)
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "invalid character pack image"):
            release.verify(self.root, history=True)

    def test_generated_character_pack_images_have_own_limits(self):
        png = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR4nGNgYAAAAAMAAbitOmMAAAAASUVORK5CYII="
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

    def add_desktop_layers(self, *, base="a" * 40, overlay="a" * 40,
                           requires=release.STABLE_FULL_MANIFEST, overlay_rows=None):
        patch = json.loads((self.root / "patches/manifest.json").read_text())
        base_row = {"path": "module.py", "before_sha256": None, "after_sha256": "1" * 64}
        if overlay_rows is None:
            overlay_rows = [dict(base_row, before_sha256="1" * 64, after_sha256=None)]
        names = []
        for name, fields in (
            ("patches/stable-overlay/manifest.json",
             {"upstream_commit": overlay, "requires_manifest": requires, "files": overlay_rows}),
            (release.STABLE_FULL_MANIFEST, {"upstream_commit": base, "files": [base_row]}),
        ):
            if name == release.STABLE_FULL_MANIFEST and base is None:
                continue
            self.add_inventory_file(name, json.dumps({**patch, **fields}).encode())
            names.append(name)
        index = self.root / release.MANIFEST
        inventory = json.loads(index.read_text())
        inventory["additional_patch_manifests"] = names
        index.write_text(json.dumps(inventory))

    def test_desktop_layers_can_be_registered_in_either_order(self):
        self.add_desktop_layers()
        self.assertEqual(release.verify(self.root), 5)
        self.assertEqual(release.verify(self.root, expected_manifest_sha256=self.staged_digest()), 5)
        self.commit_release()
        self.assertEqual(release.verify(self.root, history=True), 5)

    def test_desktop_overlay_pin_mismatch_with_matching_inventory(self):
        self.add_desktop_layers(overlay="b" * 40)
        for digest in (None, self.staged_digest()):
            with self.subTest(staged=digest is not None), self.assertRaisesRegex(ValueError, "stable-overlay"):
                release.verify(self.root, expected_manifest_sha256=digest)
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "stable-overlay"):
            release.verify(self.root, history=True)

    def test_desktop_overlay_stale_target_with_matching_inventory(self):
        self.add_desktop_layers(overlay_rows=[
            {"path": "module.py", "before_sha256": "2" * 64, "after_sha256": None},
        ])
        for digest in (None, self.staged_digest()):
            with self.subTest(staged=digest is not None), self.assertRaisesRegex(ValueError, "boundary"):
                release.verify(self.root, expected_manifest_sha256=digest)
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "boundary"):
            release.verify(self.root, history=True)

    def test_desktop_target_alias_cannot_hide_a_stale_layer_boundary(self):
        self.add_desktop_layers(overlay_rows=[
            {"path": "./module.py", "before_sha256": "2" * 64, "after_sha256": None},
        ])
        for digest in (None, self.staged_digest()):
            with self.subTest(staged=digest is not None), self.assertRaisesRegex(ValueError, "target path"):
                release.verify(self.root, expected_manifest_sha256=digest)
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "target path"):
            release.verify(self.root, history=True)

    def test_desktop_targets_use_checkout_relative_git_names(self):
        for name in ("/file", "dir/../file", "dir//file", "file/", "dir/./file",
                     ".git/config", "dir/.Git/config", "dir\\file", "dir\0file", "C:/file"):
            layer = {"files": [{"path": name, "before_sha256": None, "after_sha256": "1" * 64}]}
            for layers in ((layer, None), (None, layer)):
                with self.subTest(name=name, base=layers[0] is layer), self.assertRaisesRegex(
                        ValueError, "target path"):
                    release._verify_desktop_targets(*layers)

    def test_desktop_overlay_new_target_outside_base(self):
        self.add_desktop_layers(overlay_rows=[
            {"path": "added.py", "before_sha256": None, "after_sha256": "3" * 64},
        ])
        self.assertEqual(release.verify(self.root), 5)

    def test_desktop_target_absent_on_both_sides_is_not_a_change(self):
        self.add_desktop_layers(overlay_rows=[
            {"path": "absent.py", "before_sha256": None, "after_sha256": None},
        ])
        for options in ({}, {"expected_manifest_sha256": self.staged_digest()}, {"history": True}):
            if options.get("history"):
                self.commit_release()
            with self.subTest(mode=list(options)), self.assertRaisesRegex(ValueError, "absent on both sides"):
                release.verify(self.root, **options)

    def test_desktop_mode_only_change_can_keep_the_same_digest(self):
        self.add_desktop_layers(overlay_rows=[
            {"path": "module.py", "before_sha256": "1" * 64, "after_sha256": "1" * 64},
        ])
        self.assertEqual(release.verify(self.root), 5)

    def test_desktop_overlay_cannot_install_below_a_base_file(self):
        self.add_desktop_layers(overlay_rows=[
            {"path": "module.py.bak", "before_sha256": None, "after_sha256": "3" * 64},
            {"path": "module.py/sub/file.py", "before_sha256": None, "after_sha256": "2" * 64},
        ])
        for options in ({}, {"expected_manifest_sha256": self.staged_digest()}, {"history": True}):
            if options.get("history"):
                self.commit_release()
            with self.subTest(mode=list(options)), self.assertRaisesRegex(ValueError, "file and directory"):
                release.verify(self.root, **options)

    def test_desktop_overlay_cannot_install_a_case_alias_of_a_base_file(self):
        self.add_desktop_layers(overlay_rows=[
            {"path": "Module.py", "before_sha256": None, "after_sha256": "2" * 64},
        ])
        for options in ({}, {"expected_manifest_sha256": self.staged_digest()}, {"history": True}):
            if options.get("history"):
                self.commit_release()
            with self.subTest(mode=list(options)), self.assertRaisesRegex(ValueError, "case-folded Desktop"):
                release.verify(self.root, **options)

    def test_desktop_final_tree_must_be_representable_on_windows(self):
        def layer(path, before, after):
            return {"files": [{"path": path, "before_sha256": before, "after_sha256": after}]}

        for name in ("app/Con.py", "aux .ts", "COM¹/view.ts", "app./view.ts", "app /view.ts",
                     "app/CONOUT$", "app/a?.ts"):
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "invalid Desktop target"):
                release._verify_desktop_targets(layer(name, None, "1" * 64), None)
        # Only the final tree is materialized by Desktop preparation.
        release._verify_desktop_targets(layer("nul.py", None, "1" * 64),
                                        layer("nul.py", "1" * 64, None))

    def test_desktop_checkout_component_limit_counts_utf8_bytes(self):
        def layer(path, before, after):
            return {"files": [{"path": path, "before_sha256": before, "after_sha256": after}]}

        digest = "1" * 64
        boundary = "é" * 126 + ".py"
        release._verify_desktop_targets(layer(f"{boundary}/{boundary}", None, digest), None)
        for path in ("a" * 256, "app/" + boundary + "x", "é" * 128 + "/module.py"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "Desktop target component"):
                release._verify_desktop_targets(layer("module.py", None, digest), layer(path, None, digest))
            # Deleted before checkout, so it need only be representable in Git.
            release._verify_desktop_targets(layer(path, None, digest), layer(path, digest, None))

    def test_desktop_case_aliases_include_parent_directories(self):
        def created(name):
            return {"path": name, "before_sha256": None, "after_sha256": "1" * 64}

        for first in ("app/Views", "app/Views/a.py"):
            with self.subTest(first=first), self.assertRaisesRegex(ValueError, "case-folded Desktop"):
                release._verify_desktop_targets({"files": [created(first)]},
                                                {"files": [created("app/views/b.py")]})

    def test_desktop_canonical_aliases_include_files_and_parent_directories(self):
        def created(path):
            return {"path": path, "before_sha256": None, "after_sha256": "1" * 64}

        for first, second in (("café.py", "cafe\u0301.py"),
                              ("CAFÉ/a.py", "cafe\u0301/b.py"),
                              ("café", "cafe\u0301/view.py")):
            with self.subTest(first=first), self.assertRaisesRegex(ValueError, "Desktop target collision"):
                release._verify_desktop_targets({"files": [created(first)]},
                                                {"files": [created(second)]})

        # Compare only coexisting siblings. Keep the exact Git spelling for deletions.
        original = created("café.py")
        deleted = dict(original, before_sha256="1" * 64, after_sha256=None)
        release._verify_desktop_targets({"files": [original, created("other/café.py")]},
                                        {"files": [deleted, created("cafe\u0301.py"), created("cafe.py")]})

    def test_desktop_case_only_rename_can_replace_a_deleted_target(self):
        self.add_desktop_layers(overlay_rows=[
            {"path": "module.py", "before_sha256": "1" * 64, "after_sha256": None},
            {"path": "Module.py", "before_sha256": None, "after_sha256": "1" * 64},
        ])
        self.assertEqual(release.verify(self.root), 5)

    def test_desktop_target_conflicts_include_upstream_and_intermediate_trees(self):
        def row(path, before, after):
            return {"path": path, "before_sha256": before, "after_sha256": after}

        digest = "1" * 64
        parent = row("pkg", digest, None)
        child = row("pkg/item.py", digest, None)
        for base, overlay in (
            ([child, parent], []),  # Both exist upstream.
            ([parent], [child]),  # An overlay-only input also exists upstream.
            ([row("pkg", None, digest)], [parent, child]),  # Both exist between layers.
        ):
            with self.subTest(base=base, overlay=overlay), self.assertRaisesRegex(
                    ValueError, "file and directory"):
                release._verify_desktop_targets({"files": base}, {"files": overlay} if overlay else None)

    def test_desktop_target_prefixes_can_be_reused_in_disjoint_trees(self):
        release._verify_desktop_targets({"files": [
            {"path": "pkg", "before_sha256": "1" * 64, "after_sha256": None},
            {"path": "pkg_extra", "before_sha256": None, "after_sha256": "2" * 64},
        ]}, {"files": [
            {"path": "pkg/item.py", "before_sha256": None, "after_sha256": "3" * 64},
        ]})

    def test_desktop_duplicate_target(self):
        row = {"path": "added.py", "before_sha256": None, "after_sha256": "3" * 64}
        self.add_desktop_layers(overlay_rows=[row, row])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            release.verify(self.root)

    def test_desktop_missing_hash_is_not_a_deletion(self):
        self.add_desktop_layers(overlay_rows=[{"path": "module.py", "before_sha256": "1" * 64}])
        with self.assertRaisesRegex(ValueError, "target"):
            release.verify(self.root)

    def test_desktop_overlay_requires_the_stable_base(self):
        self.add_desktop_layers(requires="patches/manifest.json")
        with self.assertRaisesRegex(ValueError, "stable-overlay"):
            release.verify(self.root)

    def test_desktop_overlay_without_base(self):
        self.add_desktop_layers(base=None)
        with self.assertRaisesRegex(ValueError, "stable-overlay"):
            release.verify(self.root)

    def test_desktop_layers_require_full_commit_even_when_pins_match(self):
        self.add_desktop_layers(base="abc", overlay="abc")
        with self.assertRaisesRegex(ValueError, "pinned upstream commit"):
            release.verify(self.root)

    def add_asset_archive(self, archive):
        stable_text = b"synthetic stable patch\n"
        self.add_inventory_file("patches/stable-full/0001-stable-full.patch", stable_text)
        self.add_inventory_file(release.DESKTOP_ASSET_PATCH, archive)
        stable_manifest = self.add_inventory_file(release.STABLE_FULL_MANIFEST, json.dumps({
            "patch_file": "patches/stable-full/0001-stable-full.patch",
            "patch_sha256": self.sha(stable_text),
            "upstream_commit": "a" * 40,
            "files": [{"path": "image.webp", "before_sha256": None, "after_sha256": "1" * 64}],
            "asset_patch_file": release.DESKTOP_ASSET_PATCH,
            "asset_patch_sha256": self.sha(archive),
        }).encode())
        index = self.root / release.MANIFEST
        manifest = json.loads(index.read_text())
        manifest["additional_patch_manifests"] = [release.STABLE_FULL_MANIFEST]
        index.write_text(json.dumps(manifest))
        return index, manifest, stable_manifest

    def test_tracks_only_the_declared_desktop_asset_archive(self):
        archive = gzip.compress(b"synthetic image diff\n", mtime=0)
        index, manifest, stable_manifest = self.add_asset_archive(archive)
        self.assertEqual(release.verify(self.root), 6)

        broken = json.loads(stable_manifest.read_text())
        broken["asset_patch_sha256"] = self.sha(b"unrelated")
        changed = json.dumps(broken).encode()
        stable_manifest.write_bytes(changed)
        next(row for row in manifest["files"] if row["path"] == release.STABLE_FULL_MANIFEST)["sha256"] = self.sha(changed)
        index.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "patch hash differs"):
            release.verify(self.root)

    def test_asset_archive_must_decompress_even_with_matching_hashes(self):
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        valid = gzip.compress(b"synthetic image diff\n", mtime=0)
        for archive in (valid[:-1], valid[:-8] + bytes(8), valid + b"junk",
                        valid[:10] + b"\xff", gzip.compress(b"", mtime=0),
                        gzip.compress(b" \n", mtime=0) + gzip.compress(b"\t", mtime=0)):
            index.write_bytes(original)
            self.add_asset_archive(archive)
            for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                with self.subTest(length=len(archive), mode=list(options)):
                    with self.assertRaisesRegex(ValueError, "asset patch"):
                        release.verify(self.root, **options)

    def test_asset_patch_text_across_members_with_matching_hashes(self):
        # Git binary diffs are text. Check the expanded stream, including
        # characters split across both a gzip member and a read boundary.
        index = self.root / release.MANIFEST
        original = index.read_bytes()
        prefix = b" " * (release.ASSET_CHUNK_BYTES - 1) + b"\xe3"
        first = gzip.compress(prefix, mtime=0)
        self.add_asset_archive(first + gzip.compress(b"\x80\x80diff", mtime=0))
        self.assertEqual(release.verify(self.root), 6)
        for tail in (b"\x80\x80\n", b"\x80", b"\x80\x80diff\0", b"\x80\x80diff\xff"):
            index.write_bytes(original)
            self.add_asset_archive(first + gzip.compress(tail, mtime=0))
            for options in ({}, {"expected_manifest_sha256": self.staged_digest()}):
                with self.subTest(tail=tail, mode=list(options)):
                    with self.assertRaisesRegex(ValueError, "asset patch"):
                        release.verify(self.root, **options)
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "asset patch"):
            release.verify(self.root, history=True)

    def test_asset_archive_cannot_also_declare_patches(self):
        index, manifest, _ = self.add_asset_archive(gzip.compress(b"image", mtime=0))
        manifest["additional_patch_manifests"].append(release.DESKTOP_ASSET_PATCH)
        index.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "asset patch cannot be a manifest"):
            release.verify(self.root)

    def test_compressed_asset_limit_still_applies_to_small_payloads(self):
        archive = gzip.compress(b"image", mtime=0)
        self.add_asset_archive(archive)
        with patch.object(release, "MAX_ASSET_PATCH_BYTES", len(archive) - 1):
            for digest in (None, self.staged_digest()):
                with self.assertRaisesRegex(ValueError, "asset patch is too large"):
                    release.verify(self.root, expected_manifest_sha256=digest)

    @unittest.skipIf(tracemalloc.is_tracing(), "preserve external allocation tracing")
    def test_asset_expansion_keeps_small_buffers_in_every_mode(self):
        # Exercise both a full blank member and nonblank data in the next.
        member = gzip.compress(b" " * (2 * 1024 * 1024), mtime=0)
        self.add_asset_archive(member + gzip.compress(b"image diff\n", mtime=0))
        self.assert_streamed_in_every_mode(6, max_peak=768 * 1024)

    def test_asset_expansion_limit_counts_all_gzip_members(self):
        member = gzip.compress(b"x" * 512, mtime=0)
        self.add_asset_archive(member + member)
        for options in ({}, {"expected_manifest_sha256": self.staged_digest()}, {"history": True}):
            if "history" in options:
                self.commit_release()
            with patch.object(release, "MAX_ASSET_PATCH_BYTES", 1024):
                self.assertEqual(release.verify(self.root, **options), 6)
            with patch.object(release, "MAX_ASSET_PATCH_BYTES", 1023):
                with self.assertRaisesRegex(ValueError, "expanded stable-full asset patch"):
                    release.verify(self.root, **options)

    @unittest.skipIf(tracemalloc.is_tracing(), "preserve external allocation tracing")
    def test_inventory_metadata_is_released_before_decoding_patch_layers(self):
        # Parsing either JSON document needs the bytes, text and decoded
        # value. The first value should be gone before parsing the second.
        note = "x" * (768 * 1024)
        layer = json.loads((self.root / "patches/manifest.json").read_bytes())
        name = "patches/extra/manifest.json"
        self.add_inventory_file(name, json.dumps(dict(layer, note=note)).encode())
        index = self.root / release.MANIFEST
        inventory = json.loads(index.read_bytes())
        inventory["additional_patch_manifests"] = [name]
        inventory["files"][-1]["note"] = note
        index.write_text(json.dumps(inventory))
        self.assert_streamed_in_every_mode(4, max_peak=7 * len(note) // 2)

    @unittest.skipIf(tracemalloc.is_tracing(), "preserve external allocation tracing")
    def test_patch_manifests_do_not_accumulate_across_layers(self):
        # Multiple layers can reuse the same patch. Only Desktop layers
        # need their decoded target lists after checking the patch hashes.
        payload = (self.root / "patches/manifest.json").read_bytes() + b" " * (256 * 1024)
        names = [f"patches/layer-{i}/manifest.json" for i in range(16)]
        for name in names:
            self.add_inventory_file(name, payload)
        index = self.root / release.MANIFEST
        inventory = json.loads(index.read_bytes())
        inventory["additional_patch_manifests"] = names
        index.write_text(json.dumps(inventory))
        self.assert_streamed_in_every_mode(3 + len(names), max_peak=len(names) * len(payload) // 2)

    @unittest.skipIf(tracemalloc.is_tracing(), "preserve external allocation tracing")
    def test_large_document_streams_in_every_mode(self):
        payload = b"a" * (8 * 1024 * 1024 - 1) + "🚀".encode()
        self.add_inventory_file("docs/verification.md", payload)
        self.assert_streamed_in_every_mode(4, max_peak=len(payload) // 2)

    def assert_streamed_in_every_mode(self, count, max_peak):
        for options in ({}, {"expected_manifest_sha256": self.staged_digest()}, {"history": True}):
            with self.subTest(mode=list(options)):
                if "history" in options:
                    self.commit_release()
                tracemalloc.start()
                try:
                    self.assertEqual(release.verify(self.root, **options), count)
                    peak = tracemalloc.get_traced_memory()[1]
                finally:
                    tracemalloc.stop()
                self.assertLess(peak, max_peak)

    def test_strict_utf8_across_large_text_boundaries(self):
        prefix = b"a" * (release.TEXT_CHUNK_BYTES - 1)
        for suffix in ("ก".encode(), "🚀".encode()):
            for tail in (suffix, suffix[:-1], suffix[:1] + b"x", suffix + b"\0"):
                with self.subTest(tail=tail):
                    manifest = self.root / release.MANIFEST
                    original = manifest.read_bytes()
                    path = self.add_inventory_file("docs/notes.md", prefix + tail)
                    try:
                        for digest in (None, self.staged_digest()):
                            if tail == suffix:
                                self.assertEqual(release.verify(self.root, expected_manifest_sha256=digest), 4)
                            else:
                                error = ValueError if tail.endswith(b"\0") else UnicodeDecodeError
                                with self.assertRaises(error):
                                    release.verify(self.root, expected_manifest_sha256=digest)
                    finally:
                        path.unlink()
                        manifest.write_bytes(original)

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

    @unittest.skipIf(tracemalloc.is_tracing(), "preserve external allocation tracing")
    def test_history_streams_neutral_identities(self):
        self.commit_release()
        # A second branch with enough rows to exceed the Python memory budget
        # if log output is collected and split into a list.
        record = (b"commit refs/heads/archive\n"
                  b"committer Hermes Legion <hermes-legion@users.noreply.github.com> 1700000000 +0000\n"
                  b"data 1\nx\n")
        subprocess.run(["git", "-C", str(self.root), "fast-import", "--quiet"],
                       input=record * 4096, check=True)
        self.assertEqual(self.git("rev-list", "--count", "archive"), "4096")
        tracemalloc.start()
        try:
            release._verify_git_identities(self.root, os.environ.copy())
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertLess(peak, 512 * 1024)

    def test_history_requires_complete_successful_log(self):
        self.commit_release()
        record = subprocess.check_output(
            ["git", "-C", str(self.root), "log", "-1", "--format=%an%x00%ae%x00%cn%x00%ce"])
        for output, code, error in (
            (b"", 0, ValueError),
            (record[:-1], 0, ValueError),
            (record, 1, subprocess.CalledProcessError),
        ):
            with self.subTest(size=len(output), code=code):
                # Simulate a log that closes early, including failure after
                # emitting a complete neutral record.
                with patch.object(subprocess, "Popen") as start:
                    child = start.return_value.__enter__.return_value
                    child.stdout = io.BytesIO(output)
                    child.wait.return_value = child.returncode = code
                    with self.assertRaises(error):
                        release._verify_git_identities(self.root, os.environ.copy())

    def test_history_requires_complete_successful_tree(self):
        self.commit_release()
        tree = subprocess.check_output(["git", "-C", str(self.root), "ls-tree", "-rz", "HEAD"])
        start = subprocess.Popen
        for suffix, code, error in (
            (b"100644 blob ", 0, ValueError),
            (b"x" * 65536, 0, ValueError),
            (b"", 1, subprocess.CalledProcessError),
        ):
            with self.subTest(extra=len(suffix), code=code):
                # Keep the real Git queries except for the final tree stream.
                def substitute(command, **kwargs):
                    if "ls-tree" not in command:
                        return start(command, **kwargs)
                    process = MagicMock()
                    process.__enter__.return_value = process
                    process.stdout = io.BytesIO(tree + suffix)
                    process.communicate.return_value = (tree + suffix, None)
                    process.poll.return_value = code
                    process.wait.return_value = process.returncode = code
                    return process

                with patch.object(subprocess, "Popen", substitute), self.assertRaises(error):
                    release.verify(self.root, history=True)

    def test_history_tree_records_can_span_reads(self):
        self.commit_release()
        tree = subprocess.check_output(["git", "-C", str(self.root), "ls-tree", "-rz", "HEAD"])
        # Split inside a path and immediately before its NUL terminator.
        split = tree.index(b"\t") + 2
        with patch.object(subprocess, "Popen") as start:
            child = start.return_value.__enter__.return_value
            child.stdout.read.side_effect = [tree[:split], tree[split:-1], tree[-1:], b""]
            child.wait.return_value = 0
            blobs = {}
            for entry in tree.rstrip(b"\0").split(b"\0"):
                metadata, name = entry.split(b"\t")
                blobs[name] = metadata.split()[-1]
            release._verify_git_tree(self.root, os.environ.copy(), blobs)
            self.assertFalse(blobs)

    def test_history_refuses_paths_that_cannot_be_staged(self):
        self.add_inventory_file("docs/release notes.md", b"Notes\n")
        self.assertEqual(release.verify(self.root), 4)
        with self.assertRaisesRegex(ValueError, "invalid staged release path"):
            release.verify(self.root, expected_manifest_sha256=self.staged_digest())
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "invalid staged release path"):
            release.verify(self.root, history=True)

    def test_history_refuses_case_colliding_directory_names(self):
        self.add_inventory_file("Docs/a.md", b"A\n")
        self.add_inventory_file("docs/b.md", b"B\n")
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "case-folded"):
            release.verify(self.root, history=True)

    def test_archive_path_depth_applies_before_publication_and_after_extraction(self):
        self.add_inventory_file("d/" * 15 + "ok.md", b"Notes\n")
        self.assertEqual(release.verify(self.root, expected_manifest_sha256=self.staged_digest()), 4)
        self.add_inventory_file("d/" * 16 + "deep.md", b"Notes\n")
        with self.assertRaisesRegex(ValueError, "path limit"):
            release.verify(self.root, expected_manifest_sha256=self.staged_digest())
        self.commit_release()
        with self.assertRaisesRegex(ValueError, "path limit"):
            release.verify(self.root, history=True)

    def test_installer_entry_limit_counts_the_manifest(self):
        with patch.object(release, "MAX_STAGED_ENTRIES", 4):
            self.assertEqual(release.verify(self.root, expected_manifest_sha256=self.staged_digest()), 3)
            self.add_inventory_file("docs/extra.md", b"Notes\n")
            with self.assertRaisesRegex(ValueError, "entry limit"):
                release.verify(self.root, expected_manifest_sha256=self.staged_digest())
            self.commit_release()
            with self.assertRaisesRegex(ValueError, "entry limit"):
                release.verify(self.root, history=True)

    def test_history_enforces_installer_byte_limits(self):
        self.commit_release()
        size = (self.root / release.MANIFEST).stat().st_size
        for name, cap in (("MAX_STAGED_MANIFEST_BYTES", size - 1), ("MAX_STAGED_FILE_BYTES", 10),
                          ("MAX_STAGED_TOTAL_BYTES", size + 10)):
            with self.subTest(name=name), patch.object(release, name, cap):
                with self.assertRaisesRegex(ValueError, "limit"):
                    release.verify(self.root, history=True)

    def assert_hidden_change_refused(self, name):
        target = self.root / name
        payload = target.read_bytes()
        target.write_bytes(payload + b"\n")
        self.commit_release()
        self.git("update-index", "--assume-unchanged", name)
        target.write_bytes(payload)
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(release.verify(self.root), 3)
        with self.assertRaisesRegex(ValueError, "committed inventory"):
            release.verify(self.root, history=True)

    def test_history_checks_committed_payload_when_status_is_clean(self):
        self.assert_hidden_change_refused("README.md")

    def test_history_checks_committed_manifest_when_status_is_clean(self):
        self.assert_hidden_change_refused(release.MANIFEST)

    def test_history_refuses_inventory_payload_missing_from_commit(self):
        self.add_inventory_file(".gitignore", b"README.md\n")
        self.commit_release()
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(self.git("ls-files", "README.md"), "")
        self.assertEqual(release.verify(self.root), 4)
        with self.assertRaisesRegex(ValueError, "committed inventory"):
            release.verify(self.root, history=True)

    def test_history_refuses_committed_cache_outside_inventory(self):
        self.commit_release()
        cache = self.root / "__pycache__"
        cache.mkdir()
        (cache / "extra.pyc").write_bytes(b"synthetic")
        self.git("add", "-f", "__pycache__/extra.pyc")
        self.git("-c", "user.name=Hermes Legion", "-c",
                 "user.email=hermes-legion@users.noreply.github.com", "commit", "-qm", "Cache")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(release.verify(self.root), 3)
        with self.assertRaisesRegex(ValueError, "committed inventory"):
            release.verify(self.root, history=True)

    def test_history_refuses_parent_repository_for_nested_export(self):
        kit = self.root / "export"
        kit.mkdir()
        for name in ("README.md", "patches", release.MANIFEST):
            (self.root / name).rename(kit / name)
        self.commit_release()
        self.assertEqual(release.verify(kit), 3)
        with self.assertRaisesRegex(ValueError, "complete checkout"):
            release.verify(kit, history=True)

    def commit_with_non_neutral_ancestor(self):
        self.commit_release()
        self.git("-c", "user.name=Synthetic Author", "-c",
                 "user.email=synthetic@example.invalid", "commit", "--allow-empty", "-qm", "Older")
        self.git("-c", "user.name=Hermes Legion", "-c",
                 "user.email=hermes-legion@users.noreply.github.com",
                 "commit", "--allow-empty", "-qm", "Current")

    def test_history_checks_original_ancestry_despite_local_graft(self):
        self.commit_with_non_neutral_ancestor()
        graft = self.root / ".git" / "info" / "grafts"
        graft.parent.mkdir(exist_ok=True)
        contents = self.git("rev-parse", "HEAD") + "\n"
        graft.write_text(contents, encoding="ascii")
        with self.assertRaisesRegex(ValueError, "non-neutral Git identity"):
            release.verify(self.root, history=True)
        self.assertEqual(graft.read_text(encoding="ascii"), contents)

    def test_history_refuses_shallow_checkout_with_hidden_author(self):
        self.commit_with_non_neutral_ancestor()
        with tempfile.TemporaryDirectory() as folder:
            clone = Path(folder) / "kit"
            self.git("clone", "-q", "--no-local", "--depth=1", ".", str(clone))
            self.assertEqual(release.verify(clone), 3)
            with patch.object(release, "_checkout_paths", wraps=release._checkout_paths) as walk:
                with self.assertRaisesRegex(ValueError, "complete checkout"):
                    release.verify(clone, history=True)
                walk.assert_not_called()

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

    def test_history_ignores_inherited_git_directory(self):
        self.commit_release()
        with tempfile.TemporaryDirectory() as tmp:
            foreign = shutil.copytree(self.root / ".git", Path(tmp) / "foreign")
            self.git("rm", "--cached", "README.md")
            with patch.dict(os.environ, {"GIT_DIR": str(foreign)}):
                self.assertEqual(self.git("status", "--porcelain"), "")
                with self.assertRaisesRegex(ValueError, "release checkout is not clean"):
                    release.verify(self.root, history=True)
                self.assertEqual(os.environ["GIT_DIR"], str(foreign))

    def test_history_uses_release_index_despite_inherited_index(self):
        self.commit_release()
        target = self.root / "README.md"
        original = target.read_bytes()
        target.write_bytes(b"staged only\n")
        self.git("add", target.name)
        target.write_bytes(original)
        alternate = str(self.root / ".git" / "alternate-index")
        with patch.dict(os.environ, {"GIT_INDEX_FILE": alternate}):
            self.git("read-tree", "HEAD")
            self.assertEqual(self.git("status", "--porcelain"), "")
            with self.assertRaisesRegex(ValueError, "release checkout is not clean"):
                release.verify(self.root, history=True)
            self.assertEqual(os.environ["GIT_INDEX_FILE"], alternate)
        self.assertEqual(self.git("show", ":" + target.name), "staged only")

    def test_history_checks_untracked_files_even_when_status_hides_them(self):
        self.commit_release()
        self.git("config", "status.showUntrackedFiles", "no")
        cache = self.root / "__pycache__"
        cache.mkdir()
        (cache / "extra.pyc").write_bytes(b"synthetic")
        self.assertEqual(self.git("status", "--porcelain"), "")
        self.assertEqual(release.verify(self.root), 3)
        with self.assertRaisesRegex(ValueError, "release checkout is not clean"):
            release.verify(self.root, history=True)
        # A project exclusion still applies, as with default Git status.
        (self.root / ".git/info/exclude").write_text("__pycache__/\n")
        self.assertEqual(release.verify(self.root, history=True), 3)
        self.assertEqual(self.git("config", "status.showUntrackedFiles"), "no")

    @unittest.skipIf(tracemalloc.is_tracing(), "preserve external allocation tracing")
    def test_history_bounds_dirty_status_output(self):
        self.commit_release()
        # Staged additions absent from disk leave the inventory walk clean.
        blob = self.git("rev-parse", "HEAD:README.md")
        entries = "".join(f"100644 {blob}\tgenerated-{'x' * 100}-{i}\n" for i in range(8192))
        subprocess.run(["git", "-C", str(self.root), "update-index", "--index-info"],
                       input=entries, text=True, check=True)
        tracemalloc.start()
        try:
            with self.assertRaisesRegex(ValueError, "release checkout is not clean"):
                release.verify(self.root, history=True)
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        self.assertLess(peak, 768 * 1024)

    def test_history_refuses_empty_failed_status(self):
        self.commit_release()
        start = subprocess.Popen

        def substitute(command, **kwargs):
            if "status" in command:
                command = ["git", "invalid-status-fixture"]
            return start(command, **kwargs)

        with patch.object(subprocess, "Popen", substitute), self.assertRaises(subprocess.CalledProcessError):
            release.verify(self.root, history=True)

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

    def test_history_checks_original_author_despite_local_replacement(self):
        self.commit_release()
        self.git("-c", "user.name=Synthetic Author", "-c",
                 "user.email=synthetic@example.invalid", "commit", "--allow-empty", "-qm", "Other")
        self.git("replace", "HEAD", "HEAD^")
        with self.assertRaisesRegex(ValueError, "non-neutral Git identity"):
            release.verify(self.root, history=True)
        self.assertEqual(self.git("replace", "-l"), self.git("rev-parse", "HEAD"))

    def test_history_rejects_non_neutral_identity_on_another_branch(self):
        self.commit_release()
        self.git("checkout", "-qb", "other")
        self.git("-c", "user.name=Synthetic Author", "-c",
                 "user.email=synthetic@example.invalid", "commit", "--allow-empty", "-qm", "Other")
        self.git("checkout", "-q", "main")
        with patch.object(release, "_checkout_paths", wraps=release._checkout_paths) as walk:
            with self.assertRaisesRegex(ValueError, "non-neutral Git identity"):
                release.verify(self.root, history=True)
            walk.assert_not_called()

    def add_additional_patch(self, *, patch_file="patches/extra.patch", checksum=None,
                             payload=b"additional synthetic patch\n"):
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

    @unittest.skipIf(tracemalloc.is_tracing(), "preserve external allocation tracing")
    def test_verify_streams_patch_in_every_mode(self):
        prefix = b"a" * (release.TEXT_CHUNK_BYTES - 1)
        # Keep the patch at least 8 MiB as the decoder buffer changes.
        # A single non-BMP character can widen a whole decoded chunk.
        payload = (prefix + "🚀".encode()) * (8 * 1024 * 1024 // release.TEXT_CHUNK_BYTES)
        self.add_additional_patch(payload=payload)
        self.assert_streamed_in_every_mode(5, max_peak=1024 * 1024)

    def test_blank_patch_with_regenerated_checksums(self):
        # Split an ideographic space across the UTF-8 decoder boundary.
        unicode_blank = b" " * (release.TEXT_CHUNK_BYTES - 1) + "\u3000\u00a0\n".encode()
        for payload in (b"", b" \t\r\n" * release.TEXT_CHUNK_BYTES, unicode_blank):
            self.add_additional_patch(payload=payload)
            for digest in (None, self.staged_digest()):
                with self.subTest(size=len(payload), staged=digest is not None):
                    with self.assertRaisesRegex(ValueError, "empty release patch"):
                        release.verify(self.root, expected_manifest_sha256=digest)

        self.commit_release()
        with self.assertRaisesRegex(ValueError, "empty release patch"):
            release.verify(self.root, history=True)

    def test_patch_can_start_with_a_blank_chunk(self):
        self.add_additional_patch(payload=b" " * release.TEXT_CHUNK_BYTES + b"synthetic patch\n")
        self.assertEqual(release.verify(self.root), 5)

    def test_streamed_patch_rejects_invalid_tail_with_matching_hash(self):
        prefix = b"x" * (release.TEXT_CHUNK_BYTES - 1)
        for tail, error in ((b"\xe0\xb8", UnicodeDecodeError), (b"x\0", ValueError)):
            self.add_additional_patch(payload=prefix + tail)
            for digest in (None, self.staged_digest()):
                with self.subTest(tail=tail, staged=digest is not None), self.assertRaises(error):
                    release.verify(self.root, expected_manifest_sha256=digest)

    def test_inventory_refuses_unregistered_patch_manifest(self):
        name = "patches/example/manifest.json"
        self.add_inventory_file(name, json.dumps({
            "patch_file": "patches/change.patch",
            "patch_sha256": "0" * 64,
        }).encode())
        for digest in (None, self.staged_digest()):
            with self.subTest(staged=digest is not None):
                with self.assertRaisesRegex(ValueError, "unregistered patch manifest"):
                    release.verify(self.root, expected_manifest_sha256=digest)

    def test_inventory_refuses_an_unregistered_patch(self):
        self.add_inventory_file("patches/example/unused.patch", b"orphan patch\n")
        for digest in (None, self.staged_digest()):
            with self.subTest(staged=digest is not None):
                with self.assertRaisesRegex(ValueError, "unregistered patch file"):
                    release.verify(self.root, expected_manifest_sha256=digest)

    def test_matching_document_digest_does_not_make_an_upgrade_patch(self):
        self.add_upgrade(path="README.md", checksum=self.sha((self.root / "README.md").read_bytes()))
        for digest in (None, self.staged_digest()):
            with self.subTest(staged=digest is not None):
                with self.assertRaisesRegex(ValueError, "invalid patch file"):
                    release.verify(self.root, expected_manifest_sha256=digest)

    def test_declared_upstream_must_match_the_verified_manifest(self):
        self.add_additional_patch()
        path = self.root / release.MANIFEST
        inventory = json.loads(path.read_text())
        inventory["upstream_patch_manifest"] = "patches/extra-manifest.json"
        path.write_text(json.dumps(inventory))
        for digest in (None, self.staged_digest()):
            with self.subTest(staged=digest is not None):
                with self.assertRaisesRegex(ValueError, "upstream patch manifest"):
                    release.verify(self.root, expected_manifest_sha256=digest)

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

    def test_checkout_rejects_unlisted_files_before_reading_payloads(self):
        original = Path.open

        def checked_open(path, *args, **kwargs):
            self.assertNotEqual(path, extra, "opened an unlisted file")
            return original(path, *args, **kwargs)

        for name in ("extra.patch", "docs/images/extra.gif"):
            with self.subTest(name=name):
                extra = self.root / name
                extra.parent.mkdir(parents=True, exist_ok=True)
                extra.write_bytes(b"unlisted")
                try:
                    with patch.object(Path, "open", checked_open):
                        with self.assertRaisesRegex(ValueError, "unlisted"):
                            release.verify(self.root)
                finally:
                    extra.unlink()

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
