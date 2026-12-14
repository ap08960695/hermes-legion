"""Run the packaged SSH helper command under a local shell and real lock."""
from contextlib import contextmanager
import hashlib
from pathlib import Path
import os
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches/stable-full/0001-stable-full.patch"
HELPER = "apps/desktop/electron/ssh-exec-lifetime.ts"
NODE = shutil.which("node")
LOCKER = "lockf" if sys.platform == "darwin" else "flock"
LOCKER_PATH = shutil.which(LOCKER)


@unittest.skipUnless(NODE and LOCKER_PATH, "Node and the platform lock utility are required")
class DesktopSshSlotWaitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        support = subprocess.run(
            [NODE, "--experimental-strip-types", "-e", ""], capture_output=True, timeout=10,
        )
        if support.returncode:
            raise unittest.SkipTest("Node with TypeScript type stripping is required")

        marker = f"diff --git a/{HELPER} b/{HELPER}\n"
        section = PATCH.read_text(encoding="utf-8").split(marker, 1)[1]
        section = section.partition("\ndiff --git ")[0]
        source = "\n".join(line[1:] for line in section.splitlines()
                           if line.startswith("+") and not line.startswith("+++ "))
        _td1 = tempfile.TemporaryDirectory()
        cls.addClassCleanup(_td1.cleanup)
        scratch = Path(_td1.name)
        cls.module = scratch / "ssh-exec-lifetime.mts"
        cls.module.write_text(source + "\n", encoding="utf-8")

    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        hermes_dir = self.home / ".hermes"
        ssh_dir = hermes_dir / "desktop-ssh"
        slot_dir = ssh_dir / "helper-slots-v1"
        self.slot_directories = (hermes_dir, ssh_dir, slot_dir)
        for directory in self.slot_directories:
            directory.mkdir(mode=0o700)
        self.slot = slot_dir / "0.lock"
        self.slot.touch(mode=0o600)
        bin_dir = self.home / "bin"
        bin_dir.mkdir()
        self.environment = {"HOME": str(self.home), "PATH": f"{bin_dir}:{os.defpath}"}
        self.locker = bin_dir / LOCKER
        self.locker.write_text(f"""#!/bin/sh
{shlex.quote(LOCKER_PATH)} "$@"
status=$?
printf '%s\n' "$status" >> "$HOME/lock-attempts"
exit "$status"
""", encoding="utf-8")
        self.locker.chmod(0o700)
        self.python = bin_dir / "python3"
        self.python.write_text(f"""#!/bin/sh
printf '%s\n' "$6" > "$HOME/guard-budget"
exec {shlex.quote(sys.executable)} "$@"
""", encoding="utf-8")
        self.python.chmod(0o700)

    def run_node(self, source, *args):
        result = subprocess.run(
            [NODE, "--expose-gc", "--experimental-strip-types", "--input-type=module", "-e", """
import { pathToFileURL } from 'node:url'
const { leasedSshExec } = await import(pathToFileURL(process.argv[1]))
// V8 frees ArrayBuffer backing stores off-thread after gc(); let those frees land before a
// memoryUsage() baseline, or an earlier buffer released mid-measurement makes the delta come
// out below the frame size (the old intermittent 1-in-4 kit failure).
const settle = async () => { for (let i = 0; i < 3; i++) { globalThis.gc(); await new Promise(r => setTimeout(r, 5)) } }
""" + source, str(self.module), *args],
            capture_output=True, text=True, timeout=10,
        )
        if os.environ.get("LEGION_REPORT_FRAME_ALLOCATIONS") == "1" and result.stderr:
            print(result.stderr, file=sys.stderr, end="", flush=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    @contextmanager
    def start(self, timeout_ms, payload_command="exit 99", *, shell="/bin/sh"):
        command = self.run_node("""
process.stdout.write(leasedSshExec(process.argv[3], undefined, Number(process.argv[2])).command)
""", str(timeout_ms), payload_command)
        with subprocess.Popen(
            [shell, "-c", command], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, env=self.environment, cwd=self.home, start_new_session=True,
        ) as proc:
            try:
                yield proc
            finally:
                if proc.poll() is None:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    proc.wait(timeout=5)

    def wait_for_busy_poll(self, proc):
        attempts = self.home / "lock-attempts"
        deadline = time.monotonic() + 2
        while time.monotonic() < deadline and proc.poll() is None:
            if attempts.exists() and "75" in attempts.read_text().splitlines():
                return
            time.sleep(0.01)
        self.fail("The local command never observed its occupied kernel slot")

    def record_lock_pauses(self, *, sleep):
        wrapper = self.home / "bin/sleep"
        wait = 'exec /bin/sleep "$@"\n' if sleep else ""
        wrapper.write_text('#!/bin/sh\nprintf \'%s\\n\' "$1" >> "$HOME/lock-pauses"\n' + wait,
                           encoding="utf-8")
        wrapper.chmod(0o700)
        return self.home / "lock-pauses"

    def record_lockf_requests(self, *, expire_timed=False):
        wrapper = self.locker.read_text()
        trace = 'printf \'%s\\n\' "$*" >> "$HOME/lockf-requests"\n'
        if expire_timed:
            trace += 'if [ "$3" = 1 ]; then printf "75\\n" >> "$HOME/lock-attempts"; exit 75; fi\n'
        self.locker.write_text(wrapper.replace("#!/bin/sh\n", "#!/bin/sh\n" + trace, 1))
        return self.home / "lockf-requests"

    def test_occupied_slot_times_out_with_open_or_closed_input(self):
        import fcntl

        attempts = self.home / "lock-attempts"
        with self.slot.open("ab") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            for close_input in (False, True):
                attempts.unlink(missing_ok=True)
                with self.subTest(close_input=close_input), self.start(1350) as proc:
                    if close_input:
                        proc.stdin.close()
                    self.wait_for_busy_poll(proc)
                    try:
                        self.assertEqual(proc.wait(timeout=2), 124)
                    except subprocess.TimeoutExpired:
                        raise self.failureException(
                            "The occupied-slot command kept polling past its budget"
                        ) from None
                    self.assertEqual(attempts.read_text().splitlines(), ["75"] * 4)
                    self.assertEqual(proc.stdout.read(), b"")
                    self.assertFalse((self.home / "guard-budget").exists())

    def test_guard_gets_remaining_budget_if_slot_opens_after_busy_poll(self):
        import fcntl

        pauses = self.record_lock_pauses(sleep=True) if LOCKER == "lockf" else None
        with self.slot.open("ab") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.start(2500) as proc:
                self.wait_for_busy_poll(proc)
                fcntl.flock(owner, fcntl.LOCK_UN)
                proc.stdin.write(b"invalid\n")
                proc.stdin.close()
                self.assertEqual(proc.wait(timeout=3), 125)
                self.assertIn(b"Invalid SSH helper input length", proc.stderr.read())
                budget = float((self.home / "guard-budget").read_text())
                attempts = (self.home / "lock-attempts").read_text().splitlines()
                self.assertEqual(attempts[-1], "0")
                if pauses:
                    charged = sum(round(float(pause) * 1000) for pause in pauses.read_text().splitlines())
                else:
                    charged = 100 * attempts.count("75")
                self.assertEqual(budget, 1500 - charged)
                self.assertGreater(budget, 0)

    @unittest.skipUnless(LOCKER == "lockf", "requires Darwin lockf")
    def test_sustained_lockf_contention_reduces_polls_within_budget(self):
        import fcntl

        pauses = self.record_lock_pauses(sleep=False)
        with self.slot.open("ab") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.start(2600) as proc:
                self.assertEqual(proc.wait(timeout=3), 124)
                self.assertEqual(proc.stdout.read(), b"")
                self.assertFalse((self.home / "guard-budget").exists())

        delays = [float(delay) for delay in pauses.read_text().splitlines()]
        self.assertEqual(delays, [.1, .25, .25, .25, .25, .25, .1, .1])
        self.assertEqual((self.home / "lock-attempts").read_text().splitlines(), ["75"] * 9)

    @unittest.skipUnless(LOCKER == "lockf", "requires Darwin lockf")
    def test_lockf_handoff_during_timed_retry_charges_the_budget(self):
        import fcntl

        requests = self.record_lockf_requests()
        delays = self.record_lock_pauses(sleep=True)
        with self.slot.open("ab") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.start(5000) as proc:
                deadline = time.monotonic() + 2
                while not requests.exists() or len(requests.read_text().splitlines()) < 3:
                    self.assertIsNone(proc.poll())
                    self.assertLess(time.monotonic(), deadline, "the launcher did not retry the occupied slot")
                    time.sleep(.005)
                fcntl.flock(owner, fcntl.LOCK_UN)
                proc.stdin.write(b"invalid\n")
                proc.stdin.close()
                self.assertEqual(proc.wait(timeout=3), 125)
                self.assertIn(b"Invalid SSH helper input length", proc.stderr.read())

        self.assertEqual(requests.read_text().splitlines(), ["-s -t 0 9", "-s -t 0 9", "-s -t 1 9"])
        self.assertEqual(delays.read_text().splitlines(), [".1", ".25"])
        self.assertEqual((self.home / "guard-budget").read_text().strip(), "2650")

    @unittest.skipUnless(LOCKER == "lockf", "requires Darwin lockf")
    def test_lockf_timed_expiry_keeps_the_worker_reserve(self):
        import fcntl

        requests = self.record_lockf_requests(expire_timed=True)
        pauses = self.record_lock_pauses(sleep=False)
        with self.slot.open("ab") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            for timeout, timed_attempts in ((3350, 0), (3351, 1), (5351, 3)):
                requests.unlink(missing_ok=True)
                pauses.unlink(missing_ok=True)
                with self.subTest(timeout=timeout), self.start(timeout) as proc:
                    self.assertEqual(proc.wait(timeout=3), 124, proc.stderr.read())
                    self.assertEqual(proc.stdout.read(), b"")
                calls = requests.read_text().splitlines()
                expected_timed = ["-s -t 1 9"] * timed_attempts
                self.assertEqual(calls[:2 + timed_attempts], ["-s -t 0 9"] * 2 + expected_timed)
                self.assertTrue(all(call == "-s -t 0 9" for call in calls[2 + timed_attempts:]))
                self.assertEqual(pauses.read_text().splitlines()[:2], [".1", ".25"])
                self.assertFalse((self.home / "guard-budget").exists())

    def install_timed_flock_probe(self):
        probe = self.home / "flock-probe.py"
        probe.write_text("""import fcntl
import signal
import sys

args = sys.argv[1:]
with open('flock-requests', 'a', encoding='ascii') as receipt:
    print(' '.join(args), file=receipt)
if args == ['-n', '-E', '75', '9']:
    wait = 0
elif args == ['-w', '0.1', '-E', '75', '9']:
    wait = .1
else:
    raise SystemExit(64)

def expire(*_):
    raise TimeoutError

if wait:
    signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, wait)
try:
    fcntl.flock(9, fcntl.LOCK_EX if wait else fcntl.LOCK_EX | fcntl.LOCK_NB)
    status = 0
except (BlockingIOError, TimeoutError):
    status = 75
finally:
    if wait:
        signal.setitimer(signal.ITIMER_REAL, 0)
raise SystemExit(status)
""", encoding="utf-8")
        flock = self.home / "bin/flock"
        flock.write_text(
            f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -I -S {shlex.quote(str(probe))} "$@"\n',
            encoding="utf-8",
        )
        sleeper = self.home / "bin/sleep"
        sleeper.write_text(
            '#!/bin/sh\nprintf "sleep\\n" >> "$HOME/sleep-processes"\nexec /bin/sleep "$@"\n',
            encoding="utf-8",
        )
        for tool in (flock, sleeper):
            tool.chmod(0o700)

    def test_busy_flock_uses_timed_retries_without_sleep_processes(self):
        import fcntl

        self.install_timed_flock_probe()
        with self.slot.open("ab") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.start(1350) as proc:
                self.assertEqual(proc.wait(timeout=3), 124, proc.stderr.read())
                self.assertEqual(proc.stdout.read(), b"")
        self.assertFalse((self.home / "guard-budget").exists())
        requests = (self.home / "flock-requests").read_text().splitlines()
        sleep_processes = self.home / "sleep-processes"
        sleeps = len(sleep_processes.read_text().splitlines()) if sleep_processes.exists() else 0
        self.assertEqual((len(requests), sleeps), (4, 0))
        self.assertEqual(requests, ["-n -E 75 9", *(["-w 0.1 -E 75 9"] * 3)])

    def test_flock_acquisition_during_timed_retry_charges_the_slice(self):
        import fcntl

        self.install_timed_flock_probe()
        receipt = self.home / "flock-requests"
        with self.slot.open("ab") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.start(3500) as proc:
                deadline = time.monotonic() + 2
                while not receipt.exists() or "-w 0.1" not in receipt.read_text():
                    self.assertIsNone(proc.poll())
                    self.assertLess(time.monotonic(), deadline, "the launcher did not enter a timed lock retry")
                    time.sleep(.005)
                fcntl.flock(owner, fcntl.LOCK_UN)
                proc.stdin.write(b"invalid\n")
                proc.stdin.close()
                self.assertEqual(proc.wait(timeout=3), 125)
                self.assertIn(b"Invalid SSH helper input length", proc.stderr.read())
        requests = receipt.read_text().splitlines()
        budget = int((self.home / "guard-budget").read_text())
        self.assertEqual(budget, 2500 - 100 * (len(requests) - 1))
        self.assertFalse((self.home / "sleep-processes").exists())

    def test_waiting_launcher_keeps_busy_lock_after_slot_path_replacement(self):
        import fcntl

        with self.slot.open("ab") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.start(1800) as proc:
                self.wait_for_busy_poll(proc)
                self.slot.rename(self.slot.with_suffix(".retired"))
                self.slot.touch(mode=0o600)
                proc.stdin.write(b"invalid\n")
                proc.stdin.close()
                self.assertEqual(proc.wait(timeout=3), 124)
                self.assertFalse((self.home / "guard-budget").exists())
                attempts = (self.home / "lock-attempts").read_text().splitlines()
                self.assertGreater(len(attempts), 1)
                self.assertEqual(set(attempts), {"75"})

    def test_waiting_launcher_rejects_changed_slot_path_after_original_unlocks(self):
        import fcntl

        with self.slot.open("ab") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
            with self.start(2500) as proc:
                self.wait_for_busy_poll(proc)
                self.slot.rename(self.slot.with_suffix(".retired"))
                self.slot.touch(mode=0o600)
                fcntl.flock(owner, fcntl.LOCK_UN)
                proc.stdin.write(b"invalid\n")
                proc.stdin.close()
                self.assertEqual(proc.wait(timeout=3), 125)
                self.assertIn(b"Unsafe SSH helper slot", proc.stderr.read())

    def test_nonbusy_lock_error_is_returned_without_starting_guard(self):
        self.locker.write_text("#!/bin/sh\nexit 73\n", encoding="utf-8")
        with self.start(1350) as proc:
            self.assertEqual(proc.wait(timeout=2), 73)
            self.assertFalse((self.home / "guard-budget").exists())

    def test_missing_python_diagnostic_does_not_hold_slot_with_full_stderr(self):
        import fcntl

        self.python.unlink()
        self.environment["PATH"] = str(self.python.parent)
        probe = self.home / "fill-launcher-stderr.py"
        probe.write_text("""import os
from pathlib import Path
import select
import sys

filled = 0
os.set_blocking(2, False)
for block in (b'x' * select.PIPE_BUF, b'x'):
    try:
        while True:
            filled += os.write(2, block)
    except BlockingIOError:
        pass
os.set_blocking(2, True)
Path('launcher-stderr-bytes').write_text(str(filled))
observe = '''
printf() {
    : > launcher-diagnostic-started
    command printf "$@"
}
'''
assert sys.argv[1] == '-c'
os.execv('/bin/sh', ['/bin/sh', '-c', observe + sys.argv[2]])
""", encoding="utf-8")
        launcher = self.home / "full-stderr-launcher"
        launcher.write_text(
            f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -I -S {shlex.quote(str(probe))} "$@"\n',
            encoding="utf-8",
        )
        launcher.chmod(0o700)
        diagnostic = self.home / "launcher-diagnostic-started"
        attempts = self.home / "lock-attempts"
        with self.start(4000, shell=str(launcher)) as proc:
            deadline = time.monotonic() + 2
            while not (diagnostic.exists() or attempts.exists()):
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("Launcher did not reach the diagnostic or acquire the lock")
                time.sleep(.01)
            self.assertIsNone(proc.poll())
            slot_held = False
            with self.slot.open("ab") as contender:
                try:
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    slot_held = True
            filled = int((self.home / "launcher-stderr-bytes").read_text())
            self.assertGreater(filled, 0)
            self.assertEqual(proc.stderr.read(filled), b"x" * filled)
            self.assertEqual(proc.wait(timeout=3), 127)
            self.assertFalse(slot_held, "missing Python diagnostic held the helper slot")
            self.assertFalse(attempts.exists())
            self.assertTrue(diagnostic.exists())
            self.assertEqual(proc.stderr.read(), b"Remote SSH helpers require python3.\n")
            self.assertEqual(proc.stdout.read(), b"")
            self.assertFalse((self.home / "guard-budget").exists())

    def trace_slot_directory_creation(self):
        mkdir = self.home / "bin" / "mkdir"
        mkdir.write_text("""#!/bin/sh
printf '%s\n' "$2" >> "$HOME/mkdir-attempts"
exec /bin/mkdir "$@"
""", encoding="utf-8")
        mkdir.chmod(0o700)
        return self.home / "mkdir-attempts"

    def drive_slot_launcher_to_guard(self, *, shell="/bin/sh"):
        with self.start(6000, shell=shell) as proc:
            proc.stdin.write(b"not-a-length\n")
            proc.stdin.close()
            self.assertEqual(proc.wait(timeout=3), 125)
            self.assertIn(b"Invalid SSH helper input length", proc.stderr.read())
        self.assertEqual((self.home / "lock-attempts").read_text().splitlines(), ["0"])

    def test_warm_slot_directories_skip_mkdir_processes(self):
        attempts = self.trace_slot_directory_creation()
        self.drive_slot_launcher_to_guard()
        count = len(attempts.read_text().splitlines()) if attempts.exists() else 0
        self.assertEqual(count, 0)

    def test_absolute_home_with_trailing_slashes_uses_existing_slot(self):
        mkdir_attempts = self.trace_slot_directory_creation()
        lock_attempts = self.home / "lock-attempts"
        original = self.slot.stat()
        for suffix in ("", "/", "///"):
            with self.subTest(suffix=suffix):
                lock_attempts.unlink(missing_ok=True)
                self.environment["HOME"] = str(self.home) + suffix
                self.drive_slot_launcher_to_guard()
                reused = self.slot.stat()
                self.assertEqual((reused.st_dev, reused.st_ino), (original.st_dev, original.st_ino))
                self.assertFalse(mkdir_attempts.exists())

    def test_cold_slot_directories_are_created_privately(self):
        attempts = self.trace_slot_directory_creation()
        shutil.rmtree(self.home / ".hermes")
        self.drive_slot_launcher_to_guard()
        self.assertEqual(attempts.read_text().splitlines(), [str(path) for path in self.slot_directories])
        for directory in self.slot_directories:
            self.assertEqual(directory.stat().st_mode & 0o777, 0o700)
        self.assertEqual(self.slot.stat().st_mode & 0o777, 0o600)

    def test_invalid_home_is_refused_before_slot_setup(self):
        attempts = self.home / "slot-setup-attempts"
        for command in ("mkdir", LOCKER, "python3"):
            program = self.home / "bin" / command
            program.write_text(f"#!/bin/sh\nprintf '%s\\n' {command} >> slot-setup-attempts\nexit 73\n",
                               encoding="utf-8")
            program.chmod(0o700)

        for invalid_home in (None, "", "relative-home"):
            with self.subTest(home=invalid_home):
                attempts.unlink(missing_ok=True)
                if invalid_home is None:
                    self.environment.pop("HOME")
                else:
                    self.environment["HOME"] = invalid_home
                with self.start(6000) as proc:
                    status = proc.wait(timeout=3)
                    stderr = proc.stderr.read()
                self.assertEqual(attempts.read_text().splitlines() if attempts.exists() else [], [],
                                 "an invalid HOME reached slot setup")
                self.assertEqual(status, 126)
                self.assertEqual(stderr, b"SSH helper requires an absolute HOME directory.\n")

    def test_invalid_slot_directories_skip_lock_and_guard(self):
        directory = self.slot.parent
        self.slot.unlink()
        directory.rmdir()
        other = self.home / "unrelated"
        other.mkdir()
        for kind in ("symlink", "dangling symlink", "file"):
            with self.subTest(kind=kind):
                if kind == "file":
                    directory.touch()
                else:
                    target = other if kind == "symlink" else other / "missing"
                    directory.symlink_to(target, target_is_directory=True)
                try:
                    with self.start(6000) as proc:
                        self.assertEqual(proc.wait(timeout=3), 126)
                        expected = (
                            b"Could not prepare SSH helper slot directory.\n" if kind == "file"
                            else b"SSH helper slot directories must not be symlinks.\n"
                        )
                        self.assertEqual(proc.stderr.read(), expected)
                finally:
                    directory.unlink()
                self.assertFalse((self.home / "lock-attempts").exists())
                self.assertFalse((self.home / "guard-budget").exists())
                self.assertEqual(list(other.iterdir()), [])

    def link_hermes_data(self):
        directory = self.home / ".hermes"
        target = self.home / "hermes-data"
        shutil.rmtree(directory)
        target.mkdir(mode=0o700)
        directory.symlink_to(target, target_is_directory=True)
        target_ssh = target / "desktop-ssh"
        target_ssh.mkdir()
        target_ssh.chmod(0o775)
        alternate_root = self.home / ".hermes-ssh-state"
        self.slot_directories = (alternate_root, alternate_root / "desktop-ssh",
                                 alternate_root / "desktop-ssh" / "helper-slots-v1")
        self.slot = self.slot_directories[-1] / "0.lock"
        return target_ssh

    def test_symlinked_hermes_home_uses_private_slot_outside_linked_data(self):
        target_ssh = self.link_hermes_data()
        attempts = self.trace_slot_directory_creation()
        self.drive_slot_launcher_to_guard()
        self.assertEqual(attempts.read_text().splitlines(), [str(path) for path in self.slot_directories])
        for directory in self.slot_directories:
            self.assertEqual(directory.stat().st_mode & 0o777, 0o700)
        self.assertEqual(self.slot.stat().st_mode & 0o777, 0o600)
        self.assertEqual(target_ssh.stat().st_mode & 0o777, 0o775)
        self.assertEqual(list(target_ssh.iterdir()), [])

    def test_symlinked_hermes_home_refuses_symlinked_alternate_slot_root(self):
        target_ssh = self.link_hermes_data()
        alternate_root = self.slot_directories[0]
        alternate_root.symlink_to(target_ssh, target_is_directory=True)
        attempts = self.trace_slot_directory_creation()
        with self.start(6000) as proc:
            self.assertEqual(proc.wait(timeout=3), 126)
            self.assertEqual(proc.stderr.read(), b"SSH helper slot directories must not be symlinks.\n")
        self.assertFalse(attempts.exists())
        self.assertFalse((self.home / "lock-attempts").exists())
        self.assertFalse((self.home / "guard-budget").exists())
        self.assertEqual(list(target_ssh.iterdir()), [])

    def test_symlinked_hermes_home_refuses_group_writable_alternate_slot_root(self):
        target_ssh = self.link_hermes_data()
        for directory in self.slot_directories:
            directory.mkdir(mode=0o700)
        self.slot.touch(mode=0o600)
        self.slot_directories[0].chmod(0o775)
        with self.start(6000) as proc:
            self.assertEqual(proc.wait(timeout=3), 125)
            self.assertIn(b"Unsafe SSH helper slot directory", proc.stderr.read())
        self.assertEqual(list(target_ssh.iterdir()), [])

    def test_warm_slot_directory_permissions_are_still_checked(self):
        self.slot.parent.chmod(0o775)
        with self.start(6000) as proc:
            self.assertEqual(proc.wait(timeout=3), 125)
            self.assertIn(b"Unsafe SSH helper slot directory", proc.stderr.read())

    @unittest.skipUnless(os.name == "posix" and os.geteuid() != 0, "unprivileged POSIX access is required")
    def test_read_only_slot_open_reports_a_path_free_error(self):
        shells = dict.fromkeys(path for path in ("/bin/sh", shutil.which("dash")) if path)
        attempts = self.home / "lock-attempts"
        guard = self.home / "guard-budget"
        for shell in shells:
            with self.subTest(shell=shell):
                self.slot.chmod(0o400)
                with self.start(1400, shell=shell) as proc:
                    status = proc.wait(timeout=2)
                    stderr = proc.stderr.read()
                self.assertEqual(status, 126)
                self.assertEqual(stderr, b"Could not open SSH helper slot lock.\n")
                self.assertFalse(attempts.exists())
                self.assertFalse(guard.exists())

                self.slot.chmod(0o600)
                self.drive_slot_launcher_to_guard(shell=shell)
                attempts.unlink()
                guard.unlink()

    def test_fifo_slot_is_refused_before_open_or_lock(self):
        self.slot.unlink()
        os.mkfifo(self.slot, mode=0o600)
        with self.start(1400) as proc:
            try:
                status = proc.wait(timeout=1.5)
            except subprocess.TimeoutExpired:
                self.fail("The launcher blocked opening a FIFO before its lock deadline")
            self.assertEqual(status, 126)
            self.assertEqual(proc.stderr.read(), b"SSH helper slot lock must be a regular file without symlinks.\n")
            self.assertFalse((self.home / "lock-attempts").exists())
            self.assertFalse((self.home / "guard-budget").exists())

    def test_dangling_slot_lock_is_refused_before_it_can_create_target(self):
        self.slot.unlink()
        target = self.home / "missing-lock"
        self.slot.symlink_to(target)
        with self.start(1400) as proc:
            self.assertEqual(proc.wait(timeout=1.5), 126)
            self.assertEqual(proc.stderr.read(), b"SSH helper slot lock must be a regular file without symlinks.\n")
        self.assertFalse(target.exists())
        self.assertFalse((self.home / "lock-attempts").exists())
        self.assertFalse((self.home / "guard-budget").exists())

    def install_lease_probe(self):
        probe = self.home / "observe-lease.py"
        probe.write_text(r"""import errno
import os
import select
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

real_monotonic = time.monotonic
real_sleep = time.sleep
real_select = select.select
real_read = os.read
real_readv = getattr(os, 'readv', None)
real_popen = subprocess.Popen
real_kill = os.kill
real_killpg = os.killpg
real_pipe = os.pipe
real_waitid = getattr(os, 'waitid', None)
clock = 0.0
probe_seen = False
cleanup_started = False
frame_input_read = 0
frame_readv_retries = 0

def wait_for(name):
    deadline = real_monotonic() + 4
    while not Path(name).exists():
        if real_monotonic() >= deadline:
            raise SystemExit('fixture did not signal ' + name)
        time.sleep(.01)

def record_time(name, value):
    with Path(name).open('a') as observed:
        observed.write(f'{round(value * 1000)}\n')

def modeled_wait(reads, writes, errors, timeout):
    global clock
    if probe_seen and timeout > 0 and len(reads) == 2 and not writes:
        record_time('lease-waits-ms', timeout)
        clock += timeout
        return [], [], []
    waiting_for_tail = 0 in reads and mark_frame_tail_wait(timeout)
    ready = real_select(reads, writes, errors, timeout)
    if waiting_for_tail and 0 in ready[0]:
        clock += 6
    return ready

def mark_frame_tail_wait(timeout):
    if timeout > 0 and Path('frame-header-read').exists():
        Path('frame-tail-waiting').touch()
        return True
    return False

def observe_frame_read(fd, size):
    chunk = real_read(fd, size)
    if fd == 0 and expire_frame_wait and b'\n' in chunk:
        Path('frame-header-read').touch()
    record_frame_read(fd, len(chunk))
    return chunk

def record_frame_read(fd, size):
    global frame_input_read
    if fd == 0:
        if Path('measure-frame-reads').exists():
            with Path('frame-read-sizes').open('a') as observed:
                observed.write(f'{size}\n')
        if pause_frame_after:
            frame_input_read += size
            if frame_input_read == pause_frame_after:
                Path('frame-block-paused').touch()
                wait_for('release-frame-block')

def observe_frame_readv(fd, buffers):
    global frame_readv_retries
    if fd == 0 and Path('measure-guard-readv').exists() and frame_readv_retries < 2:
        frame_readv_retries += 1
        Path('guard-readv-retried').write_text(str(frame_readv_retries))
        if Path('hold-guard-readv-retry').exists():
            wait_for('release-guard-readv-retry')
        raise BlockingIOError
    size = real_readv(fd, buffers)
    if fd == 0 and Path('measure-guard-readv').exists():
        with Path('guard-readv-sizes').open('a') as observed:
            observed.write(f'{size}\n')
    record_frame_read(fd, size)
    return size

def observe_frame_buffer(size=0):
    buffer = bytearray(size)
    if size == measured_frame_buffer_size:
        Path('frame-coalescing-allocation').touch()
    return buffer

def observe_stale_frame_read(fd, size):
    if fd == 0 and Path('frame-readiness-drained').exists():
        if os.get_blocking(0):
            Path('stale-frame-read-blocking').touch()
        try:
            return real_read(fd, size)
        except BlockingIOError:
            Path('stale-frame-read-would-block').touch()
            raise
    return real_read(fd, size)

def memory_observation():
    global probe_seen
    first_probe = not probe_seen
    Path('probe-started').touch()
    probe_seen = True
    if Path('modeled-clock').exists():
        record_time('probe-times-ms', clock)
    wait_for('release-probe')
    if ((first_probe and Path('fill-before-memory-pending').exists())
            or (not first_probe and Path('fill-before-memory-expiry').exists())):
        receipt = Path('memory-output-filled')
        if not receipt.exists():
            assert os.get_blocking(1), 'memory notice changed the stdout blocking flag'
            pending = receipt.with_suffix('.tmp')
            pending.write_text(str(fill_fixture_pipe(1)))
            pending.replace(receipt)
    if Path('unknown-memory').exists():
        return 'unrecognized output'
    pages = 0 if Path('low-memory').exists() else 32768
    return ('Mach Virtual Memory Statistics: (page size of 16384 bytes)\n'
            f'Pages free: {pages}.\nPages inactive: 0.\n')

class FixtureMemoryObserver:
    def __init__(self, output):
        reader, writer = os.pipe()
        self.stdout = os.fdopen(reader, 'rb')
        with os.fdopen(writer, 'wb') as stream:
            stream.write(output.encode('ascii'))

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.stdout.close()

    def poll(self):
        return 0

    def wait(self):
        return 0

start_thread = threading.Thread.start

def observe_thread_start(thread):
    with Path('feeder-starts').open('a') as observed:
        observed.write('start\n')
    if fail_feeder_start:
        if Path('fill-feeder-stderr').exists():
            Path('feeder-stderr-bytes').write_text(str(fill_fixture_pipe(2)))
        raise RuntimeError("can't start new thread")
    return start_thread(thread)

def observe_child_exit(*args):
    if cleanup_started and Path('fail-cleanup-status').exists():
        Path('cleanup-status-failed').touch()
        raise OSError(errno.ENOSYS, 'modeled cleanup status failure')
    interrupt = Path('interrupt-child-probe')
    if interrupt.exists():
        interrupt.unlink()
        raise InterruptedError('modeled interrupted waitid')
    result = real_waitid(*args)
    if result is None or result.si_code not in (os.CLD_EXITED, os.CLD_KILLED, os.CLD_DUMPED):
        Path('nonterminal-child-status').touch()
    return result

def observe_cleanup_signal(pid, sig):
    global cleanup_started
    if sig == signal.SIGTERM:
        cleanup_started = True
        if Path('measure-cleanup-memory').exists():
            Path('cleanup-traced-bytes').write_text(str(tracemalloc.get_traced_memory()[0]))
        if deny_cleanup_term:
            Path('cleanup-term-denied').touch()
            raise PermissionError(errno.EPERM, 'modeled group TERM denial')
    if sig == signal.SIGKILL and Path('delay-cleanup-kill').exists():
        Path('cleanup-kill-requested').touch()
        return
    if sig == signal.SIGKILL and Path('deny-cleanup-group-kill').exists():
        status = real_waitid(os.P_PID, pid, os.WSTOPPED | os.WNOHANG | os.WNOWAIT)
        assert status is not None and status.si_code == os.CLD_STOPPED
        Path('cleanup-group-kill-denied').touch()
        if Path('model-linux-group-kill-denial').exists():
            sys.platform = 'linux'
        raise PermissionError(errno.EPERM, 'modeled group kill denial')
    result = real_killpg(pid, sig)
    if sig == signal.SIGKILL and deny_cleanup_term:
        Path('cleanup-kill-after-term-denial').write_text(str(pid))
    return result

def observe_direct_cleanup_signal(pid, sig):
    if sig == signal.SIGKILL and Path('deny-cleanup-direct-kill').exists():
        Path('cleanup-direct-kill-denied').write_text(str(pid))
        raise PermissionError(errno.EPERM, 'modeled direct kill denial')
    result = real_kill(pid, sig)
    if sig == signal.SIGKILL:
        Path('cleanup-direct-kill').write_text(str(pid))
    return result

def observe_cleanup_sleep(timeout):
    if cleanup_started:
        record_time('cleanup-sleeps-ms', timeout)
    return real_sleep(timeout)

def observe_cleanup_wait(reads, writes, errors, timeout):
    if cleanup_started:
        record_time('cleanup-waits-ms', timeout)
        if Path('fail-cleanup-wait').exists():
            Path('cleanup-wait-failed').touch()
            raise OSError(errno.ENOMEM, 'modeled cleanup wait failure')
    ready = real_select(reads, writes, errors, timeout)
    if race_diagnostic_write and ready[1] == [2]:
        fill_fixture_pipe(2)
        Path('guard-stderr-full').touch()
    if fail_active_wait and not cleanup_started and 0 in ready[0] and Path('empty-frame-pid').exists():
        set_cleanup_stderr()
        Path('active-wait-failed').touch()
        raise OSError(errno.ENOMEM, 'modeled active wait failure')
    if cleanup_started:
        with Path('cleanup-wait-results').open('a') as observed:
            observed.write('ready\n' if ready[0] else 'timeout\n')
    return ready

def observe_group_cleanup(pid, sig):
    if sig == signal.SIGKILL:
        status = real_waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)
        if status is not None and status.si_code in (os.CLD_EXITED, os.CLD_KILLED, os.CLD_DUMPED):
            Path('unreaped-group-leader').touch()
    return real_killpg(pid, sig)

def observe_slot_release(fd):
    if fd == 9 and cleanup_started:
        child = scope['proc']
        try:
            real_waitid(os.P_PID, child.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)
        except ChildProcessError:
            Path('child-reaped-before-unlock').touch()
            Path('child-status-before-unlock').write_text(str(child.returncode))
    return real_close(fd)

def duplicate_high(fd):
    import fcntl, resource
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    if soft != resource.RLIM_INFINITY and soft < 1025:
        resource.setrlimit(resource.RLIMIT_NOFILE, (1025, hard))
    duplicate = fcntl.fcntl(fd, fcntl.F_DUPFD, 1024)
    os.set_inheritable(duplicate, False)
    return duplicate

def open_high_wake_pipe():
    import resource

    os.pipe = real_pipe
    # Exercise a descriptor above select's limit with a bounded soft limit,
    # independent of the driver's limits. Keep the hard limit intact.
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    if soft == resource.RLIM_INFINITY or soft > 2048:
        resource.setrlimit(resource.RLIMIT_NOFILE, (2048, hard))
    reader, writer = real_pipe()
    try:
        high = duplicate_high(reader)
    finally:
        os.close(reader)
    Path('high-wake-fd').write_text(str(high))
    return high, writer

def observe_launch(command, *args, **kwargs):
    global clock
    if command == ['/usr/bin/vm_stat']:
        if drain_frame_readiness:
            Path('stdin-blocking-before-memory-probe').write_text(str(os.get_blocking(0)))
        return FixtureMemoryObserver(memory_observation())
    if Path('hold-admission').exists():
        with Path('child-launches').open('a') as observed:
            observed.write('start\n')
    if race_admission_output:
        Path('admission-child-stdout-blocking').write_text(str(os.get_blocking(1)))
    child = real_popen(command, *args, **kwargs)
    if Path('hold-child-spawn').exists():
        write = child.stdin.write
        def observe_write(data):
            Path('child-stdin-written').touch()
            return write(data)
        child.stdin.write = observe_write
        receipt = Path('held-child-pid.tmp')
        receipt.write_text(str(child.pid))
        receipt.replace('held-child-pid')
        wait_for('release-child-spawn')
        if Path('exit-during-child-spawn').exists():
            limit = real_monotonic() + 2
            while True:
                status = real_waitid(os.P_PID, child.pid, os.WEXITED | os.WNOHANG | os.WNOWAIT)
                if status is not None and status.si_code == os.CLD_EXITED:
                    break
                if real_monotonic() >= limit:
                    raise SystemExit('fixture child did not exit during spawn')
                real_sleep(.01)
        if Path('expire-during-child-spawn').exists():
            clock += 6
    high_writer = Path('high-writer-fd')
    if high_writer.exists():
        fd = duplicate_high(child.stdin)
        child.stdin.close()
        child.stdin = os.fdopen(fd, 'wb')
        high_writer.write_text(str(fd))
    return child

def observe_child_signal(signum, handler):
    if signum == signal.SIGCHLD and probe_seen and Path('hold-admission-output').exists():
        filled = fill_fixture_pipe(1) if Path('fill-admission-output').exists() else 0
        ready = Path('admission-output-held.tmp')
        ready.write_text(str(filled))
        ready.replace('admission-output-held')
        wait_for('release-admission-output')
    if signum == signal.SIGCHLD and callable(handler):
        def observed(*args):
            Path('nonterminal-child-status').touch()
            handler(*args)
        return real_signal(signum, observed)
    return real_signal(signum, handler)

def release_full_stderr(reader):
    try:
        if not diagnostic_complete.wait(2.5):
            Path('fixture-unblocked-stderr').touch()
    finally:
        os.close(reader)

def fill_fixture_pipe(writer):
    os.set_blocking(writer, False)
    block = b'x' * select.PIPE_BUF
    filled = 0
    try:
        while True:
            filled += os.write(writer, block)
    except BlockingIOError:
        pass
    finally:
        os.set_blocking(writer, True)
    assert not real_select([], [writer], [], 0)[1]
    return filled

def observe_admission_readiness(reads, writes, errors, timeout):
    ready = real_select(reads, writes, errors, timeout)
    receipt = Path('admission-output-held')
    if ready[1] == [1] and not receipt.exists():
        receipt.write_text(str(fill_fixture_pipe(1)))
    return ready

def set_cleanup_stderr():
    reader, writer = os.pipe()
    if diagnostic_complete is None:
        os.close(reader)
    else:
        if not race_diagnostic_write:
            fill_fixture_pipe(writer)
            Path('guard-stderr-full').touch()
        start_thread(threading.Thread(target=release_full_stderr, args=(reader,), daemon=True))
    os.dup2(writer, 2)
    os.close(writer)

class ChildWatchProbe:
    def __init__(self):
        if Path('fail-watch-allocation').exists():
            raise OSError(errno.EMFILE, 'modeled child watcher allocation failure')
        self.queue = real_kqueue()

    def control(self, changes, max_events, timeout):
        if changes is None:
            if cleanup_started and fail_cleanup_diagnostic:
                Path('cleanup-kqueue-read-failed').touch()
                set_cleanup_stderr()
                raise OSError(errno.ENOMEM, 'modeled cleanup kqueue read failure')
            if Path('fail-child-watch-read').exists():
                raise OSError('modeled child watcher read failure')
            with Path('child-watch-reads').open('a') as observed:
                observed.write('read\n')
            if timeout:
                with Path('child-watch-wait-seconds').open('a') as observed:
                    observed.write(f'{timeout}\n')
        else:
            Path('watched-child').write_text(str(changes[0].ident))
            if fail_watch_registration:
                wait_for('cleanup-child-ready')
                raise OSError(errno.ENOMEM, 'modeled child watcher registration failure')
        return self.queue.control(changes, max_events, timeout)

    def fileno(self):
        return self.queue.fileno()

    def close(self):
        self.queue.close()
        if Path('observe-watch-close').exists():
            Path('child-watcher-closed').touch()

def observe_guard_write(fd, data):
    global clock
    admission = fd == 1 and data == b'\x1eHERMES-SSH-ADMITTED-v1\n'
    if admission and race_admission_output and os.get_blocking(1):
        Path('admission-write-attempted').write_text('blocking')
    if race_diagnostic_write and fd == 2 and os.get_blocking(fd):
        Path('guard-stderr-write-attempted').touch()
    try:
        sent = real_write(fd, data)
    except BlockingIOError:
        if admission and race_admission_output:
            Path('admission-write-attempted').write_text('eagain')
        raise
    except BrokenPipeError:
        if fd == 2:
            Path('watcher-stderr-epipe').touch()
        raise
    if admission and Path('hold-admission').exists():
        wait_for('release-admission')
        if Path('expire-at-admission').exists():
            clock += 6
    return sent

def observe_idle_wait(reads, writes, errors, timeout):
    ready = real_select(reads, writes, errors, timeout)
    if timeout and not ready[0] and Path('nonterminal-child-status').exists():
        with Path('idle-lease-waits').open('a') as observed:
            observed.write('wait\n')
    return ready

def observe_stale_active_lease(reads, writes, errors, timeout):
    ready = real_select(reads, writes, errors, timeout)
    if 0 in ready[0] and Path('empty-frame-pid').exists():
        with os.fdopen(os.dup(0), 'rb', buffering=0) as other_reader:
            assert other_reader.read(1) == b'x'
        assert not real_select([0], [], [], 0)[0]
        Path('active-lease-readiness-drained').touch()
    return ready

def observe_stale_frame_readiness(reads, writes, errors, timeout):
    ready = real_select(reads, writes, errors, timeout)
    receipt = Path('frame-readiness-drained')
    if 0 in ready[0] and not receipt.exists():
        with os.fdopen(os.dup(0), 'rb', buffering=0) as other_reader:
            assert other_reader.read(1) == b'x'
        assert not real_select([0], [], [], 0)[0]
        receipt.touch()
    return ready

class FramePollProbe:
    def __init__(self):
        self.watcher = real_poll()
        self.reads_input = False

    def register(self, fd, events):
        self.watcher.register(fd, events)
        if fd == 0:
            self.reads_input = True

    def poll(self, timeout):
        global clock
        reading_frame = self.reads_input and not os.get_blocking(0)
        if reading_frame and measure_frame_waits:
            record_continuation_wait('poll')
            if timeout > 0:
                begin_frame_wait(timeout / 1000)
        waiting_for_tail = reading_frame and expire_frame_wait and mark_frame_tail_wait(timeout)
        events = self.watcher.poll(timeout)
        if waiting_for_tail and any(fd == 0 for fd, _ in events):
            clock += 6
        if reading_frame and measure_frame_waits and timeout > 0 and not events:
            record_time('idle-frame-waits-ms', timeout / 1000)
        receipt = Path('frame-readiness-drained')
        if (drain_frame_poll and any(fd == 0 and flags & select.POLLIN for fd, flags in events)
                and not receipt.exists()):
            with os.fdopen(os.dup(0), 'rb', buffering=0) as other_reader:
                assert other_reader.read(1) == b'x'
            assert not real_select([0], [], [], 0)[0]
            receipt.touch()
        return events

def record_continuation_wait(method):
    target = Path('measure-frame-continuation')
    sizes = Path('frame-read-sizes')
    if not target.exists() or not sizes.exists():
        return
    if sum(map(int, sizes.read_text().splitlines())) == int(target.read_text()):
        with Path('frame-continuation-waits').open('a') as observed:
            observed.write(method + '\n')

def begin_frame_wait(timeout):
    record_time('frame-waits-ms', timeout)
    pause = Path('pause-frame-wait')
    sizes = Path('frame-read-sizes')
    if pause.exists() and sizes.exists():
        if sum(map(int, sizes.read_text().splitlines())) >= int(pause.read_text() or '0'):
            Path('frame-wait-paused').touch()
            wait_for('release-frame-wait')

def observe_frame_wait(reads, writes, errors, timeout):
    if writes or 0 not in reads or os.get_blocking(0):
        return real_select(reads, writes, errors, timeout)
    record_time('frame-selects-ms', timeout)
    record_continuation_wait('select')
    begin_frame_wait(timeout)
    ready = real_select(reads, writes, errors, timeout)
    if not ready[0]:
        record_time('idle-frame-waits-ms', timeout)
    return ready

def observe_memory_wait(reads, writes, errors, timeout):
    waiting = probe_seen and timeout > 0 and len(reads) == 2 and not writes
    if waiting:
        Path('memory-wait-entered').touch()
        if timeout >= 0.4:
            Path('long-memory-wait-entered').touch()
    ready = real_select(reads, writes, errors, timeout)
    if waiting and ready[0] and 0 not in ready[0]:
        Path('memory-wait-woke-on-signal').touch()
    return ready

def observe_memory_notice_wait(reads, writes, errors, timeout):
    ready = real_select(reads, writes, errors, timeout)
    if writes == [1]:
        Path('memory-notice-checked').touch()
    return ready

def observe_memory_notice_print(*args, **kwargs):
    if args and args[0] == '\x1eHERMES-SSH-MEMORY-PENDING-v1':
        Path('memory-notice-checked').touch()
    print(*args, **kwargs)

def defer_feeder(reads, writes, errors, timeout):
    if writes and writes != [1]:
        return [], [], []
    return real_select(reads, writes, errors, timeout)

assert sys.argv[1:4] == ['-I', '-S', '-c']
source = compile(sys.argv[4], '<packaged-ssh-guard>', 'exec')
sys.argv = ['-c', *sys.argv[5:]]
subprocess.Popen = observe_launch
threading.Thread.start = observe_thread_start
wait_for('release-guard')
pause_frame = Path('pause-frame-after')
pause_frame_after = int(pause_frame.read_text()) if pause_frame.exists() else 0
if Path('observe-child-status').exists():
    os.waitid = observe_child_exit
if Path('verify-exited-anchor').exists():
    real_killpg = os.killpg
    os.killpg = observe_group_cleanup
if Path('hide-waitid').exists() and hasattr(os, 'waitid'):
    del os.waitid
if Path('observe-child-signal').exists() or Path('hold-admission-output').exists():
    real_signal = signal.signal
    signal.signal = observe_child_signal
fail_cleanup_diagnostic = Path('fail-cleanup-diagnostic').exists()
fail_active_wait = Path('fail-active-wait').exists()
deny_cleanup_term = Path('deny-cleanup-group-term').exists()
fail_watch_registration = Path('fail-watch-registration').exists()
fail_feeder_start = Path('fail-feeder-start').exists()
race_diagnostic_write = Path('race-cleanup-diagnostic').exists()
race_admission_output = Path('race-admission-output').exists()
drain_frame_readiness = Path('drain-frame-readiness').exists()
diagnostic_complete = threading.Event() if Path('fill-cleanup-diagnostic').exists() else None
if (Path('measure-child-watch-reads').exists() or Path('fail-child-watch-read').exists()
        or fail_cleanup_diagnostic or fail_watch_registration or Path('fail-watch-allocation').exists()
        or Path('observe-watch-close').exists()):
    real_kqueue = select.kqueue
    select.kqueue = ChildWatchProbe
if Path('measure-child-watch-reads').exists():
    select.select = observe_idle_wait
if Path('drain-active-lease-readiness').exists():
    select.select = observe_stale_active_lease
measure_frame_waits = Path('measure-frame-waits').exists()
expire_frame_wait = Path('expire-during-frame-wait').exists()
drain_frame_poll = Path('drain-frame-poll').exists()
if (measure_frame_waits or expire_frame_wait or drain_frame_poll) and hasattr(select, 'poll'):
    real_poll = select.poll
    select.poll = FramePollProbe
if measure_frame_waits:
    select.select = observe_frame_wait
if expire_frame_wait or Path('measure-frame-reads').exists():
    os.read = observe_frame_read
    if real_readv is not None:
        os.readv = observe_frame_readv
if Path('no-guard-readv').exists() and real_readv is not None:
    del os.readv
if drain_frame_readiness:
    if not drain_frame_poll:
        select.select = observe_stale_frame_readiness
    os.read = observe_stale_frame_read
if Path('no-frame-poll').exists():
    del select.poll
if Path('measure-memory-waits').exists():
    select.select = observe_memory_wait
if Path('defer-small-feeder').exists():
    select.select = defer_feeder
if Path('high-wake-fd').exists():
    os.pipe = open_high_wake_pipe
if Path('measure-waitid-cleanup').exists():
    os.killpg = observe_cleanup_signal
    time.sleep = observe_cleanup_sleep
    select.select = observe_cleanup_wait
if Path('deny-cleanup-group-kill').exists():
    os.kill = observe_direct_cleanup_signal
if Path('modeled-clock').exists():
    time.monotonic = lambda: clock
    select.select = modeled_wait
if Path('inherited-signal-mask').exists():
    signal.pthread_sigmask(signal.SIG_BLOCK, (signal.SIGHUP, signal.SIGTERM, signal.SIGINT, signal.SIGCHLD))
if fail_feeder_start:
    os.killpg = observe_cleanup_signal
if Path('measure-cleanup-memory').exists():
    import tracemalloc
    tracemalloc.start()
    Path('pre-frame-traced-bytes').write_text(str(tracemalloc.get_traced_memory()[0]))
    os.killpg = observe_cleanup_signal
scope = {'__name__': '__main__'}
measure_frame_buffer = Path('measure-frame-buffer')
if measure_frame_buffer.exists():
    measured_frame_buffer_size = int(measure_frame_buffer.read_text() or '65536')
    scope['bytearray'] = observe_frame_buffer
if race_admission_output:
    select.select = observe_admission_readiness
if Path('fill-before-memory-pending').exists():
    select.select = observe_memory_notice_wait
    scope['print'] = observe_memory_notice_print
observe_failed_shutdown = (Path('fail-cleanup-wait').exists()
                           or Path('fail-cleanup-status').exists() or fail_cleanup_diagnostic
                           or fail_active_wait or fail_watch_registration or fail_feeder_start
                           or deny_cleanup_term or Path('deny-cleanup-group-kill').exists())
if observe_failed_shutdown:
    real_close = os.close
    os.close = observe_slot_release
if fail_cleanup_diagnostic or race_admission_output or Path('hold-admission').exists():
    real_write = os.write
    os.write = observe_guard_write
try:
    exec(source, scope)
finally:
    if drain_frame_readiness:
        Path('stdin-blocking-after-frame-exit').write_text(str(os.get_blocking(0)))
    if diagnostic_complete is not None:
        diagnostic_complete.set()
    # Keep the failing baseline from orphaning its real fixture child.
    if observe_failed_shutdown and (child := scope.get('proc')) is not None and child.returncode is None:
        Path('fixture-cleaned-child').touch()
        try:
            if os.getpgid(child.pid) == child.pid:
                real_killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.wait(timeout=2)
""", encoding="utf-8")
        self.python.write_text(
            f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -I -S {shlex.quote(str(probe))} "$@"\n',
            encoding="utf-8",
        )

    def check_closed_lease_before_probe(self, frame):
        self.install_lease_probe()
        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(frame)
            proc.stdin.close()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            status = proc.wait(timeout=5)
            self.assertEqual(proc.stdout.read(), b"", "closed lease was admitted")
            self.assertEqual(status, 125)
            self.assertIn(b"SSH helper input lease closed", proc.stderr.read())
            self.assertFalse((self.home / "probe-started").exists())

    def install_sleeping_memory_probe(self):
        probe = self.home / "sleeping-memory-probe.py"
        probe.write_text("""import os
import select
import subprocess
import sys
import time
from pathlib import Path

real_popen, real_select, real_read = subprocess.Popen, select.select, os.read
observer = None
output_fd = None
exit_after_eof = Path('exit-after-eof.py')
lease_wait = Path('observer-lease-wait')
lease_closed = Path('observer-lease-closed')
synchronize_lease = Path('synchronize-observer-lease').exists()
lease_phase = 'stdout-eof' if Path('early-eof').exists() else 'stdout'

def observe_popen(command, *args, **kwargs):
    global observer, output_fd
    if command != ['/usr/bin/vm_stat']:
        assert exit_after_eof.exists(), command
        return real_popen(command, *args, **kwargs)
    if exit_after_eof.exists():
        fixture = [sys.executable, '-I', '-S', str(exit_after_eof)]
    elif Path('early-eof').exists():
        fixture = ['/bin/sh', '-c', 'exec 1>&-; exec /bin/sleep 10']
    else:
        fixture = ['/bin/sleep', '10']
    observer = real_popen(fixture, *args, **kwargs)
    output_fd = observer.stdout.fileno()
    Path('observer-pid').write_text(str(observer.pid))
    return observer

def observe_select(reads, writes, errors, timeout):
    waiting_for_exit = (exit_after_eof.exists() and observer is not None
                        and observer.returncode is None and timeout > 0
                        and len(reads) == 2 and Path('observer-stdout-eof').exists())
    if waiting_for_exit:
        Path('release-observer').touch()
    if (synchronize_lease and observer is not None and observer.returncode is None
            and timeout > 0 and 0 in reads):
        phase = None
        if len(reads) == 3 and output_fd in reads:
            phase = 'stdout'
        elif len(reads) == 2 and Path('observer-stdout-eof').exists():
            phase = 'stdout-eof'
        if phase == lease_phase:
            receipt = lease_wait.with_suffix('.tmp')
            receipt.write_text(phase)
            receipt.replace(lease_wait)
            deadline = time.monotonic() + 3
            while not lease_closed.exists():
                if time.monotonic() >= deadline:
                    raise AssertionError('fixture did not close the observer lease')
                time.sleep(.005)
    ready = real_select(reads, writes, errors, timeout)
    if observer is not None and observer.returncode is None and 0 in ready[0]:
        Path('observer-woke-on-lease').touch()
    if waiting_for_exit:
        with Path('observer-exit-waits').open('a') as receipt:
            print('signal' if ready[0] and 0 not in ready[0] else 'no signal', file=receipt)
    return ready

def observe_read(fd, size):
    chunk = real_read(fd, size)
    if fd == output_fd:
        if not chunk:
            Path('observer-stdout-eof').touch()
        if Path('record-observer-output').exists():
            with Path('observer-read-sizes').open('a') as receipt:
                print(len(chunk), file=receipt)
    return chunk

assert sys.argv[1:4] == ['-I', '-S', '-c']
source = compile(sys.argv[4], '<packaged-ssh-guard>', 'exec')
sys.argv = ['-c', *sys.argv[5:]]
subprocess.Popen = observe_popen
select.select = observe_select
os.read = observe_read
exec(source, {'__name__': '__main__'})
""", encoding="utf-8")
        self.python.write_text(
            f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -I -S {shlex.quote(str(probe))} "$@"\n',
            encoding="utf-8",
        )

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer")
    def test_sleeping_memory_probe_reaps_on_lease_close(self):
        import fcntl

        self.install_sleeping_memory_probe()
        observer_pid = self.home / "observer-pid"
        woke = self.home / "observer-woke-on-lease"
        eof = self.home / "observer-stdout-eof"
        waiting = self.home / "observer-lease-wait"
        closed = self.home / "observer-lease-closed"
        (self.home / "synchronize-observer-lease").touch()
        for early_eof in (False, True):
            for path in (observer_pid, woke, eof, waiting, closed):
                path.unlink(missing_ok=True)
            if early_eof:
                (self.home / "early-eof").touch()
            with self.subTest(early_eof=early_eof), self.start(6000) as proc:
                proc.stdin.write(b"0\n")
                proc.stdin.flush()
                deadline = time.monotonic() + 3
                while not waiting.exists():
                    if proc.poll() is not None or time.monotonic() >= deadline:
                        self.fail("The observer did not reach its expected wait")
                    time.sleep(.005)
                self.assertEqual(waiting.read_text(), "stdout-eof" if early_eof else "stdout")
                observer = int(observer_pid.read_text())
                os.kill(observer, 0)
                proc.stdin.close()
                closed.touch()
                status = proc.wait(timeout=3)
                stderr = proc.stderr.read()
                self.assertEqual(status, 125, stderr)
                self.assertIn(b"SSH helper input lease closed", stderr)
                self.assertEqual(proc.stdout.read(), b"")
                with self.assertRaises(ProcessLookupError):
                    os.kill(observer, 0)
                with self.slot.open("ab") as contender:
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                self.assertTrue(woke.exists(), "the probe did not wake on the closed lease before being reaped")

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer")
    def test_memory_probe_waits_for_exit_signal_after_stdout_eof(self):
        import fcntl

        self.install_sleeping_memory_probe()
        (self.home / "exit-after-eof.py").write_text("""import os
import time

os.write(1, b'Mach Virtual Memory Statistics: (page size of 16384 bytes)\\n'
            b'Pages free: 32768.\\nPages inactive: 0.\\n')
os.close(1)
while not os.path.exists('release-observer'):
    time.sleep(.001)
""", encoding="utf-8")
        with self.start(6000, "printf ready") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=3), 0, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\nready")
        with self.assertRaises(ProcessLookupError):
            os.kill(int((self.home / "observer-pid").read_text()), 0)
        with self.slot.open("ab") as contender:
            fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.assertEqual((self.home / "observer-exit-waits").read_text().splitlines(), ["signal"])

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer")
    def test_sleeping_memory_probe_reaps_after_timeout(self):
        import fcntl

        self.install_sleeping_memory_probe()
        with self.start(1320) as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=3), 125, proc.stderr.read())
            output = proc.stdout.read()
            self.assertTrue(output.endswith(b"\x1eHERMES-SSH-MEMORY-WAIT-v1\n"))
            self.assertNotIn(b"HERMES-SSH-ADMITTED", output)
            observer = int((self.home / "observer-pid").read_text())
            with self.assertRaises(ProcessLookupError):
                os.kill(observer, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def write_memory_probe_output(self, size, stay_open=False):
        self.install_sleeping_memory_probe()
        pause = "time.sleep(10)" if stay_open else ""
        (self.home / "exit-after-eof.py").write_text(f"""import sys
import time

prefix = (b'Mach Virtual Memory Statistics: (page size of 16384 bytes)\\n'
          b'Pages free: 32768.\\nPages inactive: 0.\\n')
sys.stdout.buffer.write(prefix + b'x' * ({size} - len(prefix)))
sys.stdout.buffer.flush()
{pause}
""", encoding="utf-8")

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer")
    def test_memory_probe_output_limit_accepts_complete_report(self):
        self.write_memory_probe_output(16 * 1024)
        with self.start(6000, "printf ready") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=3), 0, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\nready")

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer")
    def test_memory_probe_output_limit_rejects_oversized_complete_report(self):
        self.write_memory_probe_output(16 * 1024 + 1)
        with self.start(1230, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=3), 125, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n"
                                               b"\x1eHERMES-SSH-MEMORY-WAIT-v1\n")

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer")
    def test_memory_probe_output_limit_reaps_live_observer_and_releases_slot(self):
        import fcntl

        self.write_memory_probe_output(20 * 1024, stay_open=True)
        (self.home / "record-observer-output").touch()
        with self.start(1230, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=3), 125, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n"
                                               b"\x1eHERMES-SSH-MEMORY-WAIT-v1\n")
        reads = (self.home / "observer-read-sizes").read_text().splitlines()
        self.assertEqual(sum(map(int, reads)), 16 * 1024 + 1)
        observer = int((self.home / "observer-pid").read_text())
        with self.assertRaises(ProcessLookupError):
            os.kill(observer, 0)
        with self.slot.open("ab") as contender:
            fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_invalid_header_prefix_releases_the_slot_without_newline(self):
        import fcntl

        for prefix in (b"12x", b"\xff"):
            with self.subTest(prefix=prefix), self.start(1450, "printf 'unexpected launch'") as proc:
                proc.stdin.write(prefix)
                proc.stdin.flush()
                status = proc.wait(timeout=3)
                stderr = proc.stderr.read()
                self.assertEqual(status, 125, stderr)
                self.assertEqual(proc.stdout.read(), b"")
                self.assertIn(b"Invalid SSH helper input length", stderr)
                self.assertFalse(proc.stdin.closed)
                with self.slot.open("ab") as contender:
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_oversized_split_header_releases_the_slot_without_newline(self):
        import fcntl

        self.install_lease_probe()
        (self.home / "measure-frame-reads").touch()
        reads = self.home / "frame-read-sizes"
        prefix = b"0003355443"
        with self.start(3200, "printf 'unexpected launch'") as proc:
            proc.stdin.write(prefix)
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 2
            while not reads.exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("The guard did not read the first numeric fragment")
                time.sleep(.01)
            proc.stdin.write(b"3")
            proc.stdin.flush()
            status = proc.wait(timeout=4)
            stderr = proc.stderr.read()
            self.assertEqual(status, 125, stderr)
            self.assertIn(b"SSH helper input is too large", stderr)
            self.assertEqual(proc.stdout.read(), b"")
            self.assertFalse(proc.stdin.closed)
            self.assertEqual(reads.read_text().splitlines(), [str(len(prefix)), "1"])
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_frame_header_at_size_limit_waits_for_payload(self):
        self.install_lease_probe()
        (self.home / "expire-during-frame-wait").touch()
        (self.home / "modeled-clock").touch()
        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"00033554432\n")
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not (self.home / "frame-tail-waiting").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("The guard did not accept the maximum-length frame header")
                time.sleep(.01)
            proc.stdin.close()
            status = proc.wait(timeout=3)
            stderr = proc.stderr.read()
            self.assertEqual(status, 125, stderr)
            self.assertIn(b"SSH helper input lease closed", stderr)
            self.assertEqual(proc.stdout.read(), b"")

    def test_incomplete_frame_uses_command_timeout(self):
        import fcntl

        for frame in (b"1", b"2\nx"):
            with self.subTest(frame=frame), self.start(1225) as proc:
                proc.stdin.write(frame)
                proc.stdin.flush()
                self.assertEqual(proc.wait(timeout=3), 124)
                self.assertEqual(proc.stdout.read(), b"")
                self.assertIn(b"SSH helper timed out reading the input frame", proc.stderr.read())
                with self.slot.open("ab") as contender:
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def install_guard_import_probe(self):
        probe = self.home / "observe-imports.py"
        probe.write_text("""import builtins
import os
import resource
import sys
import time

assert sys.argv[1:4] == ['-I', '-S', '-c']
source = sys.argv[4]
if os.path.exists('model-darwin-memory'):
    observer = "['/usr/bin/vm_stat']"
    assert source.count(observer) == 1
    source = source.replace(observer, "['/bin/cat', 'fixture-memory-report']")
source = compile(source, '<packaged-ssh-guard>', 'exec')
sys.argv = ['-c', *sys.argv[5:]]
deadline = time.monotonic() + 3
while not os.path.exists('release-guard'):
    if time.monotonic() >= deadline:
        raise SystemExit('fixture did not release the guard')
    time.sleep(.01)
initial = set(sys.modules)
platform = sys.platform
model_retry_clock = os.path.exists('model-linux-retry-clock')
clock = 0.0

if model_retry_clock:
    import select
    real_select = select.select

    def modeled_wait(reads, writes, errors, timeout):
        global clock
        if timeout > 0 and os.path.exists('memory-probe-times-ms'):
            if clock >= .1 and os.path.exists('hold-linux-retry'):
                with open('linux-retry-held', 'w', encoding='ascii') as receipt:
                    print(round(timeout * 1000), file=receipt)
                return real_select(reads, writes, errors, 3)
            ready = real_select(reads, writes, errors, 0)
            if not any(ready):
                clock += timeout
            return ready
        return real_select(reads, writes, errors, timeout)

    select.select = modeled_wait
    time.monotonic = lambda: clock

def restore_native_platform_after_admission(frame, event, arg):
    if (event == 'return' and frame.f_code.co_filename == '<packaged-ssh-guard>'
            and frame.f_code.co_name == 'available_memory' and isinstance(arg, int) and arg >= 512 * 1024 * 1024):
        sys.platform = platform
        sys.setprofile(None)

def open_fixture_meminfo(path, *args, **kwargs):
    if path != '/proc/meminfo':
        return open(path, *args, **kwargs)
    if model_retry_clock:
        with open('memory-probe-times-ms', 'a', encoding='ascii') as receipt:
            print(round(clock * 1000), file=receipt)
    runtime = set(sys.modules) & {'subprocess', 'threading'}
    with open('memory-probe-imports', 'a', encoding='utf-8') as receipt:
        print(' '.join(sorted(runtime)) or '-', file=receipt)
    stream = open('fixture-meminfo', *args, **kwargs)
    if os.path.exists('observe-meminfo-reads'):
        read = stream.read
        def observe_read(size=-1):
            report = read(size)
            with open('meminfo-read-sizes', 'a', encoding='utf-8') as receipt:
                print(size, len(report), file=receipt)
            return report
        stream.read = observe_read
    return stream

def hold_process_import(name, *args, **kwargs):
    module = builtins.__import__(name, *args, **kwargs)
    if name == 'subprocess':
        with open('process-imported', 'w'):
            pass
        deadline = time.monotonic() + 3
        while not os.path.exists('release-import'):
            if time.monotonic() >= deadline:
                raise SystemExit('fixture did not release the import')
            time.sleep(.01)
    return module

scope = {'__name__': '__main__'}
if os.path.exists('model-linux-memory'):
    scope['open'] = open_fixture_meminfo
    sys.platform = 'linux'
    sys.setprofile(restore_native_platform_after_admission)
if os.path.exists('hold-process-import'):
    scope['__builtins__'] = {**vars(builtins), '__import__': hold_process_import}
try:
    exec(source, scope)
finally:
    sys.setprofile(None)
    sys.platform = platform
    with open('guard-imports', 'w', encoding='utf-8') as receipt:
        print(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, file=receipt)
        print(' '.join(sorted(set(sys.modules) - initial)), file=receipt)
""", encoding="utf-8")
        self.python.write_text(
            f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -I -S {shlex.quote(str(probe))} "$@"\n',
            encoding="utf-8",
        )

    def test_unaccepted_lease_skips_memory_parser_and_process_imports(self):
        import fcntl

        self.install_guard_import_probe()
        release = self.home / "release-guard"
        receipt = self.home / "guard-imports"
        scenarios = (
            (b"2\nx", False, 124, b"timed out reading the input frame"),
            (b"1\nx", True, 125, b"input lease closed"),
        )
        for frame, close_input, status, diagnostic in scenarios:
            release.unlink(missing_ok=True)
            receipt.unlink(missing_ok=True)
            with self.subTest(close_input=close_input), self.start(1400) as proc:
                proc.stdin.write(frame)
                proc.stdin.flush()
                if close_input:
                    proc.stdin.close()
                release.touch()
                self.assertEqual(proc.wait(timeout=5), status)
                self.assertEqual(proc.stdout.read(), b"")
                self.assertIn(diagnostic, proc.stderr.read())
                with self.slot.open("ab") as contender:
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                peak, modules = receipt.read_text().splitlines()
                imported = set(modules.split())
                if os.environ.get("LEGION_REPORT_GUARD_IMPORTS") == "1":
                    print(f"Guard close_input={close_input}: {len(imported)} imports, ru_maxrss={peak}", flush=True)
                self.assertNotIn("re", imported, "unaccepted lease loaded the memory parser")
                self.assertFalse(imported & {"subprocess", "threading"}, "unaccepted lease loaded process runtime")

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer")
    def test_darwin_low_memory_wait_skips_regex_import(self):
        self.install_guard_import_probe()
        (self.home / "model-darwin-memory").touch()
        (self.home / "fixture-memory-report").write_bytes(
            b"Mach Virtual Memory Statistics: (page size of 16384 bytes)\n"
            b"Pages free: 0.\nPages inactive: 0.\n"
        )
        with self.start(1230, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            self.assertEqual(proc.wait(timeout=3), 125, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n"
                                               b"\x1eHERMES-SSH-MEMORY-WAIT-v1\n")
        peak, modules = (self.home / "guard-imports").read_text().splitlines()
        imported = set(modules.split())
        if os.environ.get("LEGION_REPORT_GUARD_IMPORTS") == "1":
            print(f"Darwin low memory: {len(imported)} imports, ru_maxrss={peak}", flush=True)
        self.assertIn("subprocess", imported)
        self.assertNotIn("re", imported)

    def test_linux_memory_gate_defers_process_runtime_until_admission(self):
        import fcntl

        self.install_guard_import_probe()
        (self.home / "model-linux-memory").touch()
        release = self.home / "release-guard"
        meminfo = self.home / "fixture-meminfo"
        probe_imports = self.home / "memory-probe-imports"
        pending = b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n"
        expired = b"\x1eHERMES-SSH-MEMORY-WAIT-v1\n"
        admitted = b"\x1eHERMES-SSH-ADMITTED-v1\n"
        scenarios = (("low", 0, 125), ("missing", None, 125), ("malformed", "bad", 125), ("ready", 524288, 7))
        for name, available, status in scenarios:
            for path in (release, meminfo, probe_imports):
                path.unlink(missing_ok=True)
            if available is not None:
                meminfo.write_text(f"MemAvailable: {available} kB\n", encoding="ascii")
            with self.subTest(memory=name), self.start(1750, "exit 7") as proc:
                proc.stdin.write(b"0\n")
                proc.stdin.flush()
                release.touch()
                self.assertEqual(proc.wait(timeout=5), status, proc.stderr.read())
                self.assertEqual(proc.stdout.read(), admitted if name == "ready" else pending + expired)
                with self.slot.open("ab") as contender:
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                runtime_at_probes = set(probe_imports.read_text().splitlines())
                peak, modules = (self.home / "guard-imports").read_text().splitlines()
                imports = set(modules.split())
                if os.environ.get("LEGION_REPORT_GUARD_IMPORTS") == "1":
                    print(f"Modeled Linux {name}: {len(imports)} imports, ru_maxrss={peak}", flush=True)
                self.assertEqual(runtime_at_probes, {"-"}, "memory gate loaded process runtime before admission")
                self.assertEqual("subprocess" in imports, name == "ready")
                if name != "ready":
                    self.assertNotIn("re", imports, "Linux memory admission loaded the regular-expression runtime")

    def test_linux_memory_admission_backs_off_after_first_retry(self):
        import fcntl

        self.install_guard_import_probe()
        (self.home / "model-linux-memory").touch()
        (self.home / "model-linux-retry-clock").touch()
        meminfo = self.home / "fixture-meminfo"
        release = self.home / "release-guard"
        receipt = self.home / "memory-probe-times-ms"
        for observation in ("MemAvailable: 0 kB\n", "invalid report\n"):
            release.unlink(missing_ok=True)
            receipt.unlink(missing_ok=True)
            meminfo.write_text(observation, encoding="ascii")
            with self.subTest(observation=observation):
                with self.start(3000, "printf 'unexpected launch'") as proc:
                    proc.stdin.write(b"0\n")
                    proc.stdin.flush()
                    release.touch()
                    self.assertEqual(proc.wait(timeout=3), 125)
                    self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n"
                                                         b"\x1eHERMES-SSH-MEMORY-WAIT-v1\n")
                    self.assertIn(b"waiting for 512 MiB available memory", proc.stderr.read())
                with self.slot.open("ab") as contender:
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                probes = list(map(int, receipt.read_text().splitlines()))
                if os.environ.get("LEGION_REPORT_PROBE_CADENCE") == "1":
                    print(f"Modeled Linux: {len(probes)} memory reads at {probes} ms", flush=True)
                self.assertEqual(probes, [0, *range(100, 2000, 250), 2000])

    def test_linux_memory_retry_wait_wakes_on_lease_close(self):
        import fcntl

        self.install_guard_import_probe()
        for name in ("model-linux-memory", "model-linux-retry-clock", "hold-linux-retry"):
            (self.home / name).touch()
        (self.home / "fixture-meminfo").write_text("MemAvailable: 0 kB\n", encoding="ascii")
        held = self.home / "linux-retry-held"
        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 2
            while not held.exists():
                self.assertIsNone(proc.poll())
                self.assertLess(time.monotonic(), deadline, "the guard did not reach the second wait")
                time.sleep(.005)
            proc.stdin.close()
            self.assertEqual(proc.wait(timeout=1), 125)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n")
            self.assertIn(b"input lease closed", proc.stderr.read())
        self.assertEqual(held.read_text().strip(), "250")
        self.assertEqual((self.home / "memory-probe-times-ms").read_text().splitlines(), ["0", "100"])
        with self.slot.open("ab") as contender:
            fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_linux_lease_closed_during_process_import_skips_admission(self):
        import fcntl

        self.install_guard_import_probe()
        (self.home / "model-linux-memory").touch()
        (self.home / "hold-process-import").touch()
        (self.home / "fixture-meminfo").write_text("MemAvailable: 524288 kB\n", encoding="ascii")
        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            try:
                deadline = time.monotonic() + 3
                while not (self.home / "process-imported").exists():
                    if proc.poll() is not None or time.monotonic() >= deadline:
                        self.fail("The guard did not reach its subprocess import")
                    time.sleep(.01)
                self.assertTrue((self.home / "memory-probe-imports").exists(), "process runtime loaded before memory admission")
                proc.stdin.close()
            finally:
                (self.home / "release-import").touch()
            self.assertEqual(proc.wait(timeout=5), 125, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"")
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_linux_memory_report_read_is_bounded_before_admission(self):
        import fcntl

        self.install_guard_import_probe()
        (self.home / "model-linux-memory").touch()
        (self.home / "observe-meminfo-reads").touch()
        release = self.home / "release-guard"
        reads = self.home / "meminfo-read-sizes"
        prefix = b"MemAvailable: 524288 kB\n"
        limit = 16 * 1024
        for size in (limit, limit + 1, 24 * 1024):
            release.unlink(missing_ok=True)
            reads.unlink(missing_ok=True)
            (self.home / "fixture-meminfo").write_bytes(prefix + b'x' * (size - len(prefix)))
            with self.subTest(size=size), self.start(1450, "printf ready") as proc:
                proc.stdin.write(b"0\n")
                proc.stdin.flush()
                release.touch()
                if size == limit:
                    self.assertEqual(proc.wait(timeout=3), 0, proc.stderr.read())
                    self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\nready")
                else:
                    self.assertEqual(proc.wait(timeout=3), 125, proc.stderr.read())
                    self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n"
                                                       b"\x1eHERMES-SSH-MEMORY-WAIT-v1\n")
                    _, imports = (self.home / "guard-imports").read_text().splitlines()
                    self.assertFalse(set(imports.split()) & {"re", "subprocess", "threading"})
                self.assertEqual(set(reads.read_text().splitlines()), {f"{limit + 1} {min(size, limit + 1)}"})
                with self.slot.open("ab") as contender:
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_partial_frame_wait_blocks_until_stop(self):
        import fcntl

        self.install_lease_probe()
        (self.home / "measure-frame-waits").touch()
        waits = self.home / "frame-waits-ms"
        idle = self.home / "idle-frame-waits-ms"
        with self.start(6000) as proc:
            proc.stdin.write(b"1\n")
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not waits.exists() or len(waits.read_text().splitlines()) < 2:
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("The guard did not wait for the frame body")
                time.sleep(.01)
            with self.assertRaises(subprocess.TimeoutExpired):
                proc.wait(timeout=.45)
            self.assertEqual(len(idle.read_text().splitlines()) if idle.exists() else 0, 0)
            proc.send_signal(signal.SIGTERM)
            self.assertEqual(proc.wait(timeout=2), 125)
            self.assertEqual(proc.stdout.read(), b"")
            self.assertIn(b"SSH helper input lease closed", proc.stderr.read())
            self.assertFalse((self.home / "probe-started").exists())
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def check_stale_frame_read(self, outcome, expected_status, diagnostic, *, payload_poll=False):
        import fcntl

        self.install_lease_probe()
        for marker in ("drain-frame-readiness", "release-guard", "release-probe"):
            (self.home / marker).touch()
        prefix = b"a" * 29 if payload_poll else b""
        initial = b"30\n" + prefix + b"x" if payload_poll else b"x"
        if payload_poll:
            (self.home / "drain-frame-poll").touch()
        blocked = self.home / "stale-frame-read-blocking"
        would_block = self.home / "stale-frame-read-would-block"
        timeout = 2600 if outcome == "deadline" else 7000
        with self.start(timeout, "exec /bin/cat") as proc:
            proc.stdin.write(initial)
            proc.stdin.flush()
            limit = time.monotonic() + 3
            while not (blocked.exists() or would_block.exists()):
                if proc.poll() is not None or time.monotonic() >= limit:
                    self.fail("Guard did not read after stale stdin readiness")
                time.sleep(.01)
            expected_stdout = b""
            if outcome == "recover":
                proc.stdin.write(b"r" if payload_poll else b"5\nready")
                proc.stdin.flush()
                expected_stdout = b"\x1eHERMES-SSH-ADMITTED-v1\n" + (prefix + b"r" if payload_poll else b"ready")
            elif outcome == "stop":
                proc.send_signal(signal.SIGTERM)
            try:
                status = proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.stdin.close()
                proc.wait(timeout=3)
                self.fail("Guard needed the writer to close to escape a stale frame read")
            self.assertFalse(proc.stdin.closed)
            stderr = proc.stderr.read()
            self.assertEqual(status, expected_status, stderr)
            self.assertEqual(proc.stdout.read(), expected_stdout)
            self.assertEqual(stderr, diagnostic)
            self.assertTrue(would_block.exists(), "the stale read did not return would-block")
            self.assertEqual((self.home / "stdin-blocking-after-frame-exit").read_text(), "True")
            probed = self.home / "stdin-blocking-before-memory-probe"
            if outcome == "recover":
                self.assertEqual(probed.read_text(), "True")
            else:
                self.assertFalse(probed.exists())
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def test_stale_frame_readiness_observes_the_deadline(self):
        self.check_stale_frame_read("deadline", 124, b"SSH helper timed out reading the input frame\n")

    def test_stale_frame_readiness_observes_a_stop_signal(self):
        self.check_stale_frame_read("stop", 125, b"SSH helper input lease closed\n")

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer fixture")
    def test_stale_frame_readiness_retries_and_delivers_the_frame(self):
        self.check_stale_frame_read("recover", 0, b"")

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe readiness reporting")
    def test_stale_buffered_frame_readiness_retries_and_delivers_the_frame(self):
        self.check_stale_frame_read("recover", 0, b"", payload_poll=True)

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe readiness reporting")
    def test_stale_buffered_frame_readiness_observes_a_stop_signal(self):
        self.check_stale_frame_read("stop", 125, b"SSH helper input lease closed\n", payload_poll=True)

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe readiness reporting")
    def test_stale_buffered_frame_readiness_observes_the_deadline(self):
        self.check_stale_frame_read("deadline", 124, b"SSH helper timed out reading the input frame\n",
                                    payload_poll=True)

    def check_frame_tail_after_deadline(self, disconnect):
        self.install_lease_probe()
        (self.home / "modeled-clock").touch()
        (self.home / "expire-during-frame-wait").touch()
        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"1\n")
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not (self.home / "frame-tail-waiting").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("The guard did not wait for the rest of the frame")
                time.sleep(.01)
            if disconnect:
                proc.stdin.close()
            else:
                proc.stdin.write(b"x")
                proc.stdin.flush()
            (self.home / "release-probe").touch()
            status = proc.wait(timeout=5)
            self.assertEqual(proc.stdout.read(), b"", "frame failure was reported as memory admission")
            self.assertEqual(status, 125 if disconnect else 124)
            reason = (b"SSH helper input lease closed" if disconnect
                      else b"SSH helper timed out reading the input frame")
            self.assertIn(reason, proc.stderr.read())
            self.assertFalse((self.home / "probe-started").exists())

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_late_frame_tail_times_out_before_memory_admission(self):
        self.check_frame_tail_after_deadline(disconnect=False)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_frame_tail_eof_keeps_lease_failure_at_deadline(self):
        self.check_frame_tail_after_deadline(disconnect=True)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_closed_lease_skips_memory_probe(self):
        self.check_closed_lease_before_probe(b"1\nx")

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe hangup reporting")
    def test_closed_buffered_lease_skips_remaining_frame_reads(self):
        (self.home / "measure-frame-reads").touch()
        self.check_closed_lease_before_probe(b"2048\n" + b"x" * 2048)
        reads = (self.home / "frame-read-sizes").read_text().splitlines()
        self.assertEqual(reads, ["32"], "a buffered frame was read after its lease closed")

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe hangup reporting")
    def test_lease_closed_during_block_readiness_wait_skips_buffered_input(self):
        self.install_lease_probe()
        for marker in ("measure-frame-reads", "measure-frame-waits", "pause-frame-wait", "release-probe"):
            (self.home / marker).touch()
        header = b"512\n"
        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(header)
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not (self.home / "frame-wait-paused").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("the guard did not wait at the payload block boundary")
                time.sleep(.01)
            proc.stdin.write(b"x" * 512)
            proc.stdin.close()
            (self.home / "release-frame-wait").touch()
            self.assertEqual(proc.wait(timeout=5), 125)
            self.assertEqual(proc.stdout.read(), b"")
            self.assertIn(b"SSH helper input lease closed", proc.stderr.read())
            self.assertFalse((self.home / "probe-started").exists())
        reads = (self.home / "frame-read-sizes").read_text().splitlines()
        self.assertEqual(list(map(int, reads)), [len(header)])

    def check_buffered_open_lease(self, expected_waits):
        self.install_lease_probe()
        for marker in ("measure-frame-waits", "release-probe"):
            (self.home / marker).touch()
        payload = b"ab\x00\n" * 128
        with self.start(6000, "exec /bin/cat") as proc:
            proc.stdin.write(str(len(payload)).encode("ascii") + b"\n" + payload)
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            self.assertEqual(proc.wait(timeout=5), 0, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n" + payload)
        waits = (self.home / "frame-selects-ms").read_text().splitlines()
        self.assertEqual(len(waits), expected_waits)

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe readiness reporting")
    def test_buffered_open_lease_reuses_block_readiness(self):
        self.check_buffered_open_lease(1)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer fixture")
    def test_buffered_open_lease_without_poll_uses_select(self):
        (self.home / "no-frame-poll").touch()
        self.check_buffered_open_lease(2)

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe hangup reporting")
    def test_lease_closed_between_blocks_skips_the_buffered_tail(self):
        self.install_lease_probe()
        (self.home / "measure-frame-reads").touch()
        first_block_end = 32 + 65536
        (self.home / "pause-frame-after").write_text(str(first_block_end))
        frame = b"66560\n" + b"x" * 66560

        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(frame[:32])
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            proc.stdin.write(frame[32:])
            proc.stdin.flush()
            deadline = time.monotonic() + 3
            while not (self.home / "frame-block-paused").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("the guard did not finish reading the first payload block")
                time.sleep(.01)
            proc.stdin.close()
            (self.home / "release-frame-block").touch()
            (self.home / "release-probe").touch()
            self.assertEqual(proc.wait(timeout=4), 125)
            self.assertEqual(proc.stdout.read(), b"")
            self.assertIn(b"SSH helper input lease closed", proc.stderr.read())
            self.assertFalse((self.home / "probe-started").exists())

        reads = (self.home / "frame-read-sizes").read_text().splitlines()
        self.assertEqual(sum(map(int, reads)), first_block_end, "buffered tail was read after hangup")

    def check_lease_closed_during_partial_block(self, *, waiting):
        self.install_lease_probe()
        (self.home / "measure-frame-reads").touch()
        initial = b"4096\n" + b"x" * 1024
        if waiting:
            (self.home / "measure-frame-waits").touch()
            (self.home / "pause-frame-wait").write_text(str(len(initial)))
            paused, release = "frame-wait-paused", "release-frame-wait"
        else:
            (self.home / "pause-frame-after").write_text(str(len(initial)))
            paused, release = "frame-block-paused", "release-frame-block"

        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(initial)
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not (self.home / paused).exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("the guard did not pause inside the partial payload block")
                time.sleep(.01)

            proc.stdin.write(b"x" * 3072)
            proc.stdin.close()
            (self.home / release).touch()
            (self.home / "release-probe").touch()
            self.assertEqual(proc.wait(timeout=5), 125)
            self.assertEqual(proc.stdout.read(), b"")
            self.assertIn(b"SSH helper input lease closed", proc.stderr.read())
            self.assertFalse((self.home / "probe-started").exists())

        reads = (self.home / "frame-read-sizes").read_text().splitlines()
        self.assertEqual(sum(map(int, reads)), len(initial))

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe hangup reporting")
    def test_lease_closed_during_partial_block_skips_the_buffered_continuation(self):
        self.check_lease_closed_during_partial_block(waiting=False)

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe hangup reporting")
    def test_lease_closed_during_continuation_wait_skips_buffered_input(self):
        self.check_lease_closed_during_partial_block(waiting=True)

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe readiness reporting")
    def test_delayed_live_frame_continuation_uses_one_readiness_wait(self):
        self.install_lease_probe()
        for marker in ("measure-frame-reads", "measure-frame-waits", "release-probe"):
            (self.home / marker).touch()
        payload = bytes(range(256)) * 16
        initial = b"4096\n" + payload[:1024]
        for marker in ("pause-frame-wait", "measure-frame-continuation"):
            (self.home / marker).write_text(str(len(initial)))

        with self.start(6000, "exec /bin/cat") as proc:
            proc.stdin.write(initial)
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not (self.home / "frame-wait-paused").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("the guard did not wait for the remaining payload")
                time.sleep(.01)
            proc.stdin.write(payload[1024:])
            proc.stdin.flush()
            (self.home / "release-frame-wait").touch()
            self.assertEqual(proc.wait(timeout=5), 0, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n" + payload)

        waits = (self.home / "frame-continuation-waits").read_text().splitlines()
        self.assertEqual(waits, ["poll"])

    @unittest.skipUnless(sys.platform == "darwin", "requires Darwin pipe hangup reporting")
    def test_canceled_partial_frame_skips_coalescing_allocation(self):
        self.install_lease_probe()
        for marker in ("measure-frame-buffer", "measure-frame-reads", "measure-frame-waits", "release-probe"):
            (self.home / marker).touch()
        initial = b"66560\n" + b"x" * 1023
        (self.home / "pause-frame-wait").write_text(str(len(initial)))
        allocation = self.home / "frame-coalescing-allocation"
        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(initial)
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not (self.home / "frame-wait-paused").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("the guard did not wait after a short payload read")
                time.sleep(.01)
            allocated_while_waiting = allocation.exists()
            proc.stdin.close()
            (self.home / "release-frame-wait").touch()
            self.assertEqual(proc.wait(timeout=5), 125)
            self.assertEqual(proc.stdout.read(), b"")
            self.assertIn(b"SSH helper input lease closed", proc.stderr.read())
            self.assertFalse((self.home / "probe-started").exists())

        self.assertFalse(allocated_while_waiting, "the guard allocated 64 KiB before the second read")
        self.assertFalse(allocation.exists(), "the canceled block was assembled")

    def check_fragmented_frame_reads(self, *, direct, close_at_retry=False, select_only=False):
        self.install_lease_probe()
        for marker in ("measure-frame-reads", "release-probe"):
            (self.home / marker).touch()
        mode = "measure-guard-readv" if direct else "no-guard-readv"
        (self.home / mode).touch()
        retry = self.home / "guard-readv-retried"
        if close_at_retry:
            (self.home / "hold-guard-readv-retry").touch()
        if select_only:
            (self.home / "no-frame-poll").touch()
        sizes = self.home / "frame-read-sizes"
        payload = bytes(range(256)) * 16
        header = b"4096\n"

        with self.start(6000, "exec /bin/cat") as proc:
            (self.home / "release-guard").touch()
            for fragment, expected in ((header + payload[:1024], len(header) + 1024),
                                       (payload[1024:2048], len(header) + 2048)):
                proc.stdin.write(fragment)
                proc.stdin.flush()
                deadline = time.monotonic() + 3
                while not sizes.exists() or sum(map(int, sizes.read_text().splitlines())) < expected:
                    if proc.poll() is not None or time.monotonic() >= deadline:
                        self.fail("the guard did not consume the expected fragment")
                    time.sleep(.01)
            proc.stdin.write(payload[2048:])
            proc.stdin.flush()
            if close_at_retry:
                deadline = time.monotonic() + 3
                while not retry.exists():
                    if proc.poll() is not None or time.monotonic() >= deadline:
                        self.fail("the guard did not reach the stale direct read")
                    time.sleep(.01)
                proc.stdin.close()
                (self.home / "release-guard-readv-retry").touch()
                self.assertEqual(proc.wait(timeout=5), 125)
                self.assertIn(b"SSH helper input lease closed", proc.stderr.read())
                self.assertEqual(proc.stdout.read(), b"")
                self.assertFalse((self.home / "probe-started").exists())
            else:
                self.assertEqual(proc.wait(timeout=5), 0, proc.stderr.read())
                self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n" + payload)

        counts = self.home / "guard-readv-sizes"
        direct_bytes = sum(map(int, counts.read_text().splitlines())) if counts.exists() else 0
        self.assertEqual(direct_bytes, 2048 if direct and not close_at_retry else 0)
        if close_at_retry:
            self.assertEqual(retry.read_text(), "1")
            self.assertEqual(sum(map(int, sizes.read_text().splitlines())), len(header) + 2048)
        elif direct:
            self.assertEqual(retry.read_text(), "2")

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "readv"), "requires Darwin readv")
    def test_fragmented_frame_reads_directly_after_retrying_eagain(self):
        self.check_fragmented_frame_reads(direct=True)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "readv"), "requires Darwin readv")
    def test_direct_frame_retry_observes_hangup_before_reading_more(self):
        self.check_fragmented_frame_reads(direct=True, close_at_retry=True)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "readv"), "requires Darwin readv")
    def test_fragmented_frame_reads_directly_with_select_only(self):
        self.check_fragmented_frame_reads(direct=True, select_only=True)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer fixture")
    def test_fragmented_frame_keeps_the_copy_fallback_without_readv(self):
        self.check_fragmented_frame_reads(direct=False)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin memory observer fixture")
    def test_two_reads_complete_a_frame_without_a_mutable_buffer(self):
        self.install_lease_probe()
        for marker in ("measure-frame-reads", "release-probe"):
            (self.home / marker).touch()
        payload = bytes(range(256)) * 16
        header = b"4096\n"
        (self.home / "measure-frame-buffer").write_text(str(len(payload)))
        sizes = self.home / "frame-read-sizes"
        with self.start(6000, "exec /bin/cat") as proc:
            (self.home / "release-guard").touch()
            for fragment, expected in ((header, len(header)), (payload[:1024], len(header) + 1024)):
                proc.stdin.write(fragment)
                proc.stdin.flush()
                deadline = time.monotonic() + 3
                while not sizes.exists() or sum(map(int, sizes.read_text().splitlines())) < expected:
                    if proc.poll() is not None or time.monotonic() >= deadline:
                        self.fail("the guard did not consume the expected fragment")
                    time.sleep(.01)
            proc.stdin.write(payload[1024:])
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=5), 0, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n" + payload)

        self.assertEqual(list(map(int, sizes.read_text().splitlines())), [len(header), 1024, 3072])
        self.assertFalse((self.home / "frame-coalescing-allocation").exists(),
                         "two complete fragments still allocated a mutable block")

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_trailing_byte_cannot_mask_disconnected_lease(self):
        self.check_closed_lease_before_probe(b"1\nx?")

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_prefilled_small_frame_uses_one_input_read(self):
        self.install_lease_probe()
        (self.home / "measure-frame-reads").touch()
        payload = b"ab\x00\ncd"
        frame = str(len(payload)).encode("ascii") + b"\n" + payload
        with self.start(6000, "exec /bin/cat") as proc:
            proc.stdin.write(frame)
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            self.assertEqual(proc.wait(timeout=5), 0, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n" + payload)
        reads = (self.home / "frame-read-sizes").read_text().splitlines()
        self.assertEqual(list(map(int, reads)), [len(frame)])

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_trailing_byte_rejects_frame_while_lease_is_open(self):
        self.install_lease_probe()
        for payload in (b"x", b"x" * 32):
            with self.subTest(size=len(payload)), self.start(6000, "printf 'unexpected launch'") as proc:
                frame = str(len(payload)).encode("ascii") + b"\n" + payload + b"?"
                proc.stdin.write(frame)
                proc.stdin.flush()
                (self.home / "release-probe").touch()
                (self.home / "release-guard").touch()
                self.assertEqual(proc.wait(timeout=5), 125)
                self.assertEqual(proc.stdout.read(), b"")
                self.assertIn(b"SSH helper input lease closed", proc.stderr.read())
                self.assertFalse((self.home / "probe-started").exists())

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_frame_header_limit_includes_delimiter(self):
        self.install_lease_probe()
        (self.home / "measure-frame-reads").touch()
        (self.home / "release-probe").touch()
        with self.start(6000, "exit 0") as proc:
            proc.stdin.write(b"0" * 31)
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not (self.home / "frame-read-sizes").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("The guard did not read the partial header")
                time.sleep(.01)
            proc.stdin.write(b"\n")
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=5), 0, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
        with self.start(6000) as proc:
            proc.stdin.write(b"0" * 32 + b"\n")
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=5), 125)
            self.assertEqual(proc.stdout.read(), b"")
            self.assertIn(b"header is too long", proc.stderr.read())

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_lease_closed_during_memory_probe_is_not_admitted(self):
        self.install_lease_probe()
        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"1\nx")
            proc.stdin.flush()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not (self.home / "probe-started").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("Memory observation did not start")
                time.sleep(0.01)
            proc.stdin.close()
            (self.home / "release-probe").touch()
            self.assertEqual(proc.wait(timeout=5), 125)
            self.assertEqual(proc.stdout.read(), b"")
            self.assertIn(b"SSH helper input lease closed", proc.stderr.read())

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_lease_closed_while_waiting_for_memory_is_not_admitted(self):
        import select

        self.install_lease_probe()
        (self.home / "low-memory").touch()
        (self.home / "measure-memory-waits").touch()
        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"1\nx")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            self.assertTrue(select.select([proc.stdout], [], [], 3)[0])
            self.assertEqual(proc.stdout.readline(), b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n")
            deadline = time.monotonic() + 3
            while not (self.home / "long-memory-wait-entered").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("The guard did not enter its longer memory wait")
                time.sleep(0.01)
            proc.stdin.close()
            self.assertEqual(proc.wait(timeout=5), 125)
            self.assertEqual(proc.stdout.read(), b"")
            self.assertIn(b"SSH helper input lease closed", proc.stderr.read())

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_darwin_memory_recovery_starts_waiting_helper(self):
        import select

        self.install_lease_probe()
        pressure = self.home / "low-memory"
        pressure.touch()
        with self.start(6000, "printf 'recovered\n'") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            self.assertTrue(select.select([proc.stdout], [], [], 3)[0])
            self.assertEqual(proc.stdout.readline(), b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n")
            pressure.unlink()
            self.assertEqual(proc.wait(timeout=3), 0, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\nrecovered\n")

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_memory_wait_holds_slot_without_starting_a_second_guard(self):
        import fcntl
        import select

        self.install_lease_probe()
        wrapper = self.python.read_text()
        self.python.write_text(wrapper.replace(
            "#!/bin/sh\n", "#!/bin/sh\nprintf 'start\\n' >> \"$HOME/guard-starts\"\n", 1,
        ))
        starts = self.home / "guard-starts"
        pressure = self.home / "low-memory"
        pressure.touch()
        with self.start(9000, "printf 'unexpected owner launch'") as owner:
            owner.stdin.write(b"0\n")
            owner.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            self.assertTrue(select.select([owner.stdout], [], [], 3)[0])
            self.assertEqual(owner.stdout.readline(), b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n")
            self.assertEqual(starts.read_text().splitlines(), ["start"])

            with self.start(1350, "printf 'unexpected contender launch'") as waiting:
                waiting.stdin.write(b"0\n")
                waiting.stdin.flush()
                self.wait_for_busy_poll(waiting)
                self.assertEqual(waiting.wait(timeout=3), 124, waiting.stderr.read())
                self.assertEqual(waiting.stdout.read(), b"")
            self.assertIsNone(owner.poll())
            self.assertEqual(starts.read_text().splitlines(), ["start"])

            owner.stdin.close()
            self.assertEqual(owner.wait(timeout=3), 125)
            self.assertEqual(owner.stdout.read(), b"")
            self.assertIn(b"SSH helper input lease closed", owner.stderr.read())
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

        pressure.unlink()
        with self.start(6000, "printf reused") as following:
            following.stdin.write(b"0\n")
            following.stdin.flush()
            self.assertEqual(following.wait(timeout=3), 0, following.stderr.read())
            self.assertEqual(following.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\nreused")
        self.assertEqual(starts.read_text().splitlines(), ["start", "start"])
        self.assertEqual((self.home / "lock-attempts").read_text().splitlines(), ["0", *(["75"] * 4), "0"])

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_stop_signal_wakes_the_memory_admission_wait(self):
        import fcntl

        self.install_lease_probe()
        (self.home / "low-memory").touch()
        (self.home / "measure-memory-waits").touch()
        with self.start(6000, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not (self.home / "memory-wait-entered").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("The guard did not wait for the next memory probe")
                time.sleep(.01)
            proc.send_signal(signal.SIGTERM)
            self.assertEqual(proc.wait(timeout=3), 125)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n")
            self.assertIn(b"SSH helper input lease closed", proc.stderr.read())
            self.assertTrue((self.home / "memory-wait-woke-on-signal").exists())
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def check_admission_handoff(self, interrupted_by, expected_status, expected_reason):
        import fcntl
        import select

        self.install_lease_probe()
        (self.home / "hold-admission").touch()
        if interrupted_by == "deadline":
            (self.home / "modeled-clock").touch()
            (self.home / "expire-at-admission").touch()
        with self.start(6000, "printf 'launched\\n'") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            self.assertTrue(select.select([proc.stdout], [], [], 3)[0])
            self.assertEqual(proc.stdout.readline(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            if interrupted_by == "disconnect":
                proc.stdin.close()
            (self.home / "release-admission").touch()
            status = proc.wait(timeout=5)
            launches = self.home / "child-launches"
            if interrupted_by:
                self.assertFalse(launches.exists(), "the guard started a child after cancellation")
                self.assertEqual(proc.stdout.read(), b"")
                self.assertIn(expected_reason, proc.stderr.read())
            else:
                self.assertEqual(launches.read_text().splitlines(), ["start"])
                self.assertEqual(proc.stdout.read(), b"launched\n")
                self.assertEqual(proc.stderr.read(), b"")
            self.assertEqual(status, expected_status)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_lease_closed_during_admission_marker_skips_launch(self):
        self.check_admission_handoff("disconnect", 125, b"input lease closed")

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_deadline_expires_during_admission_marker_skips_launch(self):
        self.check_admission_handoff("deadline", 124, b"timed out before launch")

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_open_lease_after_admission_marker_launches_once(self):
        self.check_admission_handoff(None, 0, b"")

    def check_waiting_admission_output(self, *, lease_closed, stdout_full, race=False, drain=False):
        import fcntl
        import select

        self.install_lease_probe()
        if race:
            (self.home / "race-admission-output").touch()
        else:
            (self.home / "hold-admission-output").touch()
            if stdout_full:
                (self.home / "fill-admission-output").touch()
        timeout = 6000 if lease_closed else 2500
        with self.start(timeout, "touch child-launched") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            receipt = self.home / "admission-output-held"
            attempted = self.home / "admission-write-attempted"
            limit = time.monotonic() + 3
            while not (receipt.exists() and (not race or attempted.exists())):
                if proc.poll() is not None or time.monotonic() >= limit:
                    self.fail("Guard did not reach the admission output handoff")
                time.sleep(.01)
            filled = int(receipt.read_text())
            self.assertEqual(filled > 0, stdout_full)
            expected_stdout = b"x" * filled
            if drain:
                self.assertEqual(proc.stdout.read(filled), expected_stdout)
                expected_stdout = b"\x1eHERMES-SSH-ADMITTED-v1\n"
            elif lease_closed:
                proc.stdin.close()
            (self.home / "release-admission-output").touch()
            rescued = False
            prefix = b""
            try:
                status = proc.wait(timeout=2.5)
            except subprocess.TimeoutExpired:
                rescued = True
                prefix = os.read(proc.stdout.fileno(), select.PIPE_BUF)
                status = proc.wait(timeout=4)
            stdout = prefix + proc.stdout.read()
            stderr = proc.stderr.read()
            self.assertFalse(rescued, "guard needed a reader to unblock its admission marker")
            if race:
                self.assertEqual(attempted.read_text(), "eagain")
            self.assertEqual(status, 0 if drain else 125 if lease_closed else 124, stderr)
            self.assertEqual(stdout, expected_stdout)
            self.assertEqual((self.home / "child-launched").exists(), drain)
            if drain:
                self.assertEqual((self.home / "admission-child-stdout-blocking").read_text(), "True")
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_admission_output_full_still_observes_lease_close(self):
        self.check_waiting_admission_output(lease_closed=True, stdout_full=True)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_admission_output_full_honors_deadline_with_high_wake_fd(self):
        self.request_high_wake_reader()
        self.check_waiting_admission_output(lease_closed=False, stdout_full=True)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_admission_output_ready_does_not_override_lease_close(self):
        self.check_waiting_admission_output(lease_closed=True, stdout_full=False)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_admission_output_race_observes_lease_close(self):
        self.check_waiting_admission_output(lease_closed=True, stdout_full=True, race=True)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin child watcher")
    def test_admission_output_race_closes_watcher_on_lease_loss(self):
        (self.home / "hide-waitid").touch()
        (self.home / "observe-watch-close").touch()
        self.check_waiting_admission_output(lease_closed=True, stdout_full=True, race=True)
        self.assertTrue((self.home / "child-watcher-closed").exists())

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_admission_output_race_honors_deadline(self):
        self.check_waiting_admission_output(lease_closed=False, stdout_full=True, race=True)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_admission_output_race_retries_when_pipe_drains(self):
        self.check_waiting_admission_output(lease_closed=False, stdout_full=True, race=True, drain=True)

    def check_memory_notice_with_full_output(self, *, during_pending, drain_pending=False):
        import fcntl
        import select

        self.install_lease_probe()
        (self.home / "low-memory").touch()
        notice = "pending" if during_pending else "expiry"
        (self.home / f"fill-before-memory-{notice}").touch()
        lease_closed = during_pending and not drain_pending
        with self.start(6000 if lease_closed else 2500, "touch child-launched") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            if not during_pending:
                self.assertTrue(select.select([proc.stdout], [], [], 2)[0])
                pending = b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n"
                self.assertEqual(os.read(proc.stdout.fileno(), len(pending)), pending)
            receipt = self.home / "memory-output-filled"
            handoff = self.home / "memory-notice-checked" if during_pending else receipt
            deadline = time.monotonic() + 3
            while not (receipt.exists() and handoff.exists()):
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("Guard did not reach the full memory notice pipe")
                time.sleep(.01)
            filled = int(receipt.read_text())
            self.assertGreater(filled, 0)
            expected_stdout = b"x" * filled
            if drain_pending:
                self.assertEqual(proc.stdout.read(filled), expected_stdout)
                expected_stdout = (b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n"
                                   b"\x1eHERMES-SSH-MEMORY-WAIT-v1\n")
            elif lease_closed:
                proc.stdin.close()
            prefix = b""
            try:
                status = proc.wait(timeout=2.5)
            except subprocess.TimeoutExpired:
                prefix = os.read(proc.stdout.fileno(), select.PIPE_BUF)
                status = proc.wait(timeout=4)
            stdout = prefix + proc.stdout.read()
            stderr = proc.stderr.read()
            self.assertEqual(prefix, b"", "guard needed a reader to unblock a memory notice")
            self.assertEqual(status, 125, stderr)
            self.assertEqual(stdout, expected_stdout)
            diagnostic = b"input lease closed" if lease_closed else b"waiting for 512 MiB available memory"
            self.assertIn(diagnostic, stderr)
            self.assertFalse((self.home / "child-launched").exists())
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_full_memory_pending_output_observes_lease_close(self):
        self.check_memory_notice_with_full_output(during_pending=True)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_full_memory_pending_output_retries_when_pipe_drains(self):
        self.check_memory_notice_with_full_output(during_pending=True, drain_pending=True)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_full_memory_expiry_output_releases_slot(self):
        self.check_memory_notice_with_full_output(during_pending=False)

    def check_child_spawn_interruption(self, disconnect, payload, expected_reason, *, measure_cleanup_memory=False):
        import fcntl

        self.install_lease_probe()
        (self.home / "hold-child-spawn").touch()
        if not disconnect:
            (self.home / "modeled-clock").touch()
            (self.home / "expire-during-child-spawn").touch()
        receipt = self.home / "held-child-pid"
        readiness = [receipt]
        command = "exec /bin/cat"
        if measure_cleanup_memory:
            (self.home / "measure-cleanup-memory").touch()
            readiness.append(self.home / "cleanup-child-ready")
            command = "trap '' TERM; : > cleanup-child-ready; exec /bin/cat"
        with self.start(6000, command) as proc:
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            proc.stdin.write(f"{len(payload)}\n".encode())
            proc.stdin.write(payload)
            proc.stdin.flush()
            try:
                deadline = time.monotonic() + 3
                while not all(path.exists() for path in readiness):
                    if proc.poll() is not None or time.monotonic() >= deadline:
                        self.fail("The guard did not start the fixture child")
                    time.sleep(.01)
                child = int(receipt.read_text())
                if disconnect:
                    proc.stdin.close()
            finally:
                (self.home / "release-child-spawn").touch()
            status = proc.wait(timeout=3)
            self.assertFalse((self.home / "feeder-starts").exists(), "the guard started a stale stdin feeder")
            self.assertFalse((self.home / "child-stdin-written").exists(), "the guard wrote stale input")
            self.assertEqual(status, 124)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            self.assertIn(expected_reason, proc.stderr.read())
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_lease_closed_during_child_spawn_skips_inline_input(self):
        self.check_child_spawn_interruption(True, b"stale", b"input lease closed")

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_deadline_during_child_spawn_skips_input_feeder(self):
        self.check_child_spawn_interruption(False, b"x" * 8192, b"timed out before input delivery")

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_child_spawn_cancellation_releases_payload_before_cleanup(self):
        self.check_child_spawn_interruption(
            True, b"x" * (12 * 1024 * 1024), b"input lease closed", measure_cleanup_memory=True,
        )
        self.assert_cleanup_releases_payload()

    def assert_cleanup_releases_payload(self):
        before = int((self.home / "pre-frame-traced-bytes").read_text())
        cleanup = int((self.home / "cleanup-traced-bytes").read_text())
        if os.environ.get("LEGION_REPORT_GUARD_PEAK") == "1":
            print(f"Guard traced bytes before frame: {before}, at first TERM: {cleanup}", flush=True)
        self.assertLess(cleanup - before, 512 * 1024, "buffered frame stayed live during cleanup")

    def check_feeder_start_failure(self, *, full_stderr):
        import fcntl

        self.install_lease_probe()
        for marker in ("hold-child-spawn", "release-child-spawn", "fail-feeder-start",
                       "release-probe", "release-guard"):
            (self.home / marker).touch()
        if full_stderr:
            (self.home / "fill-feeder-stderr").touch()
        with self.start(6000, "exec /bin/cat") as proc:
            proc.stdin.write(b"8192\n" + b"x" * 8192)
            proc.stdin.flush()
            receipt = self.home / "feeder-stderr-bytes"
            prefix = b""
            try:
                status = proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.assertTrue(full_stderr and receipt.exists(), "feeder failure did not reach stderr")
                self.assertTrue((self.home / "child-reaped-before-unlock").exists())
                prefix = proc.stderr.read(int(receipt.read_text()))
                status = proc.wait(timeout=3)
            stderr = prefix + proc.stderr.read()
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            self.assertEqual((self.home / "feeder-starts").read_text(), "start\n")
            self.assertFalse((self.home / "child-stdin-written").exists())
            self.assertFalse((self.home / "fixture-cleaned-child").exists())
            self.assertTrue((self.home / "child-reaped-before-unlock").exists())
            child = int((self.home / "held-child-pid").read_text())
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertFalse(bool(prefix), "guard needed a reader after the feeder thread failed")
            self.assertEqual(status, 125, stderr)
            if full_stderr:
                self.assertEqual(stderr, b"x" * int(receipt.read_text()))
            else:
                self.assertEqual(stderr, b"Could not start SSH input feeder: can't start new thread\n")

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires the Darwin memory observer and nonreaping waitid")
    def test_feeder_start_failure_reports_guard_error(self):
        self.check_feeder_start_failure(full_stderr=False)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires the Darwin memory observer and nonreaping waitid")
    def test_feeder_start_failure_exits_with_full_stderr(self):
        self.check_feeder_start_failure(full_stderr=True)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin child watcher")
    def test_child_watch_allocation_failure_does_not_report_admission(self):
        import fcntl

        self.install_lease_probe()
        for marker in ("hide-waitid", "fail-watch-allocation", "release-probe", "release-guard"):
            (self.home / marker).touch()

        command = ": > worker-started; printf 'worker output\\n'"
        with self.start(6000, command) as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=4), 125)
            self.assertIn(b"modeled child watcher allocation failure", proc.stderr.read())
            self.assertFalse((self.home / "worker-started").exists())
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.assertEqual(proc.stdout.read(), b"", "worker admission was reported without a watcher")

        (self.home / "fail-watch-allocation").unlink()
        with self.start(6000, command) as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=4), 0)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\nworker output\n")
            self.assertTrue((self.home / "worker-started").exists())

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin child watcher")
    def test_child_watch_registration_failure_releases_payload_before_cleanup(self):
        import fcntl

        self.install_lease_probe()
        for marker in ("hide-waitid", "fail-watch-registration", "measure-cleanup-memory",
                       "release-probe", "release-guard"):
            (self.home / marker).touch()
        payload = b"x" * (12 * 1024 * 1024)
        command = "trap '' TERM; : > cleanup-child-ready; exec /bin/cat"
        with self.start(6000, command) as proc:
            proc.stdin.write(f"{len(payload)}\n".encode())
            proc.stdin.write(payload)
            proc.stdin.flush()
            self.assertEqual(proc.wait(timeout=4), 125)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            self.assertIn(b"modeled child watcher registration failure", proc.stderr.read())
            self.assertFalse((self.home / "feeder-starts").exists())
            self.assertFalse((self.home / "fixture-cleaned-child").exists())
            child = int((self.home / "watched-child").read_text())
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.assert_cleanup_releases_payload()

    def check_child_exited_during_spawn(self, payload):
        import fcntl

        self.install_lease_probe()
        for marker in ("hold-child-spawn", "exit-during-child-spawn", "verify-exited-anchor",
                       "release-child-spawn", "release-probe", "release-guard"):
            (self.home / marker).touch()
        with self.start(6000, "exit 7") as proc:
            proc.stdin.write(f"{len(payload)}\n".encode() + payload)
            proc.stdin.flush()
            status = proc.wait(timeout=4)
            stderr = proc.stderr.read()
            self.assertEqual(status, 7, stderr)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            self.assertEqual(stderr, b"")
            child = int((self.home / "held-child-pid").read_text())
            self.assertTrue((self.home / "unreaped-group-leader").exists())
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.assertFalse((self.home / "child-stdin-written").exists(), "wrote stdin after child exit")
        self.assertFalse((self.home / "feeder-starts").exists(), "started a feeder after child exit")

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with nonreaping waitid")
    def test_waitid_child_exit_during_spawn_skips_inline_input(self):
        self.check_child_exited_during_spawn(b"stale")

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with kqueue and a nonreaping fixture")
    def test_kqueue_child_exit_during_spawn_skips_input_feeder(self):
        (self.home / "hide-waitid").touch()
        self.check_child_exited_during_spawn(b"x" * 8192)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_low_memory_reduces_darwin_probe_frequency(self):
        self.check_darwin_probe_cadence("low-memory")

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_unknown_memory_reduces_darwin_probe_frequency(self):
        self.check_darwin_probe_cadence("unknown-memory")

    def check_darwin_probe_cadence(self, observation):
        self.install_lease_probe()
        (self.home / observation).touch()
        (self.home / "modeled-clock").touch()
        with self.start(6200, "printf 'unexpected launch'") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            self.assertEqual(proc.wait(timeout=5), 125)
            self.assertEqual(proc.stdout.read(),
                             b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n"
                             b"\x1eHERMES-SSH-MEMORY-WAIT-v1\n")
            self.assertIn(b"waiting for 512 MiB available memory", proc.stderr.read())
        probes = (self.home / "probe-times-ms").read_text().splitlines()
        waits = list(map(int, (self.home / "lease-waits-ms").read_text().splitlines()))
        if os.environ.get("LEGION_REPORT_PROBE_CADENCE") == "1":
            print(f"Darwin modeled probe times (ms): {', '.join(probes)}", flush=True)
            print(f"Modeled lease waits (ms): {waits}", flush=True)
        self.assertEqual(waits, [250, *([500] * 9), 450])
        self.assertEqual(list(map(int, probes)), [0, *range(250, 5200, 500)])

    @contextmanager
    def running_child_with_empty_frame(self, stop_after_eof=False, timeout_ms=9000, *, ignore_term=False):
        self.install_lease_probe()
        action = "os.kill(os.getpid(), signal.SIGSTOP)" if stop_after_eof else ""
        term_policy = "signal.signal(signal.SIGTERM, signal.SIG_IGN)" if ignore_term else ""
        sink = f"""import os, signal, stat, time
from pathlib import Path

assert stat.S_ISFIFO(os.fstat(0).st_mode)
assert os.read(0, 1) == b''
{term_policy}
with Path('empty-frame-pid.tmp').open('w') as receipt:
    receipt.write(str(os.getpid()))
Path('empty-frame-pid.tmp').replace('empty-frame-pid')
{action}
deadline = time.monotonic() + 5
while not Path('release-sink').exists():
    if time.monotonic() >= deadline:
        raise SystemExit('fixture did not release the sink')
    time.sleep(.01)
"""
        command = f"exec {shlex.quote(sys.executable)} -I -S -c {shlex.quote(sink)}"
        with self.start(timeout_ms, command) as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            receipt = self.home / "empty-frame-pid"
            deadline = time.monotonic() + 3
            try:
                while not receipt.exists():
                    status = proc.poll()
                    if status is not None or time.monotonic() >= deadline:
                        os.set_blocking(proc.stderr.fileno(), False)
                        stderr = proc.stderr.read(4096)
                        wake_fd = self.home / "high-wake-fd"
                        wake_reader = wake_fd.read_text().strip() if wake_fd.exists() else "unused"
                        self.fail(
                            f"Child did not report empty-frame EOF "
                            f"(guard status={status}, wake reader={wake_reader!r}, stderr={stderr!r})"
                        )
                    time.sleep(0.01)
                yield proc, int(receipt.read_text())
            finally:
                if proc.poll() is None:
                    proc.stdin.close()
                    try:
                        proc.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        pass

    def request_high_wake_reader(self):
        import resource

        _, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        if hard != resource.RLIM_INFINITY and hard < 1025:
            self.skipTest("the process cannot allocate a descriptor above the select limit")
        receipt = self.home / "high-wake-fd"
        receipt.touch()
        return receipt

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(signal, "pthread_sigmask"),
                         "requires Darwin and POSIX signal masks")
    def test_inherited_signal_mask_allows_stop_and_child_reaping(self):
        import fcntl

        (self.home / "inherited-signal-mask").touch()
        with self.running_child_with_empty_frame() as (proc, child):
            proc.send_signal(signal.SIGTERM)
            self.assertEqual(proc.wait(timeout=3), 124, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(signal, "pthread_sigmask") and hasattr(os, "waitid"),
                         "requires Darwin waitid and POSIX signal masks")
    def test_inherited_signal_mask_allows_normal_child_exit(self):
        import fcntl

        (self.home / "inherited-signal-mask").touch()
        with self.running_child_with_empty_frame() as (proc, child):
            (self.home / "release-sink").touch()
            self.assertEqual(proc.wait(timeout=3), 0, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_high_guard_wake_reader_reaps_child_after_lease_loss(self):
        import fcntl

        receipt = self.request_high_wake_reader()
        with self.running_child_with_empty_frame() as (proc, child):
            self.assertGreaterEqual(int(receipt.read_text()), 1024)
            proc.stdin.close()
            self.assertEqual(proc.wait(timeout=3), 124, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin child watcher")
    def test_high_guard_wake_reader_observes_kqueue_child_exit(self):
        import fcntl

        receipt = self.request_high_wake_reader()
        (self.home / "hide-waitid").touch()
        with self.running_child_with_empty_frame() as (proc, child):
            self.assertGreaterEqual(int(receipt.read_text()), 1024)
            (self.home / "release-sink").touch()
            self.assertEqual(proc.wait(timeout=3), 0, proc.stderr.read())
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_empty_frame_delivers_pipe_eof_without_a_feeder_thread(self):
        import fcntl

        with self.running_child_with_empty_frame() as (proc, _):
            with self.slot.open("ab") as contender:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                (self.home / "release-sink").touch()
                self.assertEqual(proc.wait(timeout=4), 0)
                self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
        starts = self.home / "feeder-starts"
        count = len(starts.read_text().splitlines()) if starts.exists() else 0
        self.assertEqual(count, 0, "an empty input frame started a feeder thread")

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_small_pipe_frame_falls_back_when_writer_is_unavailable(self):
        import fcntl
        import resource

        self.install_lease_probe()
        payload = bytes(range(256)) * 2
        starts = self.home / "feeder-starts"
        defer = self.home / "defer-small-feeder"
        high_writer = self.home / "high-writer-fd"
        for writer in ("ready", "unready", "high-fd"):
            with self.subTest(writer=writer):
                starts.unlink(missing_ok=True)
                defer.unlink(missing_ok=True)
                if writer == "unready":
                    defer.touch()
                elif writer == "high-fd":
                    _, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
                    if hard != resource.RLIM_INFINITY and hard < 1025:
                        self.skipTest("the process cannot allocate a descriptor above the select limit")
                    high_writer.touch()
                with self.start(6000, "exec /bin/cat") as proc:
                    proc.stdin.write(f"{len(payload)}\n".encode() + payload)
                    proc.stdin.flush()
                    (self.home / "release-probe").touch()
                    (self.home / "release-guard").touch()
                    self.assertEqual(proc.wait(timeout=3), 0, proc.stderr.read())
                    self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n" + payload)
                started = starts.read_text().splitlines() if starts.exists() else []
                self.assertEqual(started, [] if writer == "ready" else ["start"])
                if writer == "high-fd":
                    self.assertGreaterEqual(int(high_writer.read_text()), 1024)
                    with self.slot.open("ab") as contender:
                        fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_empty_frame_keeps_lease_and_reaps_child_on_disconnect(self):
        import fcntl

        with self.running_child_with_empty_frame() as (proc, child):
            os.kill(child, 0)
            proc.stdin.close()
            self.assertEqual(proc.wait(timeout=4), 124)
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_active_lease_cancels_when_stdin_readiness_goes_stale(self):
        import fcntl

        (self.home / "drain-active-lease-readiness").touch()
        receipt = self.home / "active-lease-readiness-drained"
        with self.running_child_with_empty_frame(timeout_ms=3000) as (proc, child):
            proc.stdin.write(b"x")
            proc.stdin.flush()
            try:
                status = proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.assertTrue(receipt.exists(), "fixture did not consume the ready byte")
                os.kill(child, 0)
                with self.slot.open("ab") as contender:
                    with self.assertRaises(BlockingIOError):
                        fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                proc.stdin.close()
                self.assertEqual(proc.wait(timeout=3), 124)
                self.fail("Guard retained a live child and slot past its deadline until stdin closed")
            self.assertTrue(receipt.exists(), "fixture did not consume the ready byte")
            self.assertFalse(proc.stdin.closed)
            self.assertEqual(status, 124)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            self.assertEqual(proc.stderr.read(), b"")
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_symlinked_hermes_home_shares_slot_across_launchers(self):
        import fcntl

        target_ssh = self.link_hermes_data()
        with self.running_child_with_empty_frame() as (owner, child):
            original = self.slot.stat()
            self.environment["HOME"] += "///"
            command = f"if kill -0 {child} 2>/dev/null; then exit 91; fi; printf 'slot reused\\n'"
            with self.start(6500, command) as waiting:
                waiting.stdin.write(b"0\n")
                waiting.stdin.flush()
                self.wait_for_busy_poll(waiting)
                self.assertIsNone(owner.poll())
                owner.stdin.close()
                self.assertEqual(owner.wait(timeout=3), 124, owner.stderr.read())
                self.assertEqual(waiting.wait(timeout=4), 0, waiting.stderr.read())
                self.assertEqual(waiting.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\nslot reused\n")

        reused = self.slot.stat()
        self.assertEqual((reused.st_dev, reused.st_ino), (original.st_dev, original.st_ino))
        with self.slot.open("ab") as contender:
            fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.assertEqual(list(target_ssh.iterdir()), [])

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_waiting_launcher_starts_only_after_disconnected_helper_is_reaped(self):
        import fcntl

        with self.running_child_with_empty_frame(ignore_term=True) as (owner, child):
            os.kill(child, 0)
            command = f"if kill -0 {child} 2>/dev/null; then exit 91; fi; printf 'owner reaped\\n'"
            with self.start(6500, command) as waiting:
                waiting.stdin.write(b"0\n")
                waiting.stdin.flush()
                self.wait_for_busy_poll(waiting)
                self.assertIsNone(owner.poll())
                owner.stdin.close()

                self.assertEqual(waiting.wait(timeout=4), 0, waiting.stderr.read())
                self.assertEqual(waiting.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\nowner reaped\n")
                self.assertEqual(owner.wait(timeout=3), 124, owner.stderr.read())
                self.assertEqual(owner.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")

        attempts = (self.home / "lock-attempts").read_text().splitlines()
        self.assertEqual(attempts[0], "0")
        self.assertGreaterEqual(len(attempts), 3)
        self.assertTrue(all(attempt == "75" for attempt in attempts[1:-1]), attempts)
        self.assertEqual(attempts[-1], "0")
        with self.slot.open("ab") as contender:
            fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def wait_for_nonterminal_child_status(self, proc):
        deadline = time.monotonic() + 3
        while not (self.home / "nonterminal-child-status").exists():
            if proc.poll() is not None:
                self.fail("SSH guard exited before the stopped child could resume")
            if time.monotonic() >= deadline:
                self.fail("SSH guard did not check nonterminal child status")
            time.sleep(0.01)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "the Darwin guard needs nonreaping waitid")
    def test_stopped_child_retains_lease_and_can_resume(self):
        import fcntl

        (self.home / "observe-child-status").touch()
        (self.home / "interrupt-child-probe").touch()
        with self.running_child_with_empty_frame(stop_after_eof=True) as (proc, child):
            self.wait_for_nonterminal_child_status(proc)
            with self.slot.open("ab") as contender:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                (self.home / "release-sink").touch()
                os.kill(child, signal.SIGCONT)
                self.assertEqual(proc.wait(timeout=4), 0)
                self.assertFalse((self.home / "interrupt-child-probe").exists())
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "the Darwin guard needs nonreaping waitid")
    def test_stopped_child_is_reaped_on_lease_disconnect(self):
        import fcntl

        (self.home / "observe-child-status").touch()
        with self.running_child_with_empty_frame(stop_after_eof=True) as (proc, child):
            self.wait_for_nonterminal_child_status(proc)
            proc.stdin.close()
            self.assertEqual(proc.wait(timeout=4), 124)
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "the Darwin guard needs nonreaping waitid")
    def test_waitid_cleanup_honors_grace_without_idle_polls(self):
        import fcntl

        (self.home / "measure-waitid-cleanup").touch()
        (self.home / "observe-child-status").touch()
        with self.running_child_with_empty_frame(stop_after_eof=True, ignore_term=True) as (proc, child):
            self.wait_for_nonterminal_child_status(proc)
            started = time.monotonic()
            proc.stdin.close()
            self.assertEqual(proc.wait(timeout=4), 124)
            self.assertGreaterEqual(time.monotonic() - started, .9)
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
        sleeps = self.home / "cleanup-sleeps-ms"
        polls = len(sleeps.read_text().splitlines()) if sleeps.exists() else 0
        self.assertEqual(polls, 0, "waitid cleanup polled through the grace period")
        waits = (self.home / "cleanup-waits-ms").read_text().splitlines()
        self.assertGreaterEqual(max(map(int, waits)), 900)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "the Darwin guard needs nonreaping waitid")
    def test_waitid_cleanup_wakes_for_child_exit(self):
        import fcntl

        (self.home / "measure-waitid-cleanup").touch()
        (self.home / "observe-child-status").touch()
        with self.running_child_with_empty_frame(stop_after_eof=True, ignore_term=True) as (proc, child):
            self.wait_for_nonterminal_child_status(proc)
            proc.stdin.close()
            deadline = time.monotonic() + 2
            while not (self.home / "cleanup-waits-ms").exists():
                if (self.home / "cleanup-sleeps-ms").exists():
                    self.fail("waitid cleanup slept instead of waiting for a signal")
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("waitid cleanup did not enter its grace wait")
                time.sleep(.01)
            (self.home / "interrupt-child-probe").touch()
            (self.home / "release-sink").touch()
            os.kill(child, signal.SIGCONT)
            self.assertEqual(proc.wait(timeout=4), 124)
            self.assertFalse((self.home / "interrupt-child-probe").exists())
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
        results = (self.home / "cleanup-wait-results").read_text().splitlines()
        self.assertIn("ready", results)
        waits = [int(value) for value in (self.home / "cleanup-waits-ms").read_text().splitlines()]
        self.assertIn(10, waits, "interrupted waitid did not get a bounded retry")
        self.assertNotIn("timeout", [result for wait, result in zip(waits, results) if wait > 10])

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with nonreaping waitid")
    def test_waitid_cleanup_reaps_child_when_grace_wait_fails(self):
        import fcntl

        (self.home / "measure-waitid-cleanup").touch()
        (self.home / "fail-cleanup-wait").touch()
        with self.running_child_with_empty_frame(ignore_term=True) as (proc, child):
            proc.stdin.close()
            result = proc.wait(timeout=4)
            self.assertTrue((self.home / "cleanup-wait-failed").exists())
            reaped = (self.home / "child-reaped-before-unlock").exists()
            rescued = (self.home / "fixture-cleaned-child").exists()
            self.assertEqual((result, reaped, rescued), (124, True, False), proc.stderr.read())
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with nonreaping waitid")
    def test_waitid_cleanup_reaps_child_when_status_probe_fails(self):
        self.check_cleanup_after_status_probe_failure()

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with nonreaping waitid")
    def test_waitid_cleanup_escalates_when_group_term_is_denied(self):
        import fcntl

        for name in ("measure-waitid-cleanup", "deny-cleanup-group-term"):
            (self.home / name).touch()
        with self.running_child_with_empty_frame() as (proc, child):
            proc.stdin.close()
            status = proc.wait(timeout=4)
            stderr = proc.stderr.read()
            self.assertTrue((self.home / "cleanup-term-denied").exists())
            reaped = (self.home / "child-reaped-before-unlock").exists()
            rescued = (self.home / "fixture-cleaned-child").exists()
            self.assertEqual((status, reaped, rescued), (124, True, False), stderr)
            self.assertIn(b"modeled group TERM denial", stderr)
            self.assertEqual((self.home / "cleanup-kill-after-term-denial").read_text(), str(child))
            self.assertEqual((self.home / "child-status-before-unlock").read_text(), str(-signal.SIGKILL))
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with nonreaping waitid")
    def test_waitid_cleanup_holds_slot_until_delayed_reap(self):
        (self.home / "delay-cleanup-kill").touch()
        self.check_cleanup_after_status_probe_failure(signal_receipt="cleanup-kill-requested")

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with nonreaping waitid")
    def test_waitid_cleanup_kills_direct_child_after_group_denial(self):
        (self.home / "deny-cleanup-group-kill").touch()
        self.check_cleanup_after_status_probe_failure()
        self.assertTrue((self.home / "cleanup-group-kill-denied").exists())
        child = (self.home / "empty-frame-pid").read_text()
        self.assertEqual((self.home / "cleanup-direct-kill").read_text(), child)
        self.assertEqual((self.home / "child-status-before-unlock").read_text(), str(-signal.SIGKILL))

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with nonreaping waitid")
    def test_waitid_cleanup_kills_stopped_child_after_group_denial(self):
        self.check_stopped_child_group_denial()

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with nonreaping waitid")
    def test_waitid_cleanup_holds_slot_after_double_denial_with_working_watcher(self):
        (self.home / "deny-cleanup-direct-kill").touch()
        self.check_stopped_child_group_denial(deny_direct=True)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "models Linux cleanup with a Darwin child")
    def test_linux_group_denial_tries_direct_kill_and_reaps(self):
        (self.home / "model-linux-group-kill-denial").touch()
        self.check_stopped_child_group_denial()

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "models Linux cleanup with a Darwin child")
    def test_linux_group_denial_retains_slot_when_direct_kill_is_denied(self):
        for name in ("model-linux-group-kill-denial", "deny-cleanup-direct-kill"):
            (self.home / name).touch()
        self.check_stopped_child_group_denial(deny_direct=True)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with nonreaping waitid")
    def test_waitid_cleanup_holds_slot_after_double_denial_with_failed_watcher(self):
        for name in ("deny-cleanup-group-kill", "deny-cleanup-direct-kill"):
            (self.home / name).touch()
        self.check_cleanup_after_status_probe_failure(signal_receipt="cleanup-direct-kill-denied")
        self.assertEqual((self.home / "child-status-before-unlock").read_text(), str(-signal.SIGKILL))

    def check_stopped_child_group_denial(self, *, deny_direct=False):
        import fcntl

        for name in ("measure-waitid-cleanup", "observe-child-status", "deny-cleanup-group-kill"):
            (self.home / name).touch()
        with self.running_child_with_empty_frame(stop_after_eof=True, ignore_term=True) as (proc, child):
            self.wait_for_nonterminal_child_status(proc)
            proc.stdin.close()
            direct_receipt = "cleanup-direct-kill"
            if deny_direct:
                direct_receipt = "cleanup-direct-kill-denied"
                self.check_guard_holds_slot_until_child_exits(proc, child, direct_receipt)
            status = proc.wait(timeout=4)
            stderr = proc.stderr.read()
            self.assertTrue((self.home / "cleanup-group-kill-denied").exists())
            reaped = (self.home / "child-reaped-before-unlock").exists()
            rescued = (self.home / "fixture-cleaned-child").exists()
            self.assertEqual((status, reaped, rescued), (124, True, False), stderr)
            self.assertIn(b"modeled group kill denial", stderr)
            if deny_direct:
                self.assertIn(b"modeled direct kill denial", stderr)
            self.assertEqual((self.home / direct_receipt).read_text(), str(child))
            self.assertEqual((self.home / "child-status-before-unlock").read_text(), str(-signal.SIGKILL))
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def check_guard_holds_slot_until_child_exits(self, proc, child, signal_receipt):
        import fcntl

        try:
            receipt = self.home / signal_receipt
            limit = time.monotonic() + 2
            while not receipt.exists():
                if proc.poll() is not None or time.monotonic() >= limit:
                    self.fail(f"Guard did not reach {signal_receipt}")
                time.sleep(.01)
            try:
                result = proc.wait(timeout=1.5)
            except subprocess.TimeoutExpired:
                pass
            else:
                stderr = proc.stderr.read().decode(errors="replace")
                rescued = (self.home / "fixture-cleaned-child").exists()
                self.fail(f"Guard exited {result} before delayed child termination. "
                          f"Fixture reaped child: {rescued}. {stderr}")
            os.kill(child, 0)
            with self.slot.open("ab") as contender:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
        finally:
            if proc.poll() is None:
                try:
                    os.killpg(child, signal.SIGKILL)
                except ProcessLookupError:
                    pass

    def check_cleanup_after_status_probe_failure(self, *, signal_receipt=None):
        import fcntl

        for name in ("measure-waitid-cleanup", "observe-child-status", "fail-cleanup-status"):
            (self.home / name).touch()
        with self.running_child_with_empty_frame(ignore_term=True) as (proc, child):
            started = time.monotonic()
            proc.stdin.close()
            deadline = started + 2
            while not (self.home / "cleanup-waits-ms").exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("Guard did not enter the TERM grace wait")
                time.sleep(.01)
            os.kill(child, signal.SIGSTOP)
            if signal_receipt:
                self.check_guard_holds_slot_until_child_exits(proc, child, signal_receipt)
            result = proc.wait(timeout=4)
            stderr = proc.stderr.read()
            self.assertTrue((self.home / "cleanup-status-failed").exists())
            reaped = (self.home / "child-reaped-before-unlock").exists()
            rescued = (self.home / "fixture-cleaned-child").exists()
            self.assertEqual((result, reaped, rescued), (124, True, False), stderr)
            self.assertIn(b"modeled cleanup status failure", stderr)
            self.assertGreaterEqual(time.monotonic() - started, .9)
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin kqueue and a nonreaping fixture")
    def test_kqueue_cleanup_reaps_child_when_diagnostic_pipe_closes(self):
        self.check_kqueue_cleanup_with_stderr_pressure("closed")

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin kqueue and a nonreaping fixture")
    def test_kqueue_cleanup_reaps_child_when_diagnostic_pipe_is_full(self):
        self.check_kqueue_cleanup_with_stderr_pressure("full")

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin kqueue and a nonreaping fixture")
    def test_kqueue_cleanup_exits_when_diagnostic_pipe_fills_after_readiness(self):
        self.check_kqueue_cleanup_with_stderr_pressure("race")

    def check_kqueue_cleanup_with_stderr_pressure(self, pressure):
        import fcntl

        for name in ("measure-waitid-cleanup", "hide-waitid", "fail-cleanup-diagnostic"):
            (self.home / name).touch()
        if pressure != "closed":
            (self.home / "fill-cleanup-diagnostic").touch()
        if pressure == "race":
            (self.home / "race-cleanup-diagnostic").touch()
        with self.running_child_with_empty_frame(ignore_term=True) as (proc, child):
            started = time.monotonic()
            proc.stdin.close()
            status = proc.wait(timeout=5)
            self.assertEqual(int((self.home / "watched-child").read_text()), child)
            self.assertTrue((self.home / "cleanup-kqueue-read-failed").exists())
            reaped = (self.home / "child-reaped-before-unlock").exists()
            rescued = (self.home / "fixture-cleaned-child").exists()
            self.assertEqual((status, reaped, rescued), (124, True, False))
            if pressure != "closed":
                self.assertTrue((self.home / "guard-stderr-full").exists())
                if pressure == "race":
                    self.assertTrue((self.home / "guard-stderr-write-attempted").exists())
                self.assertFalse((self.home / "fixture-unblocked-stderr").exists(),
                                 "cleanup blocked until the fixture closed the full pipe")
            else:
                self.assertTrue((self.home / "watcher-stderr-epipe").exists())
            self.assertGreaterEqual(time.monotonic() - started, .9)
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "requires Darwin with nonreaping waitid")
    def test_active_wait_error_reaps_child_with_full_stderr(self):
        import fcntl

        for name in ("measure-waitid-cleanup", "fail-active-wait", "fill-cleanup-diagnostic"):
            (self.home / name).touch()
        with self.running_child_with_empty_frame(ignore_term=True) as (proc, child):
            proc.stdin.close()
            status = proc.wait(timeout=5)
            self.assertTrue((self.home / "active-wait-failed").exists())
            self.assertTrue((self.home / "guard-stderr-full").exists())
            reaped = (self.home / "child-reaped-before-unlock").exists()
            rescued = (self.home / "fixture-cleaned-child").exists()
            unblocked = (self.home / "fixture-unblocked-stderr").exists()
            self.assertEqual((status, reaped, rescued, unblocked), (125, True, False, False))
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_disconnect_stops_same_group_descendant_holding_stdout(self):
        import fcntl
        import select

        self.install_lease_probe()
        fixture = """import os, signal, stat, time
from pathlib import Path

assert stat.S_ISFIFO(os.fstat(1).st_mode)
signal.signal(signal.SIGTERM, signal.SIG_IGN)
leader = os.getpid()
assert os.getpgrp() == leader
if os.fork() == 0:
    assert os.getpgrp() == leader
    receipt = Path('descendant-ready.tmp')
    receipt.write_text(f'{leader} {os.getpid()}')
    receipt.replace('descendant-ready')
time.sleep(9)
Path('group-fallback').touch()
"""
        command = f"exec {shlex.quote(sys.executable)} -I -S -c {shlex.quote(fixture)}"
        receipt = self.home / "descendant-ready"
        with self.start(10000, command) as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            deadline = time.monotonic() + 3
            while not receipt.exists():
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("The same-group descendant did not report readiness")
                time.sleep(.01)
            leader, descendant = map(int, receipt.read_text().split())
            self.assertEqual(os.getpgid(descendant), leader)
            self.assertTrue(select.select([proc.stdout], [], [], 2)[0])
            self.assertEqual(proc.stdout.readline(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            proc.stdin.close()
            deadline = time.monotonic() + 4
            self.assertEqual(proc.wait(timeout=4), 124)
            self.assertTrue(select.select([proc.stdout], [], [], max(0, deadline - time.monotonic()))[0],
                            "The descendant left stdout open after disconnect")
            self.assertEqual(proc.stdout.read(1), b"")

        with self.assertRaises(ProcessLookupError):
            os.kill(leader, 0)
        while True:
            try:
                os.kill(descendant, 0)
            except ProcessLookupError:
                break
            if time.monotonic() >= deadline:
                self.fail("The descendant still exists after disconnect")
            time.sleep(.01)
        self.assertFalse((self.home / "group-fallback").exists())
        with self.slot.open("ab") as contender:
            fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "the Darwin guard needs nonreaping waitid")
    def test_terminal_leader_stays_unreaped_until_group_cleanup(self):
        self.install_lease_probe()
        (self.home / "observe-child-status").touch()
        (self.home / "verify-exited-anchor").touch()
        command = "sleep 4 & printf 'leader finished\n'"
        with self.start(6000, command) as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            self.assertEqual(proc.wait(timeout=3), 0)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\nleader finished\n")
        self.assertTrue((self.home / "unreaped-group-leader").exists())

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_missing_waitid_preserves_exit_status(self):
        self.install_lease_probe()
        (self.home / "hide-waitid").touch()
        with self.start(6000, "exit 7") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            self.assertEqual(proc.wait(timeout=3), 7)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")

    def check_stopped_child_without_waitid(self, *, disconnect):
        import fcntl

        (self.home / "hide-waitid").touch()
        (self.home / "observe-child-signal").touch()
        with self.running_child_with_empty_frame(stop_after_eof=True) as (proc, child):
            self.wait_for_nonterminal_child_status(proc)
            with self.assertRaises(subprocess.TimeoutExpired):
                proc.wait(timeout=.25)
            with self.slot.open("ab") as contender:
                with self.assertRaises(BlockingIOError):
                    fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                if disconnect:
                    proc.stdin.close()
                    self.assertEqual(proc.wait(timeout=4), 124)
                else:
                    (self.home / "release-sink").touch()
                    os.kill(child, signal.SIGCONT)
                    self.assertEqual(proc.wait(timeout=4), 0)
                with self.assertRaises(ProcessLookupError):
                    os.kill(child, 0)
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin child watcher")
    def test_stopped_child_without_waitid_keeps_lease_until_resume(self):
        self.check_stopped_child_without_waitid(disconnect=False)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin child watcher")
    def test_stopped_child_without_waitid_is_reaped_on_disconnect(self):
        self.check_stopped_child_without_waitid(disconnect=True)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin child watcher")
    def test_stopped_child_cleanup_waits_on_watcher_instead_of_polling(self):
        import fcntl

        (self.home / "hide-waitid").touch()
        (self.home / "observe-child-signal").touch()
        (self.home / "measure-child-watch-reads").touch()
        with self.running_child_with_empty_frame(stop_after_eof=True, ignore_term=True) as (proc, child):
            self.wait_for_nonterminal_child_status(proc)
            started = time.monotonic()
            proc.stdin.close()
            self.assertEqual(proc.wait(timeout=4), 124)
            self.assertGreaterEqual(time.monotonic() - started, .9)
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
        reads = (self.home / "child-watch-reads").read_text().splitlines()
        self.assertLessEqual(len(reads), 6)
        waits = (self.home / "child-watch-wait-seconds").read_text().splitlines()
        self.assertTrue(waits)
        for wait in waits:
            self.assertGreater(float(wait), 0)
            self.assertLessEqual(float(wait), 1)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin child watcher")
    def test_child_watch_read_failure_without_waitid_reaps_child(self):
        import fcntl

        self.install_lease_probe()
        (self.home / "hide-waitid").touch()
        (self.home / "fail-child-watch-read").touch()
        with self.start(6000, "exec /bin/sleep 10") as proc:
            proc.stdin.write(b"8192\n" + b"x" * 8192)
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            self.assertEqual(proc.wait(timeout=4), 125)
            self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
            self.assertIn(b"modeled child watcher read failure", proc.stderr.read())
            self.assertFalse((self.home / "feeder-starts").exists(), "started a feeder without a working watcher")
            child = int((self.home / "watched-child").read_text())
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "requires the Darwin child watcher")
    def test_active_guard_waits_without_idle_lease_polling(self):
        (self.home / "hide-waitid").touch()
        (self.home / "observe-child-signal").touch()
        (self.home / "measure-child-watch-reads").touch()
        waits = self.home / "idle-lease-waits"
        reads = self.home / "child-watch-reads"
        with self.running_child_with_empty_frame(stop_after_eof=True) as (proc, child):
            self.wait_for_nonterminal_child_status(proc)
            with self.assertRaises(subprocess.TimeoutExpired):
                proc.wait(timeout=.45)
            self.assertEqual(len(waits.read_text().splitlines()) if waits.exists() else 0, 0)
            self.assertEqual(len(reads.read_text().splitlines()), 1)
            (self.home / "release-sink").touch()
            os.kill(child, signal.SIGCONT)
            self.assertEqual(proc.wait(timeout=4), 0)
            self.assertEqual(len(reads.read_text().splitlines()), 2)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_stop_signal_wakes_guard_and_reaps_child(self):
        import fcntl

        with self.running_child_with_empty_frame() as (proc, child):
            proc.send_signal(signal.SIGTERM)
            self.assertEqual(proc.wait(timeout=3), 124)
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)
            with self.slot.open("ab") as contender:
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_active_guard_honors_deadline_without_input_or_signals(self):
        with self.running_child_with_empty_frame(timeout_ms=1900) as (proc, child):
            with self.assertRaises(subprocess.TimeoutExpired):
                proc.wait(timeout=.2)
            self.assertEqual(proc.wait(timeout=3), 124)
            with self.assertRaises(ProcessLookupError):
                os.kill(child, 0)

    @unittest.skipUnless(sys.platform == "darwin" and hasattr(os, "waitid"),
                         "the Darwin guard needs nonreaping waitid")
    def test_interrupted_terminal_waitid_retries_without_another_signal(self):
        self.install_lease_probe()
        (self.home / "observe-child-status").touch()
        interrupt = self.home / "interrupt-child-probe"
        interrupt.touch()
        with self.start(6000, "exit 7") as proc:
            proc.stdin.write(b"0\n")
            proc.stdin.flush()
            (self.home / "release-probe").touch()
            (self.home / "release-guard").touch()
            self.assertEqual(proc.wait(timeout=3), 7)
            self.assertFalse(interrupt.exists())

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_large_binary_frame_reaches_eof_and_releases_its_buffer(self):
        self.check_guard_releases_buffer(close_early=False)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_closed_child_stdin_releases_frame_while_child_is_alive(self):
        self.check_guard_releases_buffer(close_early=True)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_stalled_child_stdin_releases_delivered_blocks(self):
        self.check_guard_releases_buffer(close_early=False, pause_after=11 * 1024 * 1024)

    @unittest.skipUnless(sys.platform == "darwin", "the guard memory observer is modeled on macOS")
    def test_cancelled_stalled_feeder_releases_pending_blocks_before_term(self):
        self.check_guard_releases_buffer(close_early=False, pause_after=65536, cancel_after_stall=True)

    def check_guard_releases_buffer(self, close_early, *, pause_after=0, cancel_after_stall=False):
        import fcntl

        probe = self.home / "measure-guard.py"
        probe.write_text(r"""import os
import select
import signal
import subprocess
import sys
import threading
import time
import tracemalloc
from pathlib import Path

spawn = subprocess.Popen

def observe_launch(command, *args, **kwargs):
    if command == ['/usr/bin/vm_stat']:
        command = ['/usr/bin/printf',
            'Mach Virtual Memory Statistics: (page size of 16384 bytes)\n'
            'Pages free: 32768.\nPages inactive: 0.\n']
    return spawn(command, *args, **kwargs)

guard_waiting = threading.Event()
start_thread = threading.Thread.start
run_thread = threading.Thread.run
wait_for_io = select.select
read_input = os.read
kill_group = os.killpg
sample = Path('guard-live')
stalled_sample = Path('guard-stalled')
measure_stall = Path('measure-stalled-feed').exists()
feeder_started = False
scope = {'__name__': '__main__'}

def mark_feeder_start(thread):
    global feeder_started
    feeder_started = True
    return start_thread(thread)

def observe_feeder(thread):
    run_thread(thread)
    # Thread.run has dropped its arguments. Sample once the guard is waiting.
    if guard_waiting.wait(4):
        pending = sample.with_suffix('.tmp')
        pending.write_text(f"{tracemalloc.get_traced_memory()[0]}\n{scope['proc'].stdin.closed}\n")
        pending.replace(sample)

def observe_live_guard(*args):
    if feeder_started:
        guard_waiting.set()
        if measure_stall and not stalled_sample.exists():
            limit = time.monotonic() + 4
            writer = scope['proc'].stdin
            while time.monotonic() < limit:
                if (Path('sink-paused').exists() and not writer.closed
                        and not wait_for_io([], [writer], [], 0)[1]):
                    pending = stalled_sample.with_suffix('.tmp')
                    pending.write_text(str(tracemalloc.get_traced_memory()[0]))
                    pending.replace(stalled_sample)
                    break
                time.sleep(.01)
            else:
                raise SystemExit('fixture did not observe a stalled writer')
    return wait_for_io(*args)

def read_fragmented_input(fd, size):
    return read_input(fd, min(size, 4096) if fd == 0 else size)

def observe_cleanup_memory(pid, sig):
    if sig == signal.SIGTERM:
        Path('stalled-feeder-at-term').write_text(str(tracemalloc.get_traced_memory()[0]))
    return kill_group(pid, sig)

assert sys.argv[1:4] == ['-I', '-S', '-c']
source = compile(sys.argv[4], '<packaged-ssh-guard>', 'exec')
sys.argv = ['-c', *sys.argv[5:]]
subprocess.Popen = observe_launch
threading.Thread.start = mark_feeder_start
threading.Thread.run = observe_feeder
select.select = observe_live_guard
os.read = read_fragmented_input
if Path('sample-stalled-feeder-cleanup').exists():
    os.killpg = observe_cleanup_memory
tracemalloc.start()
try:
    exec(source, scope)
finally:
    Path('guard-peak').write_text(str(tracemalloc.get_traced_memory()[1]))
""", encoding="utf-8")
        self.python.write_text(
            f'#!/bin/sh\nexec {shlex.quote(sys.executable)} -I -S {shlex.quote(str(probe))} "$@"\n',
            encoding="utf-8",
        )
        if pause_after:
            (self.home / "measure-stalled-feed").touch()
        if cancel_after_stall:
            (self.home / "sample-stalled-feeder-cleanup").touch()
        read_frame = f"""digest = hashlib.sha256()
left = {pause_after}
while left:
    chunk = sys.stdin.buffer.read(min(65536, left))
    if not chunk:
        raise SystemExit('incomplete prefix before pause')
    digest.update(chunk)
    left -= len(chunk)
if {pause_after}:
    if {cancel_after_stall}:
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
    Path('sink-paused').write_text(str(os.getpid()))
    wait_for('resume-sink-input')
for chunk in iter(lambda: sys.stdin.buffer.read(65536), b''):
    digest.update(chunk)
print(digest.hexdigest(), flush=True)
"""
        sink = f"""import hashlib, os, signal, sys, time
from pathlib import Path

def wait_for(name):
    deadline = time.monotonic() + 5
    while not Path(name).exists():
        if time.monotonic() >= deadline:
            raise SystemExit('fixture did not signal ' + name)
        time.sleep(.01)

{"os.close(0)" if close_early else read_frame}
Path('sink-finished-input').touch()
wait_for('release-sink')
"""
        command = f"exec {shlex.quote(sys.executable)} -I -S -c {shlex.quote(sink)}"
        block = bytearray(bytes(range(256)) * 256)
        blocks = 192
        size = len(block) * blocks
        expected = hashlib.sha256()
        original_slot = self.slot.stat()
        with self.start(12000, command) as proc:
            proc.stdin.write(f"{size}\n".encode())
            for index in range(blocks):
                block[0] = index
                proc.stdin.write(block)
                expected.update(block)
            proc.stdin.flush()
            deadline = time.monotonic() + 5
            if pause_after:
                stalled_sample = self.home / "guard-stalled"
                while not stalled_sample.exists():
                    if proc.poll() is not None or time.monotonic() >= deadline:
                        self.fail("Guard did not sample the stalled child stdin")
                    time.sleep(.01)
                stalled = int(stalled_sample.read_text())
                if cancel_after_stall:
                    child = int((self.home / "sink-paused").read_text())
                    proc.stdin.close()
                    self.assertEqual(proc.wait(timeout=4), 124)
                    self.assertEqual(proc.stdout.read(), b"\x1eHERMES-SSH-ADMITTED-v1\n")
                    self.assertEqual(proc.stderr.read(), b"")
                    with self.assertRaises(ProcessLookupError):
                        os.kill(child, 0)
                    with self.slot.open("ab") as contender:
                        fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    cleanup = int((self.home / "stalled-feeder-at-term").read_text())
                    if os.environ.get("LEGION_REPORT_GUARD_PEAK") == "1":
                        print(f"Stalled feeder traced bytes before cancellation: {stalled}, at TERM: {cleanup}",
                              flush=True)
                    self.assertGreater(stalled, size - 512 * 1024)
                    self.assertLess(cleanup, 512 * 1024, "cancelled feeder retained pending blocks at TERM")
                    return
                (self.home / "resume-sink-input").touch()
                deadline = time.monotonic() + 5
            live_sample = self.home / "guard-live"
            while not ((self.home / "sink-finished-input").exists() and live_sample.exists()):
                if proc.poll() is not None or time.monotonic() >= deadline:
                    self.fail("Feeder did not finish with the guard still alive")
                time.sleep(0.01)
            retained, stdin_closed = live_sample.read_text().splitlines()
            retained = int(retained)
            with self.slot.open("ab") as contender:
                try:
                    with self.assertRaises(BlockingIOError):
                        fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
                finally:
                    (self.home / "release-sink").touch()
                self.assertEqual(proc.wait(timeout=5), 0, proc.stderr.read())
                fcntl.flock(contender, fcntl.LOCK_EX | fcntl.LOCK_NB)
            output = b"\x1eHERMES-SSH-ADMITTED-v1\n"
            if not close_early:
                output += expected.hexdigest().encode() + b"\n"
            self.assertEqual(proc.stdout.read(), output)
        self.assertEqual(stdin_closed, "True", "guard kept the child stdin writer open after feeding")
        slot = self.slot.stat()
        self.assertEqual((slot.st_dev, slot.st_ino), (original_slot.st_dev, original_slot.st_ino))
        peak = int((self.home / "guard-peak").read_text())
        if os.environ.get("LEGION_REPORT_GUARD_PEAK") == "1":
            print(f"Guard traced peak: {peak} bytes for {size} bytes of input", flush=True)
            mode = "broken pipe" if close_early else "delivery and EOF"
            print(f"Guard retained after {mode}: {retained} bytes", flush=True)
            if pause_after:
                print(f"Guard retained at stall after reading {pause_after} bytes: {stalled} bytes", flush=True)
        self.assertLess(retained, size // 2, f"live guard retained {retained} bytes after feeder completion")
        if pause_after:
            self.assertLess(stalled, size - pause_after + 512 * 1024,
                            "stalled feeder retained blocks already delivered")
        else:
            self.assertLess(peak, size + 256 * 1024, f"guard heap peaked at {peak} bytes")

    def test_sender_quotes_fixed_guard_once_on_first_accepted_command(self):
        self.run_node("""
import assert from 'node:assert/strict'

const replaceAll = String.prototype.replaceAll
let guardQuotes = 0
String.prototype.replaceAll = function (...args) {
  if (args[0] === "'" && this.includes('slot, budget_ms, command = sys.argv[1:]')) guardQuotes++
  return replaceAll.apply(this, args)
}
try {
  const { leasedSshExec: build } = await import(pathToFileURL(process.argv[1]).href + '?first-use')
  assert.equal(guardQuotes, 0, 'module loading quoted the guard')
  const limit = 32 * 1024 * 1024
  const input = Buffer.alloc(limit + 1)
  assert.throws(() => build('exit 7', input, 4000), /SSH helper input is too large/)
  assert.equal(guardQuotes, 0, 'a refused payload quoted the guard')
  const exact = build('exit 7', input.subarray(0, limit), 4000)
  assert.equal(exact.stdinData.length, limit + String(limit).length + 1)
  for (let index = 1; index < 128; index++) {
    build("printf '%s' 'round " + index + "'", 'input', 4000 + index)
  }
  assert.equal(guardQuotes, 1, 'accepted commands re-quoted the fixed guard')
} finally {
  String.prototype.replaceAll = replaceAll
}
""")

    def test_binary_sender_allocates_one_frame_and_preserves_snapshot(self):
        for kind in ("Buffer", "Uint8Array"):
            with self.subTest(kind=kind):
                self.run_node(r"""
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { runInNewContext } from 'node:vm'

const kind = process.argv[2]
const size = 12 * 1024 * 1024
const input = kind === 'Buffer'
  ? Buffer.alloc(size + 2, Buffer.from([0, 255, 128, 23])).subarray(1, -1)
  : runInNewContext('new Uint8Array(size + 2).fill(23).subarray(1, -1)', { size })
input[0] = 255
input[size - 1] = 128
const hash = buffer => createHash('sha256').update(buffer).digest('hex')
const expected = hash(input)
await settle()
const before = process.memoryUsage().arrayBuffers
const frame = leasedSshExec('exit 99', input, 10000).stdinData
const allocated = process.memoryUsage().arrayBuffers - before
input.fill(42)
assert.notEqual(frame.buffer, input.buffer, 'outbound frame does not alias the caller input')
const header = Buffer.from(size + '\n')
assert.equal(frame.length, header.length + size)
assert.deepEqual(frame.subarray(0, header.length), header)
assert.equal(hash(frame.subarray(header.length)), expected)
console.error(kind + ' sender ArrayBuffer bytes above caller input: ' + allocated)
assert.ok(frame.buffer.byteLength >= frame.length, 'outbound frame has its own allocation')
assert.ok(allocated < frame.length + 512 * 1024, 'sender cloned the input before framing')
""", kind)

    def test_text_sender_allocates_one_utf8_frame(self):
        self.run_node(r"""
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'

const input = 'é🙂'.repeat(2 * 1024 * 1024)
const size = Buffer.byteLength(input)
const hash = value => createHash('sha256').update(value).digest('hex')
const expected = hash(input)
await settle()
const before = process.memoryUsage().arrayBuffers
const frame = leasedSshExec('exit 99', input, 10000).stdinData
const allocated = process.memoryUsage().arrayBuffers - before
const header = size + '\n'
assert.equal(frame.length, header.length + size)
assert.equal(frame.toString('ascii', 0, header.length), header)
assert.equal(hash(frame.subarray(header.length)), expected)
console.error('Text sender ArrayBuffer bytes above caller input: ' + allocated)
assert.ok(frame.buffer.byteLength >= frame.length, 'outbound frame has its own allocation')
assert.ok(allocated < frame.length + 512 * 1024, 'sender allocated a temporary UTF-8 payload')
""")

    def test_oversized_text_is_rejected_before_utf8_allocation(self):
        self.run_node(r"""
import assert from 'node:assert/strict'

const limit = 32 * 1024 * 1024
const boundary = 'é'.repeat(limit / 2)
const oversized = boundary + 'x'
const header = limit + '\n'
const frame = leasedSshExec('exit 99', boundary, 10000).stdinData
assert.equal(frame.length, header.length + limit)
assert.equal(frame.toString('ascii', 0, header.length), header)
assert.equal(frame.toString('utf8', frame.length - 2), 'é')

const methods = ['from', 'alloc', 'allocUnsafe', 'allocUnsafeSlow', 'concat']
const originals = methods.map(name => [name, Buffer[name]])
const calls = []
for (const [name, original] of originals) {
  Buffer[name] = function (...args) {
    calls.push(name)
    return original.apply(Buffer, args)
  }
}
try {
  assert.throws(() => leasedSshExec('exit 99', oversized, 10000), /input is too large/)
} finally {
  for (const [name, original] of originals) Buffer[name] = original
}
assert.deepEqual(calls, [], 'sender allocated a Buffer before rejecting oversized text')
""")

    def test_oversized_binary_is_rejected_before_copy(self):
        for kind in ("Buffer", "Uint8Array"):
            with self.subTest(kind=kind):
                self.run_node("""
import assert from 'node:assert/strict'

const limit = 32 * 1024 * 1024
const input = process.argv[2] === 'Buffer' ? Buffer.alloc(limit + 1) : new Uint8Array(limit + 1)
const header = limit + '\\n'
const atLimit = leasedSshExec('exit 99', input.subarray(0, limit), 10000).stdinData
assert.equal(atLimit.length, header.length + limit)
assert.equal(atLimit.toString('ascii', 0, header.length), header)
const from = Buffer.from
const alloc = Buffer.alloc
let copies = 0
let frames = 0
Buffer.from = function (value, ...args) {
  if (value === input) copies++
  return from.call(Buffer, value, ...args)
}
Buffer.alloc = function (...args) {
  frames++
  return alloc.call(Buffer, ...args)
}
try {
  assert.throws(() => leasedSshExec('exit 99', input, 10000), /input is too large/)
} finally {
  Buffer.from = from
  Buffer.alloc = alloc
}
assert.equal(copies, 0)
assert.equal(frames, 0)
""", kind)

    def test_sender_preserves_empty_string_and_unicode_framing(self):
        self.run_node(r"""
import assert from 'node:assert/strict'

for (const input of [undefined, '', Buffer.alloc(0), 'ไทย\0é🙂e\u0301', '\uD800', '\uDC00',
                     new Uint8Array([0, 255]), [0, 255], new Uint16Array([256, 511])]) {
  const body = Buffer.from(input ?? '')
  const frame = leasedSshExec('exit 99', input, 10000).stdinData
  assert.deepEqual(frame, Buffer.concat([Buffer.from(body.length + '\n'), body]))
}
""")
