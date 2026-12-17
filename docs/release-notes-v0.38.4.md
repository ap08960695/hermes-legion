# Hermes Legion v0.38.4 — Offline public desktop builds

## Desktop installers

- Desktop reports version 0.38.4.
- Packaging checks the Electron zip against the SHA-256 in the lock-pinned `electron` package's `checksums.json` and no longer downloads `SHASUMS256.txt` from GitHub on every build. With the Electron zip and builder tools already cached, a public build runs with no network. Preparation stops if the installed electron version differs or the checksum entry is missing. A cached Electron zip whose SHA-256 does not match also stops preparation with a checksum mismatch error instead of being silently re-downloaded; a missing zip is still downloaded and checked against the same pinned checksum.
- `@rolldown/binding-linux-x64-musl@1.2.13` has a reviewed notice supplement bound to its own lockfile integrity, with the same rolldown MIT text as the gnu binding. npm installs it on glibc Linux because the lockfile has no `libc` field, and its tarball ships no license file. The Mac closure needs no new rows.

Rebuild Desktop to use these changes. Checks used the new packaging unit tests, an offline Linux `--dir` build in a network namespace with cached inputs, an offline run with one byte of the cached zip changed (stopped with the checksum mismatch error, nothing prepared), and an audit of the build with `"issues": []`.

See [v0.38.3](release-notes-v0.38.3.md) for the previous release.
