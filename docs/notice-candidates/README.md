# Desktop notice inputs

These are the owner-reviewed notice inputs for the public Desktop installers.
They were used for the v0.38.2 Linux and Mac builds and are passed to
`scripts/desktop_notices.py` by the commands in
[Desktop dependency notice generation](../desktop-dependency-notices.md).
They are not a legal determination: review them again whenever the lockfile,
a workspace tree or a shipped font changes. The generator accepts this
manifest only when explicitly passed and still refuses unresolved packages.
Lock integrity binds a supplement to a package version or workspace
fingerprint but does not prove that its license applies.

| File | Content |
| --- | --- |
| `supplements.json` | One row per package without a usable license file: name, version, lockfile `integrity` (or `workspace_path` and `workspace_sha256`), the text file and its SHA-256. `khroma@2.1.0` also carries `declared_license: "MIT"` because its package declares no license. |
| `<sha256>.md` | Reviewed license texts, named by their own SHA-256. |
| `provenance.json` | Source, method and copyright for each supplement: verified registry tarball contents or a public repository file at an exact commit or tag. |
| `registry-fetch-report.json` | For each registry package: resolved tarball, lockfile integrity check, `gitHead`, repository and declared license. |
| `fonts/font-notices.json` | Digest-bound font notices for the KaTeX, JetBrains Mono and Codicons fonts in the packaged app, with the reviewed texts beside it. |

The lockfile has no `libc` field for the Linux rolldown bindings, so npm
installs both `@rolldown/binding-linux-x64-gnu` and
`@rolldown/binding-linux-x64-musl` on glibc hosts and both reach the Desktop
closure through `@tailwindcss/vite`, `vite` and `rolldown`. Neither tarball
ships a license file, so each has its own row bound to its own lockfile
integrity, with the same reviewed rolldown MIT text. The musl row was added in
v0.38.4; its tarball was checked against the lockfile integrity, contains only
`package.json`, `README.md` and the binary, and declares MIT. The darwin-arm64
platform packages in the Mac closure are unchanged since v0.38.2: rolldown and
esbuild have rows, and the others ship their own license files.

`@hermes/shared@0.0.0` is the monorepo workspace in `apps/shared`; its text is
the root `LICENSE` and its row is bound to the full `apps/shared` tree
fingerprint. Recompute that fingerprint and review it again after any change
under `apps/shared`.

The font notices are the Linux v0.38.2 set. The Mac build used texts with the
same font paths and digests but different wording. Both builds cover the same
fonts with the same licenses.

`gsap@3.15.0` has no supplement. Only an optional peer pulls it into the
Desktop production closure, and no packaged tree or build inventory contains
it, so the SBOM audit lists it under `excluded_unshipped` and writes no notice
row for it.
