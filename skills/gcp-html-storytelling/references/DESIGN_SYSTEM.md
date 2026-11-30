# Design System — "Cloud Daylight" and "Cloud Night"

The visual contract for Google Cloud presentations, implemented in
`assets/deck-template.html`. This guide explains the intent behind the tokens,
typography, motion, and signature motifs so every slide stays on-system when you
compose new ones. **Consume CSS tokens; never hard-code colors or font families
inside a slide.**

## Contents
1. [Principles](#1-principles)
2. [Color](#2-color)
3. [Typography](#3-typography)
4. [Space, shape, and depth](#4-space-shape-and-depth)
5. [Motion](#5-motion)
6. [Signature motifs](#6-signature-motifs)
7. [Original visual recipes](#7-original-visual-recipes)
8. [Anti-generic rules](#8-anti-generic-rules)
9. [Dark theme and accessibility](#9-dark-theme-and-accessibility)

## 1. Principles

| Principle | What it means on a slide |
|-----------|--------------------------|
| Light, Cloud-native | Crisp neutral paper (`#f8f9fa`), pure white slide canvas (`#ffffff`), Google Cloud blue as the single dominant hue. |
| Evidence-first | Every claim is concrete, concise, and backed by a live official Google Cloud documentation link in the footer. |
| Visual-first | One dominant visual per slide (architecture diagram, journey track, comparison table, KPI panel). Prose supports it. |
| Custom, not template | Signature motifs plus an original, topic-specific title visual adapted to the story. |
| Quiet motion | Motion clarifies direction, sequence, or flow; it never decorates. |
| One file, offline | Zero CDNs, zero web-font fetches, zero remote images, zero runtime network calls. |

## 2. Color

Calm Google Cloud neutrals carry ~70% of every slide, Google Blue tints carry ~20%,
and primary Google Blue plus restrained semantic accents carry ~10%. The four-color
Google Cloud spectrum appears **only** in the 4px top edge rule — never splashed
across card borders, headings, or bullet lists.

### Cloud Daylight (`data-theme="light"`, default)

| Token | Value | Role |
|-------|-------|------|
| `--paper` | `#f8f9fa` | Page backdrop behind the 16:9 slide card |
| `--surface` / `--surface-2` | `#ffffff` / `#f1f3f4` | Slide card and elevated cards / soft tinted panels |
| `--ink` / `--ink-2` / `--ink-3` | `#202124` / `#444746` / `#5f6368` | Text: primary, secondary, captions (all ≥ 4.5:1 on `#ffffff`) |
| `--line` / `--line-2` | `#dadce0` / `#bdc1c6` | Subtle hairlines / stronger structural outlines |
| `--gcp-50` … `--gcp-800` | `#e8f0fe` … `#174ea6` | Google Blue tonal ramp (`#e8f0fe`, `#d2e3fc`, `#aecbfa`, `#4285f4`, `#1a73e8`, `#1967d2`, `#185abc`, `#174ea6`) |
| `--gcp` | `#1a73e8` | Primary interactive blue: emphasis, active state, connectors, pins |
| `--gcp-bright` | `#4285f4` | Cloud Blue brand accent for spectrum rule and ambient washes (avoid small text on white) |
| `--gcp-deep` | `#174ea6` | High-contrast labels and emphasis text on blue tints |
| `--gcp-ink` | `color-mix(in srgb, var(--gcp-deep) 78%, var(--ink))` | Bold phrases inside headlines (`<b>`) |
| `--gcp-soft` / `--gcp-softer` / `--gcp-line` / `--gcp-mid` | derived via `color-mix()` | Highlight fill, pale tint fill, tinted border, connector stroke |
| `--ok` / `--ok-deep` | `#188038` / `#0d652d` | General Availability (GA), verified stamps, healthy status (`#34a853` in top spectrum rule) |
| `--warn` / `--warn-text` / `--warn-mark` | `#b06000` / `#8a4b00` / `#fbbc04` | Preview label text (≥ 4.5:1 on tints/white) / amber marks for warnings, internet egress, spectrum yellow |
| `--bad` / `--bad-mark` | `#c5221f` / `#ea4335` | Deprecated or risk text (≥ 4.5:1 on white) / risk connectors, spectrum red |
| `--indigo` / `--teal` | `#6750a4` / `#007b83` | Optional single secondary accent for AI orchestration (`.tag.ai`, `.flow.ai`) or data movement (`.flow.teal`) |

### Cloud Night (`data-theme="dark"` / `?theme=dark`)

Derived surface and tint roles compute automatically via `color-mix()`, so Cloud Night
only swaps base tokens:

| Token | Cloud Night value | Role |
|-------|-------------------|------|
| `--paper` | `#131314` | Deep neutral canvas backdrop |
| `--surface` / `--surface-2` | `#1e1f20` / `#282a2c` | Dark slide card / elevated containers |
| `--ink` / `--ink-2` / `--ink-3` | `#e3e3e3` / `#c4c7c5` / `#9aa0a6` | Primary, secondary, and caption text (≥ 4.5:1 on `#1e1f20`) |
| `--line` / `--line-2` | `#3c4043` / `#5f6368` | Hairlines and diagram outlines |
| `--gcp` / `--gcp-deep` / `--on-gcp` | `#8ab4f8` / `#aecbfa` / `#131314` | Luminous Cloud Blue readable on dark surfaces and dark ink on filled pills/buttons |
| `--ok` / `--warn` / `--bad` | `#81c995` / `#fdd663` / `#f28b82` | Accessible dark-mode status text and markers |
| `--indigo` / `--teal` | `#d0bcff` / `#78d9ec` | Accessible dark-mode optional secondary accents |

### Rules and compatibility aliases

- Use at most **one** optional secondary accent (`--indigo` *or* `--teal`) on a slide besides Google Blue.
- Reserve `--warn` / `--warn-mark` strictly for **Preview** tags, caveats, and internet egress paths.
- Reserve `--bad` / `--bad-mark` strictly for **Deprecated** tags, risks, and "before" pain points.
- Official Google Cloud product icons keep their exact official colors. Material Symbols (`ms-*`) inherit `currentColor`.
- **Legacy `--cp-*` compatibility aliases:** `assets/deck-template.html` aliases legacy `--cp-*` CSS custom properties (`--cp-bg`, `--cp-surface`, `--cp-ink`, `--cp-accent`, `--cp-line`, etc.) to the Cloud Daylight and Cloud Night tokens so copied or migrated slide blocks stay on-system without manual search-and-replace.

## 3. Typography

Distinct, clean, and **100% offline**: the font stack prefers Google Sans and Roboto
when installed locally (ChromeOS, Android, macOS/Windows with Google fonts installed)
and falls back cleanly to crisp OS-native variable fonts. **Never add `<link>` or
`@import` tags pointing to `fonts.googleapis.com` or any CDN.**

| Role token | Stack (first locally available wins) | Used for |
|------------|--------------------------------------|----------|
| `--font-display` | `'Google Sans Flex', 'Google Sans', 'Segoe UI Variable Display', 'SF Pro Display', system-ui, -apple-system, sans-serif` | Headlines, KPI numerals |
| `--font-text` | `'Google Sans Text', 'Google Sans', 'Roboto', 'Segoe UI Variable Text', 'SF Pro Text', system-ui, -apple-system, sans-serif` | Body copy, cards, table cells, diagram text |
| `--font-label` | `'Google Sans Flex', 'Roboto Condensed', 'DIN Alternate', 'Avenir Next Condensed', system-ui, sans-serif` (with OS condensed fallback in template CSS) | Eyebrows, tags, table headers, pins, chapter numerals, counters |
| `--font-mono` | `'Google Sans Code', 'Roboto Mono', 'Cascadia Mono', 'SF Mono', Consolas, monospace` | Resource names, CIDRs, gcloud CLI, Terraform identifiers, SKUs |
| `--font-serif` | `'Newsreader', 'Georgia', 'Charter', serif` | Customer-voice quotes only |

The signature pairing: **light-weight display headlines with semibold Cloud-ink
emphasis (`<b>`)**, **tracked uppercase eyebrows and diagram headers**, **crisp
monospace identifiers**, and **serif italics for customer quotes**.

### Type scale (1440×810 stage pixels)

| Element | Size / weight / tracking |
|---------|--------------------------|
| Title `h1` | 64–66px / 300 / `-0.035em`; emphasis `<b>` 600 `--gcp` on its own line |
| Chapter `h2` | 68px / 300 / `-0.03em`; outline numeral 240px `--font-label` |
| Slide `h2` (`.compact`) | 40px (34px) / 300 / `-0.022em`; `<b>` 600 `--gcp-ink` |
| Lede | 19–22px / 1.5 / `--ink-2` |
| Card `h3` / `h4` | 20px / 16.5px, weight 600 |
| Body | 15–15.5px / 1.5 (`.slide.brief` uses 17px) |
| Labels & eyebrows | 12–14px uppercase `--font-label`, tracking `0.10–0.14em` |
| Diagram text | 13px (titles 12.5px 600), sublabels 11.5px — **never below 11px** |
| KPI | 56px / 300 / tabular figures (`font-variant-numeric: tabular-nums`), unit in label font |

Headlines use `text-wrap: balance`; paragraphs use `text-wrap: pretty`.

**Optional OFL font embedding:** only when the user explicitly requests pixel-identical
typography across locked-down Linux/Windows/macOS machines, embed a subsetted WOFF2 of
an open-licensed family (such as OFL-licensed `Roboto`, `Roboto Mono`, or `Newsreader`)
via inline base64 `@font-face` and keep total embedded font weight under ~300 KB. Never
embed proprietary fonts without license clearance and never link an external CDN.

## 4. Space, shape, and depth

- **4px base rhythm**; standard slide padding `48px 64px 46px` (add `.pb` when a source footer wraps onto two lines).
- **Radii:** `--r` `10px` (buttons, tags, tables, tiles), `--r-card` `16px` (cards, diagram zones), `--r-slide` `22px` (slide frame).
- **Two shadows only:** `--shadow-card` (soft neutral elevation) and `--shadow-slide` (stage card elevation).
- **Surface hierarchy:** default `.card` carries a 1px `--line` border plus `--shadow-card`; `.card.tint` drops the shadow in favor of `--surface-2` / `--gcp-softer`; `.card.solid` uses filled `--gcp` and appears at most once per slide.
- **Layout grids:** `.g2` through `.g6`, `.split` (`.wide`, `.even`, `.narrow`), `.stack`, and `.fill` (vertically centers the dominant visual in remaining slide height).

## 5. Motion

| Motion | Spec | Purpose |
|--------|------|---------|
| Slide change | Opacity + 28px `translateX`, 450–550ms, `cubic-bezier(.2,.7,.2,1)` | Direction of travel |
| Reveal `.rv` | 14px rise + fade, 600ms, stagger `--i` × 90ms (max ~6 steps) | Reading order |
| Diagram build `.g-rv` | Fade in, stagger × 110ms | Reveal architecture zone by zone |
| Flows `.flow` | Animated `stroke-dashoffset` loop, 1.4s linear | Show request or data direction |
| Track signal | Subtle luminous pulse gliding along `.track`, 4.2s | Show progression across phases |
| Pulse ring `.pulse` | Scale `1 → 1.16`, 2.6s | One focal node per slide, maximum |
| Orbit | 90s / 120s rotation with counter-rotating icons | Title artwork only |

Animations run only on the active slide, pause off-slide, and collapse to a complete
static final state under `prefers-reduced-motion`. **Never use:** bounce, spring physics,
parallax, typewriter effects, counting-up numerals, auto-advancing slides, autoplay media,
or animations on layout properties (`width`, `height`, `margin`, `padding`); animate only
`transform`, `opacity`, and SVG stroke dash offset.

## 6. Signature motifs

These nine motifs establish a coherent, unmistakable visual identity across every deck:

1. **4-color Cloud Spectrum rule** — a crisp 4px bar across the top edge of every slide segmented in `#4285f4` (Blue), `#ea4335` (Red), `#fbbc04` (Yellow), and `#34a853` (Green). Keep all four colors confined to this signature hairline so slides never look busy.
2. **Blueprint registration mark** — a subtle architectural corner reticle at the top-right of each slide card.
3. **Eyebrow with leading rule** — tracked uppercase label in `--gcp-deep`, preceded by a 28px Cloud Blue rule; format `Chapter · topic`.
4. **Light/semibold headline** — light display weight with the single takeaway phrase highlighted in semibold `--gcp-ink`.
5. **Outline chapter numerals** — oversized stroked numerals (`01`, `02`, …) anchoring chapter openers.
6. **Diamond callout marker** — hairline tinted takeaway panel marked by a small rotated square (never a thick vertical side stripe).
7. **Numbered pins on flows** — Cloud Blue discs on orthogonal diagram connectors paired with a matching numbered `.legend` row.
8. **Source footer** — `SOURCES` label plus live official `docs.cloud.google.com` links on every content slide, with the auto-generated slide counter at right.
9. **Chapter progress bar** — bottom bar segmented by `data-chapter` with slide menu (`M`) and keyboard/touch controls.

## 7. Original visual recipes

Every deck needs an original cover visual built from CSS/SVG primitives and official
Google Cloud or Material Symbols icons, tailored to the topic (never clip art or stock
illustrations). The five recipes below are **starting geometry, not fixed templates**:
choose the metaphor that fits the story, then make it genuinely specific by adapting what
the center, nodes, rings, and caption represent, changing node counts, and adding one
topic-specific detail. Swapping icons alone is not enough.

| Story shape | Recipe |
|-------------|--------|
| Platform capabilities orbiting one hero service | Orbit (template `#welcome`) |
| Many callers governed through one control point (Apigee, Load Balancer + Armor, IAM) | Gate |
| Foundation layers building upward (Landing Zone → Shared VPC → Workloads) | Layer stack |
| Multiple inputs converging on one outcome (chapter openers) | Signal mesh (template `#ch-foundations`) |
| Phased journey, migration, or rollout | Journey track (template `#big-picture`) |

Prefix every `<defs>` ID inside title artwork with a recipe prefix (`ttl-`, `gt-`,
`ls-`, `sm-`) so IDs never collide across slides.

### Orbit

Core hexagon = the hero platform service (for example `#gcp-vertex` or `#gcp-gke`);
inner orbit (radius `170` around `360,405`) = primary capabilities covered by the deck;
outer orbit (radius `285`) = governance, networking, and observability services; caption
= 4–5 crisp nouns in tracked uppercase. Customize by varying node count (3–6 per ring),
dropping the outer ring for focused single-service stories, or adding directional arcs.

### Gate

Use when multiple callers or agents traverse a single policy, security, or API control
point (tested in the `720×810` `.title-art` panel):

```html
<svg viewBox="0 0 720 810" class="dia" aria-hidden="true">
  <defs>
    <pattern id="gt-grid" width="36" height="36" patternUnits="userSpaceOnUse">
      <path d="M36 0H0V36" fill="none" style="stroke:var(--gcp);stroke-opacity:.09"/>
    </pattern>
  </defs>
  <rect width="720" height="810" fill="url(#gt-grid)"/>
  <circle cx="360" cy="405" r="150" class="ring pulse"/>
  <g class="g-rv" style="--i:0">
    <circle cx="130" cy="255" r="36" class="box gcp"/><use href="#ms-groups" x="110" y="235" width="40" height="40" class="ico"/>
    <circle cx="130" cy="405" r="36" class="box gcp"/><use href="#gcp-run" x="110" y="385" width="40" height="40"/>
    <circle cx="130" cy="555" r="36" class="box gcp"/><use href="#gcp-gke" x="110" y="535" width="40" height="40"/>
    <text x="130" y="640" class="t2 c">CALLERS</text>
  </g>
  <path class="flow" d="M168 255C240 255 252 362 304 382"/>
  <path class="flow" d="M168 405H304"/>
  <path class="flow" d="M168 555C240 555 252 448 304 428"/>
  <g class="g-rv" style="--i:1">
    <rect x="308" y="285" width="104" height="240" rx="22" class="box hl"/>
    <use href="#gcp-apigee" x="332" y="318" width="56" height="56"/>
    <use href="#ms-key" x="322" y="410" width="22" height="22" class="ico"/>
    <use href="#ms-speed" x="349" y="410" width="22" height="22" class="ico"/>
    <use href="#ms-visibility" x="376" y="410" width="22" height="22" class="ico"/>
    <text x="360" y="482" class="t2 c">POLICY GATE</text>
  </g>
  <path class="flow" d="M416 382C468 362 480 255 552 255"/>
  <path class="flow" d="M416 405H552"/>
  <path class="flow" d="M416 428C468 448 480 555 552 555"/>
  <g class="g-rv" style="--i:2">
    <circle cx="590" cy="255" r="36" class="box"/><use href="#gcp-cat-agents" x="570" y="235" width="40" height="40"/>
    <circle cx="590" cy="405" r="36" class="box"/><use href="#gcp-vertex" x="570" y="385" width="40" height="40"/>
    <circle cx="590" cy="555" r="36" class="box"/><use href="#gcp-bigquery" x="570" y="535" width="40" height="40"/>
    <text x="590" y="640" class="t2 c">AI &amp; DATA</text>
  </g>
  <text x="360" y="740" class="t2 c">MANY CALLERS · ONE GOVERNED EDGE · PRIVATE BACKENDS</text>
</svg>
```

Adapt the three enforcement glyphs (`#ms-key`, `#ms-speed`, `#ms-visibility`, `#ms-shield`)
and the gate product (`#gcp-apigee`, `#gcp-armor`, `#gcp-lb`, `#gcp-iam`) to match the
actual architecture.

### Layer stack

Use for landing zones, platform foundations, or defense-in-depth stacks (three stacked
isometric plates, bottom to top, in `720×810`):

```html
<svg class="dia" viewBox="0 0 720 810" aria-hidden="true">
  <defs>
    <pattern id="ls-grid" width="36" height="36" patternUnits="userSpaceOnUse">
      <path d="M36 0H0V36" fill="none" style="stroke:var(--gcp);stroke-opacity:.07"/>
    </pattern>
  </defs>
  <rect width="720" height="810" fill="url(#ls-grid)"/>
  <g class="g-rv" style="--i:0">
    <path d="M120 540H520L600 620H200Z" class="box zone2"/>
    <use href="#gcp-org" x="226" y="556" width="44" height="44"/>
    <text x="284" y="586" class="t2">ORG · FOLDERS · IAM</text>
  </g>
  <g class="g-rv" style="--i:1">
    <path d="M120 380H520L600 460H200Z" class="box gcp"/>
    <use href="#gcp-vpc" x="226" y="396" width="44" height="44"/>
    <text x="284" y="426" class="t2">SHARED VPC · PSC · VPC-SC</text>
  </g>
  <g class="g-rv" style="--i:2">
    <path d="M120 220H520L600 300H200Z" class="box hl"/>
    <use href="#gcp-vertex" x="226" y="236" width="44" height="44"/>
    <text x="284" y="266" class="t2">WORKLOADS &amp; AGENTS</text>
  </g>
  <path d="M360 300V380M360 460V540" class="flow"/>
  <text x="360" y="720" class="t2 c">FOUNDATION · NETWORK PERIMETER · WORKLOADS</text>
</svg>
```

### Signal mesh

Three source nodes feeding curved animated connectors into a single hexagon hub on
chapter openers (`viewBox="0 0 440 300"`). Match the three source nodes to the chapter's
actual services (for example `#gcp-iam`, `#gcp-vpc`, `#gcp-scc`) and the hub to the
chapter outcome.

### Journey track

Use `.track.lg` with numbered `.pin` stops (`3–5` stops), official icons, and the gentle
travelling signal line (template `#big-picture`).

For specialized topics, compose a fresh geometry from the same primitives — a CI/CD
assembly line (`#gcp-build` → `#gcp-ar` → `#gcp-deploy`), a streaming funnel
(`#gcp-pubsub` → `#gcp-dataflow` → `#gcp-bigquery`), or concentric security rings
(`#gcp-armor` → `#gcp-vpcsc` → `#gcp-kms`). Render the cover slide with
`render_check.py --slides <title-id>` and inspect it before building the remaining slides.

## 8. Anti-generic rules

| Avoid | Do instead |
|-------|-----------|
| Thick colored left border ("side tab") on cards | 1px `--line` hairline + diamond callout marker, or `.card.tint` |
| Rainbow four-color borders or badges on every card | Keep the four Google hues strictly inside the 4px top Cloud Spectrum rule |
| Full-page decorative grid backgrounds | Clean `#f8f9fa` paper with soft blue wash; grids belong only inside blueprint/diagram canvases |
| Emoji, Unicode dingbats (`✓`, `★`, `⚠`), clip art, or bundled Google "G" logos | Official Google Cloud icons (`gcp-*`, `gcp-cat-*`) and Apache 2.0 Material Symbols (`ms-*`) |
| Gradient text, neon glows, heavy glassmorphism | Solid `--ink` / `--gcp-ink` text; subtle glow behind title art at most |
| Identical 3-card grids on consecutive slides | Alternate dominant visuals: diagram, track, comparison table, KPI split, decision tree |
| Centered walls of text | Left-aligned reading edge; center only short diagram labels |
| Hype words (`revolutionary`, `seamless`, `unlock`, `empower`, `game-changing`, `synergy`) | Named Google Cloud services, concrete verbs, numbers with units |
| Web-font CDN links (`fonts.googleapis.com`, `cdnjs`) | Offline `--font-*` stack (or bounded local OFL WOFF2 only when explicitly requested) |
| Animating `width`, `height`, `margin`, or `padding` | Animate `transform`, `opacity`, and `stroke-dashoffset` only |

## 9. Dark theme and accessibility

- **Cloud Daylight** (`data-theme="light"`) is the default. The top-bar toggle (and `?theme=dark`) switches smoothly to **Cloud Night**, storing the viewer's preference per deck file.
- **WCAG AA contrast:** body text ≥ 4.5:1, large display text and UI components ≥ 3:1 in both Cloud Daylight and Cloud Night. Never use text lighter than `--ink-3`, and never put `--gcp-bright` (`#4285f4`) or `--warn-mark` (`#fbbc04`) on white for body text.
- **Never color-only state:** status tags always carry explicit words (`GA`, `Preview`, `Deprecated`), and diagram connectors pair colors with numbered pins and legend descriptions.
- **Screen-reader & keyboard support:** every architecture `<svg>` requires `role="img"` and a concise plain-language `aria-label`; decorative SVGs carry `aria-hidden="true"`. Off-screen slides are marked `inert`; interactive controls display a crisp `:focus-visible` outline in `--gcp`.
