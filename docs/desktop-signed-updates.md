# Signed desktop update checks — proposed release contract

Status: implemented behind a build-time flag that defaults to off; the existing
update paths remain active while it is off. No production host or key is
configured. Do not enable or ship on the strength of this document.

The Commroom package needs an informational update check, separately enabled by
an explicit package configuration and disabled by default. A release must embed
an owner-approved HTTPS manifest URL and Ed25519 verification key; an empty or
invalid configuration refuses checks. A user cannot cause requests to arbitrary
hosts through an in-app URL or a manifest redirect. The check does not install,
execute, or automatically download an artifact. Selecting the host and signing
key is an owner release task; no production host or key is selected here.

The publisher signs the exact UTF-8 payload bytes, with a detached Ed25519
signature in a size-bounded canonical JSON envelope. The envelope contains
base64url `payload` and `signature` fields; both the envelope and payload use
the exact compact JSON representation produced by `JSON.stringify`. The signed payload identifies the schema,
product, release channel, version, publication and expiration times, and each
platform's artifact name, size, SHA-256 and HTTPS download URL. Verification
precedes parsing or display. Reject invalid signatures, expired or future-dated
payloads, invalid versions, duplicate or unrecognized fields, unsupported
platforms, ambiguous artifact names, non-HTTPS URLs, credentials, non-allowlisted
origins, oversized responses and redirects. Time, size and network failure are
reported as unavailable, never as up to date.

The client compares a verified release with its current version, and persists a
monotonic signed sequence atomically before offering it. A lower sequence, a
changed payload at the same sequence, or a storage failure must not be treated
as an accepted new release. Tests cover replay, corrupted state, concurrent
checks in one process and a pre-existing cross-process lock. A crash can leave the lock behind, causing
checks to fail closed; recovery requires verifying that no other app instance is
checking before removing that lock. In a source-level fixture, killing the lock
holder caused the next check to fail before fetching; after verifying that the
holder exited and removing the lock, a signed fixture was accepted. Power-loss,
proxy, key rotation and native Windows/macOS behavior still require tests.
Recovery after an expired manifest or lost sequence state must be explicit and
documented. A future key rotation needs an owner-reviewed trust transition,
revocation and recovery process; embedding an unprovisioned or test
key in a shipping build is not acceptable.

Integration must cover the actual packaged check and apply entry points for all
three platforms, including the existing macOS electron-updater, Windows App
Installer and checkout strategies. Existing runtime, gateway, provider and OS
network traffic is separate and needs its own privacy review. Disable or route
legacy package update paths deliberately: merely adding a verifier cannot prove
that another entry point will not bypass it. Package integrity and OS signature
checks remain required even after a manifest passes verification.

The payload has exactly these fields: `schema` (integer `1`), `product`
(`commroom`), `channel` (`stable`), positive safe-integer `sequence`, stable
three-part `version`, UTC `issuedAt` and `expiresAt` in second precision, and
`artifacts` (one to sixteen entries, with distinct `platform` values). Each
artifact has exactly `platform`, `name`, positive integer `size` in bytes,
`sha256` in lowercase hex, and `url`. The current platform is the Node platform
and architecture joined by a hyphen. The checker accepts at most 64 KiB of
response data and a 31-day validity window. Release publishers must generate the
compact JSON once and sign those exact bytes; reformatting changes the signature.

In signed mode the UI reports an informational result, keeps the check button
available, and does not offer installation or the unrelated upstream release
notes. The bulk update flow also skips installing this check-only client. While the flag is off, all existing update owners and
network behavior remain as before. Audit and deliberately migrate those paths
before treating the signed mode as the sole update path in a public build.

## Offline manifest signing aid

The prepared source includes `scripts/sign-update-manifest.ts`. On a trusted
machine with its pinned Node dependencies installed, provide an exact compact
JSON payload and an owner-verified Ed25519 public key. Supply the corresponding
unencrypted PEM private key via standard input; the tool generates no key and
makes no network requests. Keep the key in an approved secure environment and
do not put its contents in command arguments, source control or logs. For HSM
or encrypted-key workflows, use an owner-reviewed signer instead.

```sh
node --import tsx scripts/sign-update-manifest.ts '<payload.json>' '<new-envelope.json>' '<approved-origin>' '<platform-architecture>' '<public-key.pem>' < '<private-key.pem>'
```

The tool requires the private key to match the supplied public key and runs the
actual desktop verifier on its output before writing a new file exclusively. The
verifier enforces canonical JSON, origin, platform and validity window; the
signer does not hash artifacts, verify platform signatures, compare the public
key with a shipped app, maintain a publisher sequence ledger or publish the
result. Independently perform those release checks, including every platform,
rollback and key-recovery policy. A successful signature is not release approval.

## Offline verification and rollback state

Use the prepared Desktop source and its pinned Node dependencies. Verify an
already-downloaded envelope against the same trusted public key, origin,
platform, installed version and durable sequence checks used by Desktop:

```sh
node --import tsx scripts/verify-update-manifest.ts '<envelope.json>' '<approved-public-key.pem>' '<approved-origin>' '<platform-architecture>' '<installed-version>' '<private-state.json>'
```

The command makes no network request and prints only the verified availability
result. Keep one protected state file per product/channel and do not reset it
on ordinary checks: a missing state is treated as a first check. Protect its
parent directory from other writers. Lower sequence, changed payload at the same
sequence, a version older than the supplied installed version, invalid or
expired signatures, and state errors fail the command. The state also records the highest verified version and rejects a lower one,
even with a higher sequence. Older two-field state has no version history; it
is upgraded after the next valid verification, so earlier offered versions
cannot be reconstructed. Deleting or replacing state removes replay protection. Do not use this tool to install artifacts: verify the
actual artifact's digest and platform signature separately.

For testing, generate a disposable Ed25519 key pair locally and treat it only as
a fixture; never embed it in a public build. Production signing keys and the
public key's authenticated distribution belong to the owner. Keep the private
key out of source control, command arguments and logs; use an owner-approved
secure signing environment and define rotation, revocation and recovery before
publication. The signer accepts exact canonical payload bytes, checks them with
the Desktop verifier, and generates the signed envelope; the operator supplies
and independently verifies artifact hashes and the monotonic sequence.

## Native updater channel requirement

The Desktop strategy boundary refuses the macOS `electron-updater` and Windows
`app-installer` mechanisms when their build stamp lacks channel metadata. When
metadata is present, the existing channel strategy resolves the target and
supplies its native verifier. This intentionally disables the legacy native
update paths that lack a pinned channel; those installations need an official
manual update or a properly provisioned channel build. Store, external and
checkout owners retain their existing dispatch. This guard does not prove an
artifact was signed, establish a trustworthy feed, or activate the separate
Commroom signed-manifest check. Rebuild and test each actual packaged OS path
before release; no native installer was exercised by this source-level change.
