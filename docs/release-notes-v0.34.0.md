# Hermes Legion v0.34.0 — Bot Monitor

## What you will notice

Open **Bots → Monitor** to see your bots and their current worker observations in
one table. You can scan what is working, its task and step, elapsed time, recorded
tokens/model, recorded cost when available, and the latest recorded issue without
opening every bot card. Search, status filters and column sorting stay local.
Manage team and the existing cards remain available.

**Recent reports** opens that bot's saved task outcomes, completion times and
bounded result/error excerpts. Completed, Error, Recorded stalled, Stopped and
Unknown keep distinct labels. Recorded issues searches the displayed latest
Error/Recorded stalled context; it does not search every historical report body.
**Open chat** uses the selected bot's canonical Bot Chat, including when invoked
from a worker row. It does not open an arbitrary recent side chat.

This batch also keeps model labels readable, makes rows reachable in short
windows, and returns focus to the report trigger after closing its dialog.
Keyboard navigation reaches hidden columns. If roster inventory fails, the last
scoped snapshot keeps its source labels and history, hides current workers, and
disables Open until a successful explicit refresh restores authoritative data.

Missing data remains unavailable. Worker and stored Bot Chat usage stay separate;
recorded amounts have partial coverage and are not added into an invoice. A
configured or recorded model label does not prove the model currently running.
Current worker eligibility remains the bounded existing policy: at most the
newest 20 observations per bot and a 150-second liveness window. This is an
observation dashboard, not an OS process census or a new worker controller.

## Adoption

This is a source kit, not a rebuilt Hermes.app. Apply the consolidated
[stable source kit](stable-full-kit.md) to its pinned upstream base and rebuild
Desktop through the supported [installation path](macos-install-update.md).
Existing adoption/rollback protections still apply. Verification left the
installed app unchanged and did not connect to another machine. First remote
connection and installation both require separate approval.

The bundled agent-desktop source slices are unfinished, explicitly opt-in work
for the next capability set. The default remains `cua`. Status/capture/ref-input
code does not establish runtime input readiness or supported deployment on every
platform. See its [design and native boundary](design-agent-desktop.md#native-capture-and-mutation-runtime-boundary).
No new dependency, default-provider switch or automatic connection is introduced.

## Evidence for this capability set

Separate matching runs establish separate capabilities; no combined passing run
is invented. Responses, timing and usage in these controlled Local fixtures are
simulated. Delegation, file reading, SessionDB/ledger/delivery and canonical query/
navigation use the actual native paths.

| Capability | Native evidence | Boundary |
|---|---|---|
| Failed-read recovery | When the inventory read failed, Monitor kept the last snapshot and disabled Open. Refresh restored access. | The test simulated the failed read. A transport outage remains untested. |
| Progress and Completed report | A worker read a real file. Elapsed time advanced from 17 to 32 seconds, the worker left the active list automatically and the Completed report matched the expected text. | A local fixture supplied the model replies and usage. |
| Error report | The worker entered the Error state and its report matched the expected text. | A local fixture supplied the HTTP 400 response. |
| Stop at 480×620 | Worker search, Working status filtering, elapsed time sorting and keyboard access passed. The authenticated interrupt removed the worker, produced the expected Stopped report and received final acknowledgement. | Wheel and trackpad panning remain untested. |
| Reopen an existing chat | Open displayed the same chat ID, profile and transcript. Both database inventories, messages and API counters stayed unchanged. Navigation made no model call. | The chat already existed. Reopening after an app restart remains untested. |
| Recorded issue search | Accessibility data, screenshots and database records agreed on which errors appeared by default, the retained query, the excerpt and the reset. | The later attempt to open the report timed out. The run stopped without acknowledgement, so the full workflow did not pass. |

The actual component/query/SDK/preload and DB regressions cover rendering,
usage/source selection, canonical identity, recorded outcomes, stale retention,
filter/sort and keyboard focus. The browser geometry check fails before the narrow
wrapper correction and passes after it. These results and patch-section
apply/hash/reverse checks were recorded when their source changed; unchanged
broad suites and all 1120 targets are not rerun for release bookkeeping.
[Detailed results and limits](verification.md), [capability audit](design-bot-monitor.md#release-gate-audit--2026-11-17).

Native live Recorded stalled/Unknown presentation, Error-only report-dialog
filter selection, wheel/trackpad pan, relaunch persistence and spoken screen-reader
behavior remain untested. Production billing, pricing accuracy, paid-provider
behavior, whole-service RAM savings, owner adoption and remote operation are not
established. Earlier failed trials remain failed; source tests do not turn those
failures into native passes.

## Before/after captures

The screenshots are private. They cover the narrow view, worker progress,
recovery after a failed snapshot, reopening a chat and finding a recorded error.
The earlier narrow view came from a failed build and cannot serve as a
controlled performance baseline.
