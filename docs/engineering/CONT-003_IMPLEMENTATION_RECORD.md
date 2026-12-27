# CONT-003 — Implementation Record

- Mission: `PINOSYS-ECOSYSTEM-FOUNDATION-001`
- Continuation: `PINOSYS-ECOSYSTEM-FOUNDATION-001-CONT-003`
- Repository: `moja106/moja106-pinosys-ecosystem`
- Selected baseline: `deployment/github-free-static` @ `7d9819bae3277ea8a8a743beb4ba8f7eea6fac22`
- Working branch: `foundation/cont-003-operational-verification`
- Status: Substantial implementation and integration testing underway; browser E2E must pass on supported runner before vertical slice can be considered verified. No production-readiness or owner-acceptance claim.

## Baseline reconciliation

PR #2 is stacked on CONT-001 and its head is `9c0b871e73d3a4557a1986bfdc9ddcb0ac40d17d`. Historical CI references on older commits are not evidence for the PR head unless exact-head runs confirm them.

The selected free-preview branch contains the CONT-002 head in its ancestry and adds 30 commits. It is 101 commits ahead of `main`, with `main` unchanged. PR #5 remains Draft and unmerged. PR #1 and #2 remain Draft and unmerged. The selected baseline preserves the operational implementation and GitHub Pages changes without merging any PR.

## Implementation completed in this continuation

### Database and runtime
- Added Alembic migration 0002 for durable Outbox delivery state.
- Added Alembic migration 0003 for application audit history.
- Added separate PostgreSQL-backed Outbox worker using row-level locking and at-least-once delivery.
- Added retry backoff, terminal dead-letter state and owner-only replay endpoint.
- Added owner-scoped audit history API and correlated audit records for authentication, organization creation, research project/record changes and Outbox replay.
- Added PostgreSQL logical backup and restore scripts.
- Corrected local Compose cookie configuration and added a separate worker service.
- Added reproducible local startup/bootstrap documentation.

### Workspace and tests
- Added browser UI for editing research records.
- Added a dedicated PostgreSQL integration test suite.
- Added Playwright E2E suite for portal navigation, one-time owner bootstrap, organization/project/record workflow, independent R&D Manager projection delivery, browser edit, refresh persistence, locale switching and logout/access revocation.
- Added separate test-only Playwright dependency.
- Extended Full-stack CI with PostgreSQL 17 migration tests, PostgreSQL integration tests, backup/restore verification and browser E2E.
- Pinned the E2E runner to Ubuntu 24.04 because the selected Playwright version does not support the current Ubuntu 26.04 hosted runner image.

## Verified evidence observed

Full-stack run `52169893040` on commit `f415c1fea54897ffed384fbde7e558fc33313f83`:
- Frontend and container job: success — npm audit, TypeScript, ESLint, Vitest, Vite build and production Docker build.
- Backend and migrations job: success — Python compilation, PostgreSQL 17 migration upgrade/downgrade/re-upgrade, SQLite API suite, PostgreSQL integration suite, backup and restore into a separate database.
- Browser E2E job: failed before application startup because Playwright 1.52.0 does not support Ubuntu 26.04. This environment incompatibility was corrected by pinning that job to Ubuntu 24.04. It is not a passing browser test.

Exact commit `7202b2fc66a4c7dc7f541c37eac0ee7209387858` also passed the independent CI workflow (npm audit, TypeScript, ESLint, Vitest and production build). A TypeScript failure on an earlier commit was fixed and is retained in the test evidence ledger.

The final candidate commit after the Ubuntu runner correction is being revalidated. Do not treat the earlier f415 run as exact-head evidence for later commits.

## Remaining implementation and verification

- Successful exact-head Playwright browser E2E.
- Explicit duplicate-event idempotency regression test.
- Broader session expiration, cookie flags and CSRF browser assertions.
- Login throttling and abuse protection.
- Full membership/role management and session inventory/revocation.
- Projection reconciliation/rebuild and operational status UI.
- Audit of worker failures and administrative actions.
- Security scan of final branch history and public artifact review.
- Free public backend research; no provider activated.
- Final SHA-256 manifest and handover package.
- Draft PR review and owner acceptance.

## Governance and boundaries

- `main` is unchanged.
- PRs #1, #2 and #5 remain unmerged.
- No paid service, trial, DNS change or external hosting resource was created.
- GitHub Pages remains static-only; no FastAPI/PostgreSQL backend is deployed publicly.
- NCDM PiNo and GAOE runtime boundaries are unchanged.
