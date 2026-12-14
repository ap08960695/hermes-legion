# macOS: isolated source installation and update

This guide starts from an **existing, working native Hermes installation**. It is not a bootstrap installer for a blank Mac. The companion tools need Python 3.9 or newer and Git; native Hermes needs its own upstream-managed interpreter and dependencies. The accepted pilot used Apple Silicon, macOS 27, the system Python 3.9 for companion tools, and an existing Python 3.13 for Hermes. No provider authentication, quota change or model request was used.

## Choose the patch base first

The numbered source-apply walkthrough uses the current consolidated stable kit.
The historical cumulative kit and the optional role unit remain alternatives:

| Patch | Required upstream | Preparation instructions |
| --- | --- | --- |
| Consolidated stable kit | v0.22.5, pinned in `patches/stable-full/manifest.json` | Sections 1–4 below |
| Historical cumulative kit | v0.22.2, pinned in `patches/manifest.json` | [Historical installation guide](installation-and-rollback.md) |
| Role-specific THINK/ACTION | v0.22.5, pinned in `patches/stable-role-workflows/manifest.json` | [Fresh role-workflow checkout](stable-role-workflows.md#apply-to-a-fresh-isolated-checkout) |

Choose one full patch for a fresh matching checkout. Do not apply the cumulative
patch to v0.22.5, stack it with the role unit, or reuse the old Python 3.13 pilot
interpreter as evidence that a new upstream environment is compatible. Prepare
the matching frozen environment through native Hermes PM, preserving the
installation's existing extras and plugin selection. CLI, Desktop and adoption
checks below remain separate requirements for each route.

The pilot applied public releases **v0.6.43 and v0.6.44** to separate clean checkouts, launched each CLI, and reopened the same synthetic session/search database after switching versions. That proves source installation and fixture continuity. It does not prove authentication, a real bot loop or production migration. **Use v0.6.45 or newer for the repaired Python 3.13 Desktop startup:** the subsequent native Desktop test found a missing `Path` import in the earlier backend. Read the [verification record](verification.md) for the repair and Desktop acceptance limits.

## 1. Select an existing runtime and a fresh trial directory

Keep the original source, application bundle and private home intact. Quit nothing
and copy no credentials or history. A PM-managed install keeps its dependencies
outside the source tree: `source/venv/bin/python` may not exist. The Python at the
first `exec` in `source/.hermes/bin/hermes` is the existing **store Python**;
it is not by itself the dependency-carrying interpreter for a fresh trial.

Set the existing home/source and that published store-Python path below. Read the
committed selection through native PM helpers without bootstrapping the owner app,
installing dependencies or guessing a generation path. The resolver prints only
the selected interpreter. Missing or invalid committed state must stop this recipe;
repair it separately through native PM. Legacy non-PM installations keep their
own interpreter contract and need their corresponding validation recipe.

```sh
set -eu
export HERMES_EXISTING_HOME="$HOME/.hermes"
export HERMES_EXISTING_SOURCE="$HERMES_EXISTING_HOME/hermes-agent"
export HERMES_BOOTSTRAP_PYTHON="/absolute/path/from/the/installed/launcher/python3"
test -x "$HERMES_BOOTSTRAP_PYTHON"
HERMES_NATIVE_PYTHON="$(
  env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin HOME="$HOME" \
    HERMES_HOME="$HERMES_EXISTING_HOME" \
    "$HERMES_BOOTSTRAP_PYTHON" -I -B -S - "$HERMES_EXISTING_SOURCE" <<'PY'
import os
from pathlib import Path
import sys
source = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(source))
from pm.environments import committed_venv, venv_python
environment = committed_venv(source)
if environment is None:
    raise SystemExit("No committed dependency environment; use native PM separately")
python = venv_python(environment)
if not python.is_file() or not os.access(python, os.X_OK):
    raise SystemExit("Committed dependency interpreter unavailable")
print(python)
PY
)"
export HERMES_NATIVE_PYTHON
export LEGION_TRIAL="$HOME/HermesLegionTrial"
test -d "$HERMES_EXISTING_SOURCE/.git"
test -x "$HERMES_NATIVE_PYTHON"
"$HERMES_NATIVE_PYTHON" -I -B -S -c 'import sys; assert sys.prefix != sys.base_prefix, "This probe requires a dependency venv whose prefix survives -S"'
test ! -e "$LEGION_TRIAL"
umask 077
mkdir "$LEGION_TRIAL"
mkdir "$LEGION_TRIAL/runtime-home"
mkdir "$LEGION_TRIAL/tmp"
```

The site-hook-free probe was verified with native Python 3.14.9, where `-S`
retains the venv prefix. If the prefix check fails on an older/different runtime,
stop this recipe and use that installation's supported validation path. Do not
upgrade Python or forge its prefix to make a smoke check pass.

Use a physical output parent. On macOS, temporary paths spelled through `/var` can resolve under `/private/var`; the setup exporter intentionally refuses linked ancestors. Resolve your chosen parent before creating a new output directory. Do not relax the symlink guard or reuse an incomplete output.

## 2. Prepare one version beside the original

Start in an already downloaded Legion release, whose inventory you have verified. Use the [installation guide](installation-and-rollback.md) for a public upstream clone. When the exact base objects already exist locally, this alternative avoids another network transfer:

```sh
export LEGION_ROOT="$(pwd -P)"
python3 "$LEGION_ROOT/scripts/verify_release.py"
export HERMES_CHECKOUT="$LEGION_TRIAL/source-first"
legion_base_commit="$(python3 -c 'import json; print(json.load(open("patches/stable-full/manifest.json"))["upstream_commit"])')"
test ! -e "$HERMES_CHECKOUT"
GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 git -c core.hooksPath=/dev/null -c maintenance.auto=false clone --shared --no-checkout "$HERMES_EXISTING_SOURCE" "$HERMES_CHECKOUT"
GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 git -C "$HERMES_CHECKOUT" -c core.hooksPath=/dev/null -c core.autocrlf=false -c gc.auto=0 checkout --detach "$legion_base_commit"
python3 "$LEGION_ROOT/scripts/verify_checkout.py" "$HERMES_CHECKOUT" --phase base \
  --manifest "$LEGION_ROOT/patches/stable-full/manifest.json" \
  --manifest "$LEGION_ROOT/patches/stable-overlay/manifest.json"
python3 "$LEGION_ROOT/scripts/prepare_desktop_source.py" --emit-patch | git -C "$HERMES_CHECKOUT" apply --check -
python3 "$LEGION_ROOT/scripts/prepare_desktop_source.py" --emit-patch | git -C "$HERMES_CHECKOUT" apply -
python3 "$LEGION_ROOT/scripts/prepare_desktop_source.py" --emit-overlay | git -C "$HERMES_CHECKOUT" apply --check -
python3 "$LEGION_ROOT/scripts/prepare_desktop_source.py" --emit-overlay | git -C "$HERMES_CHECKOUT" apply -
python3 "$LEGION_ROOT/scripts/verify_checkout.py" "$HERMES_CHECKOUT" --phase installed \
  --manifest "$LEGION_ROOT/patches/stable-full/manifest.json" \
  --manifest "$LEGION_ROOT/patches/stable-overlay/manifest.json"
```

A shared clone borrows the original Git object store. Keep that store available and do not prune it while the trial depends on it. This is an experiment-space saving, not an independent backup. Missing objects, a different base or changed files must stop preparation; do not force a checkout, fetch implicitly or patch the running installation.

## 3. Check the native CLI without private state

The following child receives no inherited token variables. Its home, source and
dependency-carrying interpreter are explicit. `-I -B -S` skips ambient Python
paths, bytecode writes and site startup hooks; only the selected dependency
directories and trial source are added. Missing editable plugins or prerequisites
are a stop condition, not permission to install or drop this boundary.
`--version` checks native startup, not provider access. Lazy installation is disabled.

```sh
env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin \
  HOME="$LEGION_TRIAL/runtime-home" \
  HERMES_HOME="$LEGION_TRIAL/runtime-home/.hermes" \
  TMPDIR="$LEGION_TRIAL/tmp" \
  HERMES_DISABLE_LAZY_INSTALLS=1 GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 \
  LANG=en_US.UTF-8 \
  "$HERMES_NATIVE_PYTHON" -I -B -S -c '
import runpy, sys, sysconfig
source = sys.argv.pop(1)
sys.path[:0] = [source, sysconfig.get_path("purelib"), sysconfig.get_path("platlib")]
runpy.run_module("hermes_cli.main", run_name="__main__", alter_sys=True)
' "$HERMES_CHECKOUT" --version
```

The reported Hermes/upstream version is **not** the Legion release identifier.
Keep release inventory, source hashes and loaded module path as identity evidence.
If an acceptance guard denies Git metadata subprocesses, version text can say
`vunknown`; it does not invalidate matching source hashes or establish version
metadata readiness. This command alone is not network isolation.

For fixture-backed continuity, admit only the new synthetic home explicitly:

```sh
mkdir -p "$LEGION_TRIAL/runtime-home/.hermes"
printf 'Hermes Legion synthetic native acceptance\n' > "$LEGION_TRIAL/runtime-home/.hermes/.legion-synthetic"
env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin \
  HOME="$LEGION_TRIAL/runtime-home" HERMES_HOME="$LEGION_TRIAL/runtime-home/.hermes" \
  TMPDIR="$LEGION_TRIAL/tmp" HERMES_DISABLE_LAZY_INSTALLS=1 \
  GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 LANG=en_US.UTF-8 \
  "$HERMES_NATIVE_PYTHON" -I -B -S \
  "$LEGION_ROOT/verification/native_source_runtime.py" seed \
  "$HERMES_CHECKOUT" "$LEGION_TRIAL/runtime-home/.hermes"
```

The standalone assertion fixture checks PM selection without an in-tree venv,
invalid committed-state refusal, native config/profile creation and a registered
local search over synthetic older text. It checks unrelated settings, fallback
policy and retained bytes. It refuses a seed replay; never add the marker to an
owner home. Run with the existing network/process controls required by your
environment. No provider or embedding request is part of this fixture.

## 4. Test an update without overwriting the old version

Download and verify the next Legion release into another directory. Repeat step 2
with its `LEGION_ROOT` and a **new** `HERMES_CHECKOUT`, such as
`$LEGION_TRIAL/source-next`. Repeat the startup command with the same trial home.
Run the fixture command with `verify` in place of `seed`; it must recover the same
settings, profile and search content without changing the watched fixture bytes.
The old source may then run `verify` against that same state; never restore an
older database to simulate rollback. Keep both source directories until acceptance.

Use only synthetic fixture data for compatibility testing. Do not open the same SQLite database concurrently in old and new trials. Retaining a fixture is not enough to prove compatibility with every existing production database or future schema change. A source rollback must never restore an old live database or rewind notification receipts.

### Managed-runtime acceptance (v0.8.47)

On a real ARM64 Mac, the old in-tree-venv precondition failed. The native PM
resolver selected the committed Python 3.14.9 dependency environment read-only.
Fresh pinned v0.22.5 checkouts accepted the v0.8.37 and current kit patches with
983 and 993 exact installed hashes. Separate native processes seeded, updated and
reopened the same synthetic settings/profile/search state; watched bytes remained
unchanged. A missing-session read failed as expected. Bare store Python with its
store bound still refused an uncommitted trial environment.

The extra macOS OS sandbox was unavailable (`sandbox_apply` refused it). Trusted
Python children instead ran self-tested audit guards before dependencies/Hermes
imports, denying sockets, processes, out-of-trial Python writes and protected
owner-state Python reads. Native Git metadata probes and an IPv6 capability probe
were denied; version output was degraded. Audit coverage does not contain every
native-extension operation or prove complete network isolation. Outer filesystem
permissions separately protected owner files. No owner config/profile/database,
service, timer, pause or ESTOP was changed, and no provider work was requested.

This proves the listed source/runtime compatibility and synthetic continuity on
Mac. It is not installed-app activation, Desktop UX, original-session adoption,
live goal judging, Linux runtime proof or a performance saving. Native kit bytes
and dependencies are unchanged; only the companion recipe/fixture changed.

### Check frozen PM inputs on Apple Silicon

Before an offline frozen PM staging run, put the original wheel files and
standalone Python archive in local directories. Use the patched upstream
checkout, whose `pm/uv.lock` supplies the PM worker's dependency wheel digests
and whose `pm/lock.json` supplies the `darwin-arm64` Python archive digest.

```sh
"$HERMES_BOOTSTRAP_PYTHON" "$LEGION_ROOT/scripts/verify_frozen_pm_inputs.py" \
  "$HERMES_CHECKOUT" --wheelhouse "$PM_WHEELHOUSE" --archives "$PM_ARCHIVES"
```

Use Python 3.11 or newer for this command. It reads local files and exits zero
only when every locked wheel and the archive match. Keep the original filenames
so each missing or mismatched file is identifiable. Installed distributions and
an extracted interpreter cannot establish the hashes of their original files.
Matching hashes establish input identity. Frozen runtime staging is a separate
check using the pinned PM toolchain and a clean trial home.

## 5. Keep Desktop activation separate

Passing the CLI checks does not rebuild an installed `.app`. Desktop needs native Apple Silicon/Intel dependencies, a build of the patched renderer/main/preload and the normal platform packaging lifecycle. A Linux build or a copied renderer alone is insufficient.

For a trial, use a distinct application directory and isolated user-data/home. Inspect build input receipts and lockfiles before reusing prepared dependencies. The native build pipeline can consume admitted cached inputs; it must not silently download missing suppliers or change an existing environment. A successful local package is not Apple notarization or a public signed distribution. Never overwrite the original application, change its credentials, force-quit work or unlock the screen merely to finish a test.

The pilot reused APFS copy-on-write copies of existing workspace dependencies and prepared native/packager inputs. Both dependency lockfiles and the native/packaging recipe identities matched before admitting the copied inputs in the trial. It did not copy an existing `dist`, provider configuration or user home. This is narrower than a fresh dependency installation; do not just copy a receipt to another source path or mark unknown inputs current.

After preparing dependencies and admitting receipts **for the trial source**, these are the native build/package entrypoints used. Choose an existing supported Node executable and a fresh package output; the prepared packager path below targets Apple Silicon. An Intel Mac requires its own `darwin-x64` inputs. Every build child has external networking denied here.

```sh
export HERMES_NODE="$(command -v node)"
test -x "$HERMES_NODE"
export LEGION_MAC_OUTPUT="$LEGION_TRIAL/desktop-package"
test ! -e "$LEGION_MAC_OUTPUT"
mkdir "$LEGION_TRIAL/build-home" "$LEGION_TRIAL/build-tmp"
cd "$HERMES_CHECKOUT/apps/desktop"
legion_mac_build() {
  env -i PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin \
    HOME="$LEGION_TRIAL/build-home" TMPDIR="$LEGION_TRIAL/build-tmp" \
    NODE_OPTIONS=--max-old-space-size=4096 CSC_IDENTITY_AUTO_DISCOVERY=false \
    GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 \
    ELECTRON_SKIP_BINARY_DOWNLOAD=1 npm_config_offline=true \
    HERMES_DISABLE_LAZY_INSTALLS=1 \
    sandbox-exec -p '(version 1)(allow default)(deny network*)' "$HERMES_NODE" "$@"
}
legion_mac_build scripts/build.mjs
legion_mac_build scripts/run-electron-builder.mjs \
  --prepared build/packager/darwin-arm64/prepared.json \
  --native-deps build/native-deps --dir --mac --arm64 --publish never \
  "-c.directories.output=$LEGION_MAC_OUTPUT"
```

Before building, run the packaging command above with `--validate-only`
added. It checks the prepared receipts and both lock-pinned builder
packages without launching the packager. Prepare fresh receipts for the
current source whenever the packaging recipe changes.

The child environment excludes inherited provider and Apple credentials. The renderer used a 4 GiB Node heap ceiling; the upstream packaging wrapper sets its own larger ceiling. Neither ceiling is a measured RSS result or a limit on Hermes workers.

Disabling certificate discovery can leave an unsigned bundle. In the pilot, the initial package completed but failed `codesign --verify --deep --strict`; packaging exit zero was insufficient. A **separate copied trial package** was sealed using the already installed `@electron/osx-sign` library, ad-hoc identity `-`, native main/inherited entitlement files, no timestamp, and disabled automatic entitlement/provisioning-profile changes. Its strict signature check passed. This uses no Apple account and is not notarization. Do not pass `-c.mac.identity=-` to this pinned electron-builder 27: that obsolete field is rejected by its schema. Do not change the native signing configuration or use a real certificate as a workaround.

For that **local-only** signing check, after the build/package commands succeed:

```sh
export LEGION_MAC_SIGNED="$LEGION_TRIAL/desktop-package-signed"
test ! -e "$LEGION_MAC_SIGNED"
/bin/cp -cR "$LEGION_MAC_OUTPUT" "$LEGION_MAC_SIGNED"
export LEGION_MAC_APP="$LEGION_MAC_SIGNED/mac-arm64/Hermes.app"
env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin \
  HOME="$LEGION_TRIAL/build-home" TMPDIR="$LEGION_TRIAL/build-tmp" \
  sandbox-exec -p '(version 1)(allow default)(deny network*)' \
  "$HERMES_NODE" --input-type=module - "$HERMES_CHECKOUT" "$LEGION_MAC_APP" <<'JS'
import path from 'node:path';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
const [source, app] = process.argv.slice(2);
const require = createRequire(path.join(source, 'apps/desktop/package.json'));
const {sign} = await import(pathToFileURL(require.resolve('@electron/osx-sign')));
await sign({
  app, platform: 'darwin', identity: '-', identityValidation: false,
  preAutoEntitlements: false, preEmbedProvisioningProfile: false,
  strictVerify: true, batchCodesignCalls: false,
  optionsForFile(file) {
    return {
      timestamp: 'none', hardenedRuntime: true,
      entitlements: path.join(source, 'apps/desktop/electron',
        file === app ? 'entitlements.mac.plist' : 'entitlements.mac.inherit.plist')
    };
  }
});
JS
/usr/bin/codesign --verify --deep --strict "$LEGION_MAC_APP"
```

Keep this application in the trial directory. This command does not launch it or configure which source/private home a future GUI launch will use. Do not double-click it as a shortcut around the isolated-home/runtime selection checks.

For a workspace-fenced Electron trial on macOS, set
`MAC_CHROMIUM_TMPDIR` in the trial process's environment to a short,
existing directory under the trial root. Electron 44.9.3 can choose
the system temp directory for its singleton socket when only
`TMPDIR` is set. The trial used a scratch profile and a foreground
`hermes gateway run` in that same isolated home so Desktop could
attach without using launchd. Keep the nonlocal network deny in place.

After the backend import repair, two native Electron interaction tests passed on the Mac: answer cards fit beside an open artifact in a narrow chat tile, and the freshly packaged app cold-restored a synthetic older session absent from the first history page. Local mock-provider requests remained zero. Tests used an isolated home and a network sandbox that permitted loopback/Unix IPC but denied external networking. An earlier guard that also blocked Chromium's local singleton socket was a harness error, not evidence that a real owner instance should be terminated. These two checks are not a full Mac UI audit, signed distribution or production-app migration.

### Check a cold Local Work launch

Use the same loopback and filesystem fence for this smoke. Place a
disposable arm64 package under a fresh physical `HERMES_E2E_RUN_TMP`
directory. Set the trial environment before invoking the Work test.

```sh
export HERMES_E2E_WORK_PACKAGED_APP="$HERMES_E2E_RUN_TMP/Hermes.app"
export HERMES_E2E_WORK_CREATE_PYTHON="$LEGION_TRIAL/py/bin/python"
export HERMES_E2E_WORK_CREATE_OUTPUT="$LEGION_TRIAL/work-proof"
cd "$HERMES_CHECKOUT/apps/desktop"
"$HERMES_NODE" ../../node_modules/playwright/cli.js test \
  e2e/local-work-history.spec.ts --workers=1 --grep 'Cold Local Work'
```

The test checks that Electron runs the requested package and loads the
renderer from that bundle. It opens a synthetic Work card by keyboard and
records one exact gateway detail read, zero Work writes and zero inference
prompts. The output directory contains the open card screenshot and a JSON
audit with the launch mode. To exercise the same path using a built source
checkout, omit `HERMES_E2E_WORK_PACKAGED_APP`. The audit then reports
`source`. The packaged acceptance gate requires a `packaged` audit.

Adopt only after the [deployment acceptance checklist](acceptance-checklist.md) passes in the intended environment. Keep the exact previous source/package until the new version has been accepted, then retire only explicitly owned trial outputs. See [storage and backups](storage-and-backups.md) for retention boundaries.

For template-only preparation on macOS, the [offline setup recipe](offline-setup-tools.md) was also exercised: the bundle was written to a fresh physical path and doctor returned `offline_ready: true`, with `runtime_ready: unknown`. It generated no native credentials or live profile configuration.

## Later ARM64 deployment checkpoint

A later native deployment used the v0.22.5 base and its own PM-selected Python
3.14.9 environment, retaining the existing extras. The source and application
were switched while idle; the previous source and application were retained by
rename, and only small launcher/control files needed additional backup copies.
No live database was restored. The normal CLI then reported the new source and
interpreter.

The installed `.app` passed strict recursive signature verification after
local ad-hoc signing with the existing entitlement files. That same installed
application, using isolated user data and a loopback mock catalog, passed role,
model and effort Save/reopen; reciprocal THINK/ACTION linking; compact-window
Save hit testing and Cancel; and Work/Bots/Hub/Chat navigation. No inference
request was made. Two intentionally blocked external resources, an optional
font and the plugin catalog, were recorded explicitly.

This deployment also carried local customizations outside the public role unit.
It is not a clean-base Mac certification of every public patch, a complete UI
audit, provider/account acceptance, notarization, or proof that the owner's
original sessions adopted new rules. The original data-home Gateway was not
started for the test. Do not start a held fleet, resume a conversation or send a
model request merely to turn an installed-code check into an adoption claim.

For production adoption, use an independent source checkout. A shared clone from
section 2 still depends on the old object-store path; renaming or pruning that
store can break it. Retire trial environments only after checking that current
interpreters, launchers, prepared inputs and live processes do not borrow them.
