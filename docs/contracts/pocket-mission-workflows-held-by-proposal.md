# Contract delta: optional `held_by` on `/schedules/list` items (round 75)

Status: CONTRACT TEXT, built in src `09c2b7268e` (round 75, lead pick; owner may change).
Not live until the next deploy after the lead review (B33). The file name keeps
"proposal" so earlier links still resolve.

Applies to `POST /api/pocket/mission-workflows/v1/schedules/list`. Additive inside v1:
the capability stays `pocket_mission_workflows: "v1"`. android-next already tolerates the key.

## Why

A schedule fires one card at a time. While its newest card is not `done`, `skipped`
or `archived` (for example `blocked` after the retry loop gave up, or waiting in Review),
every later fire is skipped (`skipped_open`) and creates nothing. Without this key the
schedule looks healthy but no longer runs.

## Item shape

Each `items[]` entry has one more key, always present from this release on:

```json
"held_by": {"card_id": "t_54025f8e", "status": "blocked", "since": 1796281200}
```

- `card_id`: the newest card of this schedule. It is the same card the fire checks.
- `status`: the raw card status (`todo`, `ready`, `running`, `review`, `blocked`, ...).
- `since`: the card's creation time (epoch seconds). The card has been open since then.
  It is not the time the card entered its current status.
- `null` when:
  - no card of the schedule is open (the newest card is `done`, `skipped` or `archived`, or there is none);
  - the board cannot be read now, or the schedule's mission lives on a board this dashboard does not serve
    (same rule as `results: null`);
  - the newest card belongs to another room than the scope room. The gateway never names a card of
    another room, so here `null` means "unknown to this scope", not "free".
- Scope: the schedule must pass the existing room scope first. A schedule of another room is not listed.

## Closed schema

The item key set is now exactly `id, title, cadence, next_run_at, paused, results, held_by`.
Any other unknown key is still a contract violation. Server test:
`tests/hermes_cli/test_pocket_mission_workflows.py::test_schedules_list_results_states_and_redacted_summary`
and `::test_schedules_list_held_by_only_for_an_open_newest_card_of_this_room`.

## Rollback

A rollback to B32 or older removes the key. Clients must treat a missing key as "unknown",
the same as `null`.

## Also on the Desktop/team route

`GET /api/plugins/kanban/schedules` sends `held_by` on each row since round 74 (same newest-card rule,
without the room check on the card).
