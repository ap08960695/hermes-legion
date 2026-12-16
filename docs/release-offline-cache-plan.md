# Offline release-test cache plan

Status: plan only; no complete offline build has been demonstrated. A package
manager's offline option is not a network sandbox. The previously cancelled
upstream test setup fetched runtime fixtures, so do not use that setup for a
release test until its inputs and network behavior are controlled.

## Inputs and preparation

For each exact Desktop and Pocket revision and target platform/architecture,
record the source and patch hashes, toolchain versions, lockfile hashes and the
test/build commands. Inventory the actual release graph and every script that
fetches a fixture, browser, Electron, native binary, SDK, Gradle plugin or
other tool; a lockfile alone is not that inventory. Capture the required files
in a separate, reviewed preparation step using approved sources. Record each
file's origin, version, platform and SHA-256; verify upstream signatures or
lockfile integrity where available. Do not include credentials, private data,
or developer configuration in the bundle.

Prepare independent caches for npm tarballs and native build artifacts,
Python wheels and build requirements, Gradle dependencies and plugins, Android
SDK/build tools, and platform-specific Electron/packaging tools. Include all
transitive dependencies and test fixtures, including those obtained by install
scripts. A pip wheelhouse must cover the selected interpreter, ABI and platform;
Gradle must include plugin markers and metadata as well as artifacts. Pin and
verify the JDK, Node, Python and any required OS packages separately. Do not
copy a developer's whole home directory or assume a cache from one platform
works on another. A missing or unverifiable input is a failed preflight.

## Offline execution and evidence

1. Start a clean, disposable, target-matched environment with only the
   verified source, toolchain and cache bundle mounted. Deny all external
   network egress at the OS/container boundary, including subprocesses and DNS;
   verify the denial with a controlled negative probe. Preserve loopback only
   if a documented local test needs it. Do not rely on proxy variables alone.
2. Check all recorded hashes before use. Point npm at its dedicated cache and
   use `npm ci --offline` with the pinned lockfile; use pip `--no-index
   --find-links` with a fully pinned and hash-checked wheelhouse; invoke Gradle
   with `--offline` and an isolated prepared Gradle user home. Apply equivalent
   offline settings to Electron, browser and SDK tooling. Disable audit and
   update checks for the run. Lifecycle scripts still need the network boundary.
3. Run install, build and release tests inside that same boundary. Never fall
   back to an online registry or download missing fixtures. A missing dependency,
   blocked fetch, hash mismatch or unsupported target fails the run; add the
   missing input only in a new reviewed preparation cycle.
4. Save the input manifest, tool versions, commands, exit codes, test results,
   network-denial evidence and artifact hashes without secrets. Compare the
   resulting packaged dependency inventory with the SBOM and notice set for
   each target. Repeat from an empty writable cache to detect undeclared inputs.

This plan does not establish that current caches are complete, reproducible,
license-compliant, or suitable for release; those are separate measured gates.
