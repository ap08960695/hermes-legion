# Desktop Work ideas and try-sets smoke

One Playwright-for-Electron spec drives the real Desktop against a real, disposable gateway: the
ideas list, accept, dismiss, start a try-set, pick a way, and discard a set with its confirmation.
It takes a screenshot at each step. No bots run, no provider is called (the mock server records zero prompts).

- Spec: `apps/desktop/e2e/local-work-plans.spec.ts`; seed and read-back: `apps/desktop/e2e/work-plans-fixture.py`.
- Run: `apps/desktop/scripts/run-work-plans-smoke.sh`. It needs a built `dist/` (`npm run build`) and
  `HERMES_E2E_WORK_CREATE_PYTHON`, a Python that can import `hermes_cli`.
  `HERMES_E2E_GATEWAY_ROOT` points at the gateway tree (default: this checkout).
  `HERMES_E2E_SMOKE_OUT` sets where screenshots and `gateway.log` go.
- The spec creates a fresh temp home with its own profiles, starts a loopback `gateway run` in it, and in
  `finally` stops that gateway and deletes the home. It never touches your real home or ports.
- Linux: the script uses `xvfb-run` when `DISPLAY` is empty. macOS: run it as is (Electron opens a window).
  Run the same spec on both before calling a failure platform-specific.
- The fixture marks ways as Review by SQL (the dispatcher is off), so the pick step does not need a worker run.

Linux result and screenshots for the build that landed this: `.lane/evidence/r74/`.

## Board changes, week summary and card watch smoke

`apps/desktop/scripts/run-work-features-smoke.sh` (spec `e2e/local-work-features.spec.ts`, seed `e2e/features-fixture.py`) uses the same
env vars and disposable-gateway rules as above. It opens the panels from the keyboard, plants the visit marker, makes a card stop for
input and checks the change list after a reload, checks the week summary and its coverage line, checks both panels at a 420 px pane
width for sideways overflow, arms a watch on a card, makes it need input and checks that exactly one notice appears. Decision history
needs a live chat session with a recorded decision and is not covered.
