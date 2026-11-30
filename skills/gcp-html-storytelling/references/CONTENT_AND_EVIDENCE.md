# Content, Evidence, and Google Cloud Launch Stages

How to turn notes, design specs, or customer questions into a focused, story-shaped
presentation where every claim traces back to live official Google Cloud documentation.
Visual polish never rescues an inaccurate launch stage, an outdated service name, or an
unsourced quota.

## Contents
1. [Story arc](#1-story-arc)
2. [Writing on slides](#2-writing-on-slides)
3. [Evidence standard and launch stages](#3-evidence-standard-and-launch-stages)
4. [Research workflow](#4-research-workflow)
5. [Customer-safe content](#5-customer-safe-content)
6. [Storyboard format](#6-storyboard-format)

## 1. Story arc

Use this default arc for an architecture or executive briefing (adapt to the brief; never
manufacture empty chapters):

1. **Opening** — cover with topic-specific original visual; "whole story at a glance" (journey track or context overview).
2. **The problem or question** — the audience's current challenge or decision, in clean public wording.
3. **Chapters** — one per theme, ordered exactly like the overview (for Google Cloud platform stories: Foundations → Build → Connect → Govern → Operate → Cost).
4. **Reference architecture** — resource-level Google Cloud topology showing Org/Folders/Projects, Global VPC, Regional Subnets, Private Service Connect, and VPC Service Controls.
5. **Decision support** — comparison table, deployment archetype matrix, or decision tree stating trade-offs plainly.
6. **Recommendation and next steps** — phased delivery track, explicit decisions needed, and owners.
7. **References** — every source grouped by chapter with the verification date stamp.

**Deck sizing:** target 8–15 slides for a 30–45 minute briefing (more only when asked for
a deep workshop). For short decks (**≤ 8 slides**), skip chapter opener slides and use
`data-chapter` solely to segment the bottom progress bar: cover → big picture → 3–5
content slides → references, folding next steps into the final content slide.

When revising or merging an existing deck, keep existing slide IDs and order unless asked,
and insert new answers adjacent to related slides.

## 2. Writing on slides

- **Headline = the takeaway**, written in sentence case with one bold phrase:
  `"Private Service Connect eliminates public IPs for Vertex AI"`, not `"Private Service Connect"`.
- **Eyebrow** = `Chapter · topic`. **Lede** ≤ 2 concise sentences.
- **Density:** cards ≤ 18 words, sequence steps = one sentence, bullets ≤ 12 words (`3–5` bullets max).
- Use concrete nouns, official Google Cloud service names, numbers with units, and active voice (`you`/`your` for the audience).
- **Banned hype words:** `revolutionary`, `seamless`, `unlock`, `empower`, `game-changer`, `cutting-edge`, `leverage` (as a verb), `robust`, `best-in-class`, `synergy`.
- Never put speaker notes, meeting chatter, or `"as discussed"` on slides.
- Expand acronyms on first use per chapter (`PSC = Private Service Connect`, `VPC-SC = VPC Service Controls`, `CMEK = customer-managed encryption keys`, `WIF = Workload Identity Federation`).

## 3. Evidence standard and launch stages

| Standard | Rule |
|----------|------|
| **Official sources first** | Prefer `docs.cloud.google.com`, `cloud.google.com` (including pricing and SLAs), `antigravity.google/docs`, and `deepmind.google/models/` (plus model cards), alongside `cloud.google.com/blog` and official Google Cloud repositories (`github.com/GoogleCloudPlatform`, `github.com/google/skills`). Cite each third-party tool's own official docs for non-Google components. |
| **Live fetch with `.md.txt` and `.md`** | Google Cloud, AI model, and Antigravity docs change weekly; always fetch live rather than relying on memory. **Pro tip:** most `docs.cloud.google.com` pages serve noise-free raw Markdown when you append `.md.txt` (e.g., `https://docs.cloud.google.com/architecture/landing-zones.md.txt`, `https://docs.cloud.google.com/gemini-enterprise-agent-platform/overview.md.txt`, `https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/google-models.md.txt`), and `antigravity.google/docs` supports `.md` (`https://antigravity.google/docs/enterprise.md`). Use raw Markdown endpoints during research, and link the clean human-readable HTML URL in `.src` slide footers. |
| **Live AI model catalog rule** | Never cite Gemini, Gemma, Veo, Lyria, Nano Banana, Gemini Omni, Genie, Robotics, or Partner MaaS (`Claude`, Mistral, Meta Muse, Grok) model IDs, thinking levels, launch stages, or regional residency from memory. Always verify live against `google-models.md.txt`, `use-partner-models.md.txt`, `deepmind.google/models/`, and `antigravity.google/docs/enterprise.md` (see [Google AI and Antigravity § 2](GOOGLE_AI_AND_ANTIGRAVITY.md#2-live-model-catalog-verification-rule)). |
| **Launch stages verbatim** | Follow [Google Cloud Product Launch Stages](https://cloud.google.com/products#product-launch-stages) strictly as printed on the live doc page (see table below). Never guess `GA` for an unlabelled feature. |
| **Date-stamp** | Place `Verified against official Google Cloud documentation · <date>` in `.stamp` on `#references` and record the month/year in `.title-meta`. |
| **Footer per slide** | Every content slide requires `<div class="src"><b>Sources</b><a href="…">Exact page title</a> · …</div>` with 1–3 links backing its claims (`data-nosource` only on pure opinion/roadmap/scenario slides). |
| **Numbers & pricing** | Quotas, SLAs, regional availability, and pricing must come from today's official page with its date; link the [Google Cloud Pricing Calculator](https://cloud.google.com/products/calculator) for estimates. Never invent figures. |
| **Unknowns** | If official docs do not confirm a detail, write `"Not documented as of <date>"` rather than speculating. |
| **Doc conflicts** | When two official pages disagree (e.g., one shows `Preview` and another omits a badge), note the discrepancy on the claiming slide in `.callout.warn`, apply the more cautious reading (`Preview`), and cite both URLs in `.src`. |

### Official Google Cloud launch stages

Copy the stage label **exactly** as displayed on the live page (`https://cloud.google.com/products#product-launch-stages`):

| Official stage | Tag class | Meaning & SLA posture |
|----------------|-----------|-----------------------|
| **Preview** | `.tag.pv` | Ready for customer testing; may be incomplete; **no SLA or technical support commitment**; intended for test environments unless explicitly stated otherwise. |
| **General Availability (GA)** | `.tag.ga` | Production-ready and covered by an applicable Google Cloud SLA. Use `.tag.ga` only when the live page explicitly says GA (or an official release note confirms GA); leave unlabelled released features untagged. |
| **Deprecated** | `.tag.no` | Scheduled for shutdown/removal under the Google Cloud Platform Terms of Service discontinuation policy. |
| **Legacy (`Early access`, `Alpha`, `Beta`)** | `.tag.pv` (preserve exact wording) | Rare legacy designations; no production SLA or support obligation unless governed by explicit program terms. |

Run `scripts/check_deck.py "<deck>.html" --links` before delivery to confirm every URL
resolves cleanly and does not redirect to an archived or retired page.

## 4. Research workflow

Research directly when the presentation spans one or two Google Cloud product areas
(roughly ≤ 15 facts). For broader multi-pillar or landing-zone briefings, dispatch bounded
parallel research subagents (one per product area or pillar), then merge into a single
session fact table. If you are already running as a subagent without delegation, perform
the same verification directly.

### Bounded research prompt template

```text
Context: I am building a customer-facing Google Cloud presentation answering: "<question, paraphrased, no names>".
Today's date is <YYYY-MM-DD>. Documentation and AI model catalogs change continuously: fetch live official pages; do NOT rely on memory.
Bounded objective: VERIFY (or correct) these facts using OFFICIAL Google sources only
(docs.cloud.google.com — append .md.txt for clean Markdown; antigravity.google/docs — append .md; deepmind.google/models/; and cloud.google.com):
  1. <fact to verify>
  2. <fact to verify>
For EVERY fact return:
  - verdict: confirmed | corrected | not documented
  - exact technical wording and constraints (model IDs, regions, tiers, quotas, prerequisites)
  - official launch stage verbatim from the live page (Preview, General Availability, Deprecated, allowlist, legacy Alpha/Beta, or unlabelled)
  - clean human-readable source URL and exact page title
Flag any disagreement across pages. Do not draft slides. Stop once all facts are verified.
```

Maintain one compact session fact table (`fact | launch stage | caveats | official URL | verified date`)
and build slides strictly from verified rows. Read every user-supplied PDF, transcript,
diagram, or deck first, treating them as leads to verify rather than authoritative quotes.

## 5. Customer-safe content

- **Zero personal data:** omit individual names, email addresses, internal usernames, or meeting attendee lists.
- **Organization names:** include a real customer name only when the user explicitly requests a deck prepared for that customer. Otherwise write for a neutral enterprise audience or use Google Cloud's standard fictional companies (**Cymbal Bank**, **Cymbal Retail**, **Cymbal Health**, **Cymbal Air**, **Cymbal Superstore**).
- **Zero internal links or confidential material:** never embed links to `docs.google.com`, `drive.google.com`, `mail.google.com`, `meet.google.com`, `chat.google.com`, `sharepoint.com`, `teams.microsoft.com`, internal wikis, NDA roadmaps, unpublished features, or private account billing/project IDs.
- **Illustrative personas:** identify speakers strictly by job role (`"Platform engineering lead"`) accompanied by `"Illustrative persona"`.
- **Screenshots:** include only user-supplied screenshots verified free of private data; label recreated UI mockups as illustrative.
- **Preserve subject matter:** stripping provenance never removes the public Google Cloud technology being discussed.

## 6. Storyboard format

Before editing HTML, write a storyboard table in the session workspace and verify full
coverage of the prompt:

```text
| # | id | chapter | headline (takeaway) | pattern | visual / icons | official sources | answers Q# |
|---|----|---------|---------------------|---------|----------------|------------------|------------|
| 1 | welcome | Opening | Private, governed agents on Google Cloud | Title + orbit | gcp-vertex, gcp-run, gcp-vpcsc | — | — |
| 2 | big-picture | Opening | Five foundation moves take agents to production | Track (5 stops) | gcp-org, gcp-vpc, gcp-vertex, gcp-scc, gcp-monitoring | Landing zones overview | all |
| 8 | reference-architecture | Architecture | Shared VPC, PSC, and VPC-SC keep inference off the public internet | Resource diagram | gcp-lb, gcp-armor, gcp-vpc, gcp-run, gcp-psc, gcp-vertex, gcp-vpcsc | Shared VPC; PSC; VPC-SC | Q2, Q3 |
```

Confirm before writing markup: every requested topic and question maps to a slide, every
content slide has verified official sources (or an explicit `data-nosource` reason), and
chapter order matches the overview slide.
