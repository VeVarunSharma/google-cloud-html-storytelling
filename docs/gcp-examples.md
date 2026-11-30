# Google Cloud Example Gallery

Walkthrough and browser captures of the three worked offline examples shipped in `examples/`. Download the raw `.html` files from GitHub and open them locally in any browser — no server or internet connection is required at runtime.

Append `?theme=dark` for Cloud Night mode and `#<slide-id>` to jump directly to a slide (for example `antigravity-agent-platform-story.html?theme=dark#agy-architecture`).

## Enterprise Agentic AI (13 slides)

**File:** [examples/sample-deck.html](../examples/sample-deck.html)  
**Source:** [skills/gcp-html-storytelling/assets/deck-template.html](../skills/gcp-html-storytelling/assets/deck-template.html)

Demonstrates all 13 slide patterns, the interactive `[data-player]` animated request path (`#flow-player`), and a resource-level private multi-agent Google Cloud topology grounded in [Gemini Enterprise Agent Platform](https://docs.cloud.google.com/gemini-enterprise-agent-platform/overview), the [Agentic AI architecture guides](https://docs.cloud.google.com/architecture/agentic-ai-overview), and [Multi-agent private networking patterns](https://docs.cloud.google.com/architecture/multi-agent-private-networking-patterns).

### Cover & pattern sampler

![Enterprise Agentic AI cover slide with Vertex AI Orbit visual](images/preview-title.png)

![Six Cloud Daylight slide patterns from the Agentic AI sample deck](images/preview-patterns.png)

### Resource-level architecture (Cloud Daylight & Cloud Night)

Jump directly to `sample-deck.html#reference-architecture` (light) or `sample-deck.html?theme=dark#reference-architecture` (dark):

![Agentic AI reference architecture in Cloud Daylight showing Shared VPC, Private Service Connect, and VPC Service Controls](images/preview-architecture.png)

![Agentic AI reference architecture in Cloud Night dark theme](images/preview-architecture-dark.png)

### Light & dark theme comparison

![Cloud Daylight and Cloud Night split comparison of the overview slide](images/preview-themes.png)

### Slide index

| # | Slide ID | Pattern | Key Google Cloud concepts |
|---|---|---|---|
| 1 | `#welcome` | Title + Orbit SVG | Vertex AI core, Cloud Run, GKE, BigQuery, AlloyDB, Shared VPC, PSC, VPC-SC |
| 2 | `#big-picture` | 5-stop journey track | Landing Zone → Shared VPC → Agent Runtime → Grounding → Governed Ops |
| 3 | `#ch-foundations` | Chapter + Signal Mesh SVG | Cloud Identity, Shared VPC, VPC-SC converging on Vertex AI |
| 4 | `#capabilities` | 6-card grid + launch tags | Vertex AI, Cloud Run, GKE Autopilot, BigQuery, AlloyDB, Security Command Center |
| 5 | `#request-path` | Wide flow diagram + legend | Global External ALB, Cloud Armor, Gemini Enterprise, A2A & MCP over PSC |
| 6 | `#flow-player` | Interactive `[data-player]` | Step-by-step animated multi-agent flow with Play/Pause/Replay controls |
| 7 | `#runtime-choice` | Comparison table | Vertex AI Agent Engine vs Cloud Run vs GKE Autopilot vs Compute Engine |
| 8 | `#reference-architecture` | Resource-level architecture | Org/Folder, Shared VPC Host & Service Projects, Cloud NGFW, PSC, SWP, VPC-SC |
| 9 | `#posture` | KPI evidence + callouts | Zero public backends, 3 defense layers, 6 Well-Architected pillars, AI & ML perspective |
| 10 | `#decision-guide` | SVG decision tree | Grounded search vs Single-Agent ADK vs Multi-Agent A2A |
| 11 | `#customer-voice` | Brief quote + before/after | Platform security architect persona + siloed vs Shared VPC governance |
| 12 | `#next-steps` | 90-day roadmap track | 30/60/90-day phased rollout gates |
| 13 | `#references` | Dated references | Verified `docs.cloud.google.com` & `cloud.google.com` sources |

---

## Enterprise Landing Zone (7 slides)

**File:** [examples/gcp-landing-zone-story.html](../examples/gcp-landing-zone-story.html)  
**Starter:** [skills/gcp-html-storytelling/assets/gcp-landing-zone-slides.html](../skills/gcp-html-storytelling/assets/gcp-landing-zone-slides.html)

A focused seven-slide architecture story grounded in [Landing zone design](https://docs.cloud.google.com/architecture/landing-zones), the [Enterprise Foundations Blueprint](https://docs.cloud.google.com/architecture/blueprints/security-foundations), [Deployment archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes), and all six pillars of the [Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework).

### Cover & Layer Stack

![Enterprise Landing Zone title slide with a 3-layer stack SVG](images/preview-lz-cover.png)

### Resource-level Landing Zone architecture (Cloud Daylight & Cloud Night)

Jump directly to `gcp-landing-zone-story.html#lz-architecture` (light) or `gcp-landing-zone-story.html?theme=dark#lz-architecture` (dark):

![Landing Zone reference architecture in Cloud Daylight showing Shared VPC, Cloud Interconnect, HA VPN, and VPC-SC](images/preview-lz-architecture.png)

![Landing Zone reference architecture in Cloud Night dark theme](images/preview-lz-architecture-dark.png)

### Well-Architected six-pillar trade-offs

![Six Google Cloud Well-Architected Framework pillars mapped to concrete landing zone trade-offs](images/preview-lz-waf.png)

### Slide index

| # | Slide ID | Pattern | Key Google Cloud concepts |
|---|---|---|---|
| 1 | `#lz-cover` | Title + Layer Stack SVG | Org/Identity → Shared VPC & Interconnect → VPC-SC & Security Command Center |
| 2 | `#lz-hierarchy` | Wide hierarchy SVG + cards | Organization, Folders (`common`, `prod`, `non-prod`), Host/Service Projects, Org Policies |
| 3 | `#lz-architecture` | Resource-level architecture | External ALB, On-Premises Interconnect & HA VPN, Shared VPC, Cloud NGFW, NAT, DNS, VPC-SC |
| 4 | `#lz-archetypes` | 6-row comparison table | Zonal, Regional, Multi-regional, Global, Hybrid, and Multicloud trade-offs |
| 5 | `#lz-waf` | 6-card pillar grid | Operational Excellence, Security, Reliability, Cost, Performance, Sustainability |
| 6 | `#lz-gitops` | 4-step workflow | Terraform IaC → Cloud Build policy checks → Peer approval → SCC & Audit Logs |
| 7 | `#references` | Dated references | Verified Cloud Architecture Center & blueprint sources |

---

## Google Antigravity on Agent Platform (7 slides)

**File:** [examples/antigravity-agent-platform-story.html](../examples/antigravity-agent-platform-story.html)  
**Starter:** [skills/gcp-html-storytelling/assets/antigravity-agent-platform-slides.html](../skills/gcp-html-storytelling/assets/antigravity-agent-platform-slides.html)

A seven-slide enterprise architecture story grounded in [Antigravity in Gemini Enterprise](https://antigravity.google/docs/enterprise), [Gemini Enterprise Agent Platform](https://docs.cloud.google.com/gemini-enterprise-agent-platform/overview), the [Google models catalog](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/google-models), and [Google DeepMind Models](https://deepmind.google/models/), featuring official [Antigravity Press Assets](https://antigravity.google/press) (`agy-icon`) and official DeepMind Gemma (`gdm-gemma`) SVGs.

### Cover & Dual PSC Gate

![Google Antigravity on Gemini Enterprise Agent Platform cover slide with official Antigravity icon and Dual PSC gate visual](images/preview-agy-cover.png)

### Private Networking Architecture (Cloud Daylight & Cloud Night)

Jump directly to `antigravity-agent-platform-story.html#agy-architecture` (light) or `antigravity-agent-platform-story.html?theme=dark#agy-architecture` (dark):

![Google Antigravity private networking architecture in Cloud Daylight showing Global and Regional PSC, Private DNS, VPC-SC, and Model Garden](images/preview-agy-architecture.png)

![Google Antigravity private networking architecture in Cloud Night dark theme](images/preview-agy-architecture-dark.png)

### Governed Models across Gemini 4, Gemma & Partner MaaS

![Model selection table covering Gemini 4 Frontier, Gemini 3.8, Multimodal, Gemma 4, and Model Garden Partner MaaS](images/preview-agy-models.png)

### Slide index

| # | Slide ID | Pattern | Key Google Cloud & Antigravity concepts |
|---|---|---|---|
| 1 | `#agy-cover` | Title + Gate SVG | Antigravity clients → Dual PSC & VPC-SC gate → Gemini 4, Gemma 4, Partner MaaS |
| 2 | `#agy-surfaces-auth` | 3+3 Cards + caveat | App, CLI (`agy`), IDE extensions (not standalone IDE) + Cloud SSO, BYOID WIF, ADC |
| 3 | `#agy-architecture` | Resource-level architecture | Global PSC (`businessaicode` / `cloudcode-pa`) + Regional PSC (`*.rep.googleapis.com`) + Private DNS + VPC-SC |
| 4 | `#agy-models` | 5-row comparison table | Gemini 4 Neon/Carbon/Argon/Hydrogen, 3.8 Flash/Live, Nano Banana 2.1, Omni 1.2, Veo 3.1, Gemma 4, Claude 5.5 |
| 5 | `#agy-hybrid-governance` | KPI + guardrails | Hybrid execution transparency, Enterprise Orchestrator (Carbon + Hydrogen), OS sandboxing, `global`/`us`/`eu` residency |
| 6 | `#agy-rollout` | 4-step rollout | `aiplatform` pre-enablement advisory, regional AI Dev Tools, Dual PSC + VPC-SC, SSO/WIF/ADC + Org Policies |
| 7 | `#references` | Dated references | Verified `antigravity.google`, `docs.cloud.google.com`, and `deepmind.google` links |

---

## Refresh documentation screenshots

Capture fresh 1600×900 renders from the generic `examples/` decks (never customer decks):

```powershell
python skills\gcp-html-storytelling\scripts\render_check.py examples\sample-deck.html --sizes 1600x900 --slides welcome,big-picture,capabilities,flow-player,runtime-choice,reference-architecture,posture,decision-guide --theme both
python skills\gcp-html-storytelling\scripts\render_check.py examples\gcp-landing-zone-story.html --sizes 1600x900 --slides lz-cover,lz-architecture,lz-waf --theme both
python skills\gcp-html-storytelling\scripts\render_check.py examples\antigravity-agent-platform-story.html --sizes 1600x900 --slides agy-cover,agy-architecture,agy-models --theme both
```

Review the generated captures before replacing files under `docs/images/`, remove `examples/*-qa/` afterwards, and run `python tools/validate_skill.py` to verify all relative links and image paths.
