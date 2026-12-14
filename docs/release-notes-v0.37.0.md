# Hermes Legion v0.37.0 — Keyboard review and card notifications

## What you will notice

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

Full technical list: [CHANGELOG.md](../CHANGELOG.md).
