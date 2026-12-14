# Mission launch preview (Desktop, owner idea 1)

Open **Plan a mission** on a board, write the outcome you want, and press
**Preview plan**. The gateway proposes a team, the steps (who, after which
step, about how long), the expected outputs, what will need your approval, and
what is not known yet. Nothing is created by the preview.

**Start mission** starts exactly the plan you saw: it is bound to that
preview. If you edit the outcome, Start goes away until you preview again. If
the plan or the board changed since the preview, the gateway refuses the start
(409) and the panel asks you to preview again; an expired preview (410) says so.

If the reply to Start is lost, the panel never sends Start again on its own.
It says it is not sure the mission started and offers **Check whether it
started**, a read-only lookup. Only when the gateway answers that it did not
start does Start come back. A started mission offers **Open mission card**.

Team, timing and outputs are estimates; the panel says so. A gateway without
the routes says it cannot preview missions yet (404); a non-owner is told only
the owner can launch missions (403).

## Mock shape (no gateway design existed on 2026-12-03)

The Desktop panel runs on this shape. The gateway lane owns the server side,
including the authority and state recheck at launch time.

```
POST /api/plugins/kanban/missions/preview?board=<slug>   body { "outcome": "…" }
owner-only; creates nothing
{
  "token": "…",                      // binds Start to this exact plan, board state and caller
  "objective": "Ship the episode 3 trailer",
  "team":    [{ "bot": "lead", "role": "Captain" }],
  "steps":   [{ "id": "s1", "title": "Pick the shots", "bot": "writer" | null,
                "after": ["s0"], "estimate_minutes": 30 | null }],
  "outputs": [{ "name": "trailer.mp4", "step": "s2" | null }],
  "approvals": ["Publish to the channel"],
  "unknowns":  ["Music licence"]
}

POST /api/plugins/kanban/missions/launch?board=<slug>    body { "token": "…" }
-> 200 { "root_id": "t_…" }          // idempotent per token: a repeat returns the same root
-> 409 plan or board changed since the preview; 410 token expired

GET  /api/plugins/kanban/missions/launch?board=<slug>&token=…   read-only
-> { "state": "started", "root_id": "t_…" } | { "state": "not_started" } | { "state": "expired" }
```

Server notes: the token must recheck owner authority and the board state at
launch; launch must be idempotent per token, so a Start after a lost reply
cannot create a second mission even if a client resends.
