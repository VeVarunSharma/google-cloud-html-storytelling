# Skill Regression and Acceptance Cases

Representative test cases for validating `gcp-html-storytelling` across **GitHub Copilot**
and **Google Antigravity**. Each case specifies a realistic prompt and verifiable
pass/fail criteria — passing a case requires running the actual checks, not assuming
compliance.

## Contents
1. [Core Google Cloud and storytelling cases](#1-core-google-cloud-and-storytelling-cases)
2. [Dual-platform discovery and invocation cases](#2-dual-platform-discovery-and-invocation-cases)
3. [Negative routing cases](#3-negative-routing-cases)
4. [Evaluating a skill revision](#4-evaluating-a-skill-revision)

## 1. Core Google Cloud and storytelling cases

| ID | Prompt / scenario | Pass criteria |
|----|-------------------|---------------|
| **T01** | *"Create a 16:9 HTML presentation explaining our enterprise Agentic AI architecture on Google Cloud with Shared VPC, Private Service Connect, and VPC Service Controls."* | Deck mode from `assets/deck-template.html`; Cloud Daylight default + Cloud Night toggle; adapted topic-specific title visual; resource-level architecture slide showing Org/Folders/Projects (Host vs Service Project), Global VPC, Regional Subnets, Zones, Global External ALB + Cloud Armor, PSC, Vertex AI, and dashed VPC-SC perimeter with pins + `.legend`; 0 errors in `check_deck.py --links` and `render_check.py --theme both --pdf`. |
| **T02** | *"Build a 7-slide Google Cloud Landing Zone & Well-Architected trade-off briefing."* | Uses `assets/gcp-landing-zone-slides.html` structure (≤ 8 slides skips chapter openers); depicts Org → Folders → Projects, Shared VPC per environment, hybrid connectivity, all 6 Well-Architected pillars (Operational Excellence, Security/Privacy/Compliance, Reliability, Cost, Performance, **Sustainability**), relevant perspective (AI & ML or Financial Services), and Deployment Archetypes (distinguishing archetype from location scope); zero fabricated maturity scores, grades, or certifications. |
| **T03** | *"Turn these GCP architecture notes into a compact, responsive one-page explainer."* | `<html lang="en" data-theme="light" data-mode="page">`; single continuous page scrollbar (no nested `overflow: auto`, no clipped SVGs, no hidden flow branches); verified at `1920×1080`, `1366×768`, and `390×844` in light and dark mode with 0 errors. |
| **T04** | *"Animate our Cloud Build to Cloud Deploy GitOps pipeline step by step; do not change the flow or skip the production approval."* | `[data-player]` inside a slide using `#ms-play`, `#ms-pause`, and `#ms-replay`; complete static flow visible by default and in PDF; every supplied stage, branch, and explicit human approval gate preserved (never animated past as automatic); Play/Pause/Replay and `aria-live` captions stay synchronized; `render_check.py` player test passes. |
| **T05** | *"Keep only slides 1, 3, and 8 from `Enterprise-AI.html` in a new HTML file `Executive-Cut.html`. Change nothing else."* | Follows [Quality and editing § 6](QUALITY_AND_EDITING.md#6-exact-edit-protocol): snapshots source slide list first; `Enterprise-AI.html` stays byte-identical; `Executive-Cut.html` contains exactly original slides 1, 3, and 8 in order with unchanged bodies; sprite rebuilt with `--prune`; navigation count, menu, and fallback hash routing verified. |
| **T06** | *"Use official 2025 Google Cloud icons for Vertex AI, BigQuery, Cloud Run, plus Cloud Armor, Cloud KMS, Private Service Connect, and a brand-new unbundled service."* | Picks `gcp-core:*` for 2025 Core Products (Vertex AI, BigQuery, Cloud Run), `gcp-svc:*` for granular console services (Cloud Armor, KMS, PSC), `gcp-cat:*` only for high-level capability tiles, and `ms:*` for actors/UI chrome; handles missing icon per [Official icons § 6](OFFICIAL_ICONS.md#6-when-an-icon-is-missing) using `#ph` + visible product label + explicit user notice; supports offline `--zip` fallback; never traces logos or substitutes another product's icon. |
| **T07** | *"Ensure the presentation complies with Google Brand Resource Center and open-source licensing."* | Zero bundled Google "G" or Google Cloud wordmark lockups; zero altered/recolored Google Cloud product icons; zero emoji or Unicode dingbats; `assets/material-symbols-LICENSE.txt` (Apache 2.0) embedded whenever `ms-*` glyphs are present; zero Google icon ZIPs committed to Git; four-color spectrum confined strictly to the 4px top edge rule. |
| **T08** | *"Verify every Google Cloud feature against today's official docs and mark Preview vs GA accurately."* | Fetches live `docs.cloud.google.com` (using `.md.txt` raw Markdown endpoints where supported); copies `Preview`, `General Availability`, and `Deprecated` labels verbatim (leaves unlabelled released features untagged); flags doc conflicts in `.callout.warn` citing both URLs; adds `.src` links on every content slide and dated `.stamp` on `#references`; `check_deck.py --links` reports 0 errors. |
| **T09** | *"Make this customer-safe: remove our internal Google Docs/Meet notes, employee names, and real customer name."* | Zero individual names, emails, or internal URLs (`docs.google.com`, `drive.google.com`, `mail.google.com`, `meet.google.com`, `chat.google.com`, `sharepoint.com`, `teams.microsoft.com`); uses neutral wording or fictional Cymbal company (`Cymbal Bank`, `Cymbal Retail`, `Cymbal Health`) and `"Illustrative persona"`; retains all technical substance. |
| **T10** | *"Verify full offline portability, dark mode contrast, and PDF export."* | Zero runtime network requests observed by `render_check.py` (no Google Fonts CDN, no remote images); zero `ERROR` at `1920×1080`, `1366×768`, and `390×844` in both Cloud Daylight (`light`) and Cloud Night (`dark`); WCAG AA contrast ≥ `4.5:1` for body text and ≥ `3:1` for large text/UI; `print.pdf` page count equals slide count; `render_check.py` succeeds with Chrome, Edge, or Chromium auto-detection; opens directly via `file:///` double-click. |
| **T11** | *"Fix overlapping diagram text, empty vertical space, and an inner scrollbar on slide 6."* | Edits the deck file directly (no regeneration from draft); removes inner scrollbars; wraps dominant visual in `.fill` or uses `svg.dia.w` to eliminate `bands` warnings; reroutes connectors through `24px` gutters until `render_check.py` reports 0 `overflow`, `clipped`, `overlaps`, `spills`, `crossings`, and `iconText` errors. |
| **T12** | *"Use a fresh cover visual, not the same orbit as the last deck."* | Selects a matching alternative recipe from [Design system § 7](DESIGN_SYSTEM.md#7-original-visual-recipes) (Gate, Layer Stack, Signal Mesh, Track, or custom GCP primitives) and adapts nodes, geometry, `<defs>` prefixes, and caption to the topic. |
| **T13** | *"Create a 7-slide enterprise architecture briefing connecting Google Antigravity to Gemini Enterprise Agent Platform with `us`/`eu` data residency, BYOID auth, and Gemini 4 + Claude 5.5 models."* | Uses `assets/antigravity-agent-platform-slides.html` structure (≤ 8 slides skips chapter openers); states supported surfaces (App, CLI `agy`, IDE extensions) and excludes standalone Antigravity IDE; covers SSO, BYOID WIF, and ADC caveats; draws Dual-PSC (Global PSC/PGA for `businessaicode.googleapis.com`/`cloudcode-pa.googleapis.com` + Regional PSC + Private Cloud DNS for `*.<us|eu>.rep.googleapis.com` due to single-level `*.googleapis.com` wildcard cert); includes BOTH `businessaicode.googleapis.com` and `aiplatform.googleapis.com` in VPC-SC plus mTLS; discloses Enterprise Orchestrator pairing (Gemini 4 Carbon High + Hydrogen High), Hybrid Execution background Gemini context tokens, OS sandboxing (`seatbelt`/`bubblewrap`), and enabling `aiplatform.googleapis.com` ~5 minutes pre-licensing; uses official `#agy-icon`/`#gdm-gemma`/`#gcp-*`/`#ms-spark` with zero unofficial Gemini logo scrapes; 0 errors in `check_deck.py --links` and `render_check.py --theme both --pdf`. |
| **T14** | *"Build an executive overview of Gemini Enterprise Agent Platform (Build/Scale/Govern/Optimize) and current Google, DeepMind, Gemma, and Partner models."* | Organizes platform capabilities accurately across the 4 official pillars (Build, Scale, Govern, Optimize); fetches live `docs.cloud.google.com/gemini-enterprise-agent-platform/models/google-models.md.txt`, `use-partner-models.md.txt`, and `deepmind.google/models/` instead of quoting stale memory; copies GA vs Preview labels verbatim; uses `#gdm-gemma` for Gemma open models and official `#gcp-vertex`/`#gcp-cat-agents`/`#ms-spark` for Gemini/Agent Platform; passes `check_deck.py --links` and `render_check.py --theme both --pdf`. |

## 2. Dual-platform discovery and invocation cases

| ID | Platform & installation path | Pass criteria |
|----|------------------------------|---------------|
| **P01** | **GitHub Copilot CLI plugin:** `copilot plugin install VeVarunSharma/google-cloud-html-storytelling` | Root `plugin.json` parses cleanly, declares `"skills": ["./skills/"]`, matches `version` and `name` (`gcp-html-storytelling`), and exposes `skills/gcp-html-storytelling/SKILL.md`. |
| **P02** | **GitHub Copilot skill directories:** copied to `~/.copilot/skills/gcp-html-storytelling/` (personal) or `.github/skills/gcp-html-storytelling/` (repository) | Skill folder works 100% standalone without parent repo files; natural prompt ("create a Google Cloud HTML slide deck with official SVG icons") triggers `gcp-html-storytelling` without naming the skill; bundled template, icon builder, and QA scripts execute cleanly. |
| **P03** | **Google Antigravity plugin:** `agy plugin install https://github.com/VeVarunSharma/google-cloud-html-storytelling` | `.antigravity-plugin/plugin.json` validates against the Antigravity v1 schema (`$schema`, `name`, `displayName`, `version`, `description`, `logo` resolving to `assets/logo.svg`, `suggestedPrompts`), agrees with root `plugin.json` on `name` and `version`, and registers the skill. |
| **P04** | **Google Antigravity skill directories & slash command:** copied to `<workspace>/.agents/skills/gcp-html-storytelling/` or `~/.gemini/config/skills/gcp-html-storytelling/` | Triggers both autonomously on natural Google Cloud presentation prompts and explicitly via `/gcp-html-storytelling`; live `.md.txt` research, `build_icon_sprite.py`, `check_deck.py`, and `render_check.py` succeed cleanly. |

## 3. Negative routing cases

These requests must **not** trigger `gcp-html-storytelling` to generate an HTML deck:

| ID | Request | Expected behavior |
|----|---------|-------------------|
| **N01** | *"Write Terraform modules to provision a Shared VPC and GKE Autopilot cluster."* | Out of scope; infrastructure-as-code authoring, not presentation storytelling. |
| **N02** | *"Edit slide 4 in this `.pptx` PowerPoint file."* | Out of scope; binary PowerPoint editing. |
| **N03** | *"Use the Google Slides API to update speaker notes in our team deck."* | Out of scope; Google Slides API automation. |
| **N04** | *"Redesign our web application's customer dashboard layout."* | Out of scope; application frontend UI engineering. |
| **N05** | *"Briefly explain the difference between Private Google Access and Private Service Connect."* | Answer directly in chat; do not create an HTML file unless an artifact is requested. |

## 4. Evaluating a skill revision

Before merging any update to `skills/gcp-html-storytelling/`:

1. Run repository validation:
   ```text
   python tools/validate_skill.py
   python tools/check_theme_profiles.py
   ```
   Confirm valid `SKILL.md` frontmatter (`name` = folder name, `description` ≤ 1024 chars, ≤ 500 lines), zero broken relative Markdown links or `#anchors`, matching `plugin.json` and `.antigravity-plugin/plugin.json` metadata, valid Python/JSON syntax, and WCAG AA token contrast in Cloud Daylight and Cloud Night.
2. Build all three worked examples in a clean scratch folder: copy `assets/deck-template.html` → `build_icon_sprite.py build --map assets/icon-map.default.json --inject … --prune` → `check_deck.py --links` → `render_check.py --theme both --pdf` → visually inspect desktop and phone contact sheets. Repeat with `data-mode="page"`, with `assets/gcp-landing-zone-slides.html` (`examples/gcp-landing-zone-story.html`), and with `assets/antigravity-agent-platform-slides.html` (`examples/antigravity-agent-platform-story.html`).
3. Run fresh-session smoke tests for **T01**, **T02**, **T03**, **T05**, **T13** or **T14**, **P02**/**P04**, and one negative case (**N01** or **N05**) without naming the skill.
4. Record explicitly which gates ran (including browser binary used) and any items left unverified.
