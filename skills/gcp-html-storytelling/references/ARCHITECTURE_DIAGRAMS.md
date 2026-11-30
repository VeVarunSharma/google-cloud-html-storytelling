# Resource-Level Google Cloud Architecture Diagrams

How to draw Google Cloud architecture slides that answer "which project owns what,
where does compute run, how does private traffic traverse the VPC, and what perimeter
guards the data" — using **official Google Cloud SVGs** inside one crisp inline SVG.

Start from the worked examples rather than a blank canvas:

| Scenario | Worked example | Architecture slide |
|----------|----------------|--------------------|
| Enterprise Agentic AI | [Sample deck](https://github.com/VeVarunSharma/google-cloud-html-storytelling/blob/main/examples/sample-deck.html) (`examples/sample-deck.html#reference-architecture`) | Slide 8, `#reference-architecture`: Global External ALB + Cloud Armor, Shared VPC Host & Service Projects, Regional Subnets, Cloud Run / GKE, Private Service Connect, Vertex AI, and VPC Service Controls. |
| Enterprise Landing Zone | [Landing Zone story](https://github.com/VeVarunSharma/google-cloud-html-storytelling/blob/main/examples/gcp-landing-zone-story.html) (`examples/gcp-landing-zone-story.html#lz-architecture`) | Slide 3, `#lz-architecture`: Org → Folders → Projects, Shared VPC per environment, Cloud Interconnect / Cross-Cloud Interconnect, Cloud NAT, Cloud DNS, Cloud NGFW, VPC-SC, and Cloud Observability. |
| Google Antigravity & Gemini Enterprise Agent Platform | [Antigravity & Agent Platform story](https://github.com/VeVarunSharma/google-cloud-html-storytelling/blob/main/examples/antigravity-agent-platform-story.html) (`examples/antigravity-agent-platform-story.html#agy-architecture`) | Slide 3, `#agy-architecture`: Antigravity App/CLI/IDE extensions, SSO / BYOID WIF / ADC auth, Dual-PSC (Global PSC/PGA for license discovery + Regional PSC + Private Cloud DNS for `us`/`eu` inference), VPC-SC (`businessaicode` + `aiplatform`), mTLS, and Gemini Enterprise Agent Platform. |

Pair every architecture design slide with trade-off reasoning from
[Google Cloud Well-Architected](GCP_WELL_ARCHITECTED.md) and, for AI or Antigravity
deployments, [Google AI and Antigravity](GOOGLE_AI_AND_ANTIGRAVITY.md) so the diagram
shows *why* each boundary and service exists.

## Contents
1. [Fidelity levels](#1-fidelity-levels)
2. [Google Cloud container and networking grammar](#2-google-cloud-container-and-networking-grammar)
3. [Canvas, grid, and zone palette](#3-canvas-grid-and-zone-palette)
4. [Resource tiles](#4-resource-tiles)
5. [Labels](#5-labels)
6. [Connectors, pins, and legend](#6-connectors-pins-and-legend)
7. [Layout recipes](#7-layout-recipes)
8. [Google Cloud truth rules](#8-google-cloud-truth-rules)
9. [Pre-flight checklist](#9-pre-flight-checklist)

## 1. Fidelity levels

| Level | Shows | Use when |
|-------|-------|----------|
| Context | Users, the workload as one box, external systems | Opening "big picture" |
| Service | Named Google Cloud services and main data/request flows without network boundaries | Explaining product capabilities |
| **Resource** (default when asked for architecture) | Organization / Folders / Projects (Host vs Service), Global VPC, Regional Subnets with CIDRs, Availability Zones, External/Internal Load Balancers, Cloud Armor, Private Service Connect, VPC Service Controls perimeter, Cloud NGFW / Cloud NAT / Cloud DNS, IAM / WIF / KMS, Observability, numbered flows | Architecture reviews, security sign-off, landing-zone and network design |

A resource-level diagram is never a logo cloud: every icon sits inside the exact
administrative and network boundary where it deploys, and every arrow represents a real,
labeled traffic or control path.

## 2. Google Cloud container and networking grammar

Google Cloud's resource hierarchy and global software-defined networking differ
fundamentally from other clouds. Represent these boundaries accurately:

### Resource hierarchy (Organization → Folders → Projects)

- **Organization (`#gcp-org`)** is the root node tied to Cloud Identity or Google Workspace; Organization Policies and top-level IAM policies inherit downward.
- **Folders (`#ms-account-tree`)** group environments (`prod`, `non-prod`, `common`, `bootstrap`) or business units for delegated IAM and Org Policy boundaries.
- **Projects (`#gcp-project`)** are the mandatory billing, quota, API-enablement, and IAM trust boundary. Every deployed Google Cloud resource belongs to exactly one project.
- **Shared VPC Host Project vs Service Projects:** always label these separately when using Shared VPC:
  - The **Host Project** owns the Global VPC, regional subnets, Cloud NGFW / VPC firewall policies, Cloud Router, Cloud NAT, Cloud Interconnect attachments, and private Cloud DNS zones.
  - **Service Projects** attach to the Host Project and own workload compute (Cloud Run, GKE clusters, Compute Engine VMs) whose network interfaces draw IPs from shared subnets.

### Global VPC, Regional Subnets, and Availability Zones

- **VPC networks (`#gcp-vpc`) are global** in Google Cloud — a single VPC spans all regions without VPC-to-VPC peering between regions. Never draw a VPC trapped inside a single region box unless explicitly illustrating a regional-routing-mode detail.
- **Subnets are regional** (use custom-mode subnets with explicit RFC 1918 CIDRs, e.g., `snet-us-central1-app · 10.10.0.0/20`, noting Private Google Access where enabled). A subnet spans all zones within its region.
- **Compute instances and zonal replicas** sit inside **Availability Zones** (`us-central1-a`, `us-central1-b`, `us-central1-c`) inside the regional subnet or regional GKE/Cloud Run band.

### Ingress, private connectivity, and security boundaries

| Boundary or service | Canonical icon | Architectural meaning |
|---------------------|----------------|-----------------------|
| Global / Regional External Application Load Balancer | `#gcp-lb` | Anycast global edge or regional Envoy-based L7 ingress |
| Cloud Armor & Cloud CDN | `#gcp-armor`, `#gcp-cdn` | Edge WAF, DDoS protection, rate limiting, and caching attached to Load Balancing |
| Private Service Connect (PSC) | `#gcp-psc` | Private IP connectivity without VPC peering: **PSC endpoints** (consumer forwarding rule to Google APIs or published services), **PSC backends** (via Load Balancer), or **PSC interfaces** (NIC in consumer VPC for managed producers). For regional `us`/`eu` Google AI & Antigravity endpoints (`*.<location>.rep.googleapis.com`), pair a **Global PSC/PGA endpoint** (`*.googleapis.com`) with a **Regional PSC endpoint + Private Cloud DNS zone** (`#gcp-dns`). |
| VPC Service Controls (VPC-SC) | `#gcp-vpcsc` | Dashed **service perimeter** enclosing protected projects and Google-managed APIs (Vertex AI, BigQuery, Cloud Storage, Secret Manager; for Antigravity, include **both** `businessaicode.googleapis.com` and `aiplatform.googleapis.com`) to mitigate data exfiltration — distinct from packet firewall rules |
| Cloud NGFW & Secure Web Proxy | `#gcp-fw`, `#gcp-netsec` | L3–L7 firewall policies, IDS/IPS inspection, and explicit URL/FQDN egress proxy |
| Cloud NAT | `#gcp-nat` | Managed stateless outbound internet access for private workloads without external IPs |
| Hybrid & Multicloud links | `#gcp-interconnect`, `#gcp-vpn`, `#gcp-ncc`, `#gcp-dns` | Dedicated/Partner Interconnect, Cross-Cloud Interconnect, HA Cloud VPN, Network Connectivity Center hub, and Cloud DNS private/forwarding zones |
| Identity, keys, and governance | `#gcp-iam`, `#gcp-wif`, `#gcp-kms`, `#gcp-secret`, `#gcp-scc`, `#gcp-logging`, `#gcp-monitoring`, `#gcp-audit` | IAM Allow/Deny policies, Workload Identity Federation (keyless short-lived tokens), CMEK encryption keys, secrets, posture/threat findings, and observability/audit streams |

### Container markup reference

| Boundary | SVG container | Label convention |
|----------|---------------|------------------|
| Organization | `rect.box.zone` (subtle border) + `#gcp-org` 22px | `text.t2` `"GOOGLE CLOUD ORGANIZATION"` |
| Folder | `rect.box.zone` (dashed) + `#ms-account-tree` 20px | `text.t2` `"FOLDER · PRODUCTION"` |
| Shared VPC Host Project | `rect.box.zone2` (blue tint) + `#gcp-project` 22px | `text.t2` `"HOST PROJECT · PRJ-NET-PROD"` |
| Service Project | `rect.box.zone` + `#gcp-project` 22px | `text.t2` `"SERVICE PROJECT · PRJ-AI-APP"` |
| Global VPC | `rect.box.zone2` + `#gcp-vpc` 22px | `text.t2` `"GLOBAL VPC · VPC-PROD (CUSTOM MODE)"` |
| Regional Subnet | `rect.box.sub` (fine dashed) | `text.lbl.mono` `"us-central1 · snet-app (10.10.0.0/20)"` |
| VPC Service Controls Perimeter | `rect.box.warnz` (dashed amber/red outline) + `#gcp-vpcsc` 22px | `text.t2` `"VPC SERVICE CONTROLS PERIMETER"` |
| Google-Managed APIs / Data | `rect.box.zone2` or green-tinted zone | `text.t2` `"GOOGLE-MANAGED SERVICES · PSC ONLY"` |
| On-Premises / Other Cloud | `rect.box.grey` | `text.t2` `"ON-PREMISES"` or `"OTHER CLOUD"` |

Nest strictly: tiles inside Availability Zones / Regional Subnets inside a Global VPC
(or attached via Shared VPC) inside Projects inside Folders inside the Organization.
Radii: outer zones `16`, subnets `12`, resource tiles `10`.

## 3. Canvas, grid, and zone palette

```html
<div class="dia-wrap rv" style="--i:2">
  <svg class="dia" viewBox="0 0 1312 548" role="img"
       aria-label="Users reach Cloud Run agents through Global External ALB and Cloud Armor, calling Vertex AI and BigQuery over Private Service Connect inside a VPC Service Controls perimeter.">
    <defs>
      <marker id="ra-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
        <path d="M0 0 10 5 0 10z" class="arrowhead strong"/>
      </marker>
    </defs>
    <!-- zones wrapped in <g class="g-rv" style="--i:n"> -->
  </svg>
</div>
<div class="legend rv" style="--i:3;--cols:6">…</div>
```

- **Full-width canvas:** `viewBox="0 0 1312 548"` with a compact `h2` and a `.legend` row below. Split-column diagrams target roughly `800 × 520`. Draw in viewBox units = 1440×810 stage pixels.
- **Grid & gutters:** snap coordinates to a `2px` grid; keep `12–16px` inner padding inside every container and **`24px` gutters** between columns so orthogonal connectors and numbered pins never clip tiles.
- **Unique `<defs>` IDs:** prefix every marker, pattern, and gradient with a slide code (`ra-arr`, `lz-arr`, `wf-arr`).
- **Progressive reveal:** wrap each logical zone in `<g class="g-rv" style="--i:n">`.

### Official Google Cloud zone tint palette

Calibrated to Google Cloud Architecture Center diagrams (all mapped via Cloud Daylight
and Cloud Night CSS tokens):

| Zone role | Cloud Daylight reference tint / visual treatment | CSS class |
|-----------|--------------------------------------------------|-----------|
| Organization / outer administrative scope | `#f8f9fa` paper surface / dashed `--gcp-line` outline | `.box.zone` |
| Shared VPC / Global VPC / Google Cloud network | `#e8f0fe`-family soft blue tint (`--gcp-softer`) / `--gcp-line` border | `.box.zone2` |
| Regional subnet / compute band | `#ffffff` surface (or `#e6f4ea` soft green tint when highlighting verified/managed data groups via `--ok-soft`) / fine dashed `--gcp-line` border | `.box.sub` |
| On-premises / external cloud / neutral group | `#f1f3f4` neutral (`--surface-2`) / `--line` border | `.box.grey` |
| VPC-SC perimeter / egress warning / exception | `#feefc3` amber tint (`--warn-mark` mix) / dashed amber outline (or `#fce8e6` / `--bad-soft` for strict risk perimeters) | `.box.warnz` |

### Sizing without empty bands

An SVG preserves its aspect ratio and centers inside its box. Always crop the `viewBox`
tightly to the actual drawing, then pick the matching wrapper:

| Diagram shape | Markup | Result |
|---------------|--------|--------|
| Full-height reference architecture | `<div class="dia-wrap"><svg class="dia" …>` | Scales smoothly to fill leftover slide height |
| Wide strip or diagram with cards/tables below | `<div class="fill"><svg class="dia w" …>…below…</svg></div>` | Full width at natural height, centered vertically as one balanced group |
| Diagram inside a `.split` column | `<div class="stack"><svg class="dia w" …></div>` | Column width at natural height |

If `render_check.py` reports a `bands` warning, tighten the `viewBox`, switch to
`svg.dia.w` inside `.fill`, or rebalance the visual height.

## 4. Resource tiles

| Tile variant | Geometry (viewBox units) | Icon | Text placement |
|--------------|--------------------------|------|----------------|
| Standard row tile | `w 188–212 × h 52`, `rx 10` | `30px` at `(x+10, y+11)` | Title `12.5px/600` at `(x+48, y+22)`; sublabel `.lbl` at `(x+48, y+40)` |
| Tall row tile | `w 188–212 × h 84–100`, `rx 10` | `28–32px` | Title + sublabel + third `.lbl` line at `y+70` |
| Square tile (PSC / API row) | `78 × 78`, `rx 10`, step `86px` | `36px` at `(x+21, y+10)` | Centered `.c` label at `y+64`, `11.5px` |
| Container header | — | `22px` | `12.5px/600` uppercase header |
| Mini policy / security badge | — | `20px` | IAM, KMS, NGFW, or Logging note badge |

Highlight the primary hero workload with `.box.hl`; leave supporting services as `.box`.
Use one consistent icon per service across the entire deck. Always match the icon to the
deployed service — for example `#gcp-apigee` for Apigee API Management, `#gcp-lb` +
`#gcp-armor` for Global External ALB with Cloud Armor, and `#gcp-psc` for Private Service
Connect endpoints or interfaces.

## 5. Labels

- Use **current official Google Cloud product names** on first mention: Gemini Enterprise
  Agent Platform, Vertex AI, Agent Development Kit (ADK), Agent Runtime, Agent Registry,
  Agent Gateway, Model Armor, Model Garden, Google Antigravity (App, CLI, IDE extensions),
  Cloud Run, Google Kubernetes Engine (GKE), Cloud Load Balancing, Cloud Armor, Cloud CDN,
  Private Service Connect, VPC Service Controls, Cloud NGFW, Secure Web Proxy, Cloud NAT,
  Cloud DNS, Cloud Interconnect, Cross-Cloud Interconnect, Cloud VPN, Network Connectivity
  Center, Workload Identity Federation, Workforce Identity Federation (BYOID), Cloud KMS,
  Secret Manager, Security Command Center, Cloud Logging, Cloud Monitoring, Cloud Audit
  Logs, BigQuery, AlloyDB for PostgreSQL, Cloud Spanner, Cloud SQL, Cloud Storage.
- Write sublabels for the **role in this architecture** (`"WAF & rate limits"`,
  `"PSC endpoint · 10.10.4.8"`, `"CMEK key ring"`), not marketing slogans.
- **Fit check before drawing:** `width ≈ characters × 0.58 × font-size` (`0.62` for
  semibold). A `196`-wide tile with a `48px` text indent fits ~19 semibold chars at
  `12.5px` or ~22 regular chars at `11.5px`. Shorten copy or use a tall tile rather than
  shrinking text below `11.5px`.
- Put subnet names, CIDRs, project IDs, and IAM roles in monospace:
  `<text class="lbl mono">snet-us-central1-app · 10.10.0.0/20</text>`.
- Place zone-wide guarantees (`"Private Google Access · no external VM IPs"`) on one
  `.lbl` line along the bottom of the zone.

## 6. Connectors, pins, and legend

| Meaning | Class | Marker |
|---------|-------|--------|
| Request or data path (animated) | `path.flow` | `arrowhead strong` |
| Control plane, IAM, CI/CD, telemetry | `path.ln` | `arrowhead` |
| Shared VPC attachment, peering, DNS resolution | `path.ln.thin` + `stroke-dasharray="4 4"` | none |
| Internet egress or risk path | `path.flow.warn` | `arrowhead warn` |
| AI inference / model path (optional accent) | `path.flow.ai` | `arrowhead ai` |
| Data-movement pipeline (optional accent) | `path.flow.teal` | `arrowhead teal` |

- **Orthogonal paths only:** `M x y H x V y`. Route exclusively through `24px` gutters —
  never across text, icons, or tiles. Stop paths ~3px short of target edges so arrowheads
  kiss the border cleanly.
- **Line pills:** wrap short connector labels in `<g class="pill"><rect rx="11"/><text>HTTPS · mTLS</text></g>`
  (`.pill.warn` for outbound internet egress). Pills are recognized cleanly by `render_check.py`.
- **Numbered pins:** `circle.pin` (`r="11"`) + `text.pin-t` in reading order (`1`–`7` max),
  each explained in the `.legend` row directly underneath (`--cols` matching the pin count).
- Include a connector-style key whenever two or more line classes appear.

## 7. Layout recipes

### Shared VPC + PSC + VPC-SC (Agentic AI reference)

Left-to-right flow across `0–1312`:
1. **Callers & Edge (`0–188`):** Users (`#ms-groups`) → Global External ALB (`#gcp-lb`) + Cloud Armor (`#gcp-armor`) + Cloud CDN (`#gcp-cdn`).
2. **Shared VPC Host & Service Projects (`212–860`):** Global VPC (`#gcp-vpc`) spanning `us-central1` regional subnets (`snet-app`, `snet-psc`, `snet-proxy`), Cloud Run (`#gcp-run`) / GKE (`#gcp-gke`) in Service Project across `us-central1-a/b/c`, Cloud NGFW (`#gcp-fw`), Cloud NAT (`#gcp-nat` amber egress), Cloud DNS (`#gcp-dns`), and PSC endpoints (`#gcp-psc`).
3. **Protected Google-Managed Services (`884–1312`):** Dashed **VPC Service Controls perimeter (`#gcp-vpcsc`)** enclosing Vertex AI (`#gcp-vertex`), BigQuery (`#gcp-bigquery`), AlloyDB (`#gcp-alloydb`), Cloud Storage (`#gcp-storage`), Cloud KMS (`#gcp-kms`), and Secret Manager (`#gcp-secret`).
4. **Cross-cutting Governance strip (bottom):** IAM + Workload Identity Federation (`#gcp-iam`, `#gcp-wif`), Security Command Center (`#gcp-scc`), Cloud Logging/Monitoring/Audit Logs (`#gcp-logging`, `#gcp-monitoring`, `#gcp-audit`).

### Enterprise Landing Zone (Resource Hierarchy + Networking)

Left (`0–380`): Resource Manager tree (`#gcp-org` → Folders: `fldr-bootstrap`, `fldr-common`, `fldr-prod`, `fldr-nonprod` → Host & Service `#gcp-project` tiles with Org Policies).
Center (`404–960`): Shared VPC Host Project per environment, Regional Subnets, Cloud NGFW, Cloud NAT, Private Service Connect, and Network Connectivity Center (`#gcp-ncc`) linking Dedicated/Partner Interconnect (`#gcp-interconnect`) and HA Cloud VPN (`#gcp-vpn`).
Right (`984–1312`): Central Security & Observability projects (`#gcp-scc`, `#gcp-kms`, `#gcp-logging`, `#gcp-monitoring`, `#gcp-audit`) and VPC-SC perimeter.

### Google Antigravity to Gemini Enterprise Agent Platform (Dual-PSC + VPC-SC)

Left-to-right flow across `0–1312` (worked example: `examples/antigravity-agent-platform-story.html#agy-architecture`):
1. **Developer Surfaces & Identity (`0–248`):** Antigravity App (`#agy-icon`), Antigravity CLI (`agy`, `#ms-terminal`), and IDE extensions (`#ms-code`: VS Code, Visual Studio, JetBrains, Zed, Xcode, Eclipse) running inside OS terminal sandboxes (`seatbelt` / `bubblewrap`), authenticating via Cloud SSO, BYOID Workforce Identity Federation (`#gcp-wif`), or ADC (`AGY_ADC_AUTH=true`).
2. **Enterprise Shared VPC & Dual-PSC (`272–836`):** Global VPC (`#gcp-vpc`) routing TWO separate private paths:
   - **Global PSC / PGA (`#gcp-psc`):** `businessaicode.googleapis.com` and `cloudcode-pa.googleapis.com` (license discovery & catalog under single-level `*.googleapis.com` wildcard cert).
   - **Regional PSC + Private Cloud DNS (`#gcp-psc`, `#gcp-dns`):** `businessaicode.<us|eu>.rep.googleapis.com` and `aiplatform.<us|eu>.rep.googleapis.com` (regional model inference matching multi-level `*.<location>.rep.googleapis.com` cert), with optional mTLS (`*.mtls.googleapis.com`).
3. **VPC-SC Perimeter & Agent Platform (`860–1312`):** Dashed **VPC Service Controls perimeter (`#gcp-vpcsc`)** explicitly enclosing **both** `businessaicode.googleapis.com` and `aiplatform.googleapis.com`, guarding Agent Gateway + Model Armor (`#gcp-cat-agents`), first-party Gemini 4 / 3.8 models (`#gcp-vertex`, `#ms-spark`), optional admin-enabled Partner MaaS (`global`/`us`/`eu`), Agent Registry/Memory/Evaluation, and Request/Response + Cloud Audit Logs (`#gcp-audit`, `#gcp-logging`).

### Identity and Workload Identity Federation

External IdP or CI/CD runner (left) → Workload Identity Pool & Provider (`#gcp-wif`) →
IAM Allow/Deny policies (`#gcp-iam`) issuing short-lived federated tokens → Service
Account impersonation → least-privilege access to target GCP APIs (right), explicitly
noting **zero exported service account JSON keys**.

## 8. Google Cloud truth rules

- **VPC scope:** a VPC is global and subnets are regional. Never draw regional VPCs or single-zone subnets.
- **Shared VPC ownership:** network resources live in the Host Project; workload compute lives in Service Projects.
- **VPC-SC vs Firewall:** VPC Service Controls blocks unauthorized API data exfiltration across project/service perimeters; Cloud NGFW / VPC firewall rules filter L3–L7 network packets. Never conflate them.
- **Private Service Connect vs Private Google Access:** draw PSC when using dedicated consumer VPC private IPs (forwarding rules or PSC interfaces) for Google APIs or producer services; label Private Google Access when private VMs reach Google API VIPs (`private.googleapis.com` / `restricted.googleapis.com`) without a consumer forwarding rule.
- **Dual-PSC for `us`/`eu` regional Google AI & Antigravity endpoints:** never draw a single global PSC or PGA endpoint serving `businessaicode.<us|eu>.rep.googleapis.com` or `aiplatform.<us|eu>.rep.googleapis.com`. Global endpoints present a single-level `*.googleapis.com` wildcard certificate that does not match multi-level `*.<location>.rep.googleapis.com` endpoints — always show both a global PSC/PGA path (discovery) and a regional PSC + Private Cloud DNS path (regional inference).
- **Antigravity VPC-SC & surface truth:** a VPC-SC perimeter for Antigravity MUST include both `businessaicode.googleapis.com` and `aiplatform.googleapis.com`. Never draw standalone Antigravity IDE inside a Gemini Enterprise deployment, and never draw legacy Gemini Code Assist extensions calling partner models.
- **No self-configuring magic:** never imply automatic CMEK encryption, automatic multi-region failover, or automatic DLP unless the configured control (Cloud KMS key, Spanner multi-region / Load Balancer failover, Sensitive Data Protection inspection) is drawn and verified in live docs.
- **Proposed vs current:** mark unbuilt target architectures **Proposed** in the slide eyebrow.
- **Attribution:** when adapting a Google Cloud Architecture Center blueprint, cite the exact page in `.src` and state what changed.

## 9. Pre-flight checklist

1. Every icon is official and present in the inline sprite (`check_deck.py` reports 0 missing IDs).
2. Every resource sits inside its real Google Cloud boundary (Org/Folder/Project, Global VPC, Regional Subnet, Zone, or Google-managed API / VPC-SC perimeter).
3. Every arrow has an explicit direction, connector class, and pin explained in `.legend`.
4. Zero label spills, zero connector-over-text/icon crossings, and zero icon-over-text collisions (`render_check.py` reports 0 `spills`, `crossings`, and `iconText`).
5. Diagram text stays ≥ `11.5px` at stage size and remains legible at `1366×768`.
6. `<svg>` includes `role="img"` and a clear `aria-label` summarizing the flow.
7. Because phones scale `1312px` diagrams down for overview (with pinch-zoom), every diagram slide also includes a `.legend`, bullet list, or summary table below it so `render_check.py` raises no `phoneWarn`.
