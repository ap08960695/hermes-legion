# Hermes Legion v0.38.3 — License checks for public Desktop installers

## Desktop installers

- Desktop reports version 0.38.3 instead of 0.0.0, and the shared workspace declares the MIT license of the root `LICENSE` in its package and in the lockfile.
- The notice generator accepts a reviewed `declared_license` for a registry package that declares no license, only for MIT, ISC, BSD-2-Clause, BSD-3-Clause, Apache-2.0 or 0BSD and only when bound to the package's lockfile integrity.
- The SBOM audit lists packages that only an optional peer pulls in and that nothing in the packaged app contains under `excluded_unshipped`, with no notice section. GSAP is one of them. A package that is shipped, required anywhere or installed through an npm alias is still checked as before.
- The reviewed license supplements, their provenance and the KaTeX, JetBrains Mono and Codicons font notices are in `docs/notice-candidates/`. The notice docs give the exact commands for a public build.

Rebuild Desktop to use these changes. Checks used the kit unit tests and a rerun of the audit against the v0.38.2 Linux package, which left only the lockfile license line that this release adds.

See [v0.38.2](release-notes-v0.38.2.md) for the previous release.
