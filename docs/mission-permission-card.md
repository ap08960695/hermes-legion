# Mission permission card (Desktop, owner idea 7)

**What this team may use** shows where a team may write, which tools it has,
which actions stop for your approval, and what is not known. It appears in two
places:

- in **Plan a mission**, open, as soon as a plan is previewed (before Start);
- in every card's drawer, closed; it is read when the drawer opens, so a bypass warning (approvals off, YOLO) shows above the folded card.

The card is for information only, and it says so: Hermes does not enforce it,
and the settings can change before the work starts. It shows the settings of
the profile, not of one mission (the gateway has no per-mission policy yet).
There is no "confirm scope" button and Start does not wait for the card,
because neither would enforce anything.

Rules the panel keeps:

- Approvals off, or YOLO active, is shown as a red warning at the top, never
  folded away.
- `terminal_bound: false` reads "Terminal commands are not limited to these
  folders": write roots bind the file tools only.
- A field the gateway did not send reads "not reported", never "no" or "none".
  The `unknown` list is always shown; unknown keys appear as sent.
- Deny and allow rules are shown as counts only.
- Accounts are not in the v1 card, so the Accounts section says "not reported".
- The panel keeps the `version` it last saw per connection and profile (in
  memory). When a later read differs it says "Changed since you last looked."

## Mock shape (Desktop transport for the gateway design)

The gateway design (gateway lane, DESIGN-idea7, section 3A) defines the card as
the Pocket socket method `pocket.permission.card.read {profile_name,
session_id}`. Desktop has no room session and talks HTTP through the kanban
plugin, so the panel reads:

```
GET /api/plugins/kanban/permission-card?board=<slug>   (owner-only)
```

for the profile the Desktop is connected to. The body is the design's card
unchanged:

```json
{"protocol": "pocket-permission-card-v1", "version": "sha256:<hex>",
 "profile": "captain", "project_id": "p_12", "enforcement": "display_only",
 "approvals": {"mode": "manual", "bypass_active": {"yolo": false, "mode_off": false},
               "deny_rule_count": 3, "allowlist_count": 12, "hardline": "always"},
 "workspace": {"room_cwd": "/srv/proj", "write_roots": ["/srv/proj/out"],
               "terminal_bound": false, "card_workspace_kinds": ["worktree"]},
 "tools": {"toolsets": ["file", "terminal", "web"], "source": "profile_config"},
 "autonomy": {"self_goal": false, "delegated_decisions": false},
 "unknown": ["mcp_server_tools", "plugin_guards", "worker_profile_overrides",
             "worker_env_write_roots", "other_session_yolo"]}
```

Without a room session, `room_cwd` and `bypass_active.yolo` may be null; the
panel then shows "not reported". Another `protocol` value shows "This gateway
sends a permission card this app cannot read." 404 says the gateway cannot
show a permission card yet; 401/403 says only the owner can see it.
