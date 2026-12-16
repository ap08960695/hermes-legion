# Desktop first-run privacy and recovery

The desktop declines `shared_metrics.*` RPCs and does not create the desktop
startup, update-run or renderer-crash telemetry receipts. Its former telemetry
consent offer and settings control are not shown. Existing receipts and the
connected gateway's own telemetry configuration are left untouched. A gateway,
model provider, integration or tool can process messages and operate under its
own settings and policies. Fonts and spell-check dictionaries can be downloaded
from Google; the desktop may also contact Google for network checks. The
gateway can contact other services according to its own configuration. On Linux, local crash diagnostics may write logs and
minidumps; the crash reporter is configured without upload.

First-run setup describes those boundaries before the local/remote choice, on the
provider picker and in the setup chat, including when a setup chat is resumed. Closing the app during a setup run
now asks the backend to resume that run on the next launch. The existing backend
also retries the opening turn if it never reached the session database. Closing
the first-run screen no longer waits on a blocked configuration read; admitted
configuration writes still hold quit until saved or an error is surfaced.

Verification covers the focused desktop privacy and onboarding tests, backend
session tests, isolated visual component fixtures, a packaged Linux bootstrap-screen restart
after forced termination, and a packaged Linux restart against a real isolated
gateway that kept the same unfinished setup session. The local provider fixture
did not complete a model response. A network trace showed font and dictionary
requests and attempted connectivity checks; a later run hid host resolver and
system bus sockets as well as blocking external IP traffic. The packaged Linux first-run screen also closed normally after a previously
reproduced read-only quit stall was fixed. Gateway or machine crashes during setup, a network capture across all platforms and services, a full
accessibility review, and existing shared-gateway configurations remain release
gates. Do not infer the privacy behavior of an independently operated gateway.
