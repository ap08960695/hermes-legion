# Stable overlay: Pocket server layer, Linux gateway control, Legion update identity

`patches/stable-overlay/` is a layer applied **after** `patches/stable-full/` to the same
pinned upstream commit. Its manifest pins each file's image after stable-full (the
`before_sha256`, or `null` for a new file) and the final image (`after_sha256`). Both
machines (Mac and ai) build from the same kit commit with the same two layers; there is
no machine-only source delta.

**Ships together.** `stable-full` does not stand alone: the `main.ts` wiring that starts the
terminal and file IPC with the user-input gate, and registers the `hermes-preview` scheme, lives
in this overlay. `scripts/verify_checkout.py` refuses a `stable-full` manifest without the
overlay layer, and with `--phase installed` refuses a `main.ts` that lacks that wiring
(`recentUserInput:`, the `PREVIEW_PROTOCOL` scheme and `protocol.handle`).

## What it contains

- **Pocket server ports** that the Pocket app uses today: pets (`pocket.pet.*`), card
  actions with skip/archive provenance (`pocket.card.action*`, `tasks.archived_from_status`,
  `pocket_card_intents`), mission cost read (`pocket.mission.cost`), the scoped ticket
  issuer (`/api/auth/pocket-scoped-ticket/{feature}`, `HERMES_POCKET_SCOPED_MODE`), and the
  canonical Pocket base they stand on (`session_pocket_{board,chat,events,hub,inspection,owner,scoped_read,text,transcript,work}`,
  `tui_gateway/pocket_*`, native handoff, mobile OAuth redirects, strict refresh).
- **Both Pocket surfaces.** The stable-full Pocket RPC surface
  (`session_pocket_{rpc,scope,inbox,read,decisions}`) serves a profile that was provisioned
  with `session_pocket_scope.set_account_grants` (any `gateway.pocket.grants.v1:` row in its
  `state_meta`): its `pocket.*` methods, `gateway.ready` features and `pocket_context`
  projection, with its grant semantics. An unprovisioned profile keeps the ported owner
  model for the names both define (`pocket.owner_inbox.{list,decide,receipt}`,
  `pocket.authority.read`, `pocket_context`). `owner_inbox.*` (Desktop) is unchanged.
- **Linux Local gateway control.** `hermes_cli/gateway_service_systemd.py` and
  `apps/desktop/electron/gateway-service-control.ts` let Desktop start, stop and restart the
  default home's kit `hermes-gateway.service` user unit (the unit `hermes gateway ensure`
  itself verifies and starts), with a stop confirmation. A Desktop Stop writes
  `$HERMES_HOME/gateway.stop-held`: every `gateway ensure` client (Desktop, dashboard, Pocket,
  CLI) then leaves the stopped unit stopped (`operator_stopped`) instead of starting it, and
  Desktop's own reconnects attach only. Start and Restart lift the hold. systemd's own
  `Restart=always` and a manual `systemctl --user start` are unaffected. macOS is unchanged.
  Review stop impact shows active work and claims before either destructive action.
  The helper checks current drain acknowledgment and claim admission again at
  execution. Interrupting a verified live service requires explicit confirmation.
- **Pocket missions** ([pocket-missions.md](pocket-missions.md)): provenance mission membership
  (`hermes_cli/kanban_missions.py`, including `room_chat` provenance recorded by `kanban_create`) read by
  `pocket.missions.read`, scoped `pocket.mission.view` (`mission_read`) and `pocket.mission.usage`
  (`cost_read`; sealed usage-ledger summaries or observed session totals), and Desktop
  `GET /api/plugins/kanban/missions` (Local Home step rails). `gc_events` keeps creator lineage. Opt-in
  usage ledger `agent/usage_ledger.py` (`HERMES_USAGE_LEDGER=capture`). Pocket update channel
  `/api/auth/pocket-updates/*` (`HERMES_POCKET_UPDATES_DIR`).
- The stable-full Pocket route fails closed (`unavailable`) when the profile store cannot be read.
- **Legion update identity.** `hermes_cli/legion_release.py` marks a kit-built tree. Desktop's
  source updater reports `legion-kit` (no upstream check, no fallback to
  `NousResearch/hermes-agent`); the packaged feed defaults to `ap08960695/hermes-legion`.

## Apply

Run `python3 scripts/prepare_desktop_source.py "$LOCAL_GIT" "$NEW"` for a
source-only tree. The preparer checks both layers against local objects, including
the stable-full asset sidecar. For a Git checkout follow the platform install
guide. The preparer's `--emit-patch` and `--emit-overlay` options emit the two
verified patches in apply order.

Every build and gate runs on stable-full + stable-overlay; no gate builds stable-full
alone. stable-full by itself is not a buildable Desktop tree (V36: the `main.ts` lines that
wire the terminal and file IPC and the `hermes-preview` scheme come from the overlay).

To reverse an isolated Git checkout, pipe `--emit-overlay` to
`git -C "$NEW" apply --reverse` before reversing `--emit-patch`. Verify the
installed stack before reversal and run the base check afterward. When stable-full
changes a path the overlay also changes, reconcile the code and regenerate the
overlay and its hashes together.

## Tests

`patches/stable-overlay/test-selection.json` lists the Python and Desktop files to run on
the stacked tree after the stable-full selection (one Python worker under a memory cap).
