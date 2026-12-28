# PinoSys Product Maturity Register

- Mission: `PINOSYS-ECOSYSTEM-EVOLUTION-001`
- Continuation: `PINOSYS-ECOSYSTEM-EVOLUTION-001-CONT-004`
- Register version: 1.0.0
- Last reconciled: 2026-12-28
- Status vocabulary: Concept → Research → Design → Development → Implemented → Tested → Verified → Operational

## Maturity rules

| State | Minimum evidence required |
|---|---|
| Concept | Product intent and bounded problem/domain identified; no validated research/design claim. |
| Research | Problem, users, domain semantics, constraints and evidence base are being investigated. |
| Design | Approved or explicitly candidate architecture, domain model, workflows and acceptance criteria exist. |
| Development | Real product code and at least one meaningful vertical capability are being implemented; product is incomplete. |
| Implemented | All capabilities declared for the release scope exist; this does not imply tests passed. |
| Tested | Defined tests have been executed and results recorded for the exact release candidate. |
| Verified | Evidence has been reviewed against requirements and acceptance criteria. |
| Operational | Deployed in an authorized environment with persistent data, monitoring, recovery and operational runbook evidence. |

Maturity is product-level and conservative. A feature or vertical slice may be tested while its parent product remains in Development. CI success does not make a product Operational. Owner acceptance is recorded separately and is not implied by any maturity label.

## Product register

| Product ID | Product | Domain | Current maturity | Implemented capability evidence | Major gaps / next gate |
|---|---|---|---|---|---|
| PS-R-01 | Research Workspace | Research & Knowledge | **Development** | Authenticated workspace; organization context; research project create/list; research record create/list/edit; PostgreSQL persistence; Outbox events; bilingual UI; initial R&D Manager projection path. | Per-type structured schemas; typed ResearchArtifact event contracts and R&D Manager integration; source discovery/citation and dataset/file management; collaboration/review/approval; formal methodology templates; complete research lifecycle and evidence-sufficiency controls. |
| PS-R-02 | Literature Review | Research & Knowledge | **Concept** | No product-owned operational capability identified in the current repository. | Reference ingestion, metadata, screening, inclusion/exclusion, extraction, quality assessment, synthesis and citation lifecycle. |
| PS-R-03 | Research Data Manager | Research & Knowledge | **Concept** | No product-owned operational capability identified in the current repository. | Dataset registry, metadata, versioning, lineage, access, quality, import/export and retention. |
| PS-T-01 | Technology Scouting | Technology Development | **Concept** | No product-owned operational capability identified in the current repository. | Discovery sources, technology profiles, trend evidence, comparisons and opportunity records. |
| PS-T-02 | Technology Readiness | Technology Development | **Concept** | No product-owned operational capability identified in the current repository. | Criteria-based TRL assessments, evidence, reviewers, history and uncertainty. |
| PS-T-03 | Experiment & Lab | Technology Development | **Concept** | No product-owned operational capability identified in the current repository. | Protocols, samples, equipment, measurements, results, deviations and reproducibility. |
| PS-P-01 | Product Requirements | Product Development | **Concept** | No product-owned operational capability identified in the current repository. | Requirement baselines, identifiers, traceability, change control and verification links. |
| PS-P-02 | Prototype & Test | Product Development | **Concept** | No product-owned operational capability identified in the current repository. | Prototype lifecycle, test plans/execution, evidence, defects, retesting and release readiness. |
| PS-M-01 | PinoSys R&D Manager | R&D Management | **Development** | Initial event-driven Research Workspace projection with source product, record, organization and event provenance; initial event processing/retry/dead-letter/replay and idempotent same-event handling. | Independent management domain model; portfolio/programs; stage-gates; resource/capacity and cost; risks/dependencies; decisions/approvals; KPIs/reporting; reconciliation/rebuild/tombstones and contract compatibility. |

## Product ownership and boundaries

- Each product owns its operational domain data and lifecycle semantics.
- R&D Manager owns cross-product management records and projections, not product source records.
- Shared Platform primitives do not absorb product domain semantics.
- Product-to-manager integration uses explicit versioned contracts and provenance.
- GAOE remains external engineering governance and is not a PinoSys runtime dependency.
- NCDM PiNo remains a separate existing product candidate. It is not silently added to this nine-product catalog, rewritten or absorbed; any integration requires a separate assessment and authorization.

## Evidence references

- CONT-003 implementation record: `docs/engineering/CONT-003_IMPLEMENTATION_RECORD.md`
- CONT-003 test evidence: `docs/engineering/CONT-003_TEST_EVIDENCE.md`
- CONT-004 baseline reconciliation: `docs/engineering/CONT-004_BASELINE_RECONCILIATION.md`
- Research Workspace domain model: `docs/products/research-workspace/RESEARCH_DOMAIN_MODEL.md`
- Session management: `docs/security/SESSION_MANAGEMENT.md`
- Organization RBAC: `docs/security/RBAC_POLICY.md`
- Exact-head CONT-004 CI, full-stack and Gitleaks results must be linked to the exact candidate commit in the execution record before any maturity upgrade.

## Change control

Every maturity transition must include the product ID, previous/new state, evidence references, exact source commit, tests/verification applicable to the new state, known limitations and reviewer. Portal labels are generated from the product catalog and must not be manually embellished to imply availability or owner acceptance.
