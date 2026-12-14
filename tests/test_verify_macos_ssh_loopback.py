"""Exercise shutdown races without starting an SSH service."""
from contextlib import ExitStack, suppress
import errno
from importlib.util import module_from_spec, spec_from_file_location
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, call, patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/verify_macos_ssh_loopback.py"
SPEC = spec_from_file_location("verify_macos_ssh_loopback", SCRIPT)
verifier = module_from_spec(SPEC)
SPEC.loader.exec_module(verifier)


class LoopbackShutdownTests(unittest.TestCase):
    def test_fifo_receipt_with_no_writer_does_not_stall_cleanup(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            os.mkfifo(root / "guard-cancel")
            (root / "guard-handoff").write_text("23\n")
            # Run in a bounded subprocess so a regression cannot hang the suite.
            probe = """
import errno
from pathlib import Path
import runpy
import sys

scope = runpy.run_path(sys.argv[1])
cleanup = scope["clean_workers"]
root = Path(sys.argv[2])
stopped = []
cleanup.__globals__["stop_recorded_process"] = lambda pid, *args, **kwargs: stopped.append(pid)
try:
    cleanup(root)
except OSError as error:
    assert error.errno == errno.EINVAL and Path(error.filename) == root / "guard-cancel", error
else:
    raise AssertionError("the FIFO receipt was accepted")
assert stopped == [23], stopped
"""
            result = subprocess.run(
                [sys.executable, "-I", "-S", "-B", "-c", probe, str(SCRIPT), str(root)],
                capture_output=True, text=True, timeout=3,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_symbolic_link_receipt_does_not_use_target_pid(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            target = root / "other-pids"
            target.write_text("23\n")
            (root / "driver-crash-clients").symlink_to(target)
            with patch.object(verifier, "stop_recorded_process") as stop:
                with self.assertRaises(OSError) as raised:
                    verifier.clean_driver_clients(root, "crash", 17)
            self.assertEqual(raised.exception.errno, errno.ELOOP)
            self.assertEqual(target.read_text(), "23\n")
            stop.assert_not_called()

    def test_unreadable_worker_receipt_does_not_skip_later_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "guard-cancel").mkdir()
            (root / "guard-handoff").write_text("23\n")
            with patch.object(verifier, "stop_recorded_process") as stop:
                with self.assertRaises(IsADirectoryError):
                    verifier.clean_workers(root)
            stop.assert_called_once_with(23, str(root), driver_group=None)

    def test_failed_client_stop_does_not_skip_later_pid_in_receipt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "driver-crash-clients").write_text("23\n31 32\n41\n")
            denial = PermissionError("first recorded client stop denied")
            with patch.object(verifier, "stop_recorded_process", side_effect=[denial, None]) as stop:
                with self.assertRaises(PermissionError) as raised:
                    verifier.clean_driver_clients(root, "crash", 17)
            self.assertIs(raised.exception, denial)
            marker = f" -o UserKnownHostsFile={root / 'known-hosts'} "
            self.assertEqual(stop.call_args_list, [
                call(23, marker, driver_group=17),
                call(41, marker, driver_group=17),
            ])

    def test_reaped_driver_still_cleans_recorded_client(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            ready = root / "driver-crash-clients"
            fifo = root / "hold-client"
            os.mkfifo(fifo)
            marker = f"UserKnownHostsFile={root / 'known-hosts'}"
            driver_code = """
from pathlib import Path
import os
import subprocess
import sys

client = subprocess.Popen(
    ['/bin/sh', '-c', 'read -r line < "$1"', 'fixture-ssh', sys.argv[1], '-o', sys.argv[2], 'probe'],
    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)
Path(sys.argv[3]).write_text(str(client.pid) + '\\n')
os._exit(86)
"""
            with ExitStack() as stack:
                driver = verifier.register_process(stack, subprocess.Popen(
                    [sys.executable, "-I", "-S", "-c", driver_code, str(fifo), marker, str(ready)],
                    start_new_session=True,
                ))
                self.assertEqual(driver.wait(timeout=4), 86)
                pid = int(ready.read_text())
                try:
                    self.assertEqual(os.getpgid(pid), driver.pid)
                    self.assertTrue(verifier.alive(pid))
                    # macOS refuses to start its setuid ps in the companion test fence.
                    command = f'/bin/sh -c read -r line < "$1" fixture-ssh {fifo} -o {marker} probe'
                    with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess(
                        [], 0, stdout=command,
                    )) as inspect:
                        verifier.clean_driver_clients(root, "crash", driver.pid)
                    inspect.assert_called_once_with(
                        ["/bin/ps", "-ww", "-p", str(pid), "-o", "command="],
                        capture_output=True, text=True, timeout=3,
                    )
                    self.assertFalse(verifier.alive(pid))
                finally:
                    if verifier.alive(pid):
                        with suppress(ProcessLookupError):
                            os.kill(pid, signal.SIGKILL)
                        verifier.wait_for(lambda: not verifier.alive(pid), "test client survived cleanup")

    def test_recorded_cleanup_requires_its_group_and_exact_fixture_argument(self):
        with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
            root = Path(directory)
            receipt = root / "driver-crash-clients"
            marker = f"UserKnownHostsFile={root / 'known-hosts'}"
            for argument, group_offset in ((marker, 1), (marker + "-unrelated", 0)):
                process = verifier.register_process(stack, subprocess.Popen(
                    ["/bin/sh", "-c", "read -r line", "fixture-ssh", "-o", argument, "probe"],
                    stdin=subprocess.PIPE, start_new_session=True,
                ))
                receipt.write_text(f"{process.pid}\n")
                with patch.object(subprocess, "run", return_value=subprocess.CompletedProcess(
                    [], 0, stdout=" ".join(process.args),
                )):
                    verifier.clean_driver_clients(root, "crash", process.pid + group_offset)
                self.assertIsNone(process.poll())

    def test_running_process_is_reaped_and_pipes_close_after_body_failure(self):
        failure = RuntimeError("fixture failed")
        with self.assertRaises(RuntimeError) as raised:
            with ExitStack() as stack:
                process = verifier.register_process(stack, subprocess.Popen(
                    [sys.executable, "-I", "-S", "-c", "import sys; sys.stdin.read()"],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    start_new_session=True,
                ))
                self.assertIsNone(process.poll())
                self.assertTrue(all(not stream.closed for stream in (process.stdin, process.stdout, process.stderr)))
                raise failure

        self.assertIs(raised.exception, failure)
        self.assertEqual(process.returncode, -signal.SIGKILL)
        self.assertTrue(all(stream.closed for stream in (process.stdin, process.stdout, process.stderr)))

    def test_exited_process_closes_captured_pipes_and_preserves_shared_log(self):
        with tempfile.TemporaryFile() as log:
            with ExitStack() as stack:
                process = verifier.register_process(stack, subprocess.Popen(
                    [sys.executable, "-I", "-S", "-c", "print('fixture output')"],
                    stdin=subprocess.PIPE, stdout=log, stderr=subprocess.PIPE,
                    start_new_session=True,
                ))
                self.assertEqual(process.wait(timeout=4), 0)
                self.assertIsNone(process.stdout)
                self.assertFalse(process.stdin.closed)
                # Buffer input with no reader so teardown encounters a broken pipe.
                process.stdin.write(b"buffered input")

            self.assertTrue(process.stdin.closed)
            self.assertTrue(process.stderr.closed)
            self.assertFalse(log.closed)
            log.seek(0)
            self.assertEqual(log.read(), b"fixture output\n")

    def test_full_input_pipe_closes_when_stopping_fails(self):
        process = subprocess.Popen(
            [sys.executable, "-I", "-S", "-c", "import signal; signal.pause()"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            start_new_session=True,
        )
        self.addCleanup(verifier.stop, process)
        fd = process.stdin.fileno()
        os.set_blocking(fd, False)
        for block in (b"x" * select.PIPE_BUF, b"x"):
            with self.assertRaises(BlockingIOError):
                while True:
                    os.write(fd, block)
        os.set_blocking(fd, True)
        process.stdin.write(b"buffered")

        # A regression must fail the test instead of blocking in close().
        watchdog_fired = threading.Event()

        def release_reader():
            watchdog_fired.set()
            process.kill()

        watchdog = threading.Timer(2, release_reader)
        denial = PermissionError(errno.EPERM, "fixture denied the group signal")
        watchdog.start()
        try:
            with patch.object(verifier, "stop", side_effect=denial):
                with self.assertRaises(PermissionError) as raised:
                    with ExitStack() as stack:
                        verifier.register_process(stack, process)
            self.assertIs(raised.exception, denial)
            self.assertFalse(watchdog_fired.is_set(), "closing the full input pipe waited for the child")
            self.assertIsNone(process.poll())
            self.assertTrue(all(pipe.closed for pipe in (process.stdin, process.stdout, process.stderr)))
        finally:
            watchdog.cancel()
            watchdog.join()

    def test_reaps_the_child_when_it_exits_during_the_denied_signal(self):
        cleanup = Mock()
        with subprocess.Popen([sys.executable, "-I", "-S", "-c", "import sys; sys.stdin.read()"],
                              stdin=subprocess.PIPE, start_new_session=True) as process:
            def exit_after_poll(_pid, _sig):
                process.stdin.close()
                raise PermissionError(errno.EPERM, "fixture denied the group signal")

            with patch.object(verifier.os, "killpg", side_effect=exit_after_poll) as kill_group:
                with ExitStack() as stack:
                    stack.callback(cleanup)
                    stack.callback(verifier.stop, process)

            self.assertEqual(process.returncode, 0)
            kill_group.assert_called_once_with(process.pid, signal.SIGKILL)
        cleanup.assert_called_once_with()

    def test_preserves_the_denial_when_the_child_does_not_exit(self):
        cleanup = Mock()
        denial = PermissionError(errno.EPERM, "fixture denied the group signal")
        process = Mock(spec=subprocess.Popen, pid=321, stdin=None, stdout=Mock(), stderr=Mock())
        process.poll.return_value = None
        process.wait.side_effect = subprocess.TimeoutExpired("fixture", 4)

        with patch.object(verifier.os, "killpg", side_effect=denial) as kill_group:
            with self.assertRaises(PermissionError) as raised:
                with ExitStack() as stack:
                    stack.callback(cleanup)
                    verifier.register_process(stack, process)

        self.assertIs(raised.exception, denial)
        process.wait.assert_called_once_with(timeout=4)
        kill_group.assert_called_once_with(process.pid, signal.SIGKILL)
        for stream in (process.stdout, process.stderr):
            stream.close.assert_called_once_with()
        cleanup.assert_called_once_with()
