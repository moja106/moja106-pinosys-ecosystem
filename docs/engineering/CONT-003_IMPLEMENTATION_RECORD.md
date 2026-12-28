# CONT-003 — Implementation Record

- Mission: `PINOSYS-ECOSYSTEM-FOUNDATION-001`
- Continuation: `PINOSYS-ECOSYSTEM-FOUNDATION-001-CONT-003`
- Repository: `moja106/moja106-pinosys-ecosystem`
- Selected baseline: `deployment/github-free-static` @ `7d9819bae3277ea8a8a743beb4ba8f7eea6fac22`
- Working branch: `foundation/cont-003-operational-verification`
- Final verified candidate commit: `e4a73c51d45a597c0fd15421f2aa439a80b5e78b` (earlier checkpoint SHA `e1bb985a9b933e36418abc1c3187db08822cd31d` retained in historical execution notes where applicable).
- Review: Draft PR #6, base `deployment/github-free-static`; not merged.
- Status: The defined operational vertical slice passed exact-head CI and browser E2E. Broader production-readiness and owner acceptance remain separate.

## Baseline reconciliation

PR #2 is stacked on CONT-001 and its head is `9c0b871e73d3a4557a1986bfdc9ddcb0ac40d17d`. Historical CI references on older commits are not evidence for the PR head.

The selected free-preview branch contains the CONT-002 head in its ancestry and adds 30 commits. It is 101 commits ahead of `main`, with `main` unchanged. PR #5 remains Draft and unmerged. PR #1 and #2 remain Draft and unmerged. The selected baseline preserves the operational implementation and GitHub Pages changes without merging any PR.

## Implementation completed

### PostgreSQL and recovery
- PostgreSQL 17 service in CI and dedicated PostgreSQL integration tests.
- Alembic migration 0002 adds Outbox status, retry count, next-attempt time, error and dead-letter state.
- Alembic migration 0003 adds application audit history.
- Migration upgrade → downgrade to base → re-upgrade verified.
- Logical backup/restore scripts added; CI restored a backup into a separate PostgreSQL database and verified restored rows.
- Local Compose runs PostgreSQL, API and a separate Outbox worker; API applies migrations before serving.
- Local owner bootstrap is one-time and uses a separate environment secret; public registration is disabled by default.

### Integration reliability
- Research operations write a versioned Outbox event in the same transaction as the source record.
- Separate PostgreSQL worker uses row locking, at-least-once delivery, bounded exponential retry, dead-letter state and owner-only replay.
- Projection insertion is idempotent for a stable event ID; same-event redelivery regression test passes.
- R&D Manager projection retains source product, source record, organization and source event provenance.
- No exactly-once delivery claim is made.

### Identity, audit and Workspace
- Existing scrypt password hashes, opaque hashed session tokens, HttpOnly/SameSite cookie, CSRF checks and tenant membership checks retained.
- Registration/bootstrap/login/logout and research/organization actions now emit correlated audit entries; audit read API is owner-scoped.
- Research record edit form added to Persian/English Workspace.
- Session bootstrap no longer resets the selected organization on project changes; stale tenant responses are discarded during rapid organization switching.
- Browser E2E uses a real Vite frontend, FastAPI backend and PostgreSQL database.

## Exact-head verification

Candidate commit: `e4a73c51d45a597c0fd15421f2aa439a80b5e78b`

- Final exact-head Full-stack PR run: https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52174011060 — success (all three jobs).
- Final exact-head independent CI push: https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52174005103 — success.
- Final exact-head Gitleaks push: https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52174005118 — success.
- Final exact-head Gitleaks PR: https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52174011015 — success.
- Gitleaks all-history PR scan: https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52173783668 — success.

Both Full-stack runs passed:
- Python compilation.
- PostgreSQL 17 migration upgrade/downgrade/re-upgrade.
- SQLite unit/API regression suite.
- PostgreSQL integration tests: persistence, tenant isolation, audit, Outbox retry/dead-letter/replay and same-event idempotency.
- PostgreSQL backup, archive validation and restore into a separate database.
- Frontend dependency audit, TypeScript, ESLint, Vitest and production build.
- Production Docker image build.
- Real-browser Playwright workflow: owner bootstrap, organization/project/record creation, independent projection delivery, browser edit, refresh persistence, Persian/English switch, logout and protected API rejection.

The E2E evidence artifact is attached to each Full-stack run and retained for seven days.

## Acceptance gaps and deferred work

- Login/bootstrap rate limiting and broader abuse protection.
- Full role/permission administration, membership lifecycle and session inventory/revocation.
- Password reset, email verification and MFA integrations.
- Audit coverage for all administrative and membership actions; worker failures are in Outbox state/logs but not yet copied into AuditLog.
- Projection reconciliation/rebuild, tombstones and stale/out-of-order event policy beyond current worker ordering.
- Formal contract compatibility suite and projection-version management.
- Worker health/readiness metrics and operational diagnostics UI.
- Comprehensive penetration test and privacy/PII review.
- SHA-256 artifact manifest and formal package hash inventory; source file references and commit SHAs are recorded, but a separate SHA-256 manifest is not yet generated.
- Public persistent backend is not deployed; GitHub Pages remains static-only.
- Final SHA-256 manifest and owner handover/acceptance.

## Governance and boundaries

- `main` is unchanged.
- PR #1, #2 and #5 remain unmerged.
- PR #6 is Draft and unmerged.
- No paid service, trial, billing, DNS change or external hosting resource was created.
- GitHub Pages remains static-only; no FastAPI/PostgreSQL backend is deployed publicly.
- NCDM PiNo and GAOE runtime boundaries are unchanged.
- No production-readiness or owner-acceptance claim is made.
