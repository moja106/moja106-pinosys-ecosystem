# PinoSys Ecosystem — Architecture Baseline

**Mission:** `PINOSYS-ECOSYSTEM-FOUNDATION-001`  
**Continuation:** `PINOSYS-ECOSYSTEM-FOUNDATION-001-CONT-001`  
**Baseline status:** Reconciled working baseline; owner review remains separate.  
**Date:** 2026-12-27

## 1. Authority and source reconciliation

This baseline preserves the original PinoSys architecture recovered from the mission-design conversation and the initial prototype's `ARCHITECTURE.md`, and reconciles it with [GAOE Mission #4](https://github.com/moja106/governed-ai-operating-environment/issues/4).

The original architecture's explicit logical structure is:

1. **PinoSys Web Platform / Portal & Product Hub**
2. **Independent Product Applications**
3. **PinoSys Shared Platform**
4. **PinoSys R&D Manager**
5. **GAOE external engineering governance**

GAOE Issue #4 is the canonical mission-control record. It is not a license to discard more detailed original architecture decisions. The prototype's architecture note is an earlier architecture artifact, not proof that its implementation is production-ready.

### Evidence classification

- **Owner-confirmed mission constraints:** bilingual Persian/English with RTL/LTR; cloud-first direction; independent product boundaries, data ownership, versioning and release lifecycles; do not rewrite or merge NCDM PiNo without separate assessment and authorization.
- **Original architecture decisions preserved:** Web Platform, Shared Platform, independent product applications and central R&D Manager; versioned APIs/contracts; product-owned operational data; no direct cross-product database writes; modular architecture first; no premature microservices; GAOE outside runtime.
- **Implementation defaults, not locked owner decisions:** TypeScript/React/Vite, PostgreSQL, REST/OpenAPI, background jobs, Vitest/Playwright and container-based deployment. Validate before treating these as final technology commitments.
- **Unresolved owner inputs:** exact domain hostname, DNS provider and cloud hosting account/provider; production deployment authorization.

## 2. Ecosystem logical architecture

### 2.1 PinoSys Web Platform / Portal & Product Hub

The Portal is the ecosystem's public and authenticated entry point. It provides corporate/product information, product discovery, capability/maturity presentation, workspace entry and navigation. It is not the ecosystem itself and must not become a substitute for operational product applications.

### 2.2 PinoSys Shared Platform

Shared capabilities are reusable services/primitives, not a central owner of every product domain:

- Identity and Access Management.
- Organization and Team.
- Project and Workflow primitives where shared semantics are genuinely required.
- Shared Document and Knowledge primitives.
- Notifications.
- Audit and Activity Logs.
- API Gateway / API and Integration conventions.
- Common application shell, navigation and localization foundations.

The exact deployment boundary of these capabilities is an implementation decision subject to evidence. Start modularly; do not split services merely to mirror a diagram.

### 2.3 Independent Product Applications

Each product owns its bounded context, operational records, lifecycle semantics, validation rules, versioning and release lifecycle.

**Research & Knowledge**
- Research Workspace.
- Literature Review / Reference Management.
- Research Methodology.
- Research Data Management.
- Scientific Outputs and Publications.

**Technology Development**
- Technology Scouting.
- Technology Readiness / TRL.
- Experiments and Laboratory Records.
- Simulation and Modeling.
- Technology Assessment.
- Intellectual Property Records.

**Product Development**
- Product Portfolio.
- Product Requirements and Traceability.
- Design and Engineering.
- Engineering Projects.
- Prototypes and Testing.
- Product Lifecycle.
- Quality and Verification.

The catalog is a roadmap/capability taxonomy. Listing a product does not imply it is implemented or operational.

### 2.4 PinoSys R&D Manager

R&D Manager has its own management domain model and semantics. Its responsibilities include:

- R&D Portfolio, Programs and Projects.
- Stage-Gate Management.
- Resources and Capacity.
- Budgets and Costs.
- Risks and Dependencies.
- Decisions and Approvals.
- KPIs and Executive Reporting.

It integrates governed product information and owns cross-product management decisions/projections. It does not become the source of truth for product operational records and must not directly write into product databases.

### 2.5 GAOE

GAOE is the external engineering/governance environment for missions, execution evidence, validation and release control. It is not linked as a runtime dependency, shared identity provider or application service of PinoSys.

## 3. Integration and data ownership

- Synchronous integration uses explicit, versioned API contracts (REST/OpenAPI is a candidate convention).
- Asynchronous domain events may be introduced where justified by workflow and reliability requirements.
- Every cross-product datum must have source identity, provenance and synchronization semantics.
- Stable identifiers and explicit mappings are required for research, project, technology, prototype and product entities.
- Product-local lifecycle states must be mapped explicitly to central R&D stage-gate semantics; do not assume they are identical.
- R&D Manager stores governed projections and its own management decisions; product source records remain product-owned.
- No direct cross-product database writes.
- Shared platform primitives must not erase product-specific domain meaning.

## 4. Deployment and repository principles

Begin with a modular platform and independently bounded product applications. Deployability boundaries should be preserved where they add operational value. Do not equate logical products, deployable units and Git repositories: they are different architectural dimensions.

This repository is the PinoSys ecosystem foundation repository. The original architecture does not require every future product to reside in this repository. A monorepo, multi-repository or hybrid source layout may be selected only after product/platform boundaries, team ownership, release independence and operational costs are evaluated. Do not constrain the ecosystem to one repository merely because this foundation repository exists.

Avoid microservices until scale, team autonomy, independent release needs or operational isolation demonstrates their value.

## 5. Initial vertical slice

The initial prototype and mission record nominate:

**Research Workspace → versioned research/project integration contract → PinoSys R&D Manager**

This is the leading candidate because it demonstrates a complete ecosystem path. Before committing the implementation, verify its dependencies and ensure the slice includes persistent product-owned data, provenance, API validation and a real R&D Manager projection. A static dashboard or fabricated dataset does not satisfy it.

## 6. Technology selection status

Candidate defaults from the prior architecture note:

- TypeScript + React + Vite for web applications.
- PostgreSQL for durable relational data.
- REST + OpenAPI for contracts.
- Background job processing for long-running work.
- Vitest + Playwright for validation.
- Container-based cloud deployment with portable configuration.

These remain candidate defaults, not immutable architecture. Finalize only after a concise evidence-based assessment and compatibility check against original architecture and actual hosting constraints.

## 7. Localization and UX

Persian and English are first-class languages. RTL/LTR must be structural, not cosmetic. Support locale-aware dates/numbers, mixed-script identifiers, accessible interaction, responsive layouts and long-session usability. Product maturity must be represented truthfully (planned, in design, implemented, tested, operational).

## 8. Explicit exclusions

- No rewrite or merger of NCDM PiNo without separate assessment and authorization.
- No claim of production readiness from a static prototype or passing unit tests alone.
- No production DNS changes, paid provisioning, secret/account changes or public launch without required owner input and approval.
- No GAOE runtime dependency.
- No premature microservices.
