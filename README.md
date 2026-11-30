# HTML Storytelling for Google Cloud

**Turn any Google Cloud topic into a polished, single-file offline HTML presentation with Cloud Daylight/Night styling, resource-level architecture diagrams, official 2025 Google Cloud icons, Well-Architected Framework guidance, and verified sources on every slide.**

`gcp-html-storytelling` is an agent skill and dual-platform plugin for **GitHub Copilot** and **Google Antigravity**. Ask for a presentation and the agent researches official Google Cloud docs, storyboards, builds, runs static + real-browser QA checks, and delivers one portable `.html` deck with zero runtime network dependencies.

Inspired by [VeVarunSharma/azure-html-storytelling](https://github.com/VeVarunSharma/azure-html-storytelling) and rebuilt natively for Google Cloud.

## Explore the worked examples

All three examples are self-contained offline HTML decks built from the same engine and official icon pipeline. On GitHub, select **Download raw file**, then double-click the saved `.html` to present locally (keys: `←`/`→`, `Home`/`End`, `M` for slide menu, `F` for full screen, theme toggle or `?theme=dark`).

| Enterprise Agentic AI (13 slides) | Enterprise Landing Zone (7 slides) | Antigravity on Agent Platform (7 slides) |
|---|---|---|
| **[Walkthrough & gallery](docs/gcp-examples.md#enterprise-agentic-ai-13-slides)** | **[Walkthrough & gallery](docs/gcp-examples.md#enterprise-landing-zone-7-slides)** | **[Walkthrough & gallery](docs/gcp-examples.md#google-antigravity-on-agent-platform-7-slides)** |
| [![Cloud Daylight title slide introducing governed agentic AI on Google Cloud with an Orbit visual](docs/images/preview-title.png)](docs/gcp-examples.md#enterprise-agentic-ai-13-slides) | [![Enterprise Landing Zone title slide with a 3-layer stack SVG showing Org, Shared VPC, and VPC-SC](docs/images/preview-lz-cover.png)](docs/gcp-examples.md#enterprise-landing-zone-7-slides) | [![Google Antigravity on Gemini Enterprise Agent Platform title slide with official Antigravity icon and Dual PSC gate visual](docs/images/preview-agy-cover.png)](docs/gcp-examples.md#google-antigravity-on-agent-platform-7-slides) |
| [Open `examples/sample-deck.html`](examples/sample-deck.html) | [Open `examples/gcp-landing-zone-story.html`](examples/gcp-landing-zone-story.html) | [Open `examples/antigravity-agent-platform-story.html`](examples/antigravity-agent-platform-story.html) |

## Why use it

- **One prompt instead of a page of style instructions.** PowerPoint-style 16:9 slides, Cloud Daylight (light) and Cloud Night (dark) themes, offline typography, 4-color Cloud Spectrum motif, and subtle motion are built in.
- **True Google Cloud & Antigravity architecture grammar.** Resource-level diagrams reflect real GCP topology — Organization → Folders → Host/Service Projects, **Global VPC** with **Regional Subnets**, Shared VPC, Dual Global + Regional Private Service Connect + Private Cloud DNS, VPC Service Controls, Cloud NGFW, Secure Web Proxy, and Deployment Archetypes.
- **Official 2025 Google Cloud icons, Antigravity Press Assets, DeepMind Gemma & Material Symbols.** Downloads and caches official SVGs on demand, sanitizes Illustrator styles, hoists `<filter>`/`<mask>`/`<linearGradient>` defs cleanly for cross-browser and PDF fidelity, and inlines only the symbols a deck references.
- **Live Gemini Enterprise Agent Platform & DeepMind model grounding.** Covers the 4-pillar Agent Platform (Build, Scale, Govern, Optimize) and teaches agents to fetch the live `.md.txt` model catalog (`Gemini 4 Neon/Carbon/Argon/Hydrogen`, `Gemini 3.8 Flash/Live/TTS`, `Nano Banana 2.1`, `Gemini Omni 1.2`, `Veo 3.1`, `Gemma 4`, and Model Garden Partner MaaS models like `Claude 5.5`) with exact **GA / Preview / Allowlist / Residency** caveats.
- **Recommendations with trade-offs.** Grounds design choices in all six pillars of the [Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework) (including Sustainability) plus the AI & ML and Financial Services perspectives.
- **Automated static and real-browser QA.** `check_deck.py --links` and `render_check.py --theme both --pdf` catch overflowing text, overlapping labels, line crossings, unbalanced slides, broken links, network dependencies, contrast regressions, and print issues before delivery.

## What a deck looks like

These are unedited browser captures of the generic repository examples (not customer presentations or official Google templates).

![Six Cloud Daylight slide patterns from the Agentic AI sample deck](docs/images/preview-patterns.png)

**Resource-level Agentic AI architecture (`sample-deck.html#reference-architecture`):** Global External ALB + Cloud Armor, Shared VPC Host Project with Cloud NGFW, Private Service Connect, Secure Web Proxy, attached AI Service Project, and a VPC Service Controls perimeter around Vertex AI, BigQuery, AlloyDB, and Cloud Storage.

![Google Cloud Agentic AI reference architecture with Shared VPC, Private Service Connect, and VPC Service Controls](docs/images/preview-architecture.png)

**Light and dark themes (`?theme=light` / `?theme=dark`):** Cloud Daylight and Cloud Night switch independently with WCAG AA (`>= 4.5:1`) verified contrast across text, diagram labels, and controls.

![Cloud Daylight and Cloud Night split comparison of the five-move overview slide](docs/images/preview-themes.png)

| Enterprise Landing Zone architecture | Antigravity → Agent Platform (Dual PSC & VPC-SC) |
|---|---|
| [![Google Cloud Landing Zone architecture with Shared VPC, Cloud Interconnect, HA VPN, and VPC-SC](docs/images/preview-lz-architecture.png)](docs/gcp-examples.md#enterprise-landing-zone-7-slides) | [![Google Antigravity connected privately to Gemini Enterprise Agent Platform via Global and Regional PSC, Private DNS, and VPC-SC](docs/images/preview-agy-architecture.png)](docs/gcp-examples.md#google-antigravity-on-agent-platform-7-slides) |

See the [full Google Cloud gallery](docs/gcp-examples.md) for dark-mode architecture renders, model comparison slides, deep links, and screenshot refresh commands.

## Install

Choose **one** installation method per agent so the skill is not loaded twice. Because the skill is named `gcp-html-storytelling`, it can sit side-by-side with `azure-html-storytelling` (`html-storytelling`) with zero naming collisions.

### GitHub Copilot CLI / App (plugin)

```text
copilot plugin install VeVarunSharma/google-cloud-html-storytelling
```

### Google Antigravity App / CLI (plugin)

```text
agy plugin install https://github.com/VeVarunSharma/google-cloud-html-storytelling
```

Once installed in Antigravity, invoke it naturally in chat or explicitly with `/gcp-html-storytelling`, or pick a starter prompt under **Customizations > Installed**.

### Copy the skill folder manually (any Agent Skills client)

| Tool & Scope | Destination |
|---|---|
| GitHub Copilot, personal | `~/.copilot/skills/gcp-html-storytelling/` |
| GitHub Copilot, shared repo | `.github/skills/gcp-html-storytelling/` |
| Google Antigravity, workspace | `.agents/skills/gcp-html-storytelling/` |
| Google Antigravity, global (App, CLI, IDE) | `~/.gemini/config/skills/gcp-html-storytelling/` |

```powershell
git clone https://github.com/VeVarunSharma/google-cloud-html-storytelling.git
Copy-Item -Recurse -Force google-cloud-html-storytelling/skills/gcp-html-storytelling "$HOME/.copilot/skills/"
```

```bash
git clone https://github.com/VeVarunSharma/google-cloud-html-storytelling.git
mkdir -p ~/.gemini/config/skills && cp -R google-cloud-html-storytelling/skills/gcp-html-storytelling ~/.gemini/config/skills/
```

### One-time machine setup

You need Python 3.9+ and Google Chrome, Microsoft Edge, or Playwright Chromium for browser QA:

```text
pip install -r <skill-folder>/scripts/requirements.txt
```

`render_check.py` defaults to `--browser auto` (tries Chrome → Edge → Playwright Chromium). On Linux/CI without Chrome or Edge, run `python -m playwright install chromium`.

## Use it

Ask naturally (or type `/gcp-html-storytelling` in Antigravity):

- "Create a PowerPoint-style HTML presentation explaining our multi-agent architecture on Gemini Enterprise Agent Platform, Gemini 4, Cloud Run, Shared VPC, and VPC Service Controls, with official Google Cloud icons and verified docs."
- "Build a 7-slide enterprise deck showing how Google Antigravity clients connect privately to Gemini Enterprise Agent Platform via Cloud SSO, BYOID WIF, Dual PSC, and VPC-SC."
- "Build a 7-slide Google Cloud Landing Zone briefing comparing Deployment Archetypes and Well-Architected Framework trade-offs."
- "Turn these migration notes into a one-page offline Google Cloud visual explainer."
- "Animate this Cloud Build GitOps deployment flow step by step without changing the approval gates."
- "Keep slides 1, 5, and 8 in a new HTML file and add a slide explaining Private Service Connect."

## How it works

| Step | What happens | Where |
|---|---|---|
| 1. Route | Choose deck, one-page explainer (`data-mode="page"`), animated workflow (`[data-player]`), or exact revision | `SKILL.md`, `references/STORY_MODES.md` |
| 2. Research | Verify capabilities & models against live `docs.cloud.google.com` (`.md.txt`), `antigravity.google/docs` (`.md`), `deepmind.google/models/`, and Well-Architected guidance | `references/CONTENT_AND_EVIDENCE.md`, `references/GOOGLE_AI_AND_ANTIGRAVITY.md`, `references/GCP_WELL_ARCHITECTED.md` |
| 3. Storyboard | Map one takeaway headline, pattern, icon set, and source per slide | `references/SLIDE_PATTERNS.md` |
| 4. Build | Compose from `assets/deck-template.html`, `assets/gcp-landing-zone-slides.html`, or `assets/antigravity-agent-platform-slides.html` | `assets/` |
| 5. Icons | Download official GCP packs, Antigravity press SVGs, DeepMind Gemma, and Material Symbols once (cached), sanitize/hoist defs, and inject a pruned `<symbol>` sprite | `scripts/build_icon_sprite.py` |
| 6. QA gates | Run static + link checks and real-browser checks across light/dark + desktop/phone + PDF, then review contact sheets | `scripts/check_deck.py`, `scripts/render_check.py` |
| 7. Deliver | Save one self-contained offline `.html` file at the requested path | `references/QUALITY_AND_EDITING.md` |

## The Cloud Daylight & Cloud Night design system

| Aspect | Choice |
|---|---|
| Color | Crisp neutrals (`#f8f9fa` paper, `#ffffff` card, `#202124` ink) ~70%, Google Blue tints (`#e8f0fe` / `#d2e3fc`) ~20%, primary Google Blue (`#1a73e8` / `#4285f4`) + restrained semantic accents ~10%; green for GA, amber for Preview/egress, red for Deprecated/risk. Cloud Night swaps cleanly to `#131314` / `#1e1f20` / `#8ab4f8`. |
| Type | 100% offline stack: `Google Sans Flex`, `Google Sans`, `Roboto`, `Google Sans Code`, `Roboto Mono`, `Newsreader`/`Georgia` with clean OS fallbacks (`Segoe UI Variable`, `SF Pro`, `Cascadia Mono`). Zero font CDNs. |
| Motifs | 4-color Cloud Spectrum top rule, blueprint registration mark, eyebrow leading rule, outline chapter numerals, diamond callout markers, numbered pins on flows, source footer, segmented chapter bar. |
| Motion | Staggered reveals, flowing connectors, travelling timeline signal, single focal pulse; fully disabled under `prefers-reduced-motion`. |

Full specification: [Design system](skills/gcp-html-storytelling/references/DESIGN_SYSTEM.md).

## Repository layout

```text
plugin.json                                       GitHub Copilot CLI plugin manifest
.antigravity-plugin/plugin.json                   Google Antigravity plugin manifest (v1 schema)
assets/logo.svg                                   Original 1:1 geometric mark for Antigravity Marketplace
.github/workflows/validate.yml                    CI validation on push & pull request
skills/gcp-html-storytelling/                     The installable skill folder
  SKILL.md                                        Agent workflow & style contract
  README.md                                       Standalone skill quickstart
  assets/                                         Shared template, Landing Zone & Antigravity starters, icon map, Apache 2.0 notice
  scripts/                                        Icon builder, static checker, browser render checker
  references/                                     Ten GCP guides (design, diagrams, Agent Platform & Antigravity, WAF, icons, patterns, evidence, modes, QA, tests)
examples/sample-deck.html                         13-slide Enterprise Agentic AI showcase
examples/gcp-landing-zone-story.html              7-slide Enterprise Landing Zone & Foundations story
examples/antigravity-agent-platform-story.html    7-slide Google Antigravity on Gemini Enterprise Agent Platform story
docs/gcp-examples.md                              Detailed walkthrough and light/dark gallery
docs/images/                                      Unedited 1600x900 browser previews
tools/                                            Example builder, CI validator, Playwright theme/contrast tests
```

## Icons and brand terms

This repository does **not** redistribute Google Cloud, Google Antigravity, or Google DeepMind icon archives. `build_icon_sprite.py` downloads official assets on demand from [cloud.google.com/icons](https://cloud.google.com/icons) (`core-products-icons.zip`, `category-icons.zip`, and `google-cloud-legacy-icons.zip`), [antigravity.google/press](https://antigravity.google/press) (`agy:*`), and [deepmind.google/models](https://deepmind.google/models/) (`deepmind:gemma`), caching them outside the repository and inlining only the symbols a deck uses.

Follow the [Google Brand Resource Center](https://about.google/brand-resource-center/guidance/): use official product icons unaltered in architecture diagrams, training materials, and technical documentation; do not crop, recolor, or distort them; do not bundle or alter the Google "G" or Google Cloud wordmark logo; do not scrape unofficial third-party logo clones; and do not imply Google endorsement or authorship.

UI and concept glyphs (`ms-*`) use [Material Symbols](https://github.com/google/material-design-icons) under the Apache License 2.0, and the builder automatically embeds the Apache 2.0 notice inside every sprite that includes Material Symbols.

## Contributing & validation

1. Edit skill files under `skills/gcp-html-storytelling/`.
2. After editing the template, a starter, or the icon map, rebuild all three examples:
   ```text
   python tools/build_example.py
   ```
3. Run the offline repository validator (CI runs this on every push):
   ```text
   python tools/validate_skill.py
   ```
4. Run the live link check, real-browser render gate, and theme/contrast regression suite:
   ```text
   python skills/gcp-html-storytelling/scripts/check_deck.py examples/sample-deck.html --links
   python skills/gcp-html-storytelling/scripts/check_deck.py examples/gcp-landing-zone-story.html --links
   python skills/gcp-html-storytelling/scripts/check_deck.py examples/antigravity-agent-platform-story.html --links
   python skills/gcp-html-storytelling/scripts/render_check.py examples/sample-deck.html --theme both --pdf
   python skills/gcp-html-storytelling/scripts/render_check.py examples/gcp-landing-zone-story.html --theme both --pdf
   python skills/gcp-html-storytelling/scripts/render_check.py examples/antigravity-agent-platform-story.html --theme both --pdf
   python tools/check_theme_profiles.py
   ```
5. Keep `plugin.json`, `.antigravity-plugin/plugin.json`, and `CHANGELOG.md` versions synchronized, and add an acceptance case to [ACCEPTANCE_CASES.md](skills/gcp-html-storytelling/references/ACCEPTANCE_CASES.md) for any new behavior.
