# Offline doctor and setup bundles

These tools prepare and inspect files; they do **not** install profiles, authenticate, run Hermes, dispatch work or call a model. Only Python's standard library is needed. Run the commands from the Legion repository root. The shell examples target POSIX shells; see the [macOS guide](macos-install-update.md) for the tested runtime prerequisites and physical-path caveat.

## 1. Inspect a team before setup

```sh
python3 scripts/legion_doctor.py --team examples/team.small.json
```

This intentionally exits **1** because the reference team contains `CHOOSE_EXISTING_MODEL_ID` placeholders. The JSON report identifies `model-placeholder` for each affected profile. Rejected JSON values, credentials and private paths are not echoed in diagnostic messages. It does not inspect native auth stores or discover actual accounts. Only explicit JSON inputs are supported; do not supply `auth.json`, `.env` or a raw production configuration.

A report has two separate outcomes:

- `offline_ready`: the requested, supported static checks passed. Exit **0** means those checks passed; exit **1** means invalid input or a failed check. Optional checks that were not requested are `unknown`.
- `runtime_ready`: always `unknown`. A syntactically valid model ID is not proof of authorization, available quota, tools or model availability. An intact bundle is not a live setup receipt.

A valid, explicitly supplied snapshot can be checked with `--team`, `--snapshot` and optionally `--now`. Stale/non-finite observations fail; the doctor does not refresh them. This checks schema and freshness, not actual provider balances or credential selection. Real dispatch must still use native readiness and quota gates. Never use the synthetic observation clock for real data.

### Oversized planner timestamps (v0.8.65)

The companion planner CLI now handles `OverflowError` alongside its existing
invalid-input errors. A valid JSON integer such as the value of `10**400` in
`captured_at` or `expires_at` can overflow Python's finite-number check. It remains
refused, with exit 1, empty stdout and the existing generic stderr message:

```text
REFUSED: invalid team, snapshot, task or policy; input values omitted
```

Ordinary and `--explain` modes no longer expose a traceback or internal paths for
this failure. There is no new timestamp limit, coercion, accepted input or retry.
Programmatic validation keeps its existing exceptions; the offline doctor already
handles numeric overflow. Callers of the Python API must still handle invalid
input errors. Finite selected and expired-hold decisions retain their behavior.
No input file, pin, quota observation or owner configuration is changed.

Native Mac Python 3.14.9 and the required Python 3.12.10 each reproduce eight
stderr failures before repair: two fields, both signs, ordinary/explain modes,
with the other field kept valid. All 29 planner tests pass afterward on each
interpreter. Real CLI cases verify exact refusal, API/doctor rejection, unchanged
input bytes/directory contents and finite selected/expired decisions. These are
companion stdlib checks, not a Hermes service, dispatch or model-usage result.

## 2. Preview the five-profile starter team

The model names in `examples/models.small.synthetic.json` are fabricated for offline demonstration. They deliberately have no real account, provider entitlement or live-model acceptance claim. `CHOOSE` / `PLACEHOLDER` values are refused by the exporter; the synthetic `example-*` names demonstrate file formatting only.

```sh
python3 scripts/legion_setup.py --team examples/team.small.json --models examples/models.small.synthetic.json
```

Without `--output`, the tool prints JSON with `written: false` and a new-file unified `diff`. It writes no bundle. The diff includes config fragments, generic English SOUL instructions and an integrity inventory. It contains no account/credential map or quota snapshot.

For a real preparation, create a private model-map JSON **outside this repository** with the same profile IDs and supported model IDs from already authorized routes. Do not put tokens, emails, account identities or endpoint secrets in that file. The exporter rejects unknown model-map keys, secret-shaped fields in team inputs and obvious credential prefixes used as model names; these checks are not a replacement for reviewing your own inputs. It does not verify or add provider access.

The exporter supports subsets of the 34 registered templates. Select profiles in a private copy of the team file, retain its schema/policies and valid account references, then supply model references for those profiles. Changing a registered template's role/provider is refused. Account aliases remain planner metadata and are **not exported** into native config. A `--models` value overrides that selected profile's model field; other fields are never merged from a real profile.

## 3. Export into a fresh directory and inspect it

Choose a new directory under an existing private parent, outside both the Legion checkout and your live Hermes home. This block refuses an existing destination; pick another name instead of removing data.

```sh
export LEGION_BUNDLE="$HOME/hermes-legion-preview"
test ! -e "$LEGION_BUNDLE"
python3 scripts/legion_setup.py --team examples/team.small.json --models examples/models.small.synthetic.json --output "$LEGION_BUNDLE"
python3 scripts/legion_doctor.py --bundle "$LEGION_BUNDLE"
```

The destination is created with mode `0700`, files with `0600` (a stricter umask may restrict these further). Existing destinations, linked ancestors, the Legion checkout, the default home and an explicit `HERMES_HOME` are refused. The tool does not discover every possible custom deployment location: choose your output parent carefully. It reserves a fresh directory exclusively and never overwrites files. An I/O failure can leave an incomplete new bundle; doctor will refuse it. Do not retry into that directory.

Each selected profile receives `profiles/<profile-id>/config.example.json` and `SOUL.md`. JSON fragments are also valid YAML, but no native `config.yaml`, credential store, service file, executable installer or restart script is generated. Config contains only the chosen model/provider, `fill_first` pool strategy and empty current/legacy fallback chains. Native quotas, concurrency caps, account ordering, session/model bindings and project gates are not copied or changed.

Doctor checks the exact file inventory/hashes, recognized profile identity, model syntax/lane, generic SOUL content and disabled fallback policy. Missing, altered, unlisted or symlinked payload files fail. Rehashing an enabled fallback into the manifest does not bypass the semantic checks. The manifest is an integrity inventory, not a digital signature or a secret scanner.

## 4. Optionally check source compatibility

Only point this check at an isolated checkout prepared by the [installation guide](installation-and-rollback.md). Base and installed are different source states; the verifier deliberately refuses unrelated modified or untracked files.

```sh
python3 scripts/legion_doctor.py --bundle "$LEGION_BUNDLE" --checkout "$HERMES_CHECKOUT" --phase installed
```

### Select the matching patch manifest (v0.8.48)

Omitting `--manifest` retains the historical cumulative kit's
`patches/manifest.json` (v0.22.2 base). For the consolidated stable kit, select its
v0.22.5 manifest explicitly:

```sh
python3 scripts/legion_doctor.py --bundle "$LEGION_BUNDLE" \
  --checkout "$HERMES_CHECKOUT" --phase installed \
  --manifest patches/stable-full/manifest.json \
  --manifest patches/stable-overlay/manifest.json
```

Use the matching manifest for another published patch unit as needed. The Python
`diagnose` function accepts the same optional `manifest` path. An explicit manifest
requires a checkout. There is no automatic manifest inference or fallback to
another pin: a wrong revision, changed target, unreadable/malformed manifest or
unrelated source change remains a refusal. Treat the manifest as reviewed input,
not a signed authority or proof that every file in a larger checkout was covered.
Rejected paths/content stay out of diagnostic messages; `runtime_ready` remains
`unknown` even when the selected source checks pass.

Use `--phase base` before applying the patch. This runs only the existing checkout verifier's read-only Git commands and file hashes; it never imports Hermes. Git filesystem-monitor helpers, external diff/text conversion, lazy fetching, interactive prompts and optional index locks are disabled for inspection. A different revision or changed target fails, rather than triggering an update/install.

## 5. Check an explicitly selected installed skill

```sh
python3 scripts/legion_doctor.py --skill-copy "$CAPTAIN_HOME/skills/legion/goal-driven-execution"
```

Set `CAPTAIN_HOME` to the intended existing profile home. Missing or changed
release files fail; extra owner files are retained. This compares the full
published skill, including references, without importing or running Hermes.
It does not establish goal permissions, native discovery or live adoption;
`runtime_ready` remains `unknown`. See [complete Captain installation](captain-skill-installation.md).

## 6. Review and adopt separately

Review the generated diff and files. If an operator chooses to deploy them, follow the [native fresh-home setup recipe](setup-multi-account.md), create only the selected fresh profiles, set individual config keys and copy the corresponding reviewed SOUL. Do not replace a full existing config with a fragment. Preserve all native caps and pool ownership; a recommended planning account does not pin the actual native credential.

Actual authentication, runtime lifecycle and real-bot acceptance are separate operator-controlled steps. No workflow here restarts an existing worker, raises quota, retries inference, uses paid fallback or touches a local model/service.
