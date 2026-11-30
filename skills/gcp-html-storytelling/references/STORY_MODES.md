# Story Modes

One template (`assets/deck-template.html`), three presentation modes, and five reusable
walkthrough structures. Pick the mode directly from the user's request while keeping the
Cloud Daylight/Night design system, official icon sprite, and QA gates identical across
every mode.

## Contents
1. [Choosing a mode](#1-choosing-a-mode)
2. [Slide deck (default)](#2-slide-deck-default)
3. [One-page explainer](#3-one-page-explainer)
4. [Animated workflow](#4-animated-workflow)
5. [Walkthrough variants](#5-walkthrough-variants)

## 1. Choosing a mode

| Request cue | Mode | Implementation |
|-------------|------|----------------|
| "slides", "deck", "PowerPoint style", "previous/next", "present" | **Slide deck** (default) | Template as is (`data-mode` omitted or `"deck"`) |
| "one page", "single page", "compact explainer", "scroll", "all at once" | **One-page explainer** | `<html lang="en" data-theme="light" data-mode="page">` |
| "animate the workflow", "step by step", "request lifecycle", "pipeline animation" | **Animated workflow** | `[data-player]` inside a slide or page section |
| Terraform deployment, IAM/Org Policy config, source-code tour, briefing, migration | Deck unless one-page was asked | Section 5 walkthrough structures |

An animated workflow belongs *inside* the deck or one-page explainer — never split it
into a second file. Switching between deck and page mode preserves identical content,
order, and architecture truth.

## 2. Slide deck (default)

- Fixed `1440×810` 16:9 stage scaled cleanly to any viewport, framed by a slim top bar
  (brand, current chapter, Slides menu `M`, Full screen `F`, Cloud Daylight/Night toggle)
  and bottom bar (slide counter, segmented chapter progress bar, Previous/Next buttons).
- **Navigation:** `←`/`→`, `PageUp`/`PageDown`, `Space`, `Home`/`End`, `M` (slide menu),
  `F` (full screen), and touch swipe.
- **Deep links:** every slide resolves via `#<slide-id>`; unknown hashes gracefully fall
  back to the first slide.
- **Print / PDF:** exports one slide per 16:9 landscape page with navigation chrome
  hidden and animations frozen in their clean final state.
- **Mobile (`≤ 860px`):** reflows into a readable single column, presenting one slide at
  a time without horizontal overflow.

## 3. One-page explainer

Set `data-mode="page"` on `<html>`. Every `<section class="slide">` renders as a stacked,
natural-height band inside **one continuous page scrollbar**:

- Previous/Next buttons, slide counter, and full-screen controls hide automatically; the
  Slides menu becomes a quick jump index; the chapter indicator tracks scroll position;
  reveals and connector flows activate as sections enter the viewport.
- Lead with a connected overview (cover + full architecture or journey map), then explain
  each layer in the same left-to-right or top-to-bottom sequence.
- Keep all required workflow stages and branches visible — never hide core steps behind
  collapsed tabs or dropdowns. Optional deep-dive detail may sit inside `<details>` below
  a diagram.
- Never embed fixed-height scrollable viewers (`overflow: auto`), clipped SVGs, or
  horizontal page overflow. "One page" means one seamless scrollable document, not a
  cramped diagram shrunk to fit a single screen.
- `scripts/render_check.py` auto-detects `data-mode="page"` and validates every section
  plus a full-page capture at desktop and phone widths.

## 4. Animated workflow

Use the built-in step player from template slide `#flow-player` with Apache 2.0 Material
Symbols playback controls (`#ms-play`, `#ms-pause`, `#ms-replay`):

```html
<div class="fill rv" style="--i:2">
  <div class="player" data-player data-interval="1800"
       data-done="Complete lifecycle: Cloud Armor edge check through PSC to Vertex AI and BigQuery. Press Play to step through.">
    <div class="player-bar">
      <button type="button" class="iconbtn" data-act="toggle" aria-pressed="false">
        <svg aria-hidden="true"><use href="#ms-play"/></svg><span>Play</span>
      </button>
      <button type="button" class="iconbtn" data-act="replay">
        <svg aria-hidden="true"><use href="#ms-replay"/></svg><span>Replay</span>
      </button>
      <div class="player-dots" aria-hidden="true"></div>
      <p class="player-cap" aria-live="polite"></p>
    </div>
    <div class="dia-wrap">
      <svg class="dia" viewBox="0 0 1312 420" role="img"
           aria-label="Step-by-step Google Cloud workflow from Cloud Build through Artifact Registry and human approval to Cloud Deploy on Cloud Run.">
        <g data-step="1" data-cap="1. Cloud Build compiles the container, runs unit tests, and signs provenance.">
          <!-- tile, connector, pin 1 -->
        </g>
        <g data-step="2" data-cap="2. Signed image is pushed to Artifact Registry with vulnerability scanning.">
          <!-- tile, connector, pin 2 -->
        </g>
        <g data-step="3" data-cap="3. Cloud Deploy promotes to staging, then pauses at a manual approval gate before production.">
          <!-- tile, connector, pin 3 -->
        </g>
      </svg>
    </div>
  </div>
</div>
```

**Built-in engine behavior:** the **complete static flow displays by default** (including
in PDF export and print); pressing **Play** dims non-active steps and steps forward with
synchronized captions (`aria-live="polite"`) and progress dots; **Pause** holds on the
active step (toggling `#ms-pause`); **Replay** restarts from step 1; navigating away
resets cleanly to the complete view. Under `prefers-reduced-motion`, captions and dots
still advance cleanly without kinetic animations.

### Workflow truth rules

- **Exact fidelity:** animate the verified or user-supplied workflow — never drop, invent,
  or reorder stages to simplify geometry.
- **Single step model:** `data-step` and `data-cap` drive highlights, captions, pins, and
  dots from one source of truth so labels cannot drift.
- **Explicit branches & gates:** draw parallel lanes only for genuinely parallel execution;
  label branch conditions explicitly; separate retries, dead-letter paths (e.g., Pub/Sub
  dead-letter topics), and rejections; **never animate past a human approval gate**
  (such as a Cloud Deploy production approval or Terraform plan review) as if automated.
- **Example GCP flows:**
  - *GitOps foundation delivery:* Git commit → Cloud Build (`#gcp-build`) Terraform plan → human PR approval gate → Artifact Registry (`#gcp-ar`) / Cloud Deploy (`#gcp-deploy`) rollout → Cloud Monitoring (`#gcp-monitoring`) verification.
  - *Agentic AI request lifecycle:* User → Global External ALB + Cloud Armor (`#gcp-lb`, `#gcp-armor`) → Cloud Run orchestrator (`#gcp-run`) → Private Service Connect (`#gcp-psc`) → Vertex AI Gemini inference (`#gcp-vertex`) + BigQuery grounding (`#gcp-bigquery`) inside VPC-SC (`#gcp-vpcsc`) → Cloud Logging (`#gcp-logging`).
- Mark simulated animations clearly as illustrative, not live telemetry.
- Keep platform landing-zone pipelines and workload application pipelines visually distinct
  when a solution includes both.

## 5. Walkthrough variants

| Variant | Recommended Google Cloud structure |
|---------|------------------------------------|
| **Deployment / Terraform guide** | Source repo → prerequisites (Org, Billing, Cloud Foundation Toolkit / Terraform state bucket) → `terraform plan` review & approval → `apply` → verification checks & handoff. Include exact commands only to the depth asked. |
| **IAM & Org Policy configuration guide** | Group settings by inheritance scope (`Organization` → `Folder` → `Project` → `Resource`). Separate IAM Allow/Deny policies and Org Policy constraints from Secret Manager secrets (`#gcp-secret`); show exact ownership of each value. |
| **Source-code tour** | Trace one concrete request end to end across real files, handlers, Cloud Run / GKE services, Pub/Sub topics, or Vertex AI SDK calls with exact module/symbol names and focused excerpts. |
| **Architecture / meeting briefing** | Map each stakeholder question to a dedicated slide, present the recommended Google Cloud topology, and compare trade-offs using [Google Cloud Well-Architected](GCP_WELL_ARCHITECTED.md) in customer-safe language. |
| **Migration / modernization story** | Contrast current state (on-premises or legacy cloud) vs target Google Cloud deployment archetype, then isolate changed network, identity, and data layers. Label any reconstructed UI as illustrative. |

For executive walkthroughs keep each stage to one or two sentences and link detailed
runbooks in `.src`, while keeping mandatory stop conditions and human approval gates
visible. Authoring or illustrating a workflow **never** authorizes executing it — do not
run `gcloud` mutations, `terraform apply`, or CI/CD triggers for a presentation request.
