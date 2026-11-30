# Quality Gates, Visual Review, and Exact-Edit Protocol

Every presentation must clear four gates before delivery, and every revision to an
existing deck must follow the exact-edit protocol to prevent collateral damage. A sharp
layout with an inaccurate GCP boundary, an overlapping SVG label, or a missing branch
fails QA.

## Contents
1. [The four gates](#1-the-four-gates)
2. [Running the checks](#2-running-the-checks)
3. [Fix playbook](#3-fix-playbook)
4. [Visual review checklist](#4-visual-review-checklist)
5. [Truth and coverage gate](#5-truth-and-coverage-gate)
6. [Exact-edit protocol](#6-exact-edit-protocol)
7. [Delivery checks](#7-delivery-checks)

## 1. The four gates

| Gate | Tool | Pass condition |
|------|------|----------------|
| **1. Static** | `scripts/check_deck.py "<deck>.html" --links` | `0 ERROR`; every `WARN` resolved or explicitly accepted and disclosed to the user. |
| **2. Render** | `scripts/render_check.py "<deck>.html" --theme both --pdf` | `0 ERROR` across `1920×1080`, `1366×768`, and `390×844` in **both Cloud Daylight (`light`) and Cloud Night (`dark`)**, zero runtime network requests, and PDF page count = slide count. |
| **3. Visual** | Direct inspection of desktop and phone contact sheets | Every item in [§ 4 Visual review checklist](#4-visual-review-checklist) passes on every slide. |
| **4. Truth** | Storyboard + verified session fact table | Every item in [§ 5 Truth and coverage gate](#5-truth-and-coverage-gate) passes; every claim is sourced and current. |

If Playwright or a browser binary is unavailable on the host machine, explicitly tell the
user that browser render and visual checks were not run — static checks alone are not
equivalent.

## 2. Running the checks

```text
python "<skill>/scripts/check_deck.py"  "<deck>.html" --links
python "<skill>/scripts/render_check.py" "<deck>.html" --theme both --pdf
python "<skill>/scripts/render_check.py" "<deck>.html" --slides reference-architecture --sizes 1366x768 --no-shots
```

- **Browser auto-detection:** `render_check.py` automatically discovers **Google Chrome**,
  **Microsoft Edge**, or **Playwright Chromium** in a clean isolated profile (override
  with `--browser chrome`, `--browser msedge`, or `--browser chromium` after
  `python -m playwright install chromium`).
- It emulates `prefers-reduced-motion` so screenshots capture crisp final states,
  exercises keyboard/button navigation and `[data-player]` playback, monitors network
  activity (failing on any external request), and renders `print.pdf`.
- During rapid fixes, iterate with `--slides <id> --theme light`; always run the full
  `--theme both --pdf` command before hand-off.
- **QA output folder (`<deck>-qa/`):** contains per-viewport screenshots, desktop and
  `390×844` phone contact sheets (`*-sheet-NN.png`), `print.pdf`, and `render-report.json`.
  Open the contact sheets with your image viewer tool and inspect every slide. Delete
  `<deck>-qa/` before delivery unless the user asks to keep it.

**Edit, never regenerate:** once built, apply every QA fix directly to `<deck>.html`.
Regenerating slides from a storyboard or draft silently wipes out earlier spacing, label,
and routing fixes.

## 3. Fix playbook

| Finding / key | Meaning | Resolution |
|---------------|---------|------------|
| `overflow` | Text or block extends past the slide bounds | Tighten copy, switch to `h2.compact`, split into two slides, or turn prose into a diagram |
| `clipped` (`slide content is N px taller`) | Slide exceeds `810px` stage height | Trim a row, move to `.split`, reduce card count to 3–4, or split into two slides |
| `clipped` (element) | Inner container cuts off text or graphics | Remove fixed heights; never add inner scrollbars (`overflow: auto`) |
| `overlaps` (text × text) | Two labels or blocks collide | Reflow grid tracks, widen gaps, or shorten one label |
| `overlaps` (graphic × text) | SVG art or diagram covers HTML copy | Fix SVG dimensions/viewBox; remember `svg.dia` rules beat a plain class, so target `svg.dia.<class>` |
| `spills` | SVG label extends outside its resource tile | Widen tile, switch to tall tile, or shorten text ([Architecture diagrams § 5](ARCHITECTURE_DIAGRAMS.md#5-labels)) |
| `crossings` | Connector line passes through text or an icon | Reroute orthogonally through a `24px` gutter, reposition `.pin`, or enclose line labels in `.pill` |
| `iconText` | Icon overlaps adjacent text | Adjust icon/text coordinates to restore `8–12px` clearance |
| `truncated` | Ellipsis hides text (commonly `.src` footer) | Add `.pb` to `<section class="slide pb">` so footer wraps cleanly, or trim to 1–3 links |
| `bands` (`WARN`) | Empty horizontal band exceeds 25% of slide height | Wrap primary visual in `.fill`; crop SVG `viewBox` or use `svg.dia.w`; scale visual up — never add filler prose |
| `phoneWarn` (`WARN`) | Wide diagram shrinks on `390px` phone with no companion text explanation | Add `.legend`, bullets, or a summary table below the diagram (`phoneInfo` = already explained) |
| Navigation or player errors | Engine broken or `[data-player]` markup incomplete | Restore engine from `assets/deck-template.html`; match `#flow-player` structure verbatim |
| Network request error | Deck fetched an external font, image, script, or icon | Remove external link and inline locally; decks must make **0** runtime requests |
| PDF pages ≠ slides | Trailing element adds extra page, or a slide overflows | Remove stray nodes outside slides and resolve all `clipped` errors |
| `check_deck` missing `#id` | Referenced icon missing from sprite or typo | Run `build_icon_sprite.py build --icon <id>=… --inject "<deck>.html"` or fix the ID |
| `check_deck` `#ph` warning | Placeholder icon present | Search all 3 GCP packs + Material Symbols ([Official icons § 6](OFFICIAL_ICONS.md#6-when-an-icon-is-missing)); if genuinely absent, disclose to user |
| `check_deck` emoji / dingbat | Emoji or symbol glyph used as icon | Replace with official `gcp-*`, `gcp-cat-*`, or `ms-*` icon |
| `check_deck` internal link / privacy | Google Workspace (`docs.google.com`, `drive.google.com`, `meet.google.com`, `chat.google.com`), SharePoint, Teams, or email found | Remove internal URLs/names and use public official `docs.cloud.google.com` links |
| `check_deck` missing `.src` / broken `--links` | Content slide lacks official citations or a URL fails/redirects to archived doc | Add verified `docs.cloud.google.com` URLs or add `data-nosource` only for pure opinion/roadmap slides |

Re-run the relevant check after every fix until both scripts report `0 ERROR`.

## 4. Visual review checklist

Automated scripts verify geometry; you must inspect the desktop and phone contact sheets
to confirm visual craft on every slide:

- **Cloud Daylight & Cloud Night legibility:** both themes show crisp WCAG AA contrast (`≥ 4.5:1` body text, `≥ 3:1` large text and borders) with no muddy tints or washed-out diagrams.
- **GCP zone nesting accuracy:** Org → Folders → Projects (Host vs Service), Global VPC, Regional Subnets, Zones, Private Service Connect, and dashed VPC Service Controls perimeters nest logically without overlapping arrows or clipped text.
- **Official iconography:** 2025 Core Product, Legacy Console Service, Category, and Material Symbols render sharply with consistent IDs per service — zero emoji, zero distorted icons, zero Google "G" or Google Cloud lockup logos.
- **Four-color discipline:** the four Google Cloud hues appear **only** in the 4px top Cloud Spectrum rule; slides remain ~70% crisp neutrals, ~20% Google Blue tints, and ~10% Google Blue + semantic status colors (green = GA, amber = Preview/egress, red = Deprecated/risk).
- **Balanced slides & visual hierarchy:** one dominant visual per slide, clear reading order (eyebrow → takeaway headline → `.fill` visual → takeaway callout), and zero large empty horizontal bands.
- **Original cover visual:** title artwork uses a recipe suited to the topic with customized composition, nodes, and caption — not an unchanged template orbit.
- **Restrained motion:** play one transition and animated flow with motion enabled to verify smooth, subtle movement.
- **Customer-safe:** zero real customer/person names (unless explicitly requested), zero internal Google Workspace or corporate links, zero meeting chatter.

## 5. Truth and coverage gate

Cross-check the finished HTML against the prompt, supplied materials, storyboard, and fact
table:

- Every requested topic, stakeholder question, and slide requirement is covered in logical order.
- Every actor, stage, branch, retry, and human approval gate in a workflow is intact — never silently dropped.
- Capability claims distinguish *available in Google Cloud* from *configured in this architecture*.
- Launch stages (`Preview`, `General Availability`, `Deprecated`, or unlabelled) match today's live `docs.cloud.google.com` pages verbatim; numbers include dates and official citations.
- Unbuilt designs are labeled **Proposed**; illustrative personas and simulated players are clearly labeled.
- Whenever a flow or ordering changes, every affected diagram, pin, legend, caption, and animation step updates together.

## 6. Exact-edit protocol

Follow this protocol whenever revising, trimming, reordering, or merging an existing deck:

1. **Resolve the exact named file:** open the file named by the user, not merely the newest similar file. If multiple candidates exist, clarify before editing.
2. **Snapshot before editing:** record the total slide count and ordered list of `(index, id, data-title)` from the source HTML. Interpret 1-based slide numbers strictly against that snapshot (matching the `NN / total` counter).
3. **Validate indices and ranges:** if a requested slide number does not exist, stop and flag it rather than guessing.
4. **Compute the exact set:** `"keep only"` retains exactly those slides; `"remove"` retains their complement. Preserve original order unless reordering was explicitly requested.
5. **Preserve the original when asked for a new copy:** `"save as a new HTML"` / `"in another file"` writes a new file and leaves the original byte-identical. Edit in place only when asked to update the same file.
6. **Change only what was requested plus strict dependencies:** update only requested slides plus dependent chapter grouping, slide menu entries, broken internal hash links pointing to removed slides, and sprite pruning (`--prune`). Leave all untouched slides, CSS tokens, scripts, and icons intact.
7. **Verify navigation and anchors:** reopen the saved deck and verify slide count, slide order, first/last navigation, and hash deep links (confirming removed anchors fall back cleanly to slide 1).
8. **Diff retained slides for strict requests:** when told `"change nothing else"`, diff every retained `<section class="slide">` against the source to prove zero unintended edits.
9. **Merging slides from older decks:** keep original slide IDs intact; rely on the template's `--cp-*` compatibility aliases so legacy styles render on-system, then rebuild the icon sprite with `--prune` so every referenced icon exists exactly once.

## 7. Delivery checks

- Save to the exact requested path; quote paths containing spaces or `&` (`-LiteralPath` in PowerShell).
- When no destination is specified, save to workspace `doc/` (or an existing presentations folder) inside a repository, otherwise to the session files folder — never leave the sole artifact in a temporary directory.
- Verify the output is a single, non-empty, self-contained `.html` file that opens cleanly by double-click with zero server or network access.
- Return a clickable `file:///` link alongside the full filesystem path (never only a `localhost` URL).
- Do not commit, push, upload, or publish unless explicitly asked.
