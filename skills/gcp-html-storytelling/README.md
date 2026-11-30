# gcp-html-storytelling (Google Cloud HTML Presentations)

Source and updates: https://github.com/VeVarunSharma/google-cloud-html-storytelling

Inspired by [azure-html-storytelling](https://github.com/VeVarunSharma/azure-html-storytelling), rebuilt from the ground up for **Google Cloud**, **GitHub Copilot**, and **Google Antigravity**.

A standalone agent skill that turns any Google Cloud, Gemini Enterprise Agent Platform, or Google Antigravity topic, architecture design, or set of notes into a polished, single-file offline HTML presentation: PowerPoint-style 16:9 slides, Cloud Daylight and Cloud Night themes, offline typography, subtle motion, resource-level GCP and Dual-PSC architecture diagrams with official 2025 Google Cloud, Antigravity, DeepMind Gemma, and Material Symbols SVGs, Well-Architected Framework reasoning, and live-verified official doc links on every slide.

## Install

### GitHub Copilot

- **Plugin (CLI):** `copilot plugin install VeVarunSharma/google-cloud-html-storytelling`
- **Personal skill:** copy this folder (`gcp-html-storytelling`) to `~/.copilot/skills/gcp-html-storytelling/`
- **Repository skill:** copy to `.github/skills/gcp-html-storytelling/`

### Google Antigravity

- **Plugin (App / CLI):** `agy plugin install https://github.com/VeVarunSharma/google-cloud-html-storytelling`
- **Workspace skill:** copy this folder to `<workspace-root>/.agents/skills/gcp-html-storytelling/`
- **Global skill:** copy to `~/.gemini/config/skills/gcp-html-storytelling/`
- Invoke autonomously from natural prompts or explicitly with `/gcp-html-storytelling`.

### One-time machine setup

```text
python --version                                # 3.9 or later
pip install -r scripts/requirements.txt         # Playwright (render checks) + Pillow (contact sheets)
```

`render_check.py` automatically detects Google Chrome, Microsoft Edge, or Playwright Chromium (`python -m playwright install chromium`).

## Try the template

1. Copy `assets/deck-template.html` to a scratch folder as `demo.html`.
2. From this skill folder, inject official icons:
   ```text
   python scripts/build_icon_sprite.py build --map assets/icon-map.default.json --inject <scratch>/demo.html --prune
   ```
3. Open `demo.html` in any browser (double-click works; no server or internet needed).

## What is inside

| Path | Purpose |
|------|---------|
| `SKILL.md` | Agent instructions, style contract, and workflow |
| `assets/deck-template.html` | Cloud Daylight/Night design system, slide engine, and 13 Agentic AI sample slides |
| `assets/gcp-landing-zone-slides.html` | 7-slide Enterprise Landing Zone & Well-Architected starter |
| `assets/antigravity-agent-platform-slides.html` | 7-slide Google Antigravity & Gemini Enterprise Agent Platform starter |
| `assets/icon-map.default.json` | Stable `gcp-*`, `gcp-cat-*`, `agy-*`, `gdm-*`, and `ms-*` icon mappings |
| `assets/material-symbols-LICENSE.txt` | Apache 2.0 notice embedded when Material Symbols are used |
| `scripts/build_icon_sprite.py` | Downloads (cached), sanitizes, and injects official Google Cloud, Antigravity press, DeepMind Gemma, and Material Symbols SVGs |
| `scripts/check_deck.py` | Static quality gate (structure, icons, offline, launch stages, privacy, links) |
| `scripts/render_check.py` | Real-browser quality gate (overflow, overlaps, crossings, contact sheets, PDF) |
| `references/` | Ten focused guides covering design, GCP diagrams, Well-Architected, Google AI & Antigravity, icons, patterns, evidence, modes, QA, and acceptance tests |

## Icon sources and terms

This skill does not redistribute Google Cloud, Antigravity, or DeepMind icon assets. `build_icon_sprite.py` downloads official assets on demand from [cloud.google.com/icons](https://cloud.google.com/icons) (`core-products-icons.zip`, `category-icons.zip`, and `google-cloud-legacy-icons.zip`), [antigravity.google/press](https://antigravity.google/press) (official Antigravity press icons), [deepmind.google/models/](https://deepmind.google/models/) (official Gemma SVG), and [Material Symbols](https://github.com/google/material-design-icons) (Apache 2.0), inlining only the symbols referenced by a deck. Respect the [Google Brand Resource Center](https://about.google/brand-resource-center/guidance/): use product icons unaltered strictly to represent those products in architecture diagrams and educational decks, never use them as this skill's own logo, never bundle the Google "G" or Google Cloud wordmark lockup, never scrape unofficial third-party Gemini logos, and do not imply Google endorsement.
