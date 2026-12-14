# Desktop integration ledger

Driver `3a7a4a11`. Counts use the local lane tips below, in reverse log order with merges excluded. All entries were marked `+` by `git cherry`. A pending entry has no equivalence verdict yet. Documentation skips use the changed paths.

| Lane | Tip | Candidates | Picked | Skipped | Pending |
| --- | --- | ---: | ---: | ---: | ---: |
| v037-features | `d74df4fd` | 229 | 47 | 137 | 45 |
| codex-release | `c58ea4d2` | 95 | 0 | 17 | 78 |
| codex-desktop-ui | `b5ecac96` | 466 | 0 | 106 | 360 |
| codex-flakes | `868e988b` | 133 | 0 | 13 | 120 |
| codex-perf | `2eaeba5e` | 66 | 0 | 28 | 38 |
| Total | | 989 | 47 | 301 | 641 |

B1 applies the selected v037 changes in chronological order to the final Desktop source. The overlay carries the merged files and digests. The driver stable-full patch is unchanged. The driver drawer layout and double-click regression are preserved. Integration fixes `87192bc5` and `50249753` cover Electron error wrapping and the discard deadline. The bundled gateway lacks the bot builder and proposal routes. Desktop tests use synthetic replies.

B2 adds weekly and schedule information, clearer deletion warnings, localized Work copy and refresh guards. The new fields are optional. Integration tests exposed a gateway capability surviving a switch and a crash when a schedule received an invalid time. Fixes `7fa578f6` and `b9e4b746` cover both.

B3 integrates ten unit and rounding fixes in source order. The installer tests extend the existing stage timer suite. Integration commit `813e752d` shortens the socket fixture prefix for deep Linux checkouts. The original assertions remain in force. Pending entries for other lanes reflect their refreshed local tips.

B4 adds the board notification warning and related socket tests. Integration fix `d78e3ac5` clears the prior board’s timer and supplies Thai copy. Outside the five-lane totals, driver commit `fc64627e` (test: wait for the Settings router commit after focus) was ported as `22e140d5`. A delayed navigation reproduced the failure on the pre-batch source. The test still checks focus, replacement, preserved parameters and no saves.

B5 connects Running now and Work per bot to the existing gateway routes. Integration fix `280968c3` isolates cached counts by page and sends workload clicks from History to Current. It preserves the existing panel redraw budget. The driver’s shared patch and gateway remain unchanged.

B5 suite bisection passed at `222aec24` and first failed at `9626e070`. Its five hard-coded product names were dropped in `293e0ee0`. The driver brand baseline and every assertion are unchanged. The workload feature remains counted once.

B6 adds keyboard review to Waiting for you and Telegram and LINE subscriptions to writable cards. Integration fix `5975a01d` protects keyboard decisions and Undo. Fix `2e3d7c4e` checks board access again at confirmation and handles invalid replies. The new channel tests use simulated replies. No gateway or stable-full changes.

B6 verification found one unhandled Radix focus timer after the profile rail tests. B5 recorded the same stack in the same unchanged file. The old profile rail suite passed alone. Driver test fix `92cfc303` was ported as `30d42efb` outside the five-lane totals. It lets pending focus events finish before jsdom teardown without excluding tests or suppressing errors.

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
| `8ee564c5` | Pending | feat(desktop): copy the visible board as Markdown, with selected-text fallback | Source review |
| `a0efff1e` | Skipped | docs: round 84 report | Report only |
| `c0362ed5` | Picked | feat(desktop): board status filter (Ready/Running/Blocked); Workload cell sets bot and status | B5 `af3dd005` · Add the status filter and apply both bot and status from a count. Keep the driver’s local filter state. |
| `85c8c06c` | Picked | fix(desktop): try-set park toast filter decided from the card's own events, no gateway probe | B2 `bdc4fab4` · Identify planned roots from events without a gateway request. |
| `a0e018cb` | Pending | feat(desktop): focusing a card marks its linked parents and children, with a spoken count | Source review |
| `c96f0f2b` | Skipped | docs: round 85 report | Report only |
| `59d3c1c3` | Skipped | docs: round 85 report typo fix | Report only |
| `5ec08af5` | Skipped | docs: round 86 report (nothing left under auto-continue rules) | Report only |
| `cd04867c` | Pending | feat(desktop): recently opened cards list and copy card as Markdown | Source review |
| `d4ea752a` | Skipped | docs: round 90 report | Report only |
| `0e0e0d9b` | Skipped | docs: round 91 report | Report only |
| `32a0a0e2` | Skipped | docs: round 92 report | Report only |
| `b117854a` | Skipped | docs: round 93 report | Report only |
| `8b2a42ff` | Pending | feat(desktop): step to previous/next card in the column from the card drawer | Source review |
| `2fc4fe07` | Skipped | docs: round 94 report | Report only |
| `58ba8674` | Pending | fix(desktop): recent cards take the title from the full board, not the filtered view | Source review |
| `23cce5a1` | Skipped | docs: round 95 report | Report only |
| `72ffa27f` | Skipped | docs: round 96 report | Report only |
| `b9007a50` | Skipped | docs: round 97 report | Report only |
| `dae3f7e9` | Pending | feat(desktop): recent cards keep across restarts, copy id/title, mark cards gone from the board | Source review |
| `f0550f19` | Pending | fix(desktop): recent cards follow profile delete/rename; a card gone from the board is not opened | Source review |
| `d726650a` | Pending | feat(desktop): active-filter chips with Clear all and a 'showing n of total' count under the board header | Source review |
| `0af72a4e` | Skipped | docs: round 98 report | Report only |
| `e6687083` | Skipped | docs: round 99 report | Report only |
| `09850c84` | Pending | fix(desktop): profile delete/rename only touches recent cards of its own connection | Source review |
| `e15b54d3` | Skipped | docs: round 100 report | Report only |
| `9a12b37f` | Pending | fix(desktop): recent-cards storage keeps at most 50 lists | Source review |
| `16822e3f` | Skipped | docs: round 101 report | Report only |
| `94e3a6b1` | Skipped | docs: round 101 report correction | Report only |
| `f27302a8` | Pending | fix(desktop): renaming a profile onto an existing name merges recent cards instead of overwriting | Source review |
| `58ec5e18` | Skipped | docs: round 102 report | Report only |
| `80306014` | Pending | fix(desktop): recent cards drop duplicate ids found in saved storage | Source review |
| `cc427deb` | Skipped | docs: round 103 report | Report only |
| `21051e61` | Pending | fix(desktop): recent cards ignore empty or foreign saved entries so they cannot evict real lists | Source review |
| `5a9f4f45` | Skipped | docs: round 104 report | Report only |
| `b5403c78` | Pending | fix(desktop): recent cards ignore saved keys that are not a JSON array so rename cannot rewrite them | Source review |
| `cb24b96a` | Skipped | docs: round 105 report | Report only |
| `6c75b77c` | Pending | fix(desktop): reopening a recent card with an unknown title keeps its saved title | Source review |
| `ec96bc06` | Skipped | docs: round 106 report | Report only |
| `e681530d` | Skipped | docs: round 107 report | Report only |
| `f385b7d6` | Skipped | docs: round 108 report | Report only |
| `663b511e` | Skipped | docs: round 109 report | Report only |
| `24e7bfc7` | Skipped | docs: round 110 report | Report only |
| `d7e2d759` | Skipped | docs: round 111 report | Report only |
| `37b10dc1` | Skipped | docs: round 112 report | Report only |
| `f2158244` | Skipped | docs: round 113 report | Report only |
| `a7d39e0d` | Skipped | docs: round 114 report | Report only |
| `23294e19` | Pending | feat(desktop): ? on the board lists its keyboard shortcuts (en/th/ja/zh), same guards as the / jump | Source review |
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
| `81f439f6` | Pending | feat(desktop): ? list adds Home/End and Shift+F10 rows (en/th/ja/zh) | Source review |
| `8fe1259f` | Skipped | docs: round 124 report | Report only |
| `38b1189d` | Picked | fix(desktop): unblock map: a more-page started from the cached view is dropped on close | B2 `4bf5d73b` · Also invalidate outstanding reads from a cached view. |
| `8deb40a9` | Skipped | docs: round 125 report | Report only |
| `402868cd` | Pending | fix(desktop): board Markdown copy escapes a leading #, -, + or 1. in a card title | Source review |
| `8d4d749a` | Skipped | docs: round 126 report | Report only |
| `5db0f4de` | Pending | feat(desktop): remove one card from the Recently opened list | Source review |
| `85bf0130` | Skipped | docs: round 127 report | Report only |
| `e27187d4` | Pending | fix(desktop): ja/zh/zh-hant strings for the Recently opened remove button (tsc error) | Source review |
| `bb17d477` | Pending | fix(desktop): board Markdown escapes 1. as 1\. (a backslash before a digit shows literally) | Source review |
| `eeb06550` | Skipped | docs: round 128 report | Report only |
| `d7d4db30` | Picked | fix(desktop): Work per bot does not cache a reply that lands after the panel was closed | B5 `1efe55d4` · Discard replies after closing the workload disclosure so the next opening reads fresh counts. |
| `09e39ed2` | Skipped | docs: round 129 report | Report only |
| `2423de32` | Pending | fix(desktop): Recently opened: a card gone from the board names the reason to a screen reader | Source review |
| `9e538320` | Skipped | docs: round 130 report | Report only |
| `ba3ac4fe` | Picked | fix(desktop): Deliverables shelf and Week panel do not cache a reply that lands after the panel was closed | B2 `611f3b28` · Prevent closed Week and Deliverables panels from caching late results. |
| `cd7eeec7` | Skipped | docs: round 131 report | Report only |
| `f25b8666` | Picked | fix(desktop): Changes since last visit drops an older page that lands after a board switch | B1 `c427e0e7` · Reject stale pagination across board changes. |
| `a6a50e09` | Skipped | docs: round 132 report | Report only |
| `96fc0675` | Picked | fix(desktop): a board rename or settings save that lands late does not close the next dialog | B1 `16256432` · Keep the next dialog and its draft when the previous save finishes. |
| `8e258cdc` | Skipped | docs: round 133 report | Report only |
| `58522cdf` | Pending | fix(desktop): Escape in the Markdown copy fallback no longer also clears the card selection | Source review |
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
| `df15d08b` | Pending | perf(desktop): Team room talk poll stops while the window is hidden and reads again when shown (20 requests per 5 min hidden -> 0) | Source review |
| `eb988e8e` | Pending | perf(desktop): file tree root retry stops while the window is hidden and retries when shown (101 reads per 5 min hidden -> 0) | Source review |
| `8fabda03` | Pending | perf(desktop): card drawer stops re-reading the log of a done, archived or skipped card (20 reads per 5 min -> 0) | Source review |
| `c4204b4b` | Skipped | docs: round 145 report | Report only |
| `0d872137` | Pending | perf(desktop): gateway menu log tail stops while the window is hidden (100 reads per 5 min -> 0) | Source review |
| `83216999` | Skipped | docs: round 146 report | Report only |
| `892f0107` | Skipped | docs: round 146 report fix | Report only |
| `c32d6cc8` | Pending | perf(desktop): account usage clock stops ticking while the window is hidden (10 renders per 5 min -> 0) | Source review |
| `2d460aa6` | Skipped | docs: round 147 report | Report only |
| `757b4854` | Pending | perf(desktop): kanban card elapsed ticker stops rendering while the window is hidden (60 renders per 5 min per card -> 0) | Source review |
| `c9b694e3` | Skipped | docs: round 148 report | Report only |
| `05da9f99` | Pending | perf(desktop): settings account usage clock stops ticking while the window is hidden (10 renders per 5 min -> 0) | Source review |
| `b1ed02ea` | Skipped | docs: round 149 report | Report only |
| `0fb88183` | Pending | perf(desktop): sidebar cron countdown clock stops ticking while the window is hidden (60 renders per min -> 0) | Source review |
| `a69e2928` | Skipped | docs: round 150 report | Report only |
| `a318b0b9` | Pending | perf(desktop): agents panel age clock stops ticking while the window is hidden (120 renders per min -> 0) | Source review |
| `da5c6a5e` | Skipped | docs: round 151 report | Report only |
| `0ef74437` | Pending | perf(desktop): Telegram QR pairing sends no status request and no countdown tick while the window is hidden (30 requests per min -> 0) | Source review |
| `37d39f58` | Skipped | docs: round 152 report | Report only |
| `4f81e0fe` | Pending | perf(desktop): kanban board minute tick stops while the window is hidden (1 render of every timed card per min -> 0) | Source review |
| `ad146e67` | Pending | perf(desktop): install overlay elapsed clock stops ticking while the window is hidden (60 renders per min -> 0) | Source review |
| `a0a72a2d` | Skipped | docs: round 153 report | Report only |
| `c57da4b1` | Pending | perf(desktop): MCP log poll parks while the window is hidden (31 getLogs requests per min of hiding -> 0) | Source review |
| `66b800d6` | Skipped | docs: round 154 report | Report only |
| `cc1c74f2` | Pending | perf(desktop): boot overlay decode scramble stops re-rendering while the window is hidden (22 renders per s hidden -> 0) | Source review |
| `2ed6723b` | Skipped | docs: round 155 report | Report only |
| `63258326` | Skipped | perf(desktop): hatch preview state cycle stops re-rendering while the window is hidden (0.7 renders per s hidden -> 0) | Hatch preview timing belongs to the driver character work. |
| `861ed1aa` | Skipped | docs: round 156 report | Report only |
| `80cf66ed` | Skipped | perf(desktop): pet bubble line rotation stops re-rendering while the window is hidden (1 render per 2.6 s hidden -> 0) | Pet bubble timing belongs to the driver character work. |
| `28c0c0d3` | Skipped | docs: round 157 report | Report only |
| `4e1f24c3` | Pending | perf(desktop): onboarding glyph decode and exit scramble stop re-rendering while the window is hidden (22 renders per s hidden -> 0) | Source review |
| `e24d8b3b` | Skipped | docs: round 158 report | Report only |
| `e3366152` | Pending | perf(desktop): tip anchor poll stops resolving while the window is hidden (60 lookups per min -> 0) | Source review |
| `aa06abf7` | Skipped | docs: round 159 report | Report only |
| `0b135d5a` | Pending | perf(desktop): elapsed ticker renders only when its label changes (120 renders per 10 min on an hour-old card -> 1) | Source review |
| `e871666e` | Skipped | docs: round 160 report | Report only |
| `f25f4eb7` | Picked | fix(desktop): file size label no longer prints 10.0 KB for 9.96 KB | B3 `3fb85d75` · Use whole numbers for previews that round to ten. Also test the kilobyte rollover. |
| `46779cfb` | Skipped | docs: round 161 report | Report only |
| `bc55fcc4` | Picked | fix(desktop): download speed label no longer prints 10.0 MB/s for 9.96 MB/s | B3 `ce088926` · Use whole numbers when a rate rounds to ten megabytes per second. |
| `686720e7` | Skipped | docs: round 162 report | Report only |
| `d037deec` | Pending | feat(desktop): Changes since last visit shows one row per card with its latest event and an expandable trail | Source review |
| `3c0fb2e2` | Skipped | docs: round 163 report | Report only |
| `9f92d120` | Pending | feat(desktop): History preview Retry button reloads in place and returns focus to the heading | Source review |
| `2f52c943` | Skipped | docs: round 164 report | Report only |
| `ae8af11f` | Pending | test(desktop): e2e measurement of click-to-newest-visible on a 1100-message session | Source review |
| `73969372` | Skipped | docs: round 165 report | Report only |
| `3efb9d8e` | Pending | test(desktop): large-session-resume e2e uses the History rail, New chat and the visible thread tab | Source review |
| `bcb918a1` | Skipped | docs: round 166 report | Report only |
| `3767fcee` | Pending | perf(desktop): scheduled-retry countdown stops re-rendering while the window is hidden (60 renders per min -> 0) | Source review |
| `da63ab79` | Skipped | docs: round 167 report | Report only |
| `c4558331` | Picked | feat(desktop): Create with AI dialog and Captain bot proposals inbox in the Team room | B1 `550a0658` · Add the missing builder and proposal review surfaces. |
| `5560823e` | Skipped | docs: round 168 report | Report only |
| `e0af1a15` | Skipped | docs: list Desktop features shipped this week | Documentation or evidence only |
| `d74df4fd` | Picked | fix(desktop): hide Create with AI menu entry when the gateway has no builder route | B1 `c425e675` · Hide the entry on a gateway without the route. |

## codex-release

| Source | Decision | Subject | Reason or destination |
| --- | --- | --- | --- |
| `5e3748df` | Skipped | docs(release): add public distribution checklist | Documentation or evidence only |
| `a1ea1b72` | Skipped | docs(licenses): include Prompt font OFL notice | Documentation or evidence only |
| `6e9e44b4` | Skipped | docs(release): record lane handoff and blockers | Report only |
| `df674657` | Pending | feat(desktop): add opt-in signed update checks | Earlier lane first |
| `7c7963c0` | Pending | feat(desktop): preserve setup and disable telemetry | Earlier lane first |
| `ef6ad415` | Pending | feat(desktop): prepare unsigned Commroom installers | Earlier lane first |
| `8e99ace8` | Pending | fix(desktop): show privacy notice before setup choice | Earlier lane first |
| `e3243c3a` | Pending | fix(desktop): keep signed update checks retryable | Earlier lane first |
| `ecf8a5e8` | Pending | feat(release): add audited desktop notice generator | Earlier lane first |
| `3bfdb8b9` | Pending | fix(desktop): disclose first-run network dependencies | Earlier lane first |
| `3694d144` | Pending | fix(release): account for bundled font licenses | Earlier lane first |
| `37f7fd16` | Pending | fix(release): declare Debian runtime dependencies | Earlier lane first |
| `d93b71fd` | Pending | fix(release): isolate notice generator inputs | Earlier lane first |
| `573c5f60` | Pending | fix(desktop): let first-run quit past blocked reads | Earlier lane first |
| `45398415` | Skipped | docs(release): record AppImage sandbox gate | Documentation or evidence only |
| `9f355287` | Pending | fix(release): align macOS bundle and data identity | Earlier lane first |
| `ddc8d228` | Pending | docs(release): preserve license research candidates | Earlier lane first |
| `188d278d` | Pending | feat(release): bind workspace notice supplements to source | Earlier lane first |
| `f68a36f7` | Pending | fix(release): include project license in desktop packages | Earlier lane first |
| `135db201` | Pending | feat(release): add offline signed-manifest tool | Earlier lane first |
| `c98fae60` | Skipped | docs(release): record platform and recovery evidence | Documentation or evidence only |
| `881c87ab` | Pending | fix(release): exclude local build receipt from packages | Earlier lane first |
| `81440db8` | Pending | fix(release): verify public source provenance | Earlier lane first |
| `e018bbd4` | Skipped | docs(release): record packaged privacy verification | Report only |
| `d84b47c5` | Skipped | docs(release): detail remaining license research | Documentation or evidence only |
| `d9888da7` | Skipped | docs(release): record diagnostic deb ABI evidence | Report only |
| `c1203611` | Skipped | docs(release): record continuation handoff | Report only |
| `a73b6b90` | Skipped | docs(release): record Linux packaging verification | Documentation or evidence only |
| `603de334` | Skipped | docs(release): clarify history scan finding | Report only |
| `ba33af02` | Skipped | docs(release): add bilingual user guides | Documentation or evidence only |
| `02d3b572` | Pending | feat(release): verify signed manifests offline | Earlier lane first |
| `2116af91` | Pending | fix(desktop): require native update channel verification | Earlier lane first |
| `6e77738f` | Skipped | docs(release): record update tooling handoff | Report only |
| `ebf158ce` | Skipped | docs(release): explain isolated suite failure | Report only |
| `b54c5334` | Pending | fix(desktop): retain verified update version | Earlier lane first |
| `172ef6d8` | Pending | fix(release): isolate asset patch discovery | Earlier lane first |
| `957ad105` | Skipped | docs(release): mark lane ready for lead review | Report only |
| `fc3ce87c` | Pending | test(release): exercise signed manifest CLI failures | Earlier lane first |
| `87dfe7dc` | Skipped | docs(release): plan offline test cache | Documentation or evidence only |
| `d6157e7c` | Pending | fix(release): reject unknown license declarations | Earlier lane first |
| `fc954a7f` | Skipped | docs(release): update lead review handoff | Report only |
| `9fbeb67e` | Pending | fix(desktop): retain Inbox edits during Pocket Work handoff | Earlier lane first |
| `2382b475` | Pending | feat(desktop): add bot builder form and draft validation | Earlier lane first |
| `9e205f84` | Pending | feat(desktop): generate bot drafts on the selected model | Earlier lane first |
| `623c00f8` | Pending | feat(desktop): preview and confirm AI bot creation | Earlier lane first |
| `2e0f8b27` | Pending | feat(desktop): review Captain bot proposals in chat | Earlier lane first |
| `5217c342` | Pending | feat(kanban): group board visit changes by card | Earlier lane first |
| `ece9c313` | Pending | fix(kanban): ignore late board visit pages after leaving | Earlier lane first |
| `f77560f3` | Pending | fix(desktop): refresh bot roster after Captain approval | Earlier lane first |
| `462fbfcd` | Pending | fix(desktop): read back unconfirmed Captain approvals | Earlier lane first |
| `0ee60fb7` | Pending | fix(desktop): refresh roster when reopening approved proposals | Earlier lane first |
| `c354d42b` | Pending | fix(desktop): refresh roster after delayed AI bot creation | Earlier lane first |
| `195e31c4` | Pending | fix(desktop): recover redraft when the builder becomes unavailable | Earlier lane first |
| `d00287d8` | Pending | fix(desktop): preserve uncertain Captain rejections on refresh | Earlier lane first |
| `2207facb` | Pending | fix(desktop): retain uncertain proposal decisions on reopen | Earlier lane first |
| `edd9bd5b` | Pending | fix(desktop): recover Captain decisions after leaving chat | Earlier lane first |
| `d7c66028` | Pending | fix(desktop): allow retry after Captain rejection refusal | Earlier lane first |
| `cf1c3dc7` | Pending | fix(desktop): preserve edits after a proposal rejection refusal | Earlier lane first |
| `bb85c479` | Pending | fix(desktop): verify Captain decision receipt identity | Earlier lane first |
| `54788cfc` | Pending | fix(kanban): discard paged visits after a board history rollback | Earlier lane first |
| `daf4e5bf` | Pending | fix(kanban): revalidate paged board visits after an advance | Earlier lane first |
| `7cf6a372` | Pending | feat(release): audit desktop npm licenses against packaged files | Earlier lane first |
| `f2b2cdfa` | Pending | fix(release): verify packaged emoji data against npm | Earlier lane first |
| `bce6742e` | Pending | fix(release): require notices for packaged fonts | Earlier lane first |
| `96a4a57d` | Pending | fix(release): discover all packaged npm trees | Earlier lane first |
| `3dd88a1a` | Pending | fix(release): verify packaged Electron notices | Earlier lane first |
| `3b0060b0` | Pending | fix(release): audit packaged renderer npm entries | Earlier lane first |
| `35eb9eed` | Pending | fix(release): verify all packaged renderer outputs | Earlier lane first |
| `4274f33c` | Pending | fix(release): audit npm dependencies in renderer chunks | Earlier lane first |
| `0fb17695` | Pending | fix(release): audit npm dependencies in Electron bundles | Earlier lane first |
| `80662756` | Pending | fix(release): verify packaged stylesheet checksums | Earlier lane first |
| `53fc56f6` | Pending | fix(release): verify packaged renderer entry pages | Earlier lane first |
| `2d8b5187` | Pending | fix(release): verify packaged renderer assets | Earlier lane first |
| `039a69b5` | Pending | fix(release): reject unlisted packaged renderer files | Earlier lane first |
| `a1db437c` | Pending | fix(release): verify packaged public assets | Earlier lane first |
| `ab2b63ec` | Pending | fix(release): verify staged npm files in desktop packages | Earlier lane first |
| `03a7fa8a` | Pending | fix(release): verify native helpers in Desktop packages | Earlier lane first |
| `c897d1e5` | Pending | fix(desktop): keep the chosen builder when drafting again | Earlier lane first |
| `39aad3c6` | Pending | fix(desktop): revalidate bot previews when gateway options change | Earlier lane first |
| `8778f264` | Pending | fix(desktop): reject failed and ambiguous Captain proposal reads | Earlier lane first |
| `d31c4032` | Pending | fix(desktop): keep conflicting bot creation receipts unconfirmed | Earlier lane first |
| `5e9ffe81` | Pending | fix(desktop): block unavailable and conflicting bot model choices | Earlier lane first |
| `7ce1f164` | Pending | fix(desktop): honor bot draft flags and confirmed effort reductions | Earlier lane first |
| `4aa19e56` | Pending | fix(desktop): skip AI drafts without a usable bot model | Earlier lane first |
| `06a8f6b5` | Pending | fix(kanban): preserve visit resets and focus across delayed pages | Earlier lane first |
| `6621ddfb` | Pending | fix(desktop): block unavailable roles and toolsets in bot drafts | Earlier lane first |
| `61ad3a91` | Pending | fix(desktop): keep unavailable Local builders out of AI drafts | Earlier lane first |
| `24b7d81b` | Pending | fix(desktop): recheck Local bot models before confirming AI drafts | Earlier lane first |
| `84bd371e` | Pending | fix(desktop): block stale AI bot choices during paused refreshes | Earlier lane first |
| `cea170f3` | Pending | perf(kanban): render earlier board changes only when expanded | Earlier lane first |
| `180c932f` | Pending | fix(desktop): verify the submitted bot name on Captain approval readback | Earlier lane first |
| `a000d962` | Pending | fix(desktop): block stale AI bot clicks before options refresh renders | Earlier lane first |
| `54b856b1` | Pending | fix(desktop): reject AI bot titles with hidden line breaks | Earlier lane first |
| `cdce5d93` | Pending | fix(desktop): keep reduced effort visible while editing bot drafts | Earlier lane first |
| `c58ea4d2` | Pending | fix(desktop): block reserved profile names in AI bot drafts | Earlier lane first |

## codex-desktop-ui

| Source | Decision | Subject | Reason or destination |
| --- | --- | --- | --- |
| `c52655a5` | Pending | fix(desktop): keep settings navigation labels readable | Earlier lane first |
| `82a725cf` | Skipped | docs(desktop): record partial UI audit | Documentation or evidence only |
| `a6d3535d` | Pending | fix(desktop): separate settings navigation controls | Earlier lane first |
| `bdac2f5b` | Pending | fix(desktop): separate settings combobox controls | Earlier lane first |
| `474efde8` | Pending | fix(desktop): improve settings description contrast | Earlier lane first |
| `d920a287` | Pending | fix(desktop): show keyboard focus in settings | Earlier lane first |
| `c78eb449` | Pending | fix(desktop): fit endpoint model field in its column | Earlier lane first |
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
| `336e99ee` | Pending | fix(desktop): improve chat consent contrast | Earlier lane first |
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
| `401b48b1` | Pending | fix(desktop): restore focus after catch up closes | Earlier lane first |
| `e17ea46b` | Skipped | docs(desktop): record catch up focus return | Documentation or evidence only |
| `c28cc3b0` | Pending | fix(desktop): reject body as catch up opener | Earlier lane first |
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
| `7e1dc739` | Pending | fix(desktop): retain saved locale during machine probe | Earlier lane first |
| `e80e3fb3` | Skipped | docs(desktop): record locale race investigation | Documentation or evidence only |
| `7db8c8f6` | Skipped | docs(desktop): record locale switch repeats | Documentation or evidence only |
| `00d535d5` | Skipped | docs(desktop): clarify contrast sample | Report only |
| `4609533d` | Skipped | docs(desktop): clarify overlay verification scope | Report only |
| `65fba6a6` | Pending | fix(desktop): distinguish model search placeholder | Earlier lane first |
| `d392745e` | Pending | fix(desktop): balance consent action emphasis | Earlier lane first |
| `bb310743` | Pending | fix(desktop): show consent keyboard focus | Earlier lane first |
| `6e274f68` | Pending | fix(desktop): show Hub keyboard focus | Earlier lane first |
| `3de7758f` | Pending | fix(desktop): show composer control focus | Earlier lane first |
| `a06518fa` | Skipped | docs(desktop): record focus audit follow-up | Documentation or evidence only |
| `7e469271` | Skipped | docs(desktop): trace approved board choices | Documentation or evidence only |
| `11da46c0` | Skipped | docs(desktop): refresh accessibility audit findings | Documentation or evidence only |
| `90eedcb8` | Skipped | docs(desktop): measure Hub focus contrast | Documentation or evidence only |
| `6600e83a` | Skipped | docs(desktop): measure composer focus contrast | Documentation or evidence only |
| `93820e85` | Pending | fix(desktop): keep consent focus outline visible | Earlier lane first |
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
| `f6e38279` | Pending | fix(desktop): keep usage consent actions in view | Earlier lane first |
| `3458c211` | Pending | fix(desktop): move keyboard focus into consent details | Earlier lane first |
| `b6e94d45` | Pending | fix(desktop): improve consent details description contrast | Earlier lane first |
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
| `d6c1bd3b` | Pending | fix(desktop): translate usage consent and test the shipped Thai pack | Earlier lane first |
| `769eb283` | Pending | fix(desktop): wrap consent explanations and reveal the entire focus outline | Earlier lane first |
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
| `4859fc7d` | Pending | test(desktop): drain deferred History menu focus events before teardown | Earlier lane first |
| `fe4cc06f` | Pending | fix(desktop): require confirmed archive replies before removing chats | Earlier lane first |
| `f9cad701` | Pending | fix(desktop): keep each archive action busy until its own reply | Earlier lane first |
| `734e659e` | Pending | fix(desktop): translate archive actions and recovery guidance into Thai | Earlier lane first |
| `4811c9e3` | Pending | fix(desktop): keep archive counts and delete confirmations legible | Earlier lane first |
| `d38dc546` | Pending | fix(desktop): route Settings archive writes to the saved chat owner | Earlier lane first |
| `a33734c2` | Pending | fix(desktop): isolate same-ID archive rows and guard shared deletion | Earlier lane first |
| `d446cc8c` | Pending | fix(desktop): invalidate archive confirmations and replies on scope changes | Earlier lane first |
| `619e5424` | Pending | fix(desktop): keep archive retry focused without reloading retention settings | Earlier lane first |
| `cf974299` | Pending | fix(desktop): show one localized archive title through delete confirmation | Earlier lane first |
| `b193ddd8` | Pending | fix(desktop): wrap long archive titles and previews inside narrow panes | Earlier lane first |
| `7d2d0414` | Pending | fix(desktop): restore unconfirmed auto-archive settings and explain recovery | Earlier lane first |
| `3b5569f1` | Pending | fix(desktop): serialize rapid auto-archive edits per field | Earlier lane first |
| `b5ecac96` | Pending | fix(desktop): keep keyboard focus visible on the auto-archive switch | Earlier lane first |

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
| `5070bf0d` | Pending | test(desktop): reset project dialog fixture | Earlier lane first |
| `f2b7b614` | Pending | test(desktop): capture initial input modality | Earlier lane first |
| `95eeae23` | Pending | test(desktop): drain queued paste in its test | Earlier lane first |
| `b2244d23` | Pending | test(desktop): isolate unread watermark fixtures | Earlier lane first |
| `dcf1e413` | Pending | test(desktop): isolate onboarding launch lifecycle | Earlier lane first |
| `420dc3fd` | Pending | test(desktop): restore window after update cases | Earlier lane first |
| `bbe3ee40` | Pending | test(desktop): restore connection after update polling | Earlier lane first |
| `4d8edf9a` | Pending | test(desktop): reset update notification state | Earlier lane first |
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
| `d7913283` | Pending | test(desktop): restore prompt bridge descriptor | Earlier lane first |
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
| `cfd51b0d` | Pending | test(desktop): shorten gateway socket fixture path | Earlier lane first |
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
