# Google Cloud Well-Architected Framework and Deployment Archetypes

Use the [Google Cloud Well-Architected Framework](https://docs.cloud.google.com/architecture/framework)
and [Deployment Archetypes](https://docs.cloud.google.com/architecture/deployment-archetypes)
to explain **why a Google Cloud architecture makes specific trade-offs**, not just which
services appear on a slide. The framework provides design principles and recommendations
— never present it as a compliance certification or invent numerical assessment scores.

## Contents
1. [Core principles](#1-core-principles)
2. [The six pillars](#2-the-six-pillars)
3. [Cross-pillar perspectives](#3-cross-pillar-perspectives)
4. [Official companion assessment skills](#4-official-companion-assessment-skills)
5. [Six deployment archetypes](#5-six-deployment-archetypes)
6. [Turning recommendations into slides](#6-turning-recommendations-into-slides)

## 1. Core principles

Review the framework's five foundational principles before drilling into individual pillars
(`https://docs.cloud.google.com/architecture/framework.md.txt`):

| Core principle | Design implication for slides |
|----------------|-------------------------------|
| **Design for change** | Favor small, incremental releases with fast feedback; measure delivery speed and stability with [DORA's four keys](https://dora.dev/guides/dora-metrics-four-keys/) (deployment frequency, lead time, change fail rate, failed deployment recovery time). |
| **Document your architecture** | Maintain clear, living architecture documentation and decision history — DORA research links documentation quality directly to organizational performance. |
| **Simplify and use fully managed services** | Prefer managed services (Cloud Run, Vertex AI, BigQuery, Cloud SQL, AlloyDB, Cloud Spanner) over self-managed infrastructure to cut operational toil; start simple and iterate from an MVP. |
| **Decouple your architecture** | Break monoliths into loosely coupled components (via Pub/Sub, Eventarc, APIs) so teams can upgrade, secure, monitor, scale, and tune cost per subsystem independently. |
| **Use a stateless architecture** | Externalize session and application state to managed stores (Firestore, Memorystore, Cloud Storage, Cloud Spanner, AlloyDB) so compute scales quickly and recovers cleanly from hard restarts. |

## 2. The six pillars

Fetch the live `.md.txt` page for any pillar you cite before authoring recommendations.

| Pillar | Questions to ask | Concrete diagram & slide evidence |
|--------|------------------|-----------------------------------|
| [Operational excellence](https://docs.cloud.google.com/architecture/framework/operational-excellence) | How are changes tested, rolled out, and rolled back? Who observes SLOs and responds to incidents? | Infrastructure as Code (Terraform), GitOps pipelines (`#gcp-build`, `#gcp-deploy`), Cloud Observability (`#gcp-logging`, `#gcp-monitoring`), SLO burn alerts, runbooks, DORA metrics (only when measured). |
| [Security, privacy, and compliance](https://docs.cloud.google.com/architecture/framework/security) | Where are the trust and data-exfiltration boundaries? How are identities, keys, and secrets governed? | Org Policies, least-privilege IAM, Workload Identity Federation (`#gcp-wif`), VPC Service Controls (`#gcp-vpcsc`), Cloud Armor (`#gcp-armor`), Cloud NGFW (`#gcp-fw`), CMEK via Cloud KMS (`#gcp-kms`), Secret Manager (`#gcp-secret`), Security Command Center (`#gcp-scc`), Cloud Audit Logs (`#gcp-audit`). |
| [Reliability](https://docs.cloud.google.com/architecture/framework/reliability) | What failure domains must the workload survive? What are realistic SLOs, RTO, and RPO? | Explicit deployment archetype (regional/multi-regional/global), multi-zone compute, regional/global load balancing, automated health checks, tested backup/DR restore path, graceful degradation. |
| [Cost optimization](https://docs.cloud.google.com/architecture/framework/cost-optimization) | How are costs attributed and bounded? Are compute, storage, and cross-region transfer right-sized? | Project/label chargeback, Cloud Billing export to BigQuery, scale-to-zero Cloud Run, GKE Autopilot / Spot VMs, Committed Use Discounts (CUDs), Cloud Storage lifecycle rules, explicit cross-region egress trade-offs. |
| [Performance optimization](https://docs.cloud.google.com/architecture/framework/performance-optimization) | Where are latency or throughput bottlenecks? Do compute, network tier, caching, and data stores fit the traffic profile? | Right-sized compute/accelerators (GPUs/TPUs), Premium vs Standard Network Tier, Cloud CDN (`#gcp-cdn`), Memorystore caching, read replicas/indexing, load-testing benchmarks (only when sourced). |
| [Sustainability](https://docs.cloud.google.com/architecture/framework/sustainability) | Does the topology minimize carbon footprint and idle hardware waste? | Low-carbon region selection (Carbon Free Energy %), Cloud Billing Carbon Footprint monitoring, high compute utilization and autoscaling/scale-to-zero, deleting stale data/snapshots, efficient modern machine families. |

Review all six pillars during discovery, then feature only the pillars that drive real
decisions in the deck. Never paste a generic six-box checklist onto every slide.

## 3. Cross-pillar perspectives

A *perspective* reframes pillar recommendations for a specialized technology or regulated
sector:

- **[AI and ML perspective](https://docs.cloud.google.com/architecture/framework/perspectives/ai-ml)** —
  Covers Operational Excellence (MLOps, automated model evaluation, Vertex AI Model
  Registry, drift/grounding telemetry), Security (prompt-injection defenses, least-privilege
  RAG retrieval, VPC Service Controls around Vertex AI, CMEK encryption), Reliability
  (quota management, Provisioned Throughput, multi-region fallback), Cost Optimization
  (matching model tier to task complexity, context caching, batch prediction, accelerator
  utilization), and Performance Optimization (streaming inference, vector index tuning,
  latency budgets).
- **[Financial services perspective](https://docs.cloud.google.com/architecture/framework/perspectives/fsi)** —
  Addresses regulatory compliance and data sovereignty (Assured Workloads, regional
  failover constraints that balance RTO/RPO against data residency), defense-in-depth
  (VPC-SC, CMEK/Cloud EKM, immutable audit logs), high-resilience payment/market workloads,
  and FinOps chargeback across business units.

## 4. Official companion assessment skills

Google maintains official Well-Architected Framework assessment skills in the
[Google Agent Skills repository](https://github.com/google/skills) (`google-cloud-waf-*`),
documented on the [Well-Architected Framework overview](https://docs.cloud.google.com/architecture/framework):

| Pillar | Companion skill name (`npx skills add google/skills --skill …`) |
|--------|-----------------------------------------------------------------|
| Operational excellence | `google-cloud-waf-operational-excellence` |
| Security, privacy, and compliance | `google-cloud-waf-security` |
| Reliability | `google-cloud-waf-reliability` |
| Cost optimization | `google-cloud-waf-cost-optimization` |
| Performance optimization | `google-cloud-waf-performance-optimization` |
| Sustainability | `google-cloud-waf-sustainability` |

**Clear separation of roles:** the `google-cloud-waf-*` skills are optional companion
**assessment** skills providing deep pillar questionnaires and validation checklists.
`gcp-html-storytelling` is a standalone **visual storytelling and presentation** skill:
use it on its own to craft source-backed architecture decks, or pair it after running a
`google-cloud-waf-*` assessment to turn findings into an executive HTML briefing.

## 5. Six deployment archetypes

A **deployment archetype** (`https://docs.cloud.google.com/architecture/deployment-archetypes.md.txt`)
defines the combination of failure domains where an application runs.

**Archetype vs location scope:** never confuse an application's deployment archetype with
a single resource's *location scope*. A Compute Engine VM has a *zonal* location scope,
yet distributing VMs across multiple zones in one region builds a **regional** deployment
archetype. Hybrid and Multicloud are *composite* archetypes that combine on-premises or
another cloud with one of the four *basic* archetypes (Zonal, Regional, Multi-regional,
or Global).

| Archetype | Failure-domain topology | Best fit | Key trade-offs (availability / cost / residency) |
|-----------|-------------------------|----------|--------------------------------------------------|
| **Zonal** | Single Google Cloud zone | Dev/test, batch jobs, tightly coupled low-latency compute, license-restricted apps | Lowest cost and latency; full downtime during a zone outage (mitigate with passive replica in another zone). |
| **Regional** | 2+ zones inside one region | Production HA within one geography; strict data residency or sovereignty | Survives zone outages; downtime during a regional outage unless restored from cross-region backups; moderate redundancy cost. |
| **Multi-regional** | Multiple zones across 2+ regions behind Cloud DNS routing policies + regional load balancers | Geographically dispersed users needing HA, low latency, and regional isolation or geofenced residency | Survives full region outage; adds cross-region replication, data transfer cost, and operational complexity. |
| **Global** | Worldwide regions behind a Global Anycast Load Balancer — either **globally distributed (location-unaware)** or **regionally isolated** stacks sharing a global data store (e.g., Cloud Spanner) | Global user base needing low latency and simplified operations via global resources | Highest availability and unified global ingress; requires managing cross-region replication cost and regional data-residency boundaries. |
| **Hybrid** | On-premises + one basic GCP archetype (via Cloud Interconnect / HA VPN) | Progressive migration, on-premises DR to cloud, bursting or extending legacy systems | Preserves existing investments; adds hybrid network setup, operational overhead, and redundant capacity cost. |
| **Multicloud** | Google Cloud + other cloud provider(s) (via Cross-Cloud Interconnect / VPN) | Cross-cloud DR or pairing existing cloud workloads with BigQuery / Vertex AI | Reduces single-provider lock-in; highest operational complexity plus redundant resources and cross-cloud egress cost. |

## 6. Turning recommendations into slides

1. **Ground the context first:** capture the workload goal, compliance/residency bounds,
   availability targets, and whether the design is current state or proposed.
2. **Select relevant pillars and archetype:** check all six pillars, any applicable
   perspective (AI & ML or Financial Services), and the deployment archetype; choose only
   the trade-offs that directly influence the audience's decision.
3. **Maintain a decision table in the session:**
   `decision | pillar / archetype | recommendation | trade-off | affected boundary | official URL | date`.
4. **Verify live product behavior:** a Well-Architected recommendation does not prove a
   feature is GA in every region. Confirm launch stage (`Preview`, `GA`, `Deprecated`),
   regional availability, and quotas on live `docs.cloud.google.com` pages.
5. **Weave rationale into visuals:** attach concise pillar tags, trade-off rows in
   comparison tables, or `.callout` notes directly beside the architecture diagram — cite
   both the Well-Architected page and the product documentation page in `.src`.
6. **Stay strictly factual:** never invent maturity scores, numeric readiness grades,
   "Well-Architected Certified" badges, unmeasured DORA metrics, or unverified carbon/cost
   percentages. State unresolved choices explicitly in the closing next-steps slide.
