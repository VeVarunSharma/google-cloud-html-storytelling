# Official Google Cloud Icons, Material Symbols, and Brand Rules

Decks use **only official Google Cloud, Antigravity press, DeepMind Gemma, and Apache 2.0
Material Symbols SVG icons**, inlined once as a `<symbol>` sprite and referenced via
`<svg><use href="#id"/></svg>`. Never hand-draw Google product logos, never scrape
unofficial third-party Gemini logos, never paste raster screenshots, and never use emoji
or Unicode dingbats as icons.

## Contents
1. [The 2025 three-tier Google Cloud icon system](#1-the-2025-three-tier-google-cloud-icon-system)
2. [Building the sprite](#2-building-the-sprite)
3. [Stable ID vocabulary](#3-stable-id-vocabulary)
4. [Naming and pack gotchas](#4-naming-and-pack-gotchas)
5. [Using icons in slides](#5-using-icons-in-slides)
6. [When an icon is missing](#6-when-an-icon-is-missing)
7. [Brand Resource Center and license rules](#7-brand-resource-center-and-license-rules)

## 1. The 2025 three-tier Google Cloud icon system

In early 2025 Google Cloud updated its official product iconography at
[cloud.google.com/icons](https://cloud.google.com/icons) into three complementary ZIP
archives. `scripts/build_icon_sprite.py` supports all three, plus official Antigravity
press icons, the official DeepMind Gemma SVG, and Apache 2.0 Material Symbols:

| Pack (`spec` prefix) | Official source | Contents & visual role |
|----------------------|-----------------|------------------------|
| `gcp-core:*` | `core-products-icons.zip` via [cloud.google.com/icons](https://cloud.google.com/icons) | **19 unique 512×512 four-color 2025 Core Product SVGs** (Vertex AI, BigQuery, GKE, Cloud Run, AlloyDB, Cloud Spanner, Cloud SQL, Cloud Storage, Compute Engine, Apigee, Looker, Security Command Center, SecOps, Mandiant, Threat Intelligence, Anthos, Hyperdisk, Distributed Cloud, AI Hypercomputer). |
| `gcp-cat:*` | `category-icons.zip` via [cloud.google.com/icons](https://cloud.google.com/icons) | **26 512×512 four-color 2025 Product Category SVGs** (Agents, AI & ML, Compute, Containers, Data Analytics, Databases, DevOps, Developer Tools, Hybrid & Multicloud, Integration Services, Management Tools, Migration, Networking, Observability, Operations, Security & Identity, Serverless, Storage, etc.). |
| `gcp-svc:*` | `google-cloud-legacy-icons.zip` via [cloud.google.com/icons](https://cloud.google.com/icons) | **216 granular 24×24 console service SVGs** covering networking, security, IAM, messaging, data, and ops services outside the 19-icon core set (VPC, Cloud Load Balancing, Cloud Armor, Cloud CDN, Private Service Connect, VPC Service Controls, Cloud Firewall Rules, Cloud NAT, Cloud DNS, Cloud Interconnect, Cloud VPN, NCC, Cloud KMS, Secret Manager, IAM, Workload Identity Pool, Cloud Logging, Cloud Monitoring, Cloud Audit Logs, Pub/Sub, Dataflow, Firestore, Cloud Build, Cloud Deploy, Artifact Registry). |
| `agy:*` | [antigravity.google/press](https://antigravity.google/press) | **Official Google Antigravity press icons** downloaded on demand: four-color (`antigravity-icon__full-color.svg`), monochrome `currentColor` (`antigravity-icon__one-color.svg`), and dark-surface white (`antigravity-icon__white.svg`). |
| `deepmind:*` | [deepmind.google/models/](https://deepmind.google/models/) | **Official Google DeepMind model SVGs** downloaded on demand (starting with `deepmind:gemma` for the Gemma open-model family). |
| `ms:*` | [Material Symbols](https://github.com/google/material-design-icons) via `fonts.gstatic.com` (Apache 2.0) | Monochrome `currentColor` glyphs (`ms:<snake_name>:<outlined|rounded|sharp>`, catalog: [fonts.google.com/icons](https://fonts.google.com/icons)) for actors, hierarchy, keys, shields, sparkles (`ms-spark`), checks, playback buttons, and UI chrome. |

### Icon selection decision matrix

Apply this priority order whenever picking an icon:

1. **2025 Core Product (`gcp-core:*`)** — first choice whenever the service is one of the 19 core products (including `#gcp-vertex` for Vertex AI / Gemini Enterprise Agent Platform).
2. **Official Product Press / Model SVG (`agy:*`, `deepmind:*`)** — use `#agy-icon` / `#agy-icon-mono` / `#agy-icon-white` when representing Google Antigravity and `#gdm-gemma` when representing Gemma open models.
3. **Legacy Console Service (`gcp-svc:*`)** — use for granular resource-level services (especially networking, security, IAM, messaging, observability, and CI/CD) where accurate service identity matters more than a generic category badge.
4. **2025 Category (`gcp-cat:*`)** — use on high-level capability overview tiles, chapter markers, or executive summaries representing a whole capability family (such as `#gcp-cat-agents` or `#gcp-cat-ai`).
5. **Material Symbols (`ms:*`)** — use for actors (users, teams), generic architectural concepts (hierarchy tree, key, lock, policy, sustainability leaf, `#ms-spark` sparkle accent for generative AI), and deck/player controls (`#ms-play`, `#ms-pause`, `#ms-replay`). Never scrape unofficial third-party Gemini logos.

## 2. Building the sprite

All commands work from any working directory (`<skill>` = folder containing `SKILL.md`).
Packs download once from official Google URLs and cache locally
(`%LOCALAPPDATA%/gcp-html-storytelling/icon-cache` on Windows or
`~/.cache/gcp-html-storytelling/icon-cache` on macOS/Linux; override with
`GCP_HTML_STORYTELLING_CACHE`).

```text
python "<skill>/scripts/build_icon_sprite.py" --help
python "<skill>/scripts/build_icon_sprite.py" search "vertex" "armor" "private service" "kms"
python "<skill>/scripts/build_icon_sprite.py" build --map "<skill>/assets/icon-map.default.json" --inject "<deck>.html" --prune
python "<skill>/scripts/build_icon_sprite.py" build --icon gcp-kms="gcp-svc:key_management_service.svg" --inject "<deck>.html"
python "<skill>/scripts/build_icon_sprite.py" list --inject "<deck>.html"
python "<skill>/scripts/build_icon_sprite.py" gallery "<deck>.html" --out icon-gallery.html
```

- `--prune` injects only the `<symbol>` IDs referenced by `<deck>.html` while preserving existing untouched symbols; add `--replace` to rebuild the sprite from scratch.
- **Offline fallback:** pass pre-downloaded official archives directly with `--zip`:
  ```text
  python "<skill>/scripts/build_icon_sprite.py" build --map "<skill>/assets/icon-map.default.json" \
    --zip gcp-core="C:\Downloads\core-products-icons.zip" \
    --zip gcp-cat="C:\Downloads\category-icons.zip" \
    --zip gcp-svc="C:\Downloads\google-cloud-legacy-icons.zip" \
    --inject "<deck>.html" --prune
  ```
- When `build` reports `~ chose X; alternatives …`, verify the selection or pin the exact suffix in a deck-local map file (for example `gcp-svc:virtual_private_cloud/virtual_private_cloud.svg`).

### What the sanitizer guarantees

Every SVG processed by `build_icon_sprite.py` is automatically sanitized without altering
official Google artwork:
- Removes `<script>`, comments, `<title>`, event handlers, and external references.
- **Inlines Illustrator `.st*` CSS class rules** from `<style>` blocks directly onto SVG elements so classes never collide across symbols on the same HTML page.
- **Prefixes every internal `id`, `clipPath`, `mask`, gradient, and `url(#…)` reference** with the symbol ID so shared IDs (`clip0`, `SVGID_1_`) cannot corrupt neighboring icons.
- Normalizes `xlink:href` to `href` and records provenance in `data-src`.
- Embeds `assets/material-symbols-LICENSE.txt` (Apache 2.0 notice) automatically whenever any `ms-*` glyph is included in the sprite.

## 3. Stable ID vocabulary

Use the stable IDs defined in `assets/icon-map.default.json` so slides can be copied
between decks without remapping:

| Domain | Stable IDs |
|--------|------------|
| **2025 Core Products (`gcp-core`)** | `gcp-vertex`, `gcp-bigquery`, `gcp-gke`, `gcp-run`, `gcp-alloydb`, `gcp-spanner`, `gcp-sql`, `gcp-storage`, `gcp-compute`, `gcp-apigee`, `gcp-looker`, `gcp-scc`, `gcp-secops`, `gcp-mandiant`, `gcp-threatintel`, `gcp-anthos`, `gcp-hyperdisk`, `gcp-distcloud`, `gcp-aihyper` |
| **2025 Categories (`gcp-cat`)** | `gcp-cat-agents`, `gcp-cat-ai`, `gcp-cat-compute`, `gcp-cat-containers`, `gcp-cat-data`, `gcp-cat-db`, `gcp-cat-devops`, `gcp-cat-devtools`, `gcp-cat-hybrid`, `gcp-cat-integration`, `gcp-cat-mgmt`, `gcp-cat-migration`, `gcp-cat-networking`, `gcp-cat-observability`, `gcp-cat-ops`, `gcp-cat-security`, `gcp-cat-serverless`, `gcp-cat-storage` |
| **Networking & Edge (`gcp-svc`)** | `gcp-vpc`, `gcp-lb`, `gcp-armor`, `gcp-cdn`, `gcp-nat`, `gcp-dns`, `gcp-router`, `gcp-fw`, `gcp-interconnect`, `gcp-vpn`, `gcp-psc`, `gcp-ncc`, `gcp-netsec`, `gcp-apigw` |
| **Security, IAM & Governance (`gcp-svc`)** | `gcp-iam`, `gcp-wif`, `gcp-iap`, `gcp-kms`, `gcp-secret`, `gcp-vpcsc`, `gcp-org`, `gcp-project`, `gcp-billing`, `gcp-assured`, `gcp-binauth`, `gcp-dlp` |
| **Observability (`gcp-svc`)** | `gcp-audit`, `gcp-logging`, `gcp-monitoring`, `gcp-trace` |
| **Data, Messaging, Serverless & CI/CD (`gcp-svc`)** | `gcp-pubsub`, `gcp-dataflow`, `gcp-dataplex`, `gcp-firestore`, `gcp-memorystore`, `gcp-bigtable`, `gcp-functions`, `gcp-workflows`, `gcp-eventarc`, `gcp-build`, `gcp-deploy`, `gcp-ar` |
| **Antigravity & DeepMind (`agy`, `deepmind`)** | `agy-icon` (`agy:antigravity-icon__full-color.svg`), `agy-icon-mono` (`agy:antigravity-icon__one-color.svg`, `currentColor`), `agy-icon-white` (`agy:antigravity-icon__white.svg`, dark surfaces), `gdm-gemma` (`deepmind:gemma`) |
| **Material Symbols (`ms-*`)** | `ms-person`, `ms-groups`, `ms-domain`, `ms-doc`, `ms-shield`, `ms-lock`, `ms-key`, `ms-check`, `ms-cancel`, `ms-warning`, `ms-info`, `ms-clock`, `ms-database`, `ms-public`, `ms-chat`, `ms-bot`, `ms-code`, `ms-payments`, `ms-speed`, `ms-hub`, `ms-search`, `ms-cloud`, `ms-lightbulb`, `ms-sync`, `ms-rocket`, `ms-trending`, `ms-build`, `ms-visibility`, `ms-settings`, `ms-eco`, `ms-policy`, `ms-layers`, `ms-account-tree`, `ms-terminal`, `ms-spark` (`ms:auto_awesome:outlined`), `ms-menu`, `ms-prev`, `ms-next`, `ms-fullscreen`, `ms-fullscreen-exit`, `ms-dark`, `ms-light`, `ms-play`, `ms-pause`, `ms-replay` |
| **Fallback** | `ph` (neutral dashed placeholder — requires visible text label) |

For deck-specific additions, copy `assets/icon-map.default.json` beside the deck rather
than mutating the bundled default map unless the ID is broadly reusable.

## 4. Naming and pack gotchas

Legacy icon filenames occasionally lag behind Google Cloud product renames. Always display
the **current official product name** on the slide regardless of the archive filename:

| Current Google Cloud product | Mapped ID & pack spec |
|------------------------------|-----------------------|
| Cloud Run functions | `gcp-run` (`gcp-core:Cloud Run`) or `gcp-functions` (`gcp-svc:cloud_functions/cloud_functions.svg`) |
| Cloud NGFW | `gcp-fw` (`gcp-svc:cloud_firewall_rules/cloud_firewall_rules.svg`) or `gcp-netsec` (`gcp-svc:network_security/network_security.svg`) |
| Secure Web Proxy | `gcp-netsec` (`gcp-svc:network_security/network_security.svg`) — label explicitly as "Secure Web Proxy" |
| VPC Service Controls | `gcp-vpcsc` (`gcp-svc:access_context_manager/access_context_manager.svg`) paired with a dashed perimeter box |
| Workload Identity Federation / BYOID Workforce Identity Federation | `gcp-wif` (`gcp-svc:workload_identity_pool/workload_identity_pool.svg`) — label explicitly as Workload or Workforce Identity Federation (BYOID) |
| Sensitive Data Protection | `gcp-dlp` (`gcp-svc:data_loss_prevention_api/data_loss_prevention_api.svg`) |
| Google Cloud Observability | Individual console icons: `gcp-logging`, `gcp-monitoring`, `gcp-audit`, `gcp-trace` (or category `gcp-cat-observability`) |
| Cross-Cloud Interconnect | `gcp-interconnect` (`gcp-svc:cloud_interconnect/cloud_interconnect.svg`) labelled "Cross-Cloud Interconnect" |
| Artifact Registry | `gcp-ar` (`gcp-svc:artifact_registry/artifact_registry.svg`) |
| Organization & Folders | `gcp-org` (`gcp-svc:administration/administration.svg`), `gcp-project` (`gcp-svc:project/project.svg`), and `ms-account-tree` for Folders/hierarchy |
| Security Command Center | `gcp-scc` (`gcp-core:Security Command Center` — included in the 2025 Core Products pack) |
| Gemini Enterprise Agent Platform & Gemini models | `gcp-vertex` (`gcp-core:Vertex AI`), `gcp-cat-agents` (`gcp-cat:Agents`), or `ms-spark` (`ms:auto_awesome:outlined`) — never scrape unofficial third-party Gemini logos |
| Google Antigravity (App, CLI, IDE extensions) | `agy-icon` (4-color light surface), `agy-icon-mono` (`currentColor`), or `agy-icon-white` (dark/solid surface) |
| Gemma Open Models (`Gemma 4`, `3n`, `MedGemma`, `ShieldGemma 2`) | `gdm-gemma` (`deepmind:gemma` — official DeepMind SVG) |

## 5. Using icons in slides

```html
<svg class="ic" aria-hidden="true"><use href="#gcp-vertex"/></svg>           <!-- HTML card / step -->
<use href="#gcp-psc" x="812" y="216" width="30" height="30"/>                <!-- inside SVG diagram -->
```

- **Standard sizes:** `40px` standalone (`.ic`), `34px` in `.ichead`, `30–36px` in diagram tiles, `20–22px` in chips, zone headers, and inline badges. Always preserve `1:1` aspect ratio (`width = height`).
- **Accessibility:** mark icons `aria-hidden="true"` and always pair every icon with visible text.
- **Color ownership:** Google Cloud product and category icons (`gcp-*`, `gcp-cat-*`), the four-color Antigravity icon (`#agy-icon`), and the DeepMind Gemma SVG (`#gdm-gemma`) keep their official palette unchanged; `#agy-icon-white` is for dark/solid surfaces; Material Symbols (`ms-*`) and `#agy-icon-mono` inherit `currentColor` (`--gcp` or `--ink`).
- Keep one consistent icon per product or concept across the entire deck.

## 6. When an icon is missing

Follow this four-step escalation order — never improvise artwork:

1. **Search all three GCP tiers and older names:** run `build_icon_sprite.py search "<term>"` across `gcp-core`, `gcp-svc`, and `gcp-cat` (checking § 4 gotchas).
2. **Use Material Symbols for generic concepts:** if the item is an actor, workflow control, folder, key, policy, or generic UI concept (not a branded Google Cloud service), pick an Apache 2.0 `ms:*` glyph with a clear text label.
3. **Use `#ph` with explicit disclosure:** if no official Google Cloud SVG exists for a brand-new or unbundled service (or offline packs are unavailable), place `#ph` (dashed neutral square) **with the exact official product name beside it** and explicitly tell the user which icon(s) are missing. `check_deck.py` warns on `#ph` so placeholders are never overlooked.
4. **Never fake artwork:** never trace or hand-draw a trademarked logo, never scrape unofficial third-party Gemini or Google logo SVGs from community icon packs, never substitute emoji or Unicode symbols, never relabel another Google Cloud product's icon as a different product, and never link remote icon URLs.

## 7. Brand Resource Center and license rules

Follow the [Google Brand Resource Center](https://about.google/brand-resource-center/guidance/),
Google Cloud Partner Marketing Hub, and [Antigravity press guidelines](https://antigravity.google/press)
for every presentation:

- **Permitted use:** unaltered official Google Cloud product/category icons, official Antigravity press icons (`agy:*`), and the official DeepMind Gemma SVG (`deepmind:gemma`) may be used strictly to represent those products in architecture diagrams, technical documentation, and educational/training decks when paired with the accurate product name.
- **Never use product icons as this skill's logo:** official Google, Antigravity, or DeepMind marks must never serve as this skill's own icon or branding.
- **No Google "G", Google Cloud lockups, or unofficial Gemini logo scrapes:** never bundle, trace, scrape, or alter the Google "G" emblem, Google Cloud wordmark lockup, or unofficial third-party Gemini logos inside the template, sprite, or slide chrome. Use plain text (`Google Cloud`) and official `#gcp-vertex`, `#gcp-cat-agents`, or `#ms-spark` where appropriate.
- **Do not alter product icons:** never recolor, crop, flip, rotate, stretch, add drop shadows to, or animate distortion on official product icons (use `#agy-icon-mono` or `#agy-icon-white` when monochrome/dark treatment is needed rather than editing `#agy-icon`).
- **No implied endorsement or trade-dress imitation:** never imply Google sponsorship, certification, or official endorsement, and never imitate Google's corporate logo or visual identity beyond clean technical diagramming.
- **No non-Google substitution:** never use a Google Cloud, Antigravity, or DeepMind icon to represent a third-party or competing cloud service.
- **Do not redistribute icon assets:** never commit downloaded Google Cloud ZIP files (`core-products-icons.zip`, `category-icons.zip`, `google-cloud-legacy-icons.zip`), Antigravity press SVGs, or DeepMind SVGs into Git repositories; fetch on demand into the local cache.
- **Preserve Apache 2.0 notice:** retain the embedded `assets/material-symbols-LICENSE.txt` attribution block whenever a deck's sprite includes Material Symbols (`ms-*`).
