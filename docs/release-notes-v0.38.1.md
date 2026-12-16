# Hermes Legion v0.38.1 — Right-to-left team talk and monitor values

## Bots

- In the Team room, each "writer → reviewer" hand-off line keeps every handle in its own direction. In Arabic and other right-to-left languages the arrow now points from the sender to the receiver, and a Latin handle no longer swaps places with an Arabic one.
- In the Arabic bot monitor, recorded costs and model ids keep their own direction. A tiny cost such as "<$0.0001" no longer shows a mirrored "<", and model ids that end in punctuation stay in order.
- Screen readers in Russian read a hand-off as "от writer к reviewer", like the other languages, instead of reading the arrow.

Rebuild Desktop to use these changes. Checks used Desktop unit tests for the Team room and the bot monitor in Arabic, Russian and mixed scripts.

See [v0.38.0](release-notes-v0.38.0.md) for the previous release.
