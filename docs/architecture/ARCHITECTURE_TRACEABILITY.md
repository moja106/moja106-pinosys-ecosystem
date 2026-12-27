# Architecture-to-Implementation Traceability

**Mission:** `PINOSYS-ECOSYSTEM-FOUNDATION-001`  
**Continuation:** `CONT-001`  
**Status:** Initial traceability baseline; verification columns are not claims of completion.

| ID | Architecture requirement | Original source | Implementation area | Verification evidence required |
|---|---|---|---|---|
| AR-001 | PinoSys is a coherent R&D software ecosystem, not a marketing-only website | Original mission design; GAOE Issue #4 | Whole repository and product integration | End-to-end product-to-manager workflow |
| AR-002 | PinoSys Web Platform / Portal is the public and authenticated entry point | Original architecture; prototype ARCHITECTURE.md; Issue #4 | Portal application | Browser E2E, navigation and maturity-state tests |
| AR-003 | Shared Platform provides reusable identity/access, organization/team, project/workflow, documents/knowledge, notifications, audit and integration conventions | Original architecture retrieval; prototype architecture; Issue #4 | Shared platform modules/contracts | Unit/integration tests and authorization tests |
| AR-004 | Product applications preserve independent bounded contexts | Original architecture; Issue #4 | Product application modules and ownership docs | Domain boundary review and dependency checks |
| AR-005 | Product operational data remains product-owned | Original architecture; Issue #4 | Product persistence and integration adapters | Database ownership review; no cross-product writes |
| AR-006 | Product versioning and release lifecycles remain independently manageable | Original architecture; Issue #4 | Product release metadata and delivery structure | Version/release workflow inspection |
| AR-007 | R&D Manager owns cross-product management semantics, not product source records | Original architecture; Issue #4 | R&D Manager domain and projections | Integration tests and data provenance checks |
| AR-008 | Integration uses explicit versioned APIs/contracts; events only where justified | Original architecture; prototype architecture; Issue #4 | OpenAPI/contracts and adapters | Contract tests and compatibility checks |
| AR-009 | No direct cross-product database writes | Original architecture; prototype architecture; Issue #4 | Persistence and integration layer | Architecture tests/code review |
| AR-010 | Start modularly; no premature microservices | Original architecture; prototype architecture; Issue #4 | Runtime/deployment topology | Architecture decision record and deployment topology |
| AR-011 | GAOE remains external governance, not PinoSys runtime | Original architecture; Issue #4 | Engineering workflow only | Runtime dependency scan |
| AR-012 | Persian/English and full RTL/LTR | Owner-confirmed constraints; Issue #4 | Shared localization and Portal | Automated locale/direction and browser tests |
| AR-013 | Cloud-first and portable deployment | Owner-confirmed constraints; Issue #4 | Deployment configuration | Test-environment deployment and portability review |
| AR-014 | NCDM PiNo is not rewritten or merged without separate authorization | Owner-confirmed constraint; Issue #4 | Product integration boundary | Repository/dependency audit |
| AR-015 | First vertical slice demonstrates Research Workspace to R&D Manager | Initial architecture note and prior prototype; Issue #4 | Research Workspace + integration + R&D Manager | Persistent data, API contract and end-to-end provenance test |
| AR-016 | Secure defaults, auditability, backups/restore, observability and privacy-by-design | Issue #4 | Shared platform and operations | Security test results, backup/restore evidence, operational checks |
| AR-017 | Repository structure must not constrain the ecosystem to a single repository | Original architecture distinction and owner clarification in current continuation | Repository strategy documentation | Repository boundary decision grounded in product ownership/release needs |

## Status vocabulary

- **Proposed:** a candidate implementation approach, not yet committed.
- **Implemented:** code/configuration exists.
- **Tested:** a relevant automated/manual test was executed.
- **Verified:** evidence reviewed against the requirement.
- **Owner-accepted:** explicitly accepted by the owner.

A checked box or a statement in a progress report is not evidence. Link test runs, commits, files or reproducible commands as they become available.
