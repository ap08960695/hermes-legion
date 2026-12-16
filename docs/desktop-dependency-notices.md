# Desktop dependency notice generation

A releasable desktop notice must reflect the actual build and every shipped
asset on each platform. The kit's `THIRD_PARTY_NOTICES.md` includes Prompt's
OFL text, but is not a complete notice for an Electron application. In
particular, Electron ships a separate Chromium and component license document.

`scripts/desktop_notices.py` is a fail-closed candidate generator. It calls
`npm ls --workspace apps/desktop --omit=dev --all --parseable` against an
installed source tree, includes each package's license and notice texts,
Prompt's OFL, and the selected Electron distribution's two license files. It
refuses npm errors, packages outside the source tree, missing license texts,
an existing output file, and package license or metadata symlinks. It sets npm
offline mode and disables the update notifier. Its temporary npm cache is
created within the source tree. The basic notice command refuses missing,
blank, `UNKNOWN`, and `UNLICENSED` package declarations.

Point the Electron distribution argument at the target artifact's extracted
directory containing `LICENSE.electron.txt` and `LICENSES.chromium.html`.
Both files must contain nonblank UTF-8 text and be regular files. The SBOM's
`electron_notices` entries record the relative filenames and SHA-256 digests
of the original bytes used for the candidate. A missing or invalid file
appears as `invalid-runtime-notice` and blocks candidate generation.

```sh
python3 scripts/desktop_notices.py '<prepared-source>' '<unpacked-electron>' '<new-output-file>'
```

For a release audit, use an offline Python environment with `packaging` 24.2
or later and the cached ASAR tool from the prepared Desktop source. Extract
`app.asar` from the target artifact with its `app.asar.unpacked` sibling in
place so the extraction includes both sets of files. Pass the extraction and a
new JSON path to the notice command.

```sh
python3 scripts/desktop_notices.py '<prepared-source>' '<unpacked-electron>' NOTICE.md \
  --packaged-app '<extracted-app>' --sbom sbom.json
```

The report inventories installed npm production dependencies and reconciles
npm package directories against that tree and the lockfile. It scans every
`node_modules` location in the extracted app, including scoped and nested
packages. An unreadable directory prevents notice generation.

Keep the target-specific `apps/desktop/dist/node_modules/` from the same build.
The audit compares these staged files with packaged `dist/node_modules/`,
including staged JavaScript and native binaries, and records the packaged
SHA-256 values in `staged_npm_files`. Missing, linked, changed or unlisted files
block the candidate. Dependency `package.json` files may differ in formatting
and omit metadata that electron-builder strips. Retained fields must match.

Keep `apps/desktop/dist/native/` from the same target build as well. The audit
compares every helper and supporting file with packaged `dist/native/` byte
for byte. It records verified paths and SHA-256 values in `staged_native_files`.
Missing, linked, changed or extra files block the candidate. For distributions
with a `resources/` directory, the audit also compares the staged files with
`resources/app.asar.unpacked/dist/native/` directly. It records these copies in
`unpacked_native_files`. If that field is absent, the physical directory check
did not run. Keep the distribution intact because ASAR extraction skips
files absent from the archive index.
A build without native files in any tree gets an empty list. Verify separately
that the target built all required helpers and review their linked libraries
and licenses. Signing may change binary hashes and requires a separate review.

The SBOM records the lockfile digest and compares the packaged Prompt font and OFL
files byte for byte. Renderer copies with a verified Prompt font's digest are
covered by the same notice. The report also checks the three
`dist/emojibase/en` data files copied by Vite against the workspace or
hoisted `emojibase-data` package.
The report includes each verified file's digest and the package's version,
license and lockfile path. Missing, altered or unexpected files in
`dist/emojibase` prevent notice generation. Review this file list when the
Desktop build changes its bundled locales.

The SBOM also records the packaged `dist/renderer-manifest.json` digest.
`renderer_manifest.files` records each distinct manifest output with its path
and SHA-256, including app entry chunks, shared chunks, styles and assets.
Static and dynamic import references must resolve to manifest entries. For
each npm source named by Vite, `renderer_manifest.npm_entries` links the
resolved source path and npm lockfile entry to the corresponding packaged file.
A missing or invalid manifest, unmatched npm package, missing source file, or
missing, linked or unreadable packaged output blocks the candidate. The audit
also refuses files in `dist/assets/` that the manifest does not list, including
leftovers from an earlier build. A shared chunk's digest identifies the shipped
file.

Vite's public directory is copied outside the renderer manifest. The SBOM's
`public_assets` records the build source path and SHA-256 of each verified copy
in `public/` and `dist/`. Missing, linked or altered copies and unlisted files
in packaged `public/` block the candidate. Ownership and license evidence
for these images and other assets still require review.

Build with `COMMROOM_PUBLIC_BUILD=1` to include
`dist/renderer-npm-inventory.json`. Vite writes one inventory entry per
JavaScript chunk with its SHA-256 and the lockfile paths of npm packages that
contributed code after tree shaking, plus the digest of the build's
`package-lock.json`. The SBOM's `renderer_npm_inventory`
records the packaged inventory digest and matches every chunk digest to the
extracted renderer. It checks the installed version, license and notice for
each contributing package, including packages outside `npm ls --omit=dev`.
Missing inventory, incomplete chunk coverage, changed chunk bytes, a different
lockfile, and unmatched packages block the notice. The renderer inventory
also records the SHA-256 of each emitted stylesheet and both renderer entry
pages, `index.html` and `mermaid-render.html`, as well as assets listed in
the Vite manifest, including images and fonts. The audit compares the
stylesheet and asset lists with the packaged manifest and verifies their
bytes alongside both entry pages. Asset license review still applies.
Rebuild older public candidates for the expanded inventory.

The public build also writes `dist/electron-npm-inventory.json`. It records
esbuild's npm contributions and the SHA-256 of Electron's main bundle, app
preload and guest preview preload. The SBOM reports the result under
`electron_npm_inventory`. All three bundles must be present and match, and
their npm packages go through the same lockfile and license checks as
renderer packages. Rebuild older public candidates to include the Electron
inventory. CSS source attribution and vendored code inside a dependency still require
attribution review.

Run the build hooks' tests from the prepared source root with
`node --test apps/desktop/scripts/{renderer,electron}-npm-inventory.test.mjs`.

A missing license declaration, an invalid SPDX expression,
an unreviewed custom declaration, a missing license text, or a source/package
mismatch prevents notice generation and returns exit 1. The JSON records the
findings. Known copyleft families, including branches of SPDX `OR` expressions,
are flagged for review. Review each expression and any obligations before
distribution.

The audit inventories standalone font files by extension throughout the
extracted app, including the Vite output and unpacked ASAR files. A font with
no applicable notice appears as `unreviewed-font` with its path and SHA-256.
After verifying the license and copyright for those exact bytes, supply
`--font-notices '<manifest-file>'`. Use a JSON array with one entry per
reviewed notice. Include these fields in each entry.

- `name` and a known SPDX `license` expression.
- `file`, the path of the reviewed UTF-8 notice relative to the manifest,
  and `sha256`, the SHA-256 of the notice.
- `fonts`, an object that maps each exact path in the extracted app to the
  lowercase SHA-256 of that font. Use slash-separated relative paths.

The notice is included only when all audit findings are resolved. Retain the
source and copyright evidence with the artifact record. Missing, linked or
changed files withhold the candidate. Use `--asset-notice` for independent
attributions. It does not resolve a font finding.

The audit also needs evidence for individual Electron and Chromium components,
OS libraries, Python, Gradle, and fonts embedded inside other files. Collect
that inventory for each shipping artifact.

Some npm tarballs omit a license file. After checking the source and copyright
for the exact published version, an owner may supply an optional JSON list of
supplements with `--supplements '<manifest-file>'`. Each entry requires
`name`, `version`, the exact lockfile `integrity`, a relative `file` in the
manifest directory, and its lowercase SHA-256 as `sha256`. The generator
verifies the supplemental text's digest and the installed package's matching
lockfile version and integrity. It does not establish the text's provenance or
verify the installed package bytes; those remain review tasks. Keep provenance
evidence and use only license texts legitimately applicable to that version.
For a reviewed workspace without registry integrity, replace `integrity` with
`workspace_path` and `workspace_sha256`. Compute the latter using
`scripts/desktop_notices.py` function `workspace_digest(Path(...))`. It hashes
all regular files and paths, refuses symlinks and enforces size limits; any
source change requires a fresh review. The lockfile must identify the same
workspace name, path and version without registry integrity. This fingerprint
is an identity check, not proof that the supplied license applies. Repeat
`--asset-notice '<reviewed-file>'` to append separately reviewed bundled-font
or other asset notices; do not assume npm package licenses cover embedded fonts.

The original diagnostic install reported an invalid optional musl package on a
GNU libc host. For a later diagnostic build, that unused package was moved aside
within the worktree and `npm ls` passed on the actual build source. That tree
still lacks license texts for 12 package identities after 12 evidence-linked
supplements. Six unreviewed snapshots and their provenance are in
`docs/notice-candidates/`; review them before explicitly passing their manifest
to the generator. The other six remain local research and must be recovered and
reviewed separately. The diagnostic build uses fixture identity and notices and
is not a releasable artifact. Remaining identities are
`@audiowave/core@0.3.1`, `@audiowave/react@0.6.2`,
`@nous-research/ui@0.18.2`, `@npmcli/agent@2.2.2`, `eastasianwidth@0.2.0`,
`err-code@2.0.3`, `gsap@3.15.0`, `lazy-val@1.0.5`,
`react-remove-scroll-bar@2.3.8`, `tr46@0.0.3`, `unicode-animations@1.0.3`,
and `use-composed-ref@1.4.0`. The six additional local research candidates are
`@xterm/addon-serialize@0.14.0`, `remark-math@6.0.0`, `rehype-katex@7.0.1`,
`@rolldown/binding-linux-x64-gnu@1.2.13`, `https-proxy-agent@5.0.1`, and
`agent-base@6.0.2`. They are not included in the tracked candidate manifest.
For reproducible research, the first four source-license locations were:

| Package | Public repository, commit and path |
| --- | --- |
| `@xterm/addon-serialize@0.14.0` | `xtermjs/xterm.js@f447274f430fd22513f6adbf9862d19524471c04:LICENSE` |
| `remark-math@6.0.0` | `remarkjs/remark-math@d5d0660b150810a535bbb07eac6cc96a4510aa24:license` |
| `rehype-katex@7.0.1` | `remarkjs/remark-math@88a9497e1ede93b958237c85edbf5651faeca7af:license` |
| `@rolldown/binding-linux-x64-gnu@1.2.13` | `rolldown/rolldown@f7de35f45bcd4cb8e4b6d8d11e74fbfb20b03127:LICENSE` (version tag) |

The last two package READMEs contain full MIT terms and were byte-matched to
their registry tarballs after lockfile integrity verification. These sources
are research leads, not a determination of applicable license obligations.

This list describes the diagnostic tree; always regenerate it for the actual
platform build. A declared SPDX identifier alone is not a substitute for the
applicable copyright and license text. The Linux diagnostic package contains
59 KaTeX and three JetBrains Mono font files whose embedded license metadata names SIL OFL 1.1; the KaTeX package's
MIT code license alone is insufficient for those fonts. Its codicon font
matches the installed codicons package by SHA-256; review that package's
attribution license. The diagnostic font inventory and candidate OFL texts
are in ignored `dist/release-work/font-license-audit.json` and
`dist/release-work/font-notice-candidates/`; review and retain them against the
actual final artifacts. Other assets, native binaries, Python dependencies,
licenses with additional obligations and platform-specific contents also need
explicit inventory and review. GSAP's
packaged README references its own license; do not substitute a generic MIT
notice merely from assumptions about other components.

Do not use a fixture or partial notice for distribution. Review the candidate,
resolve every omission and obligation, attach the exact reviewed notice to the
corresponding build, and verify the notice in each final artifact. The public
packager's nonempty-file check is mechanical and is not a legal review.
