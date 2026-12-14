# Local Desktop update manifest

The native verifier in the prepared Desktop source authenticates
metadata for the side-by-side updater. It uses an Ed25519 public
key supplied by trusted native build configuration. Feed responses,
release metadata, and renderer input cannot supply that key.

Schema 1 describes one stable release of `ap08960695/hermes-legion`.
Sign the exact UTF-8 JSON bytes with Ed25519 and publish the raw
64-byte detached signature separately. The verifier accepts at
most 64 KiB of metadata and rejects duplicate or unknown JSON
members. These are the required fields.

| Field | Value |
| --- | --- |
| `schema` | Integer `1` |
| `repository` | Exactly `ap08960695/hermes-legion` |
| `version` | Canonical `vX.Y.Z` tag newer than the installed release and equal to the requested tag |
| `kitManifestSha256` | Lowercase SHA-256 of the exact `RELEASE-MANIFEST.json` inside the kit |
| `assets` | One to four rows, with unique platform and architecture pairs and case-insensitively unique filenames |

Each asset row has `platform` (`darwin` or `linux`), `arch`
(`arm64` or `x64`), `name`, `size` in bytes, and lowercase
`sha256` of the complete archive. Use a `.zip` for macOS and a
`.tar.gz` for Linux. Size must be positive and at most 2 GiB.
The filename is a single ASCII name with no path or percent
escapes. The verifier derives the URL from the fixed fork,
release tag, and filename. The manifest provides no URL.

The native archive helper reauthenticates the manifest before it
opens the input stream. On macOS and Linux, it writes at most the
signed size into a private, unlinked file. It requires a clean end
of the readable stream and verifies the exact size and SHA-256
through the same read-only descriptor that the consumer borrows.
The consumer finishes all reads within its callback. It uses the
provided abort signal and leaves descriptor cleanup to the helper.
The installer owns the staging directory and the archive consumer.

## Verify the staged kit

Run the verifier from the trusted installed kit against the private,
already-extracted source-kit directory. Keep writers out of the tree
through verification and handoff. Supply `kitManifestSha256` from the
verified release descriptor as the expected digest.

```sh
python3 /trusted/kit/scripts/verify_release.py --root "$STAGED_KIT" \
  --expected-manifest-sha256 "$SIGNED_KIT_MANIFEST_SHA256"
```

This POSIX check authenticates the exact `RELEASE-MANIFEST.json`
bytes before parsing them. It requires portable ASCII paths, an
exact file inventory, and directories implied by the file list.
The limits are 1 MiB for the manifest, 32 MiB per staged file, and
128 MiB total. Existing patch and image limits also apply. The
staged tree contains the source kit. The packaged Desktop and
Gateway artifacts need their own install checks.

## Extract and verify the source kit

The trusted installer lends the verified native snapshot as a
read-only inherited file descriptor. Keep that snapshot immutable
and the staging parent private through handoff. The helper verifies
the extracted inventory before returning its directory.

```sh
python3 -E -s -B /trusted/kit/scripts/stage_local_update.py \
  --archive-fd 3 --format zip --stage-parent "$PRIVATE_STAGING" \
  --expected-manifest-sha256 "$SIGNED_KIT_MANIFEST_SHA256"
```

Use `tar.gz` for the Linux source kit. Both formats put
`RELEASE-MANIFEST.json` at the archive root and use the manifest's
canonical relative paths. The compressed source kit is limited to
64 MiB and 4,096 entries. ZIP uses stored or deflated entries and
at most 1 MiB of central directory metadata, with no archive comment,
multiple disks, or ZIP64. The tar uses regular ustar files and
directories in one gzip member without optional gzip fields.
Git can produce this layout by archiving the verified release's tree
object, such as `vX.Y.Z^{tree}`.

The main-process installer bridge uses the already installed Python
and kit paths from trusted native configuration. It passes the
verified snapshot as descriptor 3, uses the verified platform and
inventory digest, and applies the source-kit size limit before
starting the download. Python creates owner-only staging and checks
the inventory before reporting its directory.

The bridge accepts one private directory receipt after the helper
closes successfully. On cancellation it terminates and waits for the
helper before removing its staging parent. The installer uses the
directory only inside the scoped callback and completes all staged
work before returning. Publishing packaged binaries and activating
the production updater still require the install transaction and
its health and rollback receipts.

## Capture a pre-switch rollback snapshot

The trusted installer can call the installed SQLite backup helper
for one Local profile. Choose the existing databases explicitly.
The helper also captures `config.yaml` when present and records
its absence for a fresh profile.

```sh
python3 -I -S -B /trusted/hermes/hermes_cli/backup_sqlite.py \
  --local-update-snapshot --profile "$LOCAL_PROFILE" \
  --snapshot-root "$PRIVATE_SNAPSHOT_ROOT" --database state.db
```

Repeat `--database` for other selected database paths relative to
the profile. The installer owns the existing, private snapshot root
and keeps both directory trees stable. The helper refuses linked
inputs and changed file identities. It estimates space conservatively
from the selected files and WAL sizes, uses SQLite online backup
for each database, and checks each closed snapshot.

On success, stdout gives the snapshot directory. Its private
`snapshot.json` records config presence and the relative path,
size, and SHA-256 of each file. The receipt is published after all
files pass. Keep the snapshot private because it contains data
from the selected profile. After forced termination the installer
can clean its incomplete output. Each database represents an
individually consistent point. The production installer still
needs a drained recovery point and restore compatibility checks
before switching builds.

## Prepare the native update transaction

The native installer prepares an update from a verified source kit
and its selected Local profile. Its trusted builder writes to a new
private candidate directory. After the builder finishes, the
installed Python helper captures the selected config and databases
beneath the same transaction directory.

The snapshot helper returns only its directory path to native code.
Native code checks the private output directory and its completed
receipt. The installer takes ownership of the transaction after
source-kit staging has also cleaned up. A failure or cancellation
cleans the transaction after the builder and helper have settled.

The transaction contains a prepared candidate and a live pre-switch
snapshot. Production use still requires a packaged builder, a
drained recovery point, and verified switch and restore behavior.

## Capture the final recovery point

The prepared native transaction allows one recovery attempt for
its bound physical profile and selected databases. A trusted
platform controller must fence the profile's writers until it
releases the hold. While the hold is valid, the installed helper
captures a fresh snapshot and the installer runs its scoped switch
or restore work. The installer uses the fresh snapshot for recovery.

Final capture opts into `--hold-database-writers` after native code
checks the platform hold. The helper opens each selected SQLite
database in read-write mode without creating missing files and
acquires all immediate transactions before copying. If any writer
already holds a transaction, the helper releases acquired locks
and publishes no recovery receipt. Independent read-only backup
connections read the committed data while those locks are held
through receipt publication. Writable opens can recover a hot
journal or change SQLite sidecars. Live preflight continues to use
read-only source connections.

Before handing off the snapshot, native code verifies the profile
and transaction directory identities, checks the writer hold again,
and checks cancellation. Early failure removes the unexposed
recovery directory. Once switch or restore work begins, the
transaction retains the snapshot through failure or cancellation
and releases the hold only after the callback settles.

SQLite reservations end when the helper exits, before the switch
or restore callback starts. Production activation still requires a
platform writer-hold provider that can maintain exclusivity
throughout switch or restore.

## Reserve gateway startup

The POSIX reservation helper uses the same profile lock as gateway
startup and cooperating maintenance writers. The controller supplies
a canonical Local profile and a fresh 128-bit nonce. The helper
opens the lock relative to the verified profile directory, waits
for no competing owner, and reports the exact held inode.

Run the installed `hermes_cli.gateway_update_reservation` module in
its committed Python environment. Give the helper its own stdin
pipe and keep the pipe's write end in the controller. The first
JSON line reports `ready` with the startup nonce and sequence zero.
Send `CHECK <fresh hexadecimal nonce>` followed by a newline to
obtain a new observation of the held profile and lock identities.
Check the session, nonce, sequence, and process against the active
child. Closing stdin releases the reservation. Child exit, broken
control pipes, and changed identities invalidate its observations.

The native controller pins the selected profile's device and inode
before spawning Python and passes them with `--expected-profile`.
The helper checks that binding before creating or updating the lock.
Native code checks the child PID and current on-disk identities on
each reply, handles one challenge at a time, and bounds both streams
and reply time. Closing the reservation waits for the child to exit.
An unresponsive child receives TERM and then KILL.

The controller needs verified gateway shutdown and exclusion for
profile writers that use other locks before it can authorize a
recovery snapshot or build switch.

## Verify gateway shutdown

The macOS update stop uses the installed default Local service and
requires its existing drained-owner proof. It creates a new stop hold
for the selected physical profile and requests one launchd bootout.
A verified result requires both the GUI and user registrations to be
absent and both original process identities to have exited.

Linux uses the verified default systemd user unit,
`hermes-gateway.service`. It requests one stop after checking that
the drained gateway belongs to that unit. The effective unit must
still match the install and report a loaded, inactive, dead state
with zero main and control PIDs and no queued job. Both original
process identities must have exited.

Native code checks the exact stop hold, acquires the Kanban claim
admission and gateway startup locks, and repeats the supervisor
and process checks while holding both. A failed check releases
both and leaves the stop hold and drain state for explicit
recovery. Cancellation after stop dispatch can also leave the
service stopped. The update path preserves any existing stop hold.

The check observes systemd at that point in time. The reservation
fences cooperating gateway starts. The claim admission lock also
fences cooperating Kanban claims and installed service and drain
changes. The helper opens the existing admission lock relative to
the selected profile, without creating it. The private receipt
adds its device and inode as `claim_dev` and `claim_ino` when
`--fence-kanban-claims` is enabled. Both sides check the inode
throughout the reservation, and child exit releases both locks.

## Fence Pocket owner decisions

Both Pocket owner-decision handlers take shared admission on the
same lock. They use the roots of the server-selected ledger and
target authorities. An exclusive updater hold returns the existing
retryable response before a decision writes an intent or answers a
prompt. An admitted decision keeps the lock until its receipt has
settled, even if the async caller disconnects during a database
write. Receipt lookup uses its existing separate path.

## Fence Settings saves

The shared YAML writer takes shared admission before its final
readability and omission checks. It keeps admission through YAML
publication and the writer's metadata updates. The profile and
any linked `config.yaml` target use their physical admission
locks. While the updater holds exclusive admission, both the
standard and raw Settings save endpoints return a retryable conflict.

Single-key `config.yaml` updates use the same admission lock from
their read through publication. This covers the shared YAML writer
used for CLI runtime settings, personality, pruning policy and update
channels. An unsuccessful or unnecessary edit releases admission.

First-run config creation uses the same admission lock for the
annotated template and the sparse defaults. It prepares a private
file in the destination directory and publishes complete bytes only
at an absent path. A concurrent file or symlink stays in place.
A filesystem without hard links returns an error before publication.

`hermes migrate xai --apply` holds the same admission from its
config read through its pre-migration backup and publication. While
the updater holds exclusive admission, the command fails with the
retryable busy message, leaves `config.yaml` unchanged and writes no
backup. The dry-run scan does not take admission.

Production activation still requires fencing restore, manual edits
and broader database writers.
