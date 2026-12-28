# CONT-004 — Canonical Execution Record

- Mission: `PINOSYS-ECOSYSTEM-EVOLUTION-001`
- Continuation: `PINOSYS-ECOSYSTEM-EVOLUTION-001-CONT-004`
- Canonical governance: https://github.com/moja106/governed-ai-operating-environment/issues/4
- Repository: https://github.com/moja106/moja106-pinosys-ecosystem
- Working branch: `evolution/cont-004-ecosystem`
- Review: https://github.com/moja106/moja106-pinosys-ecosystem/pull/7
- Validated implementation checkpoint: `6decc794c6e6d6ec0e59eed40a38709719c93aaf`
- Starting baseline: `e4a73c51d45a597c0fd15421f2aa439a80b5e78b`
- Record date: 2026-12-28
- State: active continuation; owner acceptance pending.

## 1. Owner decisions and authority

- The product owner explicitly confirmed that repository visibility PUBLIC is intentional (2026-12-28). It is an approved decision, not a blocker. No visibility change was made.
- `main` remains unchanged. No PR was merged.
- GAOE Issue #4 remains the canonical mission record. No parallel governance issue was created.
- GAOE remains external engineering governance and is not a PinoSys runtime dependency.
- NCDM PiNo remains a separate product boundary and was not rewritten or absorbed.

## 2. Baseline and Git state

- CONT-004 starts from CONT-003 candidate `e4a73c51d45a597c0fd15421f2aa439a80b5e78b`.
- Branch `evolution/cont-004-ecosystem` was created from that exact SHA.
- The ancestry chain was reconciled: CONT-001 → CONT-002 → `deployment/github-free-static` → CONT-003.
- PR #7 is Draft and targets `foundation/cont-003-operational-verification`; it is not merged.
- The branch is 30 commits ahead of its base at the validated checkpoint.
- No repository permissions, branch rules, secrets, DNS, billing, paid services or production deployment were changed.

## 3. Implemented in CONT-004

### 3.1 Security and backend
- Added `AuthRateLimitBucket` persistent model and Alembic migration `0004_auth_rate_limits`.
- Added database-backed atomic fixed-window throttling for login, owner bootstrap and registration.
- PostgreSQL and SQLite use dialect-specific atomic upserts.
- Bucket identifiers are SHA-256 digests; raw client addresses are not stored.
- API returns HTTP 429 with Retry-After.
- Added configurable limits and wired them into the Compose API service.
- Added session creation/last-seen metadata, per-user session inventory, single/other-session revocation, logout revocation and owner-driven member-session revocation, with audit events.
- Added SQLite unit/API coverage and PostgreSQL cross-session persistence coverage.
- Documented trusted-proxy boundary: arbitrary `X-Forwarded-For` is not trusted by application code.
- Added centralized deny-by-default organization RBAC for owner/admin/member/viewer.
- Added owner-only membership add, role-change and removal APIs; owner/admin member listing; immutable owner membership through ordinary member routes; and audit actions for membership changes.
- Added SQLite API tests covering viewer read-only behavior, member write permission, membership role changes/removal and owner immutability; PostgreSQL integration, migrations and restore also pass.

### 3.2 Product maturity and Portal accuracy
- Replaced the incomplete two-value catalog status with the governed lifecycle: Concept, Research, Design, Development, Implemented, Tested, Verified, Operational.
- Research Workspace and R&D Manager are marked Development because meaningful vertical slices exist but neither complete product is finished.
- Remaining seven catalog products are Concept; no empty shell is represented as implemented.
- Portal maturity labels are localized in Persian and English.
- Workspace entry copy now accurately describes the existing initial operational slice and its remaining scope.
- Added catalog tests for conservative maturity assignment and a product maturity register.

### 3.3 Governance and evidence
- Reconciled the final CONT-003 candidate SHA in implementation/test evidence headers while retaining earlier checkpoint provenance.
- Recorded the public-repository owner decision, maturity model, RBAC and session-management decisions.
- Added Stage 0 baseline reconciliation, product maturity, RBAC and session-management evidence records.
- Expanded CI, full-stack validation and all-history secret-scan branch filters to include `evolution/**`.

### 3.4 Source corpus manifest
- Added deterministic Git-tracked source inventory generator at `scripts/source_manifest.mjs`.
- Full-stack CI generates and verifies the manifest, then uploads it as a 90-day artifact.
- Exact candidate `6decc794c6e6d6ec0e59eed40a38709719c93aaf`: 77 tracked files, 385,057 bytes.
- Manifest JSON SHA-256: `eae257b2139c4446840de48273ea0af62f8cc31f8f70f932afacaceea1591679`.
- Workflow artifact ID: `18027357506`.
- The repository manifest does not close ASAMES-002 by itself; the historical prototype ZIP remains missing and external administrative configuration remains inaccessible.

## 4. Exact-head validation

All runs below evaluated the exact validated implementation checkpoint `6decc794c6e6d6ec0e59eed40a38709719c93aaf`.

| Validation | Result | Evidence |
|---|---|---|
| CI quality | **SUCCESS** | https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52239276087 |
| Full-stack validation | **SUCCESS** | https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52239276001 |
| Gitleaks all-history | **SUCCESS** | https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52239276844 |

Full-stack run `52239276001` completed successfully for all three jobs:

- Backend and migrations: Python compile; PostgreSQL migration upgrade → downgrade → re-upgrade; SQLite API tests; PostgreSQL integration tests; backup creation and restore into a separate database.
- Frontend and container: dependency audit; TypeScript; lint; unit tests; production build; Docker image build.
- Browser E2E: real Vite frontend + FastAPI + PostgreSQL; migrations; bootstrap/login and existing research-to-manager browser workflow; evidence artifact upload.
- Source manifest: deterministic file inventory/hash generation, verification and artifact upload.

A previous full-stack attempt at `4d94c947d8e19a3707da2050cf567b8d0b71a56c` failed only at the backup-restore fixture assertion because the final PostgreSQL integration test left no user row after resetting the database. The test was corrected to create a synthetic user before verifying rate-limit persistence. The corrected test and backup/restore passed at `709e2f01a4de9cebdeee09f16b89615353a4fe7c` and again in the exact checkpoint above. The failed run is retained as historical evidence, not hidden.

A separate isolated local SQLAlchemy/SQLite exercise of atomic upsert, window counting, scope separation and HTTP 429 behavior also passed. It is supplemental, not a replacement for the exact-head CI.

## 5. Status by mission stage

| Stage | Status | Evidence / remaining work |
|---|---|---|
| 0 — Corpus recovery and baseline reconciliation | **Partially closed** | Repository/branch/PR ancestry and baseline reconciled. Historical ZIP bytes unavailable; branch protection/rulesets inaccessible to integration (403). Full ASAMES-002 corpus gate is not claimed closed. |
| 1 — Architecture and governance closure | **In progress** | Existing architecture baseline/traceability and product maturity register reconciled. Complete contract inventory, domain boundaries and repository strategy still need closure. |
| 2 — Foundation hardening | **In progress** | Initial auth throttling and four-role organization RBAC/membership lifecycle are implemented and tested; migration, SQLite API, PostgreSQL integration, backup/restore and E2E pass. Invitations, ownership transfer, device-aware session context, global user suspension, password recovery, email verification, MFA, broader worker audit/health, privacy/penetration review and production recovery remain incomplete. |
| 3 — Research Workspace evolution | **Not complete** | Existing project/record vertical slice remains in Development. Full research domain model and provenance/version/review/collaboration lifecycle remain to implement. |
| 4 — R&D Manager evolution | **Not complete** | Initial projection exists and is tested; portfolio, stage-gates, resources, costs, risks, decisions and executive reporting remain to implement. |
| 5 — Product ecosystem integration | **Not complete** | Product maturity model is established; remaining product applications are Concept. No empty shells are counted as implementation. |
| 6 — Deployment and operational readiness | **Not complete** | Local Compose/CI are reproducible; GitHub Pages remains static-only. Production backend/hosting/monitoring/recovery are not deployed. |
| 7 — Final validation and delivery | **Not complete** | This is an intermediate verified checkpoint, not final release or owner acceptance. |

## 6. Open blockers and corpus gaps

1. Historical artifact `PinoSys_Ecosystem_Foundation_Prototype_0.1.0.zip` is referenced in GAOE history with SHA-256 `6fba1049bb8362eb07ec8f029d518a6ee06ec4ccd63786fcdcdd7d1e4cc1094e`, but its bytes were not available in the current runtime/Library. Its contents are not inferred.
2. Branch-protection/ruleset status cannot be verified with the current GitHub integration; the branch-protection endpoint returned 403. The seven branch metadata entries reporting `protected=false` do not prove that no rulesets exist.
3. Production hostname, DNS provider, hosting environment and production authorization remain owner-dependent. They do not block local implementation.
4. Public visibility is intentional and is not an open blocker.

## 7. Next executable work

1. Extend RBAC with invitation lifecycle, ownership transfer/recovery, user suspension and additional permission namespaces.
2. Extend session management with device-aware context and improve audit coverage for administrative and worker events.
3. Expand Research Workspace domain entities and lifecycle traceability.
4. Develop R&D Manager's independent management model and configurable evidence-based stage gates.
5. Formalize contract inventory, compatibility, projection rebuild/reconciliation and tombstone semantics.
6. Extend the verified repository manifest into the complete ASAMES-002 handover corpus, including the recovered historical prototype and dependency/supersession relations.
7. Keep production and administrative owner-dependent operations isolated; do not merge to `main` without authorization.

## 8. State semantics

- **Implemented:** code/configuration exists.
- **Tested:** tests executed on the exact candidate.
- **Verified:** evidence reviewed against the relevant requirement.
- **Operationally Ready:** not achieved for the full PinoSys ecosystem.
- **Owner Accepted:** not granted; owner acceptance remains a separate explicit decision.

This record is the canonical CONT-004 execution checkpoint and must be updated as execution proceeds.
