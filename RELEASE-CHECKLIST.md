# Commroom desktop release checklist

This is a release gate, not a claim that installers or public distribution are ready.

- [ ] Assign an application ID, publisher and maintainer contact; supply complete
  reviewed notices for the opt-in recipe in `docs/desktop-public-packaging.md`.
- [ ] Resolve the upstream display font rights and every unresolved dependency
  notice; the public recipe substitutes the kit's OFL Prompt display font.
  Follow `docs/desktop-dependency-notices.md` and review each target's output.
- [ ] Choose supported operating systems and architectures; test installation, launch,
  upgrade, rollback and uninstall on clean machines. Preserve existing Hermes data.
- [ ] Decide the Linux AppImage sandbox policy: the generated launcher adds
  `--no-sandbox` if its user-namespace probe fails or is unavailable. Verify
  confinement and failure behavior on the supported distributions.
- [ ] Verify Linux package dependencies and the ABI required by every bundled ELF
  against each supported clean distribution; rebuild on the selected baseline.
- [ ] Verify the exact source, dependency lockfile, license notices, embedded font
  licenses, installer contents, hashes and provenance for each shipped artifact.
- [ ] Confirm first-run recovery and privacy disclosures against the actual packaged
  application and all enabled integrations, including font, dictionary, network
  check and gateway connections; publish a support and privacy contact.
- [ ] For direct macOS distribution, enroll in the Apple Developer Program, obtain a
  Developer ID Application certificate, enable hardened runtime, sign nested code,
  submit for notarization, staple the ticket and test Gatekeeper on a clean Mac.
  Apple lists the program at USD 99/year, subject to region and eligibility:
  https://developer.apple.com/help/account/membership/program-enrollment and
  https://developer.apple.com/developer-id/ . Unsigned builds may be blocked.
- [ ] For direct Windows distribution, choose and obtain a trusted code-signing
  certificate or signing service, protect its key, timestamp signed binaries and
  test SmartScreen and Smart App Control. Signing does not guarantee reputation:
  https://learn.microsoft.com/windows/apps/package-and-deploy/smartscreen-reputation
- [ ] For store distribution, choose the publisher account and complete the
  applicable identity and organization checks. As checked 2026-12-03, Microsoft
  Learn's “Steps to open a developer account” says its new Store onboarding has
  no registration fee for individual or company accounts; legacy paths can
  differ. Recheck eligibility, regional terms and current fees before enrolling.
  Microsoft signs Store MSIX packages after certification, but the publisher
  must sign an EXE/MSI installer and its PE files before Store submission (see
  Microsoft Learn, “Code signing options for Windows app developers”). Direct
  downloads do not require a store listing. No account or purchase was made.
- [ ] Choose an official update host and securely provision a signing key only after
  an update design has been reviewed. Define key rotation, revocation, rollback
  protection, supported versions and a recovery process; never publish a private key.
- [ ] Complete clean-machine platform acceptance and security review, publish
  checksums and notices, and obtain the owner's explicit release authorization.
