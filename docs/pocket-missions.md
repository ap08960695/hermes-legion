# Pocket mission view, mission usage and update channel

Stable-overlay reads for Pocket Home, Mission detail and Local Home. All three
reads are read-only. They make no claim, write, repair, provider call or worker
launch. Pause, Resume, Inbox binding, hand-off delivery records and per-step outputs
are not part of this layer.

## What a mission is

`hermes_cli/kanban_missions.py` reads one room (`tasks.session_id`) of the
default board. Membership comes from durable provenance, never from edge
direction:

- **Triage decomposition.** The root's `decomposed` event lists `child_ids`.
  Only the dispatcher's `decompose_triage_task` writes that event, and `gc_events`
  keeps it. A child whose `created` event says `from_decompose_of` but that no
  kept `decomposed` event names is dropped.
- **Fan-out.** A card whose `created` event names `creator_task_id = M` and
  `creator_run_id = R` joins M's mission only if run R of M, by the profile in
  `created_by`, was open at `created_at`. `kanban_create` and
  `hermes kanban create` stamp the claim only when the worker env's task, run id
  and claim lock all equal M's current live claim, and the env's
  `HERMES_KANBAN_CLAIM_TOKEN` hashes to the run's `claim_token_sha256`
  (`kanban_db_graph.owned_creator`). The owner mints that token when it binds the
  worker (`gateway/session_kanban.py`); only its hash is stored, and the raw token
  lives only in that worker's environment. Delegated descendants never inherit it.
  On the Codex runtime it reaches only the managed `hermes-tools` MCP endpoint, by
  name through Codex's `env_vars` passthrough, never on the command line. Codex's
  own shell commands get it removed (`shell_environment_policy.exclude`, merged with
  the user's top-level excludes). A board
  created before the token existed gains the `task_runs` column on first open. A same-uid process that reads
  `/proc/<pid>/environ` can still replay it (declared residual). Naming another card's id in the env stamps
  nothing, and the card does not inherit that card's room. Inside a worker run
  the CLI refuses `--created-by`; the author is the run's profile. Outside a run
  `--created-by` defaults to the active profile. A worker launched without a
  claim lock creates unstamped cards (one-card missions).
  Claims written before run ids were recorded have no `creator_run_id` key and
  keep the older rule: any run of M by that profile open at `created_at`.
- **Orphaned creator.** A claim whose creator row no longer exists anywhere is
  no claim. The card is its own root, and the mission carries
  `orphaned_creator`. A creator in another room, older than the room window, or
  without the matching run still drops the card.
- **Room chat.** A card the room's own chat agent creates with `kanban_create`
  or `kanban_continue` records `origin: room_chat` and `mission_parents` in its
  `created` event. That happens only when the request-scoped session (not the
  process environment) is the card's room and no worker or delegated context
  exists. `kanban_create` refuses a `session_id` argument: a card's room comes
  only from the chat session or, for a worker, its own card. The mission parents are the
  ACTION's THINK card, the replanned ACTION, the continued card, or the caller's
  `parents`. A card created without parents (Captain fan-out) names the first
  card that same chat turn created in the room. The turn's first card is held in
  request-scoped state that every turn binder resets (`session_context.turn_mission`).
  It has no environment name and is never a model argument. A new turn starts a
  new mission. The card joins its parents' mission when they share the room. A
  join card whose parents lie in two missions starts its own mission instead of
  making both ambiguous. A chat card joins only when its project equals its
  parents' project and its mission root's project (both NULL counts as equal);
  otherwise it starts its own mission, so it is never hidden as a foreign member.
  A chat card or continuation created with no project, workspace kind or
  workspace path takes the one project its mission parents share (for fan-out,
  the turn's first card), but only when every parent is in the same room. An
  explicit `project=""` still means no project.
- **No claim.** A card with no provenance claim is its own one-card mission. This
  matches the earlier board view.

A claim that fails verification, or that names a card outside the room, drops
the card. So does an unreadable `created` payload (oversized or not a JSON
object), which could hide a claim. A dropped card is never a root or a member,
and its title is never returned. `excluded` counts every card of the room
window that is in no mission: dropped cards, cards under them, provenance
cycles and ambiguous joins. A failed claim on an in-room card marks that card's mission
`complete: false` (`unverified_member`). A card claimed into two missions makes
both missions `ambiguous`, and neither lists members.

Members share the root's room. A card with a NULL `project_id` is board-level:
it is in scope for every project of its room and carries `unscoped: true` (on
the mission when the root is board-level, and on each such member). A card with
a project is in scope only for that project. A member from another project is
left out, and the mission is marked `foreign_project_member`. Only reads admit
board-level cards from a project room; card actions keep the exact project. `task_links` supply dependency edges between members
only. For a parent outside the mission:

- a parent in the same room and project sets an opaque `external_dependency: true` on the step;
- any other parent marks the mission `foreign_dependency`, with no ID, title or count.

Only edges between members count toward the 128-edge budget, because anyone
can link outside cards onto a member. Outside parents are read with their own
128-row bound. Past it the mission is marked `dependency_overflow`: waiting
states may be partial, but the mission stays available.

The idempotency-key prefixes `role-step:` and `role-replan:` are reserved:
`create_task` refuses them unless `kanban_role_create` creates the card. This
stops a forged replan key from marking a blocked ACTION `superseded`. `tenant`
is capped at 256 characters.

A role-plan ACTION is `superseded` when a mission member carries that ACTION's
deterministic replan key (`role-replan:` plus the fingerprint of the ACTION ID
and its latest run ID). The role-plan body is not a membership source, because
`body` and `idempotency_key` are model arguments.

**Classes.** Each member has one class, computed from `status`,
`archived_from_status` and `completed_at` (the same finished-step rule as the
board's step progress):

| Class | Source |
| --- | --- |
| `completed` | `done`, archived from `done`, or archived before the skip migration (`legacy_pre_skip`) with a `completed_at` |
| `skipped` | `skipped`, or archived from `skipped` |
| `released` | archived from any other status |
| `superseded` | replanned ACTION |
| `live` | any other status |

The response returns counts per class, never a ratio.

**Stage.** `stage` is the longest path over in-mission edges, starting at 1.
`stage_count` is the highest stage. `current_stage` is the lowest stage that has
a live member.

**Mission state.** The response reports one of these states:

- `stuck_skipped_blocker`: a live member has a skipped parent.
- `waiting`: a live member is blocked.
- `active`: at least one member is live.
- `finished`: no member is live.
- `unavailable`: the mission has a cycle or more than 32 members. No members are returned. More than 128 in-mission edges or more than 16 levels keep the mission available with `budget` in `incomplete_reasons` (anyone can link cards, so links must not take a view down).
- `ambiguous`: a card is claimed into two missions. No members are returned.

**Waiting.** `waiting` is the allowlisted `block_kind` (`needs_input`,
`dependency`, `capability`), `blocked`, or `dependency` for a todo card with an
unsatisfied parent. A worker can declare this value, so clients must not style it
as a Hermes message. A blocked member whose newest stop is `gave_up` (the retry
limit stopped it) reads `blocked` and carries `retry_stopped: true`, even when an
answered `needs_input` kind is still on the card (the board's needs-owner rule).
It is not an open question; the owner's action is Retry, Reassign or Skip.

**Asking age.** A live member in `blocked` or `review` carries `asked_at`
(epoch seconds): the time of the newest event that put it there (`blocked`,
`gave_up` or a `created` event with status `blocked`; `review_requested`, or an
`unblocked`/`promoted` event with status `review`, for review). When a later `unblocked`, `claimed`, `promoted`, `reclaimed`,
`completed`, `changes_requested` or `review_reopened` event exists, the entry
event is stale and `asked_at` is left out. Clients then fall back to the card's
last change. The field carries no arguments or text.

**Activity.** Activity entries carry only the event kind, time and author class.
They never include payload text. Dispatcher kinds (`claimed`, `spawned`,
`promoted`, `dependency_wait`, `timed_out`, `crashed`, `gave_up`, `reclaimed`,
`respawn_guarded`, `rate_limited`, `skipped_nonspawnable`,
`block_loop_detected`) are `hermes`. Kinds a worker can cause (`completed`,
`blocked`, `commented`, `review_requested`, `attention_requested`) are
`worker`. The read drops every other kind.

**Retention.** `gc_events` keeps a `created` event that carries lineage (a
`creator_task_id`, or `origin: room_chat` with `mission_parents`), at one row
per created card, so membership survives the 30-day prune. A kept row is cut
down to its claim and `status`. Workspace, branch, tenant, skills and model
overrides are pruned like any other event. A legacy claim stays legacy, and no
run id is invented. Malformed payloads are pruned as before. Events pruned
before this release are not recovered, so older fan-out cards appear as
one-card missions, and their old missions may still read `complete: true`. That
is the lineage boundary at the deploy date.

The board schema gains a partial index, `idx_events_lineage` on
`task_events(task_id) WHERE kind IN ('created', 'decomposed')`, so lineage
reads skip heartbeat events. It is built once on the first connect after the
upgrade.

## Pocket methods

| Method | Socket | Right | Params |
| --- | --- | --- | --- |
| `pocket.missions.read` | account (forwarded) | room owner | `profile_name`, `time_zone` (IANA) |
| `pocket.mission.view` | scoped ticket, feature `mission` | `mission_read` | `profile_name`, `session_id`, `project_id`, `mission_id` |
| `pocket.mission.usage` | scoped ticket, feature `cost` | `cost_read` | the same four, plus `time_zone` |

**`pocket.missions.read`** lists the caller's rooms with live or recent cards
(at most 16). A room belongs to the caller only when its `sessions.user_id` is the
Pocket account subject, the same rule as `pocket.board.read` and Bots. Rooms that
CLI, TUI or Desktop create over the local control socket carry `uid:<n>` or no
`user_id`, so the rail does not list them; it also needs the room's `cwd` to resolve
its project, and a room without one is left out (with `truncated`). It resolves each room's project the way the scoped issuer does. A
room whose project cannot be resolved is left out, and the response sets
`truncated`. The response lists missions whose root is in the room's project and
that have a live member or a change in the last seven days. Archiving a card counts
as a change at the time of its `archived` event (archiving sets no `completed_at`),
so a mission archived before it finished stays listed for the window as `finished`
with `released` members, like a completed one. A card archived from `done` or
`skipped`, or one that has a `completed_at`, keeps its own end time, so archiving old
finished work does not bring it back. It returns at most 24 missions with no member
titles: live, waiting and stuck missions first, then finished ones, each newest
first. Rooms with a live card are read first, so finished work never pushes a live
mission off the room or mission cap. Local Home `/missions` uses the same order. It also returns seven calendar
days of completed cards in `time_zone`, with day bounds in epoch seconds. DST
days are 23 or 25 hours long.

The read uses one read-only board snapshot under a 3-second deadline and caps the
response at 128 KiB. One room that fails (an interrupted query, an unresolvable
project such as a cwd deeper than 127 parts) is left out and sets `truncated`;
it never fails the whole rail. If the throughput query is interrupted, the rail
still answers with `throughput.complete: false`. A profile with no
`projects.db` yet has no projects: every room resolves to project `null`, the
same rule the scoped issuer uses. One rail read per subject runs at a time; a
second concurrent read gets `unavailable`. Unlike the scoped reads, it does not check the authority
epoch again. It is a room-owner view, like `pocket.board.read`.

**`pocket.mission.view`** returns the mission that contains the granted card,
including an archived root. It includes step titles, observed times, edges and
activity. It shares the cost read's per-subject budget, two-second deadline and
the room and epoch check before and after the board snapshot. The response is
capped at 64 KiB. A dropped card answers `permission_denied`, the same refusal as
a foreign card.

**`pocket.mission.usage`** runs under the existing cost consent. It reads each
finished run from exactly one source:

- **Ledger.** The run's sealed usage-ledger summary, when its nonce matches the
  run's `claimed` event and its fixed root is this mission's root.
- **Observed.** Otherwise, the run's `owner_admitted` marker must bind exactly one
  kanban worker session in the run profile's `state.db`, which is the Work-card
  binding. Totals come from that session's `session_model_usage`.

`input_tokens` excludes cache reads and writes, which have their own counters.
`runs.limited` counts observed runs whose session usage was cut by the reader's
row cap. `before_window` holds runs that ended before the first calendar day:
they are in `totals` and `by_step` but not in `by_day`. A mission with more
than 256 runs answers `unavailable`.
The response breaks totals down per step, per bot (the run profile) and per
calendar day (the run's end).

A session bound to two runs leaves both runs `unattributed`. Open runs are
counted separately. `provider_reported_usd` (provider-recorded) and
`estimated_usd` are never summed together; each is `null` when nothing was
reported. `coverage` is `observed`, `ledger` or `mixed`.

`complete` is `true` only when every run has a sealed summary that is itself
complete. No run qualifies yet; see "Usage ledger" below. Pocket keeps its cost
display off by default.

**Feature flag.** `gateway.ready` and the dashboard advertise
`pocket_missions: "v1"`. Mission detail and usage also need
`pocket_scoped_actions`. An older gateway has neither, so Pocket keeps its
approximate board view. Clients must gate on the flag. On a scoped socket, an
older gateway answers an unknown method with `permission_denied`, not
method-not-found.

View, usage and cost share one budget: one read in flight per room and two per
subject. Pocket must serialise these reads per room.

**What a `cost` ticket covers.** A `cost` ticket names one live card. Usage
returns the whole provenance mission that contains it: every member and its
runs, including archived and board-level (NULL-project) members of the room. Usage
answers `permission_denied` when the target is archived or the mission root is
archived. A `mission` ticket may name an archived card and still opens the
view.

## Desktop

`GET /api/plugins/kanban/missions` returns the missions of up to 32 rooms with
live or recent cards. Cards without a room form one group. `?card=<id>` returns
the mission that contains that card, with titles, edges and activity. Both forms
use the same module and a single read-only snapshot under a 3-second deadline
(503 when interrupted or when the board holds non-numeric times). The list is capped at 24 missions and 128 KiB, with
`truncated` set, and titles are cleaned like Pocket's. "Recent" means since the
first of the last seven calendar days in the optional `time_zone` query (IANA,
default UTC, HTTP 400 when invalid); the desktop sends its own zone. A loopback
or local session sees every room, the same exposure as `/board`. Any other
dashboard account must be the owner (see Owner-only), cookie or bearer, or gets
HTTP 403. The owner's cookie (dashboard login) session sees every room. The
owner's verified account bearer (a Pocket or native-app access token) sees only
rooms whose `sessions.user_id` is its subject, never the room-less group, and
gets 404 for a card outside them. A presented bearer that is not a valid account
bearer sees nothing.

Local Home reads both forms. A mission row shows:

- "Step N of M" with completed and open counts;
- a stage rail coloured by class;
- an expandable step list with names and observed start and finish times.

It falls back to the linked-task view ("Steps unknown" when there are no links)
for an older gateway and for an ambiguous or unavailable mission. A one-card
mission shows "Step 1 of 1" only when the card has no linked-task progress;
otherwise the linked-task progress, which says more, wins.

## Usage ledger (`agent/usage_ledger.py`, opt-in)

Set `HERMES_USAGE_LEDGER=capture` to turn it on. With the gate off nothing
changes: no nonce, no ledger file, no hook import. Each board has one SQLite
file next to it, `usage-ledger.db`, separate from the board and profile
databases.

- **Nonce.** The dispatcher's `claimed` event carries a random
  `accounting_nonce`. A board restore rewinds run IDs, so a stale sealed binding
  never matches a new run.
- **Reservations.** In the dispatcher-owned worker, every main-loop provider call
  (`interruptible_api_call` and its streaming variant) and every auxiliary
  `call_llm` or `async_call_llm` call (MCP sampling included) reserves an attempt
  before it is sent. A daemon thread finalizes the attempt with normalized
  counters and a cost status. The first reservation opens the run's binding.
  A second producer for one run poisons the run.
- **Failure isolation.** Ledger I/O never fails or resends a provider call.
  Writers wait at most 50 ms; on any error the run is latched incomplete.
- **Sealing.** The dispatcher tick seals each run once the board run has ended
  and its producer has drained, or after a 10-minute grace. It fixes the
  mission root once, writes one summary row per run, and compacts the attempt
  rows. A run seals `complete` only when all of these hold:
  - its producer drained cleanly, with no poison;
  - its effective toolsets are on the tool-less allowlist (`kanban`, `todo`,
    `memory`, `clarify`); otherwise the reason is `managed_routes_only`;
  - every attempt finalized with usage;
  - every route is listed in `ENUMERABLE_ROUTES`.
  A toolset change during the run is a completeness flag, not a poison: it seals
  `toolset_changed` only when no attempt was lost. Any loss (an errored call, no
  usage, a busy writer, the attempt cap) seals that loss reason, and the reader
  falls back to observed usage for the run.
- **`ENUMERABLE_ROUTES` is empty.** No route is yet proven to make exactly one
  send per call: SDK retries, Bedrock cache-point resends, stream-to-nonstream
  recovery and auxiliary fallbacks all hide sends. So no real run seals
  complete yet. Adding a route needs that proof.
- **Limits.**
  - 2,048 attempts per run.
  - 64 open bindings and 8,192 open attempts per scope (profile, room, project).
  - A 64 MiB file cap; at the cap the oldest sealed runs are evicted.
  - 30-day retention. A pruned or evicted run becomes unattributed, never zero.
- **Residual risk.** Workers share the ledger's uid. A prompt-injected worker
  can forge or erase ledger rows, but cannot read secrets through it. Authority
  comes from the dispatcher's run record and nonce. There is no separate writer
  uid, unit or file-descriptor credential.

## Pocket update channel

`GET /api/auth/pocket-updates/manifest` and
`GET /api/auth/pocket-updates/apk/{id}` serve the release files from one local
directory, `HERMES_POCKET_UPDATES_DIR`. When it is unset, both routes return
404. The implementation is `hermes_cli/web_server_pocket_updates.py`.

- **Access.** Both routes need the owner's Pocket account bearer and are rate limited.
- **Files.** Each release is a pair of files, `<id>.json` and `<id>.apk`. The
  server opens them by ID only, relative to the directory descriptor, with
  `O_NOFOLLOW`.
- **Limits.** The JSON is capped at 16 KiB and the APK at 128 MiB.
- **Integrity.** The APK's sha256 is checked before its first byte is sent.
- **Optional fields.** `releasedAt` (a `YYYY-MM-DD` date) and `releaseNotes`
  (the full notes, up to 40 plain-text lines of 200 characters). They are
  passed through as written. Every text field (`versionName`, `notes`,
  `releaseNotes`) must be plain text: a control, format (bidi) or lone surrogate
  character is invalid. An invalid value leaves the release out of the
  manifest. Older Pocket builds ignore both fields. The whole release file
  must stay within 16 KiB; long Thai notes (3 bytes per character, 6 when
  `\u`-escaped) reach that before 40 lines.

## Owner-only

Pocket gated mode is owner-only for missions, usage, cost and the update channel.
The owner is the Basic provider's single user (always), plus any subject listed in
`HERMES_POCKET_OWNER_SUBJECTS` (a JSON array of authenticated subjects, or the same
entries comma-separated; a comma inside an `auth:v1:[...]` subject belongs to it).
A set but empty or malformed list names nobody, logs one warning, and the `/api/fs`
routes answer 403 `owner_misconfigured` instead of `permission_denied` (REVIEW-27). One check,
`gateway.pocket_owner_link.is_pocket_owner` (re-exported as `web_server_pocket_scoped.is_pocket_owner`), runs at the ticket issuer (features
`mission` and `cost`), the account forwarder (`pocket.mission.view`, `.usage`,
`.cost`, `pocket.missions.read`), every WebSocket whose identity is a remote
account, with or without a subprotocol, including the gateway-hosted one that
dispatches straight to the session authority (`web_server_pocket_chat.owner_denied`;
local, loopback, desktop and native-bootstrap identities are not gated), `GET /api/plugins/kanban/missions` and
both update routes. Card actions keep their own rule.

## Owner link (option B, off by default)

`HERMES_POCKET_LINK_LOCAL_USERS` is a JSON array (at most 16 entries) of local owners whose rooms the Pocket
owner also reads: `"uid:<digits>"` matches `sessions.user_id` exactly; `"local:unowned"` matches rooms with no
owner (`user_id IS NULL`) whose `created_source` is `desktop`, `cli` or `tui`. Linked rooms never include hidden
rows, `kanban`/`tool`/`oneshot`/`subagent`/`cron` sessions (by live `source` and by `created_source`), or
delegate children (`model_config._delegate_from` set; they inherit the Desktop/CLI source). Unset, malformed, any other entry, or a caller that is
not the owner (`is_pocket_owner`, the same rule as above): exactly the caller's own rooms. Set it on both
`hermes-gateway` (Board, Bots, Search, card history, rail, Mission detail) and `hermes-dashboard` (`/missions`
route); each process reads its own environment.

One predicate, `gateway.pocket_owner_link.rooms_sql`, serves `pocket.board.read`, `pocket.bots.read`,
`pocket.search.read`, `pocket.card.history`, `pocket.missions.read`, `GET /api/plugins/kanban/missions` (Pocket
bearer) and the scoped issuer's read rights (`mission`, `cost`) plus their per-read room check
(`pocket_board_scope._state_row(linked=True)`). The `card` right, card actions, chat submit, owner decisions,
new chats, `pocket.hub.*` and the provisioned `pocket_context` projection never use it.

Rows of a linked room carry `room_tag`: `"cli"` (`created_source` cli/tui), `"desktop"`, or `"local"` (unknown).
The caller's own rooms have no `room_tag` key, so the wire shape is unchanged while the flag is off. A linked room
with no `cwd` (most Desktop and CLI chats) is a known "no project" everywhere (round 20): on Board/Search/Bots, on
the rail, and for Mission detail and cost grants (`pocket_board_scope.room_project`: read grants only, never the
caller's own room or a card write; the grant then admits only that room's NULL-project cards). With the user link
alone (same profile, no `room_profile`), such a room's chats-list row and detail also answer
`pocket_context_known: true`, `project_id: null`. The chats list (`/api/sessions?pocket_context=true`, unprovisioned profile) already lists every room; its
rows now carry `room_tag` only for a room the predicate admits (`linked_row`), for the owner, with the flag on.
The caller's own rooms take the rail's room cap first; linked rooms fill what is left. Sending into a linked room
stays refused (`owner_binding_required` for a no-owner room, `permission_denied` for a `uid:` room).

Both link variables take a JSON array or the same entries comma-separated without quotes
(`uid:1000,local:unowned`, `default`). In systemd units use the comma form: `systemctl show` prints a JSON
value with escaped quotes, the gateway's service identity check refuses an escaped `Environment`, and Desktop
Stop/Start then fail with "Could not confirm the request".

### Across profiles (off by default)

`HERMES_POCKET_LINK_LOCAL_PROFILES` is a JSON array (1 to 8) of profile names (`[a-z0-9][a-z0-9_-]{0,63}`, no
paths). It widens only where the user link applies: with `HERMES_POCKET_LINK_LOCAL_USERS` off, or for a non-owner,
it links nothing; malformed means off. For the owner signed into any profile, the readers also add, from each named
profile other than the signed-in one, that profile's linked rooms by the same rule, but only the linked branch:
the owner's own Pocket rooms of another profile, other accounts' rooms, hidden rows and worker/tool/delegate
sessions never come along. Gateway readers reach a linked profile only when this gateway serves it to the
forwarder's host-scoped grant with `session:read`; an unserved, mismatched or unreadable profile is skipped and
never fails the caller's own read. The dashboard opens the linked profile's `state.db` read-only (`mode=ro`).

Rows from a linked profile carry `room_tag` (always) and `room_profile` (the room's own profile). The chats list
(`GET /api/sessions?profile=<signed-in>&pocket_context=true`, first page, no source/cwd filters) appends them after
the profile's own rows within `limit` (at most 50); they keep `profile` = the listed profile, because Pocket
rejects any other value. `GET /api/sessions/{id}?pocket_context=true` and `GET /api/sessions/{id}/messages` under
the signed-in profile fall back to the linked profile for exactly such an id (read-only, answer stamped
`room_profile`, `room_tag`). Pocket's scoped issuer takes the profile it is told: Mission detail and cost for a
linked room name `room_profile`. A mission/cost grant uses the link only in the gateway's launch profile or a
profile named in this variable, at issue time and again at forward time; in any other served profile the room must
be the caller's own (REVIEW-11 L1). The same rule (`pocket_owner_link.link_applies`) gates every same-profile
linked row: Board, Bots, Search, card history, the rail and the chats list tag and admit another local owner's room
of the signed-in profile only when that profile is the launch profile or listed (round 22). A session id that the signed-in profile's store also holds (anyone's room there)
is that profile's room and is never listed as linked, because the shared board's `tasks.session_id` carries no
profile. A linked room with no `cwd` (most Desktop and CLI rooms) has no project: its list row and its detail
both answer `pocket_context_known: true`, `project_id: null`, so Pocket can open it (before this, only linked rooms
with a `cwd` opened). These rows also carry `message_count` and `last_active` (counts and times only, as the
profile's own rows do), so empty "Untitled chat" rooms can be told apart. Writes never use the fallback: PATCH, the mutation snapshot (`exists: false`), chat submit and card
actions act on the signed-in profile's store only. Set the variable on both `hermes-gateway` and
`hermes-dashboard`.

## Not built

Pause and Resume, Inbox prompt binding, structured hand-off delivery records and
artifact outputs are not built either. They need write paths and their own
review.

## Bot talk history (`GET /api/plugins/kanban/talk`, round 38)

Read-only, owner-only (same gate as `/missions`). Query: `board`, `limit` (1..100, default 50), `cursor` (the
previous page's `next`; anything else is 400). Answer: `{"items": [...], "next": "<cursor>"|null}`, newest first.
Item fields (no text from comments, goals, prompts or results):

| channel | label | fields |
|---|---|---|
| `kanban_comment` | `comment` | `at`, `card_id`, `from` (author), `to` (assignee its `commented` event recorded), `size_chars` |
| `kanban_event` | `handoff` | `at`, `card_id`, `from_card_id` (verified creator), `from` (creating run's profile), `to` (assignee at creation) |
| `kanban_event` | `decomposed` | `at`, `card_id`, `children` (count), `from` (run profile), `to` (assignee recorded at write time; older rows: the event's `root_assignee`, else null) |
| `kanban_event` | `assign` | `at`, `card_id`, `from` (previous assignee), `to` (new assignee), both as the event recorded |
| `kanban_event` | `review` / `question` | `at`, `card_id`, `from` (run profile), `to` (assignee the event recorded; a review: the reviewer the card went to) |
| `delegation` | `delegation` | `at`, `from_session_id`, `state` |

`to`/`from` of `assign` and `handoff` never use the card's assignee now; a payload without the field gives null
(round 39). Since round 40 `commented`, `review_requested` and `blocked` events record the card's assignee in
the writing transaction, so `comment`, `review` and `question` items read it too; older events give null, never
a guess. The owner's Pocket bearer gets a hand-off whose creator card is outside its rooms without
`from_card_id` and with `from` null. Paging marks are `(created_at, id)` pairs, the same key as the order, so
a clock step back or equal times neither skip nor repeat items; a cursor from round 38 is 400.

Errors: 403 non-owner, 400 bad cursor (incl. numbers outside signed 64-bit and non-finite), 503 board
unavailable (sqlite error or the 3 s deadline).

Live polling (round 42, for the Desktop Team room): the first page (no `cursor`) also returns `"head"`, an
opaque forward mark. `GET /talk?since=<head>&limit=` answers `{"items": [...], "head": "<new head>", "more":
bool}` with only the items that arrived after that mark, OLDEST first (append them under the room's
messages), the same item fields, owner gate and room scope as the pages. Poll with the newest `head`; when
`more` is true call again at once (a burst bigger than `limit` arrives over several calls, nothing skipped or
repeated). New comments and events are found by their row id and delegations by arrival order (state.db
`rowid`, round 43), so a clock step back or a late commit never hides one. A source read to its end moves its
mark to the top of the table, so rows the filters drop (other event kinds, other rooms) are never scanned
again. Page 1 and its `head` read one snapshot per store. Round 43: `head` is sealed (fixed length, MAC'd,
contents unreadable), so a room-scoped Pocket bearer learns nothing about other rooms' volume from it and
cannot forge one; the key lives in the dashboard process, so after a dashboard restart an old `head` answers
400 `invalid since`, as does a `head` above what the store now holds (board replaced or restored): on 400,
reload page 1 and poll from its `head`. Page 1 of a board with no DB file yet also returns a `head`.
`since` with `cursor` is 400 `cursor and since are exclusive`; a `since` the server did not write (a paging
cursor included) is 400 `invalid since`. No WebSocket push: a poll at an unchanged `head` costs well under
1 ms on the real board copy.

## Bot usage signals (`GET /api/plugins/kanban/usage`, rounds 40-41)

Read-only, owner-only (same gate as `/talk`). Query: `board`, `days` (1..7, default 1), `limit` (1..100,
default 50), `after` (the previous page's `next`, opaque, max 1024 chars). Answer: `{"since": <epoch>, "days": n,
"bots": [...], "next": "<cursor>"|null}`, one row per bot (run `profile`), ordered by name. The cursor carries
the first page's `since`, so every page counts over the same window; send the same `days` with it (a cursor of
other `days`, older than a day, or not written by the server answers 400 `invalid cursor`: start again without
`after`). Row fields: `bot`, `runs`, `running` (every open run, also one that started before the window),
`completed`, `failed` (crashed, timed_out, spawn_failed, gave_up, stale = lost its claim), `rate_limited`
(quota-wall exits, requeued without a failure), `other` (ended any other way: reclaimed by an operator or the
board, blocked, review, scheduled, no outcome), `last_run_at`, `last_limit_at` (end of the newest
`rate_limited` run, null when none). Every run lands in one bucket:
`completed + failed + rate_limited + other + running == runs`; `runs` = runs started since `since` plus open
runs that started earlier.

Source: `task_runs` only. Never tokens, keys, account labels/emails, prompts or error text. No reset time and
no account per run yet: the board does not record them (DESIGN G1/G2, Phase 2 `limit_events`). The owner's
Pocket bearer counts only runs of cards in its rooms. Errors: 400 invalid cursor, 403 non-owner, 422 out-of-range query, 503 board
unavailable (sqlite error or the 3 s deadline).


## Blocked map (`GET /api/plugins/kanban/blocked`, round 47, owner idea 3)

`GET /api/plugins/kanban/blocked?board=&limit=1..100&cursor=` lists every waiting card of one board with what
it waits on and what it blocks. Read-only snapshot, metadata only (never question, body or result text),
3 s deadline (503 `board unavailable`), same owner-only gate as `/talk` (any other account 403).

- Card set: `blocked`, `review`, `todo` with an open parent, `triage` after a block loop, and `ready` cards that
  cannot start (no assignee, or a cooldown that has not ended).
- Card: `id`, `title` (512 chars max), `status`, `assignee`, `session_id`, `since`, `waits_on`, `blocks`
  (open direct children, at most 20), `blocks_total`, `parents_total`, `root_blocker`.
- `waits_on` items in dispatcher order: `card` / `skipped_parent` (`id`, `status`), `question` (`asked_at`),
  `review` (`asked_at`), `retry_stopped` (`failures`), `blocked` (`block_kind`), `block_loop` (`block_kind`, `recurrences`), `cooldown`
  (`until`, `cause`), `unassigned`.
- `root_blocker`: no open parent is another card that will finish on its own. Root blockers come first, then
  the cards that block the most.
- The owner's Pocket bearer sees only its rooms' cards; a neighbour in another room is `{"hidden": true}` (a
  parent there is always `{"kind": "card", "hidden": true}`, whatever its status, and counts as a card for
  `root_blocker`; round 48).
- `next` is an opaque cursor (400 `invalid cursor` when malformed); `truncated` is true when a board has more
  than 2000 waiting cards, or when the page was cut to fit 128 KB (round 48: `assignee` and `session_id` are cut
  to 512 chars like `title`; a single card that still does not fit is left out and paging continues after it).

## Send fate (`pocket_send_fate: "v1"`, round 47, owner idea 5)

When the owner gateway advertises `pocket_send_fate: "v1"` and the request sends `fate: true` (strict boolean), the
`pocket.authority.text.lookup` result (and the `submit` result, which is the lookup) carries `fate` for an observed
send. Without `fate: true` the result keeps its old keys exactly: the app's observation parser refuses unknown keys.

```json
{"fate": {"state": "accepted|delivered|done|failed|cancelled|stopped|unknown",
          "accepted_at": 1764720000, "started_at": 1764720005, "finished_at": null,
          "unknown_reason": "restart_mid_turn|null",
          "cards": [{"id": "t_ab12", "status": "running", "claimed_at": 1764720030}],
          "cards_total": 1}}
```

- `state`: `queued` -> `accepted`, `started` -> `delivered`, `terminal` + `completed` -> `done`, + `cancelled`
  -> `cancelled`, + `interrupted` -> `stopped`, other terminal outcomes -> `failed`, `unknown` -> `unknown`.
  `unknown_reason` is `"restart_mid_turn"` only when the gateway that ran the turn is not the one answering (the
  process went away mid-turn); an `unknown` written by the running gateway (a failed settle, a lost worker) has
  `unknown_reason: null` (round 48).
- Times are epoch seconds from new nullable `session_admissions` columns (`accepted_at` written by the insert,
  `started_at` / `finished_at` by status triggers). Sends from before the upgrade read `null`.
- `cards`: cards whose `created` event carries this send's admission id, in the send's room (and the room's
  compression continuations), at most 10 with `cards_total`. Raw card status and the first claim time; no titles.
  `cards: null` when the board cannot be read within 0.5 s (the receipt never fails on the board). Event cleanup
  (`hermes kanban gc`) keeps the created event of a card a send made, so `cards` stays right after retention
  (round 48).
- Only `kanban_create` inside that send's own room chat turn stamps the admission id, carried on that send's own
  message event (a message injected during the turn starts without it; round 48). Tool arguments, CLI flags, the dashboard body and worker runs can never set it. Cards that a worker
  or a decompose creates later are not listed (they appear in the mission view).
- Rollback: an older release ignores the three columns and the two triggers (checked: old tree on a migrated
  store fails the same tests as on an old store).
- Client rule: keep the `request_id` until `fate.state` is final (`done`, `failed`, `cancelled`, `stopped`);
  poll `lookup` every 5-10 s while the send screen is open. There is no push event yet.

## Live chat feed during a turn (round 49)

Pocket's chat feed stopped ("Updates stopped") when a reply landed: a turn's claim and settle bump the room's
`runtime_revision`, and a history page pinned to a snapshot (`expected_snapshot` + `expected_*`) answered
`stale_revision` / `stale_generation`, which the client does not retry. A pinned continuation page now answers
`stale_transcript` for any version move (the client restarts the snapshot read). Unpinned reads keep the exact
reason. `pocket.authority.read` op `events` waits up to 0.5 s for a publisher's brief stream/ring lock hold
instead of answering `stream_busy` at once; a hold longer than that still answers `stream_busy`.

## Room status (`pocket_room_status: "v1"`, round 49, owner idea 6)

`pocket.authority.read` with `operation: "room.status"` and `params: {session_id, replay_epoch?}` (the room's
owner/profile/project checks of every scoped read apply; any other account than the Pocket owner gets
`permission_denied`). Result: `protocol` `pocket-room-status-v1`, `session_id`, `observed_at`, `authority_epoch`,
`replay_epoch` (null when the room has no live stream), `latest_sequence`, `turn` `{state: idle|running|unknown,
started_at}`, `queued` `{count, oldest_accepted_at}`, `unknown_count`, `capped`, `restarted_since` (the sent
`replay_epoch` differs from the current one). `running` only for a `started` admission of the current epoch; a
`started` row of an older epoch or an `unknown` row counts in `unknown_count`. No ids, text or titles.
Client recipe: `room.status` -> `text.lookup` for each kept `request_id` -> op `events` from the cursor -> re-read
history on change or `snapshot_required`.

## Attention rules (`pocket_attention: "v1"`, round 49, owner idea 8 part 1)

Owner-only account methods (any other account `permission_denied`, at the dashboard socket gate and again inside
the gateway handler, round 50):
- `pocket.attention.read` `{}` -> `{protocol: "pocket-attention-v1", revision, classes, quiet, lock_screen}`;
  revision 0 = defaults (`question`/`failed` alert, `completed` silent, quiet off 22:00-07:00 UTC,
  `allow_during_quiet: ["question"]`, `lock_screen: "type_only"`).
- `pocket.attention.write` `{request_id (8-64 of [A-Za-z0-9_-]), revision, rules: {classes, quiet, lock_screen}}`:
  closed schema (`classes` values `alert|silent|off`; `quiet` `{enabled, start, end (HH:MM), time_zone (IANA),
  allow_during_quiet}` (a list of distinct class strings; any other element type -> `invalid_params`); `lock_screen` `type_only|hidden`), compare-and-set on `revision` (stale -> `conflict`),
  a replayed `request_id` returns the same result. One owner-wide row in the served profile's `state_meta`
  (key = subject digest).
- The rules filter notices only; they never drop a wake, move a notify cursor or change a chat ping.
  `pocket.notifications.poll|open` (the delivery side that applies them) is not built yet.

## Mission post-mortem timeline (`GET /api/plugins/kanban/tasks/{id}/post-mortem`, round 50, owner pick H part A)

Read-only, no model call, no free text. Owner-only, same rule as `/missions?card=`: loopback/local and the owner's cookie session see every card; any other account 403; the owner's Pocket bearer gets 404 for a card outside its rooms (or a missing card). Query `board` optional. Read snapshot, 3 s deadline (503 `board unavailable`), at most 131 072 bytes (oldest events dropped first, `truncated: true`).

```json
{"task": {"id": "t_ab12", "status": "blocked", "state": "failed", "assignee": "writer",
          "created_at": 1764700000, "started_at": 1764700100, "completed_at": null,
          "consecutive_failures": 3, "block_kind": "needs_input", "block_recurrences": 1},
 "counts": {"runs": 4, "completed": 0, "blocked": 1, "crashed": 1, "timed_out": 1, "spawn_failed": 0,
            "gave_up": 1, "reclaimed": 0, "rate_limited": 0, "stale": 0},
 "runs": [{"id": 41, "profile": "writer", "status": "crashed", "outcome": "crashed",
           "started_at": 1764700100, "ended_at": 1764700900, "has_error": true}],
 "events": [{"id": 902, "at": 1764700900, "kind": "crashed", "run_id": 41, "data": {"kind": "transient"}}],
 "signals": [{"kind": "repeated_failures", "severity": "error", "count": 1,
              "data": {"consecutive_failures": 3, "most_recent_outcome": "crashed"}}],
 "truncated": false}
```

- `state`: `finished` (done / skipped / archived), `failed` (blocked by the retry limit, or in Triage by a block loop), `waiting` (blocked otherwise), `active`.
- `runs`: newest 50 (`counts.runs` = all); `has_error` only, never the error text. `events`: newest 200 of the kinds the Home rail shows plus created / unblocked / changes_requested / reopened / hallucination gates / edited / skipped / archived / scheduled; `data` keeps only `kind, reason, recurrences, outcome, source_status, failures` with int or short lowercase enum values (a question or error text is dropped). `signals`: `kanban_diagnostics` kinds with numeric data and `most_recent_outcome` only (no title, detail, actions or error).
- The model-written brief (`POST .../post-mortem/brief`) was added in round 52 (see CHANGELOG).
- Relaunch (round 56, not live): `POST .../post-mortem/relaunch` with `{"title" (1..200), "body" (<= 16000), "assignee"?}`, owner on the Desktop only (every bearer 403). Creates a NEW card in the old card's room/project with its run settings; the old card is unchanged, no dependency edge. 200 `{"task_id", "replayed"}` (the same title+body again replays the same card); 404 unknown card, 409 card not finished/failed or 5 relaunches reached, 400 assignee not an installed profile, 422 bad body. The timeline gains `relaunched_as` (ids, oldest first) and `relaunch_of` (id or null); a Pocket bearer sees only links inside its rooms. Provenance is the gateway-stamped key `relaunch:<old>:<digest>`; card creates from the tool, CLI and dashboard cannot use `relaunch:`/`proposal:` keys, and a board import clears them.

## Mission schedules (`/api/plugins/kanban/schedules`, round 54, owner pick F; not live)

Owner on the Desktop only: every bearer (Pocket) and every non-owner account gets 403 `permission_denied`.

`POST /api/plugins/kanban/schedules` with `{"schedule": "every 1d" | "0 9 * * *" | ..., "mission": {"title", "body"?, "assignee", "max_runtime_seconds", "board"?}, "name"?, "repeat"?}`:
- 400 when the title is missing or over 200 characters, the body is over 16000 characters, the assignee is not an installed profile, `max_runtime_seconds` is missing or outside 60..14400, the board slug is invalid, or the schedule fires more often than once an hour (cron expressions are checked over their next 48 fires).
- 409 when 10 mission schedules exist. 200 `{"ok": true, "schedule": <row>}`; 200 `{"ok": true, "schedule": <row>, "warning": "<text>"}` when the schedule was saved but its first trigger registration failed (do not retry the create; pause/resume re-registers).

Round 56 (REVIEW-28): the job is stored as a script-less `no_agent` cron job with no prompt, so an older kit (rollback) pauses it on its first fire instead of running it as an agent job. Its prompt/script/skills/no_agent/monitor fields cannot be edited. The bot `cronjob` tool may list it but every other action is refused (owner route only). A successful fire is booked `ok` (it used to read as an empty-response error). Rollback from round 56 or later: run `rollback-schedules.py` (pause mission jobs in every profile, archive open `schedule:`/`tries:` cards) with the old tree before starting it.

`GET /api/plugins/kanban/schedules` -> `{"schedules": [<row>]}`; row = `id, name, schedule, next_run, paused, board, title, assignee, last_cards` (newest 5 cards: `id, status, created_at` only; `null` when the board cannot be read).

Each fire creates one card (`created_by = schedule:<job id>`, title `<title> - <local date>`), with no model call in the fire itself. The card is review-only: the worker's `kanban_complete` sends it to review, the bot review lane never claims it, and only the owner's Keep (review -> done) finishes it. While the previous card of the schedule is not done, skipped or archived, a fire creates nothing (`skipped_open`). Pause, resume, run now and delete use the existing owner-only `/api/cron/jobs/{id}` routes. The `schedule:` and `tries:` prefixes are reserved: any other create path (tool, CLI, dashboard) that sets them in `created_by` or an idempotency key is refused.

Round 56 (auto-continue, F chaining): when a previous card of the schedule exists, the new card's brief ends with `Previous run of this schedule: <id> (<status>). Read its result with kanban_show before you start.` The previous card is found only from the reserved `schedule:<job id>:` key; there is no dependency edge and no creator claim.

## Ideas from the team (`/api/plugins/kanban/proposals`, round 56, owner pick E; not live)

Owner on the Desktop only: every bearer (Pocket) and every non-owner account gets 403 `permission_denied`.

Bots propose with the worker tool `kanban_propose(title, why, plan, kind?)`. Only a dispatcher worker that holds the live claim of its own card can call it (task, run, lock and the secret claim token must match). The proposer, the source card and the room come from that claim, never from arguments. The tool redacts the text and caps it at 200 / 1000 / 4000 characters. It answers `{"ok": true, "proposed": true, "id"}` or `{"ok": true, "proposed": false, "reason": "already_proposed" | "pending_cap" | "daily_cap"}`. The dedup key is the `kind` slug (`^[a-z0-9_-]{1,64}$`) or a hash of the normalised title. Once that key was pending, accepted or dismissed on this board, it is never offered again. Caps: 10 pending per board, 3 per proposer per 24 h. A proposal is not a card, so the dispatcher, auto-decompose and the review lane never see it.

- `GET /api/plugins/kanban/proposals?status=pending|accepted|dismissed&limit=1..50&board=` -> `{"board", "proposals": [{id, proposer, source_task_id, title, why, plan, status, created_at, decided_at, task_id}]}`, newest first. A board with no proposals returns `[]`. 422 for another status. `title`/`why`/`plan` are bot-written text: show it as plain text.
- `POST /api/plugins/kanban/proposals/{id}/accept` `{"assignee" (required, installed profile), "title"?, "body"?}` -> `{"ok": true, "task_id"}`: one card in the proposal's room and project, with the gateway key `proposal:<id>`. 400 for an unknown assignee, 422 when it is missing, 404 for an unknown proposal, 409 once the proposal is decided.
- `POST /api/plugins/kanban/proposals/{id}/dismiss` -> `{"ok": true}`. 404 or 409 as for accept.

## Try 2-3 ways (`/api/plugins/kanban/tries`, round 56, owner pick G; not live)

Owner on the Desktop only: every bearer (Pocket) and every non-owner account gets 403 `permission_denied`. A try-set costs about N times one run.

- `POST /api/plugins/kanban/tries` `{"title" (1..200), "body" (<=16000), "ways": [2..3 x {"profile", "model_override"?, "provider_override"?, "reasoning_effort"?}], "max_runtime_seconds" (60..7200), "idempotency_key" (8..128)}` -> `{"root_id", "worker_ids", "replayed"}`. It creates a planning root (done at once) and one review-only card per way, each in its own scratch workspace. There is no verifier and no synthesizer. The same key returns the same set (`replayed: true`).
  - 422: wrong number of ways or a missing field. 400: the same bot twice, an unknown bot, or a runtime out of range.
  - 409 `{"detail": {"error", "busy": [bots]}}`: a named bot has an open run, or a `rate_limited` run inside the cooldown, on this board. This is a board-local check: it cannot see other boards or two bots on one account.
  - 409 (text): another try-set on this board still has a way that is not finished.
- `GET /api/plugins/kanban/tries/{root_id}` -> `{"root_id", "ways": [{task_id, profile, model_override, status, started_at, ended_at, outcome}], "picked", "picked_at"}`. No card text: open each card for its result. 404 for an unknown set.
- `POST /api/plugins/kanban/tries/{root_id}/pick` `{"winner": task_id}` -> `{"ok": true}`. The winner goes to done (owner Keep) and every other way is archived (history kept).
  - 409: a way is still running, the winner is not in review, or the set was already picked.
  - 400: the winner is not a card of this set. 404: unknown set.
- `GET /api/plugins/kanban/tries/picks?days=1..365` -> `{"board", "picks": [{profile, model_override, plays, wins}]}` over picked sets, newest 200. This is a hint only and never changes routing.

## Pocket team actions (`pocket_team_actions: "v1"`, round 60; not live)

The dashboard advertises `pocket_team_actions: "v1"` in the Pocket ready features. When it is present, the owner's Pocket account bearer (`Authorization: Bearer <account access token>`) may call the team routes above for items in its **own rooms**, meaning `sessions.user_id` equals its subject. Without the feature, a B30 dashboard answers 403 to every bearer; do not read that 403 as "not allowed".

Rules for every route:

- **Non-owner accounts:** 403 `permission_denied` everywhere. `HERMES_POCKET_OWNER_SUBJECTS` decides who the owner is.
- **Bad bearer:** a revoked, expired or wrong bearer is refused by the dashboard auth gate (401). On a pass-through it sees empty lists and 404 for items, and changes nothing.
- **Another account's room:** 404 (`proposal not found`, `try-set not found`, `schedule not found`, `task not found`). The 404 leaves the board and the cron store unchanged.
- **Owner-linked Desktop/CLI room** (owner link, rounds 16-22): readable through the GET lists and `GET /tries/{root}`, but every write answers 404. Linked rooms stay read-only.
- **Desktop-made items:** a schedule or try-set made on the Desktop has no room. Pocket does not see it.
- **Room gone (rounds 62-63):** when a schedule's room is deleted, its next fire makes no card and pauses it with `paused_reason: "room_gone"`; this skip is not counted as a run, so a repeat-limited or one-time schedule stays paused instead of completing. The owner's Pocket bearer still sees such a schedule and may pause or delete it. Resume answers 409 `room_gone` while the room is gone (it would only pause again); offer Delete instead.
- **Caps and limits:** the same as the Desktop routes. That covers the schedule cap and hourly minimum, the one-open try-set per board and the idle gate, the brief's per-card and hourly budget, and the relaunch cap.
- **Response bodies:** no host paths and no card text beyond what is listed.

| Need | Method and path | Pocket rule |
|---|---|---|
| E list | `GET /api/plugins/kanban/proposals?status=&limit=` | proposals made in the bearer's or a linked room; room filter before the limit |
| E accept | `POST /api/plugins/kanban/proposals/{id}/accept` `{"assignee", "title"?, "body"?}` | own room only; the card lands in the proposal's room |
| E dismiss | `POST /api/plugins/kanban/proposals/{id}/dismiss` | own room only |
| F list | `GET /api/plugins/kanban/schedules` | rows gain `session_id` and `paused_reason` (`"room_gone"` or null); the bearer sees its rooms' schedules, and its own schedules whose room is gone |
| F create | `POST /api/plugins/kanban/schedules` with `mission.session_id` | `session_id` required, own room (else 403; a non-string `session_id` is also 403); each fired card lands in that room |
| F pause / resume | `POST /api/plugins/kanban/schedules/{id}/pause` or `/resume` -> `{"ok": true}` | own room only; a plain (non-mission) cron job id is 404, also on the Desktop. Resume: 409 when a one-time schedule's time has passed, 409 `room_gone` while its room is gone |
| F delete | `DELETE /api/plugins/kanban/schedules/{id}` -> `{"ok": true}` | own room only; cards already made stay |
| G list | `GET /api/plugins/kanban/tries?limit=1..50` -> `{"board", "tries": [<view>]}` | newest first; sets whose root is in the bearer's or a linked room |
| G create | `POST /api/plugins/kanban/tries` with `"session_id"` | `session_id` required, own room (else 403); a replayed key of another room's set is 404 |
| G compare | `GET /api/plugins/kanban/tries/{root_id}` | own or linked room; the view carries `discarded_at` (unix seconds or null) |
| G pick | `POST /api/plugins/kanban/tries/{root_id}/pick` `{"winner"}` | own room only; 409 `this try-set was discarded` after a discard |
| G discard | `POST /api/plugins/kanban/tries/{root_id}/discard` -> `{"ok": true}` | own room only. Marks the set discarded first, then archives every way and the root (a running way's worker is stopped). 409 `already picked` once a way was picked; a pick and a discard never both win. 409 `... discard again to finish` when an archive failed: retry the discard |
| G picks hint | `GET /api/plugins/kanban/tries/picks` | Desktop only (board-wide statistics): 403 for a bearer |
| H timeline | `GET /api/plugins/kanban/tasks/{id}/post-mortem` | unchanged since B30 (own or linked room) |
| H brief | `POST /api/plugins/kanban/tasks/{id}/post-mortem/brief` | own room only (it spends model budget); same budget as the Desktop |
| H relaunch | `POST /api/plugins/kanban/tasks/{id}/post-mortem/relaunch` `{"title", "body", "assignee"?}` | own room only; the new card stays in that room |

Errors come back as HTTP status codes with FastAPI `{"detail": ...}`: 400/422 for bad input, 403 for `permission_denied`, 404 for not found or not yours, 409 for a conflict (the G busy form is `{"detail": {"error", "busy": [...]}}`; the schedule and try-set 409s listed in the table), 429 for the brief limit, and 503 when the board is unavailable.

Rollback to B30: B30 ignores `mission.session_id` (its `validate_mission` rebuilds the dict from fixed keys), so a Pocket schedule then fires room-less review-only cards. `rollback-schedules.py` pauses them as before.
