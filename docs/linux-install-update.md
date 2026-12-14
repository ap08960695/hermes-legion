# Linux: isolated source installation and update

The Linux counterpart of [the macOS guide](macos-install-update.md). It starts from an
existing native (PM-managed) Hermes installation and builds the next version **beside**
it from one kit commit: upstream base, then `stable-full`, then `stable-overlay`
([overlay notes](stable-overlay.md)). The Mac builds the same commit the same way; there
is no machine-only source delta. Nothing here stops, restarts or edits the running
installation.

## 1. Choose the kit commit and a new directory

```sh
set -eu
export LEGION_ROOT=/path/to/hermes-legion          # a checkout of the chosen kit commit
export HERMES_HOME="$HOME/.hermes"                  # the existing home (PM store, installs/)
export NEW="$HERMES_HOME/update-staging/hermes-agent-legion-<kit-sha8>-<yyyymmdd>"
python3 "$LEGION_ROOT/scripts/verify_release.py"
test ! -e "$NEW"
base="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["upstream_commit"])' \
  "$LEGION_ROOT/patches/stable-full/manifest.json")"
full_manifest="$LEGION_ROOT/patches/stable-full/manifest.json"
overlay_manifest="$LEGION_ROOT/patches/stable-overlay/manifest.json"
```

## 2. Prepare the source

Clone the public upstream (or `--shared` from an existing local checkout whose object
store holds the base), then apply both layers with the gates between them:

```sh
git clone --filter=blob:none --no-checkout https://github.com/NousResearch/hermes-agent.git "$NEW"
git -C "$NEW" -c core.hooksPath=/dev/null checkout --detach "$base"
python3 "$LEGION_ROOT/scripts/verify_checkout.py" "$NEW" --phase base \
  --manifest "$full_manifest" --manifest "$overlay_manifest"
python3 "$LEGION_ROOT/scripts/prepare_desktop_source.py" --emit-patch | git -C "$NEW" apply --check -
python3 "$LEGION_ROOT/scripts/prepare_desktop_source.py" --emit-patch | git -C "$NEW" apply -
python3 "$LEGION_ROOT/scripts/prepare_desktop_source.py" --emit-overlay | git -C "$NEW" apply --check -
python3 "$LEGION_ROOT/scripts/prepare_desktop_source.py" --emit-overlay | git -C "$NEW" apply -
python3 "$LEGION_ROOT/scripts/verify_checkout.py" "$NEW" --phase installed \
  --manifest "$full_manifest" --manifest "$overlay_manifest"
```

Any refusal stops here. Never force a checkout, repin a hash or patch the running tree.

## 3. Dependencies through native PM

Use the store Python named in the existing `<tree>/.hermes/bin/hermes` launcher. PM
creates `installs/<sha256(NEW)[:16]>` and `$NEW/.hermes/bin/hermes`; it does not repoint
launchers it does not own. Record launcher hashes first and compare after. **Never run
`pm gc`** while the old tree is a rollback target.

```sh
sha256sum ~/.local/bin/hermes* "$HERMES_HOME"/bin/* > launchers.before 2>/dev/null || true
(cd "$NEW" && "$STORE_PYTHON" -m pm.cli install)
sha256sum -c --quiet launchers.before
HERMES_HOME="$(mktemp -d)" "$NEW/.hermes/bin/hermes" --version
```

## 4. Desktop package

`hermes desktop --skip-build` launches an already packaged app, so package it now with an
isolated home:

The launcher finds its committed dependency environment through `$HERMES_HOME/installs`,
so the isolated home links the existing `installs` and `tools` read-only. `--build-only`
also (re)registers `~/.local/share/applications/com.nousresearch.hermes.desktop` and its
icons for the **new** tree: back the entry up first and restore it until the switch.

```sh
build_home="$(mktemp -d)"
ln -s "$HERMES_HOME/installs" "$build_home/installs"; ln -s "$HERMES_HOME/tools" "$build_home/tools"
entry=~/.local/share/applications/com.nousresearch.hermes.desktop
cp -p "$entry" "$entry.pre-build" 2>/dev/null || true
HERMES_HOME="$build_home" HERMES_DESKTOP_HERMES_ROOT="$NEW" "$NEW/.hermes/bin/hermes" desktop --build-only
[ -e "$entry.pre-build" ] && mv "$entry.pre-build" "$entry"
ls "$NEW/apps/desktop/release/linux-unpacked/"
```

Linux headless Desktop checks (GPU off) include the systemd control walkthrough:
`HERMES_DESKTOP_DISABLE_GPU=1 HERMES_E2E_RECONNECT_PYTHON=<venv python> HERMES_E2E_RECONNECT_OUTPUT=<dir> xvfb-run -a npx playwright test e2e/local-gateway-systemd-control.spec.ts e2e/local-gateway-service-status.spec.ts`
(from `apps/desktop`; it replaces only `systemctl --user` with a recording fixture).

The packaged feed names `ap08960695/hermes-legion`; the source updater reports
`legion-kit` and never checks upstream.

## 5. Tests and switch

Run `patches/stable-full/test-selection.json` and then
`patches/stable-overlay/test-selection.json` on a `__pycache__`-free copy, and
`scripts/test_linux_desktop_pets.py` headless. Switching the live tree (symlink,
gateway user unit, first start with its additive migrations) is a separate,
operator-approved window with a database snapshot taken while the units are stopped.

## Gateway service and Desktop control

The gateway runs as the kit user unit `hermes-gateway.service` (`hermes gateway install`
writes it; `HERMES_HOME` pinned, `ExecStart=<tree>/.hermes/bin/hermes gateway run`).
Machine-specific settings go in drop-ins under `hermes-gateway.service.d/`, not in the
unit. Desktop's **Settings → Local gateway status** can Start, Stop (with confirmation)
and Restart that unit; after a Desktop Stop it attaches only and never starts a second
gateway. `hermes gateway ensure` starts the same unit when it is installed.

## Next update (both machines)

Fetch the new kit commit, repeat sections 1–5 into a **new** directory, rehearse
migrations on copies, then switch. Keep the previous tree until the new one is accepted.
