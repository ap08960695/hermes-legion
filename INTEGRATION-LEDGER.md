# Desktop integration ledger

Driver `3a7a4a11`. Counts use the local lane tips below, in reverse log order with merges excluded. All entries were marked `+` by `git cherry`. A pending entry has no equivalence verdict yet. Documentation skips use the changed paths.

| Lane | Tip | Candidates | Picked | Skipped | Pending |
| --- | --- | ---: | ---: | ---: | ---: |
| v037-features | `3e97f5af` | 446 | 124 | 262 | 60 |
| codex-release | `843f9cfa` | 197 | 119 | 78 | 0 |
| codex-desktop-ui | `dc7fa509` | 596 | 161 | 107 | 328 |
| codex-flakes | `85761faa` | 230 | 100 | 16 | 114 |
| codex-perf | `b03e90d8` | 148 | 79 | 31 | 38 |
| codex-desktop-features | `39ac679b` | 188 | 154 | 2 | 32 |
| codex-security | `dc154564` | 14 | 13 | 1 | 0 |
| Total | | 1819 | 750 | 497 | 572 |

B1 applies the selected v037 changes in chronological order to the final Desktop source. The overlay carries the merged files and digests. The driver stable-full patch is unchanged. The driver drawer layout and double-click regression are preserved. Integration fixes `87192bc5` and `50249753` cover Electron error wrapping and the discard deadline. The bundled gateway lacks the bot builder and proposal routes. Desktop tests use synthetic replies.

B2 adds weekly and schedule information, clearer deletion warnings, localized Work copy and refresh guards. The new fields are optional. Integration tests exposed a gateway capability surviving a switch and a crash when a schedule received an invalid time. Fixes `7fa578f6` and `b9e4b746` cover both.

B3 integrates ten unit and rounding fixes in source order. The installer tests extend the existing stage timer suite. Integration commit `813e752d` shortens the socket fixture prefix for deep Linux checkouts. The original assertions remain in force. Pending entries for other lanes reflect their refreshed local tips.

B4 adds the board notification warning and related socket tests. Integration fix `d78e3ac5` clears the prior board’s timer and supplies Thai copy. Outside the five-lane totals, driver commit `fc64627e` (test: wait for the Settings router commit after focus) was ported as `22e140d5`. A delayed navigation reproduced the failure on the pre-batch source. The test still checks focus, replacement, preserved parameters and no saves.

B5 connects Running now and Work per bot to the existing gateway routes. Integration fix `280968c3` isolates cached counts by page and sends workload clicks from History to Current. It preserves the existing panel redraw budget. The driver’s shared patch and gateway remain unchanged.

B5 suite bisection passed at `222aec24` and first failed at `9626e070`. Its five hard-coded product names were dropped in `293e0ee0`. The driver brand baseline and every assertion are unchanged. The workload feature remains counted once.

B6 adds keyboard review to Waiting for you and Telegram and LINE subscriptions to writable cards. Integration fix `5975a01d` protects keyboard decisions and Undo. Fix `2e3d7c4e` checks board access again at confirmation and handles invalid replies. The new channel tests use simulated replies. No gateway or stable-full changes.

B6 verification found one unhandled Radix focus timer after the profile rail tests. B5 recorded the same stack in the same unchanged file. The old profile rail suite passed alone. Driver test fix `92cfc303` was ported as `30d42efb` outside the five-lane totals. It lets pending focus events finish before jsdom teardown without excluding tests or suppressing errors.

B7 groups board Markdown copy with its three dependent fixes, in source order. The driver’s History paging can leave hidden rows in the loaded data. Integration fix `a0eb3724` copies only rendered cards in Current and History, ignores stale clipboard responses and restores keyboard focus. Fix `e63250d0` distinguishes no visible cards from an empty board and keeps the clipboard intact. The workload panel and stable-full layer are unchanged.

B8 integrates the Create with AI and Captain review changes through `0ef662d3`. The driver exports the sandbox from a separate module. The first pick uses that import. Integration fix `a3105be8` isolates the options cache, handles malformed gateway errors, blocks approval when requested tools cannot be verified and preserves focus outside the inbox. The Monitor test allows exactly one options GET. The bundled gateway still lacks these routes.

B9 covers the hidden-window performance group and the proposal label through `0f7bc372`. Integration changes `8d034194`, `f7a3360a` and `dff69917` cover clock sharing, log completion and pairing resumption. Fix `0351bf7b` keeps readable proposals on screen when another draft is malformed. Baseline regression tests used simulated time and local fixtures.

B10 integrates 14 v037 changes in source order through `32c01c45`. Fix `f9523163` keys the default board by its resolved name, bounds restored lists and keeps cards available when History is incomplete. Fix `7613f158` preserves comments with invalid dates. Fix `c951ec2f` handles missing flags. Fix `6f044106` replaces the internal unassigned filter value with the menu label. The driver keeps its local filter state, clipboard fallback focus and stable-full patch.

B11 completes the v037 snapshot through `c74e747e` with 12 chronological picks. The board trail first changed the full patch, then moved to the overlay alongside History Retry. Both are integrated in the overlay with the driver’s extra status and accessibility checks. Fixes `0697fe88`, `1854d23b` and `19ae2262` cover malformed drafts, keyboard focus and changing run start times. Optimization `71322fae` avoids repeated copies of the same card’s event history.

B12 covers two later v037 commits through `c811e738`. The driver already filters malformed error reasons. The imported model list fallback prevented a missing list from leaving Create with AI loading. Tests of the import exposed null entries, an unavailable default and a stale choice after a failed reload. Fix `0a55050a` covers those cases in the dialog. The driver stable-full layer is unchanged.

B13 starts codex-release with four picks in source order through `172ef6d8`. The setup commit is partial. Its telemetry and consent changes need a separate owner decision. The native installer check uses the driver channel strategy. A legacy native build without channel metadata must use a verified replacement build. Integration fix `89311fa8` separates the last save from a trailing settings read and keeps full ordering for profile changes. The stable-full layer is unchanged.

B14 reviews codex-release through `06a8f6b5`. Nine picks preserve pending Inbox edits, check board history across pages and verify bot choices and receipts. Captain checks apply to Team room. The separate chat proposal editor, Local bot RPC and packaging pipeline would require substantial changes. The driver gateway and stable-full patch are unchanged. Desktop bot calls use simulated replies in tests.

B15 completes codex-release through `1e56a0a6`. Five chronological picks defer collapsed history rows and guard Create with AI and Team room. The REST dialog uses its actual options request and connection scope. No Local catalog, alternate chat editor, gateway or stable-full changes.

B15 bisection passed at `54b856b1` and failed at `c58ea4d2`. Integration fix `cfbf94ac` drops both hard-coded brand names while retaining the reserved-name guard. The baseline and assertions are unchanged. Integration fix `8a1a1f66` keeps cards reachable below expanded changes. The Local walkthrough also reproduced a clipped Activity region on the prior build at high zoom. Fix `e09ed98f` fits the region under the wrapped header and extends the same test.

B16 ports the first six Settings fixes from codex-desktop-ui. Integration fix `33241fcb` applies the options toggle after focus. Electron reproduced five failures on the previous build, the model overlap after the combobox change, and a second click reopening the list. The shared fixture closes each app and mock server and cleans its own sandbox. The driver stable-full patch is unchanged.

The totals count each source SHA once. The desktop-features tip shares 440 entries with desktop-ui. The security tip shares 131 with v037-features. No codex-review branch was found locally or on Mac. The release check uses the public snapshot inventory.

B17 ports thirteen changes from codex-security into the Desktop overlay. The stable-full layer remains unchanged. The previous source reproduced plugin replacement after an inspection failure and Markdown formatting of literal board text. The full suite used short temporary roots after reproducing two socket path failures on both trees. No test was disabled. Three newer Team results commits are queued for desktop-features.

B18 integrates nine Files changes from desktop-features through `4dde2b59`. Integration fix `7fa3e635` retires pending previews when another dialog opens. A delayed response had opened Edit over an unsaved draft and redirected Save to the wrong page. The isolated readback confirmed the original stayed at revision 1 after the fix. Linux Electron verified lookup and a saved revision in an isolated collection. The driver stable-full layer is unchanged.

B19 integrates nine Workflow fixes from desktop-features through `580a129c`. Integration fix `e839f1c8` keeps confirmed links available when an incomplete summary would crash the inspector. The driver labels and notification settings are retained. Linux Electron checked English and Thai at five widths with simulated replies. At 600 px a focused card previously extended 44 px outside the graph. The new build kept it 13 px inside.

B20 integrates board paging and weekly activity through `78677808`. Bisection passed four plural tests at `fb7b1a11` and failed three at `61c5af21`. The replacement adds all three missing formats and three regression cases. The driver keeps a panel mounted during ordinary filtering. The replacement test supplies an unresolved board snapshot to exercise a real unmount. Integration fix `827003a7` rejects invalid report dates before formatting and caching. A reader can retry without reopening the board.

B21 integrates local chat search through `dda923eb`. Integration change `91a6d49c` limits action checks to result IDs across all four History groups. The original restrictions on same-ID results remain. A comparison of 2,000 synthetic cases preserved result order, loaded row identity and action restrictions. Electron checks used English labels with English and Thai queries.

B22 integrates board filters and bulk actions through `5ec2b805`. Integration fix `73eb33ed` hides the chip count on placeholder and failed reads and prevents a duplicate announcement. The latest v037 draft and proposal guards are already covered. The driver overlay keeps the pinned base unchanged.

B23 addresses one History scrolling problem. The initial pane rendered every loaded chat. The scroll range, pane height and key cache changes depend on each other. Tests of the bounded list exposed the search and enlarged text regressions. Applied the five related changes in source order, leaving unrelated entries pending.

B24 integrates the History crash fix and dependent optimization. A four-row comparison caught a stale fork appearing under the wrong parent. Integration fix `47b23687` resolves duplicates in displayed order while keeping both walks iterative. The final result matched the driver on 8,000 seeded comparisons. The suite also exposed a timing issue in the existing name conflict checks. Test commit `e2432503` waits for the exact field to receive focus after the alert renders. Test commit `bf38d1f4` waits for the Team room resize observer before simulating growth. Both timing issues reproduced on the pre-batch source.

B25 improves History group contrast and avoids rebuilding profile and connection keys when heights change. The driver fixture has no Latest filter. The contrast check shares its existing History journey and preserves all scrolling and focus checks. The per-list key cache is replaced with the row array. The driver stable-full layer is unchanged.

B26 preserves the order of hidden History chats and reduces repeated drag lookups on scroll. The Linux Electron fixture reorders two pairs by keyboard, filtering by Unread for the second move. It checks both pairs when the filter clears. The original preview, focus, search, contrast and scrolling checks remain in place. No change to stable-full.

The suite exposed a missed Confirm click in the unchanged handoff dialog. Outside the lane totals, driver fix `c09964dc` (handoff Confirm accepts a click as soon as it appears) was ported as `ff7486ff`. The immediate-click regression failed before the fix. The double-submit and uncertain outcome checks remain enabled. Integration test fix `aa781a97` runs the virtualizer callbacks while the test window is open. Both scroll tests previously left a timer behind. Two socket fixtures failed on the pre-batch tree too with longer temporary paths. The full suite uses short temporary directories.

B27 reuses the local calendar boundaries while grouping History. The driver still formats dates in the app language. Both builds produced identical rows and dividers across 10,752 comparisons including daylight saving changes, the local 4 a.m. rollover, all week starts and limits on visible groups. The Linux Desktop checks used 5,000 sample chats. Faster grouping alone does not establish faster navigation.

B28 reduces the work of finding pinned conversations in History and the command palette. The driver still checks pending changes against both the live ID and its compression root. A seeded comparison matched the same objects in the same order for 20,000 lists.

B29 keeps Captain proposal actions disabled until the list refresh finishes. A delayed synthetic response reproduced two requests for a repeated click on both actions. The fixed build sent one per decision. Existing connection, draft, receipt and focus safeguards remain in force.

B30 skips grouping independent History chats by connection and profile when all lineage roots differ. Repeated roots still take the owner-aware path. The integrated source matched object identity, order and branch markers in 20,000 comparisons. The profile menu test now waits for the scheduled focus event before releasing the test document.

B39 covered the Activity drawer and Inbox. Remaining v037 checks include invalid times in the post-mortem timeline, team feed, scheduled missions and unblock map.

B31 integrates History drag preparation without changing the driver’s section controls or project layout. The saved order matched the prior code in 20,000 synthetic cases. Linux keyboard and pointer checks covered unread filtering and collapsed date groups.

B32 integrates a single-day cache for History grouping. Each pass uses fresh local boundaries. The driver retains its app-language date formatters.

B33 restores History and the sessions sidebar when a chat has an invalid activity time. The driver keeps its localized date labels and title rules. Undated chats keep their place in a custom order and follow the preceding divider when it is collapsed.

B34 keeps the current chat in History after compression when timestamps are invalid. Only repeated roots need owner comparisons. The driver retains its branch ordering, profile handling and localization. The session menu tests now wait for the queued focus event before cleanup finishes.

B35 integrates five History changes in source order. The gateway supplies the Desktop catalog when a Thai overlay or language pack registers Thai for the active profile. A clean profile still defaults to English. The source kit keeps the driver’s locale registry, character controls and stable-full layer. The offline catalog loader returned all 20 added strings with an isolated Thai overlay. Linux Electron replayed that catalog against synthetic chats.

B36 integrates both History performance changes from the latest feature pass. The driver kept its existing session header and project controls. The same row and divider sequences were returned for 10,000 generated lists across two time zones. No change to stable-full or the gateway.

B37 integrates the History measurement fix. The original virtual list placed the next chat at 28 px under a 40 px row. The regression now checks the measured offset. Stable-full and the gateway are unchanged.

B38 integrates the two new desktop-features changes. With one fork among 500 unrelated chats, the previous History walk read those profiles 2,000 times. The budget now allows one read per unrelated chat. A comparison of 5,000 generated cases found identical chat objects, order and branch markers. The profile dialog tests wait for the queued focus restoration before teardown.

B39 integrates three Work and Inbox fixes from v037-features. Four regressions cover null Activity payloads, invalid mission step times, pending questions and receipts, and mixed valid and invalid waiting panel times. The integration keeps the driver’s approval and history logic unchanged. Desktop feature change `93c5b01a` is queued for a separate batch.

B40 integrates both History ordering changes. The driver used to sort dated roots whenever a branch or missing date appeared, copy all rows even when none were hidden and sort already ordered fork families. The integration preserves its iterative walk and checks for newer descendants before skipping the sort. Synthetic comparisons matched the driver on 10,000 branch arrangements and 3,000 date and visibility cases.

B41 removes the remaining full-page sidebar sort when History opens with chats already in newest-first order. The same check runs inside each messaging platform after removing pinned conversations. A late reply still moves its chat ahead of older activity without changing the source page. Tied chats keep their incoming order.

B42 uses visible ids for unambiguous History branches. Duplicate roots and compression aliases still use the full connection and profile index. The driver keeps conflicting branches under the first parent in display order. The four new v037 error messages remain queued separately.

B43 defers the pin index until a local lookup or reorder needs it. Server pins remain visible before local sync. The three new v037 error fixes stay in the separate gateway message queue.

B44 restores manual History order in one pass over each input list. New chats stay above the saved block and older pages stay below. Three new v037 fixes for gateway messages remain queued separately.

B45 fixes a stack overflow in manual History ordering for large groups of branches. Already ordered date groups skip sorting. Verified against the previous ordering on 10,000 generated lists and checked all 150,000 distinct child rows in a single move.

B46 avoids indexing unrelated profiles when a compressed chat has a unique root and visible ID. The driver still resolves conflicting parents in display order. Row identities, order and branch stems matched the previous version for 10,000 generated lists in both order modes.

B47 addresses a release blocker from the Thai startup checks on both sides of B46. The saved language now takes priority if the language pack arrives during system detection. The existing resolver keeps the system fallback for an unavailable language.

B48 shares a single list of IDs per compressed conversation when checking status. The first lookup read each of 128 IDs once, down from 16,512 reads. Checks against the previous build matched 130,000 lookups, including overlaps and changes to returned lists.

B49 adds six Thai History labels. The installed language pack now supplies both the unread tooltip and its accessible name.

B50 integrates both Thai chat origin tooltips with the Sessions heading and action label required by the feature test.

B51 integrates the Sessions settings series and the two prepared bot patches on top of 779fcece. Keep the existing mutation API for other callers. The two new Electron specs import createSandbox directly from the integration fixture module.

Next desktop-features entry is `3a7aa997` for same-title cards in board visits. Next desktop-ui entry is `332e40ba`. Linked-card highlighting still requires links alongside compact step previews.

## v037-features

| Source | Decision | Subject | Reason or destination |
| --- | --- | --- | --- |
| `b84b4533` | Skipped | docs: round 72 auto-continue 1/4 report (live smoke blocked on gateway access) | Report only |
| `faf1565e` | Skipped | docs: round 72 auto-continue 2/4 report (no new work) | Report only |
| `1cd6ac81` | Skipped | docs: round 72 auto-continue 3/4 report (no new work) | Report only |
| `813e658d` | Skipped | docs: round 72 auto-continue 4/4 report (no new work) | Report only |
| `990936b7` | Picked | feat(desktop): discard a try-set from its card, with a confirmation that names the impact | B1 `6ed00150` · The driver exposes the discard route but has no confirmation or discard action. |
| `a28a31a4` | Skipped | docs: round 73 lane report (try-set discard, route-level smoke) | Report only |
| `ed6372bf` | Skipped | docs: round 73 auto-continue 2/4 report (no new work) | Report only |
| `b617aa85` | Skipped | docs: round 73 auto-continue 3/4 report (no new work) | Report only |
| `2e9d3a8a` | Skipped | docs: round 73 auto-continue 4/4 report (no new work) | Report only |
| `155b63f0` | Picked | fix(desktop): find a try-set's card from a way's parent link | B1 `b79ce510` · The driver uses the try key as the root. Keep the drawer in its scrolling body. |
| `ab5c8f7d` | Skipped | test(desktop): Electron smoke for ideas and try-sets against a disposable gateway | Standalone disposable gateway smoke harness for ideas and try-sets. No runtime change or exercise of the stream warning. |
| `ea249441` | Skipped | docs: how to run the Desktop ideas/try-set smoke on Linux and macOS | Documentation or evidence only |
| `18723df0` | Skipped | docs: round 74 lane report (Electron smoke, try-set root fix) | Report only |
| `3f1be7e6` | Skipped | docs: round 74 auto-continue 2/4 report (no new work) | Report only |
| `67313b8a` | Skipped | docs: round 74 auto-continue 3/4 report (no new work) | Report only |
| `7fc27a7e` | Skipped | docs: round 74 auto-continue 4/4 report (no new work) | Report only |
| `e4470ca1` | Picked | fix(desktop): friendly notices for try-set creation, no machine wording | B1 `92fc43a3` · Initial pauses and planned completions otherwise raise misleading notices. |
| `38867e2b` | Skipped | feat(desktop): gated client core for mission-workflows v1 | Only the fixture tests call the new workflow client. No Desktop surface uses it. |
| `cd2b2a8b` | Skipped | docs: round 75 lane report | Report only |
| `31306228` | Skipped | docs: round 75 auto-continue 2/4 report (no new work) | Report only |
| `7bd7d01f` | Skipped | docs: round 75 auto-continue 3/4 report (no new work) | Report only |
| `72509219` | Skipped | docs: round 75 auto-continue 4/4 report (no new work) | Report only |
| `d0668616` | Skipped | test(desktop): Electron smoke for board changes, week summary and card watch | Standalone disposable gateway smoke harness for board summaries and watches. No runtime change or exercise of the stream warning. |
| `7ec36f70` | Skipped | docs: board changes, week and watch smoke | Documentation or evidence only |
| `60c0ad6a` | Skipped | docs: round 76 lane report | Report only |
| `c587fdd3` | Skipped | docs: round 76 auto-continue 2/4 report (no new work) | Report only |
| `742a8e94` | Skipped | docs: round 76 auto-continue 3/4 report (no new work) | Report only |
| `69fa75f2` | Skipped | docs: round 76 auto-continue 4/4 report (no new work) | Report only |
| `f0d2e100` | Picked | feat(desktop): statusbar says notifications are paused when the events stream is down over 30 s | B4 `010442a9` · Show a warning after the board event stream has been disconnected for 30 seconds. The driver exposes no stream state. |
| `a6c52acb` | Picked | feat(desktop): a failed-card notice opens the card on its own profile | B1 `4879b566` · Recover the original Local profile after a switch. |
| `0d5bbf9a` | Picked | feat(desktop): week summary lists failed and rate-limited runs per bot | B2 `8d104c7b` · Expose weekly failure and rate limit counts by bot. Omit the unrelated paused-stream test edit. |
| `c5d609ab` | Picked | feat(desktop): 5 s Undo before an idea is accepted or dismissed and before a try-set is discarded | B1 `3aa9ba1f` · Give owners time to cancel decisions before submission. |
| `71714d08` | Picked | feat(desktop): a schedule row shows which open card holds it back | B2 `550ec1b4` · Show the blocking card when supplied by the gateway. |
| `c4b95323` | Picked | fix(desktop): English counts use the CLDR plural category (1 review wait, 1 run) | B2 `6ca9ed9f` · Correct singular review waits and run counts. |
| `661371b4` | Skipped | docs: round 77 lane report | Report only |
| `59923ae3` | Skipped | docs: round 77 auto-continue 2/4 report (no new work) | Report only |
| `7911489e` | Skipped | docs: round 77 auto-continue 3/4 report (no new work) | Report only |
| `3f2133c0` | Picked | test(desktop): pluginSocket reports onState on open, drop and scope change | B4 `0f55c1af` · Exercise open, disconnect, reconnect and profile changes through the plugin socket. |
| `b6b6358b` | Picked | fix(desktop): cron delete confirm names what is lost (no undo window; a delayed delete could still fire the job) | B2 `68bd8fee` · Explain that deletion removes the prompt and schedule before the owner confirms. |
| `f2cbb44a` | Picked | feat(desktop): a schedule row shows runs and worker time over 7 days from runs_7d and runtime_7d_s | B2 `5695420f` · Display optional weekly runtime and run counts. |
| `7ca2adf8` | Picked | feat(desktop): blocked view badges for review_overdue and runtime_near_limit, signals=true only when the gateway advertises it | B2 `04ab676f` · Ask for blocked signals only when advertised. |
| `c5442cb2` | Skipped | docs: round 78 lane report | Report only |
| `eafc88cc` | Picked | fix(desktop): undo holds are per idea, keyed by decision and assignee; a held send that throws is reported, never lost; Undo pauses on focus and clears its toast | B1 `456095c2` · Keep independent decisions and release the lock when dispatch fails. |
| `ac9a3430` | Picked | fix(desktop): notifications-paused stays off when no events stream is dialled, drops the unproven retry promise, uses a defined colour | B4 `fe26e78e` · Keep connections without an event stream quiet and avoid promising retries. |
| `199ea5b7` | Picked | fix(desktop): a slow profile handoff from an alert no longer navigates back to /kanban after the owner left | B1 `fc52b765` · Keep the page the owner chose during an asynchronous handoff. |
| `2db588b6` | Picked | fix(desktop): ja, zh and zh-hant translate the Undo, ideas, schedules, week and blocked-badge copy | B2 `d56f73e5` · Replace English fallbacks in Japanese and both Chinese variants for the selected Work sections. |
| `1cba5bba` | Skipped | docs: round 79 lane report | Report only |
| `222aec24` | Picked | feat(desktop): Running now strip from GET /workers/active, rows open the card, 404 hides it, 120 s heartbeat rule shared with the card arc | B5 `1345d78c` · Show active workers and open their cards. The driver has a worker endpoint and no equivalent panel. |
| `9626e070` | Picked | feat(desktop): Work per bot table from GET /stats by_assignee, Ready/Running/Blocked only, non-profile assignees shown as self-claimed lane | B5 `8cf5ea79` · Show Ready, Running and Blocked counts per bot. Team availability shows different totals. Dropped the original wording after bisection, replaced in `293e0ee0`. |
| `3b06949a` | Picked | feat(desktop): Owner Inbox keyboard triage j/k/Enter/a/d/u on the list, a and d only after the command is on screen, existing Undo, roving tab stop | B6 `3fe075d4` · The driver can review commands and undo a decision but lacks row shortcuts and localized keyboard help. |
| `8f1780c8` | Skipped | docs: round 80 lane report | Report only |
| `f1cab2cd` | Skipped | docs: round 80 report marks the push | Report only |
| `de6dde37` | Skipped | docs: auto-continue 1 report, nothing left | Report only |
| `9903fdd2` | Skipped | docs: auto-continue 2 report, nothing left | Report only |
| `969f9382` | Skipped | docs: auto-continue 3 report, nothing left | Report only |
| `079725fa` | Skipped | docs: auto-continue 4 report, nothing left | Report only |
| `a8197293` | Picked | feat(desktop): Running now flags a run past its own max runtime (chip and row label), nothing shown when no limit is on record | B5 `e2a46af4` · Flag only runs that have exceeded their own reported time limit. |
| `726e6423` | Skipped | docs: round 81 report | Report only |
| `845dbc49` | Skipped | docs: auto-continue 1 after r81, nothing left | Report only |
| `d3a85fdb` | Skipped | docs: auto-continue 2 after r81, nothing left | Report only |
| `164768da` | Skipped | docs: auto-continue 4 after r81, nothing left | Report only |
| `10f568b3` | Skipped | fix(desktop): Workflow skipped cards no longer count toward the 80-node cap, a skipped blocker of an open card is still drawn | Bypasses the node limit for every skipped ancestor. Needs bounded traversal before integration. |
| `b0a70ac3` | Picked | feat(desktop): per-card Telegram/LINE home-channel switches in the card drawer, confirm names who gets messages, disabled with the reason when the route 404s | B6 `3237e8cc` · Connect the existing home channel routes to a per-card confirmation. Preserve the driver’s scrolling drawer body. |
| `8c1afb74` | Skipped | docs: round 82 report | Report only |
| `46aed66a` | Skipped | docs: round 82 report, gitleaks scope stated exactly | Report only |
| `3c8b809c` | Skipped | docs: auto-continue 1 after r82, nothing left | Report only |
| `95ba9477` | Skipped | docs: auto-continue 2 after r82, nothing left | Report only |
| `f50552f6` | Skipped | docs: auto-continue 4 after r82, nothing left | Report only |
| `b0c4f380` | Skipped | docs: round 83 report | Documentation or evidence only |
| `795ecaef` | Skipped | docs: auto-continue 1 after r83, nothing left | Report only |
| `3c3eb47a` | Skipped | docs: auto-continue 2 after r83, nothing left | Report only |
| `658ca7e7` | Skipped | docs: auto-continue 3 after r83, nothing left | Report only |
| `f25c4100` | Skipped | docs: auto-continue 4 after r83, nothing left | Report only |
| `30ef808a` | Picked | fix(desktop): try-set root card's own blocked event no longer toasts needs-input | B2 `088ef0e2` · Try-set notification fix and tests. B6 `418f8d3e` ports the channel reply handling and tests from this same commit, counted once. Filters remain separate. |
| `bc44224f` | Picked | feat(desktop): Work-per-bot cells open the board filtered to that bot | B5 `251a85c9` · Use nonzero counts as keyboard-accessible links to a bot’s cards. |
| `8ee564c5` | Picked | feat(desktop): copy the visible board as Markdown, with selected-text fallback | B7 `b9264f6f` · The driver lacks board copy. Add Work actions, selected-text fallback and five locales. Keep the workload panel unchanged. |
| `a0efff1e` | Skipped | docs: round 84 report | Report only |
| `c0362ed5` | Picked | feat(desktop): board status filter (Ready/Running/Blocked); Workload cell sets bot and status | B5 `af3dd005` · Add the status filter and apply both bot and status from a count. Keep the driver’s local filter state. |
| `85c8c06c` | Picked | fix(desktop): try-set park toast filter decided from the card's own events, no gateway probe | B2 `bdc4fab4` · Identify planned roots from events without a gateway request. |
| `a0e018cb` | Skipped | feat(desktop): focusing a card marks its linked parents and children, with a spoken count | Requires a gateway change or an extra board read. Current requests omit links. Requesting them turns off compact step previews. The proposed fixture supplies links regardless of the request. |
| `c96f0f2b` | Skipped | docs: round 85 report | Report only |
| `59d3c1c3` | Skipped | docs: round 85 report typo fix | Report only |
| `5ec08af5` | Skipped | docs: round 86 report (nothing left under auto-continue rules) | Report only |
| `cd04867c` | Picked | feat(desktop): recently opened cards list and copy card as Markdown | B10 `f21cc945` · Open recent cards from Work and copy one card with its latest comments. This differs from copying the visible board summary. |
| `d4ea752a` | Skipped | docs: round 90 report | Report only |
| `0e0e0d9b` | Skipped | docs: round 91 report | Report only |
| `32a0a0e2` | Skipped | docs: round 92 report | Report only |
| `b117854a` | Skipped | docs: round 93 report | Report only |
| `8b2a42ff` | Picked | feat(desktop): step to previous/next card in the column from the card drawer | B10 `787a3356` · Step within the current column using drawer buttons or Alt and the up or down arrow. Keep editing shortcuts inside fields. |
| `2fc4fe07` | Skipped | docs: round 94 report | Report only |
| `58ba8674` | Picked | fix(desktop): recent cards take the title from the full board, not the filtered view | B10 `4c68de8d` · Use unfiltered board titles when a filter hides an opened card. |
| `23cce5a1` | Skipped | docs: round 95 report | Report only |
| `72ffa27f` | Skipped | docs: round 96 report | Report only |
| `b9007a50` | Skipped | docs: round 97 report | Report only |
| `dae3f7e9` | Picked | feat(desktop): recent cards keep across restarts, copy id/title, mark cards gone from the board | B10 `38ca1269` · Restore local card history with copy actions for title and ID. Separate lists by connection, profile and board. |
| `f0550f19` | Picked | fix(desktop): recent cards follow profile delete/rename; a card gone from the board is not opened | B10 `b9650d2f` · Carry history through profile changes and disable cards known to be gone. Partial History responses remain inconclusive under f9523163. |
| `d726650a` | Picked | feat(desktop): active-filter chips with Clear all and a 'showing n of total' count under the board header | B10 `c2feaedc` · Expose active filters and the Current count. Preserve local filter state and focus restoration after copying in the driver. |
| `0af72a4e` | Skipped | docs: round 98 report | Report only |
| `e6687083` | Skipped | docs: round 99 report | Report only |
| `09850c84` | Picked | fix(desktop): profile delete/rename only touches recent cards of its own connection | B10 `3ae6b9cf` · Pass the affected connection through profile deletion and local rename. |
| `e15b54d3` | Skipped | docs: round 100 report | Report only |
| `9a12b37f` | Picked | fix(desktop): recent-cards storage keeps at most 50 lists | B10 `82ef90ae` · Evict the oldest list after fifty. Also enforce the limit when reading existing storage in f9523163. |
| `16822e3f` | Skipped | docs: round 101 report | Report only |
| `94e3a6b1` | Skipped | docs: round 101 report correction | Report only |
| `f27302a8` | Picked | fix(desktop): renaming a profile onto an existing name merges recent cards instead of overwriting | B10 `b76e5842` · Merge destination history on rename and keep the most recent eight distinct cards. |
| `58ec5e18` | Skipped | docs: round 102 report | Report only |
| `80306014` | Picked | fix(desktop): recent cards drop duplicate ids found in saved storage | B10 `992f280a` · Discard duplicate card IDs on restore so each button has a unique key. |
| `cc427deb` | Skipped | docs: round 103 report | Report only |
| `21051e61` | Picked | fix(desktop): recent cards ignore empty or foreign saved entries so they cannot evict real lists | B10 `d11fc56f` · Ignore unusable rows before evicting a valid list. |
| `5a9f4f45` | Skipped | docs: round 104 report | Report only |
| `b5403c78` | Picked | fix(desktop): recent cards ignore saved keys that are not a JSON array so rename cannot rewrite them | B10 `8f2f6bfa` · Reject non-array storage keys. Integration checks the three key fields and blank IDs too. |
| `cb24b96a` | Skipped | docs: round 105 report | Report only |
| `6c75b77c` | Picked | fix(desktop): reopening a recent card with an unknown title keeps its saved title | B10 `d5698ddb` · Keep the stored title if the next board snapshot lacks it. |
| `ec96bc06` | Skipped | docs: round 106 report | Report only |
| `e681530d` | Skipped | docs: round 107 report | Report only |
| `f385b7d6` | Skipped | docs: round 108 report | Report only |
| `663b511e` | Skipped | docs: round 109 report | Report only |
| `24e7bfc7` | Skipped | docs: round 110 report | Report only |
| `d7e2d759` | Skipped | docs: round 111 report | Report only |
| `37b10dc1` | Skipped | docs: round 112 report | Report only |
| `f2158244` | Skipped | docs: round 113 report | Report only |
| `a7d39e0d` | Skipped | docs: round 114 report | Report only |
| `23294e19` | Picked | feat(desktop): ? on the board lists its keyboard shortcuts (en/th/ja/zh), same guards as the / jump | B11 `4b150313` · Open Work keyboard help with the question mark outside text fields and menus. Retain driver filters and restore focus in 1854d23b. |
| `b5c89ba5` | Skipped | docs: round 115 report | Report only |
| `38023245` | Skipped | docs: round 116 report | Report only |
| `5b4b99fe` | Skipped | docs: round 117 report | Report only |
| `48086910` | Skipped | docs: round 118 report | Report only |
| `4ffc9207` | Skipped | docs: round 119 report | Report only |
| `f4472ffa` | Skipped | docs: round 120 report | Report only |
| `230d13af` | Skipped | docs: round 121 report | Report only |
| `b9b63752` | Skipped | docs: round 122 report | Report only |
| `a900adc8` | Picked | fix(desktop): unblock map refresh action; late page replies after close or refresh are dropped | B2 `728a23c2` · Refresh the unblock map and discard superseded page reads. |
| `6d07a939` | Skipped | docs: round 123 report | Report only |
| `81f439f6` | Picked | feat(desktop): ? list adds Home/End and Shift+F10 rows (en/th/ja/zh) | B11 `8525a2ae` · Document the existing Home, End and Shift+F10 actions in each shortcut list. |
| `8fe1259f` | Skipped | docs: round 124 report | Report only |
| `38b1189d` | Picked | fix(desktop): unblock map: a more-page started from the cached view is dropped on close | B2 `4bf5d73b` · Also invalidate outstanding reads from a cached view. |
| `8deb40a9` | Skipped | docs: round 125 report | Report only |
| `402868cd` | Picked | fix(desktop): board Markdown copy escapes a leading #, -, + or 1. in a card title | B7 `c6fcd2be` · Escape heading and list markers at the start of titles. |
| `8d4d749a` | Skipped | docs: round 126 report | Report only |
| `5db0f4de` | Picked | feat(desktop): remove one card from the Recently opened list | B11 `83fbb4fb` · Remove one local history entry without changing the board. Return focus to the adjacent row or summary. |
| `85bf0130` | Skipped | docs: round 127 report | Report only |
| `e27187d4` | Picked | fix(desktop): ja/zh/zh-hant strings for the Recently opened remove button (tsc error) | B11 `57cae0ea` · Complete the removal label for Japanese and both Chinese variants. |
| `bb17d477` | Picked | fix(desktop): board Markdown escapes 1. as 1\. (a backslash before a digit shows literally) | B7 `c95e8ae7` · Escape numbered list punctuation so the number displays normally. |
| `eeb06550` | Skipped | docs: round 128 report | Report only |
| `d7d4db30` | Picked | fix(desktop): Work per bot does not cache a reply that lands after the panel was closed | B5 `1efe55d4` · Discard replies after closing the workload disclosure so the next opening reads fresh counts. |
| `09e39ed2` | Skipped | docs: round 129 report | Report only |
| `2423de32` | Picked | fix(desktop): Recently opened: a card gone from the board names the reason to a screen reader | B11 `c0f8ca8d` · Associate the unavailable card explanation with its button. Preserve the incomplete History guard. |
| `9e538320` | Skipped | docs: round 130 report | Report only |
| `ba3ac4fe` | Picked | fix(desktop): Deliverables shelf and Week panel do not cache a reply that lands after the panel was closed | B2 `611f3b28` · Prevent closed Week and Deliverables panels from caching late results. |
| `cd7eeec7` | Skipped | docs: round 131 report | Report only |
| `f25b8666` | Picked | fix(desktop): Changes since last visit drops an older page that lands after a board switch | B1 `c427e0e7` · Reject stale pagination across board changes. |
| `a6a50e09` | Skipped | docs: round 132 report | Report only |
| `96fc0675` | Picked | fix(desktop): a board rename or settings save that lands late does not close the next dialog | B1 `16256432` · Keep the next dialog and its draft when the previous save finishes. |
| `8e258cdc` | Skipped | docs: round 133 report | Report only |
| `58522cdf` | Picked | fix(desktop): Escape in the Markdown copy fallback no longer also clears the card selection | B7 `fe32d294` · Escape closes the selected summary without clearing the board selection. |
| `fd3101bd` | Skipped | docs: round 134 report | Report only |
| `1d711ac2` | Picked | fix(desktop): home-channel switch stays locked until the re-read after a write lands | B6 `b8b34f7b` · Prevent another confirmation until the channel state has been read again. |
| `0e582a76` | Skipped | docs: round 135 report | Report only |
| `39566188` | Picked | fix(desktop): relative time rounds before choosing the unit (no more 60 sec / 24 hr ago) | B3 `60fbe815` · Use the nearest unit for relative dates in both directions. Preserve the driver locale tests. |
| `19e7058a` | Skipped | docs: round 136 report | Report only |
| `3f4c66ed` | Picked | fix(desktop): agents duration rounds before choosing the unit (no more 60.0s / 1m 60s) | B3 `a9a81783` · Carry rounded agent seconds into minutes. Exercise the English translation functions. |
| `eae2b37a` | Picked | fix(desktop): paste size label rounds before choosing the unit (no more 1024.0 KB) | B3 `423552f5` · Promote a rounded paste size to megabytes without changing the attachment threshold. |
| `706e2ffa` | Skipped | docs: round 137 report | Report only |
| `2bb22c29` | Picked | fix(desktop): byte and speed labels round before choosing the unit (no more 1024 MB/s, 1024.0 KB) | B3 `c0a6421b` · Fix unit rollovers in previews, memory usage and download speeds. Add a rendered Maintenance check. |
| `dc8351e3` | Picked | fix(desktop): scheduled-mission worker time rounds before choosing the unit (no more 60m) | B2 `520b43db` · Use hours when rounding crosses the hour boundary. |
| `d6ff3169` | Picked | fix(installer): stage duration rounds before choosing the unit (no more 60.0s / 1m 60s / 59m 60s) | B3 `d6798e4f` · Carry completed installation stages into hours. Merge coverage into the existing installer timer suite. |
| `029ea152` | Skipped | docs: round 140 report | Report only |
| `cc4a1b1d` | Picked | fix(desktop): update 'ago' label rounds before choosing the unit (no more 60 min / 24 hours ago) | B3 `ff00882f` · Use the next unit when update ages round to an hour or a day. |
| `20bbb018` | Skipped | docs: round 141 report | Report only |
| `afe0db34` | Picked | fix(desktop): model download ETA rounds seconds before choosing the unit (no more 60 sec) | B3 `258e5948` · Roll a download estimate of sixty seconds into one minute. |
| `d225774b` | Skipped | docs: round 142 report | Report only |
| `f7af0131` | Picked | fix(desktop): install stage and tool durations round before choosing the unit (no more 60.0s / 1m 60s / 1000ms / 60s) | B3 `c7f1ebbd` · Carry rounded tool and Desktop setup durations into the next unit. |
| `61ddaf21` | Skipped | docs: round 143 report | Report only |
| `3abc36c0` | Picked | perf(desktop): Running now stops polling while the window is hidden and reads again when shown (10 requests per 5 min hidden -> 0) | B5 `8b2fdb37` · Suspend worker polling while hidden and read on return without overlapping requests. |
| `662a4cea` | Skipped | docs: round 144 report | Report only |
| `df15d08b` | Picked | perf(desktop): Team room talk poll stops while the window is hidden and reads again when shown (20 requests per 5 min hidden -> 0) | B9 `474e76d1` · Stop Team room interval reads when hidden and pull new items on return. |
| `eb988e8e` | Picked | perf(desktop): file tree root retry stops while the window is hidden and retries when shown (101 reads per 5 min hidden -> 0) | B9 `bd2b813b` · Defer retries of an unreadable or fallback project root until the file tree is visible. |
| `8fabda03` | Picked | perf(desktop): card drawer stops re-reading the log of a done, archived or skipped card (20 reads per 5 min -> 0) | B9 `15e0cbbc` · Stop repeated log reads for closed cards. Preserve the final lines and resume on reopening in f7a3360a. |
| `c4204b4b` | Skipped | docs: round 145 report | Report only |
| `0d872137` | Picked | perf(desktop): gateway menu log tail stops while the window is hidden (100 reads per 5 min -> 0) | B9 `ba83bfa8` · Suspend the gateway menu log reader while hidden. Share the single-flight poller in f7a3360a. |
| `83216999` | Skipped | docs: round 146 report | Report only |
| `892f0107` | Skipped | docs: round 146 report fix | Report only |
| `c32d6cc8` | Picked | perf(desktop): account usage clock stops ticking while the window is hidden (10 renders per 5 min -> 0) | B9 `0046a013` · Age status bar readings only when visible. Move the clock into a shared hook in 8d034194. |
| `2d460aa6` | Skipped | docs: round 147 report | Report only |
| `757b4854` | Picked | perf(desktop): kanban card elapsed ticker stops rendering while the window is hidden (60 renders per 5 min per card -> 0) | B9 `67f8e87c` · Skip hidden elapsed label updates on board cards. |
| `c9b694e3` | Skipped | docs: round 148 report | Report only |
| `05da9f99` | Picked | perf(desktop): settings account usage clock stops ticking while the window is hidden (10 renders per 5 min -> 0) | B9 `5170089c` · Use the same clock for Settings and the status bar. Remove the circular import in 8d034194. |
| `b1ed02ea` | Skipped | docs: round 149 report | Report only |
| `0fb88183` | Picked | perf(desktop): sidebar cron countdown clock stops ticking while the window is hidden (60 renders per min -> 0) | B9 `4a291b34` · Pause the sidebar countdown without changing scheduled jobs. |
| `a69e2928` | Skipped | docs: round 150 report | Report only |
| `a318b0b9` | Picked | perf(desktop): agents panel age clock stops ticking while the window is hidden (120 renders per min -> 0) | B9 `880b6754` · Skip agent age updates until the window is shown. |
| `da5c6a5e` | Skipped | docs: round 151 report | Report only |
| `0ef74437` | Picked | perf(desktop): Telegram QR pairing sends no status request and no countdown tick while the window is hidden (30 requests per min -> 0) | B9 `938a1567` · Pause pairing reads and countdowns. Resume one waiting read and remove the listener on unmount in dff69917. |
| `37d39f58` | Skipped | docs: round 152 report | Report only |
| `4f81e0fe` | Picked | perf(desktop): kanban board minute tick stops while the window is hidden (1 render of every timed card per min -> 0) | B9 `26773581` · Suppress the shared board minute notification while hidden and catch up on return. |
| `ad146e67` | Picked | perf(desktop): install overlay elapsed clock stops ticking while the window is hidden (60 renders per min -> 0) | B9 `9b93a35d` · Suspend updates of elapsed time while the installation window is hidden. |
| `a0a72a2d` | Skipped | docs: round 153 report | Report only |
| `c57da4b1` | Picked | perf(desktop): MCP log poll parks while the window is hidden (31 getLogs requests per min of hiding -> 0) | B9 `eeea9441` · Pause repeated MCP log requests. Also defer the first hidden read in f7a3360a. |
| `66b800d6` | Skipped | docs: round 154 report | Report only |
| `cc1c74f2` | Picked | perf(desktop): boot overlay decode scramble stops re-rendering while the window is hidden (22 renders per s hidden -> 0) | B11 `c159e714` · Suppress decorative boot text updates while hidden and resume on return. |
| `2ed6723b` | Skipped | docs: round 155 report | Report only |
| `63258326` | Skipped | perf(desktop): hatch preview state cycle stops re-rendering while the window is hidden (0.7 renders per s hidden -> 0) | Hatch preview timing belongs to the driver character work. |
| `861ed1aa` | Skipped | docs: round 156 report | Report only |
| `80cf66ed` | Skipped | perf(desktop): pet bubble line rotation stops re-rendering while the window is hidden (1 render per 2.6 s hidden -> 0) | Pet bubble timing belongs to the driver character work. |
| `28c0c0d3` | Skipped | docs: round 157 report | Report only |
| `4e1f24c3` | Picked | perf(desktop): onboarding glyph decode and exit scramble stop re-rendering while the window is hidden (22 renders per s hidden -> 0) | B11 `55945e37` · Pause both onboarding text effects while hidden. Exercise the live label component in 19ae2262. |
| `e24d8b3b` | Skipped | docs: round 158 report | Report only |
| `e3366152` | Picked | perf(desktop): tip anchor poll stops resolving while the window is hidden (60 lookups per min -> 0) | B11 `fd097402` · Skip periodic tip target lookups in hidden windows. Preserve dismissal timing. |
| `aa06abf7` | Skipped | docs: round 159 report | Report only |
| `0b135d5a` | Picked | perf(desktop): elapsed ticker renders only when its label changes (120 renders per 10 min on an hour-old card -> 1) | B11 `9c58cc27` · Avoid redundant clock renders. Verify the visible label through a replacement run and resume in 19ae2262. |
| `e871666e` | Skipped | docs: round 160 report | Report only |
| `f25f4eb7` | Picked | fix(desktop): file size label no longer prints 10.0 KB for 9.96 KB | B3 `3fb85d75` · Use whole numbers for previews that round to ten. Also test the kilobyte rollover. |
| `46779cfb` | Skipped | docs: round 161 report | Report only |
| `bc55fcc4` | Picked | fix(desktop): download speed label no longer prints 10.0 MB/s for 9.96 MB/s | B3 `ce088926` · Use whole numbers when a rate rounds to ten megabytes per second. |
| `686720e7` | Skipped | docs: round 162 report | Report only |
| `d037deec` | Picked | feat(desktop): Changes since last visit shows one row per card with its latest event and an expandable trail | B11 `0e52aba3` · Fold earlier events into a trail by card ID. Keep driver status descriptions, gaps and cursor checks. Recover matching overlay tests from 9f92d120. |
| `3c0fb2e2` | Skipped | docs: round 163 report | Report only |
| `9f92d120` | Picked | feat(desktop): History preview Retry button reloads in place and returns focus to the heading | B11 `47c08168` · Retry a failed chat preview in place and focus its heading. Translate Retry across all ten bundled locales. Separate the board layer move. |
| `2f52c943` | Skipped | docs: round 164 report | Report only |
| `ae8af11f` | Skipped | test(desktop): e2e measurement of click-to-newest-visible on a 1100-message session | Measurement script only. No transcript change in this batch. Review saved chat timing together with codex-perf. |
| `73969372` | Skipped | docs: round 165 report | Report only |
| `3efb9d8e` | Skipped | test(desktop): large-session-resume e2e uses the History rail, New chat and the visible thread tab | Test selectors only for the separate large session benchmark. The driver calls the rail control Chat history and already tests it at multiple widths. |
| `bcb918a1` | Skipped | docs: round 166 report | Report only |
| `3767fcee` | Picked | perf(desktop): scheduled-retry countdown stops re-rendering while the window is hidden (60 renders per min -> 0) | B9 `a315c8eb` · Use the driver viewed interval for the countdown and retain the scheduled retry timeout. |
| `da63ab79` | Skipped | docs: round 167 report | Report only |
| `c4558331` | Picked | feat(desktop): Create with AI dialog and Captain bot proposals inbox in the Team room | B1 `550a0658` · Add the missing builder and proposal review surfaces. |
| `5560823e` | Skipped | docs: round 168 report | Report only |
| `e0af1a15` | Skipped | docs: list Desktop features shipped this week | Documentation or evidence only |
| `d74df4fd` | Picked | fix(desktop): hide Create with AI menu entry when the gateway has no builder route | B1 `c425e675` · Hide the entry on a gateway without the route. |
| `0210f94b` | Picked | fix(desktop): Create with AI reachable from the Bots workspace menu, plus e2e | B8 `354cf085` · Expose the existing builder in Bot actions and use the driver sandbox module in the Electron fixture. |
| `c6b2d14a` | Skipped | docs: round 169 report | Report only |
| `0dc10a16` | Picked | test(desktop): e2e for Captain proposals inbox in the Team room | B8 `f314ad82` · Exercise the Team room decision route using a synthetic Captain proposal. |
| `1600fa0f` | Skipped | docs: round 170 report | Report only |
| `51c5e4cc` | Picked | test(desktop): e2e Reject path for Captain proposals | B8 `d72b2413` · Verify the separate Reject path in the same Electron fixture. |
| `d5f676f8` | Picked | fix(desktop): expired Create-with-AI draft returns to the goal form instead of a dead Confirm | B8 `94c00c9b` · Return expired drafts to the goal form without losing the request. |
| `15d67faf` | Picked | fix(desktop): Create-with-AI and proposals text meets AA contrast; axe-core e2e and 409/422/503 message tests | B8 `edf8f97c` · Improve text contrast and cover gateway errors. Keep only the axe-core dependency changes from the lockfile. |
| `766e05f0` | Skipped | docs: round 171 report | Report only |
| `3b904846` | Picked | test(desktop): e2e dark-theme axe and 200% zoom reachability for Create with AI | B8 `17a6d854` · Check keyboard containment, dark theme and confirmation at double zoom. |
| `09a1a157` | Picked | fix(desktop): Create-with-AI and proposals parse Electron-wrapped gateway errors; 422 name collision focuses Name, 429 reads as hourly limit | B8 `cb4a95b5` · Preserve the narrower B1 Electron parser. Handle nested name conflicts and rate limits. |
| `5aad5139` | Picked | feat(desktop): proposals inbox shows requested toolsets, model, effort and instructions in an expandable EN/TH review before Approve | B8 `1e56c74a` · Review requested tools, model, reasoning effort and instructions in English and Thai before approval. |
| `3bf42b22` | Skipped | docs: round 172 report | Report only |
| `6ced18ca` | Picked | perf(desktop): Create-with-AI menu probe and dialog share one builder-options GET (2 -> 1 per open) | B8 `fbce43d4` · Share the menu and dialog options read. Scope it to the current connection and profile in a3105be8. |
| `dc6c60e2` | Skipped | docs: round 173 report | Report only |
| `ccdbd721` | Picked | test(desktop): e2e for proposals expandable review (keyboard, axe, zero mutations) | B8 `e0b9d177` · Check expanded proposal accessibility and verify expansion sends no writes. |
| `2d08d36b` | Skipped | docs: round 174 report | Report only |
| `3859665f` | Picked | fix(desktop): proposals inbox keeps keyboard focus after Approve/Reject; Refresh clears the old notice | B8 `5348daed` · Recover keyboard focus after decisions and clear notices on refresh. Respect deliberate focus changes in a3105be8. |
| `5770ef11` | Skipped | docs: round 175 report | Report only |
| `fecce204` | Picked | feat(desktop): Create-with-AI Retry when builder options fail to load | B8 `25b62e58` · Let the owner retry loading the model list without closing the dialog. |
| `e048539a` | Skipped | docs: round 176 report | Report only |
| `1b49e3f3` | Picked | test(desktop): e2e for Create-with-AI Retry after builder options fail | B8 `6a202d9c` · Exercise Retry after a failed lookup. Verify the recovered choice and check for uncaught renderer errors. Serve a valid synthetic terminal inventory during startup. |
| `0ef662d3` | Skipped | docs: round 177 report | Report only |
| `2446a7c1` | Picked | fix(desktop): proposals review effort label matches Create-with-AI wording (EN/TH) | B9 `a02ca5b4` · Match the English and Thai reasoning effort labels in proposals and Create with AI. |
| `015a3379` | Skipped | docs: round 178 report | Report only |
| `a970b089` | Skipped | fix(desktop): proposals inbox survives a proposal draft without toolsets | B8 a3105be8 already handles absent toolsets and blocks approval. Treating missing tools as an empty list would hide uncertainty. |
| `0f7bc372` | Skipped | docs: round 179 report | Report only |
| `8804638d` | Skipped | fix(desktop): proposals inbox survives a proposal with no draft or name | B9 0351bf7b already isolates missing drafts and names. A nameless placeholder would bring back an ambiguous decision target. |
| `3e654e19` | Skipped | docs: round 180 report | Report only |
| `1f48363c` | Picked | fix(desktop): Create-with-AI preview survives a draft reply without reasons | B10 `40ad6ea8` · Keep the Create with AI draft preview usable when its explanation is missing. |
| `30cec961` | Skipped | docs: round 181 report | Report only |
| `5ebe61bd` | Skipped | fix(desktop): Create-with-AI preview survives a draft reply without flags | Same optional flags check as the independently reproduced integration fix c951ec2f. Its test also verifies that no creation was sent. |
| `32c01c45` | Skipped | docs: round 182 report | Report only |
| `9186d70c` | Picked | fix(desktop): normalize draft reply once in requestDraft (missing draft fields crashed preview) | B11 `a9050a35` · Keep a partial draft editable when its name is missing. Refuse unusable replies before confirmation in 0697fe88. |
| `de34ecb1` | Skipped | docs: round 183 report | Report only |
| `500b52d4` | Skipped | fix(desktop): proposals inbox survives non-array toolsets and a null proposal | The integrated inbox already ignores null rows and checks tool arrays before approval. Defaulting unreadable tools to an empty list would enable an unverified approval. |
| `c74e747e` | Skipped | docs: round 184 report | Report only |
| `f9836655` | Picked | fix(desktop): Create-with-AI tolerates options without builders and non-array error reasons | B12 `9496a4df` · Treat missing builder lists as empty. Keep existing object checks for error reasons and the scoped cache. Validate individual choices in 0a55050a. |
| `c811e738` | Skipped | docs: round 185 report | Report only |
| `34db251c` | Skipped | fix(desktop): type draft reply as partial and normalize toolsets after spread (TS2783) | B22 · requestDraft already supplies toolsets after spreading the draft and rejects malformed tool lists and missing IDs. |
| `709e864b` | Skipped | fix(desktop): proposals refresh no longer steals focus from the Team-room composer | B22 · The proposal refresh already leaves focus alone outside the body and targets only enabled approval controls. |
| `a0d0a7b9` | Skipped | docs: round 186 report | B22 · Report only. |
| `417b9923` | Skipped | fix(desktop): coerce non-string Create-with-AI draft text fields so the dialog does not crash | B22 · requestDraft already rejects non-string draft fields before the dialog can use them. Keep the stricter check. |
| `f9cc2028` | Skipped | docs: round 187 report | B22 · Report only. |
| `24ac69e8` | Skipped | fix(desktop): proposals inbox coerces non-string draft/why/cost fields so the Team room does not crash | B29 · The driver checks draft text, rationale and cost in readableProposal and warns on malformed rows without hiding valid ones. Coercion would weaken that check. |
| `d6b19e27` | Skipped | docs: round 188 report | B23 · Internal report or its inventory entry only. |
| `dce38a88` | Skipped | fix(desktop): proposals inbox skips proposals without a usable id so Approve never POSTs /undefined | B29 · readableProposal already requires a nonblank string ID. listProposals also excludes duplicate or conflicting identities. |
| `e86145eb` | Skipped | docs: round 189 report | B23 · Internal report or its inventory entry only. |
| `0493f196` | Picked | fix(desktop): proposals inbox keeps Approve/Reject disabled until the refresh lands so a double click cannot POST twice | B29 `4d586aed` · Keep both decisions disabled through refresh. Preserve the driver focus guard and verify both actions against a delayed read without fixed sleeps. |
| `4e0da0b2` | Skipped | docs: round 190 report | B23 · Internal report or its inventory entry only. |
| `af384501` | Skipped | fix(desktop): drafts keep only string toolsets so the review and create edits never carry null | B29 · usableDraftChoices rejects invalid tool entries before review. Dropping individual entries could misrepresent the request. |
| `2474a3bb` | Skipped | docs: round 191 report | B23 · Internal report or its inventory entry only. |
| `aa01aced` | Skipped | fix(desktop): proposals inbox reads a non-REST decision error as unknown, not failed, so a lost acknowledgement is not shown as a failure | B29 · decideProposal already treats an empty success reply as an unknown outcome. call maps transport failures to the same status. |
| `425f9f2e` | Skipped | docs: round 192 report | B23 · Internal report or its inventory entry only. |
| `c627a1b1` | Skipped | fix(desktop): builder options cache is keyed by the active connection so a gateway switch does not reuse another gateway's builder list | B29 · builderScope already keys pending and cached options by both connection and profile. |
| `45296790` | Skipped | docs: round 193 report | B23 · Internal report or its inventory entry only. |
| `d9bc66c2` | Skipped | fix(desktop): Create with AI reads an empty draft or create reply as unknown, so the dialog no longer freezes in creating | B29 · requestDraft checks for an identity before returning. confirmCreate treats missing replies as unknown and the dialog restores editing. |
| `bc0d72fb` | Skipped | docs: round 194 report | B23 · Internal report or its inventory entry only. |
| `edec90f6` | Picked | fix(desktop): Activity lists an event whose payload text is null instead of crashing the card drawer | B39 `e2be49b3` · Keep Activity available when event details decode to null. The driver read status from null. |
| `9204f9b8` | Skipped | docs: round 195 report | B23 · Internal report or its inventory entry only. |
| `d7f0b517` | Pending | fix(desktop): error toasts read a FastAPI 422 detail list as text instead of an array | Awaiting source comparison |
| `4edac752` | Skipped | docs: round 196 report | B23 · Internal report or its inventory entry only. |
| `ac98e798` | Pending | fix(desktop): direct dictation reads a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `abf284db` | Skipped | docs: round 197 report | B23 · Internal report or its inventory entry only. |
| `77e5ce94` | Pending | fix(desktop): error toasts read a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `66775fff` | Skipped | docs: round 198 report | B23 · Internal report or its inventory entry only. |
| `8cc2c20b` | Pending | fix(desktop): tool error cards read a FastAPI 422 detail list as text instead of an empty message | Awaiting source comparison |
| `3c21442a` | Skipped | docs: round 199 report | B23 · Internal report or its inventory entry only. |
| `ce534265` | Skipped | chore: refresh RELEASE-MANIFEST hash for LANE-REPORT.md | B23 · Internal report or its inventory entry only. |
| `733dbdc7` | Skipped | docs: round 199 verify note | B23 · Internal report or its inventory entry only. |
| `8d377d1c` | Pending | fix(desktop): cron blueprint field errors read a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `d50d6afb` | Skipped | docs: round 200 report | B24 · Internal report or its inventory entry only. |
| `06235b27` | Pending | fix(desktop): profile create and rename errors read a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `803046fc` | Skipped | docs: round 201 report | B24 · Internal report or its inventory entry only. |
| `688789ed` | Pending | fix(desktop): SOUL.md load and save errors read a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `8e240608` | Skipped | docs: round 202 report | B24 · Internal report or its inventory entry only. |
| `355b8237` | Pending | fix(desktop): maintenance launch and debug-share errors read a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `9f17f345` | Skipped | docs: round 203 report | B24 · Internal report or its inventory entry only. |
| `d9feef0b` | Pending | fix(desktop): Command Center system and usage read errors show a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `da0c1c32` | Skipped | docs: round 204 report | B24 · Internal report or its inventory entry only. |
| `dd9fd1cd` | Pending | fix(desktop): Starmap node edit load and save errors read a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `fc17635f` | Skipped | docs: round 205 report | B25 · Internal report or its inventory entry only. |
| `7a8782a3` | Pending | fix(desktop): profile remote override load and save errors read a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `25284893` | Skipped | docs: round 206 report | B25 · Internal report or its inventory entry only. |
| `68cf4b82` | Pending | fix(desktop): model catalog load error reads a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `e078c68a` | Skipped | docs: round 207 report | B25 · Internal report or its inventory entry only. |
| `9ec4fc02` | Pending | fix(desktop): cron job save error reads a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `50e5581f` | Skipped | docs: round 208 report | B25 · Internal report or its inventory entry only. |
| `95ff70cc` | Pending | fix(desktop): plugin tools panel probe error reads a FastAPI 422 detail list as text instead of raw JSON | Awaiting source comparison |
| `e183f5af` | Skipped | docs: round 209 report | B26 · Internal report or its inventory entry only. |
| `fadcf92e` | Pending | test(desktop): ACTION review reconnect test waits for the mount-time board read before counting requests | Awaiting source comparison |
| `d0c0932e` | Skipped | docs: round 210 report | B26 · Internal report or its inventory entry only. |
| `a585cb5a` | Pending | fix(desktop): bot avatar eye contrast reads a 3-digit hex color instead of treating white as dark | Awaiting source comparison |
| `72c90749` | Skipped | docs: round 211 report | B29 · Internal report or its inventory entry only. |
| `204734e6` | Pending | fix(desktop): post-mortem timeline hides the time of an event with no usable timestamp instead of showing 1970 | Awaiting source comparison |
| `e85f3ded` | Skipped | docs: round 212 report | B30 · Internal report or its inventory entry only. |
| `5a831f00` | Pending | fix(desktop): team talk line shows an unknown label raw instead of an empty tag | Awaiting source comparison |
| `5c1f0e06` | Skipped | docs: round 213 report | B30 · Internal report or its inventory entry only. |
| `ea08bfe2` | Pending | fix(desktop): team talk line with no usable time draws no time tag instead of 1970 or a render error | Awaiting source comparison |
| `b619f0c6` | Skipped | docs: round 214 report | B30 · Internal report or its inventory entry only. |
| `437e4f90` | Picked | fix(desktop): owner inbox and waiting panel draw no time tag for a missing or bad timestamp instead of throwing or showing 1970 | B39 `5170b962` · Keep pending requests and receipts visible without invalid dates. Share the display guard with Waiting for you and reject boolean timestamps. |
| `e814e36f` | Skipped | docs: round 215 report | B30 · Internal report or its inventory entry only. |
| `7fe89ffc` | Skipped | fix(desktop): session row draws no age tag for a missing or bad timestamp instead of throwing or showing 1970 | B33 · Superseded by `9b8a6a0b`. The row guard alone leaves date dividers and large finite timestamps unprotected. |
| `a56508d1` | Skipped | docs: round 216 report | B30 · Internal report or its inventory entry only. |
| `1c51d676` | Pending | fix(desktop): copy error details skips an out-of-range time instead of throwing | Awaiting source comparison |
| `8ce73a8f` | Skipped | docs: round 217 report | B31 · Internal report or its inventory entry only. |
| `2daeca88` | Pending | fix(desktop): scheduled-mission rows leave out an out-of-range time instead of crashing the panel | Awaiting source comparison |
| `9786eb5f` | Skipped | docs: round 218 report | B31 · Internal report or its inventory entry only. |
| `d7f0a7b8` | Pending | fix(desktop): team talk line leaves out an out-of-range time instead of throwing | Awaiting source comparison |
| `79a4b204` | Skipped | docs: round 219 report | B31 · Internal report or its inventory entry only. |
| `4c43a822` | Pending | fix(desktop): unblock map leaves out an out-of-range time instead of throwing | Awaiting source comparison |
| `cb7cec8d` | Skipped | docs: round 220 report | B31 · Internal report or its inventory entry only. |
| `48bbfbd9` | Pending | fix(desktop): artifact time beyond the Date range falls back instead of throwing | Awaiting source comparison |
| `8f391b8a` | Skipped | docs: round 221 report | B32 · Internal report or its inventory entry only. |
| `d1d3a97f` | Picked | fix(desktop): mission step time beyond the Date range is left out instead of throwing | B39 `56d5dc88` · Omit mission step times outside the Date range. The driver printed Invalid Date for a large completion time. |
| `bac59b00` | Skipped | docs: round 222 report | B32 · Internal report or its inventory entry only. |
| `53405418` | Pending | fix(desktop): card Markdown and handoff times beyond the Date range are left out instead of throwing | Awaiting source comparison |
| `2996964c` | Skipped | docs: round 223 report | B32 · Internal report or its inventory entry only. |
| `77e2c432` | Pending | fix(desktop): update dates beyond the Date range are left out instead of throwing | Awaiting source comparison |
| `69f1d615` | Skipped | docs: round 224 report | B32 · Internal report or its inventory entry only. |
| `69ec2070` | Pending | fix(desktop): handoff accepted time and comment times beyond the Date range are left out instead of throwing | Awaiting source comparison |
| `dd6a19e7` | Skipped | docs: round 225 report | B33 · Internal report or its inventory entry only. |
| `b7a6a714` | Pending | fix(desktop): message hover time falls back to the row time when the completion time is beyond the Date range | Awaiting source comparison |
| `044d6f40` | Skipped | docs: round 226 report | B33 · Internal report or its inventory entry only. |
| `ea2ab2b1` | Skipped | fix(desktop): sidebar session age tag is left out when the session time is beyond the Date range | B33 · The shared timestamp check in `9b8a6a0b` already rejects dates beyond the supported range and checks for a usable start time. |
| `f4db6b34` | Skipped | docs: round 227 report | B33 · Internal report or its inventory entry only. |
| `3cdd90a9` | Pending | fix(desktop): a failed gateway group start says what to do next instead of a raw Error string | Awaiting source comparison |
| `35b9b878` | Skipped | docs: round 228 report | B35 · Internal report or its inventory entry only. |
| `921c9831` | Pending | fix(desktop): Files page load/open/remove failures say what to do next instead of a raw Error string | Awaiting source comparison |
| `44860b86` | Skipped | docs: round 229 report | B36 · Internal report or its inventory entry only. |
| `32609a33` | Pending | fix(desktop): Telegram QR setup start/apply failures say what to do next instead of a raw Error string | Awaiting source comparison |
| `7b5375dd` | Skipped | docs: round 230 report | B36 · Internal report or its inventory entry only. |
| `13e79d66` | Pending | fix(desktop): Logs pane failure says what to do next instead of a raw Error string | Awaiting source comparison |
| `ff1f2edc` | Skipped | docs: round 231 report | B36 · Internal report or its inventory entry only. |
| `76011ed5` | Pending | fix(desktop): group room lookup/probe failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `6afe0c66` | Skipped | docs: round 232 report | B36 · Internal report or its inventory entry only. |
| `ac4bee60` | Pending | fix(desktop): Team room load/action/read failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `986d5318` | Skipped | docs: round 233 report | B37 · Internal report or its inventory entry only. |
| `6b830828` | Pending | fix(desktop): Screen pane start/stop/status failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `d1f55ad8` | Skipped | docs: round 234 report | B37 · Internal report or its inventory entry only. |
| `62b4d7a7` | Pending | fix(desktop): Create cron failure shows the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `fa3e6849` | Skipped | docs: round 235 report | B37 · Internal report or its inventory entry only. |
| `dda3cb93` | Pending | fix(desktop): group attachments and room list failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `7e5079a4` | Skipped | docs: round 236 report | B37 · Internal report or its inventory entry only. |
| `7a7018d7` | Pending | fix(desktop): theme marketplace install failure drops the IPC channel prefix from the message | Awaiting source comparison |
| `cc68c517` | Skipped | docs: round 237 report | B38 · Internal report or its inventory entry only. |
| `c743f2c5` | Pending | fix(desktop): goal editor, goal/loop controls and session import show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `5a475f46` | Skipped | docs: round 238 report | B38 · Internal report or its inventory entry only. |
| `31c56b12` | Pending | fix(desktop): local models HF search and file listing failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `ddfb6e0b` | Skipped | docs: round 239 report | B38 · Internal report or its inventory entry only. |
| `e8365b28` | Pending | fix(desktop): heartbeat control failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `188d11c5` | Skipped | docs: round 240 report | B38 · Internal report or its inventory entry only. |
| `203f43e8` | Pending | fix(desktop): roster unavailable line and Team room open failure show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `8c86e304` | Skipped | docs: round 241 report | B38 · Internal report or its inventory entry only. |
| `46dd6c9c` | Pending | fix(desktop): Manage members save failure shows the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `bba1e916` | Skipped | docs: round 242 report | B39 · Internal report or its inventory entry only. |
| `34043326` | Pending | fix(desktop): create bot, group membership and create group failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `26a0b0c7` | Skipped | docs: round 243 report | B40 · Internal report or its inventory entry only. |
| `7e4cadbc` | Pending | fix(desktop): screen install and MCP sign-in failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `a6129da0` | Skipped | docs: round 244 report | B40 · Internal report or its inventory entry only. |
| `39d4072b` | Pending | fix(desktop): kanban error toast drops the Electron IPC wrapper when the gateway body is not JSON | Awaiting source comparison |
| `0b44998a` | Skipped | docs: round 245 report | B40 · Internal report or its inventory entry only. |
| `772de410` | Pending | fix(desktop): remote folder picker errors show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `f18fcf3a` | Skipped | docs: round 246 report | B41 · Internal report or its inventory entry only. |
| `2c255cd3` | Pending | fix(desktop): cron blueprint and file preview save failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `c05bbbcd` | Skipped | docs: round 247 report | B41 · Internal report or its inventory entry only. |
| `acb45a07` | Pending | fix(desktop): file preview load failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `238908cc` | Skipped | docs: round 248 report | B41 · Internal report or its inventory entry only. |
| `7243abee` | Pending | fix(desktop): memory provider settings load failures show the gateway detail instead of the raw IPC error string | Awaiting source comparison |
| `f34120dd` | Skipped | docs: round 249 report | B41 · Internal report or its inventory entry only. |
| `f532f271` | Pending | fix(desktop): library preview read failures show the gateway detail instead of the raw IPC error string | B42 · Library preview still reads the raw error message. Queue with the other gateway errors. |
| `c8ec5997` | Skipped | docs: round 250 report | B42 · Internal report or its inventory entry only. |
| `03246241` | Pending | fix(desktop): skills load failures show the gateway detail instead of the raw IPC error string | B42 · The Skills page still passes the raw error message to its description. Queue with the other gateway errors. |
| `633efd9c` | Skipped | docs: round 251 report | B42 · Internal report or its inventory entry only. |
| `a04fa071` | Pending | fix(desktop): open-folder project creation failures show the gateway detail instead of the raw IPC error string | B42 · Project creation still sends the raw error to the warning. Queue with the other gateway errors. |
| `32fd645b` | Skipped | docs: round 252 report | B42 · Internal report or its inventory entry only. |
| `301ba7e2` | Pending | fix(desktop): session tile resume failures show the gateway detail instead of the raw IPC error string | B42 · Session tiles return the original message for resume failures other than a missing chat. Queue with the other gateway errors. |
| `29ab1646` | Skipped | docs: round 253 report | B42 · Internal report or its inventory entry only. |
| `1f1a8a66` | Pending | fix(desktop): confirm dialog failures show the gateway detail instead of the raw IPC error string | B43 · Both confirm handlers still display the raw error message. Queue with the other gateway errors. |
| `2bbd0dd9` | Skipped | docs: round 254 report | B43 · Internal report or its inventory entry only. |
| `410772a9` | Pending | fix(desktop): uninstall failure message was never shown and carried the raw IPC wrapper; first-run apply failure shows the gateway detail | B43 · Uninstall clears the pending option that renders the error. First-run setup still displays the raw message. Port both through the overlay in a separate batch. |
| `e34f86bb` | Skipped | docs: round 255 report | B43 · Internal report or its inventory entry only. |
| `c16a7e7e` | Pending | fix(desktop): Settings marketplace theme install failure showed the raw IPC wrapper; now shows the gateway detail | B43 · Marketplace theme installation still displays the raw error message. Port through the overlay with the other gateway errors. |
| `448f9529` | Skipped | docs: round 256 report | B43 · Internal report or its inventory entry only. |
| `dcdb7441` | Pending | fix(desktop): Spaces upload refused by the gateway showed the raw IPC wrapper; now shows the gateway detail | B44 · Spaces still copies the raw upload failure into the receipt. Queue with the other gateway messages. |
| `413c5688` | Skipped | docs: round 257 report | B44 · Internal report or its inventory entry only. |
| `0194cddf` | Pending | fix(desktop): Team-room approval/clarify answer refused by the gateway showed the raw IPC wrapper; now shows the gateway detail | B44 · The team room still passes the raw message to the answer failure notification. Port through the overlay with its missing gateway error helper. |
| `f2d5bbd9` | Skipped | docs: round 258 report | B44 · Internal report or its inventory entry only. |
| `f170029a` | Pending | fix(desktop): Quick Entry submit refused by the gateway showed the raw IPC wrapper; now shows the gateway detail | B44 · All three submit paths still report the raw error. Port through the overlay with the missing gateway error helper. |
| `7aef3422` | Skipped | docs: round 259 report | B44 · Internal report or its inventory entry only. |
| `f13be346` | Picked | fix(desktop): MCP probe/auth failure showed the raw IPC wrapper; now shows the gateway detail | B97 · Use the shared gateway detail helper and its tests from the lane snapshot for MCP probe and auth failures. |
| `93faa6d6` | Skipped | docs: round 260 report | B97 · Lane report only. |
| `40c71e90` | Picked | fix(desktop): Starmap load refused by the gateway showed the raw IPC wrapper; now shows the gateway detail | B99 · Show the gateway detail for refused Starmap loads. |
| `2930f627` | Skipped | docs: round 261 report | B99 · Lane report only. |
| `df7195a7` | Picked | fix(desktop): slash command refused by the gateway showed the raw IPC wrapper; now shows the gateway detail | B104 · Show gateway detail for refused session commands. |
| `6e7fa79d` | Skipped | docs: round 262 report | B104 · Lane report only. |
| `84d70028` | Picked | fix(desktop): /stop and desktop slash commands refused by the gateway showed the raw IPC wrapper; now show the gateway detail | B104 · Use the same error helper for stop and Desktop commands. |
| `4c46c4aa` | Skipped | docs: round 263 report | B104 · Lane report only. |
| `9a7be63c` | Picked | fix(desktop): Nous sign-in failure showed the raw IPC wrapper in the toast details; now shows the gateway detail | B107 · Use the shared gateway detail formatter for sign-in. |
| `c7e9df94` | Skipped | docs: round 264 report | B107 · Lane report only. |
| `a723fadc` | Picked | fix(desktop): vault unlock/add refused by the gateway showed the raw IPC wrapper; now shows the gateway detail | B108 · Use the gateway detail formatter for Vault errors. |
| `57bb7a19` | Skipped | docs: round 265 report | B108 · Lane report only. |
| `4c1621fa` | Picked | fix(desktop): model picker load failure showed the raw IPC wrapper; now shows the gateway detail | B111 · Display gateway detail on model load failure. |
| `4630ae1d` | Skipped | docs: round 266 report | B111 · Lane report only. |
| `e4bc8b21` | Picked | fix(desktop): preview file-watch and server-restart failures showed the raw IPC wrapper in the console; now show the detail | B115 · Show preview error detail. |
| `ef022352` | Skipped | docs: round 267 report | B115 · Lane report only. |
| `207f79e3` | Picked | fix(desktop): file tree read failure showed the raw IPC wrapper in the Unable to read row; now shows the detail | B118 · Show the child directory read error. |
| `f956a773` | Skipped | docs: round 268 report | B118 · Lane report only. |
| `47152c7f` | Picked | fix(desktop): terminal start failure printed the raw IPC wrapper in the pane; now prints the detail | B120 · Strip the IPC prefix from terminal startup failures. |
| `9e9c19e9` | Skipped | docs: round 269 report | B120 · Lane report only. |
| `e90027cc` | Picked | fix(desktop): preview navigation failure showed the raw IPC wrapper in the load-error card; now shows the detail | B123 · Strip the IPC wrapper from preview navigation failures. |
| `ee26e7e6` | Skipped | docs: round 270 report | B123 · Lane report only. |
| `969b184b` | Picked | fix(desktop): skills catalog load-failure alert showed the raw IPC wrapper; now shows the detail | B127 · Show the gateway detail in the skills catalog. |
| `82c7b05f` | Skipped | docs: round 271 report | B127 · Lane report only. |
| `1a4eafe0` | Picked | fix(desktop): MCP setup failures showed the raw IPC wrapper in the bot tools panel; now shows the detail | B130 · Show gateway detail in MCP setup. Include the required formatter import. |
| `36c8a4dc` | Skipped | docs: round 272 report | B130 · Lane report only. |
| `736fd238` | Picked | fix(desktop): catalog load errors and credential save errors showed the raw IPC wrapper; now show the detail | B132 · Show gateway details for catalog and credential errors. Test cached entries and direct saves. |
| `3e97f5af` | Skipped | docs: round 273 report | B132 · Lane report only. |

## codex-release

| Source | Decision | Subject | Reason or destination |
| --- | --- | --- | --- |
| `5e3748df` | Skipped | docs(release): add public distribution checklist | Documentation or evidence only |
| `a1ea1b72` | Skipped | docs(licenses): include Prompt font OFL notice | Documentation or evidence only |
| `6e9e44b4` | Skipped | docs(release): record lane handoff and blockers | Report only |
| `df674657` | Skipped | feat(desktop): add opt-in signed update checks | The driver verifies official signed assets. This adds a separate disabled check-only format, key and feed requiring owner selection. |
| `7c7963c0` | Picked | feat(desktop): preserve setup and disable telemetry | B13 `b484c361` · Port setup recovery only. Keep driver consent controls and metrics. A setup restart still creates a new chat. |
| `ef6ad415` | Skipped | feat(desktop): prepare unsigned Commroom installers | Separate unsigned package pipeline changes driver identity and build configuration. Public package inputs are undecided. |
| `8e99ace8` | Skipped | fix(desktop): show privacy notice before setup choice | The notice assumes telemetry was removed. The driver retains consent and metrics. |
| `e3243c3a` | Skipped | fix(desktop): keep signed update checks retryable | Only the skipped check-only update branch needs this retry and manual install UI. |
| `ecf8a5e8` | Skipped | feat(release): add audited desktop notice generator | Build-time notice generator for the separate packaging workflow. No installed-app behavior. |
| `3bfdb8b9` | Skipped | fix(desktop): disclose first-run network dependencies | Extends the absent first-run privacy notice and its translations. The combined notice would misstate driver behavior. |
| `3694d144` | Skipped | fix(release): account for bundled font licenses | Notice generator and license text changes. The only Desktop source change is a CSS comment. |
| `37f7fd16` | Skipped | fix(release): declare Debian runtime dependencies | Debian dependencies for the separate unsigned installer configuration. |
| `d93b71fd` | Skipped | fix(release): isolate notice generator inputs | Input isolation for the skipped packaging notice generator. |
| `573c5f60` | Picked | fix(desktop): let first-run quit past blocked reads | B13 `f85c2b7d` · Distinguish blocked reads from unsaved edits. Follow-up 89311fa8 waits through the last edit and any retry without waiting on a later read. |
| `45398415` | Skipped | docs(release): record AppImage sandbox gate | Documentation or evidence only |
| `9f355287` | Skipped | fix(release): align macOS bundle and data identity | Changes bundle and data names for the skipped public build. Preserve driver identity. |
| `ddc8d228` | Skipped | docs(release): preserve license research candidates | License research documents and candidate supplements only. |
| `188d278d` | Skipped | feat(release): bind workspace notice supplements to source | Workspace hashing for the skipped generator and research supplements. |
| `f68a36f7` | Skipped | fix(release): include project license in desktop packages | Copies a license in the absent public installer workflow. |
| `135db201` | Skipped | feat(release): add offline signed-manifest tool | Publisher CLI for the unselected check-only update format. |
| `c98fae60` | Skipped | docs(release): record platform and recovery evidence | Documentation or evidence only |
| `881c87ab` | Skipped | fix(release): exclude local build receipt from packages | Excludes a build receipt only from the absent public package configuration. |
| `81440db8` | Skipped | fix(release): verify public source provenance | Stricter provenance checks are gated on the public build flag from the skipped installer workflow. |
| `e018bbd4` | Skipped | docs(release): record packaged privacy verification | Report only |
| `d84b47c5` | Skipped | docs(release): detail remaining license research | Documentation or evidence only |
| `d9888da7` | Skipped | docs(release): record diagnostic deb ABI evidence | Report only |
| `c1203611` | Skipped | docs(release): record continuation handoff | Report only |
| `a73b6b90` | Skipped | docs(release): record Linux packaging verification | Documentation or evidence only |
| `603de334` | Skipped | docs(release): clarify history scan finding | Report only |
| `ba33af02` | Skipped | docs(release): add bilingual user guides | Documentation or evidence only |
| `02d3b572` | Skipped | feat(release): verify signed manifests offline | Offline verification for the skipped manifest format and CLI. |
| `2116af91` | Picked | fix(desktop): require native update channel verification | B13 `9d97a6be` · Require channel metadata for the two native installer strategies. Use the existing driver verifier and provide recovery guidance. |
| `6e77738f` | Skipped | docs(release): record update tooling handoff | Report only |
| `ebf158ce` | Skipped | docs(release): explain isolated suite failure | Report only |
| `b54c5334` | Skipped | fix(desktop): retain verified update version | Persists versions only for the absent signed-check branch. |
| `172ef6d8` | Picked | fix(release): isolate asset patch discovery | B13 `96d7eb3e` · Keep a containing Git checkout from filtering image paths when preparing a nested source kit. |
| `957ad105` | Skipped | docs(release): mark lane ready for lead review | Report only |
| `fc3ce87c` | Skipped | test(release): exercise signed manifest CLI failures | Tests only the skipped offline manifest verifier. |
| `87dfe7dc` | Skipped | docs(release): plan offline test cache | Documentation or evidence only |
| `d6157e7c` | Skipped | fix(release): reject unknown license declarations | Unknown license handling for the absent notice generator. |
| `fc954a7f` | Skipped | docs(release): update lead review handoff | Report only |
| `9fbeb67e` | Picked | fix(desktop): retain Inbox edits during Pocket Work handoff | B14 `3b5a91ee` · Capture edited or cleared replies at Work handoff. Preserve guarded callbacks across Local activation. |
| `2382b475` | Skipped | feat(desktop): add bot builder form and draft validation | The existing Create with AI dialog edits a REST draft. The alternative form needs a separate catalog and validation model. |
| `9e205f84` | Skipped | feat(desktop): generate bot drafts on the selected model | The existing dialog already sends the chosen provider and model. Adding the other Local RPC requires gateway and schema changes. |
| `623c00f8` | Skipped | feat(desktop): preview and confirm AI bot creation | The REST dialog already previews editable fields and waits for explicit confirmation. The alternate Local create protocol is absent. |
| `2e0f8b27` | Skipped | feat(desktop): review Captain bot proposals in chat | Team room already reviews proposals. A separate chat card requires new tool rendering, gateway hooks and a second decision path. |
| `5217c342` | Skipped | feat(kanban): group board visit changes by card | BoardChanges already groups events by card in English and Thai. Keep its status labels, existing tests and disclosure. |
| `ece9c313` | Picked | fix(kanban): ignore late board visit pages after leaving | B14 `8b8e76ea` · Retire a pending page on unmount. Keep the driver board key guard. |
| `f77560f3` | Skipped | fix(desktop): refresh bot roster after Captain approval | The cross-connection refresh is tied to the absent chat proposal card and its roster queries. |
| `462fbfcd` | Skipped | fix(desktop): read back unconfirmed Captain approvals | Chat readback expects a settled row API. The existing Team room reloads open proposals and cannot infer success from disappearance. |
| `0ee60fb7` | Skipped | fix(desktop): refresh roster when reopening approved proposals | Needs a reopened chat proposal with a confirmed approval. No such component in the driver. |
| `c354d42b` | Skipped | fix(desktop): refresh roster after delayed AI bot creation | Depends on the alternative form and roster query ownership. The driver blocks dismissal during creation and uses an onCreated callback. |
| `195e31c4` | Skipped | fix(desktop): recover redraft when the builder becomes unavailable | The driver already returns to the builder selector via Back. No separate Draft again action to strand. |
| `d00287d8` | Skipped | fix(desktop): preserve uncertain Captain rejections on refresh | Depends on a chat proposal decision cache and a readback route. Team room retains its uncertainty message after reload. |
| `2207facb` | Skipped | fix(desktop): retain uncertain proposal decisions on reopen | The chat preview and its reopen cache are absent. Persisting a new decision cache requires a separate scope design. |
| `edd9bd5b` | Skipped | fix(desktop): recover Captain decisions after leaving chat | Needs the absent chat proposal cache, identity and decision readback contract. |
| `d7c66028` | Skipped | fix(desktop): allow retry after Captain rejection refusal | Team room already clears pending on refusal and reloads open proposals. No persistent chat rejection lock. |
| `cf1c3dc7` | Skipped | fix(desktop): preserve edits after a proposal rejection refusal | Team room proposals have no editable rejection preview. The other chat draft editor was skipped. |
| `bb85c479` | Picked | fix(desktop): verify Captain decision receipt identity | B14 `b2387089` · Port decision ID, outcome and approval name checks to the Team room REST receipt. |
| `54788cfc` | Picked | fix(kanban): discard paged visits after a board history rollback | B14 `b6bb8fbd` · Drop mixed history after a rollback or replacement at the same event number. |
| `daf4e5bf` | Picked | fix(kanban): revalidate paged board visits after an advance | B14 `ea913f7e` · Confirm the original event anchor when the board advances. Keep new events for the next visit. |
| `7cf6a372` | Skipped | feat(release): audit desktop npm licenses against packaged files | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `f2b2cdfa` | Skipped | fix(release): verify packaged emoji data against npm | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `bce6742e` | Skipped | fix(release): require notices for packaged fonts | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `96a4a57d` | Skipped | fix(release): discover all packaged npm trees | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `3dd88a1a` | Skipped | fix(release): verify packaged Electron notices | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `3b0060b0` | Skipped | fix(release): audit packaged renderer npm entries | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `35eb9eed` | Skipped | fix(release): verify all packaged renderer outputs | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `4274f33c` | Skipped | fix(release): audit npm dependencies in renderer chunks | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `0fb17695` | Skipped | fix(release): audit npm dependencies in Electron bundles | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `80662756` | Skipped | fix(release): verify packaged stylesheet checksums | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `53fc56f6` | Skipped | fix(release): verify packaged renderer entry pages | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `2d8b5187` | Skipped | fix(release): verify packaged renderer assets | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `039a69b5` | Skipped | fix(release): reject unlisted packaged renderer files | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `a1db437c` | Skipped | fix(release): verify packaged public assets | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `ab2b63ec` | Skipped | fix(release): verify staged npm files in desktop packages | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `03a7fa8a` | Skipped | fix(release): verify native helpers in Desktop packages | Extends the skipped package notice generator or its build inventory. No runtime change for the driver. |
| `c897d1e5` | Skipped | fix(desktop): keep the chosen builder when drafting again | The driver keeps a still-available builder across Back and options reload. No separate Local model preference on redraft. |
| `39aad3c6` | Skipped | fix(desktop): revalidate bot previews when gateway options change | Targets a live provider catalog and editable effort ceiling. The REST dialog only receives builder choices and a draft. |
| `8778f264` | Picked | fix(desktop): reject failed and ambiguous Captain proposal reads | B14 `5cc27edc` · Withhold failed and ambiguous proposals in the Team room. Count conflicting IDs across open and settled rows. |
| `d31c4032` | Picked | fix(desktop): keep conflicting bot creation receipts unconfirmed | B14 `8d2f0c72` · Check failed options and drafts, creation identity and explicit failure responses on the existing REST path. Preserve retries. |
| `5e9ffe81` | Picked | fix(desktop): block unavailable and conflicting bot model choices | B14 `daa1c628` · Exclude failed or conflicting builder choices from the existing picker. The separate target model editor is absent. |
| `7ce1f164` | Skipped | fix(desktop): honor bot draft flags and confirmed effort reductions | The driver displays preview reductions but lacks the alternate final effort receipt contract and chat readback. Do not infer final effort. |
| `4aa19e56` | Skipped | fix(desktop): skip AI drafts without a usable bot model | The target catalog and effort options are absent in the REST options contract. Requiring them would disable compatible builders. |
| `06a8f6b5` | Picked | fix(kanban): preserve visit resets and focus across delayed pages | B14 `4c175d97` · Preserve a successful or failed reset and leave keyboard focus outside a delayed page alone. |
| `6621ddfb` | Skipped | fix(desktop): block unavailable roles and toolsets in bot drafts | The REST options route lists builders only. No role or toolset availability catalog to reconcile. Keep the existing toolset review guard. |
| `61ad3a91` | Skipped | fix(desktop): keep unavailable Local builders out of AI drafts | Local inventory, plan and cooldown selection require the alternate provider picker. The driver already excludes unavailable REST builders. |
| `24b7d81b` | Skipped | fix(desktop): recheck Local bot models before confirming AI drafts | Only the alternate Local editor shares target and builder inventories. A REST target may legitimately differ from every builder. |
| `84bd371e` | Skipped | fix(desktop): block stale AI bot choices during paused refreshes | The REST picker has no paused query cache. It already clears the list while loading and on failure. The click guard is handled separately. |
| `cea170f3` | Picked | perf(kanban): render earlier board changes only when expanded | B15 `b27a8b7b` · Render and format only expanded history rows. Keep native focus, driver status copy and the original grouping. |
| `180c932f` | Skipped | fix(desktop): verify the submitted bot name on Captain approval readback | Team room already checks explicit names on changed approvals. The editable chat card and settled decision readback are absent. |
| `a000d962` | Picked | fix(desktop): block stale AI bot clicks before options refresh renders | B15 `5b7a4d65` · Check the active options request and scope on clicks. Permit a lost-reply retry with the original edits in the same scope. |
| `54b856b1` | Picked | fix(desktop): reject AI bot titles with hidden line breaks | B15 `41b23f88` · Block hidden line breaks in names and titles before creation or approval. Keep rejection available. |
| `cdce5d93` | Skipped | fix(desktop): keep reduced effort visible while editing bot drafts | The driver shows the returned effort and reduction notice throughout editing. No editable effort ceiling or picker to recalculate. |
| `c58ea4d2` | Picked | fix(desktop): block reserved profile names in AI bot drafts | B15 `5ff28539` · Guard all six reserved names during editing and proposal review. Localize the explanation in English and Thai. |
| `1e56a0a6` | Picked | fix(desktop): filter unusable AI bot choices before drafting | B15 `a9393bb0` · Check length, single-line content and credential patterns for builder and draft choices. Preserve older replies with omitted fields. |
| `6bb42759` | Picked | test(release): check public announcements and remove internal references | B51 · Merge matching historical entries and the announcement test. Preserve current release content. |
| `4dd6100a` | Picked | test(release): catch punctuated addresses and mixed-case internal labels | B52 · Preserve the driver announcements and update historical copy checks. |
| `84355f16` | Picked | fix(release): remove compact run labels from published evidence tables | B53 · Preserve the driver announcements and update historical copy checks. |
| `3aaa6217` | Picked | test(release): reject stale announcement and source ZIP versions | B54 · Verify announcement and source ZIP versions. |
| `4a30d04b` | Picked | test(release): flag short host URLs and bare filesystem roots in public copy | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `c949ddf0` | Picked | fix(release): keep internal reports out of versioned kits | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `40912427` | Picked | fix(release): reject shallow and nested history checks | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `4d954ce0` | Picked | fix(release): compare committed paths with the verified inventory | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `323e1956` | Picked | fix(release): verify committed bytes even when Git status hides changes | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `9a0af620` | Picked | fix(release): reject undeclared patch manifests and mismatched upstream references | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `9a7a814f` | Picked | fix(release): reject unreferenced patches and non-patch upgrade files | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `aadcd5e8` | Picked | fix(release): fail on unreadable directories and skip Git metadata before descent | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `758686ac` | Picked | fix(release): refuse checkout pipes and isolate the retention test child | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `3d4fa2ef` | Picked | fix(release): reject ambiguous manifests in publication checks | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `e9913dfc` | Picked | fix(release): enforce Local updater path and size limits before publication | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `26d173c0` | Picked | perf(release): bound UTF-8 validation memory for large patches | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `2558f1f0` | Picked | fix(release): refuse malformed kit manifests without staging tracebacks | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `466dfaa4` | Picked | perf(release): stream patch checksums and bound asset reads | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `f95db2c8` | Picked | fix(release): verify Desktop asset gzip integrity and expansion limits | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `3bbaf052` | Picked | perf(release): stream verification of kit documents and source files | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `d3811506` | Picked | fix(release): verify Desktop overlay dependencies against the pinned base | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `478cfc5e` | Picked | fix(release): check Desktop file hashes across patch layers | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `803007b9` | Picked | fix(release): reject aliased Desktop patch targets before comparing hashes | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `a296ceeb` | Picked | fix(release): reject Desktop targets absent on both sides of a patch | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `2a836068` | Picked | fix(release): detect Desktop file and directory conflicts across patch layers | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `1fdb0153` | Picked | fix(release): reject blank patch payloads even with regenerated checksums | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `580a32fb` | Picked | fix(release): reject case collisions in installed Desktop targets | B55 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `7b7711a5` | Picked | fix(release): reject Windows device names in kits and Desktop targets | B56 · Integrated verifier, staging and regression changes for the unreleased kit. |
| `56e7d9ea` | Picked | fix(release): reject canonically equivalent Desktop target names | B57 · Integrated verifier and regression changes for the unreleased kit. |
| `329e7688` | Picked | fix(release): check Desktop checkout names by UTF-8 byte length | B58 · Integrated verifier and regression changes for the unreleased kit. |
| `6669425f` | Picked | fix(release): preserve exact checkout paths and check both sides of renames | B59 · Integrated verifier and regression changes for the unreleased kit. |
| `1d119a6a` | Picked | fix(release): detect staged edits hidden by restored checkout files | B60 · Integrated verifier and regression changes for the unreleased kit. |
| `e328ae29` | Picked | fix(release): reject unresolved Desktop targets with matching working bytes | B61 · Integrated verifier and regression changes for the unreleased kit. |
| `187c3206` | Picked | fix(release): detect files blocking new Desktop target directories | B62 · Integrated verifier and regression changes for the unreleased kit. |
| `9ac0c006` | Picked | fix(release): verify planned Desktop file and directory replacements | B63 · Integrated verifier and regression changes for the unreleased kit. |
| `53c94461` | Picked | fix(release): bound memory when hashing Desktop checkout targets | B64 · Hash in chunks and check the final byte. |
| `f6fea06b` | Picked | fix(release): reject checkout path aliases before matching Desktop layers | B65 · Reject target aliases before combining checkout layers. |
| `d8e6a929` | Picked | fix(release): reject file and directory conflicts across Desktop patch layers | B66 · Check all layer boundaries including first inputs from later layers. |
| `4f6b9e8b` | Picked | fix(release): validate both Desktop patch hashes before matching layers | B67 · Validate both digests and reject stacks with no targets. |
| `570655c4` | Picked | fix(release): verify temporary Desktop file and directory replacements across layers | B68 · Check both endpoints of temporary file and directory swaps. |
| `eb70e303` | Picked | fix(release): check the selected checkout index despite inherited Git settings | B69 · Use the selected checkout index for both verifiers. |
| `04ab463f` | Picked | fix(release): ignore inherited repository paths when verifying a checkout | B70 · Isolate both verifiers from inherited Git checkout paths. |
| `7930a002` | Picked | fix(release): check untracked files even when Git status hides them | B71 · Check untracked files despite a hidden status setting. |
| `b214567b` | Picked | fix(release): check original Git history despite local replacement refs | B72 · Read original history with replacement refs present. |
| `5f292149` | Picked | fix(release): verify original commit ancestry despite local Git grafts | B73 · Check original ancestry with a local graft present. |
| `b3b733b6` | Picked | perf(release): reject incomplete checkouts before hashing kit files | B74 · Reject incomplete checkouts before walking the inventory. |
| `5336c013` | Picked | perf(release): reject non-neutral history before hashing kit payloads | B75 · Check Git identities before walking the inventory. |
| `463580f1` | Picked | test(release): catch short SSH hosts in public shell examples | B76 · Check shell examples for short host aliases. |
| `40f0dc92` | Picked | test(release): reject version suffix mismatches in public announcements | B77 · Reject suffix mismatches in public version labels. |
| `82767a66` | Picked | fix(release): exclude the integration ledger from versioned kits | B78 · Reject integration ledgers in versioned inventories, including mixed-case nested paths. |
| `dc381c45` | Picked | test(release): detect IPv6 addresses adjoining public copy labels | B79 · Check public copy for IPv6 following a label. |
| `7ad769f5` | Picked | test(release): catch broken README announcements before repeated links | B80 · Check the first announcement even when later links repeat its version. |
| `d79a04ea` | Picked | test(release): reject missing README announcements before the download step | B81 · Require the README announcement above download instructions. |
| `dec4dfbd` | Picked | perf(release): reject unlisted checkout files before reading their contents | B82 · Reject unlisted files before reading their contents. |
| `9f3bb67d` | Picked | fix(release): check cache contents and reject nested Git metadata | B83 · Check non-bytecode cache files and reject nested Git metadata. |
| `a039c420` | Picked | fix(release): validate root Git metadata before history checks | B84 · Validate root Git metadata before history checks. |
| `944d9b5a` | Picked | perf(release): bound memory when verifying Git identities | B86 · Stream Git identities in bounded batches. |
| `e01f12ee` | Picked | fix(release): reject incomplete Git tree records during inventory checks | B88 · Reject incomplete Git inventory streams and check command completion. |
| `337ffcd1` | Picked | perf(release): bound memory when checking dirty Git status | B89 · Stream dirty status and reject failed commands. |
| `0e237ffa` | Picked | perf(release): verify patch manifests one at a time | B90 · Validate each patch declaration after its checksum. |
| `23c6b85c` | Picked | perf(release): size checkout image reads to the opened file | B91 · Read checkout images using the opened file size. |
| `e6bc00b1` | Picked | perf(release): reduce peak UTF-8 decoding memory for Desktop patches | B92 · Reduce text decoding memory while preserving binary asset read sizes. |
| `94b18bb3` | Picked | perf(release): reduce gzip buffer memory for Desktop asset verification | B93 · Bound gzip buffer memory in all verification modes. |
| `f7736f87` | Picked | perf(release): free inventory metadata before verifying patch layers | B94 · Release inventory metadata before decoding patch layers. |
| `3f2bf1ed` | Picked | perf(release): reuse checked relative paths during staged verification | B95 · Reuse checked relative paths during verification. |
| `c79e4169` | Picked | perf(release): carry relative directories through inventory walks | B96 · Carry parent paths across both inventory walks. |
| `84a514b4` | Picked | fix(release): reject text patches containing only Unicode whitespace | B97 · Check streamed Unicode whitespace across chunk boundaries. |
| `0976c946` | Picked | fix(release): validate expanded Desktop patch text across gzip members | B98 · Decode the bounded stream across member boundaries. |
| `bc5f7db2` | Picked | fix(release): reject missing and truncated WebP image chunks | B99 · Validate frame boundaries and padding in the release verifier. |
| `3881e073` | Picked | fix(release): reject damaged PNG contact sheets even with matching hashes | B101 · Check PNG chunk boundaries, order and checksums. |
| `603b3f2d` | Picked | fix(release): reject incomplete GIF frames despite matching inventory hashes | B102 · Validate GIF frame boundaries and sub-blocks. |
| `f52cb52c` | Picked | fix(release): reject malformed WebP frame headers with matching hashes | B103 · Check lossy and lossless WebP headers. |
| `c99d6371` | Picked | fix(release): reject invalid PNG headers despite valid checksums | B104 · Validate PNG dimensions and encoding fields. |
| `98b10f5a` | Picked | fix(release): validate PNG contact sheet palettes before staging | B105 · Validate indexed and optional truecolor palettes. |
| `c1deaa06` | Picked | fix(release): reject empty GIF frames and canvas overruns | B105 · Reject zero-size GIF frames and out-of-bounds rectangles. |
| `bc9bc7c0` | Picked | fix(release): validate animated WebP frame bounds and encoded dimensions | B106 · Check WebP animation rectangles and frame dimensions. |
| `aff41b22` | Picked | fix(release): reject unsupported critical PNG chunks in contact sheets | B107 · Reject malformed or unknown critical PNG chunks. |
| `c84a4564` | Picked | fix(release): reject malformed GIF graphic control blocks | B108 · Check GIF graphic control size and terminator. |
| `409a7f56` | Picked | fix(release): reject still WebP canvas and bitstream size mismatches | B109 · Check extended still canvas dimensions and reject late VP8X headers. |
| `43f0a350` | Picked | fix(release): require WebP animation control before frames | B110 · Require animation control before WebP frames. |
| `046694dd` | Picked | fix(release): detect short hosts in SSH and file transfer examples | B112 · Check SSH and file transfer examples for short host names. |
| `4ea81a9e` | Picked | fix(release): check SSH jump hosts and hostname overrides in public copy | B113 · Check jump hosts and host overrides in public copy. |
| `86f572c0` | Picked | fix(release): detect encoded machine references in public copy | B114 · Check encoded references with source line numbers. |
| `27ca208c` | Picked | fix(release): flag Windows profile paths and network shares in public copy | B115 · Detect Windows profile and share references. |
| `14e7da18` | Picked | fix(release): reject stale working-kit announcements and unnumbered lead review labels | B116 · Check latest announcements and internal labels. |
| `27a2f92d` | Picked | fix(release): check historical note titles and cross-links in public copy | B117 · Check historical note titles and relative links. |
| `d106b2a6` | Picked | fix(release): catch unfinished note links and bound Markdown label matching | B118 · Check incomplete release links and nested labels. |
| `56d22ffa` | Picked | fix(release): detect machine references and internal labels in underscore emphasis | B119 · Check underscore emphasis in release copy. |
| `7fd1e5c4` | Picked | fix(release): match changelog evidence links to their release headings | B120 · Check evidence links against changelog headings. |
| `ab473e3a` | Picked | fix(release): reject multiple WebP bitstreams in a still or single frame | B121 · Check bitstream count per still or animation frame. |
| `520d8306` | Picked | fix(release): catch short hosts in transfer links and punctuated URLs | B123 · Cover transfer links and punctuation in public copy checks. |
| `7de9c421` | Picked | fix(release): detect short hosts in quoted and formatted links | B124 · Check short hostnames at quotation and markup boundaries. |
| `4e607d01` | Picked | fix(release): catch duplicate and newer releases below the changelog announcement | B125 · Reject duplicate, pending or newer releases below the announcement. |
| `a0af576b` | Picked | fix(release): recognize spaced changelog headings in ordering and evidence checks | B126 · Align changelog order and evidence checks for spaced headings. |
| `08c1a985` | Picked | fix(release): ignore fenced examples when checking changelog releases and evidence | B127 · Exclude fenced examples from changelog headings and evidence. |
| `572d9c2e` | Picked | fix(release): exclude fenced examples from README and release note link checks | B128 · Ignore fenced examples in README and release note link checks. |
| `2419efce` | Picked | fix(release): exclude HTML comment blocks from visible release checks | B129 · Ignore HTML comment blocks for visible structure while scanning raw copy. |
| `40049224` | Picked | fix(release): ignore inline HTML comments in release links and note titles | B130 · Ignore inline comments when checking visible release references. |
| `5994f693` | Picked | fix(release): exclude multiline inline comments from release copy checks | B131 · Exclude multiline inline comments from visible release references. |
| `a7b46b58` | Picked | fix(release): reject unclosed blocks that hide release copy | B132 · Check release copy for unfinished comments and code fences. |
| `843f9cfa` | Picked | fix(release): require clickable announcement links outside inline examples | B133 · Require clickable announcement links outside inline examples. |

## codex-desktop-ui

| Source | Decision | Subject | Reason or destination |
| --- | --- | --- | --- |
| `c52655a5` | Picked | fix(desktop): keep settings navigation labels readable | B16 `532dbb8a` · Wrap long Settings labels without changing the other overlays. |
| `82a725cf` | Skipped | docs(desktop): record partial UI audit | Documentation or evidence only |
| `a6d3535d` | Picked | fix(desktop): separate settings navigation controls | B16 `966f0c23` · Separate the category and disclosure targets while preserving Enter behavior. |
| `bdac2f5b` | Picked | fix(desktop): separate settings combobox controls | B16 `c4976303` · Keep the field and options button separate and reachable by Tab. |
| `474efde8` | Picked | fix(desktop): improve settings description contrast | B16 `5b33ce62` · Raise help text contrast in both light and dark Settings. |
| `d920a287` | Picked | fix(desktop): show keyboard focus in settings | B16 `4e865840` · Show keyboard focus in the sidebar, narrow menu and input. |
| `c78eb449` | Picked | fix(desktop): fit endpoint model field in its column | B16 `56cb84b6` · The options button overlapped Context at 800 px after the combobox change. Constrain the model column. |
| `332e40ba` | Pending | fix(desktop): show chat names in catch up | Earlier lane first |
| `60ec3712` | Skipped | docs(desktop): update UI audit evidence | Documentation or evidence only |
| `8154a0b5` | Pending | fix(desktop): separate message edit and restore targets | Earlier lane first |
| `b28012af` | Pending | fix(desktop): block hidden message action clicks | Earlier lane first |
| `c4d32a22` | Pending | fix(desktop): improve catch up action contrast | Earlier lane first |
| `1b174cfa` | Pending | fix(desktop): show catch up action focus | Earlier lane first |
| `66d29dbd` | Pending | fix(desktop): show search input focus | Earlier lane first |
| `9060bf16` | Pending | fix(desktop): show message action focus | Earlier lane first |
| `9b3d92ea` | Pending | fix(desktop): show focus in feature dialogs | Earlier lane first |
| `3a0ff232` | Pending | fix(desktop): improve recovery guidance contrast | Earlier lane first |
| `74b4e954` | Pending | fix(desktop): show recovery close focus | Earlier lane first |
| `5776cb57` | Pending | fix(desktop): separate composer grip and input | Earlier lane first |
| `49aa64de` | Pending | fix(desktop): show composer grip focus | Earlier lane first |
| `a676b4fd` | Pending | fix(desktop): show composer editor focus | Earlier lane first |
| `a13c019f` | Pending | fix(desktop): show history search focus | Earlier lane first |
| `6e37028c` | Skipped | docs(desktop): record expanded UI audit | Documentation or evidence only |
| `61f39bf5` | Pending | fix(desktop): name completion sound selector | Earlier lane first |
| `7e8d450a` | Pending | fix(desktop): name mixture model selectors | Earlier lane first |
| `2e753edd` | Pending | fix(desktop): show mixture provider names | Earlier lane first |
| `ed16c1bc` | Pending | fix(desktop): name workspace command button | Earlier lane first |
| `e5099f7d` | Pending | fix(desktop): show workspace command focus | Earlier lane first |
| `d4d4d3eb` | Pending | fix(desktop): show backend status focus | Earlier lane first |
| `f489d8f4` | Pending | fix(desktop): show approval mode focus | Earlier lane first |
| `41249f03` | Skipped | docs(desktop): record accessibility findings | Documentation or evidence only |
| `685c92e4` | Pending | fix(desktop): show collection search focus | Earlier lane first |
| `14a19799` | Pending | fix(desktop): show member search focus | Earlier lane first |
| `e674a26b` | Pending | fix(desktop): show collection name focus | Earlier lane first |
| `54e24d02` | Pending | fix(desktop): show member checkbox focus | Earlier lane first |
| `405a964a` | Pending | fix(desktop): mark collection name required | Earlier lane first |
| `6bea67f5` | Skipped | docs(desktop): record hub accessibility fixes | Documentation or evidence only |
| `b932913a` | Pending | fix(desktop): improve hub search contrast | Earlier lane first |
| `9eb02ac8` | Pending | fix(desktop): show page name focus | Earlier lane first |
| `5e121f94` | Pending | fix(desktop): show page content focus | Earlier lane first |
| `d161fc39` | Pending | fix(desktop): mark page name required | Earlier lane first |
| `b62b21a6` | Pending | fix(desktop): improve page error contrast | Earlier lane first |
| `198cce83` | Skipped | docs(desktop): record page editor audit | Documentation or evidence only |
| `61a01406` | Pending | test(desktop): measure hub colors in browser | Earlier lane first |
| `56e957f5` | Pending | test(desktop): measure contrast colors in browser | Earlier lane first |
| `8af78280` | Pending | fix(desktop): improve collection error contrast | Earlier lane first |
| `98b61927` | Pending | fix(desktop): improve removal error contrast | Earlier lane first |
| `b3b51c85` | Skipped | docs(desktop): record hub error checks | Documentation or evidence only |
| `4de6b500` | Pending | fix(desktop): improve files search contrast | Earlier lane first |
| `60234c89` | Pending | fix(desktop): improve feature headings contrast | Earlier lane first |
| `1990a0bb` | Pending | fix(desktop): improve search shortcut contrast | Earlier lane first |
| `2cefb160` | Pending | fix(desktop): improve collection label contrast | Earlier lane first |
| `ba20811b` | Pending | fix(desktop): improve empty files guidance contrast | Earlier lane first |
| `62b21628` | Skipped | docs(desktop): record search contrast fixes | Documentation or evidence only |
| `92c89cf6` | Pending | fix(desktop): improve composer model contrast | Earlier lane first |
| `336e99ee` | Picked | fix(desktop): improve chat consent contrast | B105 · Integrated with the consent drawer fix and its keyboard, contrast and zoom tests. |
| `5b5f62c6` | Pending | fix(desktop): improve backend status contrast | Earlier lane first |
| `1433f5a3` | Pending | fix(desktop): improve settings shortcut contrast | Earlier lane first |
| `737f4553` | Pending | fix(desktop): improve running status contrast | Earlier lane first |
| `2bde0ec0` | Skipped | docs(desktop): record contrast audit findings | Documentation or evidence only |
| `bb1d603d` | Pending | fix(desktop): improve shortcut category contrast | Earlier lane first |
| `cbb0f01f` | Pending | fix(desktop): improve keycap contrast | Earlier lane first |
| `ca793f0d` | Pending | fix(desktop): improve shortcut search contrast | Earlier lane first |
| `26d6fef6` | Pending | fix(desktop): improve theme search contrast | Earlier lane first |
| `037c0e20` | Skipped | docs(desktop): record keyboard traversal audit | Documentation or evidence only |
| `578ecfe5` | Pending | fix(desktop): wrap endpoint description | Earlier lane first |
| `c7630e1a` | Pending | fix(desktop): improve provider search contrast | Earlier lane first |
| `5890809a` | Skipped | docs(desktop): record settled settings audit | Documentation or evidence only |
| `e7720ae6` | Pending | fix(desktop): improve local model search contrast | Earlier lane first |
| `d8f76c26` | Pending | fix(desktop): improve model fit badge contrast | Earlier lane first |
| `0b5950de` | Pending | fix(desktop): improve search prompt contrast | Earlier lane first |
| `982d259a` | Pending | fix(desktop): improve history search contrast | Earlier lane first |
| `050db1a9` | Pending | fix(desktop): improve history age contrast | Earlier lane first |
| `b7a92398` | Skipped | docs(desktop): record history and model checks | Documentation or evidence only |
| `4670b810` | Pending | fix(desktop): clarify empty feature search | Earlier lane first |
| `5697cfc8` | Pending | fix(desktop): improve feature search contrast | Earlier lane first |
| `c27fde68` | Pending | fix(desktop): improve browsed model fit contrast | Earlier lane first |
| `aab0dc60` | Pending | fix(desktop): keep model size warning readable | Earlier lane first |
| `a44d6ddc` | Skipped | docs(desktop): record latest accessibility checks | Documentation or evidence only |
| `8ee5e1f4` | Pending | fix(desktop): improve model RAM fit contrast | Earlier lane first |
| `d7f2e31a` | Pending | fix(desktop): improve catalog RAM fit contrast | Earlier lane first |
| `96516cf1` | Pending | fix(desktop): improve composer hint contrast | Earlier lane first |
| `a50e78d9` | Pending | fix(desktop): improve history no-match contrast | Earlier lane first |
| `10ffe742` | Pending | fix(desktop): guide empty history searches | Earlier lane first |
| `3efbb0ee` | Skipped | docs(desktop): record scroll and contrast checks | Documentation or evidence only |
| `1c27d1f3` | Pending | fix(desktop): improve saved search status contrast | Earlier lane first |
| `f21040ae` | Pending | fix(desktop): improve history search error contrast | Earlier lane first |
| `b0f48d61` | Pending | fix(desktop): improve partial search detail contrast | Earlier lane first |
| `e43af7e1` | Pending | fix(desktop): improve history waiting contrast | Earlier lane first |
| `34f9e2df` | Pending | fix(desktop): show profile labels in search coverage | Earlier lane first |
| `79871829` | Skipped | docs(desktop): record search recovery checks | Documentation or evidence only |
| `3e745eb1` | Pending | fix(desktop): retire cleared model searches | Earlier lane first |
| `a2a84bbb` | Pending | fix(desktop): clear obsolete model search errors | Earlier lane first |
| `9fec6f15` | Pending | fix(desktop): retire stale model file requests | Earlier lane first |
| `fe5a51e0` | Pending | fix(desktop): hide obsolete model search results | Earlier lane first |
| `7fd07f6a` | Pending | fix(desktop): explain model search errors | Earlier lane first |
| `550812e3` | Skipped | docs(desktop): record model search fixes | Documentation or evidence only |
| `01a28e45` | Pending | fix(desktop): simplify model search error text | Earlier lane first |
| `deff16eb` | Pending | fix(desktop): match model error recovery action | Earlier lane first |
| `457d2a19` | Pending | fix(desktop): wrap long model search errors | Earlier lane first |
| `25b1ed35` | Pending | fix(desktop): explain empty model search | Earlier lane first |
| `de5df4bb` | Pending | fix(desktop): guide empty model file lists | Earlier lane first |
| `cbaaa867` | Skipped | docs(desktop): update model search evidence | Documentation or evidence only |
| `a4394505` | Pending | fix(desktop): wrap long browsed model names | Earlier lane first |
| `659a6aff` | Pending | fix(desktop): wrap model file labels | Earlier lane first |
| `86dfd735` | Pending | fix(desktop): describe disabled model downloads | Earlier lane first |
| `fde176ca` | Pending | fix(desktop): describe disabled catalog downloads | Earlier lane first |
| `f65da788` | Pending | fix(desktop): explain blocked catalog downloads | Earlier lane first |
| `391d52d0` | Skipped | docs(desktop): record model accessibility checks | Documentation or evidence only |
| `69cf38f8` | Pending | fix(desktop): announce empty model file lists | Earlier lane first |
| `2d6f9798` | Pending | fix(desktop): tailor model search recovery guidance | Earlier lane first |
| `63ad2065` | Pending | fix(desktop): describe active model downloads | Earlier lane first |
| `38412384` | Skipped | docs(desktop): record final scroll samples | Documentation or evidence only |
| `9ecdfe0f` | Pending | fix(desktop): fit font controls in narrow panes | Earlier lane first |
| `75a59aee` | Skipped | docs(desktop): record narrow settings audit | Documentation or evidence only |
| `a2bb5ee1` | Pending | feat(desktop): explain new chat starter prompts | Earlier lane first |
| `a0992fe3` | Pending | feat(desktop): add history search and recent filter | Earlier lane first |
| `bfe512e9` | Pending | feat(desktop): show recently opened search items | Earlier lane first |
| `ed2d0a27` | Pending | fix(desktop): retain pinned chats outside recent filter | Earlier lane first |
| `ee44cb80` | Pending | fix(desktop): exclude undated chats from latest filter | Earlier lane first |
| `d8da4251` | Pending | fix(desktop): resolve recent chat names by owner | Earlier lane first |
| `3e1c591c` | Skipped | docs(desktop): record approved features and audit | Documentation or evidence only |
| `8b90a37d` | Skipped | docs(desktop): record baseline accessibility failure | Documentation or evidence only |
| `74217a21` | Pending | fix(desktop): translate local model guidance | Earlier lane first |
| `ff5e58a2` | Skipped | docs(desktop): record locale and full-suite results | Documentation or evidence only |
| `916e1ab4` | Skipped | docs(desktop): record allocation test retry | Documentation or evidence only |
| `e6d810a6` | Skipped | docs(desktop): record catch-up and performance audit | Documentation or evidence only |
| `7b11306f` | Skipped | docs(desktop): record cold session timing investigation | Report only |
| `4836b996` | Skipped | docs(desktop): preserve cold profiling evidence | Report only |
| `dd2c782f` | Pending | fix(desktop): distinguish model listing errors from empty results | Earlier lane first |
| `6c23fdf1` | Skipped | docs(desktop): record model listing error review | Documentation or evidence only |
| `b1a071fd` | Pending | fix(desktop): explain recent history search filter | Earlier lane first |
| `52bebc9d` | Skipped | docs(desktop): record history filter guidance | Documentation or evidence only |
| `8762985a` | Pending | perf(desktop): index search palette text | Earlier lane first |
| `75a513bd` | Skipped | docs(desktop): record search indexing measurements | Documentation or evidence only |
| `4c1670a5` | Skipped | docs(desktop): record settings performance triage | Documentation or evidence only |
| `34077782` | Pending | fix(desktop): reclaim unused message bubble padding | Earlier lane first |
| `792723a8` | Skipped | docs(desktop): record message padding evidence | Documentation or evidence only |
| `afbdf5c3` | Pending | fix(desktop): improve degraded backend contrast | Earlier lane first |
| `b6ea9793` | Skipped | docs(desktop): record backend contrast evidence | Documentation or evidence only |
| `a9b231f8` | Pending | fix(desktop): keep model result status regions mounted | Earlier lane first |
| `d73a6bfe` | Skipped | docs(desktop): record model status evidence | Documentation or evidence only |
| `d5f6432e` | Skipped | docs(desktop): record ready settings profiling | Documentation or evidence only |
| `545312e1` | Pending | fix(desktop): retain feature search status region | Earlier lane first |
| `767732e4` | Skipped | docs(desktop): record feature status evidence | Documentation or evidence only |
| `fde611fb` | Skipped | docs(desktop): record owner visual options | Documentation or evidence only |
| `9df7b408` | Pending | fix(desktop): apply search tests over existing baseline | Earlier lane first |
| `f3007f43` | Pending | fix(desktop): separate timeline and message actions | Earlier lane first |
| `9558e133` | Skipped | docs(desktop): record timeline overlap evidence | Documentation or evidence only |
| `828fc5af` | Skipped | docs(desktop): record transcript clipping sweep | Documentation or evidence only |
| `a794c0c0` | Pending | fix(desktop): retain focus while navigating timeline | Earlier lane first |
| `07122f2a` | Skipped | docs(desktop): record timeline keyboard evidence | Documentation or evidence only |
| `38d1099b` | Pending | fix(desktop): strengthen timeline focus indicator | Earlier lane first |
| `75ac480d` | Pending | test(desktop): stabilize timeline focus fixture | Earlier lane first |
| `1a08f084` | Skipped | docs(desktop): record timeline focus ring evidence | Documentation or evidence only |
| `5ee5db77` | Skipped | docs(desktop): record timeline tab traversal | Documentation or evidence only |
| `73ee543e` | Pending | fix(desktop): retain message action keyboard focus | Earlier lane first |
| `c7f93d6f` | Skipped | docs(desktop): record message focus evidence | Documentation or evidence only |
| `c4f9082f` | Pending | fix(desktop): retain assistant action keyboard focus | Earlier lane first |
| `a50f165d` | Skipped | docs(desktop): record assistant focus evidence | Documentation or evidence only |
| `ca03e301` | Pending | fix(desktop): load late gateway language packs | Earlier lane first |
| `74bfaee0` | Skipped | docs(desktop): record backend locale sync evidence | Documentation or evidence only |
| `27eb46c8` | Pending | fix(desktop): name registered language overlays | Earlier lane first |
| `bdd6578a` | Skipped | docs(desktop): record language label evidence | Documentation or evidence only |
| `4e7add51` | Skipped | docs(desktop): record Thai fixture surface sweep | Documentation or evidence only |
| `bfb0b0ff` | Pending | fix(desktop): keep feature search clear of close button | Earlier lane first |
| `b630569e` | Skipped | docs(desktop): record features dialog scroll fix | Documentation or evidence only |
| `b943e5b3` | Pending | test(desktop): target chat surface in focus checks | Earlier lane first |
| `8802c5b1` | Skipped | docs(desktop): record pointer focus test review | Documentation or evidence only |
| `68c14d38` | Pending | fix(desktop): clear composer text from focus outline | Earlier lane first |
| `e35cf996` | Skipped | docs(desktop): record composer outline clearance | Documentation or evidence only |
| `cb247bdd` | Pending | fix(desktop): clear inline editor focus outline | Earlier lane first |
| `b2573577` | Skipped | docs(desktop): record inline editor clearance | Documentation or evidence only |
| `dba232c4` | Pending | fix(desktop): restore pointer focus follow for actions | Earlier lane first |
| `e00a62e9` | Skipped | docs(desktop): record pointer focus regression | Documentation or evidence only |
| `a0ee9571` | Skipped | docs(desktop): record long chat scroll reveal audit | Documentation or evidence only |
| `fceade55` | Skipped | docs(desktop): record split composer keyboard sample | Documentation or evidence only |
| `aecac902` | Pending | fix(desktop): improve inactive chat text contrast | Earlier lane first |
| `d757ac33` | Skipped | docs(desktop): record inactive chat contrast | Documentation or evidence only |
| `84fb1f7a` | Skipped | docs(desktop): record inactive placeholder sample | Documentation or evidence only |
| `b3f202d2` | Skipped | docs(desktop): record compact reconnect fixture limits | Documentation or evidence only |
| `33f06b4f` | Pending | fix(desktop): reveal feature search on focus wrap | Earlier lane first |
| `7f0c6d97` | Skipped | docs(desktop): record feature search focus wrap | Documentation or evidence only |
| `401b48b1` | Picked | fix(desktop): restore focus after catch up closes | B91 · Restore Catch up focus for ef225784. |
| `e17ea46b` | Skipped | docs(desktop): record catch up focus return | Documentation or evidence only |
| `c28cc3b0` | Picked | fix(desktop): reject body as catch up opener | B91 · Restore Catch up focus for ef225784. |
| `8d389be4` | Skipped | docs(desktop): record catch up opener fallback | Documentation or evidence only |
| `9b15fa52` | Skipped | docs(desktop): record search focus return behavior | Documentation or evidence only |
| `a0b6f2af` | Skipped | docs(desktop): record expanded owner options board | Documentation or evidence only |
| `7cba3e7c` | Skipped | docs(desktop): record catch up navigation sample | Documentation or evidence only |
| `4f182628` | Skipped | docs(desktop): record files keyboard follow up | Documentation or evidence only |
| `a9ee509a` | Pending | fix(desktop): explain unavailable prompt suggestions | Earlier lane first |
| `e20e0c68` | Skipped | docs(desktop): record prompt availability guidance | Documentation or evidence only |
| `0be8becd` | Pending | fix(desktop): label untitled goal sources clearly | Earlier lane first |
| `44904ec7` | Skipped | docs(desktop): record goal source label fix | Documentation or evidence only |
| `c8b8ccdb` | Pending | fix(desktop): use readable goal skill labels | Earlier lane first |
| `2e3f246e` | Skipped | docs(desktop): record goal skill label fix | Documentation or evidence only |
| `746b40ef` | Pending | fix(desktop): hide opaque titles in history | Earlier lane first |
| `3aa2a956` | Skipped | docs(desktop): record history title fallback | Documentation or evidence only |
| `6534adcc` | Pending | fix(desktop): search displayed history names | Earlier lane first |
| `614355b8` | Skipped | docs(desktop): record history name search checks | Documentation or evidence only |
| `90aedaf0` | Pending | fix(desktop): announce empty history search | Earlier lane first |
| `4696165a` | Skipped | docs(desktop): record history announcement checks | Documentation or evidence only |
| `7df1b768` | Pending | fix(desktop): explain unavailable goal save | Earlier lane first |
| `ad1b7f1c` | Skipped | docs(desktop): record goal save guidance checks | Documentation or evidence only |
| `87bcea4e` | Pending | fix(desktop): distinguish oversized file previews | Earlier lane first |
| `27e9dcf2` | Skipped | docs(desktop): record file preview state checks | Documentation or evidence only |
| `0dd46890` | Pending | test(desktop): select visible history guidance | Earlier lane first |
| `b2ef60bf` | Skipped | docs(desktop): record history selector regression | Documentation or evidence only |
| `404a7d12` | Pending | test(desktop): check Thai guidance at breakpoints | Earlier lane first |
| `3af7fe65` | Skipped | docs(desktop): record Thai guidance checks | Documentation or evidence only |
| `58d22eca` | Skipped | docs(desktop): record search reopen repeat | Documentation or evidence only |
| `0f5ca4eb` | Skipped | docs(desktop): record repeated search probe | Documentation or evidence only |
| `7e1dc739` | Picked | fix(desktop): retain saved locale during machine probe | B47 `6c056651` · Recheck the saved language after system detection so a newly registered Thai pack stays active. Keep the driver date handling. |
| `e80e3fb3` | Skipped | docs(desktop): record locale race investigation | Documentation or evidence only |
| `7db8c8f6` | Skipped | docs(desktop): record locale switch repeats | Documentation or evidence only |
| `00d535d5` | Skipped | docs(desktop): clarify contrast sample | Report only |
| `4609533d` | Skipped | docs(desktop): clarify overlay verification scope | Report only |
| `65fba6a6` | Pending | fix(desktop): distinguish model search placeholder | Earlier lane first |
| `d392745e` | Picked | fix(desktop): balance consent action emphasis | B105 · Integrated with the consent drawer fix and its keyboard, contrast and zoom tests. |
| `bb310743` | Picked | fix(desktop): show consent keyboard focus | B105 · Integrated with the consent drawer fix and its keyboard, contrast and zoom tests. |
| `6e274f68` | Pending | fix(desktop): show Hub keyboard focus | Earlier lane first |
| `3de7758f` | Pending | fix(desktop): show composer control focus | Earlier lane first |
| `a06518fa` | Skipped | docs(desktop): record focus audit follow-up | Documentation or evidence only |
| `7e469271` | Skipped | docs(desktop): trace approved board choices | Documentation or evidence only |
| `11da46c0` | Skipped | docs(desktop): refresh accessibility audit findings | Documentation or evidence only |
| `90eedcb8` | Skipped | docs(desktop): measure Hub focus contrast | Documentation or evidence only |
| `6600e83a` | Skipped | docs(desktop): measure composer focus contrast | Documentation or evidence only |
| `93820e85` | Picked | fix(desktop): keep consent focus outline visible | B105 · Integrated with the consent drawer fix and its keyboard, contrast and zoom tests. |
| `3802f051` | Pending | fix(desktop): show history delete focus | Earlier lane first |
| `cf8c2ee4` | Skipped | docs(desktop): audit reverse dialog focus | Documentation or evidence only |
| `e76e368d` | Skipped | docs(desktop): record delete dialog focus loss | Documentation or evidence only |
| `2a86ff87` | Pending | fix(desktop): restore history delete cancel focus | Earlier lane first |
| `9f691154` | Pending | test(desktop): target visible history guidance | Earlier lane first |
| `5b3f8e03` | Pending | test(desktop): check suggest prompt accessible state | Earlier lane first |
| `89b0cad6` | Pending | fix(desktop): retain focus after deleting history row | Earlier lane first |
| `eb541466` | Pending | fix(desktop): clear history search focus outline | Earlier lane first |
| `ed42bf3e` | Skipped | docs(desktop): audit dark settings contrast | Documentation or evidence only |
| `f3488c08` | Skipped | docs(desktop): measure settings contrast at widths | Documentation or evidence only |
| `d801fd47` | Pending | fix(desktop): improve settings search label contrast | Earlier lane first |
| `542d4e31` | Skipped | docs(desktop): audit scrolled settings contrast | Documentation or evidence only |
| `ff8ba4d3` | Skipped | docs(desktop): qualify settings scroll audit | Documentation or evidence only |
| `3d8ea4f4` | Skipped | docs(desktop): check settings content contrast | Documentation or evidence only |
| `98bc73d6` | Skipped | docs(desktop): verify history deletion at widths | Documentation or evidence only |
| `1fe6cac8` | Skipped | docs(desktop): verify history keyboard deletion | Documentation or evidence only |
| `22aea361` | Skipped | docs(desktop): check keyboard history entry | Documentation or evidence only |
| `19f65376` | Skipped | docs(desktop): verify reverse dialog keyboard flow | Documentation or evidence only |
| `c4456b4c` | Skipped | docs(desktop): recheck interaction timings | Documentation or evidence only |
| `d941966a` | Skipped | docs(desktop): recheck distinct session timings | Documentation or evidence only |
| `7d78cc6c` | Skipped | docs(desktop): audit offline dialog keyboard flow | Documentation or evidence only |
| `cd0e4ba3` | Skipped | docs(desktop): check offline dialog reverse traversal | Documentation or evidence only |
| `9fd63e67` | Skipped | docs(desktop): audit offline dialog focus contrast | Documentation or evidence only |
| `8bad3f94` | Skipped | docs(desktop): check offline dark dialog clipping | Documentation or evidence only |
| `ad18b51f` | Skipped | docs(desktop): measure fresh process chat latency | Documentation or evidence only |
| `301aa884` | Skipped | docs(desktop): attribute fresh chat timing | Documentation or evidence only |
| `a4a1ab79` | Skipped | docs(desktop): separate history and chat timing phases | Documentation or evidence only |
| `8cd02a03` | Skipped | docs(desktop): trace history locator wait | Documentation or evidence only |
| `c468896f` | Pending | test(desktop): check focus contrast | Earlier lane first |
| `f6bce06c` | Pending | fix(desktop): clarify history preview recovery | Earlier lane first |
| `450aa558` | Pending | fix(desktop): keep timezone search readable at high zoom | Earlier lane first |
| `3214df63` | Pending | fix(desktop): keep language search visible at high zoom | Earlier lane first |
| `b1137991` | Pending | fix(desktop): restore focus after custom model editing | Earlier lane first |
| `8db09cb6` | Pending | fix(desktop): keep model dialog footer actions in view | Earlier lane first |
| `abe374b5` | Pending | fix(desktop): show keyboard focus on model dialog actions | Earlier lane first |
| `037f54bf` | Pending | fix(desktop): improve model search text contrast | Earlier lane first |
| `5e75b25d` | Pending | fix(desktop): show focus on model search | Earlier lane first |
| `d804bff7` | Pending | fix(desktop): show focus on model dialog close | Earlier lane first |
| `87f2f0d7` | Pending | fix(desktop): label model search for assistive technology | Earlier lane first |
| `da5d29d1` | Pending | fix(desktop): wrap long model identifiers in picker | Earlier lane first |
| `37499908` | Pending | fix(desktop): keep long model results readable | Earlier lane first |
| `1aae6400` | Pending | fix(desktop): retry failed History previews in place | Earlier lane first |
| `bff7eaf6` | Pending | fix(desktop): show keyboard focus on History preview actions | Earlier lane first |
| `70701cf6` | Pending | fix(desktop): show focus on the History preview opener | Earlier lane first |
| `5aca6565` | Pending | fix(desktop): expose History preview retry status to assistive technology | Earlier lane first |
| `ab102b87` | Pending | fix(desktop): distinguish History preview Retry while loading | Earlier lane first |
| `09a458ea` | Pending | fix(desktop): keep long History previews keyboard-scrollable | Earlier lane first |
| `387bc8a5` | Pending | fix(desktop): keep History preview controls visible in short windows | Earlier lane first |
| `52d91d39` | Pending | fix(desktop): explain how to continue from an empty History preview | Earlier lane first |
| `0c43fed1` | Pending | fix(desktop): restore History search focus when preview rows disappear | Earlier lane first |
| `db100a2c` | Pending | fix(desktop): refocus the selected History preview | Earlier lane first |
| `772e6025` | Pending | fix(desktop): restore focus to rebuilt History preview rows | Earlier lane first |
| `9a2193ca` | Pending | fix(desktop): refresh renamed History previews | Earlier lane first |
| `5ea31a5e` | Pending | fix(desktop): update open History previews after rename | Earlier lane first |
| `248c151f` | Pending | fix(desktop): clear deleted chats from History previews | Earlier lane first |
| `fe136e4b` | Pending | fix(desktop): refresh History search after renaming a chat | Earlier lane first |
| `d9b73953` | Pending | fix(desktop): restore focus after closing History rename | Earlier lane first |
| `a4621db6` | Pending | fix(desktop): give the rename textbox a localized accessible name | Earlier lane first |
| `10bd725d` | Pending | fix(desktop): preserve keyboard focus through History rename | Earlier lane first |
| `c250c854` | Pending | fix(desktop): keep History delete confirmations readable | Earlier lane first |
| `e02922d6` | Pending | fix(desktop): restore Preview focus after cancelling History delete | Earlier lane first |
| `c8370f76` | Pending | fix(desktop): use the localized tooltip on History Preview | Earlier lane first |
| `2bfe27c3` | Pending | fix(desktop): show keyboard focus on History search Retry | Earlier lane first |
| `2e34e2f3` | Pending | fix(desktop): reveal History search after keyboard Retry | Earlier lane first |
| `399a03fe` | Pending | fix(desktop): keep History search coverage accessible | Earlier lane first |
| `9a3c8ba9` | Pending | fix(desktop): show focus on History search controls | Earlier lane first |
| `93ddc553` | Pending | fix(desktop): preserve profile names in History warnings | Earlier lane first |
| `1d5287c5` | Pending | fix(desktop): keep Retry visible in long History warnings | Earlier lane first |
| `0dfd4c55` | Pending | fix(desktop): show keyboard focus on History tabs | Earlier lane first |
| `722d2967` | Pending | fix(desktop): make History Sessions disclosure accessible | Earlier lane first |
| `f01bbd6a` | Pending | fix(desktop): make History project disclosure accessible | Earlier lane first |
| `7a2a6b86` | Pending | fix(desktop): reveal History project New session on keyboard focus | Earlier lane first |
| `653d3edf` | Pending | fix(desktop): prevent overlapping History project tooltips | Earlier lane first |
| `36fd1f85` | Pending | fix(desktop): keep History project Actions visible and focused | Earlier lane first |
| `80c10cbf` | Pending | fix(desktop): name History Appearance and restore Escape focus | Earlier lane first |
| `09307f7b` | Pending | fix(desktop): keep History project Appearance inside the window | Earlier lane first |
| `14de9a12` | Pending | fix(desktop): show focus on project Appearance controls | Earlier lane first |
| `99a7f629` | Pending | fix(desktop): localize project Appearance control names | Earlier lane first |
| `06304282` | Pending | fix(desktop): improve No color contrast in project Appearance | Earlier lane first |
| `a07eef9a` | Pending | fix(desktop): prevent overlapping project icon tooltips | Earlier lane first |
| `8e699b83` | Pending | fix(desktop): make selected project icons distinguishable | Earlier lane first |
| `cdfa09c9` | Pending | fix(desktop): clarify selected project color | Earlier lane first |
| `93bf2e6d` | Pending | fix(desktop): expose project color selection | Earlier lane first |
| `266badfb` | Pending | fix(desktop): show Focus destination labels on keyboard focus | Earlier lane first |
| `cfca2813` | Pending | fix(desktop): show Focus utility labels on keyboard focus | Earlier lane first |
| `f6e38279` | Picked | fix(desktop): keep usage consent actions in view | B105 · Integrated with the consent drawer fix and its keyboard, contrast and zoom tests. |
| `3458c211` | Picked | fix(desktop): move keyboard focus into consent details | B105 · Integrated with the consent drawer fix and its keyboard, contrast and zoom tests. |
| `b6e94d45` | Picked | fix(desktop): improve consent details description contrast | B105 · Integrated with the consent drawer fix and its keyboard, contrast and zoom tests. |
| `23335c95` | Pending | fix(desktop): keep starter prompts above the chat composer | Earlier lane first |
| `5bb39815` | Pending | fix(desktop): improve starter prompt instructions contrast | Earlier lane first |
| `a0937d18` | Pending | fix(desktop): improve prompt snippets dialog text contrast | Earlier lane first |
| `0f7e63b6` | Pending | fix(desktop): show keyboard focus in the prompt snippets dialog | Earlier lane first |
| `1ab3c25e` | Pending | fix(desktop): keep prompt snippets clear of the close button | Earlier lane first |
| `8efc70af` | Pending | fix(desktop): restore focus after dismissing prompt snippets | Earlier lane first |
| `65777231` | Pending | fix(desktop): improve Add context menu text contrast | Earlier lane first |
| `55627de2` | Pending | fix(desktop): localize the Add context control | Earlier lane first |
| `a0c2c58f` | Pending | fix(desktop): bring the Add context anchor into view | Earlier lane first |
| `0f22dfac` | Pending | fix(desktop): keep the Add context menu above fixed title controls | Earlier lane first |
| `6cfabef9` | Pending | fix(desktop): explain and validate composer URL attachments | Earlier lane first |
| `67a31a07` | Pending | fix(desktop): restore keyboard focus in the Attach URL dialog | Earlier lane first |
| `63eea2a5` | Pending | fix(desktop): give composer attachment controls separate hit targets | Earlier lane first |
| `f0920f85` | Pending | fix(desktop): return focus after removing a composer attachment | Earlier lane first |
| `ce95e885` | Pending | fix(desktop): keep composer image zoom controls clear of the preview | Earlier lane first |
| `ef82138c` | Pending | fix(desktop): name the composer image preview dialog | Earlier lane first |
| `77c42326` | Pending | fix(desktop): preserve keyboard focus in the composer image preview | Earlier lane first |
| `c68477c4` | Pending | fix(desktop): improve image preview and attachment contrast | Earlier lane first |
| `da141d46` | Pending | fix(desktop): recover from unreadable composer image previews | Earlier lane first |
| `9e7a7495` | Pending | fix(desktop): make notification details readable by keyboard | Earlier lane first |
| `55233cb6` | Pending | fix(desktop): keep long notification diagnostics scrollable | Earlier lane first |
| `df5a660f` | Pending | fix(desktop): localize notification details in Thai | Earlier lane first |
| `3803da9d` | Pending | fix(desktop): restore visible focus to notification actions | Earlier lane first |
| `8043c27c` | Pending | fix(desktop): keep expanded notification controls reachable | Earlier lane first |
| `41b833db` | Pending | fix(desktop): localize queued recovery notices in Thai | Earlier lane first |
| `f9c12a0a` | Pending | fix(desktop): localize Settings actions in Thai | Earlier lane first |
| `caed6f93` | Pending | fix(desktop): explain how to retry a config export | Earlier lane first |
| `f2b31d8e` | Pending | fix(desktop): fit expanded error details in short windows | Earlier lane first |
| `83f144d6` | Pending | fix(desktop): keep queued error controls above the window edge | Earlier lane first |
| `eeb0e390` | Pending | fix(desktop): keep recovery actions visible below long diagnostics | Earlier lane first |
| `e22ee8e3` | Pending | fix(desktop): limit Clear all to the displayed notification stack | Earlier lane first |
| `86d32ca0` | Pending | fix(desktop): raise informational notification text contrast | Earlier lane first |
| `cf78b6a3` | Pending | fix(desktop): translate the keep-awake offer into Thai | Earlier lane first |
| `fa9d9ff1` | Pending | fix(desktop): keep keyboard focus visible and clear of confirmation titles | Earlier lane first |
| `6c907a80` | Pending | fix(desktop): raise confirmation warning contrast | Earlier lane first |
| `f10e956d` | Pending | fix(desktop): show the selected Settings profile name before reset | Earlier lane first |
| `f89ceb72` | Pending | fix(desktop): localize the Settings reset confirmation in Thai | Earlier lane first |
| `5a7fb793` | Pending | fix(desktop): explain how to import when the Settings picker is unavailable | Earlier lane first |
| `cd4b90be` | Pending | fix(desktop): ignore superseded config imports and report file read failures | Earlier lane first |
| `642be96c` | Pending | fix(desktop): keep file contents out of invalid import messages | Earlier lane first |
| `baf86861` | Pending | fix(desktop): recheck the Settings draft before clearing toolsets | Earlier lane first |
| `a761de58` | Pending | fix(desktop): restore Actions focus after an import confirmation | Earlier lane first |
| `8dc979f9` | Pending | fix(desktop): translate the toolset confirmation into Thai | Earlier lane first |
| `086e59c2` | Pending | fix(desktop): wrap long model choices inside the Settings viewport | Earlier lane first |
| `af83832a` | Pending | fix(desktop): restore model option focus and custom action contrast | Earlier lane first |
| `59230d5f` | Pending | fix(desktop): use the Thai language pack for main model settings | Earlier lane first |
| `d7db45df` | Pending | fix(desktop): keep keyboard focus and editor identity through fallback changes | Earlier lane first |
| `30b4cd46` | Pending | fix(desktop): keep fallback model actions in view at 200% zoom | Earlier lane first |
| `52f1827d` | Pending | fix(desktop): name fallback controls by row and localize setup guidance | Earlier lane first |
| `bc1a370d` | Pending | fix(desktop): preserve focus and editor identity across reference model edits | Earlier lane first |
| `8480565a` | Pending | fix(desktop): keep reference and billing notes inside narrow model settings | Earlier lane first |
| `62ca9f3c` | Pending | fix(desktop): localize mixture presets and distinguish reference removals | Earlier lane first |
| `a0f01eba` | Pending | fix(desktop): keep mixture preset drafts and selection until saves succeed | Earlier lane first |
| `4182d707` | Pending | fix(desktop): wrap long mixture preset names within narrow settings | Earlier lane first |
| `39d2391d` | Pending | fix(desktop): explain disabled mixture preset actions | Earlier lane first |
| `8f787750` | Pending | fix(desktop): keep auxiliary editor focus and ignore stale profile saves | Earlier lane first |
| `16393d0c` | Pending | fix(desktop): wrap long auxiliary model values in narrow settings | Earlier lane first |
| `29b95954` | Pending | fix(desktop): localize auxiliary tasks and identify actions by task | Earlier lane first |
| `6428e8ed` | Pending | fix(desktop): keep auxiliary provider warnings readable in narrow settings | Earlier lane first |
| `501114ce` | Pending | fix(desktop): return focus to the affected task after warning dismissal | Earlier lane first |
| `dfc4a612` | Pending | fix(desktop): match auxiliary warning verbs to the task count | Earlier lane first |
| `6c1f9e89` | Pending | fix(desktop): wrap subagent routes and keep provider choices in view | Earlier lane first |
| `1f838b58` | Pending | fix(desktop): keep subagent inheritance edits cancellable and return focus | Earlier lane first |
| `a038c81e` | Pending | fix(desktop): explain disabled subagent routes and localize Thai defaults | Earlier lane first |
| `e731ca64` | Pending | fix(desktop): keep subagent checkboxes and Apply readable on focus | Earlier lane first |
| `5d243fbf` | Pending | fix(desktop): return focus to the font field after reset | Earlier lane first |
| `ca5dba15` | Pending | fix(desktop): keep typography controls readable at high zoom | Earlier lane first |
| `f1b9a0b1` | Pending | fix(desktop): translate Thai typography and name font options by field | Earlier lane first |
| `e353d915` | Pending | fix(desktop): keep theme selection and keyboard focus clear after removal | Earlier lane first |
| `d6960b4c` | Pending | fix(desktop): keep theme controls and search feedback inside narrow settings | Earlier lane first |
| `18ce7871` | Pending | fix(desktop): hide stale Marketplace choices when theme search changes | Earlier lane first |
| `f4bcbe8b` | Pending | fix(desktop): keep theme install failures beside the affected result | Earlier lane first |
| `6abada5f` | Pending | fix(desktop): keep Marketplace theme actions readable at high zoom | Earlier lane first |
| `d6c1bd3b` | Picked | fix(desktop): translate usage consent and test the shipped Thai pack | B105 · Integrated with the consent drawer fix and its keyboard, contrast and zoom tests. |
| `769eb283` | Picked | fix(desktop): wrap consent explanations and reveal the entire focus outline | B105 · Integrated with the consent drawer fix and its keyboard, contrast and zoom tests. |
| `76ac33d5` | Pending | fix(desktop): localize starter drafts and the Add context menu in Thai | Earlier lane first |
| `dbd0ef07` | Pending | fix(desktop): keep Add context in view when the composer moves | Earlier lane first |
| `646cb1c8` | Pending | fix(desktop): translate History project actions with the shipped Thai pack | Earlier lane first |
| `f23831d7` | Pending | fix(desktop): keep the outgoing project tooltip off the Actions menu | Earlier lane first |
| `d3d7f5c3` | Pending | fix(desktop): keep Rename and Delete reachable in short project menus | Earlier lane first |
| `987a80f4` | Pending | fix(desktop): localize project choices and keep names with their colors | Earlier lane first |
| `e91add02` | Pending | fix(desktop): ship Thai instructions and actions for attaching links | Earlier lane first |
| `84d32c87` | Pending | fix(desktop): announce attachment preview and removal in Thai | Earlier lane first |
| `770defe6` | Pending | fix(desktop): keep the editor in view when attachments wrap | Earlier lane first |
| `3c24c002` | Pending | fix(desktop): refresh composer hints in place when the language changes | Earlier lane first |
| `65c7335d` | Pending | fix(desktop): translate History session actions and confirmations in the Thai pack | Earlier lane first |
| `4de02a8a` | Pending | fix(desktop): keep History session menus above window controls | Earlier lane first |
| `abdd8e55` | Pending | fix(desktop): hide the outgoing History preview tooltip over session actions | Earlier lane first |
| `000f4160` | Pending | fix(desktop): keep History timestamps clear of the open menu button | Earlier lane first |
| `f32bebeb` | Pending | test(desktop): let dialog focus cleanup finish in the session routing suite | Earlier lane first |
| `99501f60` | Pending | fix(desktop): keep History session submenus inside narrow windows | Earlier lane first |
| `88fbbfec` | Pending | fix(desktop): improve contrast for the History no color action | Earlier lane first |
| `ca18778f` | Pending | fix(desktop): support keyboard selection and localized names in History chat colors | Earlier lane first |
| `c26abf88` | Pending | fix(desktop): keep long History project lists within the window at high zoom | Earlier lane first |
| `dfcbef73` | Pending | fix(desktop): show keyboard focus at both edges of the History project list | Earlier lane first |
| `68c9e98c` | Pending | fix(desktop): focus the first History move destination when projects load late | Earlier lane first |
| `5cd341fa` | Pending | fix(desktop): wait for History move destinations before showing an empty list | Earlier lane first |
| `b45441c8` | Pending | fix(desktop): raise contrast for the empty History move destination list | Earlier lane first |
| `8a476a17` | Pending | fix(desktop): settle project tree reads on failure and disconnect | Earlier lane first |
| `7e993ad0` | Pending | fix(desktop): retry failed History move destination reads in place | Earlier lane first |
| `2b24ff28` | Pending | fix(desktop): restore focus when a History move destination disappears | Earlier lane first |
| `473ea436` | Pending | fix(desktop): keep the focused History destination in view after refresh | Earlier lane first |
| `392fc238` | Pending | fix(desktop): show keyboard focus throughout History session actions | Earlier lane first |
| `32b568af` | Pending | fix(desktop): improve focused Delete contrast in the History context menu | Earlier lane first |
| `da18a9b4` | Pending | fix(desktop): retain the History rename draft and caret through save failures | Earlier lane first |
| `3c33ca40` | Pending | fix(desktop): show readable saving feedback in History Rename | Earlier lane first |
| `9188196f` | Pending | fix(desktop): explain busy and conflicting History renames inside the dialog | Earlier lane first |
| `ffa1f74d` | Pending | fix(desktop): require a fresh Enter to retry a rejected History rename | Earlier lane first |
| `e2283b80` | Pending | fix(desktop): preserve the History rename draft on IME and repeated Escape | Earlier lane first |
| `6d2a3f36` | Pending | fix(desktop): explain unconfirmed History renames without covering the dialog | Earlier lane first |
| `ba8dc44e` | Pending | fix(desktop): flag unconfirmed History renames after a lost reply | Earlier lane first |
| `256b7a92` | Pending | fix(desktop): explain unavailable chats in History Rename | Earlier lane first |
| `958ebe6c` | Pending | fix(desktop): explain profile and permission refusals in History Rename | Earlier lane first |
| `ff573c46` | Pending | fix(desktop): explain temporary service refusals in History Rename | Earlier lane first |
| `0a3b4742` | Pending | fix(desktop): keep unfamiliar rename codes out of History alerts | Earlier lane first |
| `fdb587be` | Pending | fix(desktop): distinguish rejected History renames from lost replies | Earlier lane first |
| `184a8154` | Pending | fix(desktop): keep one-word History rename errors beside the draft | Earlier lane first |
| `38457e70` | Pending | fix(desktop): clear stale History title validation after an edit | Earlier lane first |
| `a50e216d` | Pending | fix(desktop): link History rename guidance to the title field | Earlier lane first |
| `b3e41ae3` | Pending | fix(desktop): restore the pending History rename draft after Escape | Earlier lane first |
| `d82e3a90` | Pending | fix(desktop): keep a reopened History rename focused after a late save | Earlier lane first |
| `dd069068` | Pending | fix(desktop): block History rename after a connection or profile switch | Earlier lane first |
| `aa852f05` | Pending | fix(desktop): stop retrying a live rename on a different route | Earlier lane first |
| `539bfd67` | Pending | fix(desktop): keep History drafts when a rename reply is unconfirmed | Earlier lane first |
| `9d0c37f1` | Pending | fix(desktop): distinguish queued History titles from saved renames | Earlier lane first |
| `5db1371f` | Pending | fix(desktop): reject malformed stored titles before confirming History renames | Earlier lane first |
| `06a4d3d2` | Pending | fix(desktop): keep History rename status stable across surrounding spaces | Earlier lane first |
| `37d058a3` | Pending | fix(desktop): describe History rename status on the title field | Earlier lane first |
| `31d82e70` | Pending | fix(desktop): describe a pending History save on the focused title field | Earlier lane first |
| `c8d26ae8` | Pending | fix(desktop): mark rejected History titles invalid until corrected | Earlier lane first |
| `9bf9e7e3` | Pending | fix(desktop): require a fresh keypress to confirm after opening a menu action | Earlier lane first |
| `421e212d` | Pending | fix(desktop): ignore IME composition keys in confirmation dialogs | Earlier lane first |
| `62b2db8f` | Pending | fix(desktop): keep dialogs open when Escape belongs to the input method | Earlier lane first |
| `a7c100af` | Pending | fix(desktop): focus Cancel when a confirmation is refused immediately | Earlier lane first |
| `38e4436c` | Pending | fix(desktop): improve confirmation error text contrast | Earlier lane first |
| `4859fc7d` | Skipped | test(desktop): drain deferred History menu focus events before teardown | B34 · Same timer turn after menu cleanup and before clearing mocks as `481971ac`. |
| `fe4cc06f` | Picked | fix(desktop): require confirmed archive replies before removing chats | B51 · Sessions settings and dependencies through dafd224f. |
| `f9cad701` | Picked | fix(desktop): keep each archive action busy until its own reply | B51 · Sessions settings and dependencies through dafd224f. |
| `734e659e` | Picked | fix(desktop): translate archive actions and recovery guidance into Thai | B51 · Sessions settings and dependencies through dafd224f. |
| `4811c9e3` | Picked | fix(desktop): keep archive counts and delete confirmations legible | B51 · Sessions settings and dependencies through dafd224f. |
| `d38dc546` | Picked | fix(desktop): route Settings archive writes to the saved chat owner | B51 · Sessions settings and dependencies through dafd224f. |
| `a33734c2` | Picked | fix(desktop): isolate same-ID archive rows and guard shared deletion | B51 · Sessions settings and dependencies through dafd224f. |
| `d446cc8c` | Picked | fix(desktop): invalidate archive confirmations and replies on scope changes | B51 · Sessions settings and dependencies through dafd224f. |
| `619e5424` | Picked | fix(desktop): keep archive retry focused without reloading retention settings | B51 · Sessions settings and dependencies through dafd224f. |
| `cf974299` | Picked | fix(desktop): show one localized archive title through delete confirmation | B51 · Sessions settings and dependencies through dafd224f. |
| `b193ddd8` | Picked | fix(desktop): wrap long archive titles and previews inside narrow panes | B51 · Sessions settings and dependencies through dafd224f. |
| `7d2d0414` | Picked | fix(desktop): restore unconfirmed auto-archive settings and explain recovery | B51 · Sessions settings and dependencies through dafd224f. |
| `3b5569f1` | Picked | fix(desktop): serialize rapid auto-archive edits per field | B51 · Sessions settings and dependencies through dafd224f. |
| `b5ecac96` | Picked | fix(desktop): keep keyboard focus visible on the auto-archive switch | B51 · Sessions settings and dependencies through dafd224f. |
| `0518c786` | Picked | fix(desktop): wrap the default folder once and localize the Thai settings row | B51 · Sessions settings and dependencies through dafd224f. |
| `70fcc611` | Picked | fix(desktop): retry unreadable default folder settings without losing focus | B51 · Sessions settings and dependencies through dafd224f. |
| `6e2371e6` | Picked | fix(desktop): reject failed default folder saves and retain keyboard focus | B51 · Sessions settings and dependencies through dafd224f. |
| `16eba02b` | Picked | fix(desktop): retry unreadable auto-archive settings without reloading chats | B51 · Sessions settings and dependencies through dafd224f. |
| `d695e616` | Picked | fix(desktop): preserve keyboard focus and contrast when restoring archived chats | B51 · Sessions settings and dependencies through dafd224f. |
| `dafd224f` | Picked | fix(desktop): preserve keyboard focus when deleting archived chats | B51 · Keep Delete focused during the request and recover focus on success. |
| `d38b313f` | Picked | fix(desktop): recover focus and discard unsaved days after auto-archive refusal | B52 · Merged into the current source and tests. |
| `888db9b8` | Picked | fix(desktop): keep interval save feedback accessible when auto-archive is off | B52 · Merged into the current source and tests. |
| `5476bbf9` | Picked | fix(desktop): commit valid archive intervals from the keyboard without coercing invalid days | B53 · Merged into the current source and tests. |
| `746a2d83` | Picked | fix(desktop): explain rejected auto-archive intervals to keyboard and screen reader users | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `1e25f294` | Picked | fix(desktop): preserve zero and fractional auto-archive cutoffs on read and rollback | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `5d7698f9` | Picked | fix(desktop): step from fractional archive cutoffs to whole days with arrow keys | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `b0870498` | Picked | fix(desktop): offer retry for malformed auto-archive switch settings | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `0f244d4c` | Picked | fix(desktop): offer retry instead of guessing unreadable archive intervals | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `8723260e` | Picked | fix(desktop): reject archive day fractions lost to numeric rounding | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `b66253bd` | Picked | fix(desktop): restore saved days when rejected digits round to the same interval | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `40b99f32` | Picked | fix(desktop): identify archived chats on restore and delete controls | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `5b04303a` | Picked | fix(desktop): keep fractional archive intervals readable in narrow settings panes | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `d63c253b` | Picked | fix(desktop): distinguish same-title archive actions by folder and message count | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `9c54dd44` | Picked | fix(desktop): retain duplicate chat details in archive delete confirmation | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `6d7fda4d` | Picked | fix(desktop): distinguish archive titles that render with identical spacing | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `48c3ad8b` | Picked | fix(desktop): distinguish matching archive actions and delete prompts by preview | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `2ff3dd89` | Picked | fix(desktop): distinguish otherwise identical archive actions by activity time | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `e9844f7a` | Picked | fix(desktop): distinguish same-second archive actions and delete prompts | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `6f91356b` | Picked | fix(desktop): distinguish archive targets with equivalent Unicode labels | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `06eea3d0` | Picked | fix(desktop): distinguish archived chats during repeated local hours | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `037f14a1` | Picked | fix(desktop): identify the only dated chat among matching archive targets | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `b6134881` | Picked | fix(desktop): keep archive targets distinct across invisible word breaks | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `80d4f110` | Picked | fix(desktop): retain chat details on disabled archive delete buttons | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `de4a311e` | Picked | fix(desktop): use readable archive labels for formatting-only chat titles | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `24fe1124` | Picked | fix(desktop): distinguish archive actions across invisible direction and wrapping marks | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `4ccd0b40` | Picked | fix(desktop): keep archive settings usable with malformed chat metadata | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `2e710a49` | Picked | fix(desktop): keep the active language on the crash recovery screen | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `8b989685` | Picked | fix(desktop): keep recovery controls in view with long error details | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `7e023d84` | Picked | fix(desktop): restore keyboard outlines and contrast on crash recovery actions | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `6718381a` | Picked | fix(desktop): keep crash recovery usable for non-Error throws | B56 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `54800b30` | Picked | fix(desktop): report failed log opens and prevent duplicate requests during crash recovery | B57 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `2ffd9b6e` | Picked | fix(desktop): open diagnostics consent during root crash recovery before retry | B58 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `0a21cf3a` | Picked | fix(desktop): restore readable diagnostic notices and keyboard focus outlines | B58 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `d2b86213` | Picked | fix(desktop): retain the Thai close label in the recovery consent dialog | B58 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `67aa5d37` | Picked | fix(desktop): wrap long diagnostic failures above the recovery hint | B59 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `7e603538` | Picked | fix(desktop): show and copy diagnostic upload IDs when no link is returned | B59 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `8ec5af64` | Picked | fix(desktop): wrap diagnostic report links for keyboard inspection at high zoom | B60 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `996c2c02` | Picked | fix(desktop): announce diagnostics progress and label the result region | B61 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `b4d28776` | Picked | fix(desktop): keep keyboard outlines inside the diagnostics dialog and scroll region | B61 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `a0c42c96` | Picked | fix(desktop): use the diagnostic upload ID when the report link is unusable | B62 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `639ef7bd` | Picked | fix(desktop): distinguish unconfirmed diagnostic uploads and localize offline recovery | B63 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `f9e8e788` | Picked | fix(desktop): guard diagnostic uploads across disconnects and lost acknowledgements | B64 · Check the gateway after log collection and distinguish lost acknowledgements. |
| `d4d29a2e` | Picked | fix(desktop): retain keyboard focus during diagnostic uploads | B65 · Keep Upload focused while preventing duplicate requests. |
| `32f9c2ef` | Picked | fix(desktop): explain confirmed diagnostics uploads without a link or ID | B66 · Explain missing upload references in every supported diagnostics locale. |
| `1bf46c19` | Picked | fix(desktop): keep diagnostics copy feedback localized after a root error | B67 · Merge Thai copy feedback into the existing common keys. |
| `2c25ce38` | Picked | fix(desktop): prevent duplicate inline clipboard writes during retries | B68 · Keep inline clipboard retries single while writing. |
| `2766d57b` | Picked | fix(desktop): label failed diagnostics copies with a localized retry action | B69 · Show localized retry labels for failed diagnostics copies. |
| `2e085eca` | Picked | fix(desktop): keep diagnostics copy targets steady through retry feedback | B70 · Reserve label width across localized copy states. |
| `28f9984f` | Picked | fix(desktop): announce diagnostics copy results after focus moves | B71 · Check English and Thai feedback after focus leaves Copy. |
| `19b90281` | Picked | fix(desktop): prevent held Enter from repeating inline clipboard writes | B73 · Cancel repeated Enter keydowns on inline copy controls. |
| `be7218ba` | Picked | fix(desktop): guard crash log requests against held Enter and expose pending state | B74 · Prevent repeated Open logs requests and expose pending state. |
| `7c9d1b77` | Picked | fix(desktop): prevent repeated log reveals in settings and startup recovery | B76 · Share log reveal keyboard and pending behavior across recovery and settings. |
| `c9ac6dca` | Picked | fix(desktop): translate the Gateway log action and settings search result in Thai | B76 · Include the Thai diagnostics copy and preserve existing locale tests. |
| `841e35ad` | Picked | fix(desktop): keep search open when archived session metadata is not text | B76 · Guard archived session title, preview and branch metadata. |
| `b5b89f7c` | Picked | fix(desktop): localize unnamed History rows and skip malformed search text | B77 · Guard History labels and retain the cached matcher. Include the Thai placeholder from 65c7335d and display matching and owner tests from 6534adcc. |
| `a6087f94` | Picked | fix(desktop): prevent held Enter from retrying or reopening History previews | B78 · Guard the existing preview and retry buttons against held Enter. Adapt tests to the current focus behavior. |
| `2d0a37fb` | Picked | fix(desktop): preserve Thai marks and emoji at the History preview cutoff | B79 · Preserve complete graphemes at the History preview limit. |
| `3f0cbc3c` | Picked | fix(desktop): reject History previews stamped with another profile | B80 · Validate returned History profiles against the selected owner. |
| `f19027d5` | Picked | fix(desktop): bound History previews when gateways return full transcripts | B81 · Limit History to the last requested page before conversion. |
| `10a6ae0a` | Picked | fix(desktop): keep readable History turns when a preview row is missing | B82 · Keep readable History turns and retry incomplete previews. |
| `f58bab94` | Picked | fix(desktop): keep grouped History replies readable without parsing tool payloads | B83 · Separate grouped replies while omitting tool payloads. |
| `842e600b` | Picked | fix(desktop): preserve History reply boundaries across missing and system rows | B84 · Preserve separate turns across missing and system rows. |
| `d225e924` | Picked | fix(desktop): keep final answers visible after long History tool progress | B85 · Reserve preview space for the final answer after tool progress. |
| `d6aa1ca7` | Picked | fix(desktop): keep attachment-only messages visible in History previews | B86 · Keep attachment-only turns visible with localized labels. |
| `d674b4b0` | Picked | fix(desktop): use upload captions for untitled History chats | B89 · Use upload captions for untitled History chats. |
| `ad6e1dd1` | Picked | fix(desktop): keep session identifiers out of generated History titles | B90 · Strip leading composer references from generated History titles. |
| `d158a555` | Picked | fix(desktop): label leading chat references in History preview turns | B91 · Label complete leading chat references in user turns. |
| `ef225784` | Picked | test(desktop): await Catch up keyboard focus restoration before teardown | B91 · Wait for Escape to restore Search after the catalog closes. |
| `b586c454` | Picked | fix(desktop): label chat references after other History preview directives | B92 · Label chat references after other leading composer directives. |
| `05fadc9e` | Picked | fix(desktop): label mixed file and folder references in History previews | B93 · Label mixed file and folder references alongside chat references. |
| `f290cfb2` | Picked | fix(desktop): label History references before clipping preview text | B94 · Label complete History references before clipping the visible preview. |
| `8baafaf8` | Picked | fix(desktop): label indented references in History preview blocks | B95 · Handle shallow indentation while retaining examples. |
| `eb8609b8` | Picked | fix(desktop): label saved image hints in History and retain captions | B96 · Keep captions when labeling saved image hints. |
| `d6829b2c` | Picked | fix(desktop): handle bracketed image paths and URLs in History | B97 · Recognize brackets inside saved image paths and URLs. |
| `94c67cab` | Picked | fix(desktop): keep History attachment labels alongside captions | B98 · Preserve one label per lifted upload alongside the caption. |
| `c8f8d961` | Picked | fix(desktop): reserve space for upload labels in long History previews | B99 · Reserve space for localized attachment labels before clipping the caption. |
| `8ba7b163` | Picked | fix(desktop): exclude saved image separators from History caption limits | B100 · Exclude trailing separators from the saved image caption budget. |
| `8fde384d` | Picked | fix(desktop): hide saved image paths when History clips the next marker | B101 · Hide saved image paths before clipped markers in History. |
| `3c9cd939` | Picked | fix(desktop): recognize screenshot detail markers in History titles and previews | B102 · Handle screenshot detail markers in History. |
| `fa09af67` | Picked | fix(desktop): keep History captions readable when images precede text | B103 · Strip leading screenshot markers with saved attachments. |
| `1e0e1800` | Picked | fix(desktop): restore detailed screenshots as attachments in saved chats | B104 · Handle detail markers and both line endings. |
| `aa31a48a` | Picked | fix(desktop): show the filename when a saved image read returns no data | B104 · Replace the loading indicator on empty reads. |
| `b0c8d1e1` | Picked | fix(desktop): keep the status drawer handle clear of consent buttons | B105 · Reserve grip clearance. Use the driver sandbox import and include both Thai Close labels. |
| `a612221f` | Picked | fix(desktop): retire broken actions on expired chat image previews | B106 · Replace expired image actions with the filename. |
| `ef9e1161` | Picked | fix(desktop): fade only chat prompts that overflow their bubble | B106 · Test overflow and outer resize in the existing thread harness. |
| `a01f5036` | Picked | fix(desktop): remove redundant blank lines above chat attachments | B106 · Keep caption paragraphs and remove trailing attachment separators. |
| `95bdac06` | Picked | fix(desktop): consume timeline arrow focus before returning to the composer | B108 · Consume arrow navigation before focus returns to the composer. |
| `948e682b` | Picked | fix(desktop): preserve Thai marks and emoji in timeline previews | B108 · Preserve grapheme boundaries in timeline previews. |
| `e9bc9f45` | Picked | fix(desktop): refresh the active timeline prompt when bottom following changes | B108 · Observe follow state changes after scrolling stops. |
| `c81683c1` | Picked | fix(desktop): reconcile live timeline prompts when saved row IDs arrive | B109 · Reconcile live prompts when saved row IDs arrive or change. |
| `559f5bd7` | Picked | fix(desktop): localize the chat timeline landmark and Thai history action | B109 · Keep integrated language packs and add the timeline landmark. |
| `0789a25e` | Picked | fix(desktop): translate Thai chat jump counts and approval labels | B109 · Keep the existing Thai message count and add jump and approval copy. |
| `15b0ef84` | Picked | fix(desktop): return focus after dismissing checkpoint restore | B111 · Return focus after checkpoint dismissal. |
| `910aa1f1` | Picked | fix(desktop): translate Thai reply actions and read-aloud feedback | B111 · Merge Thai reply and audio strings into the integrated pack. |
| `670b2b45` | Picked | fix(desktop): localize Thai edits and checkpoint warnings | B111 · Add Thai editing and checkpoint messages. |
| `2fe69102` | Picked | fix(desktop): keep focused checkpoint actions visible when the transcript follows the tail | B111 · Release bottom follow on keyboard focus above the transcript tail. |
| `a2780fe9` | Picked | fix(desktop): localize Thai message input and prompt suggestion guidance | B112 · Localize the message field and prompt suggestion guidance. |
| `0a0d54cc` | Picked | fix(desktop): translate Thai dictation states and composer voice controls | B112 · Add Thai voice and dictation labels. |
| `c417a78b` | Picked | fix(desktop): localize Thai composer model picker and pinned model guidance | B113 · Translate the model picker and pinned model guidance in Thai. |
| `b1689d79` | Picked | fix(desktop): translate Thai composer status drawer actions | B113 · Translate the composer status drawer toggle in Thai. |
| `a60f3053` | Picked | fix(desktop): reveal keyboard-focused reply actions beneath sticky prompts | B115 · Reveal reply actions during keyboard navigation. |
| `663418b6` | Picked | fix(desktop): keep keyboard focus and readable counts on the transcript jump button | B116 · Port jump button focus and contrast independently of pending action selectors. |
| `4c07afb0` | Picked | fix(desktop): keep keyboard-focused Edit clear of the transcript jump button | B116 · Reveal focused Edit above Jump. |
| `e2520762` | Picked | fix(desktop): translate Thai reasoning menu and route feedback | B117 · Translate reasoning controls with the nine model option values from pending 59230d5f. |
| `fda5f529` | Picked | fix(desktop): announce localized reasoning levels and composer loading states | B117 · Announce full reasoning levels and loading states. |
| `d90beea2` | Picked | fix(desktop): restore keyboard focus after choosing a quick reaction | B119 · Return keyboard focus after quick reactions. |
| `959e5590` | Picked | fix(desktop): localize emoji picker controls and improve result text contrast | B119 · Use localized emoji controls and clearer result text. |
| `f12f24d6` | Picked | fix(desktop): keep focused reaction controls visible below sticky prompts | B119 · Reveal focused reactions below sticky prompts. |
| `1c4aaf3c` | Picked | fix(desktop): increase keyboard focus contrast in chat emoji search | B120 · Increase emoji search focus contrast. |
| `3ade5256` | Picked | fix(desktop): outline the active emoji result during keyboard navigation | B120 · Outline the active emoji. |
| `0a62a818` | Picked | fix(desktop): expose emoji search loading and no matches as a persistent status | B121 · Keep emoji loading and empty messages in a persistent status. |
| `381cfd33` | Picked | fix(desktop): show keyboard focus above the quick reaction picker arrow | B123 · Keep quick reaction focus visible above the arrow and include the pointer focus fixture. |
| `71ae0faa` | Picked | fix(desktop): restore focus to sent messages after keyboard reactions | B125 · Return keyboard reaction focus to the sent message. |
| `75778f56` | Picked | fix(desktop): keep sent reaction removal reachable from the keyboard | B125 · Keep sent reaction removal focused across pointer movement. |
| `a8388101` | Picked | fix(desktop): clear saved reactions on the first repeat selection | B127 · Remove a saved reaction on the first repeated selection. |
| `8d2e1185` | Picked | fix(desktop): name quick and expanded reaction dialogs in the active language | B127 · Name both reaction dialogs in the active language. |
| `ee95ba89` | Picked | fix(desktop): keep saved chat reactions read-only when disabled | B128 · Keep saved reactions read-only while disabled and preserve the agent brand. |
| `c1d8971e` | Picked | fix(desktop): forget open chat pickers when reactions turn off | B128 · Close stale reaction pickers when reactions turn off. |
| `4ecf8dc9` | Picked | fix(desktop): reveal keyboard-focused reply links below pinned prompts | B129 · Reveal links obscured by sticky prompts. |
| `bd05b784` | Picked | fix(desktop): keep keyboard focus on reply links during pointer movement | B129 · Keep keyboard focus on assistant links while retaining pointer behavior. |
| `428fa15b` | Picked | fix(desktop): show an inset keyboard outline on chat reply links | B129 · Draw the outline inside a focused reply link. |
| `f66c2e34` | Picked | fix(desktop): reveal the start of oversized reply links on keyboard focus | B130 · Keep the first line of oversized links visible. |
| `10e1d275` | Picked | fix(desktop): keep focused reply links clear of Jump and newly pinned prompts | B132 · Keep focused links visible around Jump and sticky prompts. |
| `dc7fa509` | Picked | fix(desktop): reveal keyboard-focused reply actions behind Jump | B133 · Reveal focused reply buttons covered by Jump. |

## codex-flakes

| Source | Decision | Subject | Reason or destination |
| --- | --- | --- | --- |
| `501e1e4c` | Pending | test(state): isolate repair snapshot clock | Earlier lane first |
| `7b3996dd` | Pending | test(desktop): isolate provider settings profile | Earlier lane first |
| `71dfb417` | Pending | fix(kanban): fence dispatch to active binding | Earlier lane first |
| `522d99be` | Pending | test(desktop): reset preview profile buckets | Earlier lane first |
| `9ad2b7f7` | Pending | test(desktop): isolate preview dismissal session | Earlier lane first |
| `cbdc7910` | Pending | test(desktop): reset translucency fixture state | Earlier lane first |
| `12d4bf27` | Pending | test(gateway): confine project fixture git probe | Earlier lane first |
| `250fc2ee` | Pending | test(gateway): preserve cwd baseline in catalog test | Earlier lane first |
| `6dabbfdf` | Pending | test(desktop): reset side toggle orientation | Earlier lane first |
| `5070bf0d` | Skipped | test(desktop): reset project dialog fixture | B122 · Identical fixture reset included in bfe815bd. |
| `f2b7b614` | Pending | test(desktop): capture initial input modality | Earlier lane first |
| `95eeae23` | Pending | test(desktop): drain queued paste in its test | Earlier lane first |
| `b2244d23` | Pending | test(desktop): isolate unread watermark fixtures | Earlier lane first |
| `dcf1e413` | Pending | test(desktop): isolate onboarding launch lifecycle | Earlier lane first |
| `420dc3fd` | Picked | test(desktop): restore window after update cases | B52 · Restore test state for shuffled runs. |
| `bbe3ee40` | Picked | test(desktop): restore connection after update polling | B52 · Restore test state for shuffled runs. |
| `4d8edf9a` | Picked | test(desktop): reset update notification state | B52 · Restore test state for shuffled runs. |
| `64ad8d6e` | Pending | test(desktop): settle challenge fixture requests | Earlier lane first |
| `c61f60bf` | Pending | test(desktop): await reconnect import before clock | Earlier lane first |
| `dc5eefc2` | Pending | test(desktop): isolate stream refresh assertion | Earlier lane first |
| `7b783e3c` | Pending | test(desktop): isolate approval notification session | Earlier lane first |
| `0f0fa259` | Pending | fix(desktop): ignore consumed workspace changes | Earlier lane first |
| `851b58b3` | Pending | test(desktop): reset gateway connection mock | Earlier lane first |
| `b0bde2ce` | Pending | test(desktop): settle gateway reconnect imports | Earlier lane first |
| `697b4532` | Pending | test(desktop): reset context invalidation state | Earlier lane first |
| `13084e11` | Pending | test(desktop): reset connection registry mock | Earlier lane first |
| `1d718a42` | Pending | test(source): isolate fixture from parent git root | Earlier lane first |
| `d7913283` | Picked | test(desktop): restore prompt bridge descriptor | B52 · Restore test state for shuffled runs. |
| `80470a46` | Pending | test(desktop): reset bot activity watermarks | Earlier lane first |
| `0428818b` | Pending | test(desktop): isolate profile routing mock | Earlier lane first |
| `7439fbfc` | Pending | test(desktop): drain onboarding listener queue | Earlier lane first |
| `4de85fc2` | Pending | test(desktop): discard persisted reconnect tiles | Earlier lane first |
| `be2d313b` | Pending | test(desktop): clear pasted draft between cases | Earlier lane first |
| `93ee04bd` | Pending | test(desktop): await lazy highlight errors | Earlier lane first |
| `eaf76134` | Pending | test(desktop): initialize tombstone selection | Earlier lane first |
| `f255250a` | Pending | test(desktop): establish local model selection scope | Earlier lane first |
| `da86018a` | Pending | test(desktop): isolate branch transcript calls | Earlier lane first |
| `4092b55f` | Pending | test(desktop): isolate branch idempotency calls | Earlier lane first |
| `e1f78415` | Pending | test(desktop): seed curated model snapshot | Earlier lane first |
| `d41f6ed4` | Pending | test(desktop): isolate warm transcript tail | Earlier lane first |
| `799d70ed` | Pending | test(desktop): reset branch resume failure | Earlier lane first |
| `9e733bed` | Pending | test(desktop): finish drag click teardown | Earlier lane first |
| `ad651c31` | Pending | test(desktop): reset tile gateway mock | Earlier lane first |
| `bbb3b471` | Pending | test(desktop): settle focus teardown before jsdom exit | Earlier lane first |
| `1b667ffb` | Pending | test(state): remove sweep ordering dependency | Earlier lane first |
| `dcf2dfa8` | Pending | test(state): control turn lease clock | Earlier lane first |
| `b556b479` | Pending | test(gateway): join truncation worker | Earlier lane first |
| `141c2a06` | Pending | fix(cli): ignore pytest plugin profile flags | Earlier lane first |
| `9a45dc08` | Pending | test(gateway): isolate watcher home context | Earlier lane first |
| `0be76147` | Pending | test(gateway): isolate inline fallback persistence | Earlier lane first |
| `d9aad37c` | Pending | test(gateway): filter unrelated onboarding events | Earlier lane first |
| `af52b231` | Pending | test(gateway): scope database ownership checks | Earlier lane first |
| `4a3c7027` | Pending | test(gateway): join row resolution worker | Earlier lane first |
| `dfc26002` | Pending | test(gateway): isolate profile launch database | Earlier lane first |
| `66d64d7a` | Skipped | docs(test): record final flake evidence | Documentation or evidence only |
| `67e24815` | Pending | test(gateway): isolate socket watcher lifetime | Earlier lane first |
| `066ab82b` | Skipped | docs(test): record registry isolation investigation | Documentation or evidence only |
| `f3acab42` | Skipped | docs(test): record borrowed registry handle risk | Documentation or evidence only |
| `9c5f4c1b` | Skipped | docs(test): record publication timeout follow-up | Documentation or evidence only |
| `780891a0` | Pending | test(desktop): restore URL before cross-window queue tests | Earlier lane first |
| `a7ca7b96` | Pending | test(desktop): reset sign-in gateway mock per case | Earlier lane first |
| `37940f74` | Pending | test(desktop): bound Git fixture repository discovery | Earlier lane first |
| `7318589b` | Pending | test(desktop): simulate completion deadline clock | Earlier lane first |
| `cfd51b0d` | Skipped | test(desktop): shorten gateway socket fixture path | B27 · Already present in `813e752d` with the same short runtime prefix. Deep temporary paths can still exceed the local socket limit. |
| `d3800cd3` | Pending | test(desktop): clear composer fixture runtime state | Earlier lane first |
| `177bef4d` | Pending | test(desktop): shorten download control socket path | Earlier lane first |
| `b818c517` | Pending | test(desktop): shorten SSH control socket fixture | Earlier lane first |
| `01a04414` | Pending | test(desktop): clear dismissed background fixtures | Earlier lane first |
| `98a005ae` | Pending | test(desktop): reset settled clarify results | Earlier lane first |
| `82535123` | Pending | test(desktop): scope active sidebar navigation check | Earlier lane first |
| `82d12250` | Pending | test(state): scope WAL guard lifetime assertions | Earlier lane first |
| `f60029ee` | Pending | test(gateway): isolate display lease listener flag | Earlier lane first |
| `213ffc0f` | Pending | test(gateway): isolate nonvoice prompt cases | Earlier lane first |
| `cd736add` | Skipped | docs(test): record shuffled failure frequencies | Documentation or evidence only |
| `e484a3ba` | Skipped | docs(test): record post-fix mixed run | Documentation or evidence only |
| `98242402` | Skipped | docs(test): note display watcher follow-up | Report only |
| `43a9831f` | Skipped | docs(test): record isolated continuation checks | Documentation or evidence only |
| `27eecea4` | Skipped | docs(test): record watcher order probe | Documentation or evidence only |
| `c1128c39` | Skipped | docs(test): record watcher diagnostic limits | Documentation or evidence only |
| `163bf9d0` | Skipped | docs(test): narrow watcher order investigation | Documentation or evidence only |
| `d8753991` | Skipped | docs(test): record focused isolated failure checks | Documentation or evidence only |
| `37d71fb7` | Skipped | docs(test): clarify full-suite cleanup boundaries | Documentation or evidence only |
| `ab6f7e78` | Pending | test(desktop): isolate the gateway log preview fixture | Earlier lane first |
| `c6b704d6` | Pending | test(desktop): audit effective Local Accounts profile | Earlier lane first |
| `e85e2e03` | Pending | test(desktop): opt in to restoring unlisted chats | Earlier lane first |
| `0b2f8fc7` | Pending | test(desktop): open split recovery submenus by keyboard | Earlier lane first |
| `40567cb9` | Pending | test(desktop): fixture Linux gateway refusal during restart | Earlier lane first |
| `630e74d3` | Pending | test(desktop): follow Local reconnect keyboard order | Earlier lane first |
| `074d3205` | Pending | test(desktop): wheel the compact workspace scrollport | Earlier lane first |
| `0647a860` | Pending | fix(desktop): keep compact footer focus outlines visible | Earlier lane first |
| `82a00bca` | Pending | test(desktop): follow the localized Settings Search back control | Earlier lane first |
| `e13a532a` | Pending | test(desktop): start Bot Chat keyboard checks inside Monitor | Earlier lane first |
| `821ed13e` | Pending | test(desktop): hold Work Todo recovery offline on Linux | Earlier lane first |
| `fe108962` | Pending | test(desktop): isolate the Work Monitor gateway outage | Earlier lane first |
| `7a36019d` | Pending | test(desktop): persist Monitor report zoom across resize | Earlier lane first |
| `4b58b1fb` | Pending | test(desktop): make Monitor report resize deterministic | Earlier lane first |
| `b5ad84d2` | Pending | test(desktop): hold the same-ID transport restart offline on Linux | Earlier lane first |
| `25526313` | Pending | test(desktop): capture cold Local resume frames | Earlier lane first |
| `2dfffe52` | Pending | test(desktop): isolate the primary Local transport proxy | Earlier lane first |
| `4f6f70cf` | Pending | test(desktop): restore the original chat in the Local retry fixture | Earlier lane first |
| `598eeeb2` | Pending | test(desktop): stabilize peer window routing fixtures | Earlier lane first |
| `f82e75e9` | Pending | fix(desktop): allow quit after failed config reads | Earlier lane first |
| `4f40d198` | Pending | test(desktop): hold Stop recovery offline on Linux | Earlier lane first |
| `f0ad5a5d` | Pending | test(desktop): restore cold Local split chats in recovery fixtures | Earlier lane first |
| `8c8dab5b` | Pending | test(desktop): target Home in compact split recovery | Earlier lane first |
| `f318e07b` | Pending | fix(desktop): scope interrupted turn journals to the chat owner | Earlier lane first |
| `bfe52283` | Pending | test(desktop): hold the refusal during Settings recovery | Earlier lane first |
| `ee0b90ea` | Pending | test(desktop): stabilize Pocket crash recovery on Linux | Earlier lane first |
| `89c87782` | Pending | test(desktop): open Pocket handoff Inbox from the device bar | Earlier lane first |
| `08087792` | Pending | test(desktop): audit Pocket handoff submissions at the gateway | Earlier lane first |
| `8a5a5b6f` | Pending | test(desktop): stabilize Pocket approval Work handoff | Earlier lane first |
| `571440f3` | Pending | test(desktop): fence background Pocket Work owner dials | Earlier lane first |
| `bbce8f6a` | Pending | test(desktop): isolate Pocket replacement heartbeat | Earlier lane first |
| `9d1d478e` | Pending | fix(gateway): read owner decision history through the WAL pool | Earlier lane first |
| `c958c8e6` | Pending | fix(gateway): read Inbox goal previews without the writer lock | Earlier lane first |
| `4650e7c4` | Pending | fix(gateway): acknowledge Pocket decisions from the committed receipt | Earlier lane first |
| `8ac3c0b8` | Pending | fix(gateway): list Pocket Inbox while projects are being edited | Earlier lane first |
| `f9782405` | Pending | fix(gateway): read Pocket receipts during project edits | Earlier lane first |
| `92e4bf89` | Pending | fix(gateway): read Pocket Inbox during state writes | Earlier lane first |
| `8a30d24f` | Pending | fix(gateway): recover Pocket receipts during state writes | Earlier lane first |
| `ffb8b249` | Pending | fix(gateway): replay committed Pocket decisions during ledger writes | Earlier lane first |
| `0fe02f22` | Pending | test(gateway): control the Pocket Inbox reconnect budget clock | Earlier lane first |
| `17000c8f` | Pending | fix(gateway): recover Pocket Inbox during local state writes | Earlier lane first |
| `7d9c737c` | Pending | fix(desktop): close the Pocket Inbox when chat navigation starts | Earlier lane first |
| `c0ae3cba` | Pending | fix(desktop): keep edits made while a Pocket Work link opens | Earlier lane first |
| `34b5bb44` | Pending | fix(desktop): ignore Pocket chat lookups after navigation | Earlier lane first |
| `06dbef9d` | Pending | fix(desktop): cancel pending Pocket Work links on navigation | Earlier lane first |
| `3f43294a` | Pending | fix(desktop): release Pocket Work actions when the Inbox disconnects | Earlier lane first |
| `bca4ebbd` | Pending | fix(desktop): keep unsent Inbox replies when opening a Pocket chat | Earlier lane first |
| `85de3414` | Pending | fix(desktop): restore exact Inbox drafts when reopening from Work | Earlier lane first |
| `661427a0` | Pending | fix(desktop): keep Inbox replies scoped to the exact live question | Earlier lane first |
| `d215110a` | Pending | fix(desktop): keep Inbox reply errors on the original question | Earlier lane first |
| `868e988b` | Pending | fix(desktop): keep replacement Inbox questions after late answers | Earlier lane first |
| `9e47c6ff` | Picked | test(desktop): initialize the unscoped plugin socket case explicitly | B52 · Merged into the current source and tests. |
| `048831d5` | Picked | test(desktop): restore the avatar renderer after legacy SDK coverage | B52 · Merged into the current source and tests. |
| `d9c57135` | Picked | test(desktop): provide the profile response for collection creation from Trash | B52 · Merged into the current source and tests. |
| `997cb418` | Picked | test(desktop): reset board reads before counting mission progress requests | B52 · Merged into the current source and tests. |
| `7df0ccea` | Picked | test(desktop): complete the notification bridge in the journal retirement case | B52 · Merged into the current source and tests. |
| `410ba9c7` | Picked | test(desktop): isolate the active tool panel layout between shortcut cases | B52 · Merged into the current source and tests. |
| `bb5c33ea` | Picked | test(desktop): isolate backend recovery probes from remote status refreshes | B52 · Merged into the current source and tests. |
| `ab24477f` | Picked | test(desktop): cover reserved profile guidance in English and Thai | B52 · Merged into the current source and tests. |
| `f7fbf476` | Picked | test(desktop): exercise recent card removal in Japanese and Chinese | B52 · Merged into the current source and tests. |
| `c9af309c` | Picked | test(desktop): release discontinued status after retirement cases | B52 · Merged into the current source and tests. |
| `2f391e4d` | Picked | test(desktop): set review scope before opening the synthetic file tree | B52 · Merged into the current source and tests. |
| `5ed83efa` | Skipped | docs(test): record shuffled suite evidence and driver merge prerequisites | B52 · Evidence only. |
| `7978f954` | Picked | test(desktop): budget canonical Linux socket paths in deep checkouts | B53 · Merged into the current source and tests. |
| `9ec38bf5` | Picked | test(desktop): answer profile reads during gateway reconnect | B53 · Merged into the current source and tests. |
| `e5424a4c` | Picked | test(desktop): clear the saved startup route after gateway boot cases | B53 · Merged into the current source and tests. |
| `31f598eb` | Picked | perf(desktop): reuse session list measurements while scrolling | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `e227ba03` | Picked | perf(desktop): preserve timeline measurements while scrolling | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `5d618c78` | Picked | perf(desktop): reuse review file measurements while scrolling | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `ae44dc5c` | Picked | test(desktop): unmount agent terminal fixtures before clearing mocks | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `1c525297` | Picked | perf(desktop): reuse the expanded connector tool index while scrolling | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `8c1af82d` | Picked | perf(desktop): score session groups once before sorting sidebar roots | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `8029b847` | Picked | fix(desktop): avoid stack overflow when listing deeply forked sessions | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `fd449614` | Picked | perf(desktop): skip stale session aliases when all rows remain visible | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `b7662384` | Picked | perf(desktop): bypass branch indexing for flat sidebar sessions | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `ec0348dd` | Picked | perf(desktop): reuse visible session keys when walking sidebar forks | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `d36d57b8` | Picked | perf(desktop): reuse compression winners for stale sidebar fork targets | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `af205805` | Picked | perf(desktop): compare resolved sidebar fork parents without rekeying lineages | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `54a2706b` | Picked | perf(desktop): reuse the sidebar lineage index for unaliased forks | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `f1a35903` | Picked | perf(desktop): reconcile manual sidebar order in one pass over each input | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `bc8f2ef3` | Picked | perf(desktop): defer sidebar owner keys until server pins qualify | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `5f6eb83e` | Picked | perf(desktop): resolve sidebar gateway labels once per owner group | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `df4b0b7f` | Picked | perf(desktop): index saved gateway section ranks before sorting | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `5d3bbc18` | Picked | perf(desktop): batch Home session replacements before sorting | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `243469c3` | Picked | perf(desktop): index the saved session order across project previews | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `f7747205` | Picked | perf(desktop): batch session replacements in single-lane repositories | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `b0732a50` | Picked | perf(desktop): batch sidebar session updates across worktrees | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `47c77f43` | Picked | perf(desktop): reuse worktree path segments during sidebar refresh | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `7e4e5b15` | Picked | perf(desktop): reuse explicit folder paths across project previews | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `f3d8b58a` | Picked | perf(desktop): defer sidebar lineage scans until direct ownership misses | B56 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `c26eb246` | Picked | perf(desktop): build sidebar owner maps without flattening session trees | B57 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `ae268749` | Picked | perf(desktop): index conversation IDs directly on sidebar project entry | B58 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `f17b4481` | Picked | perf(desktop): stop sidebar conversation checks at the first matching ID | B59 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `cae94258` | Picked | perf(desktop): defer project preview lookups until live rows need placement | B60 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `b2a9de3b` | Picked | perf(desktop): skip saved order scans for single-row project previews | B61 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `e8825e91` | Picked | perf(desktop): avoid redundant conversation history scans in project previews | B62 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `0ae26e7a` | Picked | perf(desktop): skip unchanged project trees after session ownership filtering | B63 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `ba6bc209` | Picked | perf(desktop): defer sidebar session copies until cross-lane eviction | B64 · Defer session copies until eviction and preserve the original snapshot. |
| `4120c03e` | Picked | perf(desktop): scan worktree activity once per lane on tier ties | B66 · Cache activity for tied lanes within one sort. |
| `6dbff9dc` | Picked | perf(desktop): skip sidebar discovery indexes when no worktrees can be added | B67 · Keep sorting and path deduplication when discovery cannot add lanes. |
| `8eb0b051` | Picked | perf(desktop): fold home checkout sessions without flattening branch histories | B68 · Fold home sessions in encounter order. |
| `6b98c1d8` | Picked | perf(desktop): reuse locale collation when worktree activity ties | B70 · Reuse one collator per sort on activity ties. |
| `ba69a029` | Picked | perf(desktop): reuse session path segments during worktree placement | B71 · Keep persisted root matching while reusing parsed paths. |
| `d27816ce` | Picked | perf(desktop): resolve the sidebar folder fallback once per refresh | B72 · Preserve branch priority while finding the folder fallback once. |
| `da420082` | Picked | perf(desktop): index sidebar branch labels on the first ID miss | B75 · Index main branch labels on demand while preserving session recency. |
| `1505826c` | Picked | test(desktop): initialize cached SDK URLs under the Node test adapter | B75 · Initialize SDK URLs under the test adapter. |
| `c4f50feb` | Picked | test(desktop): clear inherited session action calls before branch and deletion cases | B75 · Include the full session test setup to isolate shuffled cases. |
| `1b99b6dd` | Picked | perf(desktop): index sidebar fallback paths as worktrees arrive | B77 · Index fallback paths incrementally and keep first matches. |
| `3c791332` | Picked | perf(desktop): retire stale sidebar aliases after a confirmed miss | B78 · Retire stale aliases only after a full miss and restore them on arrival. |
| `8e4402e6` | Picked | perf(desktop): skip empty worktrees during sidebar eviction checks | B79 · Skip empty sidebar worktrees while accounting for pending arrivals. |
| `1b5191ac` | Picked | perf(desktop): reuse sidebar worktree matches for consecutive chats in one directory | B81 · Reuse linked worktree matches for consecutive chats while preserving branch placement. |
| `662380ba` | Picked | fix(desktop): keep new sibling worktrees out of the Kanban lane | B82 · Keep sibling worktrees separate from task lanes. |
| `b1701a22` | Picked | perf(desktop): limit sidebar eviction scans to populated worktrees | B84 · Track occupied worktrees for live chat eviction. |
| `96d6be5f` | Picked | perf(desktop): index exact sidebar branch IDs during live refresh | B85 · Index sidebar branch IDs lazily while preserving first matches. |
| `10693825` | Picked | perf(desktop): index live chat eviction candidates across populated sidebar lanes | B86 · Index live chat eviction candidates across populated lanes. |
| `ddbdb94f` | Picked | perf(desktop): reuse interleaved worktree matches within a sidebar refresh | B89 · Reuse interleaved directory matches within one sidebar refresh. |
| `7b52765f` | Picked | perf(desktop): narrow sidebar worktree comparisons by folder name | B90 · Limit sidebar candidates by folder name before comparing full paths. |
| `f54d34cd` | Picked | perf(desktop): index same-named sidebar worktrees by full path | B92 · Index worktrees by depth and full comparison path. |
| `7b1a338d` | Picked | perf(desktop): bound repeated sidebar scans when chats move between lanes | B93 · Bound repeated scans for outgoing chats while preserving alias order. |
| `eb80202d` | Picked | perf(desktop): index project folder prefixes across sidebar previews | B95 · Index folder segments once per preview snapshot. |
| `64c10e53` | Picked | fix(desktop): honor compressed chat ownership in project filters and colors | B96 · Resolve compressed chat ownership consistently in filters and colors. |
| `59020430` | Picked | perf(desktop): share the sidebar folder index across filters and hidden counts | B97 · Retain the integrated session recency import. |
| `09a2b791` | Picked | perf(desktop): share project color lookups across sidebar chats and older tabs | B99 · Reuse the project color index until projects change. |
| `60434168` | Picked | perf(desktop): deduplicate sidebar PR lookups before sorting the query | B101 · Deduplicate sidebar lookups before sorting. |
| `fd2bc120` | Picked | perf(desktop): index fleet roster entries once per profile list build | B102 · Index fleet sources and agents once per roster build. |
| `3f5388ff` | Picked | perf(desktop): share saved profile ranks across fleet groups | B103 · Reuse profile ranks across fleet groups. |
| `322dc48d` | Picked | perf(desktop): index gateway labels once per sidebar grouping pass | B105 · Reuse the first matching gateway label across sidebar groups. |
| `23b1aa02` | Picked | perf(desktop): reuse live row keys when applying saved sidebar order | B106 · Read live keys once and preserve duplicate row ordering. |
| `71c5437e` | Picked | fix(desktop): preserve hidden gateway slots when drag order contains duplicates | B107 · Keep hidden gateway positions when drag IDs repeat. |
| `791c5a2a` | Picked | fix(desktop): deduplicate detached worktrees across trailing separators | B109 · Use normalized paths for detached discovery. |
| `abda7d19` | Picked | fix(desktop): keep detached chats at their checkout when branch names collide | B110 · Preserve detached checkout identity when directory and branch names collide. |
| `e2dfba34` | Picked | fix(sidebar): keep task checkouts in Kanban across repeated trailing separators | B112 · Recognize task roots with repeated trailing separators. |
| `d356b39b` | Picked | fix(desktop): distinguish Git worktree branches that differ only by case | B113 · Keep Git branches distinct by case while preserving session recency. |
| `66af22b0` | Picked | fix(desktop): keep Kanban task checkouts out of sidebar branch matching | B115 · Exclude task checkouts from branch matching. |
| `bebd4132` | Picked | fix(desktop): retain chats when moved worktree paths converge | B116 · Retain chats across converging paths. |
| `63905e72` | Picked | fix(desktop): fold former linked chats into Home when a branch returns | B118 · Fold returned branch chats into Home. |
| `a0a745b4` | Picked | perf(desktop): avoid repeated separator scans in sidebar worktree paths | B120 · Scan only the path suffix for trailing separators. |
| `a299f12b` | Picked | fix(sidebar): keep task chats in Kanban across repeated worktree separators | B121 · Recognize repeated separators before task folders. |
| `42c5d308` | Picked | perf(sidebar): share imported chat root comparisons across project repositories | B123 · Share normalized imported roots within one project refresh. |
| `5a60d0cd` | Picked | perf(sidebar): reuse working directory comparisons across repositories | B126 · Share path segments within a refresh and preserve repository placement. |
| `5315faca` | Picked | test(desktop): reset transcript reads before shuffled warm-cache cases | B126 · Reset transcript mocks for warm-cache tests. |
| `47200802` | Picked | test(desktop): separate local and remote warm resume fixture identities | B126 · Separate remote and local warm sessions. |
| `ffb97974` | Picked | test(desktop): isolate branch navigation from earlier transcript fixtures | B126 · Isolate branch transcript reads. |
| `f56f3fd3` | Picked | perf(sidebar): stop indexing older chats when the project preview is covered | B128 · Stop indexing when live conversation IDs cover the preview. |
| `d86f1e0d` | Picked | perf(sidebar): stop scanning saved order once all local keys are ranked | B130 · Stop ranking after every distinct local key is covered. |
| `ddc04417` | Picked | test(desktop): settle cold reconnect before reusing a missing connection | B130 · Await cold reconnect before checking missing connection cleanup. |
| `d436fbd0` | Picked | perf(sidebar): stop restoring saved order once every loaded ID is found | B132 · Stop reading saved order after the last loaded session in reconcileFreshFirst. |
| `85761faa` | Picked | perf(sidebar): sort only date groups with out-of-order chats | B133 · Keep the existing inversion check. Add duplicate-rank and mixed date group tests. |

## codex-perf

| Source | Decision | Subject | Reason or destination |
| --- | --- | --- | --- |
| `5d4e40d7` | Pending | docs(perf): record synthetic board and renderer baselines | Earlier lane first |
| `9bb26779` | Pending | perf(desktop): defer closed plugin pages at startup | Earlier lane first |
| `038074b9` | Skipped | docs(perf): record isolated idle resource samples | Documentation or evidence only |
| `ad2c7382` | Skipped | docs(perf): record synthetic chat profiling limits | Documentation or evidence only |
| `8086869d` | Pending | perf(desktop): share identical bundled Shiki grammars | Earlier lane first |
| `92befa53` | Skipped | docs(perf): record repeated idle and fixture profiles | Documentation or evidence only |
| `f55c0425` | Skipped | docs(perf): record Electron profiling measurements | Documentation or evidence only |
| `21f63701` | Skipped | docs(perf): record normal-throttling idle sample | Documentation or evidence only |
| `4029b291` | Pending | perf(desktop): remove unused markdown code plugin | Earlier lane first |
| `8ffe7d8f` | Skipped | docs(perf): record final cold-start sample | Documentation or evidence only |
| `6aeedc6d` | Skipped | docs(perf): measure setup keyboard readiness | Documentation or evidence only |
| `1d3132a6` | Skipped | docs(perf): record five-run idle comparison | Documentation or evidence only |
| `b1c1ca93` | Pending | perf(desktop): pause spinners behind boot failure | Earlier lane first |
| `3b7744a7` | Pending | perf(desktop): pause covered composer spinner | Earlier lane first |
| `935cc5fd` | Pending | perf(desktop): skip proven-covered connecting paint | Earlier lane first |
| `d8879090` | Skipped | docs(perf): record per-thread idle audit | Documentation or evidence only |
| `99883753` | Skipped | docs(perf): record repeated idle measurements | Documentation or evidence only |
| `e9b41d62` | Skipped | docs(perf): record connected chat idle probe | Documentation or evidence only |
| `4a3f994c` | Skipped | docs(perf): compare connected chat heap snapshots | Documentation or evidence only |
| `c46ebdc1` | Skipped | docs(perf): measure populated chat idle memory | Documentation or evidence only |
| `ce3c87ca` | Skipped | docs(perf): trace connected idle memory after gc | Documentation or evidence only |
| `300afeab` | Skipped | docs(perf): compare idle memory probe frequency | Documentation or evidence only |
| `28a0fdd5` | Skipped | docs(perf): compare endpoint-only idle memory | Documentation or evidence only |
| `febcb6ca` | Skipped | docs(perf): finish idle memory attribution | Documentation or evidence only |
| `cb9fd2f7` | Skipped | docs(perf): mark lane ready for review | Report only |
| `a9fa34b8` | Skipped | docs(perf): record continuation review | Report only |
| `aa932f0e` | Pending | feat(smoke): add fail-closed gateway probe scaffold | Earlier lane first |
| `09e24c99` | Pending | fix(smoke): report malformed gateway configuration | Earlier lane first |
| `cbd22b24` | Pending | fix(smoke): preserve existing report directory permissions | Earlier lane first |
| `7c69d560` | Skipped | docs(smoke): record continuation review | Report only |
| `263b3a1f` | Skipped | docs(smoke): record auto-continuation review | Report only |
| `32e99ac4` | Skipped | docs(smoke): record second continuation review | Report only |
| `f13a1a6b` | Skipped | docs(smoke): record third continuation review | Report only |
| `9ec9ef31` | Skipped | docs(smoke): record fourth continuation review | Report only |
| `8f199bae` | Pending | feat(smoke): probe blocked cards and schedules | Earlier lane first |
| `cfb4a09f` | Pending | feat(smoke): check talk forward cursor | Earlier lane first |
| `de7927ae` | Pending | feat(smoke): check legacy websocket upgrade | Earlier lane first |
| `50a69606` | Pending | feat(smoke): probe scoped room status | Earlier lane first |
| `380053c0` | Pending | fix(smoke): verify room status identity scope | Earlier lane first |
| `eb5b5e03` | Skipped | docs(perf): record long-session and smoke handoff | Documentation or evidence only |
| `99078373` | Pending | feat(smoke): inspect original request fate | Earlier lane first |
| `e954a95e` | Pending | fix(smoke): distinguish legacy upgrade from journey | Earlier lane first |
| `418decb2` | Skipped | docs(smoke): record fate and restore boundaries | Documentation or evidence only |
| `7b8abf3e` | Skipped | docs(perf): record five database-backed chat measurements | Documentation or evidence only |
| `dd4d6ca7` | Skipped | docs(perf): update lane review status | Report only |
| `b0d33a2e` | Pending | perf(desktop): capture bulk card titles in one pass | Earlier lane first |
| `474910ca` | Pending | perf(desktop): build Workflow parent lists in one pass | Earlier lane first |
| `dd0464e1` | Pending | perf(desktop): defer Work prerequisite options until task creation | Earlier lane first |
| `df866969` | Pending | perf(desktop): build Running profile groups in one pass | Earlier lane first |
| `62d063ad` | Pending | perf(desktop): skip filtering unfiltered Work snapshots | Earlier lane first |
| `05fe6894` | Pending | perf(desktop): cache Work heartbeat candidates per snapshot | Earlier lane first |
| `b617677f` | Pending | perf(desktop): defer Work selection indexing until needed | Earlier lane first |
| `fc9e5fa2` | Pending | perf(desktop): bound Work delivery picker preparation | Earlier lane first |
| `33e35c23` | Pending | perf(desktop): reuse sorted Work review cards | Earlier lane first |
| `b1be0a92` | Pending | perf(desktop): avoid flattening the board before a card move | Earlier lane first |
| `af4f227b` | Pending | perf(desktop): share the Work run clock timer | Earlier lane first |
| `b25056f3` | Pending | perf(desktop): defer closed Work card menus | Earlier lane first |
| `dafd27d1` | Pending | perf(desktop): commit the transcript before its timeline | Earlier lane first |
| `3344f2af` | Pending | test(perf): validate saved-chat timing attribution | Earlier lane first |
| `63968861` | Pending | perf(desktop): paint cold chat before timeline ticks | Earlier lane first |
| `a96a8342` | Pending | test(perf): verify saved-chat receipts and separate Desktop timing | Earlier lane first |
| `1c7c8994` | Pending | perf(desktop): mount a smaller transcript on chat reopen | Earlier lane first |
| `68eb7585` | Pending | test(perf): separate warm chat refresh from first visibility | Earlier lane first |
| `cc0bd37a` | Pending | test(perf): run paired saved-chat clicks from the lane checkout | Earlier lane first |
| `00e2efb3` | Pending | test(perf): verify the latest saved reply after both backfills | Earlier lane first |
| `2eaeba5e` | Pending | perf(desktop): account for fenced code on the first chat frame | Earlier lane first |
| `cf6a6fa4` | Picked | perf(desktop): defer closed bot review bodies in the v037 integration candidate | B51 · Defer closed reviews while preserving toolset checks and approval guards. |
| `eaf851fa` | Picked | perf(desktop): defer offscreen layout in the v037 proposals candidate | B51 · Use native toggle and defer offscreen layout. The old normalizeDraft helper is absent from integration. |
| `5217f867` | Picked | perf(desktop): unmount closed reviews in the v037 inbox candidate | B52 · Merged into the current source and tests. |
| `45f81823` | Picked | perf(desktop): skip unchanged proposal renders on Team room updates | B53 · Merged into the current source and tests. |
| `d5908987` | Picked | perf(desktop): reuse identical proposal lists on refresh | B54 · Merged into the current source and tests. |
| `0f1ad12c` | Picked | perf(desktop): reuse unchanged rows during partial proposal refreshes | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `59ac381e` | Picked | perf(desktop): reuse unchanged bot proposals when rows move | B56 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `a6f1cdde` | Picked | perf(desktop): render each proposal name as one text node | B57 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `192ac95a` | Picked | perf(desktop): reuse proposal content while decision buttons change | B58 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `5d7d3111` | Picked | test(desktop): verify open proposal recovery after a missing draft | B58 · Adapted to Vitest. Clear the unreadable row and recover fresh instructions on refresh. |
| `e5d0db9c` | Picked | perf(desktop): skip model picker renders during bot goal edits | B59 · Preserved the picker ref, wrapping and disabled state. Added a Vitest check for unused model reads. |
| `2c1ac095` | Picked | perf(desktop): skip draft copies for unchanged bot proposals | B60 · Draft copies already absent. Adopted direct lookup construction and indexed comparisons with both toolset guards. |
| `70950dc9` | Skipped | perf(desktop): skip stale model list on Create with AI reopen | B61 · The existing close layout effect clears the catalog and failure flag on external and local dismissal. Selection is revalidated on reload. |
| `87cdbaa6` | Picked | perf(desktop): reuse builder options when switching models | B62 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `50def02b` | Picked | perf(desktop): skip proposal lookup writes for shifted rows | B63 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `1156853d` | Skipped | fix(desktop): clear stale proposal actions when the list route disappears | B64 · Existing load failure handling already clears stale actions. Added a regression for a lost decision followed by a missing route. |
| `70c682f5` | Picked | fix(desktop): keep settled proposals closed after refresh failure | B65 · Remove the premature refresh claim in both languages. Keep the existing stale action clearing on failed refresh. |
| `f4d5053c` | Skipped | fix(desktop): validate proposal acknowledgements before announcing success | B65 · The REST adapter already checks proposal identity, action and boolean change. Retain stricter state checks and test failed refresh. |
| `05503918` | Picked | fix(desktop): check the approved bot name against the reviewed draft | B65 · Use the reviewed name for a null result and keep rejecting mismatches. |
| `9cf5b6f6` | Picked | perf(desktop): reuse validated proposal choices within each inbox refresh | B66 · Apply the integrated patch and test field limits and cache lifetime. |
| `1ac83ef9` | Picked | perf(desktop): reuse unchanged proposals with unavailable tools | B67 · Apply the missing tools patch and check validation calls across refreshes. |
| `155f1bed` | Picked | fix(desktop): ignore stale inbox refreshes during proposal decisions | B68 · Invalidate older refreshes and test the pending decision through reconciliation. |
| `a5323c08` | Picked | fix(desktop): prevent repeat decisions on stale proposal lists | B69 · Test both decision actions against a stale follow-up list. |
| `51317bcd` | Picked | fix(desktop): require a fresh proposal click after profile or connection changes | B70 · Test both decision actions across profile and connection changes. |
| `70ddce4a` | Picked | fix(desktop): ignore proposal replies after a profile or connection switch | B71 · Test late success and failure with identical proposal IDs in different scopes. |
| `985489a1` | Picked | fix(desktop): discard proposal lists returned after a profile switch | B72 · Cover delayed lists and missing routes across scope changes and retry. |
| `749abe80` | Picked | fix(desktop): hide prior profile reviews during proposal refresh | B73 · Hide and disable prior reviews during refresh across profiles or connections. |
| `853305bc` | Picked | perf(desktop): lock proposal actions without rerendering every row | B74 · Lock proposal actions together and test effective disabled state. |
| `f46d6927` | Picked | perf(desktop): coalesce double clicks on proposal refresh | B75 · Collapse duplicate pending Refresh clicks within the same scope. |
| `c186c6d3` | Picked | perf(desktop): reuse proposal list while a decision is pending | B77 · Memoize the proposal list inside the disabled fieldset. |
| `91a337ba` | Picked | fix(desktop): retain confirmed proposal IDs through conflicting refreshes | B77 · Added regressions for both approval and rejection followed by a stale list. |
| `4136f3e2` | Picked | fix(desktop): keep confirmed proposals closed after a settled list | B78 · Retain receipts across settled rows and test stale approval and rejection replays. |
| `1b1f7d6f` | Picked | perf(desktop): reuse hidden proposal rows during profile refresh | B79 · Reuse proposal elements while a profile refresh hides the list. |
| `65cfc457` | Picked | perf(desktop): reuse proposal rows across null and omitted toolsets | B81 · Reuse unavailable proposal rows across omitted and null toolsets. |
| `01d03c41` | Picked | perf(desktop): skip identity checks on superseded proposal replies | B82 · Skip superseded proposal replies before scanning identifiers. |
| `b88429ac` | Picked | perf(desktop): reuse proposal rows across absent text encodings | B83 · Reuse absent proposal text while retaining real edits. |
| `14126018` | Picked | perf(desktop): avoid per-proposal sets during inbox identity checks | B84 · Count both proposal aliases without per-row sets and test settled collisions. |
| `f7a02e82` | Picked | fix(desktop): retain proposal receipts when returning to a profile | B85 · Keep proposal receipts per scope and test profile and connection returns. |
| `7c7938d5` | Picked | fix(desktop): retain late proposal confirmations in the original profile | B86 · Retain late confirmations only in the original scope and test stale lists after return. |
| `c54c4439` | Picked | perf(desktop): skip identity scans for replies from a previous profile | B88 · Skip identity reads on discarded proposal lists and check refresh after switching. |
| `04a2dea0` | Picked | fix(desktop): keep Refresh available after the last proposal decision | B89 · Apply the smoke patch and test Refresh focus after the last decision. |
| `013ed8ff` | Picked | fix(desktop): keep proposal focus near the confirmed decision | B90 · Apply next-focus.patch and test approving a middle row. |
| `f90bb551` | Picked | fix(desktop): prevent Enter from approving a proposal across profiles | B91 · Apply scope-focus.patch with profile and connection regressions. |
| `14c1ce27` | Picked | fix(desktop): keep Enter off other proposals after a lost decision reply | B92 · Apply lost-focus.patch and test a missing reply with another approval available. |
| `ffa5b1ca` | Picked | fix(desktop): keep proposal focus nearby when the next draft disappears | B93 · Apply neighbor-focus.patch and test concurrent removal during refresh. |
| `cf71397b` | Picked | fix(desktop): preserve proposal position when both neighbors disappear | B94 · Apply range-focus.patch and cover the loss of both adjacent proposals. |
| `46a46f66` | Picked | fix(desktop): prevent held Enter from approving the next proposal | B95 · Block repeated Enter after focus advances, including concurrent removals. |
| `13ae9a4d` | Picked | fix(desktop): prevent double-clicks from deciding the next proposal | B96 · Ignore repeated clicks on replacement buttons and test fresh clicks for both decisions. |
| `f1e46b42` | Picked | perf(desktop): reduce retained heap for proposal reviews | B98 · Share disclosure state with proposal content and reset it when tools disappear. Keep the action buttons mounted. |
| `d8f81f14` | Picked | perf(desktop): avoid disclosure state for unavailable proposal reviews | B99 · Mount review state only when tools are available. |
| `05470197` | Picked | perf(desktop): retain less JSX after proposal reviews close | B100 · Move expanded review content into a separate component. |
| `02d3cbb2` | Picked | fix(desktop): suppress repeated proposal refreshes while Enter is held | B101 · Guard proposal Refresh and test held and fresh Enter. |
| `cfee4cac` | Picked | perf(desktop): skip duplicate proposal refresh after a fast reply | B102 · Skip duplicate successful refreshes and test immediate retries. |
| `596fb914` | Picked | perf(desktop): keep proposal reviews open while Enter is held | B103 · Guard review summaries and test fresh and repeated keys. |
| `2f8c0678` | Picked | perf(desktop): isolate proposal disclosure updates and reuse unchanged list items | B104 · Isolate review state and reuse unchanged proposal elements. Test tool loss and recovery. |
| `106a6888` | Picked | perf(desktop): skip proposal review updates across profile switches | B105 · Check for transient instruction writes on a profile change with reused IDs. |
| `da8d4448` | Picked | perf(desktop): skip closed proposal renders on profile changes | B106 · Subscribe only open reviews to profile changes. Test reopening after a switch. |
| `9347ffc5` | Picked | perf(desktop): reuse the selected builder while editing prompts | B107 · Check for repeated lookups after switching builders. |
| `f625f32a` | Picked | fix(desktop): prevent double-click retries in Create with AI | B108 · Port the smoke fixture patch and test both actions after a fast failure. |
| `477f35a1` | Picked | fix(desktop): deduplicate builder option retries and restore focus after fast failures | B109 · Port the option retry guard and test fast failures, duplicate clicks and keyboard retry. |
| `d474560c` | Picked | perf(desktop): share pending builder lookups until the request timeout | B110 · Share pending lookups until timeout and test expiry after a slow response. |
| `1bf978fb` | Picked | perf(desktop): reuse validated builder choices on cached reopen | B111 · Reuse validated choices per request and check cache invalidation. |
| `6e597c7f` | Picked | perf(desktop): reuse provider validation across grouped builder models | B112 · Reuse grouped provider validation and check individual model validation. |
| `54b92c07` | Picked | perf(desktop): measure the builder caret once per resize delivery | B113 · Share resize delivery and verify one caret measurement on combined shrink. |
| `8287f8a6` | Picked | fix(desktop): keep the builder caret visible when text wraps on resize | B114 · Track focused editor width and verify width-only and combined shrink. |
| `5202dbd2` | Picked | fix(desktop): preserve builder scroll when the dialog grows taller | B115 · Preserve manual scroll on dialog growth. |
| `1214da20` | Picked | fix(desktop): preserve manual prompt scroll when the builder widens | B116 · Keep manual prompt scroll on widening. |
| `0e18fb48` | Picked | fix(desktop): keep the active selection visible when the builder editor widens | B118 · Keep the selection visible as the editor widens. |
| `58580870` | Picked | perf(desktop): reuse validated builder keys when switching models | B119 · Reuse validated keys and preserve unavailable model vetoes. |
| `c47eac01` | Picked | fix(desktop): restore wrapped model focus after reopening a draft preview | B120 · Observe the replacement model summary after reopening. |
| `225cc322` | Picked | fix(desktop): keep pending builder options valid on Back from a reopened preview | B121 · Retain pending model options on Back. |
| `c221eada` | Picked | fix(desktop): keep held Enter on Back from editing the builder goal | B123 · Prevent held Enter from entering the goal after Back. |
| `f2bb57c6` | Picked | fix(desktop): keep held Enter out of the goal after an expired create retry | B124 · Protect goal input after a keyboard retry expires. |
| `b157ffbb` | Picked | fix(desktop): preserve reading position when only the builder dialog widens | B125 · Preserve manual scrolling when only the dialog widens. |
| `1a37b0ed` | Picked | fix(desktop): preserve the builder goal when Shift is released before Enter | B126 · Keep repeated activation out of the goal after Shift release. |
| `4ad5e84f` | Picked | perf(desktop): skip redundant focus renders in AI draft reviews | B127 · Avoid focus state changes when the model explanation keeps the group tabbable. |
| `9c6e8a36` | Picked | perf(desktop): avoid dialog renders when tabbing past wrapped AI models | B128 · Retain the plain model tab stop through reflow. |
| `eb56fd9e` | Picked | perf(desktop): skip unchanged fields while editing AI bot drafts | B129 · Memoize unchanged draft controls and retain validation and disabled states. |
| `782e43c9` | Picked | perf(desktop): isolate Create with AI prompt edits | B130 · Subscribe prompt editors independently and reset on close or scope change. |
| `a4a158e1` | Picked | perf(desktop): defer Create with AI until first open | B131 · Defer the form until first open and test closed roster updates. |
| `383e2277` | Picked | perf(desktop): skip roster-driven AI builder renders after dismissal | B132 · Skip dismissed builder renders and test reopening. |
| `b03e90d8` | Picked | perf(desktop): skip roster-only renders in the open AI builder | B133 · Skip visible builder renders on roster changes. Preserve the callback at submission. |

## codex-desktop-features

| Source | Decision | Subject | Reason or destination |
| --- | --- | --- | --- |
| `ef0c4324` | Picked | feat(desktop): find Files pages by exact collection and item pair | B18 `9fd56ce5` · Find loaded pages by the exact collection and page pair while retaining type filters. |
| `c61f6d90` | Picked | feat(desktop): search Files with a copied bot page reference | B18 `a4bd6cfd` · Accept a complete copied reference and explain the search in English and Thai. Keep driver styling. |
| `f233c8cf` | Picked | fix(desktop): verify the selected Files item before opening a preview | B18 `7eef5c78` · Verify the selected collection, item, kind and active state before opening a preview. |
| `b905a73b` | Picked | fix(desktop): keep incomplete or older Files pages out of the editor | B18 `5a6180b8` · Require page text, title and a current revision. Preserve the driver editor label in tests. |
| `b39a1041` | Picked | fix(desktop): retire Files preview errors when the search changes | B18 `3ee83859` · Clear obsolete preview errors when search or filter changes. Keep catalog and write errors. |
| `f48a1a2c` | Picked | fix(desktop): check Files upload receipts before counting additions | B18 `e32770e3` · Confirm filename, type, collection, revision and active state before reporting an upload. |
| `ec20d2a6` | Picked | fix(desktop): stop a Files batch on a repeated upload receipt | B18 `b2f02993` · Stop at a repeated receipt while accepting distinct uploads with matching filenames. |
| `3a46b013` | Picked | fix(desktop): keep Files drafts open on mismatched page saves | B18 `eb693882` · Preserve the draft when a page save returns inconsistent details. |
| `4dde2b59` | Picked | fix(desktop): flag newer Files pages on a creation retry | B18 `2727af9a` · Warn about a newer revision on a creation retry and retain edits. Use the driver field label. |
| `bc98c33c` | Picked | fix(desktop): keep skipped prerequisites in the active Workflow graph | B19 `51d863cd` · Reserve space for active work and its skipped prerequisites before loading completed history. |
| `cc4683cc` | Picked | fix(desktop): identify skipped parents and explain confirmed Workflow holds | B19 `3af33c6b` · Label skipped prerequisites and expose the hold only when the board confirms it. |
| `f20c1edb` | Picked | fix(desktop): reveal the focused Workflow dependency after arrow navigation | B19 `06f080b8` · Scroll to the focused dependency on arrow navigation without selecting it. |
| `ca3b21e2` | Picked | fix(desktop): reject mismatched Workflow inspector details | B19 `274a5637` · Withhold details for another card or board and prompt a refresh. |
| `9e31a1a6` | Picked | fix(desktop): recover direct Workflow parents when links are truncated | B19 `e6d56642` · Use confirmed direct parents from the inspector when the graph omits edges. |
| `0125a582` | Picked | fix(desktop): recover downstream cards omitted from Workflow | B19 `761a9a60` · Recover direct dependents without counting indirect paths twice or inventing edges. |
| `f780cb47` | Picked | fix(desktop): distinguish repeated Workflow titles before opening cards | B19 `c8167f92` · Distinguish repeated titles across the graph, ranking, edge list and inspector. |
| `96400bf4` | Picked | fix(desktop): keep Workflow keyboard focus visible as the graph shrinks | B19 `29d84d7f` · Keep the focused node visible when opening or resizing the inspector. |
| `580a129c` | Picked | fix(desktop): keep keyboard focus in Workflow across board refreshes | B19 `c2b34877` · Follow moved nodes and restore focus after removal without selecting a replacement. |
| `fb7b1a11` | Picked | fix(desktop): keep board visit markers and focus stable during paging | B20 `6ef7edf2` · Keep focused paging actions visible and explain retries in English and Thai. Retain the driver head checks, grouped updates and reset handling. |
| `61c5af21` | Skipped | fix(desktop): keep exact weekly activity totals in English and Thai | B20 `acbc03eb` · Dropped direct pick after three locale regressions. Replacement preserves exact totals with Japanese, Simplified and Traditional Chinese units as well as English and Thai. |
| `78677808` | Picked | fix(desktop): keep weekly activity readable and Retry keyboard accessible | B20 `7f7e98c3` · Expose the weekly error to the Retry control and improve focus, wrapping and contrast. Preserve the per-bot report. |
| `4636ac9c` | Picked | perf(desktop): prepare local chat search once per query | B21 `57b9bb90` · Prepare the query once and reuse source alias matches only for that search. The driver normalized the query per chat. |
| `dda923eb` | Picked | perf(desktop): limit History owner lookups to search candidates | B21 `5f4a59d0` · Build owner keys only for ranked IDs and local matches. Keep full owner keys and the existing Untitled session fallback in the driver test. |
| `2b107473` | Picked | fix(desktop): translate Thai History search and owner announcements | B35 `de44c86b` · Revisit B21. Start the Thai Desktop catalog for profiles with Thai enabled. Include History search, empty results and profile labels. |
| `3352fc7d` | Picked | feat(desktop): announce filtered board counts across current work and history | B22 `b5304129` · Announce complete filtered counts including results beyond the first page. Use driver chips including status. Defer the shared Clear filters translation and pack test until the Thai Desktop pack exists. |
| `bcb54c6b` | Picked | fix(desktop): keep board filters readable and keyboard focus visible | B22 `941fd6c5` · Wrap long filter choices, show keyboard focus and supply Thai filter labels. Include the long tenant fixture. |
| `c5f0f4f1` | Picked | perf(desktop): capture bulk card titles in a single board pass | B22 `4d976760` · Capture the first matching title for each selected ID in a single pass. Results still follow submission order. |
| `5ec2b805` | Picked | fix(desktop): keep bulk card actions reachable at high zoom | B22 `92376d50` · Wrap bulk controls below lanes and name the actions in Thai. Cover the controls at double zoom. |
| `3a7aa997` | Pending | feat(desktop): distinguish same-title cards in board visit history | Awaiting source comparison |
| `a7c7ff79` | Pending | fix(desktop): keep board visit labels and keyboard focus readable | Awaiting source comparison |
| `0089e341` | Pending | fix(desktop): make bulk results readable by keyboard and screen reader | Awaiting source comparison |
| `f44baff2` | Pending | perf(desktop): reuse board visit rows when toggling history | Awaiting source comparison |
| `d6e53a0a` | Pending | feat(desktop): announce errors and repeated blocks in Track work | Awaiting source comparison |
| `525f0f08` | Pending | fix(desktop): localize Thai work statuses and blocked card explanations | Awaiting source comparison |
| `cecfaef6` | Pending | perf(desktop): reuse Track work title counts when selecting and paging | Awaiting source comparison |
| `60078d1a` | Pending | feat(desktop): distinguish same-second review comments by event order | Awaiting source comparison |
| `841a5021` | Pending | fix(desktop): use Thai names for card actions and bot history | Awaiting source comparison |
| `4632b819` | Pending | fix(desktop): show keyboard focus on Open card in Track work | Awaiting source comparison |
| `db9c6863` | Pending | test(desktop): wait for Work filter focus after closing Pocket links | Awaiting source comparison |
| `acfe1498` | Pending | perf(desktop): reuse unchanged Track work rows on selection and paging | Awaiting source comparison |
| `2ff5763c` | Pending | fix(desktop): distinguish repeated child actions in Team results | Awaiting source comparison |
| `05e40443` | Pending | fix(desktop): keep keyboard focus in Team results after refresh | Awaiting source comparison |
| `72b33471` | Pending | fix(desktop): show keyboard focus on Team results and retained details | Awaiting source comparison |
| `c2a26db6` | Pending | fix(desktop): stop Team previews at the first nonblank line | Awaiting source comparison |
| `971ae8e7` | Pending | perf(desktop): reuse visible Team results when showing more | Awaiting source comparison |
| `7cda8855` | Pending | fix(desktop): scale Team result text with the app font | Awaiting source comparison |
| `569b8845` | Pending | fix(desktop): clear stale Work title searches after navigating away | Awaiting source comparison |
| `03e150e7` | Pending | fix(desktop): continue a Work title search after cycling by initial | Awaiting source comparison |
| `14ef28ae` | Pending | perf(desktop): reuse normalized titles for Work keyboard searches | Awaiting source comparison |
| `e4389cb9` | Pending | fix(desktop): distinguish prerequisites with matching short card IDs | Awaiting source comparison |
| `388c096e` | Pending | fix(desktop): keep keyboard focus when Work prerequisites refresh | Awaiting source comparison |
| `ec226dcf` | Pending | fix(desktop): improve contrast for Work prerequisite identifiers | Awaiting source comparison |
| `26c3618f` | Pending | fix(desktop): translate Workflow path controls and cycle warning into Thai | Awaiting source comparison |
| `3fbc68ce` | Pending | perf(desktop): trace Workflow dependencies without rescanning links per card | Awaiting source comparison |
| `97b724fd` | Pending | fix(desktop): keep keyboard focus when Workflow loses the selected card | Awaiting source comparison |
| `91418fc0` | Pending | fix(desktop): follow a prerequisite back to its Workflow card when ranking changes | Awaiting source comparison |
| `7e53022b` | Pending | fix(desktop): keep focused Workflow cards readable outside the selected path | Awaiting source comparison |
| `10fb3202` | Pending | fix(desktop): distinguish Workflow keyboard focus from card selection | Awaiting source comparison |
| `9d5d5f8d` | Pending | perf(desktop): skip Workflow history indexing on finished boards | Awaiting source comparison |
| `344c881d` | Pending | perf(desktop): avoid indexing unrelated Workflow links | Awaiting source comparison |
| `ea3fb5b8` | Picked | fix(desktop): preserve the full scroll range beside a History preview | B23 `60d93b9d` · Preserve the measured scroll range next to a preview. Include the missing preview height rule and import the driver sandbox. |
| `a4f8cbc9` | Picked | perf(desktop): size long History lists to the available pane | B23 `0ec02a36` · Limit rendering to the visible pane. Verify real row buttons and preserve driver focus fallback to the list. |
| `04bd8ecb` | Picked | test(desktop): wait for profile menu focus to return before teardown | B122 · Assert Escape restores focus to the profile trigger. |
| `eda228fd` | Picked | fix(desktop): show the first match when refining History search | B23 `318f1bc3` · Refining a search on the bounded list hid the first match. Reset only for a changed query. |
| `7d926846` | Skipped | fix(desktop): return to the newest chat when switching History filters | B23 · The driver has no Latest filter or latestOnly state. Revisit when that control is integrated. |
| `820273c7` | Picked | fix(desktop): reach the oldest chat in one jump with enlarged text | B23 `fd569b57` · A jump to the oldest chat stopped short with doubled text. Account for the text scale when estimating unmeasured rows. |
| `bfe815bd` | Picked | test(desktop): isolate Project Dialog state and finish focus restoration | B122 · Reset dialog state and allow queued focus restoration before teardown. |
| `65b4aa18` | Picked | fix(desktop): preserve manual History order while chats are hidden | B26 `822ffdea` · Keep manual positions when a status filter or the archive hides chats, or a read is pending, failed or truncated. Verify cleanup on a complete read. |
| `66a82c0d` | Picked | fix(desktop): keep hidden chat positions when reordering Latest | B26 `141638f4` · Merge reordered rows into the saved positions. The driver lacks Latest, so test the same keyboard operation with the Unread filter. |
| `9fe87567` | Picked | fix(desktop): translate History group labels and chat ages in Thai | B35 `eba7cacc` · Revisit B25. Translate date groups, status groups and chat ages using the same catalog. |
| `35e33275` | Picked | fix(desktop): make History group headings readable against the chat surface | B25 `ee8d509a` · Use primary text for group headings. Measure the composited colors in the existing Electron History test with a date gap between chats. |
| `dafddb25` | Picked | fix(desktop): keep History usable with deeply nested chat forks | B24 `970cca08` · Avoid a stack overflow during sorting and display of deeply nested forks. Verify both order modes with 5,000 chats. |
| `ac0c81c3` | Picked | perf(desktop): reuse History row measurements while scrolling | B23 `274e8364` · Reuse measurement keys until the list changes. Add a real scroll event before the selection and reorder checks. |
| `c7cef2cf` | Picked | perf(desktop): skip fork indexes for independent History chats | B24 `7fd73dac` · Bypass fork indexes for independent chats and only build alias maps for collapsed lineages. Check recency ties, duplicates and profile scope. |
| `68fa1c95` | Picked | perf(desktop): reuse History row keys when chat heights change | B25 `9b166dad` · Share row keys across measurements and selection. Retain the driver scroll simulation and check card mode and replacement lists. |
| `f25544ba` | Picked | perf(desktop): skip repeated drag lookups while scrolling History | B26 `dda6e3e9` · Keep the row mounted across scroll frames without repeating drag lookups. Verify fresh selection and callback dispatch. |
| `610a2688` | Picked | perf(desktop): reuse local calendar boundaries when opening History | B27 `cb285215` · Compute local date boundaries once per History grouping pass. Keep driver formatters and test changing week starts and the local morning rollover. |
| `bda79b99` | Picked | perf(desktop): skip owner keys for ineligible History pins | B28 `8974943c` · Skip owner keys for unpinned, archived and pending rows before deduplication. Preserve local ordering and per-profile server pins. |
| `611da6b3` | Picked | test(desktop): finish profile menu focus restoration before jsdom teardown | B30 `9624161c` · Let the fleet menu dispatch its scheduled focus event before teardown. The earlier driver wait covers a different test file. Nine late dispatches reproduced with a temporary check. |
| `feb156d4` | Picked | perf(desktop): skip owner grouping for distinct History roots | B30 `b7fc30bd` · Skip compression groups for distinct lineage roots. Retain owner matching for collisions and preserve driver branch traversal, manual ordering and duplicate row checks. |
| `797b7a24` | Picked | perf(desktop): collect History drag IDs only when needed | B31 `f15aedd2` · Skip drag IDs for read-only lists. Gather visible roots once and restore hidden positions on drop. The driver prepared both lists on every open. |
| `467f70b3` | Picked | perf(desktop): reuse the local date group for adjacent History chats | B32 `082417b6` · Reuse a local calendar group for consecutive chats from one day. The driver recalculated midnight for every chat. |
| `9b8a6a0b` | Picked | fix(desktop): keep History usable when chat dates are invalid | B33 `292f5fcd` · Invalid dates blanked History. Validate row ages, dividers and sort keys together, and fall back to the chat start time. |
| `481971ac` | Picked | test(desktop): finish session menu focus restoration before teardown | B34 `e583c219` · Finish pending session menu focus restoration in its original document before test teardown. |
| `2ef68b59` | Picked | fix(desktop): keep current chats visible when compression dates are invalid | B34 `60841807` · Prefer the current conversation over stale compressed segments with unusable dates. Keep the driver’s ownership and branch traversal rules. |
| `bf56c6eb` | Picked | perf(desktop): skip hidden chat details while scrolling History | B35 `8f635f08` · Avoid formatting invisible counts and previews while scrolling. Preserve separate card content and density changes. |
| `930dcaee` | Picked | fix(desktop): localize History chat counts and keyboard reorder labels | B35 `13d56d5f` · Translate counts and the keyboard reorder handle. Include the required reorder string from 646cb1c8. Other project actions remain pending. |
| `abc59df1` | Picked | fix(desktop): improve contrast for History counts and previews | B35 `717f6cd1` · Raise count and preview contrast in detailed rows. Reuse the driver caption test and retain the existing scroll and reorder coverage. |
| `7d250d3f` | Picked | perf(desktop): reuse ordered timestamps when opening History | B36 `77501fc7` · Read root timestamps once and skip sorting an already ordered list. Preserve the original row order for branches, undated chats and manual sorting. |
| `dc8a3d96` | Picked | perf(desktop): retain History date groups across chat activity changes | B36 `45377ecf` · Keep date rows when a chat starts or stops working. Preserve live row indicators and regroup immediately when the user switches to status. |
| `16be5adf` | Picked | fix(desktop): keep measured History row heights on first open | B37 `94649638` · Keep the first measured row heights and ignore inline spacing changes in card view. Preserve the driver’s timer cleanup and remeasure on text scale or layout changes. |
| `f353c8d3` | Picked | test(desktop): finish profile dialog focus restoration before teardown | B38 `8008701b` · Let the profile dialog restore focus before disposing of the test document. The driver teardown previously returned in the same turn. |
| `bfdb8b39` | Picked | perf(desktop): reuse chat identities when opening History with forks | B38 `6fdbb417` · Reuse the connection, profile and chat identity while walking branches. Keep the driver’s root ordering and iterative descendant activity calculation. |
| `93c5b01a` | Picked | perf(desktop): skip redundant sorting and copying in History date groups | B40 `de4e8d0a` · Skip sorting dated parents already in order across branches and unknown dates. Defer copying until a closed group hides a chat. |
| `cc2f1fc7` | Picked | perf(desktop): skip redundant sorting of ordered History trees | B40 `a161df09` · Skip single-child and ordered family sorts. Keep the driver traversal so conflicting parents resolve in displayed order. Pinned and search order already skip root activity reads. |
| `b8319e71` | Picked | perf(desktop): reuse newest-first History and messaging lists | B41 `796e7ea3` · Reuse already ordered History and messaging lists. Keep the driver filters and fall back to a stable copy when newer activity arrives out of sequence. |
| `5bc75ac8` | Picked | perf(desktop): skip unrelated owner lookups in forked History lists | B42 `5bfc36fd` · Skip unrelated owner lookups for unique chat ids. Check both owner fields for matching parents and keep the driver’s conflict resolution and iterative traversal. |
| `d2169b52` | Picked | perf(desktop): defer History pin indexing until the first lookup | B43 `11f91bed` · Index History and command palette chats on first lookup. Preserve direct id precedence, compression aliases and the order of server pins. |
| `13e1a97f` | Picked | perf(desktop): reuse chat IDs when restoring manual History order | B44 `183f5c53` · Read live and saved IDs once each. Clear an obsolete manual chat order while retaining the live workspace order. |
| `847f3d54` | Picked | perf(desktop): skip ordered History groups and move forks by range | B45 `db198c65` · Only sort groups that need it. Copy each chat and its branches by range to avoid overflowing the call stack. |
| `21a60439` | Picked | perf(desktop): avoid indexing unrelated owners for compressed History chats | B46 `52742d55` · Check owners at branch links when IDs and compression roots are unique. Keep full owner keys for collisions and reuse ordered flat lists. |
| `60583923` | Picked | perf(desktop): share compressed chat IDs during status lookup | B48 `28fdffe7` · Share chat IDs while indexing a compressed conversation. Merge overlapping chains on lookup in their original order. |
| `f7b87d22` | Picked | fix(desktop): localize History status labels and tooltips in Thai | B49 `bd833eb5` · Translate History status tooltips and accessible names with the Thai language pack. |
| `d8639e8f` | Picked | fix(desktop): localize History handoff and continuation tooltips in Thai | B50 `223f642f` · Translate chat origins, the Sessions heading and the session actions label. |
| `182edf6c` | Picked | fix(desktop): recover AI builder choices and retain keyboard focus through retries | B51 · Apply the builder recovery patch and its four tests. |
| `de2cd18a` | Picked | fix(desktop): isolate AI builder replies and restore New menu focus | B52 · Merged into the current source and tests. |
| `8de9fc5b` | Picked | fix(desktop): guide interrupted bot creation back to the original profile | B53 · Merged into the current source and tests. |
| `1c5e60cb` | Picked | fix(desktop): preserve the original bot request after a lost reply | B54 · Merged into the current source and tests. |
| `ec07bdd5` | Picked | fix(desktop): recover AI bot creation after dismissal and reopen | B55 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `cc49006e` | Picked | fix(desktop): recover interrupted AI drafts without carrying goals across profiles | B56 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `1c95a644` | Picked | fix(desktop): keep AI draft inputs stable and wrap long model names | B56 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `fdf1eaa3` | Picked | fix(desktop): wrap AI preview metadata and cover keyboard retry after offline failure | B57 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `ba9522be` | Picked | fix(desktop): link AI bot name errors to the focused preview field | B58 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `f145b297` | Picked | fix(desktop): keep AI bot retry buttons visible and linked to errors | B59 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `4ad95a38` | Picked | fix(desktop): preserve Close focus on delayed AI bot creation errors | B60 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `37c99eed` | Picked | fix(desktop): keep Close focused when an AI draft arrives late | B61 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `04dad526` | Picked | fix(desktop): reveal AI bot retry actions after Tab to Close | B62 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `c22386f2` | Picked | fix(desktop): describe AI model refresh and retry with their status | B63 · Integrated with current behavior, retaining existing equivalents and adding regression coverage. |
| `c0b32eeb` | Picked | fix(desktop): expose AI model loading status and keyboard focus | B64 · Connect the focused model group to its loading status. |
| `c12fe6e7` | Picked | fix(desktop): show keyboard focus through AI model reconnect | B65 · Show focus during model recovery. |
| `460e4206` | Picked | fix(desktop): keep AI preview focus visible after a name conflict | B65 · Show focus on editable preview fields. |
| `1a427f11` | Picked | fix(desktop): keep AI footer actions visible during keyboard navigation | B65 · Keep footer focus visible and scroll Draft into view if still focused. |
| `3b48f933` | Picked | fix(desktop): keep AI goal and details visible after Back | B66 · Apply the goal focus patch to the merged dialog. |
| `3157b561` | Picked | fix(desktop): reveal AI preview instructions on keyboard return | B67 · Apply the multiline focus patch to the merged preview. |
| `1ea539b0` | Picked | fix(desktop): link AI preview validation to affected fields | B68 · Associate validation messages with the affected preview fields. |
| `9e528bdf` | Picked | fix(desktop): make clipped AI preview warnings keyboard reachable | B69 · Make preview validation warnings focusable. |
| `15ccc3ab` | Picked | fix(desktop): make AI model and effort explanations keyboard accessible | B70 · Include model explanations and effort limits in keyboard review. |
| `836ab3bf` | Picked | fix(desktop): let keyboard users review wrapped AI model names | B71 · Test focus eligibility as the model summary wraps and unwraps. |
| `4d441adb` | Picked | fix(desktop): retain AI preview focus when the model line shrinks | B72 · Keep the model summary focusable through reflow until blur. |
| `559184a4` | Picked | fix(desktop): keep focused AI builder actions visible on resize | B73 · Reveal the focused footer action after resizing. |
| `34b1ecef` | Picked | fix(desktop): keep AI builder fields visible when the dialog shrinks | B74 · Keep the focused AI builder field visible during dialog resize. |
| `146ea5f5` | Picked | fix(desktop): keep the last line visible in resized AI builder editors | B75 · Keep the end caret visible in resized AI builder editors. |
| `c553572f` | Picked | fix(desktop): keep the AI builder caret visible when text reflows | B76 · Preserve the middle caret after editor reflow. |
| `08ed7a45` | Picked | fix(desktop): keep the AI builder caret visible during handle drags | B77 · Observe individual editor handle resizes. |
| `89c2d5ce` | Picked | fix(desktop): keep the active AI builder selection endpoint visible on resize | B78 · Follow the active selection endpoint when the editor resizes. |
| `c1e3b443` | Picked | fix(desktop): isolate AI builder inputs across reconnects | B79 · Reset AI builder fields on retry across connection or profile changes. |
| `1a117df1` | Picked | fix(desktop): clear stale AI draft alerts when model choices change | B80 · Clear obsolete draft alerts when the model catalog changes. |
| `4e621c4d` | Picked | fix(desktop): offer retry when a superseded AI builder fails mid-draft | B81 · Offer manual retry after the selected builder becomes unavailable during a catalog refresh. |
| `3c4c59d9` | Picked | fix(desktop): recover superseded AI drafts before preview and on Back | B82 · Recheck builder choices before preview and when returning to the form. |
| `09064fa3` | Picked | fix(desktop): retire stale builder choices when confirmation expires | B83 · Retire stale options when a confirmation expires. |
| `52ba4cf9` | Picked | fix(desktop): retire outdated models on Back after a lost create reply | B84 · Refresh outdated choices on Back and preserve the uncertain creation warning. |
| `94555a05` | Picked | fix(desktop): keep lost creation warnings reachable when Draft is disabled | B85 · Keep the creation warning reachable when Draft is disabled. |
| `7e6a41b2` | Picked | fix(desktop): preserve creation warning focus when Retry enables Draft | B86 · Retain warning focus when Retry enables Draft. |
| `6813d3fc` | Picked | fix(desktop): keep the focused creation warning visible on resize | B88 · Reveal the focused warning after a dialog resize. |
| `f5e61a12` | Picked | fix(desktop): keep AI builder recovery controls in view on resize | B89 · Keep focused builder controls visible across a resize. |
| `6b1f7403` | Picked | fix(desktop): keep the focused AI builder option visible after font reflow | B90 · Apply the builder option reflow patch and dismissal regression. |
| `e4ac8d45` | Picked | fix(desktop): settle AI model focus before a rapid Retry | B91 · Apply settle-builder-retry.patch and check focus at the first picker render. |
| `0d8fc112` | Picked | fix(desktop): keep AI bot prompts visible after a delayed model error | B92 · Keep the active prompt visible after a delayed model error. |
| `d1b0e562` | Picked | fix(desktop): keep the focused creation warning visible after model retry | B94 · Apply settle-warning-focus.patch after the delayed model error fix. |
| `f1c0a9b7` | Picked | fix(desktop): keep AI prompts visible when a recovered model label wraps | B95 · Follow the focused editor as the recovered model wraps. |
| `a3f6d419` | Picked | fix(desktop): keep the AI model picker visible after typeahead | B96 · Follow picker focus when typeahead wraps the label. |
| `3e4a2f3f` | Picked | fix(desktop): show the provider first on oversized AI model options | B97 · Keep the provider visible on oversized keyboard-focused options. |
| `84b8f070` | Picked | fix(desktop): focus Retry when the AI model popup closes with stale choices | B98 · Move focus to Retry when stale model choices close. |
| `97914a99` | Picked | fix(desktop): require a fresh Enter before retrying AI model selection | B99 · Block repeated Enter in the model group without changing prompt editing. |
| `e5518310` | Picked | fix(desktop): prevent held Enter from retrying AI drafts and confirmations | B100 · Require a fresh Enter after a failed draft or confirmation. |
| `469a9251` | Picked | fix(desktop): keep held Enter from reopening New after AI creation | B101 · Ignore repeated Enter when focus returns to New. |
| `75e43f14` | Picked | fix(desktop): localize reasoning effort in AI bot draft review | B102 · Localize reasoning levels in AI draft review. |
| `4297d379` | Picked | fix(desktop): keep the end of AI bot review visible on reverse Tab | B103 · Reveal the end of the AI explanation when returning from Back. |
| `2b702870` | Picked | fix(desktop): keep delayed AI bot errors visible on resize with Close focused | B104 · Reveal delayed errors on resize while Close retains focus. |
| `76c8c01d` | Picked | fix(desktop): keep delayed AI model feedback and retry visible with Close focused | B105 · Reveal late model feedback and retry with Close focused. |
| `e37fa776` | Picked | fix(desktop): wrap Shift+Tab to Close while AI bot models reload | B105 · Wrap Shift+Tab to Close while model loading is pending. |
| `08b6f9dd` | Picked | fix(desktop): reveal the recovered AI model picker while Close has focus | B106 · Reveal the recovered model picker while Close retains focus. |
| `8f8408f2` | Picked | fix(desktop): keep recovered AI model names visible in short dialogs | B107 · Keep the recovered picker visible in short dialogs. |
| `6d20a355` | Picked | fix(desktop): reveal AI model feedback and focused retry in short dialogs | B109 · Reveal oversized model feedback and the focused retry action. |
| `44743bec` | Picked | fix(desktop): keep the open AI model list on screen as text grows | B110 · Keep the open model list anchored during text reflow. |
| `d6bb0fd4` | Picked | fix(desktop): reveal the AI model picker after selection or dismissal | B111 · Reveal the builder picker on selection and dismissal. |
| `e12b1f91` | Picked | fix(desktop): reveal the selected AI provider after closed typeahead | B112 · Keep the provider visible after closed typeahead. |
| `1280b23d` | Picked | fix(desktop): reveal the AI provider when tabbing back from Goal | B113 · Reveal the provider on keyboard return from Goal. |
| `ce2be4b6` | Picked | fix(desktop): keep the reopened AI model list readable in short windows | B114 · Reserve space for a reopened model list in short windows. |
| `ca8f27ba` | Picked | fix(desktop): expose required model and goal in AI bot drafting | B115 · Expose required draft inputs. |
| `197431e7` | Picked | fix(desktop): name the open AI builder model list for screen readers | B116 · Name the model list after retry. |
| `671c18f6` | Picked | fix(desktop): reject stale AI model selections from closed picker typeahead | B117 · Reject closed picker selections after reconnect. |
| `dfcbbac7` | Picked | fix(desktop): block stale AI model lists on picker open after reconnect | B118 · Reject outdated model lists on open. |
| `f5bdd729` | Picked | fix(desktop): prevent held Space from selecting an AI model or retrying after reconnect | B119 · Require a fresh Space or Enter for picker actions. |
| `2c723443` | Picked | fix(desktop): keep held menu keys out of the AI bot goal | B120 · Suppress repeated menu activation until key release. |
| `b5e1a9b7` | Picked | fix(desktop): preserve AI bot input on Escape during IME composition | B121 · Protect composing input from Escape. |
| `6915c9b6` | Picked | fix(desktop): keep AI bot edits on IME process-key Escape | B123 · Protect preview edits during process-key Escape. |
| `06a68248` | Picked | fix(desktop): expose AI bot title errors while the name is invalid | B123 · Preserve independent title and name errors after reconnect. |
| `c45dd961` | Picked | fix(desktop): keep AI bot preview labels and focus rings visible on keyboard return | B125 · Reveal preview fields and labels on keyboard return. |
| `5da8501b` | Picked | fix(desktop): keep AI bot preview Back focus and confirmation text visible after resize | B126 · Reveal preview Back and wrap the confirmation label. |
| `7e58ef8d` | Picked | fix(desktop): reveal the pending bot creation notice on repeated dismissal | B127 · Reveal the pending notice on repeated dismissal without moving focus. |
| `60a46047` | Picked | fix(desktop): keep delayed AI bot errors readable with Close focused | B128 · Reveal delayed errors with Close focused. |
| `73474444` | Picked | fix(desktop): keep bot name conflict visible after blocked dismissal | B129 · Stop scrolling to Confirm once the pending notice is gone. |
| `7f153ebf` | Picked | fix(desktop): keep the AI bot name warning in view on keyboard return | B130 · Keep the warning visible when focus returns to Name. |
| `b14b3b8a` | Picked | fix(desktop): reveal blank and reserved bot name warnings while editing | B130 · Reveal new warnings on edit without scrolling on identical errors. |
| `be67f56f` | Picked | fix(desktop): keep the AI bot preview caret visible when fields narrow | B131 · Keep the active selection edge visible when preview inputs narrow. |
| `fc615743` | Picked | fix(desktop): keep the AI bot Confirm focus ring visible after Tab | B132 · Reveal Confirm on keyboard focus. |
| `39ac679b` | Picked | fix(desktop): keep the pending bot creation notice visible from Close | B133 · Reveal the pending creation notice on repeated dismissal attempts. |

## codex-security

| Source | Decision | Subject | Reason or destination |
| --- | --- | --- | --- |
| `dcdf19f4` | Skipped | fix(desktop): bound recent-card restoration work | B17 · The driver already stops after eight unique valid cards in board-recent.ts and also rejects blank IDs. |
| `49dc5682` | Picked | fix(desktop): stop plugin reinstall when destination inspection fails | B17 `4549af58` · Only a missing plugin directory permits installation after an inspection error. |
| `32c4131b` | Picked | fix(desktop): authenticate the notification IPC sender | B17 `e46575b8` · Keep notifications tied to the requesting app window. |
| `0e7ee287` | Picked | fix(desktop): authorize native save-dialog IPC | B17 `743003e9` · Limit the native path picker and text save dialog to the app document. |
| `a6134199` | Picked | fix(desktop): bind terminal IPC to the app document | B17 `fb121e22` · Keep user input and terminal ownership checks and recheck the document after connection setup. |
| `3ae0a7c9` | Picked | fix(desktop): authorize update IPC callers | B17 `433138f6` · Check the app document for update checks, installation and channel changes. |
| `c321627a` | Picked | fix(desktop): authorize update-hold IPC callers | B17 `e9e856ad` · Keep update hold decisions in the primary app window. |
| `03736729` | Picked | fix(desktop): authorize bootstrap mutation IPC | B17 `da41d148` · Allow repair in app windows and keep first-run decisions in the primary window. |
| `dfc64a77` | Picked | fix(desktop): scope bootstrap reads and events to app frames | B17 `7532d1a8` · Deliver progress to the current app frame and check the local probe again on return. |
| `3799a534` | Picked | fix(desktop): authorize app relaunch IPC | B17 `231da0af` · Use the update handler for app relaunch requests. |
| `c2a7e8b4` | Picked | fix(desktop): authorize backend recycle IPC | B17 `8517be9c` · Check the requesting frame before recycling the backend. |
| `81cbce98` | Picked | fix(desktop): authorize filesystem and plugin IPC | B17 `d59e2dd3` · Apply the same document check to filesystem and plugin operations. |
| `c5451fb4` | Picked | fix(desktop): authorize Git IPC callers | B17 `20c3a555` · Check the app document for Git requests while preserving the existing Git actions. |
| `dc154564` | Picked | fix(desktop): preserve literal board text in Markdown exports | B17 `930e72c0` · The driver already escapes list markers. Keep visible card selection and add escapes for tildes and ampersands. |
