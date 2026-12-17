# Changelog

What you will notice after applying the source kit and adopting it through the
supported update or Desktop rebuild path. This kit does not install a rebuilt
Hermes.app. Linked notes identify opt-in memory settings and admission guards
that apply after adoption. Each entry states its adoption and verification limits.

## v0.38.4 — Offline public desktop builds

- Desktop reports version 0.38.4.
- Packaging verifies the Electron zip against the lock-pinned `electron/checksums.json` instead of downloading `SHASUMS256.txt`, so a public build with cached inputs runs offline. A missing checksum, an electron version mismatch or a cached zip that fails the pinned checksum stops preparation; a mismatched cached zip is no longer silently re-downloaded.
- `@rolldown/binding-linux-x64-musl@1.2.13`, which npm installs on glibc Linux because the lockfile has no `libc` field, has its own reviewed rolldown MIT supplement bound to its lockfile integrity.

Rebuild Desktop to use these changes. Checks used packaging unit tests, an offline Linux `--dir` build and an audit of it with no issues.

## v0.38.3 — License checks for public Desktop installers

- Desktop reports version 0.38.3, and the shared workspace declares the MIT license of the root `LICENSE` in its package and in the lockfile.
- The notice generator accepts a reviewed `declared_license` only for a registry package that declares none, only for permissive SPDX ids and only when bound to lockfile integrity.
- The SBOM audit lists unshipped optional peers such as GSAP under `excluded_unshipped` instead of flagging them. Shipped, required or npm-aliased packages are checked as before.
- Reviewed license supplements, provenance and font notices are in `docs/notice-candidates/`, with exact public-build commands in the notice docs.

Rebuild Desktop to use these changes. Checks used the kit unit tests and an audit rerun against the v0.38.2 Linux package.

## v0.38.2 — Bot Mode in Thai

- In Thai, the Bot Mode roster toolbar, section management and bot cards show Thai text instead of English.
- Counts and names inside Thai sentences keep their order, and optional step limits read correctly.

Rebuild Desktop to use these changes. Checks used Desktop unit tests, including Thai coverage of every roster, sections and bot entry.

## v0.38.1 — Right-to-left team talk and monitor values

- In the Team room, each "writer → reviewer" hand-off line keeps every handle in its own direction. In right-to-left languages the arrow points from the sender to the receiver.
- In the Arabic bot monitor, recorded costs and model ids keep their own direction, so "<$0.0001" no longer shows a mirrored "<".
- Screen readers in Russian read a hand-off as "от writer к reviewer" instead of reading the arrow.

Rebuild Desktop to use these changes. Checks used Desktop unit tests in Arabic, Russian and mixed scripts.

## v0.38.0 — Faster chat history, board filters and bulk actions

- When you filter the board, screen readers announce separate match counts for **Current work** and **History**. The counts wait for the full board and stay silent if the refresh fails.
- Long profile and tenant names wrap in **Filters**, and keyboard focus is easier to see. Thai labels now cover the filter field, more menu options and bulk actions.
- When you select several cards, the action buttons wrap below the board so they stay reachable at high zoom. Desktop collects card titles in one pass and keeps the results in selection order.

Rebuild Desktop to use these changes. Linux checks used a sample board at five widths with normal and doubled text. VoiceOver checks on macOS are pending.

### Bots and boards

- **Create with AI** drafts a bot from your description. You pick the builder model, edit the drafted name and instructions, and confirm before anything is created.
- The Team room lists bot proposals from the Captain. Approve or reject each one.
- A board can show what changed since your last visit: one row per card with its latest event, a count and an expandable trail. It says so when the history is incomplete.
- The unblock map shows what blocks a board and has a refresh action.
- A failed History preview reloads in place, and keyboard focus returns to the heading.
- While the window is hidden, Desktop pauses timers, polls and animations.
- In Arabic and other right-to-left languages, bot, member and group names in Bots lists keep their own direction.
- Restarting to load an updated app keeps the Chromium sandbox state of the running app.

See [What's new](docs/whats-new.md) for the short list.

### Chat history

- **Chat history** and the command palette can show pins saved on the server without first indexing every chat. Reordering pins still works after a long chat is compressed.
- **Chat history** uses the measured height of each visible row as soon as it opens, so taller chats no longer overlap the next row. Changing the spacing of compact rows keeps Inbox cards in place.
- In **Chat history**, Desktop groups branches under their original chats with fewer repeated checks. Your saved order stays the same.
- **Chat history** skips sorting conversations that are already in date order, even when the list includes branches or chats without dates. In date order, the newest reply still moves the whole conversation to the top.
- Desktop avoids copying long chat lists when every date group is open.
- **Chat history** and **Messaging** reuse lists that already show the newest chats first. A late reply still moves its chat up, and chats with the same timestamp keep their order.
- After a chat has been compressed many times, Desktop finds its working and unread status faster. The indicators follow the conversation as its ID changes.
- Starting or finishing a reply updates the activity indicator without rebuilding date groups. If you group by status, chats still move between **Working** and **Done**.
- In **Chat history**, message counts and previews are easier to read in light and dark modes. Compact rows skip formatting hidden details as you scroll.
- If you use Thai, **Chat history** now translates the Sessions heading, search labels, results, date groups, ages, message counts and keyboard reorder controls. Thai also covers the session actions menu label, screen reader labels for status indicators and tooltips for chats handed off from another platform or continued automatically. Apply the updated source kit to the gateway that provides your Thai language pack or profile overlay.
- After a long chat is compressed, **Chat history** keeps the current conversation visible even if an older segment has an invalid date. Branches stay with the conversation.
- A missing or invalid date no longer makes **Chat history** or the sidebar go blank. Desktop uses the chat’s start time if available. Chats without either date stay in the list without an age label.
- When you open **Chat history**, Desktop calculates the date group once for consecutive chats from the same day. The day still changes at 4 a.m. local time, and your week starts on the same day as before.
- **Chat history** remembers your manual order when you filter chats, visit the archive or load a partial list. Moving chats in a filtered list keeps hidden chats in their saved positions.
- When you open **Chat history**, Desktop skips sorting date groups that already match your saved order. Moving a chat with a very large number of branches no longer causes the list to crash.
- Desktop restores your manual chat order with fewer passes through long lists. New chats stay above the chats you arranged, and older chats stay below as more pages load.
- Desktop skips drag setup for read-only chat lists. When you move a chat in **History**, chats in collapsed date groups keep their places.
- As you scroll through a long list, Desktop skips repeated checks for chats that stay on screen.
- Date and status headings in History have stronger contrast, making it easier to tell groups of chats apart.
- When you scroll through a long list or switch to cards, History does less work to keep track of which chat belongs to each profile.
- History stays open even when a conversation branches thousands of times. If two copies of a chat name different parents, the chat appears once under the first parent in the displayed order.
- When you open **Chat history**, Desktop skips unnecessary profile checks for chats with branches, even after compression. Branches stay with their parent chat in the same profile and connection. Your manual order stays intact.
- **Chat history** opens long lists faster by showing the chats near your current position. As you scroll, Desktop reuses measurements for chats it has already shown.
- You can jump to the oldest loaded chat in one move, even with a preview open or larger text.
- Refining a search brings the first match into view. Adding a trailing space keeps your place.
- **Chat history** searches loaded chats faster as you type, especially with a long list. You can still find chats by a source nickname such as “TG” for Telegram.
- When ranked matches arrive, History spends less time checking which profile owns each result. Chats that share an ID across profiles keep their separate results and the same limits on available actions.

Rebuild Desktop to use these changes. Linux checks covered opening and scrolling sample lists at five widths and searching up to 5,000 chats. Searching message contents still depends on the connected gateway.

### Weekly activity and board history

- Open **Where did the week go?** to compare review waits, execution and overlap down to the second in English, Thai, Japanese, Simplified Chinese and Traditional Chinese. Unavailable measurements now say that coverage is unknown. A recorded zero still appears as zero.
- Weekly totals wrap at narrow widths. The report has clearer keyboard focus and higher contrast. When dates are invalid, use **Retry board activity** to reload the report. Screen readers announce the problem with the button.
- In **Changes since last visit**, the focused button stays in view as older changes load. If a page fails, choose **Show older changes** to try again.

Rebuild Desktop to use these changes. Linux checks covered sample reports at five widths with normal and doubled text. Native macOS checks are pending.

### Workflow

- Workflow keeps skipped prerequisites in view ahead of unrelated history. When the board confirms that a skipped card holds up a task, the task has a screen reader description. The zoom controls, skipped status and graph notices are now available in Thai.
- Select a card to see direct prerequisites and dependents even when the graph omits their links. You can open linked cards outside the graph. If a summary is incomplete, the card ID still works.
- Cards with the same title now have distinct names in the ranking, selected heading and screen reader labels. If details belong to another card or board, Workflow asks you to refresh.
- Use the arrow keys to follow a dependency. Focus stays in view when the details panel opens or a card moves. When a refresh removes the focused card, focus moves to a neighbor or the empty graph without opening anything.

Rebuild Desktop to use these changes. Linux checks covered English and Thai on a sample board at five window widths. Native macOS checks are pending.

### Files

- Paste a copied bot reference or a collection and page ID pair into **Search Files**. Files checks the pages already loaded in the current view. Your filters still apply.
- Files checks that a preview belongs to the item you selected. It keeps incomplete or older pages out of the editor. Changing your search clears outdated preview errors. A delayed preview can no longer open over a new draft and redirect Save to the wrong page.
- If a save reply does not match your page, the editor keeps your draft open. If a retry finds a newer version, copy your edits before closing and refresh Files to compare.
- When adding several files, Files stops if it cannot confirm an upload or receives the same receipt twice. Check the collection before retrying. Separate files with the same name still count when each has its own receipt.

Rebuild Desktop to use these changes. Linux tests verified search and a saved edit in a sample collection. Tests for delayed or inconsistent replies used simulated responses.

### Desktop actions and board exports

- When you send a chat to Pocket, **Confirm handoff** responds as soon as it appears. A double-click still sends only one confirmation.
- If Desktop cannot check the existing plugin folder, it stops the reinstall and leaves the plugin in place. Check the folder permissions before trying again.
- Desktop checks that requests for notifications, save dialogs, terminal access, file and plugin changes, and Git operations come from the app window.
- Setup and update controls check the requesting window before acting. First-run installation decisions and update holds stay in the main window. Desktop also checks requests to restart the backend or relaunch the app.
- When you copy a board as Markdown, tildes and ampersands in card titles and assignee names stay literal. A title such as `~~draft~~` keeps its punctuation.

### Settings

- Desktop keeps your saved language at startup even if its language pack arrives while the app is checking your system language.
- In Settings, **Keyboard Shortcuts** and **Passwords & Logins** wrap onto a second line when needed. Select a category to open it or use its separate arrow to show more pages.
- Tab through Settings to see which control has focus. Voice help text is easier to read in light and dark themes.
- In editable lists, press **Tab** to reach **Show options** and **Enter** to open the list. Click the arrow again to close it. In **Custom Endpoints**, the model picker stays clear of the context field.

Rebuild Desktop from the source kit to use these changes. Linux tests covered the Settings controls with a simulated provider. Native macOS checks are pending.

### Safer bot drafts and faster board history

- Create with AI filters unusable model choices and checks the active connection and profile before sending a request. If the list changes, review the new options. You can still retry an unchanged request after a lost reply on the same connection and profile.
- Bot drafts and Captain proposals flag reserved names and hidden line breaks before approval. You can correct the name in your own draft or reject a proposal.
- **Changes since last visit** loads earlier rows only when you expand a card. On small screens, you can scroll down to the board while history stays open. The Activity panel also fits at high zoom.

Rebuild Desktop to adopt these fixes. Linux checks covered keyboard navigation, a local test board and simulated bot replies. Bot creation requires a compatible gateway. Live service and macOS checks remain open.

### Inbox replies, board history and bot confirmations

- The **Activity** tab stays open and lists the event even when its details are empty.
- **Owner Inbox** and **Waiting for you** keep showing requests and receipts when a date is missing or invalid. Only the affected time is hidden.
- Mission steps leave out dates outside the supported range. If the finish time is invalid, you can still see a valid start time.

- Owner Inbox keeps your latest edit when you open a linked Work card and return. Clearing the reply also sticks.
- **Changes since last visit** checks that older pages belong to the same board history. If the history changed, choose **Retry** to reload it. Delayed pages respect your reset and leave keyboard focus where you moved it.
- Create with AI leaves conflicting builder choices out of the picker. If a creation reply identifies a different draft or bot, your edits stay open so you can check the same request again.
- The Team room hides ambiguous Captain proposals and leaves a decision unconfirmed when the reply does not match the proposal.

Rebuild Desktop to adopt these fixes. Linux tests used sample boards and simulated bot replies. Bot features require a compatible gateway. Live service and macOS checks remain open.

### Setup recovery and safer updates

- Reopen Desktop to continue an unfinished setup chat. Choose **Run onboarding again** in Settings to start over.
- Desktop can quit while a settings read is stuck. It still waits for pending edits to save and stays open if a save fails.
- On macOS and Windows, the native updater now requires a configured update channel. If an older build lacks channel details, install a verified replacement build manually.
- You can prepare Desktop from a source kit unpacked inside another Git checkout without losing the bundled images.

Rebuild Desktop to adopt these changes. Linux tests covered setup recovery and quitting with delayed replies. Native installer checks used simulated platforms. Packaged macOS and Windows testing remains open.

### Bot model selection, board shortcuts and History retry

- **Create with AI** now tells you when no models are available, even if the connection sends an incomplete list. You can still choose a working model when other entries are unreadable.
- **Draft bot** stays disabled if the model list fails to reload. Choose **Retry** to refresh the list and continue with your goal.

Rebuild Desktop to use these fixes. Linux checks used simulated gateway replies in English and Thai. Native macOS verification is pending.

### Board shortcuts, card updates and History retry

- Press **?** on the Work board to see keyboard shortcuts. Escape returns focus to the control you were using.
- Remove a card from **Recently opened** without changing the board. Screen readers announce why a missing card cannot be opened.
- **Changes since last visit** shows each card once. Expand its earlier updates to see their states and times. If events are missing, the list still says it is incomplete.
- If a chat preview fails to load, choose **Retry** in History to read it again without opening the chat. Focus returns to the preview heading.
- **Create with AI** lets you fill in a missing name. If Desktop cannot identify or read the draft, it asks you to try again before you can confirm.
- Desktop pauses decorative text updates and repeated tip lookups while hidden. A running card updates its clock when the label changes and catches up when you return.

Rebuild Desktop to use these changes. Linux checks used simulated replies, including a failed preview followed by recovery. Native macOS checks are pending.

### Recent cards, board navigation and bot drafts

- In Work, **Recently opened** lets you reopen a card or copy its title or ID. Desktop stores up to eight card titles and IDs per board on this device, across at most fifty lists. Each connection and profile has its own history. Renaming a profile merges its lists and deleting it clears them.
- A card stays available when Desktop has loaded only part of History. If the complete board no longer contains the card, Desktop explains why you cannot open it.
- Use the arrows in an open card or press **Alt+Up** and **Alt+Down** to move through the visible cards in its column. Text fields keep their normal keyboard shortcuts.
- Open **Task actions** and choose **Copy as Markdown** to copy one card with its description and up to five recent comments. A missing or invalid date leaves the comment readable. Check the copied text before sharing it.
- See which filters are active, remove them individually or choose **Clear all**. Current shows how many cards match. The unassigned filter uses the same label as the menu.
- **Create with AI** keeps the draft editable when the gateway leaves out an explanation or a list of adjustments. You still confirm before creating the bot.

Rebuild Desktop to use these changes. Linux checks used simulated board and bot responses, including an app restart. Bot drafts need a compatible gateway. Native macOS checks are pending.

### Background activity and review

- When Desktop is hidden, Team room pauses its regular checks for new messages. Gateway and MCP logs, file browser recovery and Telegram pairing also pause their repeated reads. They resume when you return.
- Time labels for account usage, board cards, agents, scheduled jobs, installation and retries catch up when Desktop becomes visible. A scheduled retry still runs at its chosen time.
- Open cards fetch the last worker output when work finishes. Repeated log checks stop for completed, skipped and archived cards and resume if you reopen the card.
- Captain proposals and Create with AI now use the same **Reasoning effort** label in English and Thai. A broken draft shows a warning while the other proposals remain available.

### Create with AI and Captain proposals

- After you approve or reject a Captain proposal, the decision buttons stay disabled until the list refreshes. This prevents a second click from sending the same decision twice.
- Open **Bots → Bot actions → Create with AI** to draft a bot. Review and edit the draft before confirming. The menu and dialog share one model lookup for the same connection and profile. If loading fails, choose **Retry**.
- An expired draft returns you to your goal and details. A name conflict keeps your edits and focuses **Name**. Desktop explains hourly limits and tells you when it could not confirm creation.
- In the Team room, expand a Captain proposal to check requested tools, model, reasoning effort and instructions in English or Thai. Expanding sends no decision. If the tool list is missing or unreadable, refresh before approving.
- Drafts and proposals have clearer text contrast. Keyboard focus stays in the proposal list after a decision unless you moved elsewhere. Refresh clears the previous notice.

### Copy visible board cards as Markdown

- In Current or History, open **Work actions** and choose **Copy board as Markdown**. The summary includes the board identifier, column counts, card titles, IDs and assignees. Card bodies and comments stay out.
- Filters, collapsed columns and **Show more** determine which cards appear in the summary. When no cards are visible, Desktop suggests what to change and leaves the clipboard alone.
- Titles that start with a heading or list marker stay on one line as ordinary card titles.
- If copying fails, press **Ctrl+C** or **Cmd+C** to copy the selected summary. **Escape** returns focus to Work actions and preserves your card selection. Switching boards clears the summary and discards late clipboard replies.

Linux checks used a simulated board and an isolated clipboard. Check titles and assignees before sharing.

Rebuild Desktop from this kit. Bot creation and proposals require a compatible gateway. The bundled gateway lacks these routes. Linux Desktop tests used simulated replies. Native macOS verification remains pending.

## v0.37.0 — Keyboard review and card notifications

- In Waiting for you, move between requests with **j** and **k** or the arrow keys. Press **Enter** to review a command, then **a** to approve it once or **d** to deny it. Press **u** to undo before the five-second timer expires.
- Desktop ignores repeated keystrokes and keys used to compose text. If the command changes before it can be sent, Desktop cancels the response.
- Open a writable card to turn updates on or off for its Telegram or LINE home channel. Before turning updates on, confirm that everyone in the channel should receive them. Turning them off leaves previous messages in place.
- Desktop checks access again when you confirm and refreshes the setting before allowing another change. If a reply gets lost, check the current setting before trying again.
- Open a card from Running now to see what a bot is working on. A warning appears if a recorded heartbeat is more than two minutes old or the run has passed its time limit.
- Running now pauses updates while the window is hidden and checks again when you return.
- Work per bot shows Ready, Running and Blocked counts. Select a count to see that bot’s matching cards, even from History. You can also choose a status in Filters.
- Each board page keeps its own counts. Close and reopen Work per bot to refresh them. A late reply from a closed panel can no longer replace fresh counts.
- Desktop shows “Notifications paused” when the board’s event stream has been disconnected for 30 seconds. Select the warning to open the board. The warning clears when the stream reconnects.
- Switching boards clears the previous board’s warning. Connections that use polling alone stay quiet.
- The warning and its explanation are available in English, Thai, Japanese and both Chinese translations.

Rebuild Desktop from this kit. Channel updates require a configured home
channel. A compatible gateway supplies channel settings, worker information
and counts. “Notifications paused” describes the connection and cannot
confirm individual alerts. The Linux build and tests passed with simulated
replies. Native macOS and live delivery checks are pending.

### Technical changes

- Fixes: A try-set discard and a pick can no longer both win: the discard marks the set first and a later pick answers 409, and a pick that came first makes the discard answer 409 without archiving its winner. A schedule paused because its room was deleted stays paused (a one-time or repeat-limited schedule is no longer marked completed), the schedule list says why (`paused_reason: "room_gone"`), and resume answers 409 while the room is gone. Creating a schedule no longer holds the cron store lock during an external scheduler's registration call. Contract: docs/pocket-missions.md "Pocket team actions".

- Fixes: Board import also drops crafted tables or views whose names differ only in case from the proposal/try-set tables. A Pocket schedule request with a malformed room now gets a clean refusal instead of a server error, and resuming an expired one-time schedule answers 409. Parallel schedule requests can no longer pass the 10-schedule limit. A schedule whose room was deleted is paused at its next run instead of making cards in that room, and the owner's Pocket can still see, resume or delete it. Discarding a try-set answers 409 "discard again" when an archive fails, and it stops before archiving a way that a pick chose in the meantime.

- Fixes: Relaunch of a worktree card whose project or repo this machine cannot find now stays in the old card's own repo (or is refused with 409), instead of being linked to the project while running on the board's default folder; a finished worktree that was cleaned up still relaunches in its repo. A try-set whose kept way was deleted can be picked again. Deleting a running try-set way stops its worker first. Board import ignores crafted views or indexes named like the proposal/try-set tables. Undecided team proposals older than 14 days are hidden and can no longer be accepted, and older dismissals latch their title.

- Pocket: the owner's Pocket account can now use team ideas, mission schedules, try-sets and post-mortem brief/relaunch for its own rooms (feature `pocket_team_actions: "v1"`). Other accounts are still refused, Desktop/CLI rooms linked to the owner stay read-only from Pocket, and Desktop-made schedules and try-sets stay Desktop-only. New routes for all clients: pause/resume/delete a mission schedule (`/api/plugins/kanban/schedules/{id}/...`), list try-sets (`GET /tries`) and discard a try-set (`POST /tries/{root}/discard`). Contract: docs/pocket-missions.md "Pocket team actions".

- Fixes: deleting one card of a try-set no longer blocks that set or every later try-set on the board (a deleted way counts as finished and cannot win); board export/import no longer carries team proposals or try-sets; a dismissed team proposal also latches its title, a bot whose ideas are dismissed 3 times in a week pauses, each bot may have at most 3 waiting proposals and undecided ones expire after 14 days; Relaunch keeps the project of a dir/scratch card even when the project is only in another profile's projects.db.

- Fixes: a try-set pick that failed part way can be retried (an error while keeping the winner undoes the pick; an error while archiving the other ways is finished by picking the same winner again); Relaunch re-checks the card under the write lock (a card reopened meanwhile gets 409); Relaunch of a worktree card with no project stays in the old card's repo (409 when that repo is gone) instead of the board default.

- Fixes: post-mortem Relaunch now keeps the old card's workspace (a `dir` path; a worktree gets a fresh one), tenant, priority, goal mode and turns, and completion contract, and keeps the project link even when the project is only in the creator profile's projects.db. Clicking Relaunch twice with the same brief for the same bot still returns the first card, but only while that card is live: after it finished, failed or was archived the same brief runs again, and a different bot is always a new relaunch. The 5-relaunch cap now holds under concurrent requests.

- Kanban: bots can suggest next tasks with `kanban_propose`; the owner accepts one (a normal card for the bot the owner names) or dismisses it (never offered again), via `/api/plugins/kanban/proposals` on the Desktop. `/api/plugins/kanban/tries` runs one brief 2-3 ways on idle bots and the owner keeps one result (the others are archived), with a plays/wins hint per bot and model. A scheduled mission's next card names the previous run in its brief. Contracts: docs/pocket-missions.md.

- Kanban: post-mortem Relaunch. `POST /api/plugins/kanban/tasks/{id}/post-mortem/relaunch` (owner on the Desktop) creates a new card from a finished or failed one with the edited brief; the old card is untouched. The link is a gateway-stamped key that bots, the CLI and imports cannot forge; the post-mortem timeline shows `relaunched_as` / `relaunch_of`.

- Fixes: owner mission schedules are booked `ok` on every successful fire (they read as "produced empty response" errors), are stored so an older kit pauses them instead of running a paid agent prompt (`deploy/rollback-schedules.py` pauses them and archives open schedule cards on rollback), cannot be paused, resumed, edited, removed or run by a bot through the `cronjob` tool, and a trigger registration failure on create returns the saved schedule with a warning instead of a 500. A non-Basic account refused while `HERMES_POCKET_OWNER_SUBJECTS` is unset now reads `owner_not_configured` (warned once in the log; was `owner_only` / `permission_denied`): set the variable if your owner signs in with OAuth/OIDC. `GET /api/profiles` gives a non-owner account only `name`, `is_default`, `display_name`. The post-mortem brief no longer spends an hourly slot on a call that returned nothing, caps the card body before redaction, and sends the card fields as one JSON object.

- Kanban: owner mission schedules. `POST/GET /api/plugins/kanban/schedules` (owner on the Desktop only) store a cron job that creates one review-only card per fire, with no model call in the fire: at most one open card per schedule, at most hourly (also after an edit through the cron API or the bot cron tool), a runtime cap is required, at most 10 schedules. Review-only cards (`created_by` `schedule:` or `tries:`) never reach done without the owner: the worker's complete sends them to review, the bot review lane skips them, and other create paths may not use those prefixes. Contract: docs/pocket-missions.md.

- Security: in gated (OAuth/login) mode a signed-in account that is not the owner (the Basic user, or a subject in `HERMES_POCKET_OWNER_SUBJECTS`) now reaches only the Pocket surface: `/api/auth/*`, `GET /api/status`, `GET /api/profiles`, its granted Pocket session list/detail/messages and session rename. Every other `/api/` route answers 403 `owner_only`; console, PTY, event, audio and plugin sockets close with `auth: owner_only`; on `/api/ws` it can call only the forwarded Pocket methods (others: JSON-RPC 4001 `owner_only`). If your dashboard owner signs in with a non-Basic provider, list that subject in `HERMES_POCKET_OWNER_SUBJECTS` before adopting, or the owner is limited the same way. `/api/files/read` is bound to the checked file (409 when it changed) and JSON uploads never write through a link planted at the target name.

- Kanban: task detail carries `block_loop` (as on the board) and `postmortem_state` (`finished`, `failed`, `waiting` or `active`), so the Desktop post-mortem panel uses the gateway's own eligibility.

- Kanban: `POST /api/plugins/kanban/tasks/{id}/post-mortem/brief` returns a model-written post-mortem draft (`{title, body, changes}`) for a finished or failed card from one auxiliary call (the `kanban_decomposer` model settings) on the card's title/body, the part A timeline and the newest run error, each redacted and capped. Nothing is stored. Owner on the Desktop only (the Pocket bearer gets 403), one call in flight per card (409), 10 calls per hour per dashboard process (429). The API-server limiter also keeps its per-peer key fingerprints bounded for peers that are never locked.

- Desktop: the second press of a double-click on Send no longer stops the turn the first press started. The Send button becomes Stop between the presses; a Stop click with `detail > 1` is now ignored. Known limit: a deliberate Stop click at the same spot within the system double-click interval after Send is ignored too; a second click or Esc stops the turn.

- Desktop: a fresh chat's first send keeps Stop on screen while the session is created. The minted slice starts busy when the send holds the composer lock, so a Stop press in that window is no longer lost.

- Security: the API server's failed-key limiter counts only distinct wrong keys per peer (a stale client retrying one old key counts once), never counts requests without an `Authorization` header toward a lock, never locks a peer that authenticated in the last 15 minutes, treats IPv4-mapped loopback and unnamed peers as loopback, and reads `X-Forwarded-For` only from `platforms.api_server.trusted_proxies` / `API_SERVER_TRUSTED_PROXIES`. The Basic dashboard user is always the Pocket owner; `HERMES_POCKET_OWNER_SUBJECTS` adds subjects (JSON or comma form) and a malformed value answers `owner_misconfigured` on `/api/fs`. Gated WebSocket upgrades no longer write a false token failure audit when a later credential succeeds, and an identity-provider outage on one credential no longer stops the next; `HERMES_WS_QUERY_TOKEN=refuse` is documented as gated-mode only. The spot editor re-checks the path right before the rename (a component swapped to a link fails the save with 409) and refuses a link whose target directory is missing. SSH workspaces also refuse the remote user's own credential files (`~/.ssh`, `~/.aws`, `~/.config/gh`, kube, docker, `.netrc`, private keys, `*.pem`) for preview, listing, download and save.

- Security: with an SSH workspace, file preview (`/api/fs/read-text`, `/api/fs/read-data-url`) resolves the remote path first and refuses credential files (`.env`, `auth.json`, `config.yaml`, token directories, also through a symlink) before reading, and the SSH file list hides them like the local list. The spot editor (`POST /api/fs/write-text`) saves only where preview could open the file: inside the locked managed-files root when one is set, never a credential file (403). Local saves use an exclusive temporary file (no predictable name that could already be a symlink) and keep the file's permissions. In gated mode the `/api/fs` routes are owner-only: a verified non-owner dashboard account gets 403. A remote Desktop in OAuth mode needs its subject in `HERMES_POCKET_OWNER_SUBJECTS`.

- Kanban: `GET /api/plugins/kanban/tasks/{id}/post-mortem` returns a read-only timeline of one card (runs, events, outcome counts, state finished / failed / waiting / active, diagnostics signals) as ids, times, enums and counts only; no model call and no error or question text. Owner-only like `/missions?card=`. Contract: docs/pocket-missions.md. The model-written brief and Relaunch are not built yet.

- Security: WebSocket upgrades accept the session token in an `Authorization: Bearer` header, so a token-mode Remote desktop can keep it out of URLs that proxies and access logs record; the old `?token=` still works for one release with a once-per-process deprecation warning (the value is never logged), and `HERMES_WS_QUERY_TOKEN=refuse` turns it off. The API server answers `429` with `Retry-After` after 20 failed API keys from one TCP peer in 60 s (even for the right key, until the window ends) and logs only the first failure and the lock per window; distributed guessing still needs an edge limiter. In this version the Desktop client still sends `?token=`.

- Pocket: attention rules answer `invalid_params` (not an internal error) for a non-string `allow_during_quiet` element, and the gateway itself refuses a non-owner read or write (defense in depth behind the socket owner gate).

- Pocket: the chat feed no longer stops with "Updates stopped" when a reply lands (a turn's revision bump between pinned history pages is now the retryable `stale_transcript`; event polls wait out a publisher's brief lock hold instead of answering `stream_busy`). New owner-only reads/writes: room status (`pocket.authority.read` op `room.status`, `pocket_room_status: "v1"`: running / queued / unknown turns, restart since the client's cursor) and attention rules (`pocket.attention.read|write`, `pocket_attention: "v1"`: notice classes and quiet hours; notice delivery not built yet). `/blocked` reports a block loop as `kind: "block_loop"` with the loop's `block_kind` and `recurrences` (it was overwritten by the inner kind). Verification: unit and route tests only; no tablet proof yet.
- Pocket and Desktop: `/blocked` shows a parent in another room as a fixed hidden card (no status) and never fails with 500 on an oversized card (assignee and session cut to 512 chars, a card that cannot fit is left out with `truncated`); send fate keeps listing a send's cards after `hermes kanban gc`, reports `unknown_reason: null` when the running gateway (not a restart) marked the send unknown, and a message injected during a send's turn no longer stamps that send's id on its cards.
- Pocket and Desktop: new read-only, owner-only `GET /api/plugins/kanban/blocked` lists each waiting card of a board with what it waits on (open parents, question, review, retry limit, block kind, block loop, cooldown, no assignee) and the open cards it blocks, root blockers first; the owner's Pocket bearer sees other rooms' neighbours as hidden. Pocket text sends gain `fate` on `pocket.authority.text.lookup` when the gateway advertises `pocket_send_fate: "v1"` and the app asks for it (`fate: true`; older apps see the old result unchanged): accepted / delivered / done / failed / cancelled / stopped / unknown, the accepted, started and finished times, and the cards that send's Captain turn created. The state database gains three nullable time columns and two triggers on its admission table; an older release ignores them. See [docs/pocket-missions.md](docs/pocket-missions.md).
- Week review: deleting a card (or gc compacting old records) no longer flags every card that leaves a step across that deletion as `review_missing`; only gc-pruned history can hide another card's review request. One card is counted once in `review_missing` (a status-less or out-of-order event before a hole no longer adds it twice).
- Week review / `/talk`: an in-week exit after a hole in that card's history counts in `review_missing` (mission steps whose review request was pruned by gc); deleting the card with the newest comment no longer makes a live `/talk` head answer 400.
- Desktop dashboard: `/talk?since=` marks move past rows the filters drop (a quiet room no longer rescans a growing tail and hits the 3 s deadline), delegations are polled by arrival so a late commit is not skipped, page 1 and `head` share one snapshot, `head` is sealed (no volume leak to a room-scoped bearer; 400 after a dashboard restart or when above the store: reload page 1), and a board with no DB file still returns a `head`. Week review: a card that leaves review this week while its review request sits in a pruned/deleted or older hole is counted in `review_missing` instead of adding 0 s unflagged.
- Desktop dashboard: `GET /api/plugins/kanban/talk` page 1 also returns `head`; `GET /talk?since=<head>` returns only the talk items that arrived after it, oldest first, with a new `head` and `more` (call again while `more`), so a group room can poll for new hand-offs, questions, reviews and comments without re-reading history. Same owner-only gate and room scope; 400 for a foreign `since` or `since` with `cursor`. Kit test `test_desktop_ssh_slot_wait` frame-allocation checks no longer flake when V8 frees an earlier buffer mid-measurement (1 failure in 4 kit runs before).
- Desktop dashboard: `/talk` `decomposed` items name the bot again (recorded at write time; older rows use the event's `root_assignee`); the comment page looks up each comment's recorded assignee for the returned page only. `/usage`: `running` counts every open run, even one started before the window; `failed` uses the real run outcomes (adds `stale`, drops `protocol_violation`); new `other` bucket so `completed + failed + rate_limited + other + running == runs`; `next` is now an opaque cursor that keeps the first page's window (400 `invalid cursor` for a stale, foreign or other-`days` cursor).
- Desktop dashboard: new read-only, owner-only `GET /api/plugins/kanban/usage?board=&days=1..7&limit=&after=` lists per-bot run counts, quota-wall (`rate_limited`) hits and the last hit time from board runs; never tokens, keys, account labels or text. Kanban `commented`/`review_requested`/`blocked` events now record the card's assignee when written, so `/talk` `comment`/`review`/`question` items name who the message went to then (older events: null).
- Desktop dashboard: `GET /api/plugins/kanban/talk` `assign`/`handoff` items name the assignee the event recorded (null when absent), not the card's assignee now; a hand-off's `from` is the creating run's profile; paging marks are `(created_at, id)` like the order, so a clock step back no longer skips items; cursor numbers outside signed 64-bit or non-finite are 400 (was 500); the owner's Pocket bearer no longer sees `from_card_id`/`from` of a creator card in another room.
- Desktop dashboard: new read-only `GET /api/plugins/kanban/talk?board=&limit=1..100&cursor=` lists the bot-to-bot talk of one board, newest first: Kanban comments (author, card, `size_chars`; never the text), claim-verified hand-offs (`created` with a creator that passes the mission rule; a forged creator is never shown), `decomposed`, `assigned`, `review_requested` and `blocked` events, and delegations of the dashboard's own profile (origin room and state; never the goal, context or result). Paged by an opaque `next` cursor. Owner-only with the same rule as `/missions`: any other account gets 403; the owner's Pocket bearer sees only its own rooms' cards and delegations. No UI uses it yet.
- "Changes since your last visit": the visit now reads only the `deleted`/`pruned` records above the page it shows, keeps only the ids that page needs, and ignores a record over 16 KB (no record gc or a deletion writes is that large, so a padded record from an edited archive cannot hide a real gap or slow every visit). A second compaction by `hermes kanban gc` carries the earlier record's `compacted` count instead of counting its listed record rows.
- Kanban event cleanup: `gc_events` now leaves `pruned` events listing the event ids it removed, `payload {"event_ids": [...]}` (at most 500 ids per event), written in the same transaction after the deletes and owned by the board (`task_id` empty, never a card), so nothing later removes them. "Changes since your last visit" can read a pruned hole like a deleted one (reader: `kind IN ('deleted','pruned')`) instead of a history gap. The cleanup count it returns is unchanged (events deleted). A cleanup that removes nothing writes nothing. Verified by unit tests and a cross-check with the board history reader only.
- Kanban delete: deleting a card (`kanban` delete, dashboard delete, or the CLI purge of an archived card) now leaves one `deleted` event on that card id, `payload {"event_ids": [...]}` with every event id it removed, written in the same transaction after the deletes. "Changes since your last visit" can then read the hole as a deletion instead of a history gap. Event cleanup never prunes this record (it only prunes events of cards that still exist). Verified by unit tests only.
- Pocket: the account socket now re-reads the gateway state at most every 2 s, so a gateway that stops after Pocket connected answers `5033` from then on, and one that comes back lets the session verbs run again, without a reconnect. This replaces the "keeps that state until Pocket reconnects" limit below. Verified by unit tests only.
- Kanban: a `block_loop_detected` event whose `kind` is a list or object (for example from an edited board archive) reads as an unknown loop kind instead of raising `TypeError` in the board view, `kanban list --json`, `--status triage` and `kanban show`.
- Kanban unblock: only the literal placeholder `<answer>` (any case) counts as no answer; a real answer written in angle brackets, such as `<use the staging db>`, is kept.
- Kanban board import: an archive's `consecutive_failures` lands only as an integer from 0 to 1000 (else 0), and `max_retries` only as an integer from 0 to 1000 (else unset, so the board default applies).
- Pocket (gateway stopped): a Pocket account socket opened on the dashboard while no gateway is ready now answers JSON-RPC `5033` with `data.reason: "unavailable"` for the session verbs it used to run in-process (`session.active_list`, `session.resume`, `session.activate`, ...). Before, those refused the room as `4031`, which Pocket showed as an AUTH error. Forwarded `pocket.*` reads keep `5001 owner_unreachable`; the scoped issuer keeps HTTP 503 `unavailable`; a bad credential still closes the socket `4401` / answers HTTP 401 and never triggers the gateway lookup. The socket keeps that state until Pocket reconnects. Verified by unit tests only.
- Kanban retry counter: a timed-out, crashed or reclaimed card that the owner blocked, finished or skipped in the same moment keeps its failure count and last error (the counter update now has the same status guard as the retry-limit stop).
- Desktop/TUI chat (goal follow-up, auto-continue after an interrupted turn, Kanban card notices): a chained turn now shows one `message.start`, not two, and a Kanban notice the session refuses no longer leaves an orphaned start. `_run_prompt_submit` is the one emitter, after admission, with the same diagnostic mute rule. Verified by unit tests only (no live client check).
- Tests: a goal follow-up or auto-continue kickoff refused at admission shows no `message.start`.
- Kanban retry limit: when a timed-out or reclaimed card reaches its retry limit after it already left the retry loop (for example the owner blocked it with a question in that moment), the dispatcher no longer writes a `gave_up` stop over it. The card keeps its own block, so it stays in Needs owner with the open question instead of reading "Retries stopped". An ordinary trip is unchanged.
- Kanban watchers and CLI (copy-paste safety): a needs-input ping now ends with `hermes kanban unblock <id> --reason '<answer>'` (single quotes, so a pasted answer with `$VAR` or backticks stays literal in bash). The board pin rewrites only that appended command, never the worker's reason, and backticks in the reason are shown as `'`. `kanban unblock --reason '<answer>'` pasted unchanged counts as no answer (the no-answer warning shows, no comment is recorded). A skipped card keeps its watcher subscription while a Todo card still waits behind it (the skip can be restored); it ages out only once none is left.
- Mission view (Pocket Home rail, Mission detail, Desktop Local Home): a step the retry limit stopped (newest stop `gave_up`) now reads `waiting: "blocked"` with a new `retry_stopped: true` flag, instead of the `needs_input` kind left on the card by an earlier, answered question, so it no longer shows as an open question. Matches the board's needs-owner rule. Older clients ignore the new flag.
- Kanban watchers: subscriptions on a skipped card now age out on the same clock as Done and Blocked cards (`kanban.done_sub_retention_days`, default 30 days with no new event on the card). Before, a skipped card's watcher rows stayed forever and were re-read on every notifier tick. A card skipped inside the window, or one with any newer event, keeps its subscription.
- Kanban watchers: a skip older than 10 minutes when the watcher first reads it stays silent (the watcher still moves past it), so skips made before this update do not arrive as a burst of old pings. A watcher that was offline for more than 10 minutes also misses that skip ping; skips never wake anyone. Dashboard: dragging a done card back to Todo, Ready or Triage now clears its completion time, so a later archive no longer counts it as a completed mission step.
- Kanban watchers: when a card is skipped (from the dashboard board or from Pocket), the channels that watch it now get one ping: `⏭ Kanban <id> → skipped · from=<previous status> via=pocket|board`. It never wakes the creator's agent. For Desktop/Pocket (TUI) subscriptions it is sent as a `status.update` status line, not a new model turn. The Pocket audit fields (actor hash, intent id) are never printed.
- Mission view (Pocket Mission detail, Local Home missions): a step archived before the skip migration (`legacy_pre_skip`) with a completion time now counts as completed, matching the board's step progress (one shared rule). Before, it counted as released.
- Local Home and the board: a step archived before the skip migration (`legacy_pre_skip`) that has a completion time now counts as finished, as the dependency rules already do. Before, such a parent kept reading "Partly done". A legacy archived step with no completion time still counts as open.
- Local Home and the board: a parent card's step progress now counts a skipped step, and a done or skipped step that was archived later, as finished. Before, such a parent read "Partly done" forever. A step archived unfinished still counts as open.
- Desktop card warnings: a skipped card no longer shows the repeated-failure or repeated-crash warning (a skip ends no run, so its old streak is history, as for done and archived cards).
- Pocket chats list: in a profile where the owner link does not apply (not the launch profile and not listed in `HERMES_POCKET_LINK_LOCAL_PROFILES`), another local owner's Desktop/CLI room is no longer listed. Before, it was listed without a tag and opening it answered "Session project context unavailable" (503). The list now matches Board, Search and the Home rail. Your own rooms are unchanged.
- Pocket owner link: the same profile rule now applies to every Pocket reader. Board, Bots, Search, card history, the Home mission rail and the chats list (room tag, "no project" for a room with no folder) show another local owner's Desktop/CLI room of the signed-in profile only when that profile is the launch profile (the gateway's or the dashboard's) or is listed in `HERMES_POCKET_LINK_LOCAL_PROFILES`. Before, a linked room in an unlisted profile could show on Board without opening in Mission detail. With `["default"]` on a `default`-launched host nothing changes. Your own rooms are unchanged.
- Pocket owner link: Mission detail and cost for a linked Desktop/CLI room now need that room's profile to be the gateway's launch profile or listed in `HERMES_POCKET_LINK_LOCAL_PROFILES` (checked when the ticket is issued and again on every read). Before, any profile the gateway served was accepted. Your own Pocket rooms are unchanged.
- Pocket owner link: Mission detail, cost and the Home rail now include linked Desktop/CLI rooms that have no working folder (they read as "no project"; read grants only, never the owner's own rooms or card actions). With the user link inside one profile, such rooms also open from the chats list. Linked chat rows carry a message count and last activity time, so empty "Untitled chat" rooms can be told apart.
- Pocket owner link across profiles: every linked Desktop/CLI room opens in Pocket now. A linked room with no working folder (most Desktop and CLI rooms) reads as "no project" on the chats list and on room detail; before, the list marked it unknown and detail answered 503, so only rooms with a folder opened.
- Owner link variables (`HERMES_POCKET_LINK_LOCAL_USERS`, `HERMES_POCKET_LINK_LOCAL_PROFILES`) also take a comma list without quotes (`uid:1000,local:unowned`). Use it in systemd drop-ins: a JSON value there made Desktop's gateway Stop and Start fail with "Could not confirm the request".
- Local Home: after "Show more" on the missions list, keyboard focus moves to the first newly shown mission again (it stayed on the page after the pager was centred).
- Pocket owner link across profiles, off by default. With `HERMES_POCKET_LINK_LOCAL_PROFILES` (for example `["default"]`) set next to `HERMES_POCKET_LINK_LOCAL_USERS` on the gateway and the dashboard, the Pocket owner signed into one profile (for example `tester`) also sees the linked Desktop/CLI rooms of the named profiles on Chats, Board, Bots, Search, card history, the Home mission rail and Local Home's missions route. Those rows carry `room_tag` and `room_profile`; Chats rows open read-only (room detail and messages); sending, room edits and card actions stay refused. Non-owner accounts and other accounts' rooms in the linked profile never appear. See [owner link across profiles](docs/pocket-missions.md#across-profiles-off-by-default).
- The kit uses Claude by default. The default team (`examples/team.small.json`) is five Claude profiles; in the full team the Claude twin is preferred for every family and the planner (`legion-strategist`) is a Claude profile. The six Web lanes are retired: they stay registered so existing profiles and bundles still validate, but rank below every native twin, and the Captain and role-routing texts no longer suggest them. Hermes' built-in MoA default uses `claude-sonnet-5-5` for the Codex reference slot and the aggregator, and prompt suggestions no longer fall back to a Codex subscription. Installed profiles are not changed; Codex stays available as an opt-in provider. See [default providers](docs/bot-roles.md#default-providers).
- Pocket owner link: linked Desktop/CLI rooms no longer include delegated subagent runs (they inherit the Desktop or CLI source with no owner) or sessions first created by kanban, tool, oneshot, subagent or cron runs.
- Pocket can show Desktop and CLI rooms, behind a flag that is off by default. With `HERMES_POCKET_LINK_LOCAL_USERS` set on both the gateway and the dashboard (for example `["uid:1000","local:unowned"]`), the Pocket owner's Board, Bots, Search, card history, Home mission rail, Mission detail and the Pocket view of Local Home's missions route also list rooms owned by those local users; such rows carry `room_tag` ("desktop", "cli" or "local"). Linked rooms are read-only from Pocket: sending, card actions and owner decisions still need a room the account owns. Non-owner accounts never see linked rooms. The Pocket chats list (`/api/sessions?pocket_context=true`) also tags local rooms.
- Pocket missions follow-ups: archiving old done or skipped cards no longer brings them back onto Pocket Home or Local Home; only cards archived before they finished stay for the seven-day window. Live, waiting and stuck missions now always list ahead of finished ones, so finished work cannot push a running mission off the capped rail. A Pocket release file whose text holds control, bidi-format or lone surrogate characters is now left out on its own instead of breaking the update manifest for every release.
- The Local updater verifies launchd shutdown on macOS and systemd shutdown on Linux before handing off the gateway reservation.
- The Local Desktop updater can verify and release a gateway reservation through its native controller.
- The Local Desktop updater has a reservation helper that blocks gateway startup during recovery work.
- Pocket Home and Local Home keep a mission that was archived before it finished for the seven-day window, shown as finished with released steps; before, it disappeared as soon as its cards were archived.
- The Local Desktop update installer can refresh its rollback snapshot while an exclusive writer hold is active.
- The Local Desktop update installer keeps the prepared candidate and its pre-switch snapshot in one private transaction.
- The Local Desktop update installer has a helper to take a private rollback snapshot while the old database stays open.
- Pocket's update sheet can show the release date and the full release notes. A release file may add `releasedAt` (`YYYY-MM-DD`) and `releaseNotes` (up to 40 lines); older Pocket builds ignore them.

- Pocket missions follow-ups: within one Captain chat turn, cards created without parents now stay in the turn's mission and take its project even after an earlier card of the turn joined a project mission. `kanban_create` no longer accepts a `session_id` argument; a card's room comes only from the chat session (or the worker's own card), so another room's agent cannot plant a card that this room inherits a project from. A step that went back to review through unblock or promote keeps its `asked_at`. Local Home's missions route answers 503 instead of 500 for a hand-edited board with non-numeric times.

- Pocket missions follow-ups: a chat card or `kanban_continue` card created with no project inside a project card's mission now takes that card's project (same room only), so it stays in the mission instead of splitting off. A chat card whose mission root is in another project starts its own mission, so it is no longer hidden. Mission members that are Asking (blocked or in review) carry `asked_at`, the time they entered that state, in `pocket.missions.read`, `pocket.mission.view` and Local Home's `GET /api/plugins/kanban/missions`.

- Pocket missions follow-ups: a message queued while the Captain is busy starts its own mission instead of joining the previous message's. A chat card of another project no longer joins the turn's mission (where it could not be shown); it starts its own. Replaying an existing card by its idempotency key no longer makes that card the turn's mission root.

- New Captain chat missions show their steps. Cards the room's chat creates in one turn without naming parents now join the first card of that turn, so a fan-out reads as one mission in Pocket and Local Home. Workers, delegated agents, API-server turns, the CLI and the dashboard still cannot add cards to a chat mission. Older missions are unchanged.

- Pocket and Local Home show real mission steps. A mission is its root card plus the cards the dispatcher decomposed from it, the cards its own runs created, and, for new work, the cards the room's chat (Captain) created after it. Each step shows its stage, class, assignee, waiting state and timing; forged or foreign cards never appear. Cards without a project are board-level and show in project rooms marked unscoped. Pocket reads `pocket.missions.read`, `pocket.mission.view` and `pocket.mission.usage`; Local Home reads `GET /api/plugins/kanban/missions`. Older finished missions may still say "Steps unknown". An opt-in usage ledger (`HERMES_USAGE_LEDGER=capture`) records per-run usage with honest completeness, and an authenticated Pocket update channel serves APK releases from a local directory. A worker's card joins its mission only when the worker holds that card's live claim, so a terminal cannot plant cards in another room's mission; inside a worker run `hermes kanban create` records the worker profile and refuses `--created-by`. Outside a run, `--created-by` now defaults to the active profile instead of `user`. Idempotency keys starting `role-step:` or `role-replan:` are reserved for role plans, and `tenant` is limited to 256 characters. The board gains a small index for mission reads, built once on the first connect after adoption. Old event pruning keeps only a card's mission link, not its workspace, branch or tenant. On Local Home linked-task progress wins over a one-card mission, and account bearers see only their own rooms. A worker now proves its claim with a secret per-run token that never appears in events or `show`; Pocket missions, usage, cost and updates answer only the owner (Basic login, or `HERMES_POCKET_OWNER_SUBJECTS` for other sign-in providers); too many links on a mission flag it instead of hiding it, and never hide a stuck or waiting step. Boards created before the token existed keep running card workers: the column is added on first open. Codex-runtime workers' cards join their mission again. Local Home missions are owner-only for remote dashboard accounts. With the usage ledger on, a run sealed early (still running past two days) is read from observed totals, not the partial ledger. See [docs/pocket-missions.md](docs/pocket-missions.md).

- On Linux, the Desktop window reconnects after Start gateway even when the host is slow to start the `hermes` command during a held stop.

- Pocket missions follow-ups: the owner-only gate on missions, usage and cost now applies to every remote account WebSocket, with or without a subprotocol. A toolset change no longer hides lost usage capture when the opt-in usage ledger is on. Codex shell commands no longer receive the worker's claim token. A blank plan id in a room-chat `kanban_create` no longer splits the card from its parent's mission.

- The Local Desktop update installer can hand the verified archive to the staging helper and cancel it safely before activation.
- The new Local Desktop updater can unpack a verified source kit in private staging and check it before handoff.
- The new Local Desktop updater can check a staged kit against the signed inventory.
- The new Local Desktop updater verifies the exact archive handed to the installer.
- Added signed release manifest checks for the new Local Desktop updater.
- Added the Desktop update panel and Settings page for installs with the new Local updater.
- Fresh Focus chats offer three editable prompt suggestions.
- Split chat panes use consistent 32-pixel title rows.
- Compact chats keep the transcript above the message editor as the draft grows.
- Inline chat charts cap at 560 pixels and fit narrower conversations.
- Settings uses an icon-only configuration actions button with a tooltip, an accessible name, and a visible keyboard focus outline.
- Typography uses short Zoom and Text size labels and explains which parts of the app each setting resizes.
- Settings Search uses one search row with a Back arrow that opens the full command palette.
- Settings organizes both the sidebar and the compact menu into General, Connections, Security, and Advanced.
- Gateway Settings keeps Save and reconnect as the main action. Its arrow opens Save for next restart, and Local write errors stay beside the controls.
- Gateway Settings keeps the Keychain switch beside its label, with the same storage explanation underneath.
- Gateway Settings has a single Open logs row. Searching for Diagnostics takes keyboard focus directly to the button.
- History names other profiles and labels both chats when they share a title across profiles.
- History shows a spinner during saved-message search and a profile count you can open to see which profiles were skipped.
- History hides the Pinned section when there are no pinned chats.
- Preview saved chat messages alongside the History list on wide windows or in a full-width view on narrow windows.
- History keeps one heading while you switch between the Chats and Projects tabs.
- Keyboard focus outlines the whole Files row and still marks the Remove or Restore button when it is active.
- Collection previews open in a right-side drawer with Edit page and Close controls in the header.
- Open the selected collection’s Trash from the Files sidebar to find and restore removed items.
- Files collections use compact rows. Remove appears on hover or keyboard focus and stays visible on touch devices.
- Use one Add menu in Files to create collections and add pages or files.
- Files has simpler headings and shows a lock on owner-only collections.
- Reconnect to Local Hermes directly from an open Work card when the gateway goes offline.
- The Work drawer status chip frees up space. Copy the full card ID from Task actions.
- Work card Activity shows a step-by-step timeline of recorded events.
- The Work card drawer groups properties in a compact icon grid and hides empty fields.
- Open the Work overflow menu to show or hide Orchestration settings.
- Work shows a preview of the board layout during its first load and keeps available cards visible while updating.
- Work cards show installed Local pets, compact run times, and a dot for raised priority. Copy task IDs from the card drawer.
- Work shows Running, Ready, and Blocked counts in tiles. Use the question mark to reopen board help.
- Work puts the board picker and three view icons in one header. Open the board menu for History.
- Current Work groups empty columns behind a single control and reveals them when you drag a card. Current Work and History each show their total once.

- The compact Settings menu uses available width for localized view names.

- Type a view name in the compact Settings menu without opening Search.

- Read long view names in the compact Settings menu.

- Read Settings view labels in the narrow titlebar at high zoom, with two lines for longer names. The Actions menu stays inside the window.

- Read full provider card names in API keys at high zoom.

- Press Tab once to reach the provider key selected in Search.

- Read Settings field and credential names, context, and section headings in Search at high zoom.

- Find provider keys by their environment variable names in global Search and Settings Search.

- Open chat from a Local approval moves keyboard focus to the matching request for review.
- Pending Local approvals show each bot’s installed pet beside its name when the profile match is exact.
- Local approvals show the agent’s current iteration when the running turn reports it.
- Local approvals show the linked Work card’s title when the card still matches the active run.
- Local approvals show a bot’s configured role beside its task context when the profile match is current and unique.
- Approval descriptions follow the dialog body text size and line spacing.
- You can select approval command text across wrapped lines in the inbox.
- Approval commands use the dialog body text size and keep their fixed-width formatting.
- The approval sheet shows requests closer to its title, with connection context available to screen readers.
- Pending requests and recent Pocket decisions show ages in the selected Hermes language.
- Pending approvals show a title or goal when available. Copy card ID is in the approval’s actions menu.
- Bot Monitor’s Table groups activity and usage into five columns and marks missing values with an em dash.
- Switch Bot Monitor to Team to see roles, status, and worker progress on cards. Open a card for recorded tokens, cost, and model.
- Clicking a Bot Monitor row opens its chat. Open chat stays available on the keyboard.
- Bot Monitor keeps keyboard focus on status filters when window size or zoom switches between chips and the compact picker.
- Bot Monitor shows how many searched rows match each status filter, including in the compact picker.
- The Local inbox bell stays in Device & profile on Bots, Chat and Work.
- Manual roster refresh is available from Bot actions. Periodic updates continue while the view is open.
- The Bots header keeps New bot primary and groups team management and group chat in the adjacent menu.
- Bot Monitor reports show their source, bot profile and capture time together, with retained reports marked.
- Bot Monitor shows its search and filters sooner. Open Details for the bot count and explanations of reported activity and usage.
- Bot Monitor uses a compact status picker at very high zoom so all five choices remain reachable.
- Model settings keeps a refused API key masked and shows the error beside the field. A corrected retry prepares the model selection for Apply.
- During provider setup, a refused API key stays masked and ready to retry, with a message at the password field.
- Edit API keys at high zoom with a full-width field when space is tight and Save and Remove controls that stay inside the card.
- API-key save errors appear at the password field and keep the draft available for a retry.
- Account removal errors are announced and return lost keyboard focus to Cancel. Tab reaches the retry action.
- Accounts shows confirmation after removing an account and returns keyboard focus to the Accounts heading.
- Canceling account removal returns keyboard focus to the Remove button.
- Connected account names and status wrap at high zoom, and Accounts fits without sideways scrolling.
- In Accounts, open Other providers and press Tab to reach the first provider.
- API Keys keeps keyboard focus on the selected profile while its keys load. Unsaved drafts clear when you switch profiles.
- Find and open Custom Endpoints from either global Search or Settings Search. Page names and breadcrumbs wrap. API Mode choices, form actions, and saved endpoint card controls stay visible at high zoom. Canceling deletion returns focus to Delete. New Endpoint and saved endpoint cards take you to the Name field. Test and Save results appear beside the form controls. Use changes to Active on the selected card and keeps keyboard focus. Confirmed deletion shows its result before returning focus to the endpoint list. Profile switches keep keyboard focus on the selected profile, and long names wrap at high zoom.

- Find the same configuration field again in Settings Search and it flashes each time.

- Keep typing in reopened Settings Search while an earlier result finishes scrolling into view.

- Open Gateways from Search with the keyboard, then press Escape to return to Search.

- Close the last saved chat with Cmd+W or Ctrl+W and keep using the rail button you were on.

- Close a saved chat tab with Cmd+W or Ctrl+W and keep typing in the draft underneath.

- Close a tab above the primary saved chat with Cmd+W or Ctrl+W and keep typing in its editor.

- Close a saved chat with Cmd+W or Ctrl+W and keep typing in the neighboring chat that appears.

- Close a saved chat with Cmd+W or Ctrl+W. If Work returns, typing starts in Filter cards.

- If a saved chat opened with the keyboard fails to load, press Enter on the focused Retry button.

- Open a saved message with the keyboard and keep focus in its tab while the chat loads.

- On Work, open Search with Cmd+K or Ctrl+K. Press the shortcut again or press Escape from the Search root to return to the control you were using.

- Press Escape to close Search on Home or Work and return keyboard focus to the Search button that opened it.

- Search shows saved-chat actions on their own when command search has no matches.

- See highlighted saved-message matches in narrow Search results, even when a long excerpt comes before the match.

- Read the full Search all saved chats action at high zoom, even when the search term is long.

- Return keyboard focus to the Work button that opened New task when you cancel or press Escape.

- Search and scroll Local Bots at high zoom. The compact header keeps Monitor, team actions, and Refresh within reach of the roster.

- Reach Chat history search without scrolling at high zoom. History only shows Pinned when it has pinned chats.

- Scroll through Local Files at high zoom without horizontal clipping. Collection navigation, search, and previews stay reachable.

- Scroll the Local Work board at high zoom to reach cards below its controls.

- Use the Local Rooms list and composer at high zoom. Room actions use compact icons, and long names stay available from their tooltips.

- Use Local Settings at high zoom without the section picker, Actions, Search, and Close overlapping. Actions uses an icon at the tightest widths.

- Read the full Chat caption in French and the Local connection status in narrow, zoomed windows. At the tightest widths, switch between Wide and Focus from Device & profile.

- See a bot’s pet beside its linked step on Local Home when its portrait is available in Team pets.

- See a preview of linked step names and their status on Local Home, including completed steps.

- Start a new mission from Local Home. Work opens its Triage form for the board you were viewing.

- See how many bots were working at the selected board’s last update on Local Home. Each bot counts once.

- See how many missions are active or stuck on the selected board at the top of Local Home.

- See today’s completed-task count for the selected board at the top of Local Home.

- See seven days of completed tasks for the selected board on Local Home.

- See assigned Team pets on Local Home, even with desktop Characters off.

- See linked-task completion on Local Home mission cards. Missions without step data show Steps unknown.

- Undo a Local Home approval or denial while the response is pending. Desktop checks that the request is still current before sending.

- Open the Local Inbox from a compact header bell or from Waiting for you on Home.

- Local Desktop opens Home by default. Turn on Reopen Last Chat on Launch in Appearance to resume your last chat or page.

- Open All features from Search (Ctrl+K or ⌘K), including in narrow Local Desktop windows.

- Switch between Wide and Focus from the Local Chat header, even in a narrow window.

- Open the work summary from Activity on Local Home. Closing it returns keyboard focus to the All button.

- Find chat files and shared collections under Files. Existing Hub links and searches still open the same store.

- In Local Chat, New chat sits beside the tabs and opens an empty tab while keeping your current draft.

- Review the exact command and approve once or deny eligible Local requests from the Home panel.

- Local Home shows questions and approvals under Waiting for you. Open Inbox to review and answer them without leaving Home.

- The Local Home icon shows how many owner requests are waiting while you work elsewhere. The badge clears when you open Home or answer the last request.

- Local Home lists current missions. Filter by Working, Stuck, or Asking and open a card in Work. Home shows linked-task progress when available.

- The Local navigation rail opens Home with live Work board counts and shortcuts to Work and Catch up.

- Long room names fit the Rooms list in narrow windows, and room titles and member names wrap inside the workspace.

- Escape dismisses Settings Search and returns focus to the control that opened it. Settings stays on the current page. The Back icon stays visible at high zoom.

- In narrow Settings windows, Search sits below the navigation row so the section picker, Actions and Close remain easy to click.

- Local Gateway status in Settings and the chat toolbar shows how many peer and Pocket account connections are open on the gateway listener. Reopen the status menu or refresh Settings for a new count.

- Stable overlay layer (`patches/stable-overlay/`, applied after stable-full): the Pocket server ports the Pocket app uses (pets, card actions, cost read, scoped issuer and their canonical base) beside the stable-full Pocket RPC surface, Linux Desktop Start/Stop/Restart of the kit gateway user unit, and a Legion update identity that never falls back to upstream. [Overlay notes](docs/stable-overlay.md), [Linux install route](docs/linux-install-update.md).

## v0.36.1 — Clearer time and size labels

- Relative dates and the last update time now switch units when rounding reaches a minute, an hour or a day.
- Agent runs, tool calls and installation steps carry rounded seconds into minutes. A step that takes just under two minutes now reads “2m 0s” instead of “1m 60s”.
- File previews, pasted text and memory usage switch to megabytes when rounding reaches 1,024 kilobytes. File previews and download speeds drop the extra decimal when a value rounds to ten.
- Model downloads now show “1 min” as the estimate reaches a minute and “1.0 GB/s” as the speed reaches a gigabyte per second.

Rebuild Desktop from this kit to see the changes. The standalone installer
needs a separate rebuild. These fixes affect labels only. Linux Desktop tests
and build checks passed, along with the installer timer tests. Native macOS
checks are still pending.

## v0.36.0 — Owner Inbox and Work Cards

Answer waiting bots from one inbox on the active connection, then open the
linked chat or Work card. Work flags recorded path overlaps and shows earlier
revision rounds, available text diffs, and usage for reviewed results. Accounts
shows the active profile's provider. Chat retains eligible unsent text, and
saved-message search can reopen older conversations. Local reconnect is
available in place, SSH status explains known waiting and unavailable states,
and Mermaid renders offline. Keyboard and narrow-window fixes span Inbox,
Work, Bots, Settings, chat, and previews. Apply the source kit to a separate
Local build. [Release notes and Mac fixture screenshots](docs/release-notes-v0.36.0.md).

## v0.35.0 — Desktop Characters

Turn **Characters** on and choose Small, Medium or Large from the Desktop
title bar or the macOS menu bar. Active bots and workers can appear on a
transparent desktop overlay, walk independently and show activity and latest
output. Existing mascot settings migrate per profile and installed packs stay
available. Use **Refresh Characters** or **Bots → Monitor → Refresh** to
recover from a temporary sprite read failure. Background roster refreshes
leave failed sprites alone. Five characters met the steady-state Mac fixture
budget. The first walking sample briefly exceeded the CPU target. Apply the
source kit to a separate Local build. [Release notes, fixture screenshots and platform limits](docs/release-notes-v0.35.0.md).

## v0.34.0 — Bot Monitor

**Bots → Monitor** brings bot/worker activity into one searchable, sortable table:
task/step, elapsed time, recorded tokens/model/cost, latest recorded issues and
source-qualified chat/report actions. Missing facts stay unavailable; stored bot
usage and workers stay separate. Reports show saved outcomes and bounded excerpts.
Short windows keep rows and keyboard actions reachable, model labels stay readable,
and closing reports restores focus. Failed roster reads retain a labelled stale
snapshot and disable Open until recovery. Apply the consolidated source kit and
rebuild Desktop; no daily-app adoption is included. Native Local progress,
Completed/Error/Stopped reports, recovery and existing canonical reopening pass
in separate scoped runs. Recorded-issue observations retain their failed trial's
completion boundary. Agent-desktop remains unfinished opt-in work. The source inventory
was prepared separately from publication.
[Evidence, before/after captures and limits](docs/release-notes-v0.34.0.md).

## v0.33.8 — Keep attachment size edits when closing Settings

In **Settings → Chat → Attachments**, pressing Escape after editing Max preview /
image load size now saves the focused draft before closing Settings. Previously
the edit could disappear, leaving the old limit. Enter, moving focus, normalization
and IME handling retain their existing rules. The limit belongs to this device;
it is shared across profiles. Apply the source kit and rebuild Desktop. Native
Local before/after and fresh-process readback pass; actual attachment rejection,
uploads and crash durability remain unverified. [Checks and limits](docs/release-notes-v0.33.8.md).

## v0.33.7 — Report group membership save failures

Per-Bot Manage groups now warns when Hermes explicitly fails to save a membership.
The change stays visible on this device; Retry repeats it when requested. Failed
joins keep their name, and overlapping changes wait. Older gateways keep the
existing local fallback. Apply the consolidated source kit and rebuild Desktop.
Native denied-save/recovery and fresh-process membership readback pass locally;
cross-device sync and canonical room membership editing are not established.
[Checks and limits](docs/release-notes-v0.33.7.md).

## v0.33.6 — Announce compact bot work correctly

Compact bot buttons and name tooltips now say Working when an available bot has
eligible work, instead of saying Ready during a running task. When work clears,
the existing connection status returns. Unavailable sources keep their status;
conversation previews and click destinations stay intact. Apply the consolidated
stable source kit and rebuild Desktop. [Checks and limits](docs/release-notes-v0.33.6.md).

## v0.33.5 — Keep list edits when closing Settings

Pressing Escape after editing a comma-separated list now saves it before closing
Settings. Previously that focused draft could disappear. Enter and moving focus
retain their existing behavior; empty entries and trailing commas use the same
parser. Apply the source kit and rebuild Desktop. Lost edits from an older build
are not recovered. Native Local before/after disk and reopen checks pass; the
after cohort required one Reload before the test, so cold startup remains open.
[Checks and limits](docs/release-notes-v0.33.5.md).

## v0.33.4 — Nudge compression ratios precisely

Compression Threshold and Compression Target arrows now move by 0.01, one
percentage point, instead of jumping by 1. For example, increasing 0.50 becomes
0.51. Count and timeout controls keep their existing whole-unit steps. Apply the
source kit and rebuild Desktop. Existing saved values are not rewritten; correct
an earlier mistaken ratio by typing its intended value.

[Checks and limits](docs/release-notes-v0.33.4.md).

## v0.33.3 — Scope Settings config actions

Export and Reset use the profile shown under **Applies to**. The target is kept
for the whole action, even if the selection changes while a read or confirmation
is pending. Reset names that profile before confirmation and reports a refused
save as failure. Apply the source kit and rebuild Desktop.

Native Local before/after exports, a named Reset dialog and Cancel passed;
config bytes remained unchanged. Reset writes and selection races are covered
offline only. [Checks and limits](docs/release-notes-v0.33.3.md).

## v0.33.2 — Keep untouched settings visible after import

Partial config imports preserve untouched fields on screen, including switches
and budgets. Repeating an import no longer requires reopening Settings to see
correct values. A file read superseded by an edit or leaving the view is discarded;
import again to apply it. Apply the source kit and rebuild Desktop.

Native Local first/repeated imports, next field edit, sparse disk readback and
Settings reopen passed. No native writer or backend change.
[Checks and limits](docs/release-notes-v0.33.2.md).

## v0.33.1 — Confirm config imports after saving

Settings says **Config imported** after the current native save succeeds.
Cancelling toolset removal or failing to save no longer reports success.
Non-object JSON is refused before editing. Restore write access and import again
after a save failure. Apply the source kit and rebuild Desktop.

Native Local cancellation, real permission refusal, retry, disk readback and
Settings reopen passed. Partial imports can still temporarily show omitted fields
as empty until reopen; their disk values remain preserved.
[Checks and limits](docs/release-notes-v0.33.1.md).

## v0.33.0 — See parallel bot work

Full Bots cards list recent observed workers with their own titles and progress.
The activity count and Working status share the same eligibility rule; stopping
the newest worker keeps an older active sibling visible. Compact rows keep one
stamp and add a count for multiple observations. Conversation previews stay separate.

Apply the source kit to the gateway and Desktop, restart the updated gateway,
and rebuild Desktop. Native Local before/after Send, Stop A, B heartbeat,
completion and parent delivery passed using controlled loopback replies.
Counts are bounded observations, not a process census.
[Checks and limits](docs/release-notes-v0.33.0.md).

## v0.32.0 — Read and enlarge chat charts

Click a chart to enlarge it with the house pan/zoom viewer. Open **Details** to
read full category and series names, units and unrounded parsed values, including
zero and negatives. Dense axes show fewer labels; every category remains in the
table. Details mounts its table only while open. Close or Escape returns to Chat.

Apply the source kit and rebuild Desktop. The native Local report workflow
covers Markdown table, chart and Mermaid together using controlled loopback
content. Number precision already lost during parsing cannot be recovered.
[Checks and limits](docs/release-notes-v0.32.0.md).

## v0.31.1 — Keep same-goal delegation cards separate

Two delegated calls with the same task name now show their own native child.
Stopping one leaves the other card running until that child completes. A missing
advertised child stays unknown instead of borrowing another child's outcome.
Apply the source kit and rebuild Desktop; older receipts without child IDs keep
their existing matching behavior.

Fresh native Local before/after runs reproduced both cards incorrectly showing
Stopped, then verified A Stopped / B Running and B Done. Only model content and
timing were controlled on loopback. [Checks and limits](docs/release-notes-v0.31.1.md).

## v0.31.0 — Name and reopen Local group chats

Create a Local room with two to six bots, cancel an unwanted draft, and reopen
its saved room from Manage team. The room now has **Rename**: change its name
without creating a replacement room or changing its members. The header and
main-tab caption update after the gateway confirms the name; the unsent message
stays in the composer. A failed write keeps the name draft and Save available.

Same-home native process restart retained the saved name and members; the final
UI updated the header/tab together without losing the unsent message. No model
call was made. This groups the earlier creation/reopen acceptance with the new
naming control. Apply the source kit and rebuild Desktop, including its SDK. Rename appears only
when the owning gateway advertises it. Canonical membership editing remains open.
[Checks, adoption and limits](docs/release-notes-v0.31.0.md).

## v0.30.2 — Show background reports without Reload

After Hermes finishes replying to a background completion, its task summary and
report now appear in the current chat through the existing history refresh.
You can open the result without reloading the app. Ordinary streamed turns keep
their existing read behavior; Stop clears the adoption flag before the next turn.
Apply the source kit and rebuild Desktop.

A fresh same-home native Local Send/delegate/Stop A/complete B flow showed both
outcomes and report before Reload, then one retained report after Reload.
Only model content/timing used a loopback fixture. See
[release notes](docs/release-notes-v0.30.2.md).

## v0.30.1 — Clean saved background reports

Opening a saved delegated report now hides the gateway's internal notice and
lets the existing terminal transcript-path cleanup work. Process logs also close
their wrapper correctly. Task outcomes, partial output and report content stay
available. Apply the source kit and rebuild Desktop.

The same genuine native saved report was checked before and after on an isolated
Local app. Its stored content and outcome metadata stayed exact. The copied
home's resume was refused by its existing profile guard; acceptance covers
reading history. See [release notes](docs/release-notes-v0.30.1.md).

## v0.30.0 — Reopen delegated task outcomes

A saved batch completion can now show which task was interrupted, completed or
failed beside its task name. Expand its compact summary after Reload, read the
existing report, then collapse or reopen it. Outcomes stay available even when
there is no report output. Task names are redacted and bounded for display.

Apply the source kit and rebuild Desktop. Native Local Stop A / complete B,
parent delivery, Reload and reopen passed with controlled loopback replies.
Older notifications keep their previous summary; this does not retrofit old
outcomes or relabel the original parked dispatch cards. Live pre-Reload summary
visibility and report trace cleanup remain open. See
[release notes](docs/release-notes-v0.30.0.md).

## v0.29.5 — Show stopped delegated responses

An interrupted child now shows Response stopped and a neutral stop icon on its
chat card. Partial output remains; real errors and completed work keep their
existing states. Apply the source kit and rebuild Desktop.

Actual native Local Stop A / keep B working, late-reply rejection, B completion
and parent delivery passed with controlled loopback replies. The fix changes
presentation only. Native async history without a child outcome remains parked;
no production saving or external-tool cancellation claim. See
[release notes](docs/release-notes-v0.29.5.md).

## v0.29.4 — Show delegated bot work

Bots shows Working while a native delegated child runs, with its observed
activity separate from the parent conversation preview. Refresh clears the
worker detail after native completion. Both canonical and legacy backend
projections recognize the child's source. Adopt the updated backend; the
existing renderer already supports these fields.

Actual Local UI Send, native delegation, advancing heartbeat, completion and
terminal Refresh passed with deterministic loopback replies. Four new cases
failed before; fourteen native test-body cases pass through a local assertion
runner (pytest unavailable). No production saving is claimed. See
[release notes](docs/release-notes-v0.29.4.md) for scope and limits.

## v0.29.3 — Keep bot model labels readable

Long provider names in Edit profile stay inside their dropdown instead of
overlapping Model. Both arrows remain visible; keyboard focus reveals the full
name. Apply the source kit and rebuild Desktop. The shared picker also serves
bot creation and advanced configuration.

Native Local wide/narrow screenshots, full-name tooltip and menu dismissal pass.
Ten real-Radix picker cases, types, build and scoped lint pass. Only component tests
covered model changes. No profile was saved and no inference ran.
Owner-app adoption remains open. See [release notes](docs/release-notes-v0.29.3.md).

## v0.29.2 — Save bot descriptions without a helper

Edit profile uses the existing gateway writer for descriptions, avoiding a
separate Python process on supported backends. Native Local Save/reopen and
file readback preserve Thai/English text and line breaks. Missing or rejected
acknowledgment keeps the draft; CLI fallback is limited to an explicitly missing
method and checks its result. Apply the source kit and rebuild Desktop.

Eleven editor and nineteen SDK cases, types, build and scoped lint pass.
Older-backend fallback has component proof only. No production RAM saving is
claimed. See [release notes](docs/release-notes-v0.29.2.md).

## v0.29.1 — Keep bot edits after a failed save

Edit profile stays open with your draft when a description, appearance or
advanced section fails to save. A failed description write no longer also
announces success. Correct or retry explicitly; previously saved sections are
not rolled back. Existing older-gateway fallback and successful Save remain.

Apply the source kit and rebuild Desktop. Native Local before/after checks
used the same process guard to reject the description write; title-only Save
and reopen also passed. Five component cases, types and build pass. Successful
native description execution and owner-app adoption remain unverified.
See [release notes](docs/release-notes-v0.29.1.md).

## v0.29.0 — Activity on bot cards

- See reported worker activity directly on a bot card, separately from its
  conversation preview: description, tool, step, elapsed time and token totals.
- Received ended or unusable observations hide their activity using the same
  policy as the compact roster. Existing refresh and chat destinations remain.

Apply the source kit and rebuild Desktop. Controlled native SessionDB records
verified display at wide/narrow widths and disappearance after ending a record
and clicking Refresh. Actual worker lifecycle remains unverified. No model call
or new polling is added. See [release notes](docs/release-notes-v0.29.0.md).

## v0.28.1 — Readable status on bot cards

The Bots screen gives each card's status its own row above Open Screen,
Edit profile and Open chat. An inactive status no longer gets squeezed into
four lines beside these buttons. Apply the source kit and rebuild Desktop.
Native Mac before/after screenshots verify the correction; a narrow-window
check and empty-search recovery also passed. Live worker monitoring and
owner-app adoption remain untested. Existing scoped lint findings are unchanged.
See [release notes](docs/release-notes-v0.28.1.md) for checks and limits.

## v0.28.0 — Settings actions keep your place

- Find **Export config**, **Import config** and **Reset to defaults** under a
  named **Actions** button, with consistent wide and narrow layouts.
- Cancel a reset and continue with the keyboard: focus returns to Actions;
  Return opens its menu again.
- Keep an unsent Local draft when opening Settings for the first time after
  startup and returning to Chat.

Apply the source kit and rebuild Desktop to adopt this capability set. Native
Mac acceptance used isolated Local data: first-visit draft preservation,
Export/Import cancellation, and Reset Cancel focus at both window widths.
Completed imports, destructive reset, daily-app adoption and remote-host use
were not exercised. Older differently owned draft keys are not migrated.
See [release notes](docs/release-notes-v0.28.0.md) for checks and limits.

## v0.9.0–v0.27.0 — consolidated capability summary

These nineteen releases are grouped here so related improvements are easier to
find. Their original versions, release notes and commit history remain intact.
Measurements come from separate bounded Mac cases; do not add their percentages
or treat them as a production whole-app result.

### RAM and on-demand processes

- Unused cached stdio MCP servers can stay stopped until their first tool call
  ([v0.10.0](docs/release-notes-v0.10.0.md)). Cached discovery also leaves the MCP
  SDK unloaded until needed ([v0.11.0](docs/release-notes-v0.11.0.md)).
- Reading saved-session metadata avoids loading the turn engine before history
  is opened ([v0.12.0](docs/release-notes-v0.12.0.md)).
- Desktop ticket helpers start on demand, share a configurable limit and retire
  when idle ([v0.15.0](docs/release-notes-v0.15.0.md)). Low or unknown available
  memory delays new helpers within the existing deadline
  ([v0.16.0](docs/release-notes-v0.16.0.md)).
- Profiles can opt into idle stdio MCP retirement; explicit per-server policy
  still wins, so stateful servers can stay running
  ([v0.17.0](docs/release-notes-v0.17.0.md)). The on-demand gateway preset groups
  existing startup controls ([v0.18.0](docs/release-notes-v0.18.0.md)).
- Optional dashboard warmup can wait for the first local request
  ([v0.20.0](docs/release-notes-v0.20.0.md)). Disabled gateway warmup also defers
  host-toolchain checks until first use
  ([v0.27.0](docs/release-notes-v0.27.0.md)). Idle cache cleanup runs one job at a
  time per runner ([v0.21.0](docs/release-notes-v0.21.0.md)).

Less startup work can mean a slower first request or another cold start after
retirement. This is partial scale-to-zero: the gateway and some loaded modules
remain resident. v0.20.0 measured 213.734 → 183.781 MiB median idle RSS in its
canonical gateway case, with peak RSS essentially unchanged. v0.27.0 established
no RAM saving and measured higher peak RSS and a slower first turn. See each
release's evidence and scope before choosing settings.

### Desktop remote connections and helper limits

- Compatible SSH profiles share a transport within an app process. Checks queue
  one command per host, failure cooldown is bounded, and POSIX session loss
  stops and reaps guarded helper work
  ([v0.9.0](docs/release-notes-v0.9.0.md),
  [ownership and platform limits](docs/desktop-ssh-resources.md)). The known
  helper startup chain fits within four Python roles; this is not an OS-wide
  process quota or a guarantee across different app owners/authentication.
- Desktop checks wait when execution-host memory is low or unknown
  ([v0.13.0](docs/release-notes-v0.13.0.md)). Runtime lookups share ticket-helper
  admission ([v0.22.0](docs/release-notes-v0.22.0.md)). Ticket backlogs are bounded
  ([v0.24.0](docs/release-notes-v0.24.0.md)), as are fresh backend checks
  ([v0.25.0](docs/release-notes-v0.25.0.md)). Queuing can take longer or report busy.
- Cold Local startup leaves saved remote connections on demand rather than
  opening them for passive roster or Bot Relay polling
  ([v0.26.0](docs/release-notes-v0.26.0.md)). Explicit remote work can still connect;
  switching to Local does not disconnect remote work already opened.

Local mocks and isolated Mac acceptance do not establish remote gateway behavior,
Windows helper cleanup or adoption by the owner's installed app. No first
remote connection is authorized by these release notes. Config/Bots/Chat visual
walkthroughs remain unfinished because Computer Use capture was unavailable.

### Gateway diagnostics

`hermes gateway memory` reads one native local snapshot, including current RSS
on macOS when available ([v0.19.0](docs/release-notes-v0.19.0.md),
[usage and exit codes](docs/runtime-memory-diagnostics.md)). Unknown values stay
unknown. It adds no background polling or model call and does not trim memory.
Current RSS is not peak RSS or a memory-saving result.

### Update and cache safety

Repeated identical Desktop source-update checks share one running operation
([v0.14.0](docs/release-notes-v0.14.0.md)). Source checks also wait for sufficient
observed memory within their active deadline
([v0.23.0](docs/release-notes-v0.23.0.md)). These changes do not automatically
restart busy work or enable stopped timers.

Earlier disk, backup, cache/recall and doctor improvements from v0.8.46–v0.8.73
are grouped in the [v0.9.0 consolidated notes](docs/release-notes-v0.9.0.md).
v0.8.74–v0.8.76 additionally bound retained vision payload, prepare request-cache
admission before locking and recover overflowing web-cache TTL configuration;
see [vision cache behavior](docs/vision-cache-routes.md) and
[search cache behavior](docs/search-cache-memory.md). Disk reserve checks are
best effort, not a quota; no production reclaimed-disk or model-usage saving is
established by this summary.

Future releases receive their own entry under the
[release policy](CONTRIBUTING.md#release-policy). Historical release tags identify
their original commits; later documentation updates do not replace those release
payloads.
