# Privacy

This text describes the current source-kit desktop changes and the reviewed public Android source. The publisher must provide a contact and effective date, review this text against the exact shipped builds and enabled services, and publish an approved policy before release.

## Desktop

Commroom's desktop changes disable its shared usage and crash telemetry receipts and do not show the former telemetry consent controls. Existing receipts and a connected gateway's settings are not deleted or changed. On Linux, local crash diagnostics can write logs and minidumps without configured upload. Your operating system or other software may have its own diagnostics.

The desktop can contact Google for fonts, spelling dictionaries and connectivity checks. Your gateway, model providers, integrations and tools may receive messages, attachments or other information and may contact additional services under their own configuration. Local logs and application data can contain sensitive information. Review a log before sharing it.

## Android

Commroom Go connects to the gateway address you choose, normally over HTTPS. Messages, chosen attachments, searches and sign-in information go to that gateway. The gateway may redirect sign-in to its configured identity provider. Links open after confirmation; remote images can load from their own HTTPS hosts after you choose to show them. Android's on-device speech service handles voice input; the app sends recognized text, not recorded audio, to the gateway. The service provider's behavior is outside the app's control.

The reviewed source has no identified advertising, analytics or crash-reporting SDK. It stores credentials using Android's secure key facilities, and may store cached chats, drafts, attachments, settings and widget summaries on the device. Chats and files do not have additional app-level encryption beyond Android storage protection. The reviewed configuration disables Android backup and transfer for app data. App lock hides the app screen from screenshots and recent apps; notification content is hidden on the lock screen.

To remove local Android data, use Android Settings → Apps → Commroom Go → Storage → Clear storage, or uninstall. Account and gateway data must be removed at the gateway. Deleting local data can remove unsent drafts. Permissions include network access, optional notifications and microphone, biometrics for app lock, and a foreground service; the final package's permission list must be checked against the release artifact.

Publisher/contact, effective date, children's policy, retention and applicable legal disclosures require the owner's review. Gateway operators and external providers have separate policies.
