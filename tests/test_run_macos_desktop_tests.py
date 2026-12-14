"""Check the isolated Desktop test launch configuration."""
from contextlib import nullcontext
from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path
import select
import signal
from subprocess import CompletedProcess
import tempfile
import unittest
from unittest.mock import Mock, call, patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/run_macos_desktop_tests.py"
SPEC = spec_from_file_location("run_macos_desktop_tests", SCRIPT)
runner = module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


class MacDesktopRunnerTests(unittest.TestCase):
    def test_launch_uses_the_fence_short_paths_and_unprivileged_probe(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            checkout = root / "source"
            scratch = root / "s"
            fence = root / "loopback.sb"
            hermes_python = root / "venv/bin/python"
            (checkout / "apps/desktop").mkdir(parents=True)
            scratch.mkdir()
            fence.touch()
            selected_node = root / "selected/node"
            selected_node.parent.mkdir()
            versioned_node = root / "node22"
            versioned_node.touch()
            selected_node.symlink_to(versioned_node)
            with (
                patch.object(runner.shutil, "which", return_value=str(selected_node)),
                patch.object(runner.os, "access", return_value=True),
                patch.object(runner.shutil, "copyfile", side_effect=lambda _, dest: dest.touch()),
                patch.object(runner.subprocess, "run", return_value=CompletedProcess([], 0)) as codesign,
                patch.object(runner, "run_vitest", return_value=7) as run,
            ):
                result = runner.run(checkout, scratch, fence, hermes_python, ["--project", "electron"])

            self.assertEqual(result, 7)
            probe = scratch / "bin/ps"
            self.assertEqual(probe.stat().st_mode & 0o7777, 0o755)
            self.assertEqual(codesign.call_args.args[0][-1], str(probe))
            command = run.call_args.args[0]
            self.assertEqual(command[:3], ["/usr/bin/sandbox-exec", "-f", str(fence)])
            self.assertEqual(command[-2:], ["--project", "electron"])
            env = run.call_args.kwargs["env"]
            self.assertEqual(env["HOME"], str(scratch / "h"))
            self.assertEqual(env["HERMES_TEST_SOCKET_TMPDIR"], str(scratch / "u"))
            self.assertEqual(env["HERMES_TEST_PYTHON"], str(hermes_python))
            self.assertEqual(env["PATH"].split(os.pathsep)[:2],
                             [str(probe.parent), str(selected_node.parent)])

    @unittest.skipUnless(hasattr(select, "kqueue"), "requires Darwin process event observation")
    def test_cancellation_during_launch_or_exit_kills_group_before_reaping(self):
        for when, signum in (("launch", signal.SIGINT), ("exit", signal.SIGTERM)):
            with self.subTest(when=when):
                saved = signal.getsignal(signum)
                process = Mock(pid=123, returncode=None)
                order = Mock()
                order.attach_mock(process.wait, "wait")
                events = Mock()

                def spawn(*_args, **_kwargs):
                    if when == "launch":
                        signal.raise_signal(signum)
                    return nullcontext(process)

                def observe(*_args):
                    signal.raise_signal(signum)
                    return [object()]  # The leader exited, but has not been reaped.

                events.control.side_effect = observe
                with (
                    patch.object(runner.subprocess, "Popen", side_effect=spawn) as popen,
                    patch.object(runner.select, "kqueue", return_value=events),
                    patch.object(runner.os, "killpg", order.killpg),
                ):
                    result = runner.run_vitest(["vite"], cwd="/tmp", env={})

                self.assertEqual(result, 128 + signum)
                popen.assert_called_once_with(["vite"], cwd="/tmp", env={}, start_new_session=True)
                self.assertEqual(events.control.call_count, int(when == "exit"))
                events.close.assert_called_once_with()
                self.assertEqual(order.mock_calls, [call.killpg(123, signal.SIGKILL), call.wait()])
                self.assertEqual(signal.getsignal(signum), saved)
