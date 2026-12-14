# Desktop usability

## Finding work and conversations

Keyboard focus has an outline on the rail, including **New chat** in forced colors.

The rail offers **New chat**, **History** and **Search**. New chat opens a native blank tab from a chat, retaining any earlier unsent draft. Choose a chat zone first or drag **New chat** to the zone's tab strip to place the new tab there. Ctrl+T (⌘T on Mac) opens a new tab in the focused chat zone.

**Search** first lists recent conversations and commands. Type a phrase and choose **Search in messages** to see the first page of saved-chat matches on the active connection and profile. Use the arrow keys to select a chat and Enter to open it. Matched words are highlighted in message previews. If a chat matched by title or saved session ID, its result names that match and shows the preview as plain text. The results announce how many chats are shown. **Search all saved chats** carries your query into History for additional filters. Sending the same query again reapplies it after an edit in History. Going Back to an unfiltered History page clears the search. Forward reapplies the saved-chat query. Press Escape to return to commands with your query intact, then Escape again to close Search. Holding Backspace clears the query while keeping message search open. Press Backspace again on the empty field to return to commands. While an input method is composing text, Backspace stays with text editing.

When you switch devices, History and message search pause until the switch
settles. Your query stays in place, and results refresh on the active device.
History opens a saved-message match under the device and profile that
returned it, even if a loaded chat in another profile has the same ID.
If that other chat is already open, Desktop opens the result in a separate window
so the existing chat keeps its owner.
The separate window opens on the profile from the result. After Local
reconnect, each window keeps its own chat and unsent draft.
If the main tab holds an unsent new-chat draft, History opens a different
saved chat in another tab. Select the main tab to continue your draft.
Press Enter or Space on a History result to move focus into the saved
chat while it loads, including when it opens in an empty main tab.
If the main chat fails to load, activating **Retry** with the keyboard
keeps focus in that chat until the composer is ready. Retry uses the
profile that owns the saved chat, even when another Local profile is
active. If Local reconnects while this chat is still waiting to open,
it retries the same profile automatically. An open chat also reconnects
through its known Local owner. This includes new chats after their page
opens and active chats whose saved ID changes during auto-compression.
If more than one profile claims the same saved chat, queued messages
without a confirmed destination stay queued. New renderer queue entries
remember their Local profile when the chat list confirms it. They stay
queued if the current owner differs. If Send cannot confirm the
chat’s profile, Hermes tells you the message is still in the queue.
Use Back to return to the same History search.
During Local reconnect, message search waits for the gateway. You can
edit the query or choose a result already shown for that same search.
If the result opens in a split tab, focus moves to that chat while it waits
for Local. You can keep using the keyboard from there.
If the main Chat has an unsent draft, opening a saved result keeps that
draft in its own tab. A split Chat with a draft or queued messages
also stays open. Search can reuse a split tab when it is empty.
When Local is ready, search runs for the current query. A search that
already failed still offers Retry.
If a saved-chat search fails in History, use **Retry**. Activating the
focused button returns keyboard focus to the search field.

![Search in messages fixture with three saved chats and the second result selected by keyboard.](images/saved-message-search-fixture.webp)

Open **Settings** from the navigation rail in Focus or Workspace. In a compact window it sits beside **History**. The Settings shortcut (⌘, on Mac, Ctrl+, on Windows and Linux) and the command palette also open Settings. Typing in Settings opens its search with the first character already entered. In a narrow Settings window, the Search button sits below the section picker and Actions. Press Escape to dismiss Settings Search and return to the current Settings page. Standalone chat windows have a Settings gear in their titlebar.

When you choose a second file while the first is still loading, only the newer choice can open a preview. In **Files**, **Back** follows the file and folder history. At the starting file it returns to the previous search. Folder browsing and supported previews remain inside Hermes. Missing, inaccessible and unsupported files keep their existing preview gates.

A collection search names its scope. No matches are distinct from an empty collection. Use **Clear search and filters** to recover the collection or **Search all files** to keep the query and expand its scope. Searching does not grant bot membership or share a private chat file.

Use Tab to reach **Copy** and other message actions. An inset outline
shows which action has keyboard focus, including in forced colors.

After you drag a column narrower in a Chat Markdown table, its heading
wraps so you can still read the full label. If the table no longer fits
when you reopen the chat in a narrower window, scroll sideways to see the
remaining columns.
Double-click the divider to restore the original column widths.

Long Thai drafts wrap inside the composer at the minimum window width.
The new-chat welcome clears while you compose and returns when the
draft is empty. Scroll inside the editor to review the last line. Use
Tab to reach Send when the draft is ready.

## Recovering an earlier message

If a refused send restores your draft, release Enter and press it again
to retry. Holding Enter through a reconnect leaves the draft in the editor.

Open the failed-message notice to read the full text and see any original attachments you need to review or reattach. **Park draft and edit failed message** puts the earlier text in this chat's composer and saves what you were typing. **Return to parked draft** brings back the draft and saves edits to the other message.
If saving the switch fails, a message appears beside that saved draft.
Your current draft stays in the editor and you can retry from the same row.
While previewing sent messages in the composer, press **Down Arrow** until
your current draft returns. Saved-message restore is available again then.

Review the recovered message before you press Send. Sending the original payload uses its original submission ID on a gateway that supports idempotent admission. If you revise the text or replace attachments, confirm **Send as new message**. The earlier message may already have reached the gateway.
With **Cancel** focused, Enter or Space closes the dialog and leaves
your edited draft in the composer.
If you’re still in the same split Chat, dismissing the dialog returns
keyboard focus to that composer.
If the connection drops while the confirmation is open, your draft
stays in the editor. Confirm again after reconnecting to send it.

When you discard a saved message with the keyboard, focus returns to the recovery summary while other saved messages remain. After the last discard, you can keep typing in the current draft.

When Hermes recovers an unsent draft from a deleted chat, it keeps the original saved copy until it saves the draft in the new chat. If **Undo** cannot save a restored draft back to its original chat, an error appears beside Undo. The draft stays in the editor and you can retry.

When **Restore draft** copies an unassigned draft, focus returns to the composer.
If the copy fails or the chat already has a saved draft, the notice explains
the failure and keeps **Restore draft** available.

![Failed-message recovery fixture before and after parking the current draft.](images/draft-recovery-fixture.webp)

## Checking the configured provider

**Settings → Accounts** shows the selected profile's configured provider and model on the active connection. A current per-account reading includes its timestamp. If the first read fails, Accounts shows a load error. A failed refresh keeps any cached readings visible. A provider without a reading shows that quota is unreported, while a configured local endpoint is labeled separately. Gemini API and AGY subscription reports have separate provider identities. **Refresh** checks supported quota sources and keeps keyboard focus while the request runs. If you switch devices during a refresh, returning to the same device and profile shows **Refreshing** until its request ends. When a quota window passes its reported reset time, the next display update marks that window stale until Refresh supplies a current reading. The reset time stays available by keyboard when a window becomes stale. Other windows remain visible.

The bottom-bar **Account usage** picker offers the default and active profiles.
Switching devices or active profiles returns the picker to **default**.

![Accounts fixture with Gemini API, a separate AGY reading, a NIM reading, and a local model.](images/accounts-provider-fixture.webp)

## Recovering a task creation

If Work loses the reply after you create a task, reopen **New task**
on the original board and lane and choose **Check previous task**.
The check looks for that submission and refreshes the board when it
finds the card. Your current draft stays in the dialog. If the check
finds no match, choose **Retry previous task** to resend the original
submission to the same board. If the gateway already received it,
the retry identifies the existing card, including an archived card.
After an interrupted check, press Enter again when **Check previous
task** is focused and available. If the check returns focus to Title
while you are holding Enter, release it before pressing Enter again
to submit the current draft.

If the original request was for Todo and recovery finds the card in
Ready, choose **Move recovered task to Todo**. The move checks the
card's current status on the gateway. A claim that arrives first
leaves the card in Running, and Work keeps your new draft open.

If recovery confirms the card in the original Todo dialog, select
**Move to Todo** when you are ready. If Work cannot confirm the move,
choose **Retry move**. Work checks that the move belongs to the
original card on its board. If the gateway already moved that card,
the retry confirms the placement. If you close the dialog after an
unconfirmed move, reopen it from the same Todo lane in Work and choose
**Check previous task**. If the card is already in Todo, Work confirms
the move and keeps your current draft. A worker claim that arrives first
retires the move and leaves the creation confirmation visible.
You can close the dialog and see the card's current lane in Work.

## Reading Workflow

**Fit graph** fits both dimensions. Large graphs may need small overview text; select a destination to highlight its recorded ancestry and use **Focus selected card** to return that task to readable size. Focusing scrolls after the scaled layout is committed. Bot journeys remain based on recorded runs and dependencies. No animation fabricates progress or dispatches work.

In **Track work**, open the comparison for a reviewed card. When several
rounds are available, the **Revision round** picker shows the run number
and a preview of what the reviewer asked to change. Select a round to
read the full request and open the text diff for that round's handoffs.

## Choosing and creating bots

Use **New bot** or **New group chat** in the Bots workspace header. **Monitor**, the owner inbox and **New bot** form one group at the header's right edge; narrow windows wrap them below the title. Monitor's **Show more** sits under its row count at the width of its label. In **Manage team**, the roster toolbar has a separate **New section** button. The standalone Bots roster keeps its creation menu.

Cards show the model and provider already reported by the roster. Missing values say **not reported**. These are configured profile values: an existing chat can retain a different model. They do not prove provider readiness or remaining allowance. The display adds no provider or quota probe.

**New bot** defaults to create-only. It creates the profile, refreshes the team and keeps the current page/profile. It does not start a chat or inference. The optional **Start an introduction after creation** control explicitly discloses that the introduction is a real model call under the bot's existing route and quota. Native readiness and confirmation gates still apply. Remote creation retains its own source routing. No paid fallback is added.

## Setting goals and keeping context

The goal editor searches enabled installed skills locally, shows the selected count and retains choices while filtering. Skill references do not enable tools, alter permissions or start a goal. Pressing Enter in skill search does not submit the form. Existing session/revision-bound saving and explicit completion criteria remain authoritative. The Save surface stays outside the form’s scroll area and uses the native opaque dialog background.

Device, profile for new chats and connection state remain visible above the workspace. The compact row preserves readability on a laptop-height window. Native device/profile selectors and draft ownership remain unchanged.

## Reconnecting to Local

If the main Local chat disconnects while a reply is streaming, you can
keep reading the text already received. The activity row shows
**Disconnected** or **Reconnecting to Hermes…** until the connection
returns or the turn settles.

Desktop reopens the Local socket after it drops, including during initial
sidebar loading. The reconnect uses a fresh ticket from the canonical gateway
and waits with jittered backoff capped at 15 seconds between attempts.
**Device & profile** shows **Connecting** during an active attempt, including
while the Local backend and fresh ticket are being prepared. Tabs and drafts
stay open. After initial startup, the automatic provider setup screen waits
for the connection to return, keeping saved Chat visible in the meantime.
The composer shows the connection status above the message field, including
when it is empty. The status wraps in narrow panes and is available to
assistive technology. It shows Disconnected when retries have stopped
and clears the status when the connection is ready. You can edit the draft
while reconnecting. If **Send** had keyboard focus, it keeps focus and
announces the connection status while sending is unavailable.
**Suggest prompt** becomes available again when the gateway is ready. Any suggestion still pending when the connection dropped
is discarded. The slash and **@** menus use local choices and fresh cached
results while reconnecting. An open search resumes when the gateway is ready.
Automatic sending of queued messages in the open Chat waits for the gateway.
Queued messages stay visible, and a queue paused with Stop stays paused.
Resume, Send, Next, Steer and the shortcut to send the next queued
message are available when the gateway is ready. You can still edit
or remove messages held on this device during reconnect. Delete and
Discard for entries held by the gateway wait for the connection. You can
keep typing an edit to a gateway-held entry and save it when Ready.
If the previous Save could not be confirmed, choose Save again after the
connection returns.
When reconnect interrupts the open Chat, it tries to resume
after the Local gateway returns. During recovery, a closed socket or
shutdown refusal uses the existing reconnect status. A split Chat shows its
connection status until the gateway is ready, then returns to its session
loader. If the Local gateway reports no startup result, the recovery
dialog keeps the original startup error under **Details**. Background
requests reuse that failure. Choose **Retry** to start a new attempt. Once
the Local gateway comes up, the chat composer is available again. If Desktop
can’t confirm the reset, the dialog keeps its open diagnostics and lets you
choose **Retry** again. Keyboard focus stays on **Retry** while Desktop waits
unless you move it.
In a small window, scroll the recovery dialog to read **Details** and recent
logs while keeping the recovery buttons reachable. Opening **Gateway settings**
from recovery moves keyboard focus to **Back**. Choose **Back** or press Escape
in Gateway settings to return to recovery and focus **Gateway settings**.
If Local startup fails again while Gateway settings is open, the panel
shows the new failure without moving keyboard focus. Choose **Back**
for the current recovery details.
When Local startup succeeds and closes recovery, keyboard focus moves
to the **Connected** status in the main window if focus has not already moved.
**Retry**, **Gateway settings**, and **Back** show a keyboard
focus outline, including while a focused **Retry** is pending.
If the reset cannot be confirmed, recovery scrolls its message into
view when focus is still on **Retry**.
Closing recovery while **Retry** is pending leaves the reset running.
Its reply won't reload the window after you close the dialog.
**Details** keeps its open or closed state when you return to the same startup error.
With **Details** open, Tab reaches its diagnostic text. Use the arrow
keys or Page Down to scroll a long message, then Tab to continue.
Under **Connection mode**, the selected card has a checkmark and exposes
its selection to assistive technology. Tab moves the focus outline between
cards. Enter or Space chooses the focused mode in the form. Saving is a
separate action.
In a short window, scroll the settings panel to reach **Save and reconnect**.
In **Settings → Gateways → This window**, the arrow beside it opens
**Save for next restart**, which saves changes without reconnecting now.
Tab moves from the primary button to the arrow. Enter opens the menu.
While Local applies the settings, the recovery panel shows **Gateway
connection restarting**.
A failed Local save shows the reason next to the controls. Retry
**Save and reconnect** from the button, or reopen the arrow menu to
retry **Save for next restart**.
In **Settings → Gateways → This window**, select **Open logs**.
Searching for **Diagnostics** takes keyboard focus straight to that
button. If Desktop cannot reveal the log in your file manager, the
failure appears below the button. Press Enter or Space to retry.

On the default Local device, use the arrow next to the connection status
to check the Local gateway. The menu reads once when opened and shows
the service state, plus its PID, uptime, and version when available.
It also shows the gateway's peer connections, the Pocket account subset,
and when the counts were checked. The listener counts open interactive
native and signed-in account sockets. Pocket account connections include
scoped tickets and account tickets using the Pocket-compatible gateway
protocol. Reopen the menu or choose **Refresh status** in Settings to take
another reading. Older gateways may show **Connection counts · Unavailable**.
Choose **Gateway settings** to go directly to the controls and logs.
**Pausing new work** means the gateway has confirmed it stopped taking
new work and is still running. On macOS and Linux, pausing new work on
the default Local gateway pauses new Desktop
chat runs and Kanban task and review claims under the same Hermes
root. Existing work can finish. Taking new work again resumes messages
the gateway had already queued. If you send a chat message while
new work is paused, Desktop keeps it available for **Retry** after the gateway
returns to **Running**.

On macOS, **Start gateway** can register the installed Local
LaunchAgent again when launchd has unloaded it and the definition
matches this Hermes installation. If Desktop cannot confirm a start
request, use **Refresh status** to check the gateway before trying again.

Open **Review stop impact** to see the last check of paused new work on the Local gateway,
active work and Work claims. On macOS and Linux, **Stop taking new work** asks
the running default Local gateway to pause new work. **Take new work again**
resumes admission when the gateway acknowledges removal of the
request from Desktop. Requests from other tools stay under those tools'
control. **Refresh activity** reads a fresh snapshot.
Paused new work can be verified only when its owner acknowledges the current
request, the checked work is clear, and the installed service matches
that owner. A replacement stays pending until the gateway sees it.
Older requests without a generation still pause admission and show
unverified readiness. **Active work** includes a schedule scan the
gateway already accepted, even before it hands any job to a worker.
While paused new work is confirmed, newly offered legacy background
notifications that require an intake receipt are deferred. Their
producers can retry after **Take new work again**, and notifications the
gateway has already queued can continue. The gateway also defers
in-process API wakes for served profiles that are still loading their
session when new work is paused. Pending Kanban completions can retry
without spending a delivery attempt. A gateway-driven `/loop` that
has yet to reach its session stays due with the same run budget.
After **Take new work again**, the gateway can retry that tick. **Active work**
includes a loop tick while its claim or settlement is still being
written, including when the gateway must restore its due time.
It also counts accepted background wakes in the adapter or its follow-up
queue. A wake stays counted as the adapter prepares it and the runner
takes over. Discarded or finished wakes drop from the next check.
The panel reports what it observed at that time.

On macOS, **Stop gateway** becomes available after paused new work is verified.
Open the confirmation and choose **Stop now**. Desktop checks paused new work,
work and installed service again before sending the request. The Local
gateway stays stopped across Desktop relaunches. Use **Start gateway**
to start it again, then choose **Take new work again** to resume taking work.
If Desktop reopened while stopped, open **Gateway settings** from the
startup screen. Use **Retry** after starting the gateway to reconnect.

On macOS, **Restart gateway** is available after paused new work is verified.
Desktop confirms a replacement from the same installed service before
allowing automatic starts again. Choose **Take new work again** to resume new
work. If Desktop cannot confirm the restart, refresh status and use
**Start gateway** to recover.

On macOS and Linux, open **Settings → Gateways → This window** for the
default Local gateway, then expand **Recent gateway logs**. The preview
reads up to 200 recent complete lines from the current gateway log and
redacts recognized credentials before showing them. Use **Refresh logs**
to read a new snapshot. The preview keeps a fixed scroll area at narrow
widths and supports keyboard scrolling.
The startup recovery dialog also shows a failed log reveal below its
actions. Retry with **Open logs** to clear the message after success.
Choose **Show recent logs**, then press Tab to reach the log pane and
use the arrow keys or Page Down to scroll it. **Copy** copies the
log entries shown in the pane.
When the startup failure changes, the pane waits for the new log read
before showing entries again.
Keyboard focus stays on **Save and reconnect** while the request is pending
unless you move it, so you can press Enter again after a refusal.
You can go back and reopen Gateway settings during the request.
Reconnecting to the same Local gateway from startup recovery keeps the
unsent Chat draft selected.
The recovery screen shows **Gateway connection restarting** while the
same request is pending. **Retry** becomes available again when it
finishes. If the request fails after Back, the recovery screen shows
**Could not apply gateway settings**. Gateway settings still shows the
reason. A fresh **Retry** clears the previous notice.
If the Local runtime refuses to start because it needs repair,
its error explains why automatic retries stop. After fixing the reported
issue, choose **Reconnect now** on the error to retry that Local connection.
If the Local gateway is incompatible or Hermes flags an unsafe control
file or folder, open **Details** for the specific repair instructions.
When you activate it by keyboard, focus moves to the Local connection
status and stays there while the retry completes.
If the retry is refused again and focus is still on the status, focus
returns to **Reconnect now**.
Open split Chats on the shared Local gateway reattach across profiles.
While a split Chat restores its runtime, it can show a read-only excerpt
of recent saved messages. The composer returns when the Chat reattaches.
If a dropped Local connection interrupts the open, the split tries again
when Local is ready. If the new attempt fails, use **Retry** in the tab.
Activating the focused **Retry** button puts focus on the chat panel
while it loads. If it fails again, press Tab to reach **Retry**.
If you were typing in that split, keyboard focus returns to its draft
unless you moved focus elsewhere during recovery. If the draft is
unchanged, the caret or selected text returns to the same position.
A queued skill in a split Chat stays in its queue if its send is refused.
Use **Send** again from that split to retry the same queued entry.

## Verification boundaries

For a Local split reconnect check, start with different unsent drafts
in two panes. Select part of the split draft before reconnecting.
Verify the selection returns when you stay in that pane. Repeat
while moving focus to the other pane during reconnect. Check both
drafts, and confirm focus stays where you moved it.
If another Local profile has the same saved chat ID, verify the split
returns to its original profile and shows that profile's transcript.
If an unchanged draft gets a new session key while its editor is
focused, the selected text stays selected. Typing replaces that range.
An in-progress IME composition also survives a key change within the
same live session when the draft is unchanged. Confirming saves the
finished text. Canceling leaves the committed draft intact.
Ordinary typing just before IME starts is saved with the draft while
the input method is still offering candidates.
When switching away from a composing draft, the next edit is saved in
the draft you are now viewing.
If Local reconnect interrupts IME in a split Chat, Chat restores the last
committed draft and its previous caret or selection. Uncommitted IME
preedit text is discarded. Holding Enter across the interruption skips
repeated keystrokes. Release it, then press Enter again to send once
to the split Chat’s original profile.
A leading blank line stays in place when you paste before or over
the first inline reference in the restored draft.
Typing also stays on the restored line next to an inline reference
or on the last blank line. Undo removes the edit in one step.
The same caret is used when IME input is confirmed from either blank-line
position. Canceling keeps the original draft and leaves the caret there.
If Chromium drops an IME composition that started over the first inline
reference, Chat keeps the original draft so you can continue editing.

For the staged macOS split reconnect fixture, run
`python3 verification/verify_split_reconnect.py EVIDENCE_DIR` on its
recorded readiness, input, rebind, replacement, process and SSH checks.
Add `--switch-pane` for the run that moves focus to the primary draft
before the split rebinds. This check requires the primary selection
to stay in place through the rebind and for at least 60 seconds afterward,
then verifies that typing replaces only the selected primary text.

Regression tests and real isolated Electron interactions use disposable conversations, files, bot profiles and paused controls. Provider inference is denied and counted. Production source adoption, package preparation, graceful activation and isolated visual acceptance are separate evidence. No remote Screen transport, provider authorization, allowance or production worker execution is certified by these checks.


## Interaction safeguards (v0.6.3)

After a fitted overview, **Zoom out** always makes the graph smaller; controls disable at their manual limits. Fit can still show a larger graph at a smaller overview scale.

Closing a changed document in Files asks whether to **Keep editing** or **Discard changes**. Unchanged forms close directly, and successful saves close without a discard question. Inputs stay disabled during a pending save; a refused save keeps the draft and reports the error without retrying.

**Manage bot access** searches locally by a bot's reported name or canonical identity, shows the selected count and keeps selected members outside the search result. An existing member missing from the reported profile list remains visible with an explicit label. Filtering does not save membership or grant access.

History/Projects and Settings indicate the current destination. The navigation rail scrolls on short windows rather than leaving its lower controls inaccessible.


## Resilient searches and lighter browsing (v0.6.4)

Pasted bot-role and file-title queries ignore surrounding whitespace. Changing the All, Pages, or Images filters uses the already loaded collection list; entering or leaving Trash still reads the correct server scope. A pending list shows **Loading collection items…** instead of claiming that a collection is empty.

Saved-chat search retires results from another query or profile immediately. A failed full-text request shows a small error with **Retry**, keeps any applicable local matches, and does not reuse the previous full-text hits. There is no new retry timer or polling loop. Retry makes one new debounced search request through the existing native transport.

**Manage bot access** distinguishes a pending profile catalog, a failed read and a successfully loaded empty catalog. Existing selections remain visible and are never relabeled as missing before the catalog is available. Saving stays disabled while that read is pending or failed. Use **Retry** to recover explicitly; no membership write occurs during loading, filtering or retrying.

## Bot Monitor

You can switch between **Working** and **All** while Monitor refreshes.
The rows update when the new roster arrives. If focus is on the filter,
it stays there. Tab to **Open chat** on the bot you want and press Enter
to open its Bot Chat.
An empty Bot Chat shows the selected bot's face and name before you
send a message. As a draft grows, a compact face, name and hint stay
above the composer. Scroll inside the editor to reach the last line.

If the last **Working** row finishes while its **Open chat** button has
focus, Monitor moves focus to Search and keeps **Working** selected.
Tab to **Clear filters** and press Enter to show **All** bots. Focus
returns to Search. If a new worker matches while **Clear filters** has
focus, Monitor keeps **Working** selected and moves focus to Search.

**Recent task reports** stays open to the same captured report while
Local reconnects. Reopen it after the roster refresh to see new reports.
When a refresh moves focus to the preceding bot, Monitor scrolls
its name into view.
If Local drops while **Open chat** is looking up the chat, choose
**Open chat** again after Monitor refreshes.
While Monitor looks up a bot’s chat, the button shows **Opening chat…**
and keeps keyboard focus. Repeating the action for that bot sends one
lookup until it settles. If the lookup fails, press Enter to retry.
Leaving Monitor during the lookup discards the old result. Return to
Monitor and choose **Open chat** again to start a fresh lookup.
If you switch to Work or another page while a Bot Chat is loading,
that page stays open even if the old chat retry finishes later.
If you switch from Monitor to Work while the roster refreshes,
focus stays on the Work card you choose when the reply arrives.
Press Enter to open that card.
If you switch from Work History to Monitor while a page loads,
the **Open chat** button keeps focus when the Work request ends.
A failed Work request shows no error in Monitor. Press Enter to
resume the focused bot's chat.

When an open Bot Chat asks for an answer, **Monitor** shows **Waiting
for your answer** under **Needs attention**. The bot stays listed when
you switch to another chat. Active workers can still report progress
separately.

Choose **Open chat** on the waiting bot to return to the open tab
that holds the question, even if another tab from that Bot Chat
was used more recently.

If a waiting Bot Chat moves into the main pane, it stays in **Needs
attention** while you use another split. **Open chat** brings back
the question in the main pane.

When **Open chat** returns to a live question, keyboard focus moves
to its first choice or answer field, including after Local reconnect.
Tab continues through the form. Opening the chat leaves the answer
unsubmitted. If a new question replaces the one you are using,
focus moves to the new question's first choice or answer field.
Your previous selection stays unsent.

After you confirm or skip in the question form, focus returns to
the message box. A failed confirmation lets you retry from the question.
If the question expires or is answered elsewhere while you are still
using its form and no replacement arrives, focus stays on the chat pane.
Enter leaves your draft in place until you return to the message box.
If you have moved to another pane, focus stays there.

If Local disconnects while you are drafting a clarification answer,
your selections and text reappear when the same pending question
returns in that chat. Review the draft and confirm when you are ready.

When Monitor refreshes after Local reconnect, a pending question
can appear alongside a provider warning for the same bot. **Open chat**
returns to the question, and the warning stays in the Attention column.

If the gateway confirms that a split Bot Chat's question closed
while Local was disconnected, Monitor clears **Waiting for your
answer** after the chat resumes, matching the refreshed Owner Inbox.

If Local drops while a split chat is reopening, the chat waits
for a fresh resume. An interrupted attempt cannot restore a stale
question after the gateway reconnects.

If Local disconnects while **Refresh inbox** has keyboard focus,
focus moves to the **Waiting for owner** heading. You can continue
with Tab after the refreshed list arrives.

When Local is offline, open **Waiting for owner** and select **Reconnect**,
even if there are no cached requests. The inbox shows when Hermes is
reconnecting and when the attempt fails. Press Enter on **Reconnect** to retry.
You can return to Chat while that attempt is pending. Chat shows the
shared connection progress, and your unsent draft stays in the composer.
If you start the retry in Chat, **Waiting for owner** shows the same
progress. You can send an answer once the inbox refreshes the request.

After you reconnect from the inbox, focus waits on the heading
while the list loads. If that read fails and focus is still there,
press Enter on **Refresh inbox** to try again. You can respond once
the refreshed list confirms the request.

If Local disconnects before an approval is confirmed, wait for the
refreshed inbox. If the same approval is still pending, the row shows
**Could not confirm your response. Try again.** Select the approval
again to retry. Reconnecting leaves the decision to you.

For a confirmed Local request linked to a Work card, select **Open card**
to go to that board and card when Kanban is enabled. If your active
profile changes, wait for the inbox to refresh before opening a card.
On cards with revision history or accepted usage, **Delivery evidence**
shows the available revision and usage details in the same drawer.
If the comparison is stale, use **Refresh card** to load current rounds.
If the server cannot refresh the card, the last loaded comparison stays
open and read-only. If **Refresh card** had focus, it keeps it.
Press Enter there to try again. Editing resumes after a successful
refresh.

Escape closes **Task actions** and returns focus to its button.
Tab and Shift+Tab cycle through the open drawer's controls. Press
Escape again to close the drawer and return to the card.
On Mac, minimizing and restoring the Work window keeps its open
drawer in place. Press Escape to return to the card that opened it.
If you close the window, open **Work** in the new window and select
your board. Work remembers the board's last view and you can open
the card again.
**Copy card ID** is also available for linked requests. If Work says **Card unavailable on
this board**, close the drawer and use the board picker to continue.
If the board itself is unavailable, closing the drawer moves keyboard
focus to the board picker when it is available. Work shows **Board
unavailable** as soon as the board reports it is missing. Choose another
board to continue.
If the row shows a board slug, match it in the board picker. The picker
shows the slug below a different display name, so you can distinguish
boards with the same name. Paste the ID into that board's **Filter cards**
to find the card even when other cards share its title.

In **Current work** and **History**, type in **Filter cards**, then press
Down Arrow to focus the first matching card in an expanded lane.
If results are still loading, Work waits and moves focus when the
match appears, as long as the same filter still has focus. After
switching boards, press Down Arrow again for the selected board.
Once its card has focus, a late reply from the previous board leaves
focus on that card.
Press Enter on the card to open it. Escape closes the detail drawer
and returns focus to that card while it is still shown in the lane.
Tab still moves through the board controls. If no card matches,
Down Arrow and Enter leave focus in the filter. Clear the search
to show the board's cards again.

In **History**, Done opens with up to 50 cards. Use **Show archived**
under **Filters** to include the Archived lane. With **Show more**
focused, press Enter to reveal up to 50 more cards in that lane.
Focus moves to the first card revealed, so Enter can open it.
The button disappears once that lane is fully shown.

If loading more cards fails, History keeps the cards already shown.
Press Enter again on the focused **Show more** button to retry the
same page. You can also use the **Board** menu to continue working
on another board while the retry is pending. If you leave Work and
reopen it on another board, a late reply from the original board
leaves the new board's open card in place.

If you leave Work and reopen the same board, expanding History
requests a fresh page while the earlier reply is pending. When the
old reply settles, the fresh cards and current keyboard focus stay
in place. A failure from the old request does not show a retry on the
reopened board.

You can switch to **Current work** while History loads more cards.
When you return to **History**, it opens at the requested page size
and keeps the cards in order.

If a server error interrupts a Work board refresh, Work shows the last
loaded cards with the current filter. Tab to **Retry board** and press
Enter to reload the same board. Focus returns to **Filter cards** so
you can press Down Arrow to reach the current matches.

If a temporary server error or a Local connection timeout prevents
the drawer from loading a card, it exposes the error as a screen reader status. Tab to
**Retry** and press Enter. **Retry** keeps focus while the drawer
reloads the same card. On success, focus moves to **Close**. Press
Escape to return to the card on the board, even before the retry
finishes. If the reply arrives after you close the drawer, you
keep your place on the board or in the next card you opened.
Reopen the same card from the board to load fresh details while
the old reply is still pending. Focus stays in the reopened drawer.
