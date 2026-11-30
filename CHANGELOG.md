# Changelog

All notable changes to the `gcp-html-storytelling` skill. Versions match `plugin.json` and `.antigravity-plugin/plugin.json`.

## 1.1.0 - 2026-11-29

Gemini Enterprise Agent Platform, official Google Antigravity & DeepMind icon packs, and enterprise Antigravity worked example.

- **Official Google Antigravity & DeepMind icon packs (`scripts/build_icon_sprite.py`, `assets/icon-map.default.json`)**: added official Google Antigravity Press Assets (`agy:`), DeepMind Gemma (`deepmind:gemma` / `gdm-gemma`), and Material Symbols spark (`ms-spark`), plus top-level sprite `<defs>` hoisting for `<filter>`, `<mask>`, and `<linearGradient>` elements with symbol-prefixed IDs for accurate rendering across browsers and PDF print.
- **Gemini Enterprise Agent Platform & Antigravity guide (`references/GOOGLE_AI_AND_ANTIGRAVITY.md`)**: covers the four Gemini Enterprise Agent Platform pillars (Build, Scale, Govern, Optimize), live `.md.txt` model catalog rules (Gemini 4, Gemini 3.8, Nano Banana 2.1, Gemini Omni 1.2, Veo 3.1, Lyria, Gemma 4, Genie 4, Robotics ER 2, and Partner MaaS), and Antigravity Enterprise architecture (Cloud SSO, BYOID Workload Identity Federation, ADC, Dual Global + Regional Private Service Connect + Private DNS, VPC Service Controls, Hybrid Execution, and OS sandboxing).
- **Worked examples & quality gates**: added the 7-slide worked example `examples/antigravity-agent-platform-story.html` and starter `assets/antigravity-agent-platform-slides.html`, refreshed the 13-slide `examples/sample-deck.html` for Gemini Enterprise Agent Platform and Gemini 4, and extended `tools/build_example.py`, `tools/validate_skill.py`, and `tools/check_theme_profiles.py` to build and validate all three decks including hoisted `agy-icon` and `gdm-gemma` sprite defs.

## 1.0.0 - 2026-11-29

First release for GitHub Copilot and Google Antigravity.

- **Dual-platform plugin packaging**: root `plugin.json` for GitHub Copilot CLI and `.antigravity-plugin/plugin.json` (Antigravity v1 schema) with original `assets/logo.svg`, plus open-standard `skills/gcp-html-storytelling/SKILL.md`.
- **Cloud Daylight & Cloud Night design system**: light-first Google Cloud palette calibrated to official Cloud Architecture Center SVGs, Cloud Night dark mode, restrained 4-color Cloud Spectrum rule, offline Google Sans/Roboto/system font stacks, signature motifs, subtle motion, and anti-generic rules.
- **Deck engine**: single-file offline 16:9 stage with chapter progress, slide menu (`M`), keyboard and touch navigation, deep links, full screen (`F`), one-page mode (`data-mode="page"`), animated workflow player (`[data-player]`), and print-to-PDF.
- **Google Cloud icon pipeline (`scripts/build_icon_sprite.py`)**: downloads and caches the 2025 3-tier Google Cloud icon packs (`core-products-icons.zip`, `category-icons.zip`, `google-cloud-legacy-icons.zip`) plus Apache 2.0 Material Symbols, inlines Illustrator `<style>` classes, prefixes internal `clipPath`/`mask` IDs, and injects a pruned inline `<symbol>` sprite.
- **Google Cloud architecture grammar & Well-Architected Framework**: resource-level diagramming for Org/Folders/Projects, Global VPC with Regional Subnets, Shared VPC, Private Service Connect, VPC Service Controls, Cloud NGFW, Secure Web Proxy, Deployment Archetypes, and all six Well-Architected pillars plus AI/ML and FSI perspectives.
- **Worked examples & quality gates**: 13-slide Enterprise Agentic AI showcase (`examples/sample-deck.html`), 7-slide Enterprise Landing Zone & Foundations deck (`examples/gcp-landing-zone-story.html`), static checker (`check_deck.py`), cross-browser Playwright checker (`render_check.py`), CI validator (`tools/validate_skill.py`), and theme/contrast test suite (`tools/check_theme_profiles.py`).
