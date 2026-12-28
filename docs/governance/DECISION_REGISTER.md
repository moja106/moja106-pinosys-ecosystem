# PinoSys Decision Register

| ID | Decision / constraint | Classification | Rationale / source | Status |
|---|---|---|---|---|
| DEC-001 | Preserve PinoSys Web Platform, Shared Platform, independent Product Applications and central R&D Manager | Original architecture | Recovered from prior mission-design history and initial prototype architecture note | Baseline recorded |
| DEC-002 | Product applications own their operational data and lifecycle semantics | Owner-confirmed / architecture | GAOE Issue #4 and original architecture | Binding |
| DEC-003 | R&D Manager consumes governed projections/contracts and owns central management semantics; no direct product DB writes | Original architecture | Original architecture and Issue #4 | Binding |
| DEC-004 | Versioned API/data contracts; events only when justified | Original architecture | Original architecture and prototype architecture note | Binding |
| DEC-005 | Begin modularly; do not impose microservices | Original architecture | Original architecture and Issue #4 | Binding |
| DEC-006 | GAOE is external engineering governance, not runtime dependency | Owner-confirmed mission architecture | Issue #4 | Binding |
| DEC-007 | Persian/English, RTL/LTR, cloud-first | Owner-confirmed | Issue #4 | Binding |
| DEC-008 | Do not rewrite or merge NCDM PiNo without separate assessment and authorization | Owner-confirmed | Issue #4 | Binding |
| DEC-009 | TypeScript/React/Vite, PostgreSQL, REST/OpenAPI, Vitest/Playwright and containers are candidate defaults only | Implementation candidate | Initial prototype architecture note | Not locked |
| DEC-010 | Research Workspace → R&D Manager is the leading first-slice candidate | Prior proposed implementation | Prototype architecture and Issue #4 | Validate dependencies before implementation |
| DEC-011 | Repository count/layout is not the ecosystem architecture; one repository must not constrain all products | Clarification during CONT-001 | Logical products, deployment units and Git repositories are distinct dimensions | Binding constraint; concrete repository topology pending |
| DEC-012 | Do not merge implementation branch into main without owner authorization | Mission execution rule | CONT-001 execution prompt | Binding |
| DEC-013 | FastAPI + SQLAlchemy + Alembic is the provisional backend for the first CONT-002 slice; reassess before production architecture freeze | Provisional implementation decision | ADR-013; typed API/OpenAPI and PostgreSQL migration path; trade-off is a Python runtime alongside TypeScript frontend | Provisional; not owner-accepted |
| DEC-014 | Repository `moja106/moja106-pinosys-ecosystem` is intentionally public | Explicit owner confirmation on 2026-12-28 | Owner clarification in CONT-004 | Binding; do not treat public visibility as a blocker or change it |
| DEC-015 | Authentication endpoint throttling uses database-backed atomic fixed-window buckets for PostgreSQL and SQLite | Reversible security implementation decision | CONT-004; migration 0004 and rate-limit tests | Tested and verified at exact candidate 3fc4de0f74e5a9bf049522192643ce22c1b5861f; broader production controls remain incomplete |
| DEC-016 | Product maturity uses Concept → Research → Design → Development → Implemented → Tested → Verified → Operational | Mission-defined maturity model | CONT-004; `docs/products/PRODUCT_MATURITY.md` | Binding; catalog states remain evidence-based |
| DEC-017 | Organization authorization uses centralized owner/admin/member/viewer roles; member management is owner-controlled and owner membership is immutable through ordinary member routes | Reversible security implementation decision | CONT-004; `backend/app/authorization.py`; `docs/security/RBAC_POLICY.md` | Implemented and tested; invitation, ownership transfer and session administration remain incomplete |
| DEC-018 | The tracked source corpus is hashed with a deterministic SHA-256 manifest and verified/uploaded by full-stack CI | Evidence-integrity implementation decision | CONT-004; `scripts/source_manifest.mjs`; `docs/engineering/SOURCE_CORPUS_MANIFEST.md` | Implemented and verified at candidate c849016; this is not yet the complete ASAMES-002 corpus |
| DEC-019 | Session inventory and revocation are user-scoped with owner-managed member-session revocation; current sessions cannot be revoked through the other-session endpoint | Reversible security implementation decision | CONT-004; migration 0005; `docs/security/SESSION_MANAGEMENT.md` | Implemented and tested at candidate 6decc79; device-aware session context and platform-wide suspension remain incomplete |
| DEC-020 | Research Workspace uses typed research artifacts with explicit artifact-type semantics, typed traceability links, provenance and immutable version rows | Reversible product-domain implementation decision | CONT-004; migration 0006; `docs/products/research-workspace/RESEARCH_DOMAIN_MODEL.md` | Implemented and browser-tested at candidate e555710; per-type schemas and R&D Manager event integration remain incomplete |

## Change control

Any proposed change to DEC-001 through DEC-008 requires explicit traceability to the original architecture and, where it changes owner-confirmed intent, owner approval. Routine reversible implementation choices may be recorded without interrupting execution.
