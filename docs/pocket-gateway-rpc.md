# Pocket gateway RPCs

Pocket uses the provider account ticket on the existing canonical `/api/ws`
route. The supported ticket travels in the WebSocket subprotocol offer. The
gateway selects the public protocol and consumes the ticket once. Pocket
features appear in `gateway.ready.params.payload.features`. Each call checks
the ticket's account expiry and the current profile grant. The gateway
shares a bounded request budget across the account's connections.

A conversation must have its own canonical creation receipt and a stored row
with matching immutable account and profile ownership. Project ownership follows
the unique longest registered folder match in that profile's project store.
Explicit null requires a successful lookup with no project match. The Pocket
REST context query applies the same account and conversation checks. Use the
literal profile name, canonical session ID and project ID for every room call.

The trusted profile integration can use
`gateway.session_pocket_scope.set_account_grants` with a `SessionDB` handle and
the verified provider, issuer and user ID. Base access requires
`session:operator` and `session:read`. Grant `session:approve` and
`session:respond` separately. Passing an empty grant set revokes Pocket access
for that profile, including existing peers. Provisioning assumes a trusted
profile administrator. The client cannot edit grants.

## Owner Inbox

`pocket_owner_inbox: "v1"` enables `pocket.owner_inbox.list` on the canonical
peer. A page contains up to 32 pending rows from that one room, filtered by
grant. Plain choices and one-time approval or denial use the Desktop waiter.
Editable approvals, remote waiters, multi-select, free text and unsafe display
text have no mobile choices. Approvals show a generic summary. Desktop retains
its own controls for prompts with richer context.

`pocket_owner_decisions: "v1"` enables `pocket.owner_inbox.decide` and
`pocket.owner_inbox.receipt`. Both use the exact original authority instance,
epoch, execution generation, prompt, question, choice and client UUIDv4 hex
intent. Store the intent before transmission. The gateway reserves the intent
durably, settles through the shared Desktop waiter and records the observed
result. Identical repeats read the original receipt. A different request with
that intent conflicts. A crash between effect and outcome persistence leaves
`unknown`, which never replays. Applied and refused receipts are readable for
seven days. The bounded ledger retains intent tombstones to prevent reuse.

The scoped canonical reader supports describe, inspect, content-free replay
and the stored text projection for a single unrotated conversation segment.
Compressed lineage, Jobs and retained result views need the companion read
port merged onto the same scope checks. This contract does not grant attach or
runtime resume. Source and fixture verification do not establish device support.

## Desktop after a Pocket decision

Reconnecting Desktop reads the same pending waiters. Local operators with
a native gateway ticket also see up to 16 confirmed Pocket decisions from
the last seven days. Profile-bound tickets read their own serving profile.
Host-scoped tickets can also read served siblings. History checks that
the exact canonical conversation still exists.

Each entry identifies the profile and request. It contains no prompt
text, answer, approval choice, account identity or Pocket intent ID.
Only newly confirmed decisions are recorded. Older receipts and unknown
or refused outcomes remain available through Pocket's exact receipt check.
Desktop still confirms its own submissions through its existing receipt
path. A new Pocket confirmation offers **Open card** when the matching
started admission carried a valid card ID and explicit board. Desktop
activates that Local profile and reads that board and card. If the
linked board was archived or removed, the drawer shows **Board
unavailable** and closing it returns focus to the board picker. If
only the card is gone, the drawer shows **Card unavailable on this
board**. The Pocket confirmation stays in the inbox. Older
confirmations with no stored Work link stay readable.

The same Work-linked receipt offers **Open chat**. It opens the
saved session in the profile that owns the receipt, including when
another Local profile has a chat with the same session ID.
If that profile cannot be reached, the receipt names the profile
and keeps focus on **Retry**. Press Enter to try that same chat again.
If the saved chat is missing from its profile, the receipt explains
that and stays open. Its **Open card** action remains available.
If the chat disappears during opening, Desktop returns to the Inbox.
The refreshed list decides whether the receipt still has actions.

The loopback restart regression kills the gateway after the applied
decision commits and before Pocket receives its reply. A replacement
process can read the receipt and returns it on an identical retry.
Desktop history still points to the original profile, explicit board
and card. Pending in-memory questions from the retired process expire.

Loopback regressions drop only the Pocket socket after a clarification
answer, one-time approval or denial commits. They relaunch Desktop
against the same gateway, where Pocket reads the original receipt.
Pocket offers Approve once and Deny while the command text stays in
Desktop. After a denial, changing the choice under the original intent
conflicts. A fresh approval intent for the settled request receives a
refused receipt. Desktop restores the unsent draft and opens the exact
linked Work card. A pending request with the same session ID in another
Local profile remains actionable.

A reservation interruption leaves an unknown receipt for the original
intent. Retrying that intent returns the same receipt and the approval
stays pending. The loopback test then sends a fresh explicit approval.
It settles once, receives its own applied receipt, and opens the
original Work card. The original receipt remains unknown.

Desktop can also approve the still-pending request after a reservation
interruption. The Desktop inbox confirms the response and keeps the
same-ID sibling actionable. The original Pocket receipt stays unknown.
A fresh Pocket approval for the settled request receives a refused
receipt. Recent Pocket decisions lists approvals answered on Pocket.

If a replacement approval reuses the session and prompt IDs, a decision
carrying the retired execution generation receives a refused receipt.
Desktop keeps the replacement actionable. A fresh decision using its
current generation can settle it and open its linked Work card.

After the gateway restarts, use the original payload for each receipt
check or identical resubmission, including its original instance and
epoch. The reservation stays unknown, the retired-generation attempt
stays refused, and the settled replacement stays applied. Desktop
shows one Pocket confirmation for the applied decision.

When Desktop stays open during the crash, **Reconnect** in the
Local inbox can try the restored gateway again after an interrupted
service-manager lookup. Once reconnected, the inbox refreshes the
confirmation. With Work enabled, **Open card** switches to the owning
Local profile and reads the original board and card. If the owning
Local gateway is disconnected after a restart, Desktop reconnects it
in the background. It keeps the sibling profile active until the owner
is ready. If the owner stays unavailable, the inbox shows a message
and you can try the link again.

Closing the inbox while the owner reconnects cancels the Work link.
Desktop keeps the selected profile even if the background reconnect
finishes. Reopen the inbox to follow the link again. A fresh click
can join the owner reconnect while it is still in progress.

If the owner reconnect fails, the inbox keeps the approval and the
current profile visible. The error leaves **Open card** available for
an explicit retry. If you activated **Open card** with the keyboard,
focus stays on that button through the failure so the next Enter
can retry it.

After the link opens, Escape closes the drawer and keeps the owning
profile and board active. If the card is shown in a board lane, focus
returns to that card so Enter can open it again. When the board is
available and the card is outside the current lanes or hidden by
filters, focus returns to **Filter cards**.

If a named board is archived while its linked drawer is open, the
Work event stream prompts the Desktop to check that board again.
A confirmed 404 replaces the card and its actions with **Board
unavailable**. Escape returns focus to the board picker.

When a board is recreated under the same slug, a fresh Work read
can resume its live event stream even after the earlier socket's
retries have ended. Desktop starts from the recreated board's
event tail. When Work follows the server's current board, a fresh
board read also carries the resolved slug. If that slug changes,
Desktop moves its live stream to the new board using the tail
from the same read. Older gateways still support recovery from
the board-unavailable notice through the board list.

If the Local gateway stops while Work is open, Work identifies
the disconnected or reconnecting state alongside the last loaded
board. **Reconnect** retries the active Local profile in place.
The selected board and filter stay visible during recovery, and
the existing event stream resumes on the recovered connection.

When Local reports that its service manager is unavailable,
Work names the profile that owns the affected gateway and
explains that the gateway needs to be started before reconnecting.
The explanation follows that connection when switching profiles
and clears after it recovers. When two Local profiles share a
connection, Work names the connection owner. The selected
profile stays active and keeps its board and filter.
