# Design (option A, not built): serve an owner-linked profile on `/api/pocket/mission-workflows/v1`

Status: DESIGN TEXT ONLY, round 75, corrected in round 77 for REVIEW-41 (named boards, in-process brief budget,
`use_cron_store` trap, profile/room binding, 400 vs 404, owner cookie/loopback). No code. The lead runs an adversarial design review on it
before anyone builds it. Option B (advertise the served profile, `pocket_mission_workflows_profile`)
is built in src `d625ea33ab` and is what ships next.

## Problem

android-next r191: the owner's tablet signs in to profile `tester`; the dashboard on ai serves
profile `default`. Mission-workflows v1 accepts only the served profile (round 66 lead decision,
REVIEW-35 #6): `profile_name` must equal the served profile and the room must exist in the served
profile's session store. Every tablet request therefore answers 404 `not_found`.

Option A would let the routes act on rooms of a profile named in `HERMES_POCKET_LINK_LOCAL_PROFILES`
(the round 18 cross-profile owner link), for the owner only.

## Where each piece of state lives today

| State | Store | Per profile? |
|---|---|---|
| Rooms (`sessions`) | `<profile home>/state.db` | yes |
| Kanban cards, events, runs, `task_try_sets`, `task_proposals` | the current board's `kanban.db` (see "Board isolation": `board=None` resolves per process) | not per profile, but per board |
| `pocket_workflow_receipts`, `pocket_postmortem_briefs` | same board DB | per board |
| Mission schedules | `<profile home>/cron/jobs.json` (`cron.jobs`, anchored at `get_hermes_home()` at import) | yes |
| Brief budget (`BRIEF_PER_HOUR`, shared with Desktop routes of the same process) | module globals in `kanban_postmortem` (in-process; a restart resets it; not shared between processes) | per process |
| Owner list `HERMES_POCKET_OWNER_SUBJECTS`, link vars | unit env of gateway and dashboard | per unit |

So v1 reads one board per process. The room check and schedules are per profile; the board is per process
(current board), which a linked profile may not share.

## What option A would change, per route

Reads (no state change):

- `ideas/list`, `tries/read`, `post-mortems/state`: board reads, unchanged. Only the scope check changes: accept
  `profile_name` = a linked profile and check the room in that profile's `state.db` (opened `mode=ro`, as the
  round 18 chats-list fallback does) with the linked-row predicate (`pocket_owner_link.linked_row` /
  `link_applies`), not "any room of the store".
- `schedules/list`: needs the linked profile's cron store. `cron.jobs.use_cron_store(home)` already exists and
  is the trap: wrapping `kanban_schedules.mission_jobs()` (`list_jobs` -> `load_jobs`) in it WRITES the linked
  profile (`load_jobs` calls `ensure_dirs()`, which creates/chmods its cron and output dirs, and on a malformed
  `jobs.json` takes `_jobs_lock` and rewrites it with `save_jobs`), and `list_jobs` calls `latest_executions`,
  which ignores `use_cron_store` and opens (and may create) the SERVED profile's `cron/executions.db`. A1 needs a
  loader that reads the linked `jobs.json` as a file (`json.load`, size cap, no lock) and never calls
  `load_jobs`, `ensure_dirs` or `latest_executions` (`deploy/live-health.py` already reads it this way).
- `receipt/read`: board read; scope check as above.

Writes (the hard part):

- `ideas/decide` (accept creates a card), `tries/pick` (completes/archives cards), `post-mortems/relaunch`
  (creates a card), `schedules/review` keep/redo (completes a card / creates a redo card): all write the shared
  board, but the cards they touch or create carry `session_id` = a room of the linked profile.
- `post-mortems/brief`: board write (job row) plus a model call billed to the dashboard's profile credentials.
  The hourly budget is in-process: it caps this dashboard process only and a restart resets it.
- `schedules/review` redo: the redo card counts against the schedule's one-open-card rule; the schedule itself
  lives in the linked profile's cron store, whose scheduler is that profile's gateway tick.

## Conflict with the R20 read-only rule

Round 19/20 made linked rooms strictly read-only: "linked rooms stay read-only for every write/kanban/grant-with-write
path" (round 21 negative tests, REVIEW-11 L1, round 22 `read_link`). Option A writes on behalf of a linked room,
so it reverses that rule for five write ops. Two ways to keep the rule:

1. A1 (reads only): serve linked profiles for the four reads and `receipt/read`; every write op on a linked
   room answers 403 `permission_denied` (or a new code `linked_read_only`). Small, keeps R20.
2. A2 (reads + writes): the owner decides the R20 rule no longer applies to mission-workflows writes. Needs an
   explicit owner pick, not a lead pick.

Recommendation: A1 if the owner needs the tablet to see missions now; B (built) already lets the app say which
profile to switch to. A2 only after an owner decision.

## Board isolation

- Named boards: routes pass `board=None`, which `_board_path` resolves to `get_current_board()` of the dashboard
  process (`HERMES_KANBAN_BOARD`, else `<root>/kanban/current`, else `default`). A linked profile whose unit env or
  current file names another board (`board_dir(slug)`) keeps its room's cards there, and `ideas/list`,
  `tries/read`, `post-mortems/state` would read the dashboard's board and answer empty / 404 for a room that has
  cards. `schedules/list` already flags a mission on another board as `results: null` (REVIEW-35 #3); the other
  reads have no such guard. A1 must either resolve the linked room's board (the linked profile's
  `HERMES_KANBAN_BOARD` is a unit env the dashboard cannot read reliably) or declare the limitation: linked rooms
  are served only when the linked profile uses the same current board, else `not_found` (lead pick: declare it).
- Cross-board room id collision: the same `session_id` on two boards is two different rooms' cards; a lookup must
  never merge boards or fall back from one board to another.
- With that limitation A crosses only the session-store boundary.
- `tasks.session_id` carries no profile. A session id that exists in both the served and the linked store is
  ambiguous. Rule (as round 18): an id the served store holds is the served profile's room and is never treated
  as linked.
- Receipts bind (subject, scope, body). The scope must include `profile_name`, so the same `request_id` under two
  profiles cannot replay across them (today it does include it; keep it).
- `profile_name` must equal the profile whose store actually holds the room, in both directions: a request naming
  a linked profile for an id the served store holds answers 404, and a request naming the served profile for a
  linked-only room answers 404. Otherwise one room is addressable under two scope keys (cards are keyed by
  `session_id` only), the same `request_id` replayed with `profile_name` flipped gets a fresh receipt, and only
  the revision fence is left. Cursors bind to `profile_name` too and follow the same rule.

## Threats (each needs a test if built)

1. Forged `profile_name`: a name that fails the profile regex (`_scope`: lowercase, digits, `-`, `_`; so a path,
   `..`, `a/b`, `Tester`) answers 400 `invalid_params` as today; a regex-valid name that is not linked or not on
   disk answers 404. The 400/404 split tells a caller only whether a name is well-formed, not whether it exists;
   among well-formed names, "not linked" and "missing" both answer 404.
2. Non-owner bearer naming a linked profile: 403 at the gate (owner-only) before any store is opened.
   Owner cookie or loopback session (no Authorization header, subject `owner-local`, `mission_rooms` = None =
   any room): `linked('owner-local')` is empty, so the linked-row predicate cannot be evaluated for it. Rule:
   linked profiles are served to an owner BEARER only; a cookie/loopback request naming a linked profile answers
   404. Never treat `rooms=None` as "every room of the linked store" (that would expose hidden and worker rows).
3. A linked room that belongs to another Pocket account in the linked profile (not a local-user room): must not
   pass; the linked branch admits only `uid:`/`local:unowned` rooms, never another account's rooms.
4. Hidden rows and worker/tool/delegate/cron sessions in the linked store: excluded, as round 16.
5. Write smuggling under A1: every write route checks "room is linked" and refuses before the lease is taken,
   so no `pending` receipt is ever written for a refused linked write.
5a. Schedule loader writes: the linked cron store is read as a file only (see `schedules/list`); a test asserts
   the linked profile's cron dir, `jobs.json` mtime and the served `executions.db` are unchanged after a read.
6. Schedule store confusion: reading the linked cron file must not let `schedules/review` act on a job id of the
   served profile with the same id (job ids are random, but the lookup must stay inside the named store).
7. Model cost: under A2, `post-mortems/brief` for a linked room bills the dashboard's profile. The hourly budget
   is in-process (resets on restart, not shared between processes), so it is a soft cap; a durable cap needs a
   board-DB counter (new table or rows in `pocket_postmortem_briefs` counted per hour).
10. Named board mismatch: a linked room whose cards sit on another board answers 404 (declared limitation), never
   an empty 200 that reads as "no missions".
8. Unreadable / missing linked store: 404 for that request, never a 500, never a fallback to the served store.
9. TOCTOU on the link variable: read once per request (as the round 18 readers do).

## Rollback

- A1 adds no table and no column. Rolling back to B32/B33 code returns 404 for linked-profile requests again; no
  data to undo.
- A2 writes cards and receipts in the shared board that are already valid rows for older code (same tables, same
  keys); a rollback leaves them as ordinary cards. No migration.

## Size

- A1: about one scope helper change (`_scope` / `served_room` take a profile), a file-only cron loader, a board
  check, tests for the threats on the reads plus a refusal test per write op. Small/medium.
- A2: A1 plus per-write room/profile plumbing through the lease and receipt paths. Medium, and needs the owner pick.
