# Bot team, families and provider twins

Legion now describes a working team topology: a Captain, role-specific workers, native-provider twins, and six retired Web specialists. A role is a job contract; a profile is an executable Hermes identity; a provider lane supplies capability; a native credential pool supplies authorized account access. These are different things.

| Public role | Job |
|---|---|
| Legatus | Captain: coordinate, specify, route, inspect evidence, ask only material owner questions |
| Strategist | Architecture, planning and dependency decomposition |
| Scout | Research and source/reference collection |
| Oracle | Evidence analysis and decision briefs |
| Artificer | Implementation |
| Auditor | Independent review |
| Prober | Testing and acceptance evidence |
| Archivist | Documents and structured deliverables |
| Studio | Media/visual production |
| Vox | Voice scripting and authorized audio-workflow preparation |
| Scribe | Writing and compact recoverable handoffs |
| Prism | Visual analysis on a verified image-capable route |
| Sentinel | Operator and process observation |
| Steward | DevOps, release preparation and rollback |
| Custodian | Genuine incident/maintenance investigation |

The full example has **34 profiles**: Captain and planner, two native-provider variants for each of thirteen other families, and six retired Web specialists. The provider twins use distinct `-codex` / `-claude` profile IDs but follow the same family contract. The Claude twin is preferred for every family and the Captain and planner are Claude profiles (see [default providers](#default-providers)). Actual model IDs in the full example are operator-selected placeholders.

| Web specialist | Suitable role |
|---|---|
| Forge Web | Coding |
| Atlas Web | Research and documents |
| Citadel Web | Architecture and planning |
| Tribunal Web | Deep independent review |
| Spark Web | Short triage and tests |
| Press Web | Document batch preparation |

The Web specialists are retired (owner decision 2026-11-30): their templates stay registered so existing profiles and bundles still validate, but they rank below every native twin and the Captain never assigns them unless the operator re-enables one. Private data cannot enter a public-only route. A name or subscription label proves neither quota nor tools, vision or audio support. An independent reviewer is a different worker/run with the appropriate gates, not merely a second account name.

Start with `examples/team.small.json` (five Claude profiles) if the full roster is unnecessary. Reference metadata in `roles.json` / `examples/` is **not** raw Hermes configuration. Native configuration fragments live under `profiles/native/`; follow [setup](setup-multi-account.md). No original private bot name, persona, account or rename map is included.

## Default providers

Owner decision 2026-11-30: no Codex by default. Every default the kit selects is Claude (`anthropic`), with the same mapping the reference installation uses:

| Slot | Model |
|---|---|
| Thinking/planning roles (Captain, Strategist, `think` workers) | `claude-opus-5-5` |
| Base and `action` workers, delegation, MoA references and aggregator | `claude-sonnet-5-5` |
| Compression (`auxiliary.compression`) | `claude-haiku-5-5` |

- `-codex` twins remain registered as opt-in alternates with a lower preference than the Claude twin. Existing installed profiles are not changed by this kit.
- Web lanes are retired from the defaults. The kit ships no Web queue or Web runner, so there is nothing to disable here; an installation that runs its own Web queue should keep it disabled.
- Hermes' built-in MoA default uses a Claude reference and aggregator; prompt suggestions no longer fall back to a Codex subscription.
- Kept on purpose: the `openai-codex` provider, its auth and the `chatgpt-web/` transport (needed by profiles that still opt in); `image_gen` (the kit sets no image provider; installations that use `openai-codex` image generation keep it because no non-OpenAI option replaces it); OpenAI STT/TTS model lists; the NVIDIA-hosted `openai/gpt-oss-20b` prompt-suggestion model (an open-weights model on NVIDIA, not Codex).

## Planning and execution

The Captain template names the optional Strategist role as a planning choice for complex work. A ready specialist can execute a bounded task directly, without a separate planning card when one adds no value. Create or assign cards only through the existing native workflow after checking duplicates, dependencies, permissions, holds and quotas. A template is guidance, not automatic dispatch or evidence that a particular session loaded it. Select only configured and authorized models and providers; existing account bindings and fallback policy remain in force.
