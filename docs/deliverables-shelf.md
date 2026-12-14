# Deliverables shelf (Desktop, owner idea 4)

Open **Deliverables** on a board (next to **Unblock map**) to see the latest
finished outputs of that board, pictures first. The panel is closed by default
and reads nothing until you open it.

Each row shows a small preview (or a file-type tile), the file name, the card
it came from, the bot, the mission, when it finished, and the review status that
was recorded at handoff. Use the file name to save the file, the card title to
open the card, and **Copy path** to copy the recorded path. The path itself is
not printed in the row. A row with no recorded file says **No saved file** and
offers neither save nor copy.

**Bot** and **Mission** filter on the gateway. Their choices come from the
first read of the board and stay while you filter. **Show more outputs** reads
the next page; the count ends in `+` until the last page is read.

Recorded review is not proof that the file is still there or unchanged; the
panel says so. A preview that fails to load is replaced by the file-type tile.
A gateway without the route says it has no shelf yet (404); a non-owner is
told only the owner can see it (403).

## Mock shape (no gateway design existed on 2026-12-03)

The Desktop panel runs on this shape. The gateway lane owns the server side.

```
GET /api/plugins/kanban/deliverables?board=<slug>&limit=24[&cursor=<c>][&bot=<profile>][&mission=<root card id>]
owner-only; 403 for others; 404 on a gateway without it

{
  "items": [{
    "id": "o1",                       // stable per output
    "task_id": "t_ab12",              // card that produced it
    "title": "Review the poster set", // card title
    "assignee": "reviewer",
    "mission": { "root_id": "t_root", "title": "Episode 3 launch kit" } | null,
    "name": "poster-ep3.png",
    "stored_path": "/…/poster-ep3.png" | null,   // same field the card's outputs use
    "thumbnail": "data:image/png;base64,…" | null,
    "finished_at": 1764730000,        // seconds
    "review": "accepted" | "pending" | "none" | <other: shown as unknown>
  }],
  "facets": { "bots": ["…"], "missions": [{ "root_id": "…", "title": "…" }] } | null,  // first page only
  "next": "<cursor>" | null,
  "truncated": false
}
```

Server notes:

- Newest first. Only outputs of cards the caller may read on that board.
- `thumbnail` is made by the gateway, small (about 96 px, a few KB), and only
  for images. Desktop never reads image bytes itself: `hermes-media://` serves
  audio and video only, and a full-file data URL per row would be too heavy.
- `review` comes from the delivery verification already on the card
  (`accepted` once the receipt is valid); `none` when no review was asked.
- `facets` lists every bot and mission with outputs on the board (bounded),
  so filters work beyond the first page.
