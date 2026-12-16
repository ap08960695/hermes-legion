# Hermes Legion v0.38.0 — Faster chat history, board filters and bulk actions

## Board filters and bulk actions

- When you filter the board, screen readers announce separate match counts for **Current work** and **History**. The counts wait for the full board and stay silent if the refresh fails.
- Long profile and tenant names wrap in **Filters**, and keyboard focus is easier to see. Thai labels now cover the filter field, more menu options and bulk actions.
- When you select several cards, the action buttons wrap below the board so they stay reachable at high zoom. Desktop collects card titles in one pass and keeps the results in selection order.


## Bots and boards

- **Create with AI** drafts a bot from your description. You pick the builder model, edit the drafted name and instructions, and confirm before anything is created.
- The Team room lists bot proposals from the Captain. Approve or reject each one.
- A board can show what changed since your last visit: one row per card with its latest event, a count and an expandable trail. It says so when the history is incomplete.
- The unblock map shows what blocks a board and has a refresh action.
- A failed History preview reloads in place, and keyboard focus returns to the heading.
- While the window is hidden, Desktop pauses timers, polls and animations.
- In Arabic and other right-to-left languages, bot, member and group names in Bots lists keep their own direction.
- Restarting to load an updated app keeps the Chromium sandbox state of the running app.
## Chat history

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

## Weekly activity and board history

- Open **Where did the week go?** to compare review waits, execution and overlap down to the second in English, Thai, Japanese, Simplified Chinese and Traditional Chinese. Unavailable measurements now say that coverage is unknown. A recorded zero still appears as zero.
- Weekly totals wrap at narrow widths. The report has clearer keyboard focus and higher contrast. When dates are invalid, use **Retry board activity** to reload the report. Screen readers announce the problem with the button.
- In **Changes since last visit**, the focused button stays in view as older changes load. If a page fails, choose **Show older changes** to try again.

## Workflow

- Workflow keeps skipped prerequisites in view ahead of unrelated history. When the board confirms that a skipped card holds up a task, the task has a screen reader description. The zoom controls, skipped status and graph notices are now available in Thai.
- Select a card to see direct prerequisites and dependents even when the graph omits their links. You can open linked cards outside the graph. If a summary is incomplete, the card ID still works.
- Cards with the same title now have distinct names in the ranking, selected heading and screen reader labels. If details belong to another card or board, Workflow asks you to refresh.
- Use the arrow keys to follow a dependency. Focus stays in view when the details panel opens or a card moves. When a refresh removes the focused card, focus moves to a neighbor or the empty graph without opening anything.

## Files

- Paste a copied bot reference or a collection and page ID pair into **Search Files**. Files checks the pages already loaded in the current view. Your filters still apply.
- Files checks that a preview belongs to the item you selected. It keeps incomplete or older pages out of the editor. Changing your search clears outdated preview errors. A delayed preview can no longer open over a new draft and redirect Save to the wrong page.
- If a save reply does not match your page, the editor keeps your draft open. If a retry finds a newer version, copy your edits before closing and refresh Files to compare.
- When adding several files, Files stops if it cannot confirm an upload or receives the same receipt twice. Check the collection before retrying. Separate files with the same name still count when each has its own receipt.

## Desktop actions and board exports

- When you send a chat to Pocket, **Confirm handoff** responds as soon as it appears. A double-click still sends only one confirmation.
- If Desktop cannot check the existing plugin folder, it stops the reinstall and leaves the plugin in place. Check the folder permissions before trying again.
- Desktop checks that requests for notifications, save dialogs, terminal access, file and plugin changes, and Git operations come from the app window.
- Setup and update controls check the requesting window before acting. First-run installation decisions and update holds stay in the main window. Desktop also checks requests to restart the backend or relaunch the app.
- When you copy a board as Markdown, tildes and ampersands in card titles and assignee names stay literal. A title such as `~~draft~~` keeps its punctuation.

## Settings

Desktop keeps your saved language at startup even if its language pack arrives while the app is checking your system language.

Long category names wrap in the sidebar. Select the name to open the category or its arrow to expand it. Tab moves between the two controls and shows a focus outline. The narrow Settings menu also shows keyboard focus.

In **Voice**, help text has stronger contrast in light and dark themes. The editable voice field and **Show options** have separate click targets. Press **Tab** from the field, then **Enter** to open the list. Press **Escape** to dismiss it or click the arrow a second time. In **Custom Endpoints**, you can change the default model without clicking the context field by mistake.

## Work and Inbox

- The **Activity** tab stays open and lists the event even when its details are empty.
- **Owner Inbox** and **Waiting for you** keep showing requests and receipts when a date is missing or invalid. Only the affected time is hidden.
- Mission steps leave out dates outside the supported range. If the finish time is invalid, you can still see a valid start time.

- Open **Changes since last visit** to see one entry per card. Expand an entry to load its earlier updates. If history has gaps, Desktop warns you. Choose **Retry** if the board changed while you were reading older pages.
- Press **?** on the board to see shortcuts. From a card, use **Alt+Up** and **Alt+Down** to move through the visible cards in its column.
- **Recently opened** keeps up to eight card titles and IDs per board on this device. Remove an entry to clear it from the list without changing the card.
- Copy a single card or the visible board as Markdown. Check the titles, assignees and comments before sharing.
- Owner Inbox keeps your latest reply edit when you open a linked card and return. A failed chat preview in History has its own **Retry** action.

## Bots and setup

**Create with AI** lets you review and edit a draft before you confirm. Check the active profile and model if your choices change. When a reply is missing or ambiguous, verify the outcome before trying again. In Team room, expand a Captain proposal to review its requested tools and instructions before deciding. After you approve or reject a Captain proposal, the decision buttons stay disabled until the list refreshes. This prevents a second click from sending the same decision twice.

You can resume an unfinished setup chat after reopening Desktop. The app waits for pending edits before quitting and stays open if saving fails. Older native installations without update channel information need a verified replacement build.

## Adoption and limits

Follow the [Mac setup guide](macos-install-update.md) to rebuild Desktop in a separate trial. Existing installations stay unchanged. Bot creation and Captain proposals need a compatible gateway. The bundled gateway lacks those routes.

Linux checks used isolated app data and simulated replies. With 1,000 sample chats, median time to reopen History fell from about 1.6 seconds to 75 milliseconds over seven runs. These timings cover the list after the chats are loaded. With 5,000 nested chats, the last branch remained reachable in English and Thai at normal and doubled text sizes. In the light theme, the contrast of a History date heading rose from 2.18:1 to 13.17:1. With 5,000 sample chats, grouping older conversations by date took less time. The checks did not show a consistent improvement in how quickly the list appeared. Scrolling used less scripting time in the same size sample. Total scroll time did not improve. A keyboard check confirmed that reordering unread chats preserved the order of hidden chats. Trackpad scrolling and reordering on macOS still need a separate check. Board checks covered keyboard focus and the placement of filter and bulk controls in English and Thai at five widths. VoiceOver checks on macOS are pending. History kept keyboard focus and displayed ranked matches above local matches for English and Thai queries at five window widths. Search timing checks used 5,000 sample chats and excluded gateway latency. Workflow and weekly activity checks covered keyboard navigation in English and Thai at five window widths. Weekly activity checks also covered Japanese and both Chinese variants, doubled text and recovery after a failed read. In a sample collection, Desktop found a page by its reference and saved an edit. The stored text and revision matched the edit. With a delayed preview, saving a new draft left the original page unchanged. A separate Electron check opened Settings and read startup progress, a sample folder and its Git worktree. They do not establish macOS behavior, live bot creation or delivery to a device. See the [changelog](../CHANGELOG.md) for details.
