# Desktop SSH resource limits (v0.9.0)

Desktop now shares compatible SSH transports across profiles and queues startup
checks. The [release notes](release-notes-v0.9.0.md) describe the memory/latency
tradeoff and consolidate v0.8.46–.73.

## Connection status in Desktop

The gateway picker shows when a registered SSH backend is waiting in the SSH
queue, waiting for host memory, starting, connected or disconnected. A
disconnected row shows the reason and when Desktop will retry. If recovery
requires an action, select the saved gateway or use **Reconnect gateway** for
the current one. The Reconnect button keeps keyboard focus while one attempt
runs. A transport cooldown shows when another retry is available. The picker
clears that time when the cooldown expires, even without a status update.
Desktop publishes the transport's remaining cooldown after cleanup, including
zero if cleanup has already used the rest of the interval.
If the wall clock moves backward, the published deadline can add at most
30 seconds of delay to the renderer's retry calculation. The transport
continues to enforce its cooldown on a monotonic clock.
Once a fresh attempt starts, the picker shows startup progress. An active
transport cooldown or a scheduled retry still shows when to expect recovery.
Fresh shared SSH startup waits one event-loop turn so a canceled caller can
release the last holder before the dial starts. A second live holder can
still use the same flight.

Desktop reuses the current SSH status snapshot for passive reads and replaces
it as admission and startup advance. Opening the gateway picker does not start
a connection.
A stopped renderer observer ignores late pushes. The active observer's pushed
status takes precedence over its initial snapshot.
Disconnecting a profile clears its ready aliases in one snapshot while keeping
queued entries and statuses for other profiles.
The memory-wait update comes from the existing execution guard and is removed
from the helper's output before the output reaches its caller.

## Execution-host memory admission (v0.13.0)

After reading the framed payload, the existing guard observes execution-host
memory before starting heavy work. Linux accepts explicit `MemAvailable`,
including zero; Darwin uses a bounded `vm_stat` free-plus-inactive estimate with
the reported page size. Both treat memory reports above 16 KiB as unknown
before parsing. Below 512 MiB or unknown, the command waits while holding
the existing kernel slot. This threshold is fixed and is not a reservation.
Waiting shares the existing finite command deadline. Expiry has a distinct
`memory-admission` outcome, and the command executor leaves the next attempt
to its caller.
The Mac companion test holds the slot under modeled low memory. A second
launcher times out before starting Python, and a fresh launcher can use the
slot after the first lease closes.
The input frame must arrive within the command deadline. A frame timeout uses
the normal command timeout before memory admission begins.
The guard reads the length header in bounded chunks and rejects nondecimal
bytes or a length above 32 MiB as soon as it can tell. It keeps payload
bytes that arrive in the same read and assembles blocks of up to 64 KiB
as input arrives. If two reads complete a block, it joins the two fragments
directly. A block that needs more reads gets a fixed-size buffer. The guard
releases temporary fragments after copying them into that buffer. Where
readv is available, later reads fill it directly. Other systems keep the
copy path. Coalescing keeps the number of writes to the child bounded.
After validating the header, the guard checks for a reported input hangup
before each payload read, including short reads that fill the same block.
It rejects a closed lease even when the pipe still holds frame bytes.
One poll waits for payload input, hangup, or a stop signal through the
wakeup pipe. The header and systems without poll use the existing select
wait.
While reading the frame, it uses nonblocking stdin. If readiness goes stale,
it returns to the same wait under the original deadline. It restores stdin's
original mode when frame intake finishes or fails.
Once the pipe is ready, the guard unblocks its stop and child-exit signals
so a mask inherited from the launcher cannot hide them.
It uses `poll` when a descriptor is outside `select`'s range so high
descriptor numbers do not prevent lease checks or child cleanup.
Both memory parsers check fields without loading a regular-expression module.
Linux loads the subprocess runtime after passing memory admission. Darwin
loads it after a complete frame and an open lease check for the `vm_stat`
probe.
The input lease carries no bytes after the frame. Before and after each
memory observation, the guard checks for EOF, unexpected input or a stop
signal and refuses admission if it detects one. Observer children are
reaped before helper launch and cannot set the helper-completed signal
flag. While the Darwin observer runs, the guard watches its output, the input
lease and stop signals. If the observer closes stdout early, the guard waits
for child exit or lease closure through the existing signal pipe and input.
A disconnect stops and reaps the observer before the slot is released. The
observer has a 200 ms ceiling.
Between memory probes, the guard waits for lease input or a stop signal until
the next probe or command deadline. On Darwin the first retry waits 250 ms.
Later retries wait 500 ms, so sustained pressure starts fewer `vm_stat`
processes. Linux waits 100 ms for the first retry and 250 ms for later
retries to reduce reads of `/proc/meminfo` under sustained pressure. Each new
lease starts with the shorter interval.
The guard checks the lease and attempts each memory status marker without
waiting for stdout. If the pending marker cannot be sent, it tries again
at the next low-memory probe. An expiry with full stdout returns status
125 and reports the memory wait in stderr when available.

One guard-owned first stdout header separates admission expiry from child
output, then is stripped by `SshConnection`. Child exit125 or marker-like output
cannot masquerade as expiry. The guard waits for stdout readiness alongside
the input lease and original deadline before writing the admission header.
If stdout fills before the nonblocking write, the guard returns to that wait.
It restores stdout's blocking flag and rechecks the lease before launch.
Expiry here uses the command timeout. The guard checks again before forwarding
input. If startup fails, including during watcher registration, it drops its
buffered frame before process group cleanup.
It skips delivery when the child watcher already reports an exit or fails
its first check. Cleanup still reaps the child and preserves its exit status
when the watcher confirms completion.
If the stdin feeder thread cannot start, the guard reaps the child, releases
the slot and returns status 125 through its bounded diagnostic path.
Managed detached serves retain their existing
lifetime policy. Head-of-line waiting is intentional. Configurable concurrency,
other update helpers and OS-wide admission remain separate work.

The [new release notes](release-notes-v0.13.0.md) report one modeled-pressure native
Mac case (160.3 to 100.8 MiB peak summed RSS, 0.797 to 2.233 seconds). Its local
session-pipe mocks and held native fixture are not real remote or physical
low-memory proof; a separate run exercises the real Darwin observer. The older
v0.9.0 four-request measurements below remain historical, with a different case.
Do not add percentages across those cases.

## Ownership and admission

A process-lifetime namespace binds each socket to the Electron main process that
owns its holder registry. Profiles in that process share the same master when
host, user, port, key path and effective SSH configuration agree. Separate app
processes retain separate close ownership. Profile-specific backend ownership,
managed-update gates, host-key checks and authentication settings remain intact.

Only explicit establishment may create a master. Mux payload and terminal clients
use `ControlMaster=no` and `ProxyCommand=false`; losing the socket cannot silently
open another connection. OpenSSH otherwise permits normal connection fallback
when a mux socket is unavailable. [OpenSSH configuration reference](https://man.openbsd.org/ssh_config).

Within one Electron main process, the host queue admits one operation at a
time, including master starts, programmatic commands, platform probes, mux
verification and no-mux reachability checks. At most 256 more requests wait
in the host queue and excess requests receive a busy error. Closing a
connection cancels its queued/active work. Aborted establishment flights are
replaced behind the old teardown barrier. Reconnects cancelled while waiting
detach immediately. Failures share a one-to-30-second
exponential cooldown and a usable backend publication resets it.
Failure reports for the same transport during an active cooldown keep the
existing deadline, including reports from overlapping profile startups.
A canceled establishment that fails after a newer healthy result keeps its
original error without restarting the transport's retry delay.
Idle, healthy transport bookkeeping is released.
An establishment refused by a full host queue reports busy without changing
the transport cooldown.
Pending jobs and connection waiters that share a cancellation signal use one
abort listener. Cancellation still reaches it when another listener stops
ordinary event propagation. It dispatches from the existing subscriber set
without copying it. Each subscription ends when its job or wait ends.
Cancellation during listener setup frees the queue entry before publishing
its waiting status. A job that reserves an idle host slot immediately checks for
cancellation before launch without subscribing as a pending job.
Cancellation removes pending jobs without shifting the remaining queue.
Queue draining releases completed request payloads while later jobs run.
If publishing a queued command's starting status cancels the connection,
the command reports cancellation and leaves the reconnect cooldown alone.
Callers waiting on the same connection attempt share one completion
observer. A cancelled caller is removed from that observer immediately.
The observer also handles a source failure when the caller's signal was
already cancelled, including a refusal during reconnect cooldown.

POSIX Desktop processes sharing a private control directory reserve one
master per configured hostname, case-insensitively. Eligible profiles
share their owner's socket. A different authentication identity or app
process receives `host-busy` before starting a mux client and can retry
after the final close. The reservation persists after the launcher exits.
Teardown releases it after the socket disappears from the private directory.
Unconfirmed close preserves the socket and reservation. A crash can
leave the reservation in place until ownership is reconciled. Host
aliases and separate control directories have independent reservations.

The `host-busy` message reports the exact reservation basename for local
diagnosis. Look for that basename in Desktop's private control directory
under the default Hermes home or in the per-user short control directory.
The message covers an active connection and a reservation retained after
interruption. A missing socket, reservation age, or a dead Desktop PID
alone cannot establish that the previous launcher and master are gone.
Recovery still needs proof that neither can create or retain a connection
and that removal targets the same reservation generation.

During orderly quit, bootstrap rollback and forced cleanup join the same
socket teardown. The last holder aborts a pending master start and waits
for the startup client to close before sending one `ssh -O exit`. The
quit deadline remains six seconds plus one second for forced cleanup.

Desktop's in-app relaunch paths now share the SSH teardown used by ordinary
quit. If a managed SSH update or recovery is active, the old app stays open
until it finishes. Then Desktop seals new SSH bootstraps and runs the bounded
SSH and local backend shutdowns in parallel before exiting. Bundle-swap
startup stays parked while this handoff is pending.

An isolated packaged Mac fixture cold-started a named Local profile and
ran the real Desktop restart handler. The supervisor started the replacement
app after the first exited, keeping both launches under the same network
and SSH restrictions. The new renderer reached the same detached gateway.
See [verification](verification.md#packaged-mac-local-cold-start-and-restart)
for the two Local observation windows and the fixture boundaries.

POSIX execution also acquires a remote kernel lock **before starting Python**.
The inherited descriptor reserves the remote home's single helper slot through
actual cleanup, even after the local client has disappeared. Other application
processes/identities therefore cannot overlap the guarded command by reconnecting.
The Mac companion test starts two independent launchers against one kernel slot.
The second encounters the busy lock and verifies that the first helper's process
has been reaped before starting its own work.
GNU `flock` or Darwin `lockf` descriptor mode is required; one empty lock file is
kept and reused, without PID leases or lockfile deletion races. See the
[GNU descriptor example](https://raw.githubusercontent.com/util-linux/util-linux/master/sys-utils/flock.1.adoc)
and [Darwin descriptor implementation](https://raw.githubusercontent.com/apple-oss-distributions/shell_cmds/main/lockf/lockf.c).

The shell requires an absolute `HOME` to locate the helper slot consistently.
Trailing slashes resolve to the same slot as the plain path.
The shell checks existing slot directories without starting `mkdir`.
First use creates missing directories with private permissions.
An installation with a symlinked `~/.hermes` uses one private lock at
`~/.hermes-ssh-state/desktop-ssh/helper-slots-v1/0.lock`. The launcher leaves
the linked data tree alone. A real `~/.hermes` keeps its existing lock path
so older launchers share the same slot. Stop the SSH helpers before moving
the data directory or changing either slot path.
An existing helper lock must be a writable regular file. If a directory on
the selected slot path is a symlink or cannot be prepared, or the lock is
a symlink, is not a regular file or cannot be opened, the shell exits with
status 126 and reports the reason without printing the remote path.
The Python guard verifies the path and inherited descriptor after acquiring it.
The shell checks that `python3` is available on PATH before opening the slot.
If it is missing, the shell reports the requirement and exits with status 127
without holding the slot while stderr drains.

The shell keeps the same lock descriptor through every retry. After acquisition,
the Python guard refuses to start work if the named path points to a different
file. After its first immediate check, GNU `flock` waits on that descriptor
for up to 100 ms per retry. Darwin `lockf` first checks immediately and
again after 100 ms. After another busy result and a 250 ms pause, it can
wait up to one second on the same descriptor while more than two seconds
of budget remain. With less time, it uses 250 ms pauses and then 100 ms
steps when the remaining budget is 250 ms or less. Timed attempts
reserve the full interval even when the lock opens early. The shell times
out if another retry would exhaust the budget. The Python guard uses the
remainder. Lock checks and process startup add elapsed time.

A macOS mux client can close while its server shell is waiting on the slot.
That shell can keep waiting until lock acquisition or timeout. If the shell
acquires the slot, the Python guard checks the input lease before launching
the worker. A native loopback test observed the canceled shell reaching the
lock and exiting without starting its payload.

Desktop quotes the fixed Python guard on first use and reuses that shell
argument. Each request still supplies its own command and timeout.
A stdlib-only Python guard forwards a length-framed stdin payload, then treats the
open session input as a lease. The child receives only its payload followed by
EOF. The feeder releases each block once its write returns, so a slow child
keeps only the current and pending blocks in the guard. On cancellation, the
guard drops pending blocks before signaling the child group. A blocked writer
can still hold its current block. If the child closes stdin early, the feeder
drops pending blocks before closing its writer. A ready
pipe can receive up to `PIPE_BUF` bytes without
starting a feeder thread. If the writer is outside the readiness check's
descriptor range, the guard uses the feeder. Desktop checks the size of text,
Buffers and Uint8Array views before allocating the outbound frame. It writes
UTF-8 text or copies the selected bytes directly into that frame. Session loss,
signals and deadlines stop the owned group
with TERM/KILL and reap the direct child. The unreaped child anchors its
PID/group until cleanup;
normal completion also removes same-group descendants retaining output pipes.
The Mac companion test also disconnects a TERM-resistant group and verifies
that the leader and descendant are gone, stdout reaches EOF, and the slot
can be reacquired.
Signal handlers use plain flags instead of taking thread locks.
When Python provides nonreaping waitid, the guard checks for terminal child
status before treating a notification as exit. On Darwin without waitid,
a kqueue watches for terminal exit without reaping the child. The guard
allocates it before reporting admission. Allocation failure releases the
slot with a diagnostic and no worker launch. The guard
waits for exit readiness alongside stdin and skips watcher reads on
idle lease checks. A stopped child can resume while its input lease
stays open.
Outside Darwin, runtimes without waitid keep the signal-only behavior.

While the helper runs, the guard waits until the command deadline for
input readiness, a signal notification, or Darwin exit readiness. Readable
stdin cancels the lease without a second read. A nonblocking
signal pipe wakes the guard for stop and child notifications. The guard
uses the existing flags and child status to decide what to do after a
wake. During the one-second TERM grace, a working Darwin watcher can
wait for child exit until the remaining grace expires. The guard uses
the signal pipe during TERM grace when nonreaping `waitid` is available.
An interrupted `waitid` gets a short retry. An unexpected status error
disables further `waitid` probes while the guard finishes the TERM grace.
The guard reports caught errors and child watcher errors after reaping
and releasing the slot. It skips stderr that is already unwritable and
writes up to `PIPE_BUF` bytes without buffering when stderr reports ready.
If the write stalls, a 100 ms deadline ends the guard with its original
status. The guard leaves the shared stderr descriptor flags alone.
If the readiness wait fails, the guard proceeds to the final group signal.
An unexpected denial of TERM is reported after cleanup. The guard still
attempts the final group signal.
After an accepted SIGKILL, the guard keeps the slot until the direct child
is reaped, including when the watcher has failed. If the host denies the final
group signal, the guard checks the unreaped child. It tries direct SIGKILL
if no terminal status has been observed. If the host denies that signal too,
the guard waits for the child to exit and keeps the slot busy until reap.
It reports the denial after cleanup. Other fallback paths use short polls.

Managed detached serves retain their own ownership/idle lifecycle. Their launcher
now uses stdlib `setsid` plus HUP-ignore and exec, including on Darwin: `nohup`
alone would leave the serve inside the disposable helper group. The single-command
budget leaves room for the known marker judge/detacher/serve startup chain within
four Python roles. This is admission for Desktop's known entrypoints, **not an
OS-wide process quota** for arbitrary child programs, agent workers or MCP servers.
Windows no-mux admission/cancellation is retained; POSIX group-lifetime acceptance
does not establish equivalent Windows remote cleanup.

## Measured Mac check burst

Four real native `hermes serve --help` requests used the original and patched
production `SshConnection` executors over local session-pipe mocks. No SSH remote,
installed app, provider or model was used. The native interpreter was Hermes PM
Python 3.14.9; the lifetime guard used Apple's Python 3.9.6. Synthetic homes and a
Python audit adapter fenced writes/SQLite to the trial, denied external network
and child-process operations, and passed nine negative controls. That adapter is
not a complete OS sandbox.

| Same four requests | Original executor | Patched executor |
| --- | ---: | ---: |
| Peak summed helper RSS | 340.5 MiB | 100.7 MiB |
| Wall time | 1.192 s | 3.031 s |
| Peak sampled Python count | 4 | 2 |
| Output agreement | identical | identical |
| Surviving test runtime | 0 | 0 |

Peak summed RSS fell **70.4%** in this one paired check burst. Four native helpers
became one native helper plus one lightweight guard at a time. Queueing increases
completion time for concurrent checks. Sampling targeted 15 ms; RSS includes
shared pages, and finite samples are not a continuous hard memory quota. These
numbers do not measure actual SSH latency, gateway idle memory, Linux, Windows,
MCP usage, model tokens or a rebuilt running Hermes.app.

## Validation boundaries

Meaningful initial red: seven behavior failures with one stdin-preservation
control passing. Advisor review added four further failing cases before fixes:
aborted-flight replacement, process namespace, probe admission and marker-gated
detached-serve survival. The current focused cases additionally exercise shared
holder close, cooldown, queue cancellation, invalid/truncated frames, blocked
stdin, TERM-resistant helper/child cleanup, retained output pipes and remote
kernel admission across independent local sessions.

Real OpenSSH was also tested with a fresh config, missing private mux socket and
loopback listener: zero TCP connections and no configured-proxy sentinel. No
other-machine SSH or owner SSH configuration was used.

The [macOS loopback verifier](../scripts/verify_macos_ssh_loopback.py) opens
an isolated OpenSSH master and runs the packaged helper through it. With
a symlinked Hermes home, two channels share the private alternate lock
and complete on that master. The linked data tree stays intact. The verifier
cancels one mux client while a second waits on the same slot. The waiter
checks that the first worker was reaped before starting, and the master
keeps the same PID without opening another TCP connection. A separate
master-loss test stops the guard and its TERM-resistant worker and descendant.
During that test, a deliberately independent loopback master also waits on
the same lock inode. It runs its waiting command after the first master is
stopped and the original worker is reaped. The second master keeps its
original connection, and the retired master's queued command never runs.
The natural-exit case sends 512 KiB with the lease open and observes unread
bytes in the worker pipe. The leader exits while its descendant still
holds the pipes. The mux returns the original status and output. The
waiting channel checks that the leader was reaped before it can run on
the same master and lock inode.
An oversized input header is refused before its newline. The guard exits
with status 125 and a size diagnostic. Both input writers stay open, and
the waiting command takes the original slot and runs on the same master.
The malformed-length case sends decimal digits and a non-digit in separate
guard reads. It verifies status 125 and the invalid-length diagnostic before
newline. Both writers stay open and the waiting command takes the original
slot on the same master.
Another case replaces the slot path in the disposable fixture while a
channel is queued. The waiter keeps the old descriptor and rejects it
after acquisition with status 125. Restoring the original inode lets a
fresh command run through the same master.
A busy-slot case verifies that a waiting command returns status 124
while the holder keeps the lock. The expired command starts no payload.
A successor waits on the same inode and runs after the holder finishes.
The waiter-cancellation case confirms a complete frame reached the waiting
channel before its local client was canceled. After the holder releases the
lock, the canceled frame never runs and an independent successor completes
on the original master and lock. The waiting launcher can stay alive until
the holder releases the lock and still enter the guard without admission.
A second cancellation case keeps the original holder locked through the
waiter's budget. The launcher finishes its timed lock waits and exits
without starting a guard. The successor runs on the same master and lock
after the holder releases it.
An incomplete-payload case observes a real frame read and a wait for
the rest of its body. The guard returns status 124 with both input
writers open, and the waiting command runs on the same master and lock.
A separate case cancels only the first local mux client while its guard
waits for the rest of the frame. Both input writers stay open. The guard
exits before its read deadline, and the waiting command runs on the same
master and lock without admitting the canceled payload.
The memory-admission case feeds a synthetic Darwin memory report through
one native channel. It verifies that low memory keeps the worker stopped
while a second channel waits for the same slot. A sufficient-memory report
admits the original payload and the waiting channel on the same master.
A separate case closes the first channel while memory is still low.
Its guard exits without launching the payload. The waiter acquires
the same slot before its own memory report is raised.
The expiry case leaves both inputs open while the first guard times out.
The mux delivers status 125 and the memory-wait marker. The waiter takes
the original slot while still low and runs after its own report recovers.
The packaged host queue also runs through the native master. One active
command holds 256 waiters. The next request reports a full queue with
zero reconnect cooldown. Canceling one waiter frees room for a retry
while the other 255 are still waiting. Only the holder and retry reach
the same master and helper slot. Shared cancellation uses one listener
and releases it after the pending requests settle.
It checks that a client with a missing master cannot open a new TCP connection,
then routes recovery through the packaged transport. The fixture drops two
real connections before their SSH handshakes and observes the one-second and
two-second cooldowns on the listener. A duplicate report of the first
failure leaves its original retry deadline in place. An already-cancelled
caller and four early retries per failure open no TCP connection. Four
callers subscribe to the second handshake. One detaches while the accepted
socket is held. The other three receive the same status-255 failure from
one client when the socket closes before authentication. The verifier fails
on any unhandled rejection. Four callers share the replacement dial.
One detaches after TCP acceptance and before the SSH handshake.
The other three complete through that process and reuse the same helper slot.
After this success, the fixture marks the same transport healthy and drops
one more handshake. Four early retries are refused. The next TCP dial
follows the one-second cooldown and serves its command using the same slot.
A startup-retirement case holds the initial handshake and requests a
fresh open during teardown. The first client closes and its socket
reaches EOF. A repeated close shares the running teardown and cancels
the queued reopen. The listener sees one final dial after teardown
releases it, and that connection reuses the existing helper slot.

Run with Node 22+ readable from the sandbox, an ordinary macOS account using
`/bin/zsh`, no system SSH rc file, and an existing short scratch path.
This example uses Command Line Tools Python so the guard can read its
interpreter from inside the sandbox.

```sh
/Library/Developer/CommandLineTools/usr/bin/python3 -B scripts/verify_macos_ssh_loopback.py /path/to/short/scratch
```

The fixture passes accepted loopback sockets to `sshd -i`. It gives the client
a private SSH configuration and fences the allowlisted fixture commands
with an isolated home and loopback-only networking. Node command generation
and the transport driver run inside the same fence with a clean environment
and fixture working directory. The driver's SSH children inherit the fence.
Each client waits on a private pipe until the driver records its PID. If the
driver exits first, the pipe closes and the client never dials. After the
driver exits, teardown checks recorded clients against the fixture's exact
known-hosts argument and the driver's process group before stopping them.
Teardown stops the fixture processes and closes their captured pipes
without waiting for buffered input to drain.
If reading a receipt or stopping one process fails, teardown still attempts
the remaining recorded processes and then reports the cleanup failure.
Teardown reads only regular PID receipts. It refuses symbolic links and
opens the receipt without blocking on a pipe.
Keys and files are temporary. This covers OpenSSH, the packaged guard and
the transport's reconnect gate. Desktop's reconnect scheduling, startup
and the Local UI still require the pinned build.

The broader native selection has a pre-existing Mac installer-wrapper ownership
failure reproduced against the exact upstream source/test. That production
predicate was not changed. Its case and a deep-HOME test requiring writes outside
the allowed task root were excluded from the passing scoped run; another skip is
platform-defined. This release does not claim a complete native suite pass.

The exported cumulative patch is checked through reverse/base/reapplication and
all 1,013 before/after target hashes. All unrelated prior target bytes and patch
sections remain exact. Strict whole-patch whitespace reports the same 13 inherited
diagnostics before/after; the ten-path P0 delta and repository diff are clean.
See [verification](verification.md) for final release gates.
