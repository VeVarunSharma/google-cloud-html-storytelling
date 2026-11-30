# Google AI, Gemini Enterprise Agent Platform, and Antigravity Enterprise

Authoritative architectural guidance for Google Cloud AI decks covering the **Gemini
Enterprise Agent Platform** (unified evolution of Vertex AI), the **Google, DeepMind,
Gemma, and Partner model catalogs**, and **Google Antigravity Enterprise** deployments.
Models, launch stages, regional residency, and IAM prerequisites evolve continuously —
always verify live documentation before publishing any deck.

## Contents
1. [Gemini Enterprise Agent Platform (4 pillars)](#1-gemini-enterprise-agent-platform-4-pillars)
2. [Live model catalog verification rule](#2-live-model-catalog-verification-rule)
3. [Google, DeepMind, Gemma, and Partner model landscape](#3-google-deepmind-gemma-and-partner-model-landscape)
4. [Google Antigravity Enterprise surfaces, licensing, and auth](#4-google-antigravity-enterprise-surfaces-licensing-and-auth)
5. [Dual-PSC private networking, VPC-SC, and mTLS](#5-dual-psc-private-networking-vpc-sc-and-mtls)
6. [Models, Enterprise Orchestrator, hybrid execution, and sandboxing](#6-models-enterprise-orchestrator-hybrid-execution-and-sandboxing)
7. [Turning AI and Antigravity facts into slides](#7-turning-ai-and-antigravity-facts-into-slides)

## 1. Gemini Enterprise Agent Platform (4 pillars)

The [Gemini Enterprise Agent Platform](https://docs.cloud.google.com/gemini-enterprise-agent-platform/overview)
(raw Markdown: `https://docs.cloud.google.com/gemini-enterprise-agent-platform/overview.md.txt`)
is Google Cloud's unified evolution of Vertex AI for building, scaling, governing, and
optimizing enterprise agents. Organize platform capability slides around its four official
pillars rather than ad-hoc product buckets:

| Pillar | Core capabilities | Slide & diagram framing |
|--------|-------------------|-------------------------|
| **Build** | Agent Development Kit (ADK), Agent Studio, Agent Garden, CodeMender, Model Garden (200+ models), RAG Engine, Vector Search, Managed Agents API / Interactions API | How teams author agents, ground them on enterprise knowledge, and select first-party, open, or partner models. |
| **Scale** | Agent Runtime (sub-second cold starts, long-running agents), Agent Platform Sessions, Agent Platform Memory Bank, Code Execution sandbox | Production execution lifecycle: durable state, memory across turns, isolated code execution, and responsive scaling. |
| **Govern** | Agent Registry (agents, tools, and MCP servers), Agent Identity, Agent Gateway + Model Armor, Governance Policies (Content Protection and Semantic governance), AI Threat & Vulnerability Scanning, AI Content Detection API | Enterprise control plane: catalog every agent/tool/MCP server, enforce identity and policy at the gateway, scan threats, and verify AI-generated content. |
| **Optimize** | Agent Evaluation (Multi-Turn AutoRaters, Online Evaluation), Agent Simulation, Observability (Unified Trace Viewer), Prompt Optimization | Closed-loop quality engineering: simulate trajectories before release, trace multi-step tool calls, and evaluate production traffic continuously. |

Pair platform pillar slides with the
[Well-Architected AI and ML perspective](GCP_WELL_ARCHITECTED.md#3-cross-pillar-perspectives)
so slides explain *why* each guardrail (VPC-SC, Model Armor, Agent Identity, Online
Evaluation) exists.

## 2. Live model catalog verification rule

**Mandatory before citing any model in a deck:** Google and partner models ship, graduate
from Preview to GA, deprecate, and expand regions frequently. **Never copy model names,
model IDs, GA/Preview badges, thinking levels, or regional availability from memory or
from a prior deck.** Fetch the live canonical catalog on the day you build the presentation:

| Catalog | Clean link for `.src` footer | Raw Markdown endpoint for research |
|---------|------------------------------|------------------------------------|
| Gemini Enterprise Agent Platform overview | `https://docs.cloud.google.com/gemini-enterprise-agent-platform/overview` | Append `.md.txt` |
| Google first-party models | `https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/google-models` | Append `.md.txt` |
| Partner models (Model-as-a-Service) | `https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/partner-models/use-partner-models` | Append `.md.txt` |
| Model Garden explorer | `https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/model-garden/explore-models` | Append `.md.txt` |
| Org Policy model access control | `https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/control-model-access` | Append `.md.txt` |
| Google DeepMind models & model cards | `https://deepmind.google/models/` and `https://deepmind.google/models/model-cards/` | Fetch HTML directly |
| Google Antigravity Enterprise docs | `https://antigravity.google/docs/enterprise` | Append `.md` (`https://antigravity.google/docs/enterprise.md`) |

Copy every launch stage (`GA`, `Preview`, `Deprecated`, or allowlist/unlabelled) verbatim
from the live catalog page and record the exact verification date on `#references`.

## 3. Google, DeepMind, Gemma, and Partner model landscape

Orientation snapshot verified against live official docs in **November 2026** (illustrative
baseline — **always re-verify live via § 2 before citing**):

| Family | Current models & stages (verify live!) | Key slide & governance notes |
|--------|----------------------------------------|------------------------------|
| **Gemini 4 Frontier** | `Gemini 4 Neon` (+ Cyber allowlist), `Gemini 4 Hydrogen`, `Gemini 4 Carbon` (+ Cyber allowlist), `Gemini 4 Argon` (+ Cyber Permissive allowlist) — **GA** | Flagship frontier reasoning, coding, and agentic orchestration; Cyber variants require allowlist enrollment. |
| **Gemini 3.x / 2.5 Workhorse, Audio, Live, and Robotics** | `Gemini 3.8 Flash`, `3.8 Flash Cyber`, `3.8 Live`, `3.8 Flash TTS`, `3.8 Flash-Lite TTS`; `Gemini 3.7` / `3.6` / `3.5 Flash`; `3.5` / `3.1 Flash-Lite`; `Gemini 3.1 Pro` (**Preview**); `Gemini 3 Flash` (**Preview**); `Gemini 2.5 Pro` / `Flash` / `Flash-Lite` / `Live`; `Gemini Robotics ER 2` (**Preview**) | High-throughput Flash tiers, real-time bidirectional Live audio/video, TTS, and embodied robotics reasoning. |
| **Multimodal Image, Video, Music, World, and Embeddings** | **Nano Banana 2.1** (`Gemini 3.1 Flash Image` / `Flash-Lite Image` / `3 Pro Image`); **Gemini Omni 1.2 Flash** (**GA**) & `Omni 1.1 Flash` (**Preview**); **Veo 3.1 Generate / Fast** (**GA**) & `Veo 3.1 Lite` (**Preview**); **Lyria 3 Pro / Clip** (**Preview**) & `Lyria 2` (**GA**); **Genie 4** (DeepMind world model); **Gemini Embedding / Multimodal Embeddings**; **SynthID** watermarking | Distinguish GA vs Preview carefully (for example `Veo 3.1 Generate`/`Fast` GA vs `Veo 3.1 Lite` Preview; `Lyria 2` GA vs `Lyria 3` Preview). Pair media-generation slides with **SynthID** provenance and **AI Content Detection API**. |
| **Open Models (Gemma)** | `Gemma 4`, `Gemma 3n`, `Gemma 3`, `ShieldGemma 2`, `PaliGemma`, `CodeGemma`, `TxGemma`, `MedGemma`, `MedSigLIP`, `T5Gemma` | Open-weights models spanning on-device (`3n`), safety classifiers (`ShieldGemma 2`), vision-language (`PaliGemma`), coding (`CodeGemma`), and healthcare/therapeutics (`MedGemma`, `MedSigLIP`, `TxGemma`). Use official icon `#gdm-gemma`. |
| **Model Garden Partner Models (MaaS)** | Anthropic `Claude Opus 5.5` and `Claude Sonnet 5.5` (thinking levels `low` / `medium` / `high` / `max`), Mistral, Meta Muse, Grok | Require `Consumer Procurement Entitlement Manager` or admin opt-in; billed by token with optional provisioned throughput; restrictable via [Org Policy model access control](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/control-model-access). |

## 4. Google Antigravity Enterprise surfaces, licensing, and auth

Reference source: [Google Antigravity Enterprise documentation](https://antigravity.google/docs/enterprise)
(`https://antigravity.google/docs/enterprise.md`).

### Supported enterprise surfaces (and critical exclusions)

| Surface | Gemini Enterprise support | Architectural caveat |
|---------|---------------------------|----------------------|
| **Antigravity App** | Supported (`#agy-icon`) | Full enterprise auth, policies, and Agent Platform connectivity. |
| **Antigravity CLI (`agy`)** | Supported (`#ms-terminal`) | Supports `--mode plan`, `--sandbox=true`, and automated/CI developer workflows. |
| **IDE Extensions** | Supported (`#ms-code`) | VS Code, Visual Studio, JetBrains, Zed, Xcode, and Eclipse. |
| **Standalone Antigravity IDE** | **Not supported** | Never depict standalone Antigravity IDE in a Gemini Enterprise deployment architecture. |
| **Legacy Gemini Code Assist extensions** | First-party Gemini only | Do **not** support third-party partner models (such as Claude 5.5). |

### Licensing, IAM roles, and provisioning sequence

- **Licensing:** Requires either a **Gemini Enterprise Standard / Plus** seat license OR
  **Gemini Enterprise Pay-as-you-go**.
- **Core IAM roles:** End users require `roles/discoveryengine.agentspaceUser`; platform
  administrators require `roles/discoveryengine.agentspaceAdmin`.
- **Mandatory provisioning advisory (call out on rollout slides!):**
  1. Enable `aiplatform.googleapis.com` **~5 minutes BEFORE** purchasing Gemini Enterprise
     licenses so backend service provisioning completes cleanly.
  2. Explicitly enable **AI developer tools** per target region (`global`, `us`, or `eu`)
     under **Gemini Enterprise > Settings > AI developer tools**.

### Three authentication modes

| Mode | Configuration | Enterprise fit & caveats |
|------|---------------|--------------------------|
| **Google Cloud SSO** | Cloud Identity / Google Workspace login | Simplest enterprise setup for Google-federated workforces. |
| **BYOID via Workforce Identity Federation (WIF)** | `locations/global/workforcePools/...` (`#gcp-wif`) | Brings external IdP identities (Okta, Microsoft Entra ID, Ping) directly without syncing Google user accounts. |
| **Application Default Credentials (ADC)** | `AGY_ADC_AUTH=true` | Useful for local developer/CLI credentials. **Explicit caveats:** models older than Gemini 3 Flash are unsupported, and image generation is unavailable in `us`/`eu` multi-regions. |

## 5. Dual-PSC private networking, VPC-SC, and mTLS

Enterprise deployments enforcing **`us` or `eu` data residency over private networks**
hit a critical TLS wildcard constraint that every architecture slide MUST depict
accurately:

> **Why one global PSC or PGA endpoint fails for regional `us`/`eu` endpoints:**
> Global Private Google Access (`private.googleapis.com` / `restricted.googleapis.com`)
> and global Private Service Connect (PSC) endpoints serve a single-level
> `*.googleapis.com` wildcard certificate. That certificate does **NOT** match
> multi-level regional endpoints (`*.<location>.rep.googleapis.com`).

### Required Dual-PSC topology for private `us` / `eu` deployments

Configure **BOTH** private paths inside the Shared VPC Host Project:

1. **Global PSC / PGA endpoint** (control plane — license discovery & model catalog):
   - Routes `businessaicode.googleapis.com` and `cloudcode-pa.googleapis.com`.
2. **Regional PSC endpoint + Private Cloud DNS zone** (`#gcp-psc` + `#gcp-dns`, data plane — regional model inference):
   - Routes `businessaicode.<us|eu>.rep.googleapis.com` and `aiplatform.<us|eu>.rep.googleapis.com`.

### VPC Service Controls, mTLS, and auditability

- **VPC Service Controls (`#gcp-vpcsc`):** The service perimeter MUST include **BOTH**
  `businessaicode.googleapis.com` **and** `aiplatform.googleapis.com` to prevent API
  exfiltration across both the Antigravity code service and underlying model inference.
- **mTLS endpoints:** For mutual TLS enforcement, configure
  `businessaicode.mtls.googleapis.com`, `aiplatform.mtls.googleapis.com`, and
  `discoveryengine.mtls.googleapis.com`.
- **Audit & telemetry:** Enable **Request/Response Logging** alongside Cloud Audit Logs
  (`#gcp-audit`) and Cloud Logging (`#gcp-logging`) for compliance review.

## 6. Models, Enterprise Orchestrator, hybrid execution, and sandboxing

- **First-party Gemini models (enabled by default in Antigravity Enterprise):**
  `gemini-4-neon`, `gemini-4-carbon`, `gemini-4-argon`, `gemini-4-hydrogen`,
  `gemini-3.8-flash`, `gemini-3.7-flash`, `gemini-3.6-flash`, and
  `gemini-3.1-pro-preview` (re-verify exact default list live!).
- **Enterprise Orchestrator (`gemini-pro-orchestrator`):** In Gemini Enterprise, the
  orchestrator pairs **Gemini 4 Carbon (High)** as planner with **Gemini 4 Hydrogen (High)**
  as executor only. Custom planner/executor overrides are available only in Google AI
  Pro/Ultra — never claim custom orchestrator pairing for Gemini Enterprise.
- **Third-party partner models (`claude-opus-5-5-<level>`, `claude-sonnet-5-5-<level>`):**
  - Require explicit administrator opt-in (`Consumer Procurement Entitlement Manager` /
    admin toggle); disabled by default.
  - Billed by token (optional provisioned throughput available via Model Garden).
  - Supported in `global`, `us`, or `eu` regions only — **no in-country single regions**.
- **Hybrid Execution transparency (CRITICAL for security & FinOps slides):** Even when a
  third-party partner model (such as Claude 5.5) serves primary coding turns, lightweight
  first-party Gemini models run in the background for context management and summaries,
  consuming first-party Gemini tokens. State this clearly whenever presenting partner
  model governance, billing, or data-flow diagrams.
- **Human-in-the-loop controls and terminal sandboxing:**
  - OS-native terminal sandboxing is on by default (`seatbelt` on macOS, `bubblewrap` on
    Linux; enforced via `--sandbox=true`).
  - Policy engine supports granular `allow` / `ask` / `deny` rules plus plan-first
    execution (`--mode plan`) so sensitive shell commands, file writes, or deployments
    require explicit developer approval.

## 7. Turning AI and Antigravity facts into slides

- **Bundled starter:** Start from `assets/antigravity-agent-platform-slides.html` (7 slides:
  `agy-cover`, `agy-surfaces-auth`, `agy-architecture`, `agy-models`,
  `agy-hybrid-governance`, `agy-rollout`, `references`; worked example:
  [Antigravity & Agent Platform story](https://github.com/VeVarunSharma/google-cloud-html-storytelling/blob/main/examples/antigravity-agent-platform-story.html))
  when building an Antigravity or Gemini Enterprise Agent Platform briefing.
- **Official icons only:** Use `#agy-icon` (4-color), `#agy-icon-mono` (`currentColor`),
  `#agy-icon-white` (dark/solid panels), `#gdm-gemma` (official DeepMind Gemma SVG),
  `#ms-spark` (`auto_awesome` sparkle glyph), `#gcp-vertex`, `#gcp-cat-agents`, `#gcp-psc`,
  `#gcp-dns`, `#gcp-vpcsc`, `#gcp-wif`, and `#gcp-audit`. See
  [Official icons](OFFICIAL_ICONS.md) for brand compliance — never scrape unofficial
  third-party Gemini logos and never commit downloaded press SVGs to Git.
- **Architecture blueprint:** Follow the Dual-PSC + VPC-SC recipe in
  [Architecture diagrams § 7](ARCHITECTURE_DIAGRAMS.md#7-layout-recipes) and tag every
  model's launch stage verbatim from today's live `.md.txt` / `.md` documentation.
