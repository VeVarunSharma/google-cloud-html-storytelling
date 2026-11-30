---
name: gcp-html-storytelling
description: >-
  Create and revise standalone offline HTML presentations, architecture diagrams,
  and visual stories for Google Cloud, Gemini Enterprise Agent Platform, and
  Google Antigravity: 16:9 PowerPoint-style decks or one-page explainers, Cloud
  Daylight/Night styling, offline typography, subtle motion, official 2025 GCP,
  Antigravity, Gemma, and Material Symbols SVGs, Well-Architected reasoning, and
  live source-backed claims. Use for Google Cloud HTML decks, GCP or Antigravity
  briefings, Agent Platform walkthroughs, animated workflows, one-page visuals,
  "Google Cloud theme", "PowerPoint style", "official GCP SVG icons", "resource
  level architecture", "keep/remove/copy slides", or "save the HTML", even
  without naming the skill. Works in GitHub Copilot and Google Antigravity.
  Bundles template, Landing Zone and Antigravity starters, icon builder, and QA
  scripts. Not for .pptx files, Google Slides API automation, Terraform modules,
  or app UI.
license: MIT
compatibility: Python 3.9+, Playwright and Chrome, Edge, or Chromium for render checks
---

# HTML Storytelling for Google Cloud · Cloud Daylight & Cloud Night

Produce the finished artifact, not an outline: one self-contained, 100% offline `.html`
deck that looks custom-designed, explains with visuals, grounds trade-offs in the Google
Cloud Well-Architected Framework, and proves every claim with live official sources. The
user should never have to repeat the style prompt. Apply the style contract below by
default; an explicit user request or reference deck takes precedence.

**Precedence:** for presentations, decks, and one-page explainers, this skill's template
and design system govern. If a generic HTML-artifact skill is also active, do not swap
palettes or fonts; the template already aliases legacy `--cp-*` CSS variables to the
Cloud Daylight/Night tokens.

## What is bundled

`<skill>` means the folder containing this `SKILL.md`. Everything needed lives inside it.
When running any bundled script, invoke it with `--help` first instead of reading the full
source code so context stays focused on the deck.

| Path | What it is |
|------|------------|
| `assets/deck-template.html` | Cloud Daylight/Night design system, engine, and 13 Google Cloud sample slides (one per pattern). Always start from a copy. |
| `assets/gcp-landing-zone-slides.html` | 7-slide Enterprise Landing Zone & Well-Architected starter (Org/Folders/Projects, Shared VPC, IAM, SCC, Archetypes). |
| `assets/antigravity-agent-platform-slides.html` | 7-slide Google Antigravity & Gemini Enterprise Agent Platform starter (surfaces/auth, Dual-PSC + VPC-SC, live models, hybrid execution, rollout). |
| `assets/icon-map.default.json` | Stable `gcp-*`, `gcp-cat-*`, `agy-*`, `gdm-*`, and `ms-*` IDs mapped to official 2025 GCP packs, Antigravity press icons, DeepMind Gemma, and Material Symbols. |
| `assets/material-symbols-LICENSE.txt` | Apache 2.0 notice automatically embedded whenever Material Symbols are included in a sprite. |
| `scripts/build_icon_sprite.py` | Downloads (once, cached), sanitizes, scopes IDs/CSS classes, and injects official SVGs as a `<symbol>` sprite. |
| `scripts/check_deck.py` | Static gate: structure, icons, offline, emoji, launch stages, sources, density, privacy, `--links`. |
| `scripts/render_check.py` | Real-browser gate (Chrome, Edge, or Chromium): overflow, overlaps, spills, line crossings, navigation, player, print. |
| `references/*.md` | Design system, GCP architecture grammar, Well-Architected, Google AI & Antigravity, icons, slide patterns, evidence, modes, QA, tests. |

## Prerequisites

- Python 3.9+. Once per machine: `pip install -r "<skill>/scripts/requirements.txt"`
  (Playwright for `render_check.py`, Pillow for contact sheets). `render_check.py`
  auto-detects Google Chrome, Microsoft Edge, or Playwright Chromium (`python -m playwright install chromium`).
- Internet access for live official documentation and the first icon pack download (packs are cached locally afterwards).
- No accounts, CDNs, web fonts, servers, or other skills. On Windows, quote every path.

## Style contract (defaults)

| Area | Default |
|------|---------|
| Format | PowerPoint-style 16:9 stage scaled to the screen, Previous/Next, counter, chapter progress, slide menu (`M`), full screen (`F`), keyboard/touch, deep links, one slide per PDF page. |
| Theme | **Cloud Daylight** light theme (`#f8f9fa` paper, `#ffffff` slide card, `#1a73e8`/`#4285f4` Google Cloud blue ramp) with **Cloud Night** dark toggle (`?theme=dark`). Tokens only — never hard-code colors. |
| Typography | Distinct and 100% offline: Google Sans Flex / Google Sans / Roboto when locally installed, with clean system fallbacks (`Segoe UI Variable`, `SF Pro`, `Google Sans Code`, `Roboto Mono`, `Cascadia Mono`, `Newsreader`/`Georgia` for quotes). Never link font CDNs. |
| Palette | Crisp neutrals ~70%, Google Blue tints ~20%, primary blue + restrained semantic accents ~10%; green for GA/ok, amber for Preview/warnings/egress, red for Deprecated/risk. |
| Original visual | Every deck gets a topic-specific CSS/SVG title visual: pick the recipe whose metaphor fits (orbit, gate, layer stack, signal mesh, track) and adapt its composition and caption, not only its icons. |
| Motion | Subtle and meaningful: slide transitions, staggered reveals, flowing connectors, one pulse max; collapsed under `prefers-reduced-motion`. |
| Icons | Official Google Cloud SVGs (2025 Core Products, 2025 Categories, Legacy Console services), official Antigravity press icons (`agy-*`), DeepMind Gemma SVG (`gdm-gemma`), and Apache 2.0 Material Symbols (`ms-*`, incl. `ms-spark`) via `build_icon_sprite.py`. No emoji, clip art, unofficial Gemini logo scrapes, or Google trademark lockups. |
| Diagrams | Visual-first; resource-level GCP topology with Org/Folders/Projects, **Global VPC**, **Regional Subnets**, Zones, Shared VPC, Private Service Connect (including Dual-PSC Global + Regional + Private DNS for regional AI endpoints), VPC Service Controls, numbered pins, and a legend. |
| Evidence | Live official docs (`docs.cloud.google.com` `.md.txt`, `antigravity.google/docs` `.md`, `deepmind.google/models/`); verify AI model catalogs live before citing; **Preview**, **General Availability (GA)**, and **Deprecated** labels verbatim; source footer on every content slide; dated references slide. |
| Copy | Takeaway headlines, <= ~140 words per content slide, no hype words, no speaker notes, no real customer names or internal links unless requested. |
| Portability | One self-contained `.html` file; double-click to present; zero runtime network requests. |
| Signature motifs | 4-color Cloud Spectrum rule, blueprint registration mark, eyebrow with leading rule, outline chapter numerals, diamond callout markers, numbered pins on flows, source footer, chapter progress bar. |

Details and rationale: [Design system](references/DESIGN_SYSTEM.md).

## Workflow

### 1. Route the request

| Request | Mode |
|---------|------|
| Slides, deck, PowerPoint style, previous/next, present | Deck (template as is) |
| One page, compact, scroll, see everything at once | Page mode: `<html lang="en" data-theme="light" data-mode="page">` |
| Animate a workflow, step by step, request lifecycle | `[data-player]` inside a slide or section |
| Change an existing deck (keep/remove/copy/merge slides, fix overlap) | Revision: follow the exact-edit protocol |

Do not run a style questionnaire. Ask only about genuinely consequential gaps: an unknown
source file among candidates, conflicting flows, or invalid slide numbers. More in
[Story modes](references/STORY_MODES.md).

For architecture design choices or landing-zone reviews, load
[Google Cloud Well-Architected](references/GCP_WELL_ARCHITECTED.md): review the six
pillars (Operational Excellence, Security/Privacy/Compliance, Reliability, Cost,
Performance, Sustainability), relevant perspectives (AI & ML, Financial Services), and
Deployment Archetypes so slides explain **why**, not just product boxes.

For Gemini Enterprise Agent Platform (Build/Scale/Govern/Optimize), live Google/DeepMind/
Gemma/Partner model catalogs, or Google Antigravity enterprise architectures (auth,
Dual-PSC private networking, VPC-SC, hybrid execution, sandboxing), load
[Google AI and Antigravity](references/GOOGLE_AI_AND_ANTIGRAVITY.md).

### 2. Establish the truth

1. Read every supplied file, screenshot, transcript, and existing deck first; treat them
   as leads to verify, not as sources to quote.
2. Fetch current official documentation from `docs.cloud.google.com`, `cloud.google.com`,
   `antigravity.google/docs`, and `deepmind.google/models/`. Tip: append `.md.txt` on
   `docs.cloud.google.com` (e.g., `.../framework.md.txt`, `.../models/google-models.md.txt`)
   and `.md` on `antigravity.google/docs` (`.../enterprise.md`) for clean Markdown. Always
   verify AI model catalogs live before citing any model name, ID, region, or launch stage,
   and copy launch stages (`Preview`, `GA`, `Deprecated`, or unlabelled) verbatim.
3. Research directly for one or two product areas; beyond that, run bounded parallel
   research subagents using [Content and evidence § 4](references/CONTENT_AND_EVIDENCE.md#4-research-workflow).
4. Never invent quotas, regions, SLAs, pricing, or launch stages. Write "not documented as
   of <date>" instead.

### 3. Storyboard before building

Write a storyboard (id, chapter, takeaway headline, pattern, visual/icons, sources,
question answered) to the session workspace and verify coverage: every requested topic and
question maps to a slide; chapters match the overview order. Decks of eight slides or
fewer skip chapter openers. Patterns: [Slide patterns § 2](references/SLIDE_PATTERNS.md#2-choosing-a-pattern).

### 4. Build from the template

```powershell
Copy-Item -LiteralPath "<skill>/assets/deck-template.html" -Destination "<out>/<Deck-Name>.html"
```

1. Set `<title>`, `<meta name="description">`, and the top-bar brand text. For a Landing
   Zone briefing, start from `assets/gcp-landing-zone-slides.html`; for a Google
   Antigravity or Gemini Enterprise Agent Platform briefing, start from
   `assets/antigravity-agent-platform-slides.html` between `SLIDES:START` and `SLIDES:END`,
   and rewrite for the request.
2. Replace sample slides with your storyboard. Copy a sample slide's markup when reusing
   its pattern; delete unused samples; remove every `data-sample` attribute.
3. Give each slide a unique kebab-case `id`, `data-chapter`, and `data-title`; preserve
   `.rv` reveal order with `--i`; wrap the dominant visual in `.fill`.
4. Make the title visual specific to the topic using
   [Design system § 7](references/DESIGN_SYSTEM.md#7-original-visual-recipes): adapt
   composition, nodes, and caption, not just icons.
5. Draw architecture at resource level using
   [Architecture diagrams](references/ARCHITECTURE_DIAGRAMS.md): Org/Folders/Projects,
   Global VPC, Regional Subnets, Zones, Private Service Connect (including Dual-PSC
   Global + Regional PSC + Private Cloud DNS for regional `us`/`eu` AI endpoints), VPC
   Service Controls, orthogonal connectors in gutters, pins plus legend, and `role="img"`
   + `aria-label`. Crop each `viewBox` to its drawing; wide diagrams with content below
   use `svg.dia.w` inside `.fill` to prevent empty bands.
6. Put a `.src` footer with official links on every content slide (`data-nosource` only
   for opinion/plan/scenario slides). End with the `#references` slide and verification stamp.
7. Do not rewrite CSS tokens or the deck engine; compose with the existing classes.

### 5. Add official icons

```text
python "<skill>/scripts/build_icon_sprite.py" --help
python "<skill>/scripts/build_icon_sprite.py" search "vertex" "armor" "private service"
python "<skill>/scripts/build_icon_sprite.py" build --map "<skill>/assets/icon-map.default.json" --inject "<deck>.html" --prune
python "<skill>/scripts/build_icon_sprite.py" build --icon gcp-kms="gcp-svc:key_management_service.svg" --inject "<deck>.html"
```

Use stable IDs (`gcp-*` for 2025 Core Products and granular console services, `gcp-cat-*`
for 2025 Categories, `agy-*` for official Antigravity press icons, `gdm-gemma` for
DeepMind Gemma, and `ms-*` including `ms-spark` for Material Symbols UI/concept glyphs).
Prefer 2025 Core Product icons when available, Legacy Console service icons for granular
networking/security services (VPC, Cloud Armor, Cloud NAT, Cloud KMS, PSC, IAM), 2025
Category icons for capability summaries, and Material Symbols for actors/concepts. Never
recolor or distort Google product icons, never scrape unofficial third-party Gemini logos,
and never bundle the Google "G" or Google Cloud lockup logo. Missing icon →
[Official icons § 6](references/OFFICIAL_ICONS.md#6-when-an-icon-is-missing).

### 6. Pass the gates

```text
python "<skill>/scripts/check_deck.py" "<deck>.html" --links
python "<skill>/scripts/render_check.py" "<deck>.html" --theme both --pdf
```

Fix every `ERROR` and review every `WARN` (empty `bands`, phone legibility), re-running
until both report 0 errors. Edit the deck file directly — never regenerate slides from an
earlier draft, which silently reverts fixes. Open the desktop and phone contact sheets in
`<deck>-qa/` with your image viewer and review every slide against
[Quality and editing § 4](references/QUALITY_AND_EDITING.md#4-visual-review-checklist).
Delete `<deck>-qa/` before delivery unless the user asks to keep it.

### 7. Deliver

Save to the requested path (default: workspace `doc/` for repository work, otherwise the
session workspace). Return a clickable file link plus the path, never only a localhost
URL. Do not commit, push, or publish unless asked.

## Revising an existing deck

Resolve the exact named file, snapshot its slide IDs and order, change only what was
asked (and what depends on it), preserve the original when asked for a new copy, and
re-verify count, order, and navigation. Full protocol:
[Quality and editing § 6](references/QUALITY_AND_EDITING.md#6-exact-edit-protocol).

## Error handling

| Problem | Response |
|---------|----------|
| Official page unreachable or ambiguous | Use other official `docs.cloud.google.com` pages; label the gap; never fill from memory. |
| Icon pack download fails | Use the local cache or `--zip gcp-core=<path>`; otherwise use `#ph` with a text label and tell the user which icons are missing. |
| Icon search returns the wrong file | Pin the exact path suffix in the map (`gcp-svc:virtual_private_cloud/virtual_private_cloud.svg`). |
| Playwright or browser missing | `pip install playwright`; try `--browser chrome`, `--browser msedge`, or `python -m playwright install chromium` + `--browser chromium`; if impossible, run `check_deck.py` and state visual checks are unverified. |
| `render_check` error requires cutting content | Split the slide rather than shrinking text below the 11px floor. |
| Supplied flow conflicts with docs | Keep the supplied flow, flag the conflict clearly, and ask before altering semantics. |
| User asks for a forbidden style (e.g. emoji icons) | Explain the trade-off once, then follow the user's explicit choice. |

## Output format

Keep the hand-off concise:

> Created [Enterprise-Agentic-AI.html](file:///C:/Decks/Enterprise-Agentic-AI.html): 13 slides in 5 chapters, resource-level GCP architecture, official icons, sources verified 29 Nov 2026. QA: 0 errors at 1920/1366/390 (light & dark), print 13 pages. Preview features are tagged on slides 4 and 8.

For revisions, state what changed and whether the original was preserved.

## References

Load only what the current step needs.

| Reference | Read when |
|-----------|-----------|
| [Design system](references/DESIGN_SYSTEM.md) | Cloud Daylight/Night colors, offline typography, motion, motifs, title visual recipes, anti-generic rules |
| [Architecture diagrams](references/ARCHITECTURE_DIAGRAMS.md) | Resource-level GCP topology: Org/Folders/Projects, Global VPC, Regional Subnets, Shared VPC, PSC, VPC-SC |
| [Google Cloud Well-Architected](references/GCP_WELL_ARCHITECTED.md) | Six pillars, AI/ML & FSI perspectives, Deployment Archetypes, design trade-offs |
| [Google AI and Antigravity](references/GOOGLE_AI_AND_ANTIGRAVITY.md) | Gemini Enterprise Agent Platform 4 pillars, live model catalog rule, Antigravity Enterprise auth, Dual-PSC, VPC-SC, hybrid execution |
| [Official icons](references/OFFICIAL_ICONS.md) | 2025 3-tier GCP packs, Antigravity press & DeepMind Gemma SVGs, Material Symbols, Brand Resource Center terms, missing icons |
| [Slide patterns](references/SLIDE_PATTERNS.md) | 13 slide patterns, anatomy, skeletons, components, density budgets |
| [Content and evidence](references/CONTENT_AND_EVIDENCE.md) | Story arc, writing, `.md.txt` live docs, Preview/GA/Deprecated stages, research prompt, customer-safe rules |
| [Story modes](references/STORY_MODES.md) | Slide deck, one-page explainer, animated workflow player, walkthrough variants |
| [Quality and editing](references/QUALITY_AND_EDITING.md) | Static/browser gates, fix playbook, visual review checklist, exact-edit protocol |
| [Acceptance cases](references/ACCEPTANCE_CASES.md) | Regression test matrix for GitHub Copilot and Google Antigravity |
