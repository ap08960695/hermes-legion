# Public desktop package recipe

The opt-in recipe produces unsigned Commroom installers; it does not publish
anything. The default developer recipe and existing user-data name remain in
place. Windows needs its stamped application ID to match its shortcut so that
notifications can be delivered. This match is enforced during packaging.

Before building, supply an owner-controlled application ID, publisher name,
maintainer name and email, and the absolute path to a complete reviewed
`THIRD-PARTY-NOTICES.txt`. The recipe refuses missing inputs and binds the
notice file, project MIT license and identity to the prepared packaging receipt.
The public recipe includes the project license as `COMMROOM-LICENSE.txt` in
resources, separately from third-party notices. It excludes the local build
freshness receipt from the packaged files while retaining the receipt for
pre-packaging verification. An arbitrary notices file
can satisfy the mechanical check; it is not evidence of license completeness.

From `apps/desktop`, set these variables in the build environment and retain the
same values for the subsequent packaging command:

```sh
export COMMROOM_PUBLIC_BUILD=1
export COMMROOM_APP_ID='<owner-assigned-application-id>'
export COMMROOM_MAINTAINER='<owner-name> <owner-email>'
export COMMROOM_PUBLISHER='<owner-publisher-name>'
export COMMROOM_NOTICES_PATH='<absolute-path-to-reviewed-notices>'
npm run build
npm run builder -- --linux AppImage deb --x64
```

Use `npm run builder -- --win nsis --x64` on a prepared Windows host, or
`npm run builder -- --mac dmg` on a prepared Mac. These recipes require their
platform toolchains and have not been accepted on clean machines. The macOS
recipe names the bundle and executable Commroom while the public build pins
the historical Hermes user-data directory before applying explicit overrides.
Verify existing data, overrides and notifications on an actual Mac and Windows
installation before distribution. The builder
rejects an ordinary, stale, or differently identified renderer. It disables
publishing and strips inherited signing credentials; these outputs are not
signed or notarized. Do not change the public-build flag between compilation
and packaging. The public build has the external update owner and does not
activate an updater endpoint. The separate signed-manifest feature remains
opt-in and requires an owner-reviewed host and key.

The upstream renderer references a display font whose redistribution rights
have not been established. The public build substitutes the kit's Prompt Bold
(OFL) in that CSS declaration, leaving ordinary development builds unchanged;
the substitution is a visible typography change. Review all other bundled
font and dependency notices, including Electron and Chromium, before release.
Public builds only accept local Git provenance when the prepared source itself
is the checkout root; an enclosing kit repository is not its source checkout.
When CI supplies a commit, it must match that root and Git must report no
tracked or untracked changes (ignored files still require separate inspection).
The source-kit build stamp may instead have fallback provenance and version
0.0.0; those diagnostic outputs must not be distributed. See the release checklist for
signing, notarization, privacy, upgrade and platform acceptance gates.

The Debian recipe declares the builder defaults plus audio, graphics and X11
libraries, and a minimum glibc version of 2.34. This minimum matches the native
helpers in the diagnostic Linux build, not a promise that every future build
uses the same ABI. Inspect every shipped ELF against the selected distribution
baseline and test dependency resolution, installation and launch on clean
supported systems. Rebuild on the chosen baseline or raise the minimum when
the actual binaries require a newer ABI.

The generated AppImage launcher adds `--no-sandbox` when its user-namespace
probe fails or the probe tool is unavailable. That fallback is inherited from
the builder and needs an explicit owner policy decision and clean-machine
security test before distribution. The isolated diagnostic launch deliberately
used `--no-sandbox`; it is not evidence of normal confinement.

In the Linux diagnostic build, the AppImage and deb icons matched the prepared
kit's PNG brand asset byte for byte. Repeat icon, display-name and installer
checks for each actual release artifact, including the native Windows and macOS
builds.

The Linux diagnostic package was scanned for its build-worktree path, user-home
path and build hostname after excluding the receipt. This targeted check is not
a complete secret or privacy audit; inspect every final platform artifact.
