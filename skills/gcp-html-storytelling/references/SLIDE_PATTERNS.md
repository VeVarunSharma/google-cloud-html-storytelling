# Slide Patterns and Density Budgets

Copy-ready skeletons for composing slides inside `assets/deck-template.html`. Every
pattern also appears as a working sample slide in the template (or in
`assets/gcp-landing-zone-slides.html` for landing-zone decks and
`assets/antigravity-agent-platform-slides.html` for Google Antigravity and Gemini
Enterprise Agent Platform decks), so copy from the template when you need full
surrounding markup and remove `data-sample` attributes.

## Contents
1. [Slide anatomy](#1-slide-anatomy)
2. [Choosing a pattern](#2-choosing-a-pattern)
3. [Skeletons](#3-skeletons)
4. [Component reference](#4-component-reference)
5. [Budgets and layout rules](#5-budgets-and-layout-rules)

## 1. Slide anatomy

```html
<section class="slide" id="kebab-id" data-chapter="Govern" data-title="Menu title">
  <div class="head">
    <div class="eyebrow rv" style="--i:0">Govern · topic</div>
    <h2 class="rv" style="--i:1">Takeaway sentence with the <b>key phrase</b></h2>
    <p class="lede rv" style="--i:2">One or two concise sentences framing the visual.</p>
  </div>
  <div class="fill rv" style="--i:3"><!-- one dominant visual --></div>
  <div class="callout rv" style="--i:4"><b>So what:</b> the architectural or business implication.</div>
  <div class="src"><b>Sources</b><a href="https://docs.cloud.google.com/...">Exact page title</a> · <a href="https://docs.cloud.google.com/...">Second source</a></div>
</section>
```

| Attribute / class | Rule |
|-------------------|------|
| `id` | Unique kebab-case; powers deep link `#id`. Keep IDs stable across revisions. |
| `data-chapter` | Consecutive slides sharing a value form one progress-bar segment and one menu column. |
| `data-title` | Short label for the Slides menu (`M`) and screen readers (≤ 6 words). |
| `data-nosource` | Allowed **only** on opinion, roadmap, or illustrative scenario slides with no external technical claim. |
| `.rv` + `--i` | Staggered reveal order numbered top-to-bottom (`0`–`5`). |
| `.slide.pb` | Adds bottom clearance when `.src` wraps onto two lines. |
| `.slide.brief` | Raises body text to `17px` for Q&A briefing slides with slightly denser prose. |
| `.src` | Mandatory on content slides: `SOURCES` label + 1–3 live official links separated by ` · `. |

The template engine automatically injects slide counters, ARIA roles, chapter segments,
keyboard shortcuts, and hash routing. Never hard-code slide numbers on slides.

## 2. Choosing a pattern

### Core 13 template patterns (`assets/deck-template.html`)

| Story job | Pattern | Template sample ID |
|-----------|---------|--------------------|
| Open the deck with topic-specific art | Title + original visual | `#welcome` |
| Show the entire story at a glance | Journey track | `#big-picture` |
| Introduce a multi-slide chapter | Chapter opener + signal mesh | `#ch-foundations` |
| Summarize 3–6 platform capabilities | Icon cards grid | `#capabilities` |
| Walk through a linear request path | Arrow-row steps | `#request-path` |
| Animate an end-to-end lifecycle step by step | Interactive workflow player | `#flow-player` (see [Story modes](STORY_MODES.md#4-animated-workflow)) |
| Compare compute or architecture options | Comparison table with icon headers | `#runtime-choice` |
| Show exact GCP placement, VPC, PSC, and VPC-SC | Resource-level architecture | `#reference-architecture` (see [Architecture diagrams](ARCHITECTURE_DIAGRAMS.md)) |
| Prove a posture claim with verifiable metrics | KPI strip + evidence split | `#posture` |
| Guide an engineering or runtime choice | SVG decision tree | `#decision-guide` |
| Contrast pain points vs target state | Customer quote + before/after | `#customer-voice` |
| Recommend a phased delivery plan | Phased track + decision asks | `#next-steps` |
| Close with dated, grouped documentation | References slide | `#references` |

### Enterprise Landing Zone starter patterns (`assets/gcp-landing-zone-slides.html`)

When starting a Cloud Foundation, Landing Zone, or Well-Architected review deck, reuse
these seven starter slides between `SLIDES:START` and `SLIDES:END`:

| Story job | Starter slide ID | Visual focus |
|-----------|------------------|--------------|
| Open a Landing Zone briefing | `#lz-cover` | Title + Layer Stack visual (Org → Shared VPC → Workloads) |
| Explain Organization, Folders, and Projects | `#lz-hierarchy` | Resource Manager hierarchy diagram + Org Policy / IAM inheritance |
| Show Shared VPC, hybrid links, and VPC-SC | `#lz-architecture` | Resource-level Shared VPC Host/Service Project topology |
| Compare Zonal, Regional, Multi-regional, Global, Hybrid, Multicloud | `#lz-archetypes` | Deployment Archetypes trade-off matrix |
| Map design choices to the 6 Well-Architected pillars | `#lz-waf` | Six-pillar trade-off cards (incl. Sustainability) |
| Show Terraform / Cloud Build / Cloud Deploy foundation delivery | `#lz-gitops` | Phased IaC & GitOps pipeline with explicit approval gate |
| Close with verified Landing Zone & WAF references | `#references` | Grouped official `docs.cloud.google.com` links + verification stamp |

### Google Antigravity and Gemini Enterprise Agent Platform starter patterns (`assets/antigravity-agent-platform-slides.html`)

When building a Google Antigravity Enterprise or Gemini Enterprise Agent Platform
briefing, reuse these seven starter slides between `SLIDES:START` and `SLIDES:END`
(≤ 8 slides skips chapter openers; see [Google AI and Antigravity](GOOGLE_AI_AND_ANTIGRAVITY.md)):

| Story job | Starter slide ID | Visual focus |
|-----------|------------------|--------------|
| Open an Antigravity & Agent Platform briefing | `#agy-cover` | Title + topic-specific visual (`#agy-icon`, `#gcp-vertex`, `#ms-spark`) |
| Explain enterprise surfaces, licensing, and SSO / BYOID WIF / ADC auth | `#agy-surfaces-auth` | Supported surfaces (App, CLI `agy`, IDE extensions — excluding standalone Antigravity IDE) + auth/caveat cards |
| Show Dual-PSC networking, VPC-SC, mTLS, and Agent Platform 4 pillars | `#agy-architecture` | Resource-level Dual-PSC (Global PSC/PGA + Regional PSC + Private DNS) and VPC-SC (`businessaicode` + `aiplatform`) diagram |
| Present live-verified Google, DeepMind, Gemma, and Partner MaaS models | `#agy-models` | Live model catalog matrix (`Gemini 4`, `3.8 Flash`/multimodal, `#gdm-gemma`, Partner MaaS, Enterprise Orchestrator) |
| Clarify hybrid execution, Model Armor/Registry, and OS sandboxing | `#agy-hybrid-governance` | Hybrid execution token transparency, Agent Registry/Gateway governance, and `seatbelt`/`bubblewrap` + `allow`/`ask`/`deny` controls |
| Sequence rollout and pre-licensing prerequisites | `#agy-rollout` | Phased track (`aiplatform.googleapis.com` enabled ~5 min pre-license, per-region AI developer tools, Dual-PSC + VPC-SC, pilot to scale) |
| Close with live-verified GCP, Antigravity, and DeepMind references | `#references` | Grouped official links (`docs.cloud.google.com`, `antigravity.google/docs`, `deepmind.google/models/`) + verification stamp |

## 3. Skeletons

### Title
```html
<section class="slide title" id="welcome" data-chapter="Opening" data-title="Deck title">
  <div class="title-grid">
    <div class="title-copy">
      <div class="eyebrow rv" style="--i:0">Briefing · Google Cloud · Topic</div>
      <h1 class="rv" style="--i:1">First words <b>key phrase</b> last words</h1>
      <p class="lede rv" style="--i:2">Who this briefing is for and what decision it unlocks.</p>
      <div class="title-meta rv" style="--i:3">
        <div><b>Audience</b><span>Prepared for</span></div>
        <div><b>Month YYYY</b><span>Sources verified</span></div>
      </div>
    </div>
    <div class="title-art" aria-hidden="true"><!-- original SVG from DESIGN_SYSTEM.md § 7 --></div>
  </div>
</section>
```

### Journey track
```html
<div class="fill rv" style="--i:3">
  <div class="track lg" style="--cols:5">
    <div class="card stop">
      <span class="pin">1</span>
      <svg class="ic" aria-hidden="true"><use href="#gcp-org"/></svg>
      <span class="when">Foundation</span>
      <h4>Landing zone</h4>
      <p>Org hierarchy, IAM, and Shared VPC host project set the guardrails.</p>
    </div>
    <!-- 3–5 stops -->
  </div>
</div>
```

### Chapter opener
```html
<section class="slide chapter" id="ch-foundations" data-chapter="Foundations" data-title="Chapter 1 · Foundations">
  <div class="big" aria-hidden="true">01</div>
  <div class="eyebrow rv" style="--i:0">Chapter 01</div>
  <h2 class="rv" style="--i:1">Chapter promise with <b>the outcome</b></h2>
  <p class="lede rv" style="--i:2">One crisp sentence previewing the chapter.</p>
  <div class="agenda rv" style="--i:3">
    <span class="chip gcp"><svg aria-hidden="true"><use href="#gcp-vpc"/></svg>Shared VPC</span>
    <span class="chip gcp"><svg aria-hidden="true"><use href="#gcp-vpcsc"/></svg>VPC-SC</span>
  </div>
  <svg class="chapter-art dia rv" style="--i:4" viewBox="0 0 440 300" aria-hidden="true"><!-- signal mesh --></svg>
</section>
```

### Icon cards grid
```html
<div class="fill rv" style="--i:3">
  <div class="grid g3">
    <div class="card">
      <div class="ichead">
        <svg aria-hidden="true"><use href="#gcp-vertex"/></svg>
        <h4>Vertex AI</h4>
        <span class="tag ga">GA</span>
      </div>
      <p>Managed model endpoints, grounding, and evaluation inside a single project boundary.</p>
    </div>
    <!-- 3–6 cards -->
  </div>
</div>
```

### Arrow-row steps
```html
<div class="fill rv" style="--i:3">
  <div class="grid arrowrow" style="grid-template-columns:repeat(5,minmax(0,1fr))">
    <div class="step">
      <div class="n">1</div>
      <svg class="ic" aria-hidden="true"><use href="#gcp-armor"/></svg>
      <h4>Filter edge</h4>
      <p>Global External ALB and Cloud Armor block abusive requests at the edge.</p>
    </div>
    <!-- 3–6 steps -->
  </div>
</div>
```

### Comparison table
```html
<div class="fill rv" style="--i:3">
  <table class="t roomy">
    <thead>
      <tr>
        <th style="width:19%">Criterion</th>
        <th><svg aria-hidden="true"><use href="#gcp-run"/></svg>Cloud Run</th>
        <th><svg aria-hidden="true"><use href="#gcp-gke"/></svg>GKE Autopilot</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td>Scale to zero</td>
        <td data-label="Cloud Run" class="yes">Built-in per revision</td>
        <td data-label="GKE Autopilot">Node pool autoscaling</td>
      </tr>
    </tbody>
  </table>
</div>
```
Always include `data-label` on every value `<td>` so mobile viewports (`390px`) transform
tables into clean labeled stacked rows.

### KPI strip + evidence split
```html
<div class="split rv" style="--i:3">
  <div class="stack">
    <div class="grid g3">
      <div class="card">
        <div class="kpi">0<small>public IPs</small></div>
        <p style="margin-top:10px">Workload nodes reach APIs via Private Service Connect.</p>
      </div>
    </div>
    <ul class="ticks"><li>Every figure is derived from the architecture or cited live.</li></ul>
  </div>
  <div class="stack">
    <div class="card tint">…</div>
    <div class="callout warn"><b>Watch-out:</b> Preview features carry no production SLA.</div>
  </div>
</div>
```

### Decision tree
Reuse `#decision-guide` SVG primitives: `rect.box.q` for decision diamonds/questions,
`rect.box.hl` for recommended Google Cloud services, `path.ln` with a slide-prefixed
marker ID, and `text.lbl` for `Yes` / `No` branches. Keep the tree flush left inside a
tight `viewBox` with zero empty margins.

### Customer quote + before/after
```html
<div class="split narrow rv" style="--i:2">
  <div class="stack" style="gap:28px">
    <p class="quote">We need private Gemini inference without punching holes in our Shared VPC.</p>
    <div class="persona">
      <div class="av"><svg aria-hidden="true"><use href="#ms-person"/></svg></div>
      <div><b>Platform security lead</b><span>Illustrative persona</span></div>
    </div>
  </div>
  <div class="vs">
    <div class="card"><h4>Today</h4><ul class="ticks x"><li>Exported JSON keys and public endpoints.</li></ul></div>
    <div class="mid">VS</div>
    <div class="card tint"><h4>Target</h4><ul class="ticks"><li>Workload Identity Federation and PSC inside VPC-SC.</li></ul></div>
  </div>
</div>
```

### Wide diagram with cards below
```html
<div class="fill rv" style="--i:2">
  <svg class="dia w" viewBox="0 0 1260 300" role="img" aria-label="…">…</svg>
  <div class="grid g3"><!-- 3 concise takeaway cards --></div>
</div>
```
`svg.dia.w` takes full width at its natural aspect ratio so the diagram and cards center
together inside `.fill` with zero empty horizontal bands.

### References slide
```html
<section class="slide" id="references" data-chapter="Next steps" data-title="References">
  <div class="head">
    <div class="eyebrow rv" style="--i:0">References</div>
    <h2 class="rv" style="--i:1">Every claim, <b>verified against official docs</b></h2>
    <div class="rv" style="--i:2;margin-top:16px">
      <span class="stamp"><svg aria-hidden="true"><use href="#ms-check"/></svg>Verified against official Google Cloud documentation · 29 November 2026</span>
    </div>
  </div>
  <div class="fill rv" style="--i:3">
    <div class="refs"> <!-- add style="--cols:3" for 5–6 groups -->
      <div class="group">
        <h4><svg aria-hidden="true"><use href="#gcp-vpc"/></svg>Networking &amp; Security</h4>
        <ul>
          <li><a href="https://docs.cloud.google.com/vpc/docs/shared-vpc">Shared VPC overview</a> <span>Google Cloud Docs</span></li>
        </ul>
      </div>
    </div>
  </div>
</section>
```
Create one `.group` per chapter (2–6 groups, ≤ 5 links each) using that chapter's hero
icon. Keep status conflict notes on the claiming slide, not here. Never nest `<section>`
inside a slide.

## 4. Component reference

| Class / selector | Purpose |
|------------------|---------|
| `.card` `.tint` `.solid` | Content panels; use `.solid` at most once per slide |
| `.ichead` | 34px icon + card heading row; optional `.tag` floats right |
| `.ic` | Standalone 40px icon (positioned top-right inside `.step` and `.track .stop`) |
| `.tag` `.ga` `.pv` `.no` `.ai` | Official stage/role chips: `GA`, `Preview`, `Deprecated`, `AI` |
| `ul.ticks` `.sm` `.x` | Cloud Blue square bullets; `.x` = red markers for risks or "today" pain points |
| `.callout` `.warn` `.ok` | Takeaway box with diamond marker (`.warn` for caveats/Preview, `.ok` for verified posture) |
| `.kpi` + `small` | Large tabular numeral with uppercase unit label |
| `table.t` `.roomy` `.yes` | Comparison tables; `.yes` highlights a favorable cell |
| `.step` `.arrowrow` | Numbered sequence steps with chevrons between columns |
| `.track` `.lg` `.stop` `.pin` `.when` | Phased roadmap or story overview with travelling highlight |
| `.chip` `.gcp` / `.iconrow` | Compact icon pills for chapter agendas and tags |
| `.quote` `.persona` `.vs` | Serif customer quote, illustrative persona badge, and before/after split |
| `.legend` (`--cols`) | Numbered explanation row paired with diagram pins |
| `.refs` (`--cols`) `.group` `.stamp` | References grid and dated verification badge |
| `svg.dia` / `svg.dia.w` / `.dia-wrap` | Diagram canvas: `.dia-wrap` fills leftover height; `.w` keeps natural height at full width |
| `text.mono` (inside SVG) | Monospace CIDRs, subnet names, project IDs, and flags in diagrams |
| `.player` `[data-player]` `[data-step]` | Interactive step-by-step workflow player (see [Story modes](STORY_MODES.md#4-animated-workflow)) |
| `.grid` `.g2`…`.g6`, `.split` (`.wide`/`.even`/`.narrow`), `.stack`, `.fill` | Responsive layout helpers |
| `.label` `.mono` `.muted` `.small` `.xs` `.tnum` | Typography and tabular-number utilities |

## 5. Budgets and layout rules

- **One message per slide:** state the takeaway in `h2`. If the headline requires "and", split into two slides.
- **Word budgets:** content slides ≤ **~140 visible words** (excluding `.src`); `.slide.brief` slides ≤ **~210 words**; `#references` is exempt.
- **Component limits:** card heading ≤ 5 words; card body ≤ 18 words; arrow-row steps `3–6`; track stops `3–5`; comparison tables ≤ `6 rows × 4 columns`.
- **Vertical balance (`.fill`):** always wrap the dominant visual block in `.fill` so no empty horizontal band exceeds 25% of slide height (`render_check.py` flags `bands`). Fix empty space by enlarging or recropping the visual — never by padding prose.
- **No inner scrollbars:** never place `overflow: auto` panels inside a 16:9 slide; split overflowing slides instead.
- **Legibility floor:** never set inline font sizes below `11px`; keep SVG diagram labels ≥ `11.5px`.
- **Responsive tables:** every data `<td>` in `table.t` must include a matching `data-label`.
- **Inline styles:** restrict `style=""` attributes to `--i`, `--cols`, grid track counts, and tiny spacing tweaks — never colors or fonts.
- **Stable IDs:** preserve existing `id` values across revisions so deep links never break.
