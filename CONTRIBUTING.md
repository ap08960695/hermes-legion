# Contributing

Use English documentation, role instructions and commit messages. Preserve legitimate multilingual product behavior and use synthetic fixtures.

Keep roles separate from provider lanes. Changes must retain ownership, dependency, rights, review, approval and quota fences. Never add paid fallback, model-backed polling or automatic retries to hide an ambiguous result.

For a code change, identify the pinned upstream base, add a meaningful offline behavior regression, update the patch and manifest coherently, and document any compatibility boundary. Do not mutate the historical cumulative patch without updating every affected hash and running the apply/reverse-apply checks.

Run `python3 -m unittest discover -s tests -v` and `python3 scripts/verify_release.py`. Also scan the entire working tree and Git history using the documented Gitleaks commands. Publication review includes every packaged file, patch context, Git metadata and release archive; a clean grep alone is insufficient.

Do not commit local scan reports containing paths or matches, production evidence, account inventories, databases, memory or chat exports. Synthetic public verification summaries must state exactly what was tested, without claiming a full Hermes suite or live token savings.

## Prepare Desktop source offline

Use a separate local Hermes checkout, bare Git store, or self-contained Git
bundle that contains the commit named in `patches/stable-full/manifest.json`.
Choose a new output directory under an existing isolated scratch directory.

```sh
python3 scripts/prepare_desktop_source.py /path/to/local/hermes-git /path/to/scratch/source
# Or use a Git bundle already on this Mac.
python3 scripts/prepare_desktop_source.py /path/to/local/hermes-upstream.bundle /path/to/scratch/source
```

The command uses local Git objects and checks the stable-full and registered
stable-overlay patch digests. It applies and reverses each layer, then verifies
the exact changed paths and their base and
patched SHA-256 hashes before writing the source tree. Additions and deletions
use a null hash on the absent side. Renames are checked as a deletion and an
addition. Modes come from the Git tree. Non-blob targets are refused.
The historical checksum for `scripts/desktop-update/windows.ps1` can use
CRLF checkout bytes. If the raw checksum differs and that side of the patch
declares `eol=crlf`, the preparer checks the CRLF checksum as well and
reports the match. The prepared file still contains the original blob bytes.
The command prints the pinned commit and patched tree hash for the test
record. Files are written from the verified Git blobs without checkout-time
newline, encoding or identifier conversion. Before publishing, the command
checks exact on-disk filenames and directories against the Git tree. A case
collision requires a case-sensitive scratch volume.
The output contains source files only. Use a full bundle with no prerequisite
commits. The command imports it into a temporary Git store. Bring prepared
dependencies to the output tree before running the fenced macOS Desktop tests.

## Release policy

- PATCH (`x.y.Z`): fixes behavior that was broken for users.
- MINOR (`x.Y.0`): delivers one user-visible capability set, grouping related
  rounds of work. Accumulate internal guards and partial work on the working
  branch until the set is complete and proven live; a single internal guard
  does not justify a minor release.
- MAJOR (`1.0.0`): requires the main owner goal and explicit owner approval through
  the lead. Acceptance includes working Local and ai backends, zero remote links
  on cold Local startup, one compatible SSH master per host, at most four remote
  helpers, no orphan helpers, bounded reconnect, measured RAM targets,
  config/Bots/Chat walkthroughs, bot monitoring and live tables/charts/Mermaid.
  This policy does not authorize connecting to ai or bypassing controls.

Commit completed development steps without a version number. Keep the working
inventory marked `unreleased` while a capability set is in progress; do not bump
versions, tag, or write release notes for individual fixes or sub-steps. Cut a
release when a meaningful batch is ready: a completed feature plus related fixes
as one minor, or a pure bug-fix batch as one patch.

Each new release needs a plain-language entry in [CHANGELOG.md](CHANGELOG.md)
describing what users will notice, adoption steps, evidence and tradeoffs; keep
`RELEASE-MANIFEST.json` coherent. Annotate its `vX.Y.Z` Git tag on the exact release
commit with neutral project metadata. Never move an existing release tag.

The v0.9.0–v0.27.0 versions remain historical. Their backfilled annotated tags
point to the original release commits, with current annotation dates. Pure
documentation/bookkeeping changes get no version bump; refresh the checkout's
inventory without replacing an existing tagged release artifact under the same
version. Future runtime releases resume the policy above.
