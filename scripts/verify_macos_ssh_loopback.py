#!/usr/bin/env python3
"""Exercise the packaged SSH helper through a private macOS loopback mux."""
import argparse
from contextlib import ExitStack, suppress
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import select
import shlex
import shutil
import signal
import socket
import stat
import subprocess
import sys
import tempfile
import time


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches/stable-full/0001-stable-full.patch"
HELPER = "apps/desktop/electron/ssh-exec-lifetime.ts"
TRANSPORT = "apps/desktop/electron/ssh-transport.ts"
SSHD = "/usr/sbin/sshd"
SSH = "/usr/bin/ssh"
SANDBOX = "/usr/bin/sandbox-exec"
ADMITTED = b"\x1eHERMES-SSH-ADMITTED-v1\n"
MEMORY_PENDING = b"\x1eHERMES-SSH-MEMORY-PENDING-v1\n"
MEMORY_WAIT = b"\x1eHERMES-SSH-MEMORY-WAIT-v1\n"
COMPLETION_INPUT = b"x" * (512 * 1024)

TRANSPORT_DRIVER = r"""
import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { getEventListeners } from 'node:events'
import { appendFileSync, existsSync, writeFileSync } from 'node:fs'
import { setImmediate as nextTurn, setTimeout as sleep } from 'node:timers/promises'
import {
  cancelledSshOperation, closeSshTransport, markSshTransportHealthy, openSshTransport,
  queueSshExec, recordSshFailure, sshTransportRetryAfterMs, waitForSshTransport
} from './ssh-transport.mts'

const [scenario, binary, ...args] = process.argv.slice(2)
const key = '127.0.0.1'
const children = new Set()
const events = []
const startGate = 'IFS= read -r permit <&3 && [ "$permit" = go ] || exit 86; exec 3<&-; exec "$@"'

function dial(name, signal) {
  return new Promise((resolve, reject) => {
    const child = spawn('/bin/sh', ['-c', startGate, 'fixture-ssh', binary, ...args, name], {
      stdio: ['pipe', 'pipe', 'pipe', 'pipe'], timeout: 5000, killSignal: 'SIGKILL'
    })
    events.push('start:' + name)
    children.add(child)
    let stdout = ''
    let stderr = ''
    child.stdout.on('data', chunk => { stdout += chunk })
    child.stderr.on('data', chunk => { stderr += chunk })
    child.stdin.on('error', error => {
      if (error.code !== 'EPIPE') reject(error)
    })
    child.stdio[3].on('error', error => {
      if (error.code !== 'EPIPE' && error.code !== 'ECONNRESET') reject(error)
    })
    child.on('error', reject)
    const abort = () => child.kill('SIGKILL')
    signal?.addEventListener('abort', abort, { once: true })
    child.on('close', code => {
      signal?.removeEventListener('abort', abort)
      children.delete(child)
      events.push('close:' + name)
      if (signal?.aborted) reject(cancelledSshOperation())
      else if (code === 0) resolve(stdout)
      else reject(Object.assign(new Error(stderr.trim()), { code }))
    })
    if (signal?.aborted) {
      child.stdio[3].end()
      abort()
    } else if (child.pid !== undefined) {
      // The shell exits on gate EOF if the driver dies before recording the PID.
      try {
        appendFileSync(`driver-${scenario}-clients`, `${child.pid}\n`)
        child.stdio[3].end('go\n')
        child.stdin.write('0\n')
      } catch (error) {
        child.stdio[3].end()
        abort()
        reject(error)
      }
    }
  })
}

async function waitForFixtureStage(path, timeoutMs) {
  const deadline = performance.now() + timeoutMs
  while (!existsSync(path)) {
    assert.ok(performance.now() < deadline, 'the fixture did not reach ' + path)
    await sleep(10)
  }
}

async function checkRecovery() {
  let output
  const connect = name => () => openSshTransport(key, async () => { output = await dial(name) })
  const open = connect('fresh')
  const waitOutCooldown = () => sleep(sshTransportRetryAfterMs(key) + 15)
  async function checkBlockedRetries(reopen, maximumMs, completedDials) {
    const early = await Promise.allSettled(Array.from({ length: 4 }, reopen))
    for (const result of early) {
      assert.equal(result.status, 'rejected')
      assert.equal(result.reason.kind, 'reconnect-backoff')
      assert.ok(result.reason.retryAfterMs > 0 && result.reason.retryAfterMs <= maximumMs)
    }
    assert.equal(events.length, 2 * completedDials)
    return early.length
  }

  await assert.rejects(open(), { code: 255 })

  const cancelled = new AbortController()
  cancelled.abort()
  await assert.rejects(waitForSshTransport(open(), cancelled.signal), { kind: 'superseded' })
  await nextTurn()

  const blocked = [await checkBlockedRetries(open, 1000, 1)]
  await sleep(150)
  const before = sshTransportRetryAfterMs(key)
  assert.ok(before > 0 && before < 1000, 'the original cooldown was inactive before the duplicate report')
  recordSshFailure(key)
  writeFileSync('duplicate-failure-reported', JSON.stringify({ before, after: sshTransportRetryAfterMs(key) }))
  await waitOutCooldown()

  const failureFlights = Array.from({ length: 4 }, open)
  assert.equal(new Set(failureFlights).size, 1, 'failure callers did not share the flight')
  const failureSignals = failureFlights.map(() => new AbortController())
  const failureOutcomes = Promise.allSettled(failureFlights.map((flight, index) =>
    waitForSshTransport(flight, failureSignals[index].signal)
  ))
  const failureListeners = () => failureSignals.map(({ signal }) => getEventListeners(signal, 'abort').length)
  await waitForFixtureStage('shared-failure-accepted', 1500)
  assert.deepEqual(failureListeners(), [1, 1, 1, 1], 'four callers did not subscribe to the held handshake')
  assert.deepEqual(events.slice(2), ['start:fresh'])
  assert.equal(children.size, 1)
  const [failingChild] = children
  failureSignals[0].abort()
  await nextTurn()
  assert.deepEqual(failureListeners(), [0, 1, 1, 1], 'detachment changed the surviving subscriptions')
  assert.deepEqual([...children], [failingChild], 'detachment replaced the failing SSH client')
  assert.ok(!failingChild.killed && failingChild.exitCode === null && failingChild.signalCode === null,
    'detachment stopped the failing SSH client')
  writeFileSync('shared-failure-detached', '')

  const [detachedFailure, ...sharedFailures] = await failureOutcomes
  assert.equal(detachedFailure.status, 'rejected')
  assert.equal(detachedFailure.reason.kind, 'superseded')
  for (const failure of sharedFailures) {
    assert.equal(failure.status, 'rejected')
    assert.equal(failure.reason.code, 255, 'a survivor did not receive the OpenSSH exit status')
  }
  assert.equal(children.size, 0, 'the failed shared client did not exit')
  assert.deepEqual(failureListeners(), [0, 0, 0, 0], 'the failed handshake retained subscribers')
  assert.ok(sharedFailures.every(failure => failure.reason === sharedFailures[0].reason),
    'waiting subscribers did not receive one original handshake failure')
  blocked.push(await checkBlockedRetries(open, 2000, 2))
  await waitOutCooldown()
  const retry = Array.from({ length: 4 }, open)
  assert.equal(new Set(retry).size, 1, 'retry callers did not share the flight')
  const leaving = new AbortController()
  const detached = assert.rejects(waitForSshTransport(retry[0], leaving.signal), { kind: 'superseded' })
  const survivors = Promise.all(retry.slice(1).map(flight =>
    waitForSshTransport(flight, new AbortController().signal).then(() => output)
  ))
  void detached.catch(() => undefined)
  void survivors.catch(() => undefined)

  await waitForFixtureStage('replacement-accepted', 1500)
  assert.deepEqual(events, ['start:fresh', 'close:fresh', 'start:fresh', 'close:fresh', 'start:fresh'])
  assert.equal(children.size, 1)
  const [replacement] = children
  leaving.abort()
  await detached
  assert.deepEqual([...children], [replacement], 'detaching a subscriber replaced the SSH process')
  assert.ok(!replacement.killed && replacement.exitCode === null && replacement.signalCode === null,
    'detaching a subscriber stopped the shared SSH process')
  writeFileSync('replacement-subscriber-detached', '')

  const outputs = await survivors
  assert.deepEqual(events, ['start:fresh', 'close:fresh', 'start:fresh', 'close:fresh', 'start:fresh', 'close:fresh'])
  assert.equal(children.size, 0, 'the replacement child did not close after recovery')
  assert.deepEqual(outputs, Array(3).fill('\x1eHERMES-SSH-ADMITTED-v1\nreplacement acquired slot\n'))
  markSshTransportHealthy(key)

  const reset = connect('reset')
  await assert.rejects(reset(), { code: 255 })
  // Give the stale four-second control time to reach the TCP listener.
  blocked.push(await checkBlockedRetries(reset, 4000, 4))
  await waitOutCooldown()
  await reset()
  assert.deepEqual(events.slice(6), ['start:reset', 'close:reset', 'start:reset', 'close:reset'])
  assert.equal(children.size, 0, 'a reset verification child survived')
  return {
    outputs, resetOutput: output, dials: events.length / 2, blocked,
    failedShared: sharedFailures.length, detached: 1, shared: retry.length
  }
}

async function checkHostQueue() {
  const live = new AbortController()
  const firstWaiter = new AbortController()
  const bulk = new AbortController()
  const phases = []
  const enqueue = (name, signal, report) => queueSshExec(key, signal, () => dial(name), report)
  const abortListeners = signal => getEventListeners(signal, 'abort').length
  const holder = enqueue('queue-hold', live.signal)
  const waitForWorker = async () => {
    const deadline = performance.now() + 3000
    while (!existsSync('queue-worker')) {
      assert.ok(performance.now() < deadline, 'the queue holder did not start')
      await sleep(10)
    }
  }
  await Promise.race([waitForWorker(), holder.then(() => assert.fail('holder exited before release'))])

  let waiting = 0
  const enqueueWaiter = signal => enqueue('queue-canceled', signal, phase => {
    assert.equal(phase, 'queued')
    waiting++
  })
  const one = Promise.allSettled([enqueueWaiter(firstWaiter.signal)])
  const others = Promise.allSettled(Array.from({ length: 255 }, () => enqueueWaiter(bulk.signal)))
  assert.equal(waiting, 256)
  assert.equal(abortListeners(firstWaiter.signal), 1)
  assert.equal(abortListeners(bulk.signal), 1, 'shared waiters attached more than one abort listener')

  let overflowSignal
  const overflow = openSshTransport(key, async signal => {
    overflowSignal = signal
    await enqueue('queue-canceled', signal, () => {
      throw new Error('the capacity overflow request was queued')
    })
  })
  await assert.rejects(overflow, { kind: 'queue-full' })
  const cooldown = sshTransportRetryAfterMs(key)
  assert.equal(cooldown, 0, 'host queue saturation started a reconnect cooldown')
  assert.equal(abortListeners(overflowSignal), 0)
  assert.deepEqual(events, ['start:queue-hold'])

  firstWaiter.abort()
  const [first] = await one
  assert.equal(first.status, 'rejected')
  assert.equal(first.reason.kind, 'superseded')
  assert.equal(abortListeners(firstWaiter.signal), 0)

  const queued = Promise.withResolvers()
  let retrySignal
  let retryOutput
  const survivor = openSshTransport(key, async signal => {
    retrySignal = signal
    retryOutput = await enqueue('queue-next', signal, phase => {
      phases.push(phase)
      if (phase === 'queued') queued.resolve()
    })
  })
  const finished = Promise.all([holder, survivor.then(() => retryOutput)])
  void finished.catch(() => undefined)
  await Promise.race([queued.promise, finished.then(() => assert.fail('retry finished before it queued'))])
  assert.deepEqual(phases, ['queued'])
  assert.equal(abortListeners(retrySignal), 1)
  bulk.abort()
  const canceled = await others
  for (const result of canceled) {
    assert.equal(result.status, 'rejected')
    assert.equal(result.reason.kind, 'superseded')
  }
  assert.equal(abortListeners(bulk.signal), 0)
  assert.deepEqual(events, ['start:queue-hold'], 'the host queue admitted another SSH client before release')

  writeFileSync('queue-release', '')
  const output = await finished
  assert.deepEqual(events, ['start:queue-hold', 'close:queue-hold', 'start:queue-next', 'close:queue-next'])
  assert.deepEqual(phases, ['queued', 'starting'])
  assert.equal(abortListeners(retrySignal), 0)
  return { output, canceled: canceled.length + 1, cooldown }
}

async function checkRetirement() {
  let output
  const retiring = openSshTransport(key, async signal => {
    await dial('retire', signal)
    assert.fail('the retiring child finished its held handshake')
  })
  const retired = assert.rejects(retiring, { kind: 'superseded' })
  void retired.catch(() => undefined)
  await waitForFixtureStage('retirement-accepted', 1500)
  assert.deepEqual(events, ['start:retire'])
  assert.equal(children.size, 1)
  const [original] = children

  const closing = closeSshTransport(key, async () => {
    assert.ok(!children.has(original) && original.signalCode === 'SIGKILL',
      'transport teardown began before the canceled SSH process closed')
    await retired
    await nextTurn()
    writeFileSync('retirement-ready', '')
    await waitForFixtureStage('retirement-release', 5000)
  })
  void closing.catch(() => undefined)
  const queued = openSshTransport(key, async signal => { await dial('retire-next', signal) })
  const superseded = assert.rejects(queued, { kind: 'superseded' })
  void superseded.catch(() => undefined)
  writeFileSync('retirement-reopen-requested', '')

  await waitForFixtureStage('retirement-repeat-close', 3500)
  const repeated = closeSshTransport(key, async () => assert.fail('repeated close ran another teardown'))
  void repeated.catch(() => undefined)
  assert.equal(repeated, closing, 'repeated close did not share the held teardown')
  writeFileSync('retirement-repeat-close-returned', '')
  await superseded
  assert.deepEqual(events, ['start:retire', 'close:retire'], 'the superseded reopen started a client')

  const reopened = openSshTransport(key, async signal => { output = await dial('retire-next', signal) })
  writeFileSync('retirement-final-open-requested', '')
  await Promise.all([retired, superseded, closing, reopened])
  assert.deepEqual(events, ['start:retire', 'close:retire', 'start:retire-next', 'close:retire-next'])
  assert.equal(children.size, 0)
  return { output, retired: true, canceledQueued: true, dials: 2 }
}

try {
  const scenarios = { queue: checkHostQueue, recovery: checkRecovery, retirement: checkRetirement }
  const receipt = await scenarios[scenario]()
  console.log(JSON.stringify(receipt))
} finally {
  for (const child of children) child.kill('SIGKILL')
}
"""


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def wait_for(predicate, message, seconds=6):
    deadline = time.monotonic() + seconds
    while not predicate():
        require(time.monotonic() < deadline, message)
        time.sleep(.02)


def stop(process):
    if process.poll() is None:
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        except PermissionError as signal_error:
            # sshd may exit between poll() and the group signal. Reap only our child.
            try:
                process.wait(timeout=4)
            except subprocess.TimeoutExpired:
                raise signal_error from None
            return
    process.wait(timeout=4)


def register_process(stack, process):
    if process.stdin is not None:
        @stack.callback
        def close_input():
            if not process.stdin.closed:
                # If stopping failed, a live child may leave its input pipe full.
                os.set_blocking(process.stdin.fileno(), False)
                with suppress(BlockingIOError, BrokenPipeError):
                    process.stdin.close()

    for stream in (process.stdout, process.stderr):
        if stream is not None:
            stack.callback(stream.close)
    # ExitStack runs stop first and closes the owned pipes even if stopping fails.
    stack.callback(stop, process)
    return process


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def stop_recorded_process(pid, marker, *, driver_group=None):
    if pid <= 1 or not alive(pid):
        return
    command = subprocess.run(
        ["/bin/ps", "-ww", "-p", str(pid), "-o", "command="],
        capture_output=True, text=True, timeout=3,
    ).stdout.strip()
    if marker not in command:
        return
    try:
        if driver_group is not None and (
                command.split(maxsplit=1)[0] not in (SSH, "/bin/sh") or os.getpgid(pid) != driver_group):
            return
        os.kill(pid, signal.SIGKILL)
    except ProcessLookupError:
        return
    wait_for(lambda: not alive(pid), "a fixture process survived cleanup", seconds=3)


def clean_process_receipt(receipt, marker, *, driver_group=None):
    try:
        fd = os.open(receipt, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    except FileNotFoundError:
        return
    try:
        mode = os.fstat(fd).st_mode
        if not stat.S_ISREG(mode):
            code = errno.EISDIR if stat.S_ISDIR(mode) else errno.EINVAL
            raise OSError(code, "fixture PID receipt must be a regular file", receipt)
        with os.fdopen(fd, closefd=False) as stream:
            content = stream.read()
    finally:
        os.close(fd)

    def stop_pid(word):
        if word.isdecimal():
            stop_recorded_process(int(word), marker, driver_group=driver_group)

    words = content.splitlines() if driver_group is not None else content.split()
    with ExitStack() as cleanup:
        for word in reversed(words):
            cleanup.callback(stop_pid, word)


def clean_driver_clients(root, scenario, driver_group):
    receipt = root / f"driver-{scenario}-clients"
    marker = f" -o UserKnownHostsFile={root / 'known-hosts'} "
    clean_process_receipt(receipt, marker, driver_group=driver_group)


def clean_workers(root):
    receipts = (
        "guard-cancel", "guard-handoff", "guard-complete", "guard-complete-next",
        "guard-linked-hold", "guard-linked-next",
        "guard-oversized-input", "guard-oversized-next", "guard-malformed-input", "guard-malformed-next",
        "guard-slot-identity-hold", "guard-slot-identity-waiter", "guard-slot-restored",
        "guard-slot-budget-hold", "guard-slot-budget-expire", "guard-slot-budget-next",
        "guard-slot-cancel-hold", "guard-slot-cancel-waiter", "guard-slot-cancel-next",
        "guard-slot-cancel-expire-hold", "guard-slot-cancel-expire-waiter", "guard-slot-cancel-expire-next",
        "guard-partial-frame", "guard-partial-frame-next",
        "guard-partial-frame-cancel", "guard-partial-frame-cancel-next",
        "guard-memory-hold", "guard-memory-next", "guard-memory-cancel", "guard-memory-cancel-next",
        "guard-memory-expire", "guard-memory-expire-next",
        "guard-hold", "guard-busy", "guard-cross-master-next", "guard-fresh", "guard-reset",
        "guard-retire", "guard-retire-next",
        "guard-queue-hold", "guard-queue-next", "guard-queue-canceled", "queue-worker",
        "workers-cancel", "workers-cancel.tmp", "workers-complete", "workers-complete.tmp",
        "workers", "workers.tmp",
    )
    # Register every receipt before opening any, so an unreadable receipt cannot skip later workers.
    with ExitStack() as cleanup:
        for name in reversed(receipts):
            cleanup.callback(clean_process_receipt, root / name, str(root))


def write_fixture(root, owner_home, node):
    home = root / "h"
    env = {"PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": str(home), "ZDOTDIR": str(home),
           "TMPDIR": str(root)}
    tools = root / "bin"
    for directory in (home, tools):
        directory.mkdir(mode=0o700)
    fence = root / "loopback.sb"
    scope = json.dumps(str(root))
    fence.write_text(f"""(version 1)
(allow default)
(deny network*)
(allow network-bind (local ip "localhost:*") (local unix-socket (subpath {scope})))
(allow network-inbound (local ip "localhost:*") (local unix-socket (subpath {scope})))
(allow network-outbound (remote ip "localhost:*") (remote unix-socket (subpath {scope})))
(deny file-read-data (require-all (subpath {json.dumps(str(owner_home))}) (require-not (subpath {scope}))))
(deny file-write* (require-all (require-not (subpath {scope})) (require-not (literal "/dev/null"))))
(deny process-exec (literal "/usr/bin/open") (literal "/usr/bin/osascript") (literal "/bin/launchctl")
  (subpath "/Applications/Hermes.app") (subpath {json.dumps(str(owner_home / 'Applications/Hermes.app'))}))
""", encoding="utf-8")
    wrapped = [SANDBOX, "-f", str(fence)]
    worker = root / "worker.py"
    worker.write_text("""import os
from pathlib import Path
import signal
import sys

signal.signal(signal.SIGTERM, signal.SIG_IGN)
child = os.fork()
if child:
    receipt = Path(sys.argv[1])
    pending = receipt.with_suffix('.tmp')
    pending.write_text(f'{os.getpid()} {child}\\n')
    pending.rename(receipt)
while True:
    signal.pause()
""", encoding="utf-8")
    completing_worker = root / "complete-worker.py"
    completing_worker.write_text("""import array
import fcntl
import os
from pathlib import Path
import signal
import termios
import time

signal.signal(signal.SIGTERM, signal.SIG_IGN)
child = os.fork()
if child:
    pending = Path('workers-complete.tmp')
    pending.write_text(f'{os.getpid()} {child}\\n')
    pending.rename('workers-complete')
    deadline = time.monotonic() + 10
    while not Path('complete-release').exists():
        if time.monotonic() >= deadline:
            raise SystemExit('normal completion was not released by the verifier')
        time.sleep(.01)
    print('worker completed naturally', flush=True)
    raise SystemExit(7)

# Keep both inherited pipes open. Observe input without consuming it.
signal.alarm(14)
pending = array.array('i', [0])
while not pending[0]:
    fcntl.ioctl(0, termios.FIONREAD, pending, True)
    if not pending[0]:
        time.sleep(.01)
observation = Path('complete-input.tmp')
observation.write_text(str(pending[0]))
observation.rename('complete-input')
while True:
    signal.pause()
""", encoding="utf-8")
    (root / "memory-report.sh").write_text("""#!/bin/sh
set -eu
pages=1
if [ -e "$1-available" ]; then pages=32768; fi
printf 'Mach Virtual Memory Statistics: (page size of 16384 bytes)\\nPages free: %s.\\nPages inactive: 0.\\n' "$pages"
printf '%s\\n' "$pages" >> "$1-observed"
""", encoding="utf-8")
    guard_probe = root / "guard-probe.py"
    guard_probe.write_text("""import os
from pathlib import Path
import subprocess
import sys

args = sys.argv[1:]
assert len(args) == 7 and args[:3] == ['-I', '-S', '-c']
report = Path(__file__).with_name('memory-report.sh')
fixture = os.environ['FIXTURE_COMMAND']
real_popen = subprocess.Popen

def fixture_popen(command, *args, **kwargs):
    if command == ['/usr/bin/vm_stat']:
        command = ['/bin/sh', str(report), fixture]
    return real_popen(command, *args, **kwargs)

if fixture in ('partial-frame', 'partial-frame-cancel'):
    observed = bytearray()
    real_read = os.read
    receipt = Path(f'{fixture}-read')

    def observe_read(fd, size):
        data = real_read(fd, size)
        if fd == 0:
            observed.extend(data)
        return data

    def observe_wait(frame, event, _arg):
        if event == 'call' and frame.f_code.co_name == 'wait_for_payload' and observed == b'65536\\nx':
            if not receipt.exists():
                receipt.write_bytes(observed)
                os.read = real_read
            with Path(f'{fixture}-waits').open('a') as journal:
                print(frame.f_locals['timeout'], file=journal)

    os.read = observe_read
    sys.setprofile(observe_wait)
elif fixture == 'malformed-input':
    observed = bytearray()
    real_read = os.read
    receipt = Path('malformed-input-reads')

    def observe_header_read(fd, size):
        data = real_read(fd, size)
        if fd == 0 and data:
            observed.extend(data)
            with receipt.open('a') as journal:
                print(data.hex(), file=journal)
        return data

    def observe_next_header_wait(frame, event, _arg):
        if event == 'call' and frame.f_code.co_name == 'wait_for_io' and observed == b'12x':
            Path('malformed-input-wait-again').touch()
            sys.setprofile(None)

    os.read = observe_header_read
    sys.setprofile(observe_next_header_wait)
else:
    subprocess.Popen = fixture_popen

sys.argv = ['-c', *args[4:]]
exec(compile(args[3], '<packaged-ssh-guard>', 'exec'), {'__name__': '__main__'})
""", encoding="utf-8")
    patch = PATCH.read_text(encoding="utf-8")
    manifest = json.loads(PATCH.with_name("manifest.json").read_text(encoding="utf-8"))
    hashes = {file["path"]: file["after_sha256"] for file in manifest["files"]}
    for path in (HELPER, TRANSPORT):
        marker = f"diff --git a/{path} b/{path}\n"
        section = patch.split(marker, 1)[1].partition("\ndiff --git ")[0]
        module = root / Path(path).with_suffix(".mts").name
        module.write_text("\n".join(line[1:] for line in section.splitlines()
                                    if line.startswith("+") and not line.startswith("+++ ")) + "\n",
                          encoding="utf-8")
        require(hashlib.sha256(module.read_bytes()).hexdigest() == hashes[path], f"packaged {path} hash differs")
    (root / "transport.mjs").write_text(TRANSPORT_DRIVER, encoding="utf-8")
    commands = {
        "linked-hold": "printf 'private slot holder ran\\n'",
        "linked-next": "printf 'private slot waiter ran\\n'",
        "hold": f"exec python3 -I -S {shlex.quote(str(worker))} workers",
        "cancel": f"exec python3 -I -S {shlex.quote(str(worker))} workers-cancel",
        "handoff": """read -r retired_worker retired_descendant < workers-cancel || exit 96
if kill -0 "$retired_worker" 2>/dev/null; then exit 97; fi
printf 'live master reused slot\\n'""",
        "complete": f"exec python3 -I -S {shlex.quote(str(completing_worker))}",
        "complete-next": """read -r retired_worker retired_descendant < workers-complete || exit 96
if kill -0 "$retired_worker" 2>/dev/null; then exit 97; fi
printf 'completed worker slot reused\\n'""",
        "oversized-input": "touch oversized-payload-started",
        "oversized-next": "printf 'oversized input released slot\\n'",
        "malformed-input": "touch malformed-payload-started",
        "malformed-next": "printf 'malformed input released slot\\n'",
        "slot-identity-hold": "touch slot-holder-payload-started",
        "slot-identity-waiter": "touch stale-slot-payload-started; printf 'stale slot payload ran\\n'",
        "slot-restored": "printf 'original slot restored\\n'",
        "slot-budget-hold": "printf 'slot budget holder ran\\n'",
        "slot-budget-expire": "touch expired-slot-payload-started",
        "slot-budget-next": "printf 'slot budget waiter ran\\n'",
        "slot-cancel-hold": "printf 'slot cancellation holder ran\\n'",
        "slot-cancel-waiter": "cat > canceled-slot-payload; printf 'canceled slot payload ran\\n'",
        "slot-cancel-next": "printf 'slot cancellation successor ran\\n'",
        "slot-cancel-expire-hold": "printf 'slot cancellation holder ran\\n'",
        "slot-cancel-expire-waiter": "cat > canceled-expiring-slot-payload",
        "slot-cancel-expire-next": "printf 'slot cancellation successor ran\\n'",
        "partial-frame": "touch partial-frame-payload-started",
        "partial-frame-next": "printf 'partial frame released slot\\n'",
        "partial-frame-cancel": "touch partial-frame-cancel-payload-started",
        "partial-frame-cancel-next": "printf 'canceled partial frame released slot\\n'",
        "memory-hold": """if [ ! -e memory-hold-available ]; then touch memory-payload-early; fi
touch memory-payload-started
exec /bin/cat""",
        "memory-next": "printf 'memory waiter ran\\n'",
        "memory-cancel": "touch canceled-memory-payload",
        "memory-cancel-next": "printf 'memory cancellation waiter ran\\n'",
        "memory-expire": "touch expired-memory-payload",
        "memory-expire-next": "printf 'memory expiry waiter ran\\n'",
        "busy": "touch busy-launched",
        "cross-master-next": """read -r retired_worker retired_descendant < workers || exit 96
if kill -0 "$retired_worker" 2>/dev/null; then touch cross-master-overlap; exit 97; fi
touch cross-master-payload
printf 'independent master took the slot\\n'""",
        "fresh": "printf 'replacement acquired slot\\n'",
        "reset": "printf 'post-recovery retry acquired slot\\n'",
        "retire": "touch retired-payload",
        "retire-next": "printf 'retirement replacement acquired slot\\n'",
        "queue-hold": """printf '%s\\n' "$$" > queue-worker
while [ ! -e queue-release ]; do /bin/sleep .05; done
printf 'queue holder released\\n'""",
        "queue-next": "printf 'queued survivor ran\\n'",
        "queue-canceled": "touch canceled-queue-payload",
    }
    timeouts_ms = {"memory-expire": 5000, "slot-budget-expire": 2500,
                   "slot-cancel-expire-waiter": 4500, "partial-frame": 3500}
    for name, command in commands.items():
        timeout_ms = timeouts_ms.get(name, 15000)
        launcher = subprocess.run(
            [*wrapped, node, "--experimental-strip-types", "--input-type=module", "-e", """
import { pathToFileURL } from 'node:url'
const { leasedSshExec } = await import(pathToFileURL(process.argv[1]))
process.stdout.write(leasedSshExec(process.argv[2], undefined, Number(process.argv[3])).command)
""", str(root / "ssh-exec-lifetime.mts"), command, str(timeout_ms)],
            cwd=root, env=env, check=True, capture_output=True, text=True, timeout=8,
        )
        (root / name).write_text(launcher.stdout + "\n", encoding="utf-8")
    force = root / "force.sh"
    force.write_text(f"""set -eu
cd {shlex.quote(str(root))}
test "$HOME" = {shlex.quote(str(home))}
test "$ZDOTDIR" = {shlex.quote(str(home))}
export PATH={shlex.quote(str(tools))}:/usr/bin:/bin:/usr/sbin:/sbin
case "${{SSH_ORIGINAL_COMMAND:-}}" in
  {'|'.join(commands)}) export FIXTURE_COMMAND="$SSH_ORIGINAL_COMMAND" ;;
  *) exit 64 ;;
esac
printf '%s\\n' "$$" > "guard-$FIXTURE_COMMAND"
exec /bin/sh {shlex.quote(str(root))}/"$FIXTURE_COMMAND"
""", encoding="utf-8")
    python = shlex.quote(str(Path(sys.executable).resolve()))
    fixture_python = tools / "python3"
    fixture_python.write_text(f"""#!/bin/sh
if [ "$#" = 7 ]; then
    case "$FIXTURE_COMMAND" in
        slot-cancel-waiter|slot-cancel-expire-waiter)
            : > "$FIXTURE_COMMAND-entered-guard" ;;
        memory-hold|memory-cancel|memory-cancel-next|memory-expire|memory-expire-next|partial-frame|partial-frame-cancel|malformed-input)
            exec {python} -I -S {shlex.quote(str(guard_probe))} "$@" ;;
    esac
fi
exec {python} "$@"
""", encoding="utf-8")
    fixture_python.chmod(0o700)
    lockf = tools / "lockf"
    lockf.write_text("""#!/bin/sh
if [ "$FIXTURE_COMMAND" = slot-cancel-expire-waiter ] && [ "$3" = 1 ]; then
    printf '%s\\n' started >> slot-cancel-expire-timed
fi
/usr/bin/lockf "$@"
status=$?
if [ "$FIXTURE_COMMAND" = slot-cancel-expire-waiter ] && [ "$3" = 1 ]; then
    printf '%s\\n' "$status" >> slot-cancel-expire-timed
fi
if [ "$status" = 75 ] || { [ "$FIXTURE_COMMAND" = slot-identity-waiter ] && [ "$status" = 0 ]; }; then
    case "$FIXTURE_COMMAND" in
        linked-next|handoff|complete-next|oversized-next|malformed-next|slot-identity-waiter|slot-budget-expire|slot-budget-next|slot-cancel-waiter|slot-cancel-next|slot-cancel-expire-waiter|slot-cancel-expire-next|partial-frame-next|partial-frame-cancel-next|memory-next|memory-cancel-next|memory-expire-next|cross-master-next)
            if [ "$FIXTURE_COMMAND" = slot-identity-waiter ] || [ "$FIXTURE_COMMAND" = slot-budget-expire ] ||
               [ ! -e "$FIXTURE_COMMAND-slot" ]; then
                python3 -I -S -c 'import os; slot = os.fstat(9); print(slot.st_dev, slot.st_ino)' >> "$FIXTURE_COMMAND-slot"
            fi ;;
    esac
fi
if [ "$status" = 75 ]; then
    case "$FIXTURE_COMMAND" in
        slot-cancel-waiter|slot-cancel-expire-waiter)
            python3 -I -S -c 'import array, fcntl, termios; pending = array.array("i", [0]); fcntl.ioctl(0, termios.FIONREAD, pending, True); print(pending[0])' >> "$FIXTURE_COMMAND-buffered" ;;
    esac
fi
printf '%s\\n' "$status" >> "lock-$FIXTURE_COMMAND"
exit "$status"
""", encoding="utf-8")
    lockf.chmod(0o700)
    return home, wrapped, force, env


def run(root, owner):
    node = shutil.which("node")
    require(node is not None, "Node with TypeScript type stripping is required")
    node = str(Path(node).resolve())
    home, wrapped, force, env = write_fixture(root, Path(owner.pw_dir), node)
    host_key, client_key = root / "host", root / "client"
    for key in (host_key, client_key):
        subprocess.run([*wrapped, "/usr/bin/ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)],
                       env=env, check=True, timeout=6)
    config = root / "sshd-config"
    config.write_text(f"""HostKey {json.dumps(str(host_key))}
AuthorizedKeysFile {json.dumps(str(client_key.with_suffix('.pub')))}
StrictModes no
AllowUsers {owner.pw_name}
UsePAM no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AuthenticationMethods publickey
PermitRootLogin no
PermitTTY no
PermitUserRC no
PermitUserEnvironment no
DisableForwarding yes
UseDNS no
SetEnv HOME={json.dumps(str(home))} ZDOTDIR={json.dumps(str(home))}
ForceCommand {shlex.join([*wrapped, '/bin/sh', str(force)])}
""", encoding="utf-8")
    with ExitStack() as stack:
        stack.callback(clean_workers, root)
        service_log = stack.enter_context((root / "sshd.log").open("wb"))
        listener = stack.enter_context(socket.socket(socket.AF_INET))
        listener.bind(("127.0.0.1", 0))
        listener.listen(4)
        listener.settimeout(6)
        port = listener.getsockname()[1]
        known_hosts = root / "known-hosts"
        known_hosts.write_text(f"[127.0.0.1]:{port} " + host_key.with_suffix(".pub").read_text(), encoding="ascii")
        client = [
            SSH, "-F", os.devnull, "-T", "-o", "BatchMode=yes",
            "-o", "IdentitiesOnly=yes", "-o", "IdentityAgent=none", "-o", "StrictHostKeyChecking=yes",
            "-o", f"UserKnownHostsFile={known_hosts}", "-o", "GlobalKnownHostsFile=/dev/null",
            "-o", "ConnectTimeout=2", "-i", str(client_key), "-p", str(port), "-l", owner.pw_name,
        ]
        address = ["--", "127.0.0.1"]

        def launch(args, **kwargs):
            proc = subprocess.Popen(args, env=env, start_new_session=True, **kwargs)
            return register_process(stack, proc)

        def start_driver(scenario, args):
            # The SSH child inherits the driver's fence.
            proc = subprocess.Popen([*wrapped, node, "--unhandled-rejections=strict", "--experimental-strip-types",
                                     str(root / "transport.mjs"), scenario, *args],
                                    cwd=root, env=env, start_new_session=True, stdin=subprocess.DEVNULL,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            stack.callback(clean_driver_clients, root, scenario, proc.pid)
            return register_process(stack, proc)

        def driver_receipt(proc):
            out, err = proc.communicate(timeout=8)
            require(proc.returncode == 0, "transport verifier failed: " + err.decode("utf-8", "replace"))
            return json.loads(out)

        def accept_peer():
            connection, peer = listener.accept()
            if peer[0] != "127.0.0.1":
                connection.close()
                raise RuntimeError("unexpected SSH peer")
            return connection

        def serve(connection):
            # Apple's preauthentication sandbox requires sshd to start outside Seatbelt.
            launch([SSHD, "-i", "-e", "-f", str(config)], stdin=connection, stdout=connection, stderr=service_log)

        def master_is_ready(master, control):
            if master.poll() is not None:
                return False
            status = subprocess.run([*wrapped, *client, *control, "-O", "check", *address],
                                    env=env, capture_output=True, timeout=3)
            marker = f"(pid={master.pid})".encode("ascii")
            return status.returncode == 0 and marker in status.stderr

        control = ["-S", str(root / "m")]
        master = launch([*wrapped, *client, *control, "-MN", "-o", "ControlMaster=yes", *address],
                        stdin=subprocess.DEVNULL, stdout=service_log, stderr=service_log)
        with accept_peer() as connection:
            serve(connection)
        wait_for(lambda: master_is_ready(master, control), "SSH master did not become ready")
        mux = [*client, *control, "-o", "ControlMaster=no", "-o", "ProxyCommand=false", *address]

        def request(mux, name, payload=b"", *, send_frame=True):
            proc = launch([*wrapped, *mux, name], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if send_frame:
                proc.stdin.write(f"{len(payload)}\n".encode("ascii"))
                proc.stdin.write(payload)
                proc.stdin.flush()
            return proc

        def no_fallback():
            require(not select.select([listener], [], [], .15)[0], "a mux client opened another TCP connection")

        def receipt_from(proc, path):
            if proc.poll() is not None:
                detail = proc.stderr.read().decode("utf-8", "replace").strip()
                raise RuntimeError(f"SSH channel exited {proc.returncode} before {path.name}: {detail}")
            return path.exists()

        def wait_for_busy_slot(proc, name, *, seconds=6):
            lock = root / f"lock-{name}"
            wait_for(lambda: receipt_from(proc, lock) and "75" in lock.read_text().splitlines(),
                     "multiplexed contender did not see the occupied slot", seconds=seconds)

        def read_memory_marker(proc, timeout_error="the memory channel did not send its first status marker"):
            marker = bytearray()
            deadline = time.monotonic() + 4
            while b"\n" not in marker:
                remaining = deadline - time.monotonic()
                require(remaining > 0 and select.select([proc.stdout], [], [], remaining)[0], timeout_error)
                chunk = os.read(proc.stdout.fileno(), len(MEMORY_PENDING) - len(marker))
                require(chunk, "the memory channel closed before its first status marker")
                marker.extend(chunk)
            return bytes(marker)

        def slot_is_held(path):
            with path.open("rb") as lock:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    return True
            return False

        linked_data = root / "relocated-hermes"
        linked_ssh = linked_data / "desktop-ssh"
        linked_ssh.mkdir(parents=True)
        linked_ssh.chmod(0o775)
        data_marker = linked_ssh / "fixture-data"
        data_marker.write_bytes(b"relocated fixture data\n")
        linked_home = home / ".hermes"
        linked_home.symlink_to(linked_data, target_is_directory=True)
        private_state = home / ".hermes-ssh-state"
        private_slot = private_state / "desktop-ssh/helper-slots-v1/0.lock"

        linked_holder = request(mux, "linked-hold", send_frame=False)
        linked_holder_receipt = root / "guard-linked-hold"
        wait_for(lambda: receipt_from(linked_holder, linked_holder_receipt) and
                 private_slot.exists() and slot_is_held(private_slot),
                 "the linked-home holder did not take the private slot")
        linked_waiter = request(mux, "linked-next")
        wait_for_busy_slot(linked_waiter, "linked-next")
        private_lock = private_slot.lstat()
        contender_identity = tuple(map(int, (root / "linked-next-slot").read_text().split()))
        require(contender_identity == (private_lock.st_dev, private_lock.st_ino),
                "the linked-home waiter locked a different descriptor")
        require(stat.S_ISREG(private_lock.st_mode) and stat.S_IMODE(private_lock.st_mode) == 0o600
                and private_lock.st_uid == owner.pw_uid, "the fallback lock was not private")
        for directory in (private_state, private_slot.parent.parent, private_slot.parent):
            observed = directory.lstat()
            require(stat.S_ISDIR(observed.st_mode) and stat.S_IMODE(observed.st_mode) == 0o700
                    and observed.st_uid == owner.pw_uid, "a fallback slot directory was not private")

        linked_holder.stdin.write(b"0\n")
        linked_holder.stdin.flush()
        require(linked_holder.wait(timeout=4) == 0 and
                linked_holder.stdout.read() == ADMITTED + b"private slot holder ran\n" and
                linked_holder.stderr.read() == b"", "the private-slot holder did not return its exact result")
        require(linked_waiter.wait(timeout=4) == 0 and
                linked_waiter.stdout.read() == ADMITTED + b"private slot waiter ran\n" and
                linked_waiter.stderr.read() == b"", "the private-slot waiter did not return its exact result")
        require(not linked_holder.stdin.closed and not linked_waiter.stdin.closed,
                "the verifier closed a linked-home input writer early")
        linked_guards = [int((root / f"guard-linked-{role}").read_text()) for role in ("hold", "next")]
        wait_for(lambda: not any(alive(pid) for pid in linked_guards), "a linked-home guard survived")
        reused_private_lock = private_slot.lstat()
        require((reused_private_lock.st_dev, reused_private_lock.st_ino) == contender_identity,
                "the private slot was replaced during handoff")
        require(linked_home.readlink() == linked_data and list(linked_data.iterdir()) == [linked_ssh]
                and stat.S_IMODE(linked_ssh.stat().st_mode) == 0o775 and list(linked_ssh.iterdir()) == [data_marker]
                and data_marker.read_bytes() == b"relocated fixture data\n", "linked fixture data changed")
        require(master_is_ready(master, control), "the linked-home case stopped or replaced the shared master")
        no_fallback()
        linked_home.unlink()
        print("PASS a symlinked Hermes home used one private slot for both channels on the same master. "
              "Linked data remained intact.")

        slot = home / ".hermes/desktop-ssh/helper-slots-v1/0.lock"
        cancelled = request(mux, "cancel")
        cancelled_workers = root / "workers-cancel"
        wait_for(lambda: receipt_from(cancelled, cancelled_workers), "first channel worker did not start")
        initial_slot = slot.stat()
        cancelled_pids = [int((root / "guard-cancel").read_text()), *map(int, cancelled_workers.read_text().split())]
        handoff = request(mux, "handoff")
        wait_for_busy_slot(handoff, "handoff")
        waiting_slot = tuple(map(int, (root / "handoff-slot").read_text().split()))
        require(waiting_slot == (initial_slot.st_dev, initial_slot.st_ino), "the waiter locked a different descriptor")
        groups = [os.getpgid(pid) for pid in [master.pid, handoff.pid, *cancelled_pids]]
        require(os.getpgid(cancelled.pid) == cancelled.pid and cancelled.pid not in groups,
                "the canceled client shared a process group with the master, waiter or remote processes")
        no_fallback()
        stop(cancelled)
        require(master_is_ready(master, control), "single-channel cancellation stopped or replaced the shared master")
        require(handoff.wait(timeout=7) == 0, "the waiting channel failed after single-channel cancellation")
        require(handoff.stdout.read() == ADMITTED + b"live master reused slot\n",
                "the waiting channel did not complete on the existing master after reap")
        wait_for(lambda: not any(alive(pid) for pid in cancelled_pids), "a canceled channel process survived")
        require(master_is_ready(master, control), "single-channel cancellation stopped or replaced the shared master")
        reused = slot.stat()
        require((initial_slot.st_dev, initial_slot.st_ino) == (reused.st_dev, reused.st_ino),
                "the waiting channel used a different helper slot")
        no_fallback()
        print("PASS canceling one mux client reaped its worker and admitted the waiter on the same live master.")

        completed = request(mux, "complete", COMPLETION_INPUT)
        workers_complete = root / "workers-complete"
        input_queued = root / "complete-input"
        wait_for(lambda: receipt_from(completed, workers_complete) and receipt_from(completed, input_queued),
                 "the completing worker and unread input were not observed")
        leader, descendant = map(int, workers_complete.read_text().split())
        require(os.getpgid(leader) == os.getpgid(descendant) == leader,
                "the completing worker and descendant did not share their own group")
        pending_bytes = int(input_queued.read_text())
        require(0 < pending_bytes < len(COMPLETION_INPUT), "the descendant did not retain unread input")
        following = request(mux, "complete-next")
        wait_for_busy_slot(following, "complete-next")
        following_slot = tuple(map(int, (root / "complete-next-slot").read_text().split()))
        require(following_slot == (initial_slot.st_dev, initial_slot.st_ino),
                "the completion waiter used a different lock descriptor")
        no_fallback()
        (root / "complete-release").touch()
        try:
            completed_status = completed.wait(timeout=5)
        except subprocess.TimeoutExpired as error:
            raise RuntimeError("normal completion did not close stdout with the input lease open") from error
        require(completed_status == 7, "natural worker completion lost the original exit status")
        require(completed.stdout.read() == ADMITTED + b"worker completed naturally\n",
                "natural worker completion lost output or EOF")
        require(following.wait(timeout=4) == 0, "the completion waiter ran before reap or failed to acquire the slot")
        require(following.stdout.read() == ADMITTED + b"completed worker slot reused\n",
                "the completion waiter did not run on the live master")
        require(not completed.stdin.closed and not following.stdin.closed, "the verifier closed an input lease early")
        wait_for(lambda: not any(alive(pid) for pid in (leader, descendant)),
                 "a worker process survived natural completion", seconds=3)
        reused = slot.stat()
        require((reused.st_dev, reused.st_ino) == following_slot, "the completion waiter replaced the slot")
        require(master_is_ready(master, control), "natural worker completion stopped or replaced the shared master")
        no_fallback()
        print(f"PASS natural worker exit closed stdout, reaped the leader and stopped its descendant "
              f"with {pending_bytes} unread input bytes observed. The same master admitted the waiter.")

        bad_lengths = (
            ("oversized", b"", b"33554433", b"SSH helper input is too large"),
            ("malformed", b"12", b"x", b"Invalid SSH helper input length"),
        )
        for case, prefix, rejection_bytes, diagnostic in bad_lengths:
            channel = request(mux, f"{case}-input", send_frame=False)
            holder_receipt = root / f"guard-{case}-input"
            wait_for(lambda: receipt_from(channel, holder_receipt) and slot_is_held(slot),
                     f"the {case} channel did not acquire the helper slot")
            holder_pid = int(holder_receipt.read_text())
            successor = request(mux, f"{case}-next")
            wait_for_busy_slot(successor, f"{case}-next")
            waiting_slot = tuple(map(int, (root / f"{case}-next-slot").read_text().split()))
            require(waiting_slot == (initial_slot.st_dev, initial_slot.st_ino),
                    f"the {case} input waiter used a different lock descriptor")
            no_fallback()
            reads = root / f"{case}-input-reads"
            if prefix:
                channel.stdin.write(prefix)
                channel.stdin.flush()
                wait_for(lambda: receipt_from(channel, reads) and bytes.fromhex(reads.read_text()) == prefix,
                         "the guard did not consume the decimal prefix", seconds=2)
            channel.stdin.write(rejection_bytes)
            channel.stdin.flush()
            try:
                status = channel.wait(timeout=3)
            except subprocess.TimeoutExpired as error:
                raise RuntimeError(f"{case} input did not release the slot before a newline") from error
            require(status == 125 and channel.stdout.read() == b"", f"{case} input did not exit before admission")
            require(diagnostic in channel.stderr.read().splitlines(), f"{case} input lost its length diagnostic")
            if prefix:
                chunks = reads.read_text().splitlines()
                require(bytes.fromhex("".join(chunks[:-1])) == prefix and bytes.fromhex(chunks[-1]) == rejection_bytes,
                        "the guard did not consume the malformed byte in a separate read")
            require(successor.wait(timeout=4) == 0 and
                    successor.stdout.read() == ADMITTED + f"{case} input released slot\n".encode("ascii"),
                    f"the waiter did not complete after {case} input")
            require(not channel.stdin.closed and not successor.stdin.closed,
                    "the verifier closed an input lease before slot handoff")
            require(not (root / f"{case}-payload-started").exists(), f"{case} input started its payload")
            waiter_pid = int((root / f"guard-{case}-next").read_text())
            wait_for(lambda: not any(alive(pid) for pid in (holder_pid, waiter_pid)),
                     f"a {case} input test guard survived")
            reused = slot.stat()
            require((reused.st_dev, reused.st_ino) == waiting_slot, f"the {case} input waiter replaced the slot")
            require(master_is_ready(master, control), f"{case} input stopped or replaced the shared master")
            no_fallback()
            print(f"PASS {case} input returned 125 before a newline. Both inputs stayed open and the "
                  "waiter used the original master and lock inode.")

        slot_holder = request(mux, "slot-identity-hold", send_frame=False)
        slot_holder_receipt = root / "guard-slot-identity-hold"
        wait_for(lambda: receipt_from(slot_holder, slot_holder_receipt) and slot_is_held(slot),
                 "the slot identity holder did not acquire the original lock")
        slot_waiter = request(mux, "slot-identity-waiter")
        wait_for_busy_slot(slot_waiter, "slot-identity-waiter")
        slot_receipt = root / "slot-identity-waiter-slot"
        original_identity = f"{initial_slot.st_dev} {initial_slot.st_ino}"
        require(slot_receipt.read_text().splitlines()[0] == original_identity,
                "the slot identity waiter did not open the original lock")

        retired_lock = slot.with_suffix(".retired")
        slot.rename(retired_lock)
        slot.touch(mode=0o600, exist_ok=False)
        require(slot.stat().st_ino != initial_slot.st_ino and slot_is_held(retired_lock) and not slot_is_held(slot),
                "the retired lock was not held or its replacement was unavailable")
        lock_attempts = root / "lock-slot-identity-waiter"
        busy_attempts = lock_attempts.read_text().splitlines().count("75")
        wait_for(lambda: receipt_from(slot_waiter, lock_attempts) and
                 lock_attempts.read_text().splitlines().count("75") > busy_attempts,
                 "the waiter did not keep waiting after the slot path changed")
        require(set(slot_receipt.read_text().splitlines()) == {original_identity},
                "the waiter switched descriptors after the slot path changed")

        stop(slot_holder)
        slot_waiter_status = slot_waiter.wait(timeout=4)
        slot_waiter_output = slot_waiter.stdout.read()
        require(slot_waiter_status == 125 and slot_waiter_output == b"",
                "the stale slot waiter did not exit before admission")
        require(b"Unsafe SSH helper slot" in slot_waiter.stderr.read().splitlines(),
                "the waiting guard did not report the stale descriptor")
        attempts = lock_attempts.read_text().splitlines()
        descriptors = slot_receipt.read_text().splitlines()
        require(attempts[-1] == "0" and len(descriptors) == len(attempts) and set(descriptors) == {original_identity},
                "the waiting guard did not take the original descriptor's lock")
        require(not slot_waiter.stdin.closed and not (root / "stale-slot-payload-started").exists()
                and not (root / "slot-holder-payload-started").exists(),
                "the stale slot case launched a payload or closed the waiter's input")
        slot_guard_pids = [int((root / name).read_text())
                           for name in ("guard-slot-identity-hold", "guard-slot-identity-waiter")]
        wait_for(lambda: not any(alive(pid) for pid in slot_guard_pids), "a slot identity guard survived")

        retired_lock.rename(slot)
        restored_lock = slot.stat()
        require((restored_lock.st_dev, restored_lock.st_ino) == (initial_slot.st_dev, initial_slot.st_ino),
                "the original slot inode was not restored")
        restored = request(mux, "slot-restored")
        require(restored.wait(timeout=4) == 0 and restored.stdout.read() == ADMITTED + b"original slot restored\n",
                "the original slot did not serve a fresh command after restoration")
        restored_guard = int((root / "guard-slot-restored").read_text())
        wait_for(lambda: not alive(restored_guard), "the restored-slot guard survived")
        require(master_is_ready(master, control), "the slot identity case stopped or replaced the shared master")
        no_fallback()
        print("PASS slot replacement kept the queued channel on the original descriptor. It rejected the stale "
              "slot with status 125, and the restored inode served a new command on the same master.")

        budget_holder = request(mux, "slot-budget-hold", send_frame=False)
        budget_holder_receipt = root / "guard-slot-budget-hold"
        wait_for(lambda: receipt_from(budget_holder, budget_holder_receipt) and slot_is_held(slot),
                 "the slot budget holder did not acquire the original lock")
        expiry_started = time.monotonic()
        budget_expiring = request(mux, "slot-budget-expire")
        wait_for_busy_slot(budget_expiring, "slot-budget-expire", seconds=2)
        expiry_attempts = root / "lock-slot-budget-expire"
        expiry_descriptors = root / "slot-budget-expire-slot"
        try:
            budget_status = budget_expiring.wait(timeout=max(0, expiry_started + 4 - time.monotonic()))
        except subprocess.TimeoutExpired as error:
            raise RuntimeError("the busy slot waiter did not honor its budget") from error
        elapsed = time.monotonic() - expiry_started
        require(budget_status == 124 and budget_expiring.stdout.read() == b"",
                "the busy slot waiter did not time out before admission")
        attempts = expiry_attempts.read_text().splitlines()
        descriptors = expiry_descriptors.read_text().splitlines()
        require(len(attempts) >= 2 and set(attempts) == {"75"} and len(descriptors) == len(attempts)
                and set(descriptors) == {original_identity}, "the expired waiter did not stay on the busy original lock")
        require(not budget_expiring.stdin.closed and not (root / "expired-slot-payload-started").exists(),
                "the expired waiter started a payload or lost its input writer")
        require(budget_holder.poll() is None and not budget_holder.stdin.closed and slot_is_held(slot),
                "the holder did not retain the lock through waiter expiry")

        budget_next = request(mux, "slot-budget-next")
        wait_for_busy_slot(budget_next, "slot-budget-next")
        require((root / "slot-budget-next-slot").read_text().strip() == original_identity,
                "the successor did not wait on the original lock")
        budget_holder.stdin.write(b"0\n")
        budget_holder.stdin.flush()
        require(budget_holder.wait(timeout=4) == 0 and
                budget_holder.stdout.read() == ADMITTED + b"slot budget holder ran\n",
                "the slot budget holder failed after release")
        require(budget_next.wait(timeout=4) == 0 and
                budget_next.stdout.read() == ADMITTED + b"slot budget waiter ran\n",
                "the successor failed after the expired waiter left")
        require(not budget_holder.stdin.closed and not budget_next.stdin.closed
                and not (root / "expired-slot-payload-started").exists(), "slot budget handoff changed a lease or payload")
        budget_guards = [int((root / f"guard-slot-budget-{role}").read_text()) for role in ("hold", "expire", "next")]
        wait_for(lambda: not any(alive(pid) for pid in budget_guards), "a slot budget process survived")
        budget_slot = slot.stat()
        require((budget_slot.st_dev, budget_slot.st_ino) == (initial_slot.st_dev, initial_slot.st_ino),
                "the budget successor replaced the helper slot")
        require(master_is_ready(master, control), "the slot budget case stopped or replaced the shared master")
        no_fallback()
        print(f"PASS the busy SSH slot waiter returned 124 after {elapsed:.2f} s. Its successor took "
              "the original slot on the same master.")

        canceled_waiter_cases = (
            ("slot-cancel", "canceled-slot-payload", False),
            ("slot-cancel-expire", "canceled-expiring-slot-payload", True),
        )
        for case, payload_name, expire in canceled_waiter_cases:
            cancel_holder = request(mux, f"{case}-hold", send_frame=False)
            cancel_holder_receipt = root / f"guard-{case}-hold"
            wait_for(lambda: receipt_from(cancel_holder, cancel_holder_receipt) and slot_is_held(slot),
                     "the cancellation holder did not lock the original slot")
            queued_payload = b"queued waiter payload\n"
            waiter_name = f"{case}-waiter"
            waiter_started = time.monotonic()
            retired_waiter = request(mux, waiter_name, queued_payload)
            wait_for_busy_slot(retired_waiter, waiter_name)
            buffered = root / f"{waiter_name}-buffered"
            frame_size = len(queued_payload) + len(str(len(queued_payload))) + 1
            wait_for(lambda: receipt_from(retired_waiter, buffered) and
                     str(frame_size) in buffered.read_text().splitlines(),
                     "the busy waiter did not receive the whole frame")
            require((root / f"{waiter_name}-slot").read_text().strip() == original_identity,
                    "the canceled waiter opened a different slot")
            holder_pid = int(cancel_holder_receipt.read_text())
            retired_pid = int((root / f"guard-{waiter_name}").read_text())
            groups = [os.getpgid(pid) for pid in (master.pid, cancel_holder.pid, holder_pid, retired_pid)]
            require(os.getpgid(retired_waiter.pid) == retired_waiter.pid and retired_waiter.pid not in groups,
                    "the selected waiter shared a process group with the master or server-side launchers")
            no_fallback()
            if expire:
                timed = root / f"{case}-timed"
                wait_for(lambda: receipt_from(retired_waiter, timed)
                         and timed.read_text().splitlines()[-1:] == ["started"],
                         "the canceled waiter did not begin a native timed lock wait")
                busy_before_cancel = timed.read_text().splitlines().count("75")
            stop(retired_waiter)

            cancel_successor = request(mux, f"{case}-next")
            wait_for_busy_slot(cancel_successor, f"{case}-next")
            require((root / f"{case}-next-slot").read_text().strip() == original_identity,
                    "the cancellation successor opened a different slot")
            entered_guard = root / f"{waiter_name}-entered-guard"
            payload_marker = root / payload_name
            require(cancel_holder.poll() is None and slot_is_held(slot) and not entered_guard.exists()
                    and not payload_marker.exists(), "the held slot admitted a command before release")
            launcher_waiting = alive(retired_pid)
            if expire:
                expiry_bound = waiter_started + 5.5
                wait_for(lambda: not alive(retired_pid), "the canceled waiter survived its occupied-slot budget",
                         seconds=max(0, expiry_bound - time.monotonic()))
                expiry_elapsed = time.monotonic() - waiter_started
                require(expiry_elapsed <= 5.5 and timed.read_text().splitlines().count("75") > busy_before_cancel,
                        "the canceled launcher did not finish its real lock waits within the observation bound")
                require(alive(holder_pid) and cancel_holder.poll() is None and cancel_successor.poll() is None
                        and slot_is_held(slot) and master_is_ready(master, control)
                        and not entered_guard.exists() and not payload_marker.exists(),
                        "the canceled waiter did not expire before admission with the original holder active")
                no_fallback()

            cancel_holder.stdin.write(b"0\n")
            cancel_holder.stdin.flush()
            require(cancel_holder.wait(timeout=4) == 0 and
                    cancel_holder.stdout.read() == ADMITTED + b"slot cancellation holder ran\n",
                    "the original holder failed after waiter cancellation")
            require(cancel_successor.wait(timeout=4) == 0 and
                    cancel_successor.stdout.read() == ADMITTED + b"slot cancellation successor ran\n",
                    "the cancellation successor failed to complete with exact output")
            successor_pid = int((root / f"guard-{case}-next").read_text())
            wait_for(lambda: not any(alive(pid) for pid in (holder_pid, retired_pid, successor_pid)),
                     "a slot cancellation process survived handoff")
            require(not payload_marker.exists(), "the canceled slot waiter ran its payload")
            require(retired_waiter.returncode == -signal.SIGKILL and retired_waiter.stdout.read() == b"",
                    "the selected waiter was not canceled before admission")
            require(all(not channel.stdin.closed for channel in (cancel_holder, retired_waiter, cancel_successor)),
                    "the verifier closed an input writer during waiter cancellation")
            reused = slot.stat()
            require(f"{reused.st_dev} {reused.st_ino}" == original_identity and master_is_ready(master, control),
                    "waiter cancellation replaced the slot or master")
            no_fallback()
            if expire:
                print(f"PASS the canceled SSH waiter expired after {expiry_elapsed:.2f} s while the holder kept "
                      "the original slot. No guard started, and the successor reused the master and lock.")
            else:
                launcher_state = "still waiting" if launcher_waiting else "already gone"
                guard_state = "entered the guard" if entered_guard.exists() else "never entered the guard"
                print("PASS canceling a busy SSH slot waiter did not run its buffered payload. "
                      f"The launcher was {launcher_state} before release and {guard_state}. "
                      "The successor reused the original master and lock.")

        partial_cases = (
            ("partial-frame", b"partial frame released slot\n", False),
            ("partial-frame-cancel", b"canceled partial frame released slot\n", True),
        )
        for case, expected_output, cancel in partial_cases:
            partial_started = time.monotonic()
            partial = request(mux, case, send_frame=False)
            incomplete = b"65536\nx"
            partial.stdin.write(incomplete)
            partial.stdin.flush()
            frame_receipt = root / f"{case}-read"
            frame_waits = root / f"{case}-waits"
            wait_for(lambda: receipt_from(partial, frame_receipt) and frame_receipt.read_bytes() == incomplete
                     and frame_waits.exists() and frame_waits.stat().st_size > 0,
                     "the guard did not read the partial body and wait for more bytes", seconds=2)
            after_partial = request(mux, f"{case}-next")
            wait_for_busy_slot(after_partial, f"{case}-next", seconds=2)
            require((root / f"{case}-next-slot").read_text().strip() == original_identity,
                    "the partial-frame waiter used a different lock descriptor")
            frame_guards = [int((root / f"guard-{name}").read_text()) for name in (case, f"{case}-next")]

            if cancel:
                require(partial.poll() is None and after_partial.poll() is None and slot_is_held(slot),
                        "the partial-frame lease was not held before cancellation")
                groups = [os.getpgid(pid) for pid in [master.pid, after_partial.pid, *frame_guards]]
                require(os.getpgid(partial.pid) == partial.pid and partial.pid not in groups,
                        "the partial-frame client shared a process group with the master, waiter or guards")
                no_fallback()
                canceled_at = time.monotonic()
                first_wait = float(frame_waits.read_text().splitlines()[0])
                require(first_wait - (canceled_at - partial_started) > 5,
                        "the partial-frame read budget was too short to distinguish cancellation")
                handoff_deadline = canceled_at + 3
                stop(partial)
            else:
                try:
                    partial_status = partial.wait(timeout=max(0, partial_started + 4 - time.monotonic()))
                except subprocess.TimeoutExpired as error:
                    raise RuntimeError("the incomplete SSH payload did not honor its read deadline") from error
                partial_elapsed = time.monotonic() - partial_started
                require(partial_status == 124, "the incomplete payload did not time out before admission")
                require(b"SSH helper timed out reading the input frame" in partial.stderr.read().splitlines(),
                        "the incomplete payload lost its frame timeout diagnostic")
                handoff_deadline = time.monotonic() + 4

            try:
                successor_status = after_partial.wait(timeout=max(0, handoff_deadline - time.monotonic()))
            except subprocess.TimeoutExpired as error:
                raise RuntimeError(f"{case} did not release the occupied slot for its waiter") from error
            if cancel:
                require(partial.returncode == -signal.SIGKILL, "the selected partial-frame client was not canceled")
            require(partial.stdout.read() == b"", "the incomplete payload was admitted")
            require(successor_status == 0 and after_partial.stdout.read() == ADMITTED + expected_output,
                    "the partial-frame waiter did not complete with exact output")
            wait_for(lambda: not any(alive(pid) for pid in frame_guards), "a partial-frame guard survived",
                     seconds=max(0, handoff_deadline - time.monotonic()) if cancel else 6)
            if cancel:
                partial_elapsed = time.monotonic() - canceled_at
                require(partial_elapsed < 3, "partial-frame cancellation did not finish within its observation bound")
            require(not partial.stdin.closed and not after_partial.stdin.closed
                    and not (root / f"{case}-payload-started").exists(),
                    "the incomplete payload case changed a lease or launched its command")
            final_slot = slot.stat()
            require((final_slot.st_dev, final_slot.st_ino) == (initial_slot.st_dev, initial_slot.st_ino),
                    "the partial-frame waiter replaced the slot")
            require(master_is_ready(master, control), "the incomplete payload stopped or replaced the master")
            no_fallback()
            if cancel:
                print(f"PASS canceling a client mid-frame released its slot after {partial_elapsed:.2f} s. "
                      "Both writers stayed open, and the waiter used the original master and lock.")
            else:
                print(f"PASS an incomplete SSH payload returned 124 after {partial_elapsed:.2f} s with both inputs "
                      "open. The waiter used the original master and lock.")

        memory_input = b"payload after memory recovery\n"
        waiting_memory = request(mux, "memory-hold", memory_input)
        early_payload = root / "memory-payload-early"
        marker = read_memory_marker(waiting_memory)
        if marker.startswith(ADMITTED):
            wait_for(early_payload.exists, "memory admission returned without an early payload receipt", seconds=2)
            raise RuntimeError("memory payload started before synthetic memory recovery")
        require(marker == MEMORY_PENDING, "the memory channel did not enter pending admission")
        observations = root / "memory-hold-observed"
        require("1" in observations.read_text().splitlines(), "the guard did not observe the low-memory report")
        memory_waiter = request(mux, "memory-next")
        wait_for_busy_slot(memory_waiter, "memory-next")
        memory_slot = tuple(map(int, (root / "memory-next-slot").read_text().split()))
        require(memory_slot == (initial_slot.st_dev, initial_slot.st_ino),
                "the memory waiter used a different lock descriptor")
        memory_started = root / "memory-payload-started"
        require(not memory_started.exists(), "memory payload started before synthetic memory recovery")
        no_fallback()
        (root / "memory-hold-available").touch()
        require(waiting_memory.wait(timeout=5) == 0, "the memory channel did not complete after recovery")
        require(waiting_memory.stdout.read() == ADMITTED + memory_input,
                "memory recovery did not produce one admission and the original payload")
        require("32768" in observations.read_text().splitlines() and memory_started.exists() and not early_payload.exists(),
                "the worker did not start after observing the sufficient-memory report")
        require(memory_waiter.wait(timeout=4) == 0, "the waiting channel did not acquire the memory holder's slot")
        require(memory_waiter.stdout.read() == ADMITTED + b"memory waiter ran\n",
                "the memory waiter did not complete on the live master")
        require(not waiting_memory.stdin.closed and not memory_waiter.stdin.closed,
                "the verifier closed a memory channel's input lease early")
        reused = slot.stat()
        require((reused.st_dev, reused.st_ino) == memory_slot, "memory recovery replaced the slot")
        require(master_is_ready(master, control), "memory recovery stopped or replaced the shared master")
        no_fallback()
        print("PASS low memory held one slot without starting a worker; recovery admitted the payload and its waiter.")

        canceled_memory = request(mux, "memory-cancel")
        require(read_memory_marker(canceled_memory) == MEMORY_PENDING,
                "the canceled memory channel did not reach pending admission")
        require("1" in (root / "memory-cancel-observed").read_text().splitlines(),
                "the canceled guard did not observe the low-memory report")
        cancel_guard = int((root / "guard-memory-cancel").read_text())
        after_cancel = request(mux, "memory-cancel-next")
        wait_for_busy_slot(after_cancel, "memory-cancel-next")
        cancel_slot = tuple(map(int, (root / "memory-cancel-next-slot").read_text().split()))
        require(cancel_slot == (initial_slot.st_dev, initial_slot.st_ino),
                "the cancellation waiter used a different lock descriptor")
        canceled_payload = root / "canceled-memory-payload"
        require(canceled_memory.poll() is None and not canceled_payload.exists(),
                "the first memory channel exited or started its worker before cancellation")
        live_groups = [os.getpgid(pid) for pid in (master.pid, after_cancel.pid, cancel_guard)]
        require(os.getpgid(canceled_memory.pid) == canceled_memory.pid and canceled_memory.pid not in live_groups,
                "the canceled client shared a process group with a live channel")
        no_fallback()
        stop(canceled_memory)
        marker = read_memory_marker(after_cancel, "memory waiter did not acquire the slot after client exit")
        require(marker == MEMORY_PENDING, "the memory waiter did not acquire the slot while memory was low")
        require("1" in (root / "memory-cancel-next-observed").read_text().splitlines(),
                "the memory waiter did not observe the low-memory report")
        wait_for(lambda: not alive(cancel_guard), "the canceled low-memory guard survived", seconds=3)
        require(not canceled_payload.exists(), "the canceled memory payload started")
        (root / "memory-cancel-next-available").touch()
        require(after_cancel.wait(timeout=4) == 0, "the memory cancellation waiter did not complete after recovery")
        require(after_cancel.stdout.read() == ADMITTED + b"memory cancellation waiter ran\n",
                "memory recovery lost the cancellation waiter's output")
        require(not after_cancel.stdin.closed and not canceled_payload.exists(),
                "the waiter lost its input lease or the canceled memory payload started")
        reused = slot.stat()
        require((reused.st_dev, reused.st_ino) == cancel_slot, "the memory cancellation replaced the slot")
        require(master_is_ready(master, control), "memory cancellation stopped or replaced the shared master")
        no_fallback()
        print("PASS canceling a low-memory channel released the slot before recovery; only the waiter ran.")

        expiring_memory = request(mux, "memory-expire")
        require(read_memory_marker(expiring_memory) == MEMORY_PENDING,
                "the expiring memory channel did not reach pending admission")
        require("1" in (root / "memory-expire-observed").read_text().splitlines(),
                "the expiring guard did not observe the low-memory report")
        expired_guard = int((root / "guard-memory-expire").read_text())
        after_expiry = request(mux, "memory-expire-next")
        wait_for_busy_slot(after_expiry, "memory-expire-next")
        expiry_slot = tuple(map(int, (root / "memory-expire-next-slot").read_text().split()))
        require(expiry_slot == (initial_slot.st_dev, initial_slot.st_ino),
                "the expiry waiter used a different lock descriptor")
        expired_payload = root / "expired-memory-payload"
        require(expiring_memory.poll() is None and not expired_payload.exists(),
                "the first memory channel exited or started its worker before expiry")
        require(expiring_memory.wait(timeout=6) == 125, "the expired memory channel lost its exit status")
        expiry_output = expiring_memory.stdout.read()
        require(b"waiting for 512 MiB available memory" in expiring_memory.stderr.read(),
                "the expired memory channel did not report the memory shortage on stderr")
        require(read_memory_marker(after_expiry) == MEMORY_PENDING,
                "the expiry waiter did not acquire the slot while memory was low")
        require("1" in (root / "memory-expire-next-observed").read_text().splitlines(),
                "the expiry waiter did not observe the low-memory report")
        wait_for(lambda: not alive(expired_guard), "the expired low-memory guard survived", seconds=3)
        require(not expired_payload.exists(), "the expired memory payload started")
        (root / "memory-expire-next-available").touch()
        require(after_expiry.wait(timeout=4) == 0, "the memory expiry waiter did not complete after recovery")
        require(after_expiry.stdout.read() == ADMITTED + b"memory expiry waiter ran\n",
                "memory recovery lost the expiry waiter's output")
        require(not expiring_memory.stdin.closed and not after_expiry.stdin.closed,
                "the verifier closed a memory expiry channel's input lease early")
        reused = slot.stat()
        require((reused.st_dev, reused.st_ino) == expiry_slot, "memory expiry replaced the slot")
        require(master_is_ready(master, control), "memory expiry stopped or replaced the shared master")
        no_fallback()
        require(expiry_output == MEMORY_WAIT, "the expired memory channel lost its exact wait marker")
        print("PASS low-memory expiry returned 125 and the wait marker; the original slot went to its waiter.")

        queue_driver = start_driver("queue", mux)
        ready, _, _ = select.select([listener, queue_driver.stdout], [], [], 8)
        require(listener not in ready, "a queued mux client opened another TCP connection")
        require(queue_driver.stdout in ready, "the host queue did not finish")
        queue_proof = driver_receipt(queue_driver)
        require(queue_proof == {"output": [
            (ADMITTED + b"queue holder released\n").decode("ascii"),
            (ADMITTED + b"queued survivor ran\n").decode("ascii"),
        ], "canceled": 256, "cooldown": 0}, "unexpected host queue saturation receipt")
        require(not (root / "guard-queue-canceled").exists() and not (root / "canceled-queue-payload").exists(),
                "the canceled request reached the server")
        queue_pids = [int((root / name).read_text()) for name in ("guard-queue-hold", "queue-worker", "guard-queue-next")]
        wait_for(lambda: not any(alive(pid) for pid in queue_pids), "an admitted queue process survived completion")
        require(master_is_ready(master, control), "the host queue replaced the shared master")
        queue_slot = slot.stat()
        require((queue_slot.st_dev, queue_slot.st_ino) == (initial_slot.st_dev, initial_slot.st_ino),
                "the saturated host queue used a different helper slot")
        no_fallback()
        print("PASS one live SSH client held 256 waiters; overflow started no cooldown. Cancellation freed a "
              "slot for the retry, and only the holder and retry reached the original master and helper slot.")

        first = request(mux, "hold")
        wait_for(lambda: receipt_from(first, root / "workers"), "guarded worker and descendant did not start")
        held_slot = slot.stat()
        workers = list(map(int, (root / "workers").read_text().split()))
        first_guard = int((root / "guard-hold").read_text())
        busy = request(mux, "busy")
        wait_for_busy_slot(busy, "busy")
        require(first.poll() is None and busy.poll() is None, "one of the two leased channels exited early")
        no_fallback()
        print("PASS one real SSH master served both channels, with the second waiting on the helper slot.")

        busy_guard = int((root / "guard-busy").read_text())
        second_control = ["-S", str(root / "m2")]
        second_master = launch([*wrapped, *client, *second_control, "-MN", "-o", "ControlMaster=yes", *address],
                               stdin=subprocess.DEVNULL, stdout=service_log, stderr=service_log)
        with accept_peer() as connection:
            serve(connection)
        wait_for(lambda: master_is_ready(second_master, second_control), "the independent master did not become ready")
        require(master_is_ready(master, control) and os.getpgid(master.pid) != os.getpgid(second_master.pid),
                "both independent masters were not live in separate groups")
        second_mux = [*client, *second_control, "-o", "ControlMaster=no", "-o", "ProxyCommand=false", *address]
        cross_waiter = request(second_mux, "cross-master-next")
        cross_lock = root / "lock-cross-master-next"
        cross_overlap = root / "cross-master-overlap"
        cross_payload = root / "cross-master-payload"

        def cross_waits():
            require(not cross_overlap.exists() and not cross_payload.exists(),
                    "the independent master reached its payload while the original worker was live")
            return receipt_from(cross_waiter, cross_lock) and "75" in cross_lock.read_text().splitlines()

        wait_for(cross_waits, "the independent mux command did not contend for the slot", seconds=3)
        require((root / "cross-master-next-slot").read_text().strip() == f"{held_slot.st_dev} {held_slot.st_ino}",
                "the independent mux command did not wait on the original lock descriptor")
        cross_guard = int((root / "guard-cross-master-next").read_text())
        no_fallback()
        require(cross_waits() and slot_is_held(slot) and all(alive(pid) for pid in [first_guard, *workers])
                and not (root / "busy-launched").exists(), "the original holder did not retain the slot before master loss")

        stop(master)
        wait_for(lambda: not any(alive(pid) for pid in [first_guard, busy_guard, *workers]),
                 "a guarded process survived loss of the SSH master", seconds=7)
        require(not (root / "busy-launched").exists(), "the abandoned queued command ran")
        require(cross_waiter.wait(timeout=4) == 0
                and cross_waiter.stdout.read() == ADMITTED + b"independent master took the slot\n"
                and cross_payload.exists() and not cross_overlap.exists(),
                "the independent waiter did not complete after the retired worker was reaped")
        require(not cross_waiter.stdin.closed and master_is_ready(second_master, second_control),
                "handoff replaced the independent master or closed the waiting input")
        reused = slot.stat()
        require((reused.st_dev, reused.st_ino) == (held_slot.st_dev, held_slot.st_ino),
                "the independent waiter replaced the helper slot")
        wait_for(lambda: not alive(cross_guard), "the independent helper guard survived completion")
        no_fallback()
        stop(second_master)
        print("PASS two independent SSH masters shared one helper slot. The second master served its waiter "
              "after the first worker exited, with no additional TCP connection.")

        failed = subprocess.run([*wrapped, *mux, "fresh"], input=b"0\n", capture_output=True, env=env, timeout=4)
        require(failed.returncode != 0 and not (root / "guard-fresh").exists(),
                "a client without its master ran another remote command")
        no_fallback()
        print("PASS master loss stopped the guard, worker and descendant. Its mux could not open a new connection.")

        recovery = start_driver("recovery", [*client, "-S", str(root / "r"), "-o", "ControlMaster=yes",
                                             "-o", "ControlPersist=no", *address])

        def accept_recovery_peer():
            ready, _, _ = select.select([listener, recovery.stdout], [], [], 6)
            if recovery.stdout in ready:
                driver_receipt(recovery)
            require(listener in ready, "the recovery driver opened no connection after cooldown")
            return accept_peer()

        with accept_peer():
            pass  # Close the connection before starting sshd so OpenSSH reports a handshake failure.
        first_drop = time.monotonic()
        with accept_recovery_peer():
            first_delay = time.monotonic() - first_drop
            require(first_delay >= .95, "the second TCP dial bypassed the one-second cooldown")
            report = root / "duplicate-failure-reported"
            require(report.is_file(), "the second dial arrived before the duplicate failure report")
            require(first_delay < 1.8, "a duplicate failure report prolonged the first TCP cooldown")
            remaining = json.loads(report.read_text())
            require(0 < remaining["after"] <= remaining["before"] < 1000,
                    "the duplicate failure report changed the active retry deadline")
            (root / "shared-failure-accepted").touch()
            wait_for(lambda: receipt_from(recovery, root / "shared-failure-detached"),
                     "the subscriber did not detach while the failing handshake was held", seconds=1.5)
            no_fallback()
            require(not (root / "guard-fresh").exists(), "the failed handshake reached the guard")
        second_drop = time.monotonic()
        with accept_recovery_peer() as connection:
            second_delay = time.monotonic() - second_drop
            require(second_delay >= 1.95, "the third TCP dial bypassed the two-second cooldown")
            (root / "replacement-accepted").touch()
            wait_for(lambda: receipt_from(recovery, root / "replacement-subscriber-detached"),
                     "the live subscriber did not detach while the replacement handshake was held", seconds=1.5)
            require(not (root / "guard-fresh").exists(), "the replacement reached the guard before detachment")
            serve(connection)
        with accept_recovery_peer():
            recovered_slot = slot.stat()
            require((held_slot.st_dev, held_slot.st_ino) == (recovered_slot.st_dev, recovered_slot.st_ino),
                    "the shared replacement used a different slot file")
            # Drop one more connection before its handshake.
        reset_drop = time.monotonic()
        with accept_recovery_peer() as connection:
            reset_delay = time.monotonic() - reset_drop
            require(.95 <= reset_delay < 2.75, "the first cooldown after recovery did not reset to one second")
            require(not (root / "guard-reset").exists(), "the failed post-recovery dial reached the guard")
            serve(connection)
        receipt = driver_receipt(recovery)
        expected_output = (ADMITTED + b"replacement acquired slot\n").decode("ascii")
        reset_output = (ADMITTED + b"post-recovery retry acquired slot\n").decode("ascii")
        require(receipt == {"outputs": [expected_output] * 3, "resetOutput": reset_output,
                            "dials": 5, "blocked": [4, 4, 4], "failedShared": 3,
                            "detached": 1, "shared": 4},
                "unexpected reconnect verifier receipt")
        reused_slot = slot.stat()
        require((held_slot.st_dev, held_slot.st_ino) == (reused_slot.st_dev, reused_slot.st_ino),
                "the post-recovery retry used a different slot file")
        recovery_guards = [int((root / f"guard-{name}").read_text()) for name in ("fresh", "reset")]
        wait_for(lambda: not any(alive(pid) for pid in recovery_guards),
                 "a recovery guard survived command completion")
        no_fallback()
        print(f"PASS successive failed handshakes delayed the next TCP dials by {first_delay * 1000:.0f} "
              f"and {second_delay * 1000:.0f} ms. The duplicate report kept the first deadline. "
              "Eight early retries opened no connection. One subscriber detached during the second "
              "failed handshake, and three received the same status-255 failure from one dial. "
              "One subscriber detached during the replacement handshake, and three completed on one dial.")
        print(f"PASS confirmed SSH recovery reset the next TCP cooldown to {reset_delay * 1000:.0f} ms. "
              "Four early retries opened no connection, and the next command reused the original slot.")

        retirement = start_driver("retirement", [*client, "-S", str(root / "t"), "-o", "ControlMaster=yes",
                                                  "-o", "ControlPersist=no", *address])

        def observe_held_teardown():
            ready, _, _ = select.select([listener, retirement.stdout], [], [], .25)
            require(listener not in ready, "a replacement TCP dial started before teardown was released")
            if retirement.stdout in ready:
                driver_receipt(retirement)
                raise RuntimeError("the retirement driver exited before teardown was released")

        with accept_peer() as connection:
            (root / "retirement-accepted").touch()
            wait_for(lambda: receipt_from(retirement, root / "retirement-ready")
                             and receipt_from(retirement, root / "retirement-reopen-requested"),
                     "the fixture did not reach teardown with the replacement requested", seconds=3)
            deadline = time.monotonic() + 1
            while True:
                remaining = deadline - time.monotonic()
                require(remaining > 0, "the retired SSH socket did not reach EOF")
                connection.settimeout(remaining)
                if not connection.recv(256):
                    break
            require(not (root / "guard-retire").exists() and not (root / "retired-payload").exists(),
                    "the retiring startup reached the remote payload")
            observe_held_teardown()
        (root / "retirement-repeat-close").touch()
        wait_for(lambda: receipt_from(retirement, root / "retirement-repeat-close-returned"),
                 "the repeated close did not return while teardown was held", seconds=1.5)
        wait_for(lambda: receipt_from(retirement, root / "retirement-final-open-requested"),
                 "repeated close did not cancel the queued reopen before teardown release", seconds=1.5)
        observe_held_teardown()
        (root / "retirement-release").touch()
        with accept_peer() as connection:
            serve(connection)
        receipt = driver_receipt(retirement)
        require(receipt == {"output": (ADMITTED + b"retirement replacement acquired slot\n").decode("ascii"),
                            "retired": True, "canceledQueued": True, "dials": 2},
                "unexpected retirement verifier receipt")
        retired_slot = slot.stat()
        require((retired_slot.st_dev, retired_slot.st_ino) == (held_slot.st_dev, held_slot.st_ino),
                "the retirement replacement used a different helper slot")
        replacement_guard = int((root / "guard-retire-next").read_text())
        wait_for(lambda: not alive(replacement_guard), "the retirement replacement guard survived completion")
        no_fallback()
        print("PASS repeated close canceled a queued reopen during held teardown. The first SSH socket "
              "reached EOF and one final dial reused the original helper slot after release.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch", type=Path, help="existing short path for the disposable fixture")
    args = parser.parse_args()
    if sys.platform != "darwin" or os.getuid() == 0:
        parser.error("requires an ordinary macOS user")
    owner = pwd.getpwuid(os.getuid())
    if owner.pw_shell != "/bin/zsh" or Path("/etc/ssh/sshrc").exists():
        parser.error("requires /bin/zsh and no system SSH rc for this isolated fixture")
    with tempfile.TemporaryDirectory(prefix="mux-", dir=args.scratch.resolve(strict=True)) as tmp:
        run(Path(tmp), owner)


if __name__ == "__main__":
    main()
