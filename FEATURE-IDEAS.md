# Feature ideas for the foreman, round 3 (2026-11-28)

Audience: one owner who dispatches and supervises bot teams from Desktop and Pocket.
The owner wants three answers fast: what needs me, what is stuck, what finished.
Sources: Astra round 3 (`.lane/evidence/r3/ASTRA-20261128-221745.md`), Astra round 2 carryovers, and a read of the merged Desktop Work and Inbox code.

Overlap key. Mac driver: Local gateway controls, narrow window, app icon, UI audit and the "Files" rename, Home rail, pets and characters. Upgrade lane: Pocket server layer and the Linux gateway-control backend. Pocket lane: the Android app.

| # | Idea and owner value | Hook | Effort | Risk | Overlap |
|---|---|---|---|---|---|
| 1 | **Needs-owner count.** Board overview shows how many cards wait for the owner. One click opens that column. | `plugin_api._board_column` already emits `needs_owner`; `board-view.ts boardCounts`, `board-overview.tsx` | S | Count the server's column once, including legacy `[OWNER]`/`[GATE]` cards | None. Work overview only |
| 2 | **Open the card from an alert.** A "blocked" or "completed" toast opens that card, not only the board. | `completion-notify.ts notifyOne`, `sdk/kanban-navigation.ts queueKanbanCard` | S | Recheck connection and profile on click; keep the board fallback | None. In-app toast only |
| 3 | **Team results on the parent card.** One line per child card shows what dev, test and review returned. | `get_task.child_results` (already sent); `types.ts`, `work-view.tsx WorkDetail` | S | `done` is not review acceptance; cap long lists | None |
| 4 | **Copy handoff summary.** One Markdown summary of the accepted delivery for a handoff, without private paths. | `work-view.tsx AcceptedHandoff`, `drawer.tsx copyWithNotice` | S | Hashes are "recorded at handoff", not re-verified | None |
| 5 | **Weak-evidence warning on completion.** The completion notice says "verification not run" when the advisory says so. | `kanban_completion_advisory.py`, `completion-notify.ts`, `drawer.tsx eventText` | S | No advisory proves nothing; keep "accepted" for the delivery view | None |
| 6 | **Last run phase.** See "reading", "verification" or "between calls" with its time before opening a log. | `kanban_run_activity.read_activity`, `drawer.tsx RunRow` | S | Only 20 runs carry activity; never infer a stall | None |
| 7 | **Named Monitor views.** Save "recorded issues" and "working, longest first" as one-click views. | `hermes-bots/monitor.tsx $botMonitorControls` | S | Scope presets to connection and profile | None |
| 8 | **Reusable Work briefs.** Start a repeat test or Sound job with its brief, criteria and outputs filled in. | `board.tsx NewTaskDialog`, `kanban_task_contract.py` | S (text), M (check contracts) | Copy only editable fields; old evidence stays with the old card | None |
| 9 | **Answer this card's question.** From a blocked card, open its pending Owner Inbox question. | `drawer.tsx TaskDrawer`, `owner-inbox.tsx reviewPendingPrompt` | M | A card can have several prompts or none | Touches Inbox, which the Mac recently reworked; coordinate |
| 10 | **Oldest waiting review first.** Sort the review column by how long each handoff has waited. | `kanban_run_activity._week_review_intervals`, `plugin_api.get_board`, `board.tsx Column` | M | Requeue starts a new wait; history gaps show "unknown" | None |
| 11 | **Recheck accepted files.** Confirm the deliverable on disk still matches the accepted bytes. | `kanban_verify_artifacts._verify`, `work-view.tsx AcceptedHandoff` | M | Byte budget; bind to the selected review | None |
| 12 | **Audition a Sound take on its card.** Play a Thai dub take next to the reviewer's notes. | `task-content.tsx AttachmentDownload`, `lib/media.ts` | M | The playback helper reads the active connection; a profile switch could play the wrong file | None |

## Ranking and decision

Round 3 built **1, 2, 3, 4**. Round 4 built **5, 6, 7, 8, 9, 10, 11, 12** (9 because Inbox items already carry `card` and `card_board`).
Round 3 note: built in this lane, in order: **1, 2, 3, 4**. Each is S, removes a search or a click from daily supervision, and reuses data the gateway already sends.
Left as proposals for the owner: 5 to 12. Next best are 5 and 7 (both S).
Rank 9 needs a short agreement with the Mac driver, which owns the Inbox receipt flow.

# Feature ideas, round 4 (2026-11-29)

Source: Astra round 4 (`.lane/evidence/r4/ASTRA-20261129-213058.md`) checked against the merged tree.
Each is S (one commit, focused tests) and reuses data the gateway already stores.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 13 | **Repeated-block flag on Triage cards.** Shows why a card landed in Triage and how often it blocked. | `kanban_db._route_block` event `block_loop_detected`; `plugin_api.get_board`; `board.tsx` card footer | Match the event that started the current Triage stay | None |
| 14 | **Why a delivery receipt is invalid.** Reopened, other attempt, evidence mismatch or invalid contract. | `kanban_delivery_view.delivery_summary` `verification.reason`; `work-view.tsx Delivery` | Keep `evidence_mismatch` broad; fallback for unknown codes | None |
| 15 | **Comments since the review handoff.** Catch a late correction before accepting. | `get_task` comments + `review_requested` event; `work-view.tsx WorkDetail` | Current handoff only | None |
| 16 | **Identical-files resubmission flag.** A revision that changed no compared file. | `kanban_delivery_revision.revision_summary`; `delivery-revision-view.tsx` | Only for a complete, nonempty comparison | None |
| 17 | **Events for one run.** Rebuild one failed attempt without older retries. | `drawer.tsx FeedTabs`, `RunRow`, `ActivityFeed` | Legacy events lack `run_id`; keep All activity | None |
| 18 | **Prerequisites ranked by dependents.** Pick the upstream card that unblocks most. | `workflow-model.ts workflowGraph`; `workflow-view.tsx` | Say "visible direct dependents" | None |
| 19 | **Observed workers per bot in Monitor.** | `monitor.tsx BotMonitor`, `row-helpers.activeWorkerSessions` | Only 20 recent sessions; label "observed" | None |
| 20 | **All questions for one card in the Inbox.** | `owner-inbox.tsx OwnerInbox` filter | Full scoped identity | Inbox is Mac-owned; coordinate |

Ranking: 13, 14, 15, 16, 17 first (all S, no overlap). 18 and 19 next. 20 waits for the Mac driver.

# Feature ideas, round 5 (2026-11-30)

Source: Astra round 5 (`.lane/evidence/r5/ASTRA-20261130-003352.md`) checked against the merged tree.
Each is S and reuses data the gateway already sends.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 21 | **Search the bot's latest summary.** Find a card by a phrase seen on its face. | `board.tsx filterCards`; `get_board` `latest_summary` preview | Only the 200-character preview matches | None |
| 22 | **Errors only filter.** Cards whose recorded problems reach error or critical. | `FilterMenu`, `filterCards`; `warnings.highest_severity` | Severity, not count | None |
| 23 | **Open a prerequisite from Work.** | `kanban_delivery_view` dependencies; `work-view.tsx Delivery` | Bind by ID; titles repeat | None |
| 24 | **Why a bot took another run.** Quota retry, recovery, revision with the previous run. | `kanban_attempt_evidence.classify_attempt`; `drawer.tsx eventText` | A reason is not an authorization | None |
| 25 | **New card after this one.** Card menu opens New task with the card as parent. | `Card` context menu; `useTaskDialogRequest`; `NewTaskDialog` | Route change drops the request | None |
| 26 | **Back to the previous card.** After following a link in the drawer. | `TaskDrawer.onOpen`, `LinkChips`; board drawer state | Trail dies with a scope change | None |
| 27 | **When a Done card finished.** | `CardFooter`; `completed_at` | Finish is not acceptance; legacy rows show nothing | None |
| 28 | **Review runs in Running.** Mark a running card whose current run is a review. | `claim_review_task` `source_status=review`; `get_board`; `CardFooter` | Match task and `current_run_id` | Owner picked A (eye glyph); built round 15 |

Ranking: built 21–27 in this order of value: 21, 22, 23, 24, 27, 26, 25. 28 waits for the owner pick (mockup board).

# Feature ideas, round 6 (2026-11-30)

Source: Astra round 6 (`.lane/evidence/r5/ASTRA-20261130-010103.md`). Bots/Monitor and gateway first.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 29 | **Board workers filter in Monitor.** Who works board cards right now. | `_read_bot_sessions` `source`; `monitor.tsx` status filter | Source, not title; live workers only | None |
| 30 | **`model:` search in Monitor.** Find workers by recorded model. | `session_row_usage` model; Monitor search | Never the bot's configured model | None |
| 31 | **Name the missing profile in a stranded Ready warning.** | `_lane_guard_rejects` `skipped_nonspawnable`; `_rule_stranded_in_ready` | Only the current Ready stay and assignee; historical wording | None |
| 32 | **Name both bots in a review handoff ping.** | `request_review` event; `_fmt_review_requested` | Event pair, not the current assignee | None |
| 33 | **Missing batch reports on the Monitor row.** | `_batch_coverage`; `BotMonitorReports` | Planned minus recorded; a display cap is not a gap | None |
| 34 | **Open the worker log from "Check logs".** | `_log_hint_action`; `drawer.tsx Diagnostics`, `FeedTabs` | Keep other CLI hints | Owner picked A (Open worker log); built round 15 |

Ranking: built 29, 30, 31, 32, 33. 34 waits for the owner pick (mockup board).

# Feature ideas, round 7 (2026-11-30)

Source: Astra round 7 (`.lane/evidence/r5/ASTRA-20261130-012224.md`). Gateway messages and the card drawer.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 35 | **Board in gave_up recovery commands.** | `_fmt_gave_up`; `hermes kanban --board` | Validated slug only; bare when unknown | None |
| 36 | **Say where a stopped attempt went** (timeout/crash ping). | `retry_status` on `timed_out`/`crashed`; ping formatters | "Will retry" is not guaranteed; needs new strings in every gateway locale (parity test) | None |
| 37 | **Converted dependency block** in Activity. | `block_task` `requested_kind`/`rekind_reason`; `drawer.tsx eventText` | Only the recorded conversion | None |
| 38 | **Reported cards on a completion.** | `completed` `verified_cards`; `ActivityFeed`, `LinkChips` | Open the recorded ID; unlinked cards show a short ID | None |
| 39 | **Identical result and run summary once.** | `complete_task` default summary; drawer sections | Exact full-string match only | None |
| 40 | **Fold repeated dispatcher holds in Activity.** | `respawn_guarded` events; `ActivityFeed` | Adjacent, same reason and run | Owner picked A (folded rows); built round 15 |

Ranking: built 35, 37, 38, 39. 36 waits for translations of two new gateway strings; 40 waits for the owner pick (mockup board).

# Feature ideas, round 8 (2026-11-30)

Source: Astra round 8 (`.lane/evidence/r5/ASTRA-20261130-020623.md`). Terminal output, Work and Workflow, gateway pings.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 41 | **Name linked cards in `kanban show`.** One line per parent/child: ID · status · title. | `_cmd_show`; `task_graph_context` | Same titles; archived skipped parent keeps `skipped`; JSON unchanged | None |
| 42 | **Real run ID in `kanban runs`.** Match a row to Work, `show` or an event. | `_cmd_runs`; `list_runs` | Row position 1 is not run 1 | None |
| 43 | **Card title in a changes-requested ping.** Tell two "fix the tests" returns apart. | `_fmt_changes_requested`; `_safe_review_reason` | Redacted, bounded, bare data line (no locale change) | None |
| 44 | **Changed outputs first in a Work revision.** | `RevisionComparison` | Stable order per group; follows the selected round | None |
| 45 | **Nearest dependency first in Workflow.** | `traceWorkflowPath` hops; `WorkflowView` related | Breadth-first, visible links only; cycles list once | None |
| 46 | **Which run recorded the Work output links.** | `_outputs` `run_id`; `work-view.tsx Delivery` | Pathless requirement does not count; conflicting IDs omit | None |

Ranking: built 41–46 in this order; 36 (round 7) built with translations for all 17 gateway locales.

# Feature ideas, round 9 (2026-11-30)

Source: Astra round 9 (`.lane/evidence/r5/ASTRA-20261130-022839.md`). Wakes, Activity, Bots, terminal stats, Spaces, dispatcher log.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 47 | **Batched wake carries the latest decision.** No stale BLOCK reason after a completion. | `format_event`, `build_wake_text` | Latest wake-worthy event per group; bookkeeping events ignored | None |
| 48 | **Review when a dependency resumes review.** | `recompute_ready` `promoted` payload; `drawer.tsx eventText` | Payloadless promotions stay Ready; never the current column | None |
| 49 | **Find a bot by its live worker's work.** | `deriveRosterRows`, `activeWorkerSessions` | Ended workers and other gateways do not match | None |
| 50 | **Oldest Ready card named in `kanban stats`.** | `board_stats`, `_cmd_stats` | Creation time, not time in Ready; ties by ID | None |
| 51 | **Spaces collections by bot member.** | `page.tsx shownCollections` | Exact member ID only | None |
| 52 | **Dispatcher log for failure-only ticks.** | `_log_spawn_results` | Bounded IDs; idle silent; return value unchanged | None |

Ranking: built 47–52 in this order.

# Feature ideas, round 10 (2026-11-30)

Source: Astra round 10 (`.lane/evidence/r5/ASTRA-20261130-030509.md`), asked after merging Mac tip `37a056b`. CLI list/diagnostics/log, drawer header, crash ping, Spaces All items.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 53 | **`kanban list --open`.** One bot's unfinished cards in one list. | `_cmd_list`; `list_tasks(include_history=False)` | Refuses `--archived` and a done/archived `--status` | None |
| 54 | **Most urgent card first in `kanban diagnostics`.** | `_cmd_diagnostics`; per-card sorted findings | Top severity, then its newest finding, then ID; JSON order unchanged | None |
| 55 | **Copy the full card ID from the drawer header.** | `TaskDrawer` header; `copyWithNotice` | Replaces the duplicate menu item; full ID, never the short prefix | None |
| 56 | **Recorded exit in a crash ping** (`signaled=9`). | `_fmt_crashed`; `exit_kind`/`exit_code` payload | Known kind + integer code only; no worker output; no locale change | None |
| 57 | **Open an All items result's collection.** | `SpaceWorkspace` item card; `selectView` | Routes by collection ID (same-name twins); clears search; unknown collection keeps plain text | None |
| 58 | **`kanban log --previous`.** Rotated `<id>.log.1` of the selected board. | `_cmd_log`; `read_worker_log(generation=1)` | Size-based file, not a run; missing file never falls back | None |

Ranking: built 53–58 in this order.

# Feature ideas, round 11 (2026-11-30)

Source: Astra round 11 (`.lane/evidence/r5/ASTRA-20261130-040114.md`), asked after merging Mac tip `afbea5a`. Spaces page, cascade ping, Work Team results, Activity, CLI assignees/context.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 59 | **Copy a bot reference for an open Spaces page.** One exact read command for a card brief. | `SpaceWorkspace` preview dialog; existing `CopyButton` + `botReference` | Same-title pages in two collections; IDs outside `[A-Za-z0-9_-]` get no reference; no page body | None |
| 60 | **Reopened ancestor in a cascade Todo ping.** Open the card that caused the cascade. | `_EVENT_FORMATTERS["status"]`; `ancestor_reopened` payload `parent` | Strict `t_<hex>` ID + valid board, else no command; no locale change | None |
| 61 | **Reveal more Team results in place.** Read child 13 without the parent drawer. | `TeamResults`; shared `ShowMore` | Focus moves to first revealed child; another parent starts at 12 | None |
| 62 | **Hide bare heartbeats in Activity.** Find the last meaningful update on a long run. | `FeedTabs`, `ActivityFeed` | Notes kept; order kept; after run selection; EN+TH string | Same feed as owner pick 40 (holds), different rows |
| 63 | **`kanban assignees --no-open-cards`.** Installed profiles with no unfinished card on this board. | `_cmd_assignees`; `known_assignees` | Same "unfinished" rule as `list --open`; board-local; missing-from-disk excluded | None |
| 64 | **`kanban context <card> --parent-handoffs`.** Upstream handoffs without the full brief. | `_cmd_context`; `render_parent_results` | Done direct parents only; unknown card vs no handoffs; no-flag output unchanged | None |

Ranking: built 59, 60, 61, 63, 64, then 62 (adjacent to pick 40).

# Feature ideas, round 12 (2026-11-30)

Source: Astra round 12 (`.lane/evidence/r12/ASTRA-20261130-050500.md`), asked after merging Mac tip `8e03473`. Work prerequisites, blocked ping, CLI watch, Activity comments, Workflow inspector, Spaces preview.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 65 | **Unmet prerequisites first in Work.** The parent holding a card is never cut by the 64-row limit. | `delivery_summary`; `parent_satisfied_sql` | Archived-from-skipped never releases; still 64 rows + truncated flag | None |
| 66 | **Recorded block kind in a blocked ping** (`blocked (needs_input): …`). | `_EVENT_FORMATTERS["blocked"]`; event payload `kind` | Effective kind after a re-kind, never `requested_kind`; unknown kinds plain; no locale change | None |
| 67 | **`kanban watch --recent N`.** Catch up on one bot, then stay live. | `_cmd_watch`; `watch` parser entry | Filters in SQL before the limit; replay stops at the seeded cursor, so no repeat or gap | None |
| 68 | **Open the exact comment from its Activity row.** | `add_comment` payload `comment_id`; `ActivityFeed`, `FeedTabs` | Same-author same-second comments; legacy events and deleted comments stay plain | Same feed as owner pick 40, different rows |
| 69 | **Related card's column in the Workflow inspector.** Scan a chain without selecting every node. | `WorkflowInspector`; node `displayStatus` | Column, not native status; same-title twins select their own ID | None |
| 70 | **Collection members in a Spaces page preview.** | `SpaceWorkspace` preview dialog; `spaces` catalog | Found by collection ID (same-title twins); missing catalog entry shows nothing | None |

Ranking: built 65–70 in this order.

# Feature ideas, round 13 (2026-11-30)

Source: Astra round 13 (`.lane/evidence/r13/ASTRA-20261130-060425.md`), asked after merging Mac tip `b8bbca0`. Board visit history, board filter, bulk receipts, CLI boards and links, Spaces upload.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 71 | **Accepted delivery reopened, in "Changes since last visit".** An accepted handoff that needs attention again is not missed. | `board_changes`; `reopens_acceptance` (shares `_retired` rules) | Cascade writes two retiring events, one row; plain Done reopen gives none; EN+TH | None |
| 72 | **"unassigned" board filter.** Find cards that still need an explicit bot. | `FilterMenu`; `filterCards` | Stored assignee only (default-bot Ready still unassigned); `:` sentinel value | None |
| 73 | **Card titles in bulk receipts.** See which card was refused or unconfirmed. | `SelectionBar` submit; `BulkResultView` | Captured at submit (deleted card, board switch); matched by ID | None |
| 74 | **Unreadable vs empty board in `kanban boards`.** No false zero. | `_board_task_counts`; `_cmd_boards_list/show` | Read-only open; JSON `counts_status`, `total` null when unknown | None |
| 75 | **Chain named in a cycle refusal.** Know which links to inspect. | `_cycle_path`; `link_tasks` | Path capped at 8 IDs; refused link writes nothing | None |
| 76 | **Files never tried after a Spaces upload stops.** | `SpaceWorkspace.upload`; `UploadReceipt` | Cap counts file 17; a lost acknowledgement is not counted; EN+TH | None |

Ranking: built 75, 74, 72, 73, 76, then 71 (M).

# Feature ideas, round 14 (2026-11-30)

Source: Astra round 14 (`.lane/evidence/r14/ASTRA-20261130-070415.md`), asked after merging Mac tip `04f070c`. Reopen preview, recreated-board alerts, Spaces retry, strict export, CLI delivery verdict, visit count.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 77 | **`kanban show --reopen-impact`.** See which finished or running cards a reopen would retract, before acting. | `_reopen_descendants` shared with `invalidate_descendants_for_parent_reopen`; `_cmd_show` | Shared grandchild once; eligible card below a blocked one; read-only | #18/#45/#71 are after the fact or direct links only |
| 78 | **Alerts on a recreated board slug.** First blocker after the slug is reused is not swallowed as replay. | `resetCompletionCursor`; `bindApi` retirement and recovery | Stale baseline read cannot land after reset; plain board switch keeps its cursor | Desktop notifications only |
| 79 | **Retry an unconfirmed new Spaces page without a duplicate.** | `Spaces.add(creation_key)`; `item_creations` table; `PageEditor.save` | Same key + changed payload is 409; identical pages still possible; older servers ignore the field | Local Spaces only |
| 80 | **`kanban boards export --require-attachments`.** | `_copy_referenced_attachments(missing)`; `export_board` | Shared rows covered by one file; refusal before publication keeps an old archive intact | CLI export only |
| 81 | **`kanban show --delivery`.** Delivery verdict from the terminal. | `_delivery_verdict` over `delivery_summary` | Plain Done is "verification missing"; review ID only when accepted | Terminal only |
| 82 | **Change count on the collapsed "Changes since last visit".** | `BoardChanges` summary; `countComplete/countPartial` (EN+TH) | Only complete visits claim an exact total; gaps say "shown, list incomplete" | Same response; no new control |

Ranking: built 81, 82, 80, 77, 78, 79.

# Feature ideas, round 15 (2026-11-30)

Source: Astra round 15 (`.lane/evidence/r15/ASTRA-20261130-081558.md`), asked after the owner picks 28/34/40 and Mac tip `b90a63c`. Delivery evidence, owner worklist, current stop reason, older visit pages, bulk delete receipts, full brief.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 83 | **Keep the delivery verdict through event cleanup.** | `gc_events` keeps each card's latest completion and the first event that retired it | At most two rows per card kept; already pruned evidence is not rebuilt | Retention only |
| 84 | **`kanban boards needs-owner`.** Owner worklist across boards. | `kanban_workflow.needs_owner` shared with `_board_column`; read-only board opens | Unreadable board makes the list incomplete and is named | CLI only |
| 85 | **Current reason a card stopped in Work.** | `delivery_summary` `blocked_stop` from `gave_up`; `Delivery` waiting reason (EN+TH) | Newest of `blocked`/`gave_up` wins; bounded fields | Work detail only |
| 86 | **Older changes from a busy board visit.** | `board_changes(before)` + `older` token; `readOlderBoardChanges`; Show older changes (EN+TH) | Later events wait for the next visit; a hole makes a gap; marker never moves | Same disclosure as #82 |
| 87 | **Matching receipt for each bulk deletion.** | `deleteTask` typed receipt; `SelectionBar` | Missing or foreign receipt stays unconfirmed; no second DELETE | Receipts from #73 |
| 88 | **Whole task brief in Work.** | `WorkDetail` passes `task.body` before the contract fence | Falls back to the 8,000-character projection | Display only |

Ranking: built 87, 88, 83, 85, 84, 86.

# Feature ideas, round 16 (2026-11-30)

Source: Astra round 16 (`.lane/evidence/r17/ASTRA-20261130-110901.md`), asked after merging Mac tip `f777d8b`. Owner worklist correctness, board-wide run history, review filter, run IDs in pings, Spaces reference lookup, longest attempt.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 89 | **Answered questions leave Needs owner after a retry stop.** | Newest `blocked`/`gave_up` by event ID, batched for `_board_column` and `boards needs-owner` | Retained `block_kind`; a fresh input block re-enters; legacy title gates kept | Fixes #84 |
| 90 | **`kanban runs --board-recent N`.** Newest attempts across the board. | One bounded `task_runs` query; existing state filters | Filter before the limit; ties by run ID; `runs <card>` unchanged | CLI only |
| 91 | **Review work filter in Work.** | `FilterMenu` checkbox; `filterCards` predicate on `current_run_review` | An older review run on a card back in work does not count | Filter menu only (EN/TH/JA/ZH) |
| 92 | **Run ID in crash and timeout pings.** | `_fmt_crashed`/`_fmt_timed_out` read the event's own run ID | Delayed ping after a new run; legacy events unchanged | Passive pings only |
| 93 | **Find a Spaces page by `collection_id/item_id`.** | `hubItems` exact pair match | Capped snapshot keeps the incomplete-search message | Not built: Mac driver is rewriting the Files page |
| 94 | **Longest current attempt in `kanban stats`.** | `longest_attempt` joins the card's current, owned, open run | Times the run, not the card's first start; dangling pointers omitted | Terminal only |

Ranking: built 89, 90, 92, 94, 91. 93 deferred (overlaps the Mac Files refactor).

# Feature ideas, round 17 (2026-11-30)

Source: Astra round 17 (`.lane/evidence/r18/ASTRA-20261130-140026.md`), asked after merging Mac tip `d9871ac`. Owner worklist text, dependency clearance, review return pings, per-bot run history, Workflow twins, a dependents filter.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 95 | **`boards needs-owner` shows each card's question.** | `latest_stops` (shared with `retry_stopped`) + `stop_reason` | An answered question never shows; legacy gate prints title only | CLI only |
| 96 | **`show --sole-blocker-for`.** Todo children waiting on this card alone. | `kb.sole_blocker_for` with `parent_satisfied_sql` for every other parent | Archived-from-skipped parent still blocks; empty once the card is met | Read-only CLI |
| 97 | **Changes-requested ping says ready or todo.** | `_fmt_changes_requested` + existing `returned_to` key | Reports the recorded landing, not the current column | Passive ping; no new locale strings |
| 98 | **`runs --board-recent N --run-profile BOT`.** | `recent_runs(profile=)` before the limit | Matches the run's worker, not today's assignee | CLI only |
| 99 | **Workflow names same-title, same-column cards by ID.** | `WorkflowInspector` label counts | Other-column twin keeps the short label | Workflow inspector only |
| 100 | **Has dependent cards filter in Work.** | `filterCards` on `link_counts.children`; `FilterMenu` (EN/TH/JA/ZH) | Older gateway without link data never qualifies | Filter menu only |

Ranking: built 95, 96, 97, 98, 99, 100.

# Feature ideas, round 18 (2026-11-30)

Source: Astra round 18 (`.lane/evidence/r19/ASTRA-20261130-150120.md`), asked after merging Mac tip `031d0f4`. Attachment lookup, retry-stop cause, runtime deadlines, raised cards, pinned attempts, direct Workflow links.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 101 | **`kanban attachments --find NAME`.** Every card on the board holding that file. | `_cmd_attachments_find`: exact `task_attachments.filename` join `tasks` | `_`/`%` literal; same-title cards; other board excluded; missing blob still listed | CLI only |
| 102 | **Gave-up ping names its trigger.** | `_fmt_gave_up` reads the event's `trigger_outcome` (allow-list) | Late ping after a newer crash keeps the stored cause; unknown adds nothing | Passive ping; no locale strings |
| 103 | **`kanban stats` next runtime limit.** | `next_runtime_limit` (current, owned, open run + `max_runtime_seconds`) | Retry timed from its own run; past cap says "exceeded", not enforced | CLI only |
| 104 | **Priority > 0 filter in Work.** | `filterCards` + `FilterMenu`, reuses `Priority` label | 0/negative/absent never qualify; Clear filters resets | Filter menu only |
| 105 | **`kanban runs CARD --run-id N`.** | Select within `list_runs(card)` | Board-local ID of another card fails without printing it | CLI only |
| 106 | **Workflow inspector: direct links first, "Show indirect (N)".** | `traceWorkflowPath` hops; `WorkflowInspector` | Diamond shortcut stays visible once | Built round 21 (owner picked B); toggle folds again on direction change |

Ranking: built 101-106 (106 after the owner picked B).

# Feature ideas, round 19 (2026-11-30)

Source: Astra round 19 (`.lane/evidence/r20/ASTRA-20261130-160039.md`), asked after merging Mac tip `ab07f1c`. Stop-ping worker, comment text in watch, last finished attempt, pasted ID lists, repeated-block filter, workflow step in list.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 107 | **Crash/timeout ping names the bot that ran that attempt.** | `_run_profiles` in `_Collector._claim_for_sub`; `_worker_head` in `_fmt_crashed`/`_fmt_timed_out` | Run of another card or unknown run: untagged; legacy event: assignee head | Passive ping; no locale strings |
| 108 | **`kanban watch --kinds commented` prints the comment text.** | `_cmd_watch.show` looks up `task_comments` by event `comment_id` + card | Forged/missing ID prints the event unchanged; control chars dropped | CLI only |
| 109 | **`kanban boards show` names the last finished attempt.** | `_last_ended_run` (read-only, `ended_at DESC, id DESC`) | Long job ending last beats newer short one; no DB is never created | CLI only |
| 110 | **Paste several card IDs into Work search.** | `filterCards` in `board.tsx` | Single ID or prose stays phrase search; other filters still apply | Search field only |
| 111 | **Keeps blocking filter in Work.** | `filterCards` + `FilterMenu`; `keepsBlocking` label (EN/JA/ZH/ZH-TW/TH) | Card outside Triage never qualifies; older gateway gives none | Filter menu only |
| 112 | **`kanban list` rows show `step=<key>`.** | `_fmt_task_line` | Legacy cards keep their row; JSON unchanged | CLI only |

Ranking: built 107-112. 106 still waits on the owner pick (board `.lane/evidence/r20/board106/board-106.png`).

# Feature ideas, round 20 (2026-11-30)

Source: Astra round 20 (`.lane/evidence/r21/ASTRA-20261130-170100.md`), asked after merging Mac tip `c07e52e`. Retry-limit filter, comment search, review submission command, last heartbeat note, one bot's diagnostics, parking reason.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 113 | **Retries stopped block reason in Work filters.** | `get_board` adds `retry_stopped` from `retry_stopped()`; `filterCards` + `BLOCK_REASON_OPTIONS`; label EN/TH | Answered `needs_input` kind survives; newer block clears; older gateway gives none | Filter menu only |
| 114 | **`kanban comments --find PHRASE`.** | `_cmd_comments_find` (`instr(lower(body))`, newest comment ID first, 20 rows) | `_`/`%` literal; same-title cards by ID; other board excluded; excerpt shows the hit | CLI only |
| 115 | **Review-request ping names the submission command.** | `_submission_command` in `_fmt_review_requested` (event `run_id`, `_pin_board_in_commands`) | Delivered after a newer review run still opens the submission; no board/bad ID gives no line | Passive ping; no locale strings |
| 116 | **`kanban stats` shows the longest attempt's last note.** | `latest_heartbeat_note` (same card + run, newest nonblank) | Earlier attempt's note never counts; bare heartbeat does not hide it | CLI only |
| 117 | **`kanban diagnostics --assignee BOT`.** | `_cmd_diagnostics` fleet query `AND assignee = ?` | Reassigned card follows its current owner; dependency context kept; `--severity` composes | CLI only |
| 118 | **Scheduled listing shows the parking reason.** | `_scheduled_reasons` in `_cmd_list` (newest `scheduled` event) | Re-parked without a reason shows none | CLI only |

Ranking: built 113-118. 106 still waits on the owner pick.

# Feature ideas, round 21 (2026-11-30)

Source: Astra round 21 (`.lane/evidence/r22/ASTRA-20261130-180647.md`), asked after building 106 and merging Mac tip `8aad3c1`. Owner-question impact, failure counts, changed-brief warning, attempt-bound completion ping, partly-done filter, titles in watch.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 119 | **`kanban boards needs-owner` ranked by the work each answer releases.** | `_sole_dependents` (`sole_blocker_for`) in `_cmd_boards_needs_owner` | Child also waiting on an archived-from-skipped parent counts 0; unreadable links: `[impact unknown]`, card kept | CLI only |
| 120 | **`kanban list` rows show `failures=N`.** | `_fmt_task_line`, Ready/Running/Review only | Reset counter or Blocked card shows none; JSON unchanged | CLI only |
| 121 | **Workflow inspector warns when a running card's brief changed.** | `WorkflowInspector` reads `brief_comparison`; reuses `briefComparison.changed` | Matching/unavailable/absent, non-running, late other-board response stay clear | Workflow inspector only |
| 122 | **Completion ping quotes the attempt that finished.** | `_run_summaries` in `_Collector._claim_for_sub`; `_fmt_completed` | Foreign/unknown run ID: plain completion; legacy event without run ID keeps card result | Passive ping + wake; no locale strings |
| 123 | **Partly done filter in Work.** | `filterCards` + `FilterMenu`; `partlyDone` label EN/TH | 0/N, N/N, missing progress never qualify; hidden children still count | Filter menu only |
| 124 | **`kanban watch` names the card.** | `_cmd_watch` select `t.title`, `_one_line(…, 60)` | Event of a deleted card still prints; same-title cards keep their IDs | CLI only |

Ranking: built 119-124.

# Feature ideas, round 22 (2026-11-30)

Source: Astra round 22 (`.lane/evidence/r23/ASTRA-20261130-185950.md`), asked after merging Mac tip `88acaba` (Local update source kits, rollback snapshots, transactions). Prerequisite gate, watch database, backlog per bot, retry limit, handoff producer, model pin.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 125 | **Workflow marks the parent that blocks a running card.** | `WorkflowInspector` reads `running_with_open_parents.data.open_parents`; `blocksCompletion` EN/TH | Tag follows the diagnosed ID, never the column; downstream/non-running show none | Workflow inspector only |
| 126 | **`kanban watch` stays on its starting database.** | `_cmd_watch` resolves `kanban_db_path()` once for replay and polls | Board switch mid-watch: other board's events stay out; `HERMES_KANBAN_DB` pin still routes | CLI only |
| 127 | **Open cards per bot in the Work assignee filter.** | `FilterMenu` counts the unfiltered snapshot; `openCards` EN/TH; aria `bot, N open` | Done/Archived excluded; a selected bot leaves the others' counts unchanged | Filter menu only |
| 128 | **Gave-up ping names the retry limit.** | `_fmt_gave_up` reads stored `effective_limit`/`limit_source` | Sticky, below-limit, malformed, unknown source, legacy: no suffix | Kanban notifier only |
| 129 | **Parent handoffs name the card and producer.** | `render_parent_results` heading: title + `run.profile` | Reassigned parent keeps its run's bot; legacy result gets no tag | CLI + worker context |
| 130 | **`kanban list` shows a queued card's model pin.** | `_fmt_task_line`, Ready/Review only | Earlier run's model never shown; cleared override and JSON unchanged | CLI only |

Ranking: built 125-130.

# Feature ideas, round 23 (2026-11-30)

Source: Astra round 23 (`.lane/evidence/r24/ASTRA-20261130-200028.md`), asked after merging Mac tip `12f29bf` (Local gateway update reservations). Stale heartbeat filter, oldest review, run error disclosure, exact timeout seconds, signed priority, attempt per tail event.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 131 | **No heartbeat filter in Work.** | `filterCards` reuses `arcState(task) === 'stale'`; `FilterMenu`; `noHeartbeat` EN/TH | 120 s exact, missing heartbeat, Blocked with old heartbeat never qualify; fresh beat drops the card | Filter menu only |
| 132 | **`kanban boards show` names the oldest current review wait.** | `_oldest_review` read-only + `review_wait_starts` in `_cmd_boards_show` | Card returned for changes timed from its current wait; unknown starts counted, not guessed; no DB never created | CLI only |
| 133 | **Workflow run row discloses its recorded error.** | `BotJourney` row, `run.error` | Needs owner UI decision (collapsed disclosure recommended) | Not built |
| 134 | **Timeout ping gives exact seconds for a fractional-minute cap.** | `_fmt_timed_out` reads event `elapsed_seconds`/`limit_seconds` | Whole-minute cap keeps old text; legacy/malformed timing: generic, no tokens | Kanban notifier only; no locale strings |
| 135 | **`kanban list` rows show signed nonzero priority.** | `_fmt_task_line` | Zero adds nothing; JSON unchanged | CLI only |
| 136 | **`kanban tail CARD` names each event's attempt.** | `_cmd_tail` prints `run=<id>` from `Event.run_id` | Card-level comment never inherits the previous run | CLI only |

Ranking: built 131, 132, 134, 135, 136; 133 waits for an owner UI decision.

# Feature ideas, round 24 (2026-11-30)

Source: Astra round 24 (`.lane/evidence/r25/ASTRA-20261130-210238.md`), asked after merging Mac tip `89c5bda` (Local update fences). Card lookup across boards, handoff phrase search, sole Running card, unverified references, spawn phase, off-graph parent.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 137 | **`kanban boards find CARD` names every board holding the ID.** | `_cmd_boards_find` beside `_cmd_boards_needs_owner`; read-only opens | Same ID on two boards: both listed; unreadable board: Incomplete; missing DB never created; worker pin read once | CLI only |
| 138 | **`kanban runs --board-recent N --summary-contains PHRASE`.** | `recent_runs(summary_contains=)` via `instr`; excerpt in `_cmd_runs` | Hit past char 200 found; `_`/`%` literal; filter before LIMIT | CLI only |
| 139 | **`kanban assignees` names a bot's sole Running card.** | `_cmd_assignees` grouped `HAVING COUNT(*) = 1` | Two Running cards name none; follows current assignee, not an earlier run | CLI only |
| 140 | **Work filter: Unverified card references.** | `filterCards` reads `warnings.kinds` (`prose_phantom_refs`, `hallucinated_cards`); `unverifiedRefs` EN/TH | Unrelated critical and legacy rollup without kinds stay out | Filter menu only |
| 141 | **Gave-up ping names where a spawn failure stopped.** | `_fmt_gave_up` reads `failure_diagnostic.phase` | Only v1 receipt for this card and `spawn_failed`; else nothing | Kanban notifier only; no locale strings |
| 142 | **Open a direct parent the 80-card Workflow graph left out.** | `WorkflowInspector` + `get_task` `links.parents` | Needs owner UI pick (collapsed "Outside graph (N)" recommended) | Not built |

Ranking: built 137-141; 142 waits for an owner UI decision (board under OWNER PICKS NEEDED).

# Feature ideas, round 25 (2026-11-30)

Source: second Claude round 25 (`.lane/evidence/r26/ADVICE-20261130-220119.md`, via `ask-claude.sh`), asked after merging Mac tip `b01cec8` (Local update config and SQLite fences). Sole waiters in pings, stale count in the overview, last finished attempt per bot, quiet worker, longest blocked, tail kinds.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 143 | **Blocked and gave-up pings count cards waiting on this card alone.** | `_Collector._claim_for_sub` calls `sole_blocker_for`; `_fmt_blocked`/`_fmt_gave_up` add `sole_waiters=N` | Count is claim-time; child with another open parent, Done card, N=0: no token | Kanban notifier only; no locale strings |
| 144 | **Work overview shows the no-heartbeat count and opens that filter.** | `BoardOverview` `staleCount`/`onStale`; `arcState(task) === 'stale'` on the filter's snapshot | Needs owner UI decision (new overview element) | Built r35 (owner decision): overview toggle beside Needs owner |
| 145 | **`kanban assignees` names each bot's latest finished attempt.** | `_cmd_assignees` grouped `task_runs` read, `ended_at DESC, id DESC` | Credited to the run's profile, not the current assignee; open runs never count | CLI only |
| 146 | **`kanban list` marks a Running card with a quiet worker.** | `_fmt_task_line` reads `last_heartbeat_at` | 120 s exact, null, non-Running: nothing; JSON unchanged | CLI only |
| 147 | **`kanban stats` names the card blocked longest.** | `longest_block` in `kanban_run_activity.py`; `_cmd_stats` | Re-block timed from the newest block; block with no event is unknown, not guessed | CLI only |
| 148 | **`kanban tail CARD --kinds a,b`.** | `_cmd_tail` kind set as in `_cmd_watch`; parser arg | Cursor advances past filtered events, so no replay; no `--kinds` byte-identical | CLI only |

Ranking: built 143, 145-148; 144 waits for an owner UI decision.

# Feature ideas, round 26 (2026-12-01)

Source: second Claude round 26 (`.lane/evidence/r27/ADVICE-20261201-001214.md`, via `ask-claude.sh`), asked after merging Mac tip `da8fc84c` (gateway features, Addendum 34). Blocked and review rows, review returns, failing bots, unassigned listing, answer command in pings.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 149 | **`kanban list --status blocked` shows each card's newest stop.** | `_cmd_list` + `_row_suffixes` (newest `blocked`/`gave_up` event) | Kind left over from an earlier unblocked stop never shown; give-up shows its error | CLI only |
| 150 | **`kanban list --status review` shows `submitted=Ns by=<implementer>`.** | `_row_suffixes` reads the newest `review_requested` event | Later events do not restart the age; current assignee (reviewer) never credited | CLI only |
| 151 | **`kanban list --assignee none` lists unassigned cards.** | `_cmd_list` reads `_none_profile` | Was a silent empty list; `--open` still hides finished cards | CLI only |
| 152 | **Changes-requested ping ends `returns=N` from the second return.** | `_review_returns` in `_Collector._claim_for_sub`; `_fmt_changes_requested` | Each ping counts only returns up to its own run; failed read sends the ping unchanged | Kanban notifier only; no locale strings |
| 153 | **`kanban assignees` shows `failing=N` per bot.** | `_cmd_assignees` grouped read, `_FAILURE_STATUSES` | Blocked/done counters do not count; reassign starts a clean streak | CLI only |
| 154 | **needs_input blocked ping carries the `unblock --reason` command.** | `_fmt_blocked` + `_pin_board_in_commands` | Needs owner decision: Owner Inbox is the answer surface | Built r35 (owner decision) |

Ranking: built 149-153; 154 waits for an owner decision.

# Feature ideas, round 27 (2026-12-01)

Source: second Claude round 27 (`.lane/evidence/r28/ADVICE-20261201-011829.md`, via `ask-claude.sh`), asked after building owner picks 133 and 142 and merging Mac tips `d1866c17` and `d8379df6`. Theme: the new `skipped` status, which the dependency gate never releases.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 155 | **`kanban list --status todo` shows `waits_on=<id>:<status> [+N]`.** | `_cmd_list` + `_waits_on` (`parent_satisfied_sql`, `blocker_status`) | Archived-from-done and legacy parents release the child and are never named | CLI only |
| 156 | **`kanban stats` "Stuck behind a skipped card: N (oldest ...)" and `kanban assignees` `stuck=N`.** | `_behind_skipped` in `_cmd_stats` / `_cmd_assignees` | Two skipped parents count once; unassigned never credited; JSON gains `behind_skipped` | CLI only |
| 157 | **`kanban list --status skipped` shows `from=<prev> skipped=Ns via=pocket|board`.** | `_row_suffixes` + `skipped` event payload | Reads the Pocket audit payload; never print hashes | Built r35 (owner decision): via=pocket from the audit record, never its hash |
| 158 | **Watcher ping when a card is skipped.** | `kanban_watchers_notifier.TERMINAL_KINDS` + `_fmt_status` | Pocket skips start pinging; not a wake kind | Owner approved; handed to gateway-features (notifier path), request in its BRIEF.md |
| 159 | **Work filter "Behind a skipped card".** | `board.tsx` `keep()` + `FilterMenu` | Truncated links mean "no match" is not "none" | Built r35 (owner decision): gateway `behind_skipped` flag from the whole link table |

Fixes from the same review (built): Work assignee open-card counts and Workflow "Prerequisites to unblock first" no longer count skipped cards; `kanban list --open` and `assignees --no-open-cards` treat skipped as finished. Reported to the Mac; the first two built by gateway-features round 24 (2026-12-01): `kanban_diagnostics.py` repeated-failure/crash rules no longer warn on a skipped card; dashboard progress counts skipped and archived-finished children as done, so a parent with a skipped child no longer stays "Partly done". Subscription gc for skipped cards: built by gateway-features round 28 (2026-12-01; `purge_stale_done_notify_subs` reaps skipped like done/blocked).

Ranking: built 155, 156; 157-159 wait for decisions.

# Feature ideas, round 28 (2026-12-01)

Source: second Claude round 28 (`.lane/evidence/r29/ADVICE-20261201-020505.md`, via `ask-claude.sh`), asked after merging Mac tip `85743704` (drawer Watch/Answer anchors, N19). Theme: remove a lookup from daily bot supervision.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 160 | **Completion ping ends `released=N`.** | `_released` in `_Collector._claim_for_sub`; `_fmt_completed` | A child counts only when no event on its other parents falls between this completion and its first promotion; a failed read sends the ping unchanged | Kanban notifier only; no locale strings |
| 161 | **`kanban list --status running` shows `run=<id> for=Ns`.** | `_current_runs` in `_cmd_list` | Run of another card or an ended run adds nothing; a future start reads 0 s | CLI only |
| 162 | **Work filter "Failing".** | `board.tsx` `keep()` + `FilterMenu`; `consecutive_failures` in `KanbanTask` | New Work filter while the Mac reshapes the Work header | Built r35 (owner decision) |
| 163 | **`kanban list --status triage` shows `loop=<kind>:<N>`.** | `_cmd_list` + `block_loop_flags` (desktop badge rule) | A card that left Triage and came back another way is not marked | CLI only |
| 164 | **`kanban stats` "Ready, no bot can run: N".** | `_cmd_stats` + dispatcher `_profile_exists_fn` | The CLI home may not be the dispatching home: `kanban.default_assignee` and `dispatch_profiles` decide what is runnable | Built r35 (owner decision): names the home whose view it is |
| 165 | **`kanban runs --board-recent N` rows end with the card title.** | `_cmd_runs` board rows | A deleted card reads `-`; JSON and the one-card listing unchanged | CLI only |

Fixes from the same review, reported to the Mac, not built: dashboard `_board_step_progress` counts a skipped child in `total` but never in `done` (built by gateway-features round 24: skipped and archived-from-done/skipped children count as done); Workflow `includeAncestors` lets skipped seeds take graph slots before a running card's parents (base code; changes which 80 nodes are drawn); subscription gc (`kanban_db_notify.py`) keeps skipped cards' subscriptions (built by gateway-features round 28).

Ranking: built 160, 161, 163, 165; 162 and 164 wait for decisions.

# Feature ideas, round 29 (2026-12-01)

Source: second Claude round 29 (`.lane/evidence/r30/ADVICE-20261201-044532.md`, via `ask-claude.sh`), asked after merging Mac tip `ce662429` (R17-R18: Claude-only default team, owner link drop-ins, Show more pager wrapper). Theme: remove a lookup from daily bot supervision. Its bug check of round 29 code found no wrong output.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 166 | **Workflow: skipped cards stop taking the 80-node cap.** | `workflow-model.ts` `TERMINAL` at `active` / `omittedNodes` | A skipped card that still blocks a child must stay drawn | Not built: reported to the Mac in round 28 as base code |
| 167 | **Triage ping ends `sole_waiters=N`.** | `_sole_waiters` + `_fmt_block_loop_detected` | A failed read must still send the ping | Kanban notifier only; no locale strings |
| 168 | **`kanban list --status ready` shows `ready=Ns`.** | `_ready_ages` in `_cmd_list` (`_REVIEW_TRANSITIONS`) | Must time from the newest transition of any kind (crash, review return); assignment does not reset. Round 31: a move into Ready with no event shows `ready<=Ns` (bound from the newest transition); no transition left shows `ready=?` | CLI only; no `hold=` token (that is 164) |
| 169 | **Review-requested ping ends `after_returns=N`.** | `_review_returns` + `_fmt_review_requested` | Each submission in one batch counts only earlier returns | Kanban notifier only |
| 170 | **`kanban runs --board-recent` error line under failed runs.** | `_cmd_runs` | Already existed; the gap was a multi-line or escape-coded error | CLI only |
| 171 | **Crash/timeout ping `streak=N`.** | `_fmt_crashed` / `_fmt_timed_out` | Breaker skips `rate_limited` and infrastructure runs; notifier does not know the limit | Not built: riskiest, dropped |

Ranking: built 167, 168, 169 and the 170 fix (one clean error line); 166 stays with the Mac; 171 dropped.

# Feature ideas, round 31 (2026-12-01)

Source: second Claude round 31 (`.lane/evidence/r31/ADVICE-20261201-060635.md`, via `ask-claude.sh`), asked after merging Mac tip `3f7f8c66` (R19: linked no-cwd rooms open in Pocket, completed-released pings). It also flagged one bug in round 30 code: the `kanban runs` summary line printed the raw first line (fixed, with whole-CSI stripping in `_one_line` and `specified` added to `_NOT_INTO_READY`).

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 172 | **Completion ping ends `after_returns=N`.** | `_review_returns` (adds `completed`) + `_fmt_completed` | Lifetime count, including returns before a reopen (same rule as 152/169); failed read must still send the ping | Kanban notifier only; no locale strings |
| 173 | **`kanban stats` "Longest in Ready" replaces "Oldest by creation".** | `_longest_ready` + `_ready_age_values` in `hermes_cli/kanban.py` | A bound competes with its bound value and keeps `<=`; unknown starts are counted, not ranked; JSON keeps `oldest_ready*` | CLI only |
| 174 | **`kanban assignees` rows end `oldest_ready=Ns`.** | `_cmd_assignees` + `_ready_age_values` | Unassigned cards and unknown starts do not count (unassigned is the 164 question) | CLI only |
| 175 | **`kanban list --status review` rows end `returns=N`.** | `_cmd_list` grouped `task_runs` count | Counts only this card's `changes_requested` runs | CLI only; the ping tokens are 152/169 |
| 176 | **`kanban list --status blocked` rows say `blocked=Ns` / `blocked=?`.** | `block_starts` in `kanban_run_activity.py` (shared with `longest_block`) | An older stop's kind/reason is no longer shown when a status event or an unlogged path re-blocked the card | CLI only |
| 177 | **`kanban list --status running` marks a review run.** | `_current_runs` + `current_review_runs` | CLI twin of desktop idea 28 | Not built: lowest rank, likely redundant |

Ranking: built the summary-line fix, 172, 173, 174, 175 and 176; 177 not built. Dropped by the advisor: blocked ping `repeat=N` (`BLOCK_RECURRENCE_LIMIT = 2` sends the second block to Triage, so it would always read 1).

# Feature ideas, round 32 (2026-12-01)

Source: second Claude round 32 (`.lane/evidence/r32/ADVICE-20261201-070236.md`, via `ask-claude.sh`), asked after the lead preferred visible Desktop keyboard/a11y and narrow-pane value over more CLI counters. It also found two low-risk bugs in round 31-32 code (both fixed: ended review run, block loop to Triage).

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 178 | **`/` focuses the board's card filter.** | `board.tsx` window keydown beside Escape | Must not take `/` from fields, dialogs, menus, IME | Not app zoom/Focus mode |
| 179 | **Arrows, Home, End move through the Work card list.** | `WorkView` nav `onKeyDown` | Kept out of `useCardListFocus` (Local Home uses it) | Desktop only |
| 180 | **Arrows walk board cards across lanes.** | `moveBoardCardFocus` on the lanes container | RTL mirrors Left/Right; collapsed lanes skipped | Desktop only |
| 181 | **Workflow: arrows follow dependency edges.** | `workflow-view.tsx` `Node`, `graph.edges`, `positions` | Omitted nodes not in `positions`; zoom buttons are the Mac's | Desktop only |
| 182 | **Narrow Work pane: selected card takes the whole pane.** | `kanban.css` container query + `data-selected` | Focus after All must wait for re-render | Not built: Mac owns narrow-window Work CSS; needs a lead/Mac answer |
| 183 | **Eye on the card under the Desktop watch.** | `$cardWatch` read once in `KanbanBoardPage`, `Card` `watched` prop | Same id on another board/profile must not show | Desktop only; 1 new string (en, th) |

Ranking: built the two fixes, 178, 179, 180, 181 and 183. 182 waits on the lead/Mac.

## Round 33 ideas (184-189)

Source: second Claude round 33 (`.lane/evidence/r33/ADVICE-20261201-080407.md`, via `ask-claude.sh`), asked for Desktop keyboard/a11y ideas that add no new visible element (the Mac reverted 183 under Addendum 27). It also found two focus bugs, fixed in 184 and 185.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 184 | **Workflow focus stays in the graph.** Show all paths and Escape in the inspector return focus to the selected node. | `WorkflowView` toolbar, `kanban-workflow-body` `onKeyDown` | Escape inside dialogs/menus stays with them | Desktop only |
| 185 | **Lane expand/collapse keeps focus**, plus `/` ignores a hidden keep-alive pane and filter ArrowDown can stop on a collapsed lane. | `Column` toggle + `useLayoutEffect`; `/` window listener | A lane that folds by itself must not take focus | Desktop only |
| 186 | **ArrowDown from the filter in Work and Workflow.** | `focusFirstFilterMatch` reads the view | Pending focus while loading unchanged | Extends 178 |
| 187 | **Escape in Work detail returns to the picked card.** | `WorkView` section `onKeyDown` | Fields and popups keep Escape | Not the drawer |
| 188 | **Board cards describe footer facts to screen readers.** | `cardFacts` beside `CardFooter`, `Card` `aria-description` | Conditions mirror the footer (marked `ponytail:`) | No visible change |
| 189 | **Typeahead in the Work card list.** | `moveCardFocus` in `work-view.tsx` | `/` and Space keep their meaning | Extends 179 |

Ranking: built 184-189 in that order, plus the round-32 risk fixes for 180 (edges, collapsed lanes) and 181 (Escape, root/leaf).

## Round 34 ideas (190-192) and round 33 risk fixes

Source: second Claude round 34 (`.lane/evidence/r34/ADVICE-20261201-095443.md`, via `ask-claude.sh`), asked again for Desktop keyboard/a11y ideas with no new visible element. It also found two small bugs in the round 33 code (doubled letters in the Work typeahead; Escape in Work detail with the picked card off screen), fixed in one commit.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 190 | **Running cards say how long they have run** to screen readers ("Running 10m", "Review run · 5m"), from the current attempt like the run clock. | `cardFacts` `running` entry; `CardFooter` tags the clock `data-fact` | Retried card must count from `current_run_started_at` | Extends 188; existing strings |
| 191 | **Work list cards describe column and assignee** (not for same-title twins, which show it), plus `aria-keyshortcuts`. | Card `Button` in `WorkView` | No double reading for twins | Attributes only |
| 192 | **Roster rows say their hidden state**: attention reason, opening, pinned, hidden; group rows say needs input; the active row has `aria-current`. | `BotRow` and `GroupRow` `RowButton` in `hermes-bots/bot-row.tsx` | Only one row current; no attribute when nothing to say | Not `monitor.tsx` / `workspace-actions.tsx`; `rowTooltip` (visible Tip) unchanged |

Round 33 risks: 188 now has one source (`cardFacts` words drive both the footer `data-fact` marks and the description; a test fails on drift). 184/187: switching to Workflow or Track work already clears the bulk selection and those views cannot add to it, so their focus-moving Escape never meets one; a test pins this (a mutation that keeps the selection fails it). 189: the typeahead buffer is per list element.

Not built this round: advisor ideas 2 (arrow keys through the roster, M) and 3 (Enter in roster search opens a single match). Both touch roster pane files that the lead should first confirm are not Mac-owned (`roster-pane-content.tsx`, `roster-pane-toolbar.tsx`).

## Round 35: owner decisions built, advisor fixes, ideas 193-195

Owner decisions (lead, 2026-12-01): 144, 154, 157, 159, 162 and 164 built; 158 handed to gateway-features (notifier path; request in its BRIEF.md). Source: second Claude round 35 (`.lane/evidence/r35/ADVICE-20261201-131525.md`, via `ask-claude.sh`). It found two bugs in this round's work, both fixed: the 144 toggle dropped keyboard focus to the page body when it went away, and 164 counted cards that an external control-plane lane claims for itself as "no bot can run" (the line now says "from this home" and splits `unassigned=` from `not_startable_here=`).

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 193 | **A card the retry limit stopped says "Retries stopped"**, not the `needs_input` kind left over from an answered question (badge and screen-reader text). | `board.tsx` `cardFacts` `blockKind` + `CardFooter` badge, gateway `retry_stopped` | Older gateway sends no flag: text unchanged | Existing badge and string |
| 194 | **`kanban boards needs-owner` rows show `waiting=Ns`; the oldest goes first among equal impact.** | `kanban_boards.py` `_cmd_boards_needs_owner` + `block_starts` | Timed from the newest block; no block event left reads `waiting=?` and sorts last | CLI; JSON gains `waiting_seconds` |
| 195 | **`kanban unblock` warns when a `needs_input` card is released with no `--reason`.** | `kanban.py` `_cmd_unblock` | Warning only, exit code unchanged; other kinds stay quiet | Pairs with 154 |

Not built: a screen-reader count of filter results (it would sit in the Work header the Mac is reshaping).

## Round 36: test-environment fixes, advisor fix, ideas 196-198

Source: second Claude round 36 (`.lane/evidence/r36/ADVICE-20261201-144935.md`, via `ask-claude.sh`). The 19 Python kanban failures from round 35 were 2 real fixture bugs (recovery probe) plus 17 test-isolation gaps (inherited `INVOCATION_ID`, missing aiohttp extra); all fixed in tests. It also found that 195 warned on an answered question the retry limit later stopped (fixed with the shared `needs_owner` rule).

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 196 | **Work detail says "Retries stopped"** in its Block reason row, like the board card. | `plugin_api.py` `get_task` sets `retry_stopped`; `drawer.tsx` Block reason row | Older gateway: no flag, row unchanged | Completes 193 |
| 197 | **`kanban show` has a `blocked:` line**: kind or "retries stopped", seconds since this block (`?` if unknown), the open question. JSON `blocked`. | `kanban.py` `_blocked_detail`, `_cmd_show` | Time from `block_starts`, never from `created_at` | CLI only |
| 198 | **`kanban list --status blocked` rows say `kind=retries_stopped`** for a newest `gave_up`. | `kanban.py` `_row_suffixes` | Only caller is the blocked/scheduled/review listing | Extends 149 |

Dropped: `asked=N` in needs-owner (`BLOCK_RECURRENCE_LIMIT = 2` sends a second block to triage, so the count says nothing).

## Round 37 ideas (199-201)

Source: second Claude round 37 (`.lane/evidence/r37/ADVICE-20261201-161315.md`, via `ask-claude.sh`). It found no defect in 195-198.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 199 | **Work detail reads the Block reason and Re-blocks tips to screen readers.** The Tip triggers cannot take focus, so keyboard users never heard them. | `drawer.tsx` Block reason / Re-blocks rows, sr-only span (pattern of `board.tsx` footer) | Double reading only if a trigger becomes focusable later | No visible change; existing strings |
| 200 | **`kanban show` `blocked:` line gives `failures=N/limit` and the last error** for a retry-limit stop; JSON `blocked.failures/limit/error`. | `kanban.py` `_blocked_detail` (reuses the loaded `gave_up` payload) | Unreadable or mistyped payload adds nothing | Extends 197 |
| 201 | **`kanban list --status blocked --block-kind KIND`** with the Desktop Block reason tokens. | `kanban_parser.py` list args, `_cmd_list` filter before JSON | Must copy the Desktop filter rule | Built round 38 on the one-reason rule |

Ranking: built 199 and 200. 201 waits on the owner question: the Work "Block reason" filter (`board.tsx` around 2281) lets a retry-stopped card with an old `needs_input` kind match both "Needs input" and "Retries stopped" (pinned in `board-presentation.test.tsx`), while the card, the detail and Needs owner now all say "Retries stopped". One-line change if the owner wants it consistent.

Lead decision (round 33 note, 2026-12-01): a card matches exactly one block reason; a retry-limit stop wins over a stale `needs_input`. Built in round 38 as a Desktop filter fix, then 201 on the same rule.

## Round 38 ideas (202-204)

Source: second Claude round 38 (`.lane/evidence/r38/ADVICE-20261201-180215.md`, via `ask-claude.sh`). It found no defect in the filter fix or 201, and confirmed every block-reason reader (card facts, drawer, `needs_owner`, `_row_suffixes`, `_blocked_detail`) now uses the same rule. It found one older, narrow race in dispatcher code (handed to gateway-features, see LANE-REPORT.md).

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 202 | **`kanban list --json` Blocked rows carry `block_reason`**, the `--block-kind` token, so a script knows why a card is in a filtered listing. | `kanban.py` `_cmd_list` (one `retry_stopped` read per listing, not `_task_to_dict`) | Key only on Blocked rows | Extends 201. Built |
| 203 | **`kanban show` has a `loop:` line** (`kind:recurrences`, JSON `block_loop`) when a block loop sent the card to Triage. | `kanban.py` `_cmd_show`, `block_loop_flags` | A card back in Triage another way gets nothing | Extends 163. Built |
| 204 | **A Work card with an error or critical warning says "Has errors" to screen readers.** The red icon was visual only. | `board.tsx` `cardFacts` + `data-fact` on the existing warning span; one string in 5 locales | Must stay in `cardFacts` (drift test) | Errors only filter's rule. Built |

## Round 39 ideas (205-208)

Source: second Claude round 39 (`.lane/evidence/r39/ADVICE-20261201-190119.md`, via `ask-claude.sh`). It found no defect in 201-204 and two nits (the second, an unsanitized `loop:` kind, has no writer that can trigger it today; not built).

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 205 | **A Blocked card in the Work list says why to screen readers** ("Blocked · Retries stopped · bot"). | `work-view.tsx` card `aria-description`; rule moved to shared `blockReasonWords` (`i18n.ts`, re-exported by `ui.tsx`), also used by `board.tsx` `cardFacts` | Same-title twin: sr-only span, visible line unchanged | Board card's one-reason rule. Built |
| 206 | **A workflow node says its block reason and "Has errors"** to screen readers. | `workflow-view.tsx` `Node` `aria-description`; shared `hasErrorWarning` / `ERROR_SEVERITIES` in `ui.tsx` | Uses the card's status, so Needs owner nodes get the reason too | Extends 181, 204. Built |
| 207 | **`kanban list --json` looped Triage rows carry `block_loop`** (the `show --json` shape) on any listing. | `kanban.py` `_cmd_list` (one `block_loop_flags` read, shared with `loop=`) | Only when the current Triage stay began with the loop | JSON twin of 163/203. Built |
| 208 | **`kanban show` says "unspecified" for an untyped block**, and JSON `blocked.reason` gives the list token. | `kanban.py` `_blocked_detail`, `_cmd_show` | None found | Advisor nit 1. Built |

## Round 40 ideas (209-211)

Source: second Claude round 40 (`.lane/evidence/r40/ADVICE-20261201-200338.md`, via `ask-claude.sh`). It judged the gave_up decision safe and the loop-kind allow-list correct (the Desktop tip already handles `kind: null`).

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 209 | **`_record_task_failure` writes `gave_up` only when the Blocked update changed one row**, so an owner-blocked or archived card is not relabelled "Retries stopped". | `kanban_db_dispatch.py` (dispatcher path) | n/a | Already built and deployed by gateway-features (rounds 30-31). Not built here |
| 210 | **An imported board keeps a card that stopped retrying Blocked.** Export/import reset the failure counter, so the importing machine respawned it. | `kanban_transfer.py` `_scrub_local_state` | Blocked rows keep the counter from an untrusted archive; it can only hold a card, never release it | Built |
| 211 | **The block-loop tip names the reason in the board's words** ("Needs input", translated), not `needs_input`. | `board.tsx` `blockLoopKindWords` (Block reason filter labels) | Kind outside the list: reason omitted | Built |

## Round 41 ideas (212-214)

Source: second Claude round 41 (`.lane/evidence/r41/ADVICE-20261201-210203.md`, via `ask-claude.sh`). It found that merge R29-R30 breaks no kanban reader.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 212 | **A watched card's second question sends its notice**, and Changes since last visit lists block loops and retry stops. | `kanban_delivery_view.py` `delivery_event_state`; `kanban_board_changes.py` `card_watch` kinds | A looped card reads Needs input / Blocked while in Triage | Extends card watch (rank 7) and board changes (rank 6). Built |
| 213 | **A watch on an archived card says it is gone** instead of staying armed. | `kanban_board_changes.py` `_watchable` | Skipped stays armed (can be undone) | Built |
| 214 | **The watched-card notice names the card and says Open card.** | `card_watch` match `title`; `completion-notify.ts` `emitWatchedCardNotice`; `card-watch.ts` | Older gateway: ID as before | Built |

## Round 42 (lead note round 37)

Source: lead decision (watched card retry stop, Block loop label) and second Claude round 42 (`.lane/evidence/r42/ADVICE-20261201-230125.md`, via `ask-claude.sh`). The advisor found no defect in the two lead-note commits.

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 215 | **A watch on a card without a contract ends when it finishes**, with one "Task completed" notice; before, it stayed armed forever and the regular notice was hidden. | `kanban_board_changes.py` `card_watch`, `_has_contract`; `completion-notify.ts` `emitWatchedCardNotice` | An older Desktop reads the new outcome as "needs input" | Built |
| 216 | **Changes since last visit says Retries stopped** for a retry-limit stop, like the card, filters and CLI. | `kanban_board_changes.py` `board_changes`; `work-text.ts` `boardChanges.states` | None known | Built |
| 217 | **A visit row whose state this Desktop cannot name reads Unknown** instead of showing no state word. | `board-changes.tsx` state span | None | Built |

## Round 43 (lead note round 38)

Source: lead decision on 215 (keep; exactly one completion notice) and second Claude round 43 (`.lane/evidence/r43/ADVICE-20261202-000159.md`, via `ask-claude.sh`). The advisor found three paths that broke "exactly one notice".

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 218 | **A watched finish keeps the "Verification not run" warning** the regular notice would have shown. | `card_watch` `verification_not_run`; `emitWatchedCardNotice` | Older Desktop ignores the flag | Built |
| 219 | **A watch ends on any finish, contract or not**; a contract card finished without review had zero notices and an endless watch. | `card_watch` (drops `_has_contract`) | None known: review goes through `request_review` | Built |
| 220 | **A watch belongs to the connection, not the profile**; boards are shared, so a profile switch gave two notices. | `card-watch.ts` `storageKey`, legacy key read | Old per-profile key is read, never removed | Built |
| 221 | **Deleting another card does not end a watch as gap** (zero notices). | `card_watch` anchor/hole check | A hole is no longer reported inside a watch window | Built |
| 222 | **Changes since last visit: a deleted card is not a history gap.** Same hole defect in `board_changes`. | `kanban_board_changes.py` `board_changes` gap check | Gap check stays strict; reader built (a `deleted` record listing the removed IDs, below the record's own ID); writer requested from gateway-features | Built (reader) |

Source: advisor round 44 (`.lane/evidence/r44/ADVICE-20261202-003029.md`).

| # | Idea and owner value | Hook | Risk | Overlap |
|---|---|---|---|---|
| 223 | **An ended watch says what ended it**: finished or stopped retrying, not "needs input". | `card-watch-button.tsx` status; `work-text.ts` `watch.completed/retriesStopped` | None | Built |
| 224 | **A watch on a removed card offers Stop watching, which clears it**; "Watch again" always failed. | `card-watch.ts` `toggle`; `card-watch-button.tsx` label | A restored card must be watched again by hand | Built |
| 225 | **A visit row's card button says its state and time** to screen readers. | `board-changes.tsx` `aria-description` | None visible | Built |
