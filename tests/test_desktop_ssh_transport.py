"""Exercise the packaged SSH transport with callbacks that never invoke SSH."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patches/stable-full/0001-stable-full.patch"
TRANSPORT = "apps/desktop/electron/ssh-transport.ts"
BACKEND_STATUS = "apps/desktop/electron/ssh-backend-status.ts"
RENDERER_STATUS = "apps/desktop/src/store/ssh-backend-status.ts"
NODE = shutil.which("node")
PREAMBLE = """
import assert from 'node:assert/strict'
import { getEventListeners } from 'node:events'
import { pathToFileURL } from 'node:url'
const {
  closeSshTransport, markSshTransportHealthy, openSshTransport, queueSshExec,
  recordSshFailure, sshTransportRetryAfterMs, waitForSshTransport
} = await import(pathToFileURL(process.argv[1]))
const host = 'mock-host.invalid'
const token = () => new AbortController()
const superseded = { kind: 'superseded' }
"""


@unittest.skipUnless(NODE, "Node is required for the SSH transport contract")
class DesktopSshTransportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        support = subprocess.run(
            [NODE, "--experimental-strip-types", "-e", ""],
            capture_output=True, timeout=10,
        )
        if support.returncode:
            raise unittest.SkipTest("Node with TypeScript type stripping is required")

        patch = PATCH.read_text(encoding="utf-8")
        _td1 = tempfile.TemporaryDirectory()
        cls.addClassCleanup(_td1.cleanup)
        scratch = Path(_td1.name)

        def write_module(filename, directory=scratch):
            marker = f"diff --git a/{filename} b/{filename}\n"
            section = patch.split(marker, 1)[1].partition("\ndiff --git ")[0]
            source = "\n".join(line[1:] for line in section.splitlines()
                               if line.startswith("+") and not line.startswith("+++ "))
            target = directory / Path(filename).with_suffix(".mts").name
            target.write_text(source + "\n", encoding="utf-8")
            return target

        cls.module = write_module(TRANSPORT)
        cls.status_module = write_module(BACKEND_STATUS)
        renderer = scratch / "renderer"
        atoms = renderer / "node_modules/nanostores"
        atoms.mkdir(parents=True)
        # Exercise the real store without requiring the Desktop dependency tree.
        (atoms / "package.json").write_text('{"main":"index.cjs"}', encoding="utf-8")
        (atoms / "index.cjs").write_text(
            "exports.atom = value => ({ get: () => value, set: next => { value = next } })\n",
            encoding="utf-8",
        )
        cls.renderer_module = write_module(RENDERER_STATUS, renderer)

    def run_probe(self, script, *, expose_gc=False):
        flags = ["--expose-gc"] if expose_gc else []
        result = subprocess.run(
            [NODE, *flags, "--experimental-strip-types", "--input-type=module", "-e",
             PREAMBLE + script, str(self.module), str(self.status_module), str(self.renderer_module)],
            capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_status_snapshot_is_reused_until_registry_changes(self):
        self.run_probe("""
const { createSshBackendStatuses } = await import(pathToFileURL(process.argv[2]))
const published = []
const registry = createSshBackendStatuses(snapshot => published.push(snapshot))
for (let index = 0; index < 127; index++) {
  registry.start(`alias-${index}`, 'work').update({ phase: 'ready' })
}
const stale = registry.start('__proto__', 'default')
const current = registry.start('__proto__', 'default')
current.update({ phase: 'queued' })
const before = registry.snapshot()
const reads = new Set(Array.from({ length: 256 }, () => registry.snapshot()))
assert.equal(reads.size, 1, 'unchanged status reads allocated separate snapshots')
assert.equal(before, published.at(-1))
assert.equal(Object.keys(before).length, 128)
assert.equal(Object.getPrototypeOf(before), Object.prototype)
assert.equal(Object.hasOwn(before, '__proto__'), true)
assert.deepEqual(structuredClone(before).__proto__, { phase: 'queued' })
assert.equal(Object.isFrozen(before), true)

const publishedCount = published.length
stale.cancel()
stale.update({ phase: 'memory-wait' })
current.update({ phase: 'queued' })
registry.clear('missing')
assert.equal(published.length, publishedCount)
assert.equal(registry.snapshot(), before)

const source = { phase: 'ready' }
current.update(source)
const after = registry.snapshot()
source.phase = 'memory-wait'
assert.notEqual(after, before)
assert.equal(after, published.at(-1))
assert.deepEqual(before.__proto__, { phase: 'queued' })
assert.deepEqual(after.__proto__, { phase: 'ready' })
assert.equal(Object.isFrozen(after.__proto__), true)
current.cancel()
assert.equal(Object.hasOwn(registry.snapshot(), '__proto__'), false)
assert.equal(registry.snapshot(), published.at(-1))
""")

    def test_disconnect_status_publishes_one_complete_snapshot(self):
        self.run_probe("""
const { createSshBackendStatuses } = await import(pathToFileURL(process.argv[2]))
const snapshots = []
const registry = createSshBackendStatuses(snapshot => snapshots.push(snapshot))
for (let index = 0; index < 32; index++) {
  registry.start(`alias-${index}`, 'work').update({ phase: 'ready' })
}
registry.start('queued', 'work').update({ phase: 'queued' })
registry.start('other', 'default').update({ phase: 'ready' })
snapshots.length = 0
registry.disconnect('work')
assert.equal(snapshots.length, 1, 'disconnect published partial snapshots')
assert.deepEqual(snapshots[0], { queued: { phase: 'queued' }, other: { phase: 'ready' } })
assert.deepEqual(registry.snapshot(), snapshots[0])
registry.disconnect('work')
registry.disconnect('missing')
assert.equal(snapshots.length, 1)
""")

    def test_disconnect_status_preserves_reentrant_replacement(self):
        self.run_probe("""
const { createSshBackendStatuses } = await import(pathToFileURL(process.argv[2]))
let reopen = false
const observed = []
const registry = createSshBackendStatuses(snapshot => {
  observed.push([snapshot, registry.snapshot()])
  if (reopen) {
    reopen = false
    registry.start('alias', 'work').update({ phase: 'ready' })
  }
})
registry.start('alias', 'work').update({ phase: 'ready' })
registry.start('second', 'work').update({ phase: 'ready' })
reopen = true
registry.disconnect('work')
assert.deepEqual(registry.snapshot(), { alias: { phase: 'ready' } })
assert.ok(observed.every(([published, current]) => published === current))
assert.equal(registry.snapshot(), observed.at(-1)[0])
""")

    def test_immediate_jobs_skip_pending_abort_subscriptions(self):
        self.run_probe("""
const controller = token()
const { signal } = controller
const add = signal.addEventListener.bind(signal)
const remove = signal.removeEventListener.bind(signal)
let added = 0
let removed = 0
signal.addEventListener = (...args) => {
  added++
  return add(...args)
}
signal.removeEventListener = (...args) => {
  removed++
  return remove(...args)
}
for (let index = 0; index < 128; index++) {
  assert.equal(await queueSshExec(host, signal, async () => index,
    () => assert.fail('an immediate job reported waiting')), index)
  await new Promise(resolve => setImmediate(resolve))
}
controller.abort()
await assert.rejects(
  queueSshExec(host, signal, async () => assert.fail('an already cancelled job ran')),
  superseded
)
assert.deepEqual({ added, removed }, { added: 0, removed: 0 })
""")

    def test_abort_after_reserving_a_host_slot_skips_launch(self):
        self.run_probe("""
const controller = token()
const started = []
const progress = []
const cancelled = queueSshExec(host, controller.signal, async () => started.push('cancelled'),
  phase => progress.push(phase))
controller.abort()
const next = queueSshExec(host, token().signal, async () => started.push('next'))
const outcome = await Promise.allSettled([cancelled, next])
assert.equal(outcome[0].status, 'rejected')
assert.equal(outcome[0].reason.kind, superseded.kind)
assert.equal(outcome[1].status, 'fulfilled')
assert.deepEqual(started, ['next'])
assert.deepEqual(progress, [])
""")

    def test_queued_abort_during_listener_registration_releases_capacity(self):
        self.run_probe("""
for (const abortBeforeAttach of [true, false]) {
  const held = Promise.withResolvers()
  const controller = token()
  const { signal } = controller
  const add = signal.addEventListener.bind(signal)
  signal.addEventListener = (...args) => {
    if (abortBeforeAttach) controller.abort()
    add(...args)
    if (!abortBeforeAttach) controller.abort()
  }

  const active = queueSshExec(host, token().signal, () => held.promise)
  const events = []
  const queued = queueSshExec(host, signal, async () => events.push('ran'), phase => events.push(phase))
  let cancelled = false
  const cancellation = assert.rejects(queued, superseded).then(() => { cancelled = true })
  await new Promise(resolve => setImmediate(resolve))
  const beforeRelease = { cancelled, listeners: getEventListeners(signal, 'abort').length }

  const other = token()
  const survivors = Array.from({ length: 256 }, () => queueSshExec(host, other.signal,
    async () => assert.fail('a cancelled survivor ran')))
  const settled = Promise.allSettled(survivors)
  other.abort()
  held.resolve()
  const [outcomes] = await Promise.all([settled, active, cancellation])

  assert.deepEqual(beforeRelease, { cancelled: true, listeners: 0 })
  assert.deepEqual(events, [])
  assert.ok(outcomes.every(result => result.status === 'rejected' && result.reason.kind === 'superseded'),
    'a cancelled entry still occupied pending capacity')
}
""")

    def test_abort_during_starting_report_skips_launch_and_releases_slot(self):
        self.run_probe("""
const held = Promise.withResolvers()
const controller = token()
const progress = []
const started = []
const active = queueSshExec(host, token().signal, async () => {
  started.push('active')
  return held.promise
})
const cancelled = queueSshExec(host, controller.signal, async () => started.push('cancelled'), phase => {
  progress.push(phase)
  if (phase === 'starting') controller.abort()
})
const next = queueSshExec(host, token().signal, async () => started.push('next'))
await Promise.resolve()
assert.deepEqual(started, ['active'])
assert.deepEqual(progress, ['queued'])
held.resolve()
const outcome = await Promise.allSettled([active, cancelled, next])
assert.deepEqual(outcome.map(item => item.status), ['fulfilled', 'rejected', 'fulfilled'])
assert.equal(outcome[1].reason.kind, superseded.kind)
assert.deepEqual(started, ['active', 'next'])
assert.deepEqual(progress, ['queued', 'starting'])
""")

    def test_close_during_throwing_starting_report_does_not_back_off(self):
        self.run_probe("""
Object.defineProperty(performance, 'now', { value: () => 100 })
const held = Promise.withResolvers()
const queued = Promise.withResolvers()
const events = []
let closing
const active = queueSshExec(host, token().signal, () => held.promise)
const retiring = openSshTransport(host, signal =>
  queueSshExec(host, signal, async () => events.push('retired launch'), phase => {
    if (phase === 'queued') queued.resolve()
    if (phase === 'starting') {
      closing = closeSshTransport(host, async () => { events.push('closed') })
      throw new Error('status publication failed during close')
    }
  }))
const outcome = retiring.then(() => 'opened', error => error.kind ?? error.message)
await queued.promise
held.resolve()
const retired = await outcome
await Promise.all([active, closing])
const retryMs = sshTransportRetryAfterMs(host)
const replacement = await openSshTransport(host, signal =>
  queueSshExec(host, signal, async () => { events.push('replacement launch') })
).then(() => 'opened', error => error.kind)
assert.deepEqual({ retired, retryMs, replacement, events }, {
  retired: superseded.kind, retryMs: 0, replacement: 'opened',
  events: ['closed', 'replacement launch']
})
""")

    def test_throwing_starting_report_without_abort_keeps_original_error(self):
        self.run_probe("""
const held = Promise.withResolvers()
const error = new Error('status publication failed')
const active = queueSshExec(host, token().signal, () => held.promise)
const failed = queueSshExec(host, token().signal, async () => assert.fail('failed job ran'), phase => {
  if (phase === 'starting') throw error
})
const rejected = assert.rejects(failed, value => value === error)
const next = queueSshExec(host, token().signal, async () => 'next')
held.resolve()
await Promise.all([active, rejected])
assert.equal(await next, 'next')
""")

    def test_cancelled_running_work_holds_slot_until_it_settles(self):
        self.run_probe("""
const held = Promise.withResolvers()
const controller = token()
const started = []
const active = queueSshExec(host, controller.signal, async () => {
  started.push('active')
  return held.promise
})
await Promise.resolve()
controller.abort()
const next = queueSshExec(host, token().signal, async () => started.push('next'))
await new Promise(resolve => setImmediate(resolve))
assert.deepEqual(started, ['active'])
held.resolve('settled')
assert.equal(await active, 'settled')
await next
assert.deepEqual(started, ['active', 'next'])
""")

    def test_completed_payload_can_collect_while_next_job_runs(self):
        self.run_probe("""
const startPayloadJob = () => {
  const frame = Buffer.alloc(16 * 1024 * 1024, 0x5a)
  const completion = queueSshExec(host, token().signal, async () => frame.at(0))
  return { payload: new WeakRef(frame), completion }
}
const first = startPayloadJob()
const entered = Promise.withResolvers()
const release = Promise.withResolvers()
const second = queueSshExec(host, token().signal, async () => {
  entered.resolve()
  return release.promise
})
assert.equal(await first.completion, 0x5a)
await entered.promise

const payloadIsReachable = async () => {
  for (let turn = 0; turn < 10; turn++) {
    await new Promise(resolve => setImmediate(resolve))
    global.gc()
  }
  return first.payload.deref() !== undefined
}
const reachableWhileBusy = await payloadIsReachable()
release.resolve()
await second
assert.equal(await payloadIsReachable(), false, 'fixture retained its payload after the queue drained')
assert.equal(reachableWhileBusy, false, 'the active queue retained a completed job payload')
""", expose_gc=True)

    def test_pending_jobs_share_one_abort_listener_across_hosts(self):
        self.run_probe("""
const held = Promise.withResolvers()
const controller = token()
const hosts = [host, 'other-host.invalid']
const active = hosts.map(key => queueSshExec(key, token().signal, () => held.promise))
const pending = Array.from({ length: 128 }, (_, index) =>
  queueSshExec(hosts[index % hosts.length], controller.signal, async () => assert.fail('cancelled job launched')))
const listenerCount = getEventListeners(controller.signal, 'abort').length
controller.abort()
const outcomes = await Promise.allSettled(pending)
assert.ok(outcomes.every(outcome => outcome.status === 'rejected' && outcome.reason.kind === superseded.kind))
assert.equal(getEventListeners(controller.signal, 'abort').length, 0)
const next = hosts.map(key => queueSshExec(key, token().signal, async () => key))
held.resolve()
await Promise.all(active)
assert.deepEqual(await Promise.all(next), hosts)
assert.equal(listenerCount, 1)
""")

    def test_pending_abort_listener_is_released_when_last_job_dispatches(self):
        self.run_probe("""
const controller = token()
const held = Promise.withResolvers()
const active = queueSshExec(host, token().signal, () => held.promise)
const first = queueSshExec(host, controller.signal, async () => 'first')
assert.equal(getEventListeners(controller.signal, 'abort').length, 1)
held.resolve()
await active
assert.equal(await first, 'first')
assert.equal(getEventListeners(controller.signal, 'abort').length, 0)
const nextHeld = Promise.withResolvers()
const nextActive = queueSshExec(host, token().signal, () => nextHeld.promise)
const waiting = queueSshExec(host, controller.signal, async () => assert.fail('cancelled job launched'))
assert.equal(getEventListeners(controller.signal, 'abort').length, 1)
controller.abort()
await assert.rejects(waiting, superseded)
nextHeld.resolve()
await nextActive
assert.equal(getEventListeners(controller.signal, 'abort').length, 0)
""")

    def test_abort_group_does_not_retain_its_first_completed_job(self):
        self.run_probe("""
const controller = token()
const gate = Promise.withResolvers()
const active = queueSshExec(host, token().signal, () => gate.promise)
const startPayloadJob = () => {
  const payload = Buffer.alloc(8 * 1024 * 1024, 0x5a)
  const completion = queueSshExec(host, controller.signal, async () => payload.at(0))
  return { payload: new WeakRef(payload), completion }
}
const first = startPayloadJob()
const entered = Promise.withResolvers()
const release = Promise.withResolvers()
const running = queueSshExec(host, controller.signal, () => {
  entered.resolve()
  return release.promise
})
const pending = queueSshExec(host, controller.signal, async () => 'last')
gate.resolve()
await active
assert.equal(await first.completion, 0x5a)
await entered.promise
assert.equal(getEventListeners(controller.signal, 'abort').length, 1)
for (let turn = 0; turn < 10; turn++) {
  await new Promise(resolve => setImmediate(resolve))
  global.gc()
}
const retained = first.payload.deref() !== undefined
release.resolve()
await running
assert.equal(await pending, 'last')
assert.equal(getEventListeners(controller.signal, 'abort').length, 0)
assert.equal(retained, false, 'the shared abort group retained a completed payload')
""", expose_gc=True)

    def test_queue_at_capacity_cancels_without_shifting_survivors(self):
        self.run_probe("""
const held = Promise.withResolvers()
const controller = token()
const started = []
const active = queueSshExec(host, token().signal, () => held.promise)
const survivors = []
const cancelled = []
const progress = []
for (let index = 0; index < 256; index++) {
  const report = phase => progress.push([index, phase])
  if ((index + 1) % 64 === 0) {
    survivors.push(queueSshExec(host, token().signal, async () => started.push(index), report))
  } else {
    cancelled.push(queueSshExec(host, controller.signal, async () => assert.fail('cancelled job ran'), report))
  }
}
const outcomes = Promise.allSettled(cancelled)
await assert.rejects(queueSshExec(host, token().signal, async () => assert.fail('queue exceeded capacity')),
  { kind: 'queue-full' })

const splice = Array.prototype.splice
let shifted = 0
Array.prototype.splice = function (index, count, ...insertions) {
  if (count === 1 && insertions.length === 0 && typeof this[index]?.stopWatchingAbort === 'function') {
    shifted += this.length - index - 1
  }
  return splice.call(this, index, count, ...insertions)
}
try {
  controller.abort()
} finally {
  Array.prototype.splice = splice
}
assert.ok((await outcomes).every(outcome => outcome.status === 'rejected' && outcome.reason.kind === superseded.kind))
const fresh = queueSshExec(host, token().signal, async () => started.push('fresh'))
await Promise.resolve()
assert.deepEqual(started, [], 'cancellation released the occupied slot')
held.resolve()
await Promise.all([active, ...survivors, fresh])
assert.deepEqual(started, [63, 127, 191, 255, 'fresh'])
assert.deepEqual(progress.slice(0, 256), Array.from({ length: 256 }, (_, index) => [index, 'queued']))
assert.deepEqual(progress.slice(256), [63, 127, 191, 255].map(index => [index, 'starting']))
assert.equal(shifted, 0, 'aborting the pending burst shifted queue entries')
""")

    def test_preaborted_transport_waiter_handles_cooldown_rejection(self):
        self.run_probe("""
Object.defineProperty(performance, 'now', { value: () => 100 })
recordSshFailure(host)
const cancelled = token()
cancelled.abort()
const unhandled = []
process.on('unhandledRejection', error => unhandled.push(error.kind))
let dials = 0
const refusal = openSshTransport(host, async () => { dials++ })

await assert.rejects(waitForSshTransport(refusal, cancelled.signal), superseded)
await new Promise(resolve => setImmediate(resolve))
assert.deepEqual(unhandled, [], 'the cancelled caller left the cooldown rejection unhandled')
assert.equal(getEventListeners(cancelled.signal, 'abort').length, 0)

const live = waitForSshTransport(refusal, token().signal)
const [original, observed] = await Promise.allSettled([refusal, live])
assert.equal(original.status, 'rejected')
assert.equal(observed.status, 'rejected')
assert.equal(observed.reason, original.reason)
assert.equal(observed.reason.kind, 'reconnect-backoff')
assert.equal(observed.reason.retryAfterMs, 1000)
assert.equal(sshTransportRetryAfterMs(host), 1000)
assert.equal(dials, 0)
""")

    def test_cancelled_transport_waiters_share_one_pending_reaction(self):
        self.run_probe("""
const dial = Promise.withResolvers()
const then = dial.promise.then.bind(dial.promise)
let subscriptions = 0
dial.promise.then = (...handlers) => {
  subscriptions++
  return then(...handlers)
}
assert.equal(waitForSshTransport(dial.promise), dial.promise)
assert.equal(subscriptions, 0)
const preAborted = token()
preAborted.abort()
await assert.rejects(waitForSshTransport(dial.promise, preAborted.signal), superseded)
assert.equal(subscriptions, 1)
assert.equal(getEventListeners(preAborted.signal, 'abort').length, 0)
for (let count = 0; count < 256; count++) {
  const controller = token()
  const waiting = waitForSshTransport(dial.promise, controller.signal)
  controller.abort()
  await assert.rejects(waiting, superseded)
  assert.equal(getEventListeners(controller.signal, 'abort').length, 0)
}
const active = token()
const waiting = waitForSshTransport(dial.promise, active.signal)
assert.equal(getEventListeners(active.signal, 'abort').length, 1)
assert.equal(subscriptions, 1, 'shared flight accumulated per-waiter promise reactions')
dial.resolve('ready')
assert.equal(await waiting, 'ready')
assert.equal(getEventListeners(active.signal, 'abort').length, 0)
active.abort()
""")

    def test_live_transport_waiters_receive_original_failure_after_other_cancellation(self):
        self.run_probe("""
const dial = Promise.withResolvers()
const cancelled = token()
const first = token()
const second = token()
const abandoned = waitForSshTransport(dial.promise, cancelled.signal)
const left = waitForSshTransport(dial.promise, first.signal)
const right = waitForSshTransport(dial.promise, second.signal)
const failure = new Error('dial failed')
cancelled.abort()
const checked = Promise.all([
  assert.rejects(abandoned, superseded),
  assert.rejects(left, error => error === failure),
  assert.rejects(right, error => error === failure)
])
dial.reject(failure)
await checked
for (const controller of [cancelled, first, second]) {
  assert.equal(getEventListeners(controller.signal, 'abort').length, 0)
}
""")

    def test_shared_transport_waiters_and_queued_jobs_use_one_abort_listener(self):
        self.run_probe("""
const dial = Promise.withResolvers()
const held = Promise.withResolvers()
const controller = token()
const independent = token()
const active = queueSshExec(host, token().signal, () => held.promise)
const waiters = Array.from({ length: 128 }, () => waitForSshTransport(dial.promise, controller.signal))
const queued = Array.from({ length: 32 }, () => queueSshExec(host, controller.signal,
  async () => assert.fail('cancelled job ran')))
const live = waitForSshTransport(dial.promise, independent.signal)
const listenerCount = getEventListeners(controller.signal, 'abort').length
const outcomes = Promise.allSettled([...waiters, ...queued])
const subscriberCount = waiters.length + queued.length
const iterateSet = Set.prototype[Symbol.iterator]
let enumeratedBeforeCancellation = 0
Set.prototype[Symbol.iterator] = function* () {
  const sharedGroup = this.size === subscriberCount
  for (const callback of iterateSet.call(this)) {
    if (sharedGroup && this.size === subscriberCount) enumeratedBeforeCancellation++
    yield callback
  }
}
try {
  controller.abort()
} finally {
  Set.prototype[Symbol.iterator] = iterateSet
}
assert.ok((await outcomes).every(outcome => outcome.status === 'rejected' && outcome.reason.kind === superseded.kind))
assert.equal(getEventListeners(controller.signal, 'abort').length, 0)
assert.equal(getEventListeners(independent.signal, 'abort').length, 1)
dial.resolve('ready')
assert.equal(await live, 'ready')
assert.equal(getEventListeners(independent.signal, 'abort').length, 0)
let nextRan = false
const next = queueSshExec(host, token().signal, async () => { nextRan = true })
await Promise.resolve()
assert.equal(nextRan, false, 'pending cancellation released the active slot')
held.resolve()
await Promise.all([active, next])
assert.equal(nextRan, true)
assert.equal(listenerCount, 1)
assert.ok(enumeratedBeforeCancellation <= 1,
  'abort enumerated ' + enumeratedBeforeCancellation + ' callbacks before cancelling any')
""")

    def test_successful_shared_waiters_preserve_the_remaining_abort_subscription(self):
        self.run_probe("""
const dial = Promise.withResolvers()
const held = Promise.withResolvers()
const controller = token()
const active = queueSshExec(host, token().signal, () => held.promise)
const queued = queueSshExec(host, controller.signal, async () => assert.fail('cancelled job ran'))
const waiters = Array.from({ length: 8 }, () => waitForSshTransport(dial.promise, controller.signal))
const listenerCount = getEventListeners(controller.signal, 'abort').length
dial.resolve('ready')
assert.deepEqual(await Promise.all(waiters), Array(8).fill('ready'))
assert.equal(getEventListeners(controller.signal, 'abort').length, 1)
const rejected = assert.rejects(queued, superseded)
controller.abort()
await rejected
assert.equal(getEventListeners(controller.signal, 'abort').length, 0)
held.resolve()
await active
assert.equal(listenerCount, 1)
""")

    def test_shared_abort_survives_stopped_event_propagation(self):
        self.run_probe("""
const held = Promise.withResolvers()
const dial = Promise.withResolvers()
const controller = token()
const { signal } = controller
signal.addEventListener('abort', event => event.stopImmediatePropagation(), { once: true })
const active = queueSshExec(host, token().signal, () => held.promise)
const queued = queueSshExec(host, signal, async () => assert.fail('cancelled job ran'))
const waiter = waitForSshTransport(dial.promise, signal)
const independent = waitForSshTransport(dial.promise, token().signal)
assert.equal(getEventListeners(signal, 'abort').length, 2)

let observed = false
const results = Promise.allSettled([queued, waiter]).then(values => {
  observed = true
  return values
})
controller.abort()
await new Promise(resolve => setImmediate(resolve))
const beforeRelease = { observed, listeners: getEventListeners(signal, 'abort').length }

held.resolve()
dial.resolve('ready')
const [outcomes, ready] = await Promise.all([results, independent, active])
assert.deepEqual(beforeRelease, { observed: true, listeners: 0 })
assert.ok(outcomes.every(result => result.status === 'rejected' && result.reason.kind === 'superseded'))
assert.equal(ready, 'ready')
""")

    def test_transport_waiter_aborted_during_registration_detaches(self):
        self.run_probe("""
for (const abortBeforeAttach of [true, false]) {
  const dial = Promise.withResolvers()
  const controller = token()
  const signal = controller.signal
  const addListener = signal.addEventListener.bind(signal)
  signal.addEventListener = (...args) => {
    if (abortBeforeAttach) controller.abort()
    addListener(...args)
    if (!abortBeforeAttach) controller.abort()
  }
  await assert.rejects(waitForSshTransport(dial.promise, signal), superseded)
  assert.equal(getEventListeners(signal, 'abort').length, 0)
  const independent = waitForSshTransport(dial.promise, token().signal)
  dial.resolve('ready')
  assert.equal(await independent, 'ready')
}
""")

    def test_failed_queued_status_rejects_without_later_dispatch(self):
        self.run_probe("""
const held = Promise.withResolvers()
const controller = token()
const error = new Error('status publication failed')
const started = []
const active = queueSshExec(host, token().signal, async () => held.promise)
const first = queueSshExec(host, token().signal, async () => started.push('first'))
const rejected = queueSshExec(host, controller.signal, async () => started.push('rejected'), phase => {
  if (phase === 'queued') throw error
})
await assert.rejects(rejected, value => value === error)
const remainingListeners = getEventListeners(controller.signal, 'abort').length
const next = queueSshExec(host, token().signal, async () => started.push('next'))
held.resolve()
await Promise.all([active, first, next])
assert.deepEqual(started, ['first', 'next'])
assert.equal(remainingListeners, 0)
""")

    def test_failed_queued_status_does_not_consume_pending_capacity(self):
        self.run_probe("""
const held = Promise.withResolvers()
const error = new Error('status publication failed')
const active = queueSshExec(host, token().signal, async () => held.promise)
for (let attempt = 0; attempt < 300; attempt++) {
  const rejected = queueSshExec(host, token().signal, async () => assert.fail('rejected job ran'), () => {
    throw error
  })
  await assert.rejects(rejected, value => value === error)
}
const next = queueSshExec(host, token().signal, async () => 'next')
held.resolve()
await active
assert.equal(await next, 'next')
""")

    def test_abort_during_queued_status_keeps_superseded_error_if_report_throws(self):
        self.run_probe("""
const held = Promise.withResolvers()
const controller = token()
const active = queueSshExec(host, token().signal, async () => held.promise)
const rejected = queueSshExec(host, controller.signal, async () => assert.fail('cancelled job ran'), phase => {
  if (phase === 'queued') {
    controller.abort()
    throw new Error('status publication failed')
  }
})
await assert.rejects(rejected, superseded)
const next = queueSshExec(host, token().signal, async () => 'next')
held.resolve()
await active
assert.equal(await next, 'next')
""")

    def test_waiting_reconnect_observes_new_cooldown_without_extending_it(self):
        self.run_probe("""
let now = 100
Object.defineProperty(performance, 'now', { value: () => now })
const dialling = Promise.withResolvers()
const result = Promise.withResolvers()
const failure = new Error('the retiring attempt failed')
const retired = openSshTransport(host, signal => {
  dialling.resolve(signal)
  return result.promise
})
const signal = await dialling.promise
const closing = closeSshTransport(host, async () => {})
assert.equal(signal.aborted, true)

const started = []
const open = () => openSshTransport(host, async () => { started.push('dial') })
const waiting = open()
assert.equal(open(), waiting)
const originalFailure = assert.rejects(retired, error => error === failure)
const refusal = assert.rejects(waiting, { kind: 'reconnect-backoff', retryAfterMs: 1000 })
result.reject(failure)
await Promise.all([closing, originalFailure, refusal])

assert.deepEqual(started, [])
assert.equal(sshTransportRetryAfterMs(host), 1000)
now += 999
await assert.rejects(open(), { kind: 'reconnect-backoff', retryAfterMs: 1 })
assert.deepEqual(started, [])
now++
await open()
assert.deepEqual(started, ['dial'])
""")

    def test_cancelled_opener_releases_its_last_holder_before_dial(self):
        self.run_probe("""
const holders = new Set()
const dials = []
const dial = async () => { dials.push(host) }
const open = async caller => {
  holders.add(caller)
  try {
    await waitForSshTransport(openSshTransport(host, dial), caller.signal)
  } catch (error) {
    holders.delete(caller)
    if (!holders.size) await closeSshTransport(host, async () => {})
    throw error
  }
}

const cancelled = token()
cancelled.abort()
await assert.rejects(open(cancelled), superseded)
assert.equal(dials.length, 0, 'the cancelled last holder started a dial')
assert.equal(sshTransportRetryAfterMs(host), 0)

const live = token()
await Promise.all([assert.rejects(open(cancelled), superseded), open(live)])
assert.deepEqual(dials, [host], 'the live holder needs exactly one shared dial')
""")

    def test_retiring_dial_cannot_restore_cooldown_after_recovery(self):
        self.run_probe("""
Object.defineProperty(performance, 'now', { value: () => 100 })
const started = Promise.withResolvers()
const result = Promise.withResolvers()
const failure = new Error('retiring dial failed')
const retired = openSshTransport(host, signal => {
  started.resolve(signal)
  return result.promise
})
const originalFailure = assert.rejects(retired, error => error === failure)
const signal = await started.promise
const events = []
const closing = closeSshTransport(host, async () => { events.push('closed') })
assert.equal(signal.aborted, true)
const replacement = openSshTransport(host, async () => { events.push('replacement dial') })

markSshTransportHealthy(host)
result.reject(failure)
await Promise.all([originalFailure, closing, replacement])
assert.deepEqual(events, ['closed', 'replacement dial'])
assert.equal(sshTransportRetryAfterMs(host), 0)

const liveFailure = new Error('live dial failed')
await assert.rejects(openSshTransport(host, async active => {
  markSshTransportHealthy(host)
  assert.equal(active.aborted, false)
  throw liveFailure
}), error => error === liveFailure)
assert.equal(sshTransportRetryAfterMs(host), 1000, 'a live failure still needs cooldown')
""")

    def test_shared_failure_reports_keep_the_original_reconnect_deadline(self):
        self.run_probe("""
let now = 100
Object.defineProperty(performance, 'now', { value: () => now })
const failure = new Error('dial failed')
const dialTimes = []
const open = (fail = true) => openSshTransport(host, async () => {
  dialTimes.push(now)
  if (fail) throw failure
  markSshTransportHealthy(host)
})

await assert.rejects(open(), error => error === failure)
for (const cooldown of [1000, 2000, 4000, 8000, 16000, 30000, 30000]) {
  const deadline = now + cooldown
  const dials = dialTimes.length
  recordSshFailure(host)
  assert.equal(sshTransportRetryAfterMs(host), cooldown)
  now = deadline - 1
  recordSshFailure(host)
  await assert.rejects(open(), { kind: 'reconnect-backoff', retryAfterMs: 1 })
  assert.equal(dialTimes.length, dials)
  now = deadline
  await assert.rejects(open(), error => error === failure)
  assert.equal(dialTimes.length, dials + 1)
  assert.equal(dialTimes.at(-1), deadline)
}

now += 30000
await open(false)
assert.equal(sshTransportRetryAfterMs(host), 0)
await assert.rejects(open(), error => error === failure)
assert.equal(sshTransportRetryAfterMs(host), 1000)
""")

    def test_status_uses_remaining_transport_cooldown_after_teardown(self):
        self.run_probe("""
const { sshBackendFailure } = await import(pathToFileURL(process.argv[2]))
let elapsed = 0
const wallOrigin = 1_700_000_000_000
Object.defineProperty(performance, 'now', { value: () => elapsed })
Date.now = () => wallOrigin + elapsed

recordSshFailure(host)
const refusal = await openSshTransport(host, async () => assert.fail('dial started in cooldown'))
  .then(() => assert.fail('cooldown did not refuse the dial'), error => error)
assert.equal(refusal.kind, 'reconnect-backoff')
assert.equal(refusal.retryAfterMs, 1000)

const release = Promise.withResolvers()
const closingStarted = Promise.withResolvers()
const teardown = closeSshTransport(host, () => {
  closingStarted.resolve()
  return release.promise
})
const project = () => sshBackendFailure(refusal, sshTransportRetryAfterMs(host))
const disconnected = { phase: 'disconnected', reason: 'reconnect-backoff' }
const published = teardown.then(project)
await closingStarted.promise
elapsed = 750
release.resolve()
assert.deepEqual(await published, { ...disconnected, retryNotBefore: wallOrigin + 1000 })

elapsed = 1500
assert.equal(sshTransportRetryAfterMs(host), 0)
assert.deepEqual(project(), { ...disconnected, retryNotBefore: Date.now() })
assert.deepEqual(sshBackendFailure(refusal), { ...disconnected, retryNotBefore: Date.now() + 1000 })
assert.deepEqual(sshBackendFailure(refusal, Number.NaN), { ...disconnected, retryNotBefore: Date.now() })
assert.deepEqual(sshBackendFailure({ kind: 'timeout' }, 0), { phase: 'disconnected', reason: 'timeout' })

await openSshTransport(host, async () => {})
""")

    def test_retired_ssh_status_observer_cannot_restore_retry_hint(self):
        self.run_probe("""
const { EventEmitter } = await import('node:events')
const { $sshBackendStatuses, observeSshBackendStatuses, sshRetryDelay } =
  await import(pathToFileURL(process.argv[3]))
const channel = new EventEmitter()
const event = 'status'
const oldRead = Promise.withResolvers()
const newRead = Promise.withResolvers()
const observe = read => observeSshBackendStatuses({
  getSshBackendStatuses: () => read.promise,
  onSshBackendStatuses(listener) {
    channel.on(event, listener)
    return () => channel.off(event, listener)
  }
})
Date.now = () => 1_700_000_000_000
const stale = { fixture: { phase: 'disconnected', reason: 'reconnect-backoff',
  retryNotBefore: Date.now() + 20_000 } }
const ready = { fixture: { phase: 'ready' } }
const stopOld = observe(oldRead)
let stopNew

// EventEmitter still delivers to listeners captured for the in-flight event.
channel.prependOnceListener(event, () => {
  stopOld()
  assert.deepEqual($sshBackendStatuses.get(), {})
  stopNew = observe(newRead)
  channel.emit(event, ready)
})
channel.emit(event, stale)
assert.equal(sshRetryDelay('fixture', 250), 250, 'a stopped observer restored a stale retry delay')
assert.equal($sshBackendStatuses.get(), ready)

oldRead.resolve(stale)
newRead.resolve(stale)
await Promise.all([oldRead.promise, newRead.promise])
assert.equal($sshBackendStatuses.get(), ready, 'the pushed status must beat both delayed reads')
stopOld()
assert.equal($sshBackendStatuses.get(), ready, 'repeated cleanup cleared the replacement observer')
stopNew()
assert.deepEqual($sshBackendStatuses.get(), {})
assert.equal(channel.listenerCount(event), 0)
""")

    def test_renderer_retry_bounds_a_wall_clock_rollback(self):
        self.run_probe("""
const { sshBackendFailure } = await import(pathToFileURL(process.argv[2]))
const { $sshBackendStatuses, sshRetryDelay } = await import(pathToFileURL(process.argv[3]))
const origin = 1_700_000_000_000
let wall = origin
let monotonic = 500
Date.now = () => wall
Object.defineProperty(performance, 'now', { value: () => monotonic })

recordSshFailure(host)
const status = sshBackendFailure({ kind: 'reconnect-backoff' }, sshTransportRetryAfterMs(host))
$sshBackendStatuses.set({ fixture: status })
assert.equal(sshRetryDelay('fixture', 250), 1000)
assert.equal(sshRetryDelay('other', 250), 250)

wall -= 3_600_000
const delay = sshRetryDelay('fixture', 250)
assert.equal(delay, 30_000, 'a backward clock jump delayed a retry beyond the transport cap')
assert.equal(sshRetryDelay('fixture', 45_000), 45_000)
await assert.rejects(openSshTransport(host, async () => assert.fail('the transport dialled too early')),
  { kind: 'reconnect-backoff', retryAfterMs: 1000 })

monotonic += delay
let attempts = 0
await openSshTransport(host, async () => { attempts++ })
assert.equal(attempts, 1, 'the scheduled retry did not reach the eligible transport')

wall = origin + 1000
assert.equal(sshRetryDelay('fixture', 250), 250)
wall += 3_600_000
assert.equal(sshRetryDelay('fixture', 250), 250)
""")

    def test_full_local_queue_does_not_extend_transport_backoff(self):
        self.run_probe("""
let now = 100
Object.defineProperty(performance, 'now', { value: () => now })
for (const hadFailure of [false, true]) {
  const key = `${host}:${hadFailure}`
  if (hadFailure) {
    recordSshFailure(key)
    now += 1000
  }
  const release = Promise.withResolvers()
  const controller = token()
  const active = queueSshExec(host, token().signal, () => release.promise)
  const waiting = Array.from({ length: 256 }, () => queueSshExec(host, controller.signal,
    async () => assert.fail('cancelled queue job ran')))
  const outcomes = Promise.allSettled(waiting)
  let dials = 0
  const open = () => openSshTransport(key, signal =>
    queueSshExec(host, signal, async () => { dials++ }))

  await assert.rejects(open(), { kind: 'queue-full' })
  assert.equal(dials, 0)
  const busyDelay = sshTransportRetryAfterMs(key)
  controller.abort()
  assert.ok((await outcomes).every(result => result.status === 'rejected' && result.reason.kind === 'superseded'))
  release.resolve()
  await active
  assert.equal(dials, 0, 'a queue-full refusal retried automatically')
  assert.equal(busyDelay, 0, 'local queue saturation started a transport cooldown')
  await open()
  assert.equal(dials, 1)

  const failure = new Error('dial failed')
  await assert.rejects(openSshTransport(key, async () => { throw failure }), error => error === failure)
  const expectedDelay = hadFailure ? 2000 : 1000
  assert.equal(sshTransportRetryAfterMs(key), expectedDelay)
  await assert.rejects(open(), { kind: 'reconnect-backoff', retryAfterMs: expectedDelay })
  assert.equal(dials, 1)
}
""")

    def test_reconnect_can_start_if_cooldown_expires_behind_teardown(self):
        self.run_probe("""
let now = 100
Object.defineProperty(performance, 'now', { value: () => now })
const release = Promise.withResolvers()
const events = []
const closing = closeSshTransport(host, async () => {
  await release.promise
  events.push('closed')
})
const waiting = openSshTransport(host, async () => { events.push('dial') })
recordSshFailure(host)
assert.equal(sshTransportRetryAfterMs(host), 1000)
now += 1000
release.resolve()
await Promise.all([closing, waiting])
assert.deepEqual(events, ['closed', 'dial'])
""")

    def test_idle_healthy_transport_entries_can_be_collected(self):
        self.run_probe("""
let now = 100
Object.defineProperty(performance, 'now', { value: () => now })
const entries = []
const originalSet = Map.prototype.set
Map.prototype.set = function (key, value) {
  if (typeof key === 'string' && key.startsWith('idle-fixture:')) {
    entries.push([key, new WeakRef(value)])
  }
  return originalSet.call(this, key, value)
}
const retainedFailure = 'idle-fixture:failed'
try {
  for (let index = 0; index < 32; index++) {
    await openSshTransport(`idle-fixture:new-${index}`, async () => {})
    const rescued = `idle-fixture:recovered-${index}`
    recordSshFailure(rescued)
    now += 1000
    if (index % 2 === 0) {
      await openSshTransport(rescued, async () => { markSshTransportHealthy(rescued) })
    } else {
      await openSshTransport(rescued, async () => {})
      markSshTransportHealthy(rescued)
    }
  }
  recordSshFailure(retainedFailure)
} finally {
  Map.prototype.set = originalSet
}
assert.equal(entries.length, 65)
assert.equal(sshTransportRetryAfterMs(retainedFailure), 1000)
now += 1000
for (let turn = 0; turn < 10; turn++) {
  await new Promise(resolve => setImmediate(resolve))
  global.gc()
}
const live = entries.filter(([, reference]) => reference.deref() !== undefined)
assert.equal(live.filter(([key]) => key !== retainedFailure).length, 0, 'idle healthy states stayed reachable')
assert.deepEqual(live.map(([key]) => key), [retainedFailure])
assert.equal(sshTransportRetryAfterMs(retainedFailure), 0)
recordSshFailure(retainedFailure)
assert.equal(sshTransportRetryAfterMs(retainedFailure), 2000)
""", expose_gc=True)

    def test_marking_transport_healthy_does_not_remove_active_teardown(self):
        self.run_probe("""
const release = Promise.withResolvers()
const events = []
recordSshFailure(host)
const closing = closeSshTransport(host, async () => {
  await release.promise
  events.push('closed')
})
markSshTransportHealthy(host)
assert.equal(closeSshTransport(host, async () => assert.fail('duplicate close')), closing)
const following = openSshTransport(host, async () => { events.push('dial') })
await new Promise(resolve => setImmediate(resolve))
assert.deepEqual(events, [])
release.resolve()
await Promise.all([closing, following])
assert.deepEqual(events, ['closed', 'dial'])
""")

    def test_abort_wins_if_waiting_reconnect_is_also_in_cooldown(self):
        self.run_probe("""
Object.defineProperty(performance, 'now', { value: () => 100 })
const release = Promise.withResolvers()
const closing = closeSshTransport(host, () => release.promise)
const waiting = openSshTransport(host, async () => assert.fail('cancelled dial ran'))
recordSshFailure(host)
assert.equal(closeSshTransport(host, async () => assert.fail('duplicate close')), closing)
const cancelled = assert.rejects(waiting, superseded)
release.resolve()
await Promise.all([closing, cancelled])
assert.equal(sshTransportRetryAfterMs(host), 1000)
""")

    def test_cancelled_reopens_settle_before_teardown_finishes(self):
        self.run_probe("""
const oldStarted = Promise.withResolvers()
const stopOld = Promise.withResolvers()
const releaseClose = Promise.withResolvers()
const closeStarted = Promise.withResolvers()
const events = []
const old = openSshTransport(host, () => {
  oldStarted.resolve()
  return stopOld.promise
})
await oldStarted.promise
const closing = closeSshTransport(host, async () => {
  closeStarted.resolve()
  await releaseClose.promise
  events.push('close finished')
})
const originalThen = closing.then.bind(closing)
let subscriptions = 0
closing.then = (...handlers) => {
  subscriptions++
  return originalThen(...handlers)
}
let cancelled = 0
const retired = []
const duplicateClose = () => closeSshTransport(host, async () => assert.fail('duplicate close'))
for (let attempt = 0; attempt < 128; attempt++) {
  const waiting = openSshTransport(host, async () => assert.fail('cancelled dial ran'))
  retired.push(assert.rejects(waiting, superseded).then(() => { cancelled++ }))
  assert.equal(duplicateClose(), closing)
}
const final = openSshTransport(host, async () => { events.push('final dial') })
await new Promise(resolve => setImmediate(resolve))
const beforeRelease = { cancelled, subscriptions }
assert.deepEqual(events, [])
stopOld.resolve()
await Promise.all([old, closeStarted.promise])
await new Promise(resolve => setImmediate(resolve))
assert.deepEqual(events, [])
releaseClose.resolve()
await Promise.all([final, ...retired])
assert.deepEqual(events, ['close finished', 'final dial'])
assert.deepEqual(beforeRelease, { cancelled: 128, subscriptions: 1 })
""")

    def test_reopen_can_dial_after_teardown_rejects(self):
        self.run_probe("""
const release = Promise.withResolvers()
const failure = new Error('close reported a failure')
const events = []
const closing = closeSshTransport(host, async () => {
  await release.promise
  events.push('close settled')
  throw failure
})
const originalFailure = assert.rejects(closing, error => error === failure)
const following = openSshTransport(host, async () => { events.push('dial') })
await new Promise(resolve => setImmediate(resolve))
assert.deepEqual(events, [])
release.resolve()
await Promise.all([originalFailure, following])
assert.deepEqual(events, ['close settled', 'dial'])
""")

    def test_new_teardown_can_cancel_a_reopen_before_its_dial(self):
        self.run_probe("""
const releaseFirst = Promise.withResolvers()
const releaseSecond = Promise.withResolvers()
const secondStarted = Promise.withResolvers()
const events = []
const first = closeSshTransport(host, () => releaseFirst.promise)
const second = first.then(() => closeSshTransport(host, async () => {
  secondStarted.resolve()
  await releaseSecond.promise
  events.push('second close finished')
}))
const supersededDial = openSshTransport(host, async () => assert.fail('superseded dial ran'))
const cancelled = assert.rejects(supersededDial, superseded)
releaseFirst.resolve()
await secondStarted.promise
const final = openSshTransport(host, async () => { events.push('dial') })
await new Promise(resolve => setImmediate(resolve))
assert.deepEqual(events, [])
releaseSecond.resolve()
await Promise.all([cancelled, second, final])
assert.deepEqual(events, ['second close finished', 'dial'])
""")

    def test_reopen_from_abort_listener_waits_for_teardown(self):
        self.run_probe("""
const dialling = Promise.withResolvers()
const finishOld = Promise.withResolvers()
const closingEntered = Promise.withResolvers()
const releaseClose = Promise.withResolvers()
const events = []
let replacement
const old = openSshTransport(host, signal => {
  signal.addEventListener('abort', () => {
    replacement = openSshTransport(host, async () => { events.push('replacement') })
  }, { once: true })
  dialling.resolve()
  return finishOld.promise
})
await dialling.promise
const closing = closeSshTransport(host, async () => {
  events.push('close started')
  closingEntered.resolve()
  await releaseClose.promise
  events.push('close finished')
})
assert.ok(replacement)
finishOld.resolve()
await Promise.all([old, closingEntered.promise])
await new Promise(resolve => setImmediate(resolve))
const whileClosing = [...events]
releaseClose.resolve()
await Promise.all([closing, replacement])
assert.deepEqual(whileClosing, ['close started'])
assert.deepEqual(events, ['close started', 'close finished', 'replacement'])
""")

    def test_close_from_abort_listener_joins_the_original_teardown(self):
        self.run_probe("""
const dialling = Promise.withResolvers()
const finishOld = Promise.withResolvers()
const calls = []
let nested
const old = openSshTransport(host, signal => {
  signal.addEventListener('abort', () => {
    nested = closeSshTransport(host, async () => { calls.push('nested') })
  }, { once: true })
  dialling.resolve()
  return finishOld.promise
})
await dialling.promise
const closing = closeSshTransport(host, async () => { calls.push('original') })
assert.equal(nested, closing)
finishOld.resolve()
await Promise.all([old, closing])
assert.deepEqual(calls, ['original'])
""")
