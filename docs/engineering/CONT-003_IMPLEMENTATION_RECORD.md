# CONT-003 — Implementation Record

- Mission: `PINOSYS-ECOSYSTEM-FOUNDATION-001`
- Continuation: `PINOSYS-ECOSYSTEM-FOUNDATION-001-CONT-003`
- Repository: `moja106/moja106-pinosys-ecosystem`
- Selected baseline: `deployment/github-free-static` @ `7d9819bae3277ea8a8a743beb4ba8f7eea6fac22`
- Working branch: `foundation/cont-003-operational-verification`
- Status: In progress; no production-readiness or owner-acceptance claim.

## Baseline reconciliation

PR #2 is stacked on CONT-001 and its head is `9c0b871e73d3a4557a1986bfdc9ddcb0ac40d17d`. Its previous successful CI references include earlier commits; they are not evidence for the PR head unless exact-head runs confirm them.

The selected free-preview branch contains the CONT-002 head in its ancestry and adds 30 commits. It is 101 commits ahead of `main`, with `main` unchanged. PR #5 remains Draft and unmerged. PR #1 and #2 remain Draft and unmerged. The selected baseline therefore preserves the operational implementation and the current GitHub Pages deployment changes without merging any PR.

## Verified baseline facts

- Repository visibility: public.
- Pages source: GitHub Actions (owner-confirmed screenshot).
- Pages environment restriction: removed (owner-confirmed screenshot).
- Public static preview: https://moja106.github.io/moja106-pinosys-ecosystem/
- Full-stack CI definition includes PostgreSQL 17 service and Alembic upgrade/downgrade/upgrade; prior PR descriptions also disclose older SQLite-only testing. Exact-head reruns are required.
- Existing Outbox currently creates a projection synchronously in the request transaction. It is not yet an asynchronous retry/replay dispatcher.
- Existing frontend creates and lists research records but does not expose record editing. Registration/bootstrap and UI flow require E2E verification.
- Existing test_api.py forces SQLite; PostgreSQL coverage must run in a separate test process/suite.

## Work completed in CONT-003

- Created this continuation branch from the selected baseline.
- Added a dedicated PostgreSQL integration test suite using a separately configured PostgreSQL engine.
- Added an initial browser E2E suite for the real portal → Workspace → owner bootstrap → organization → project → research record → R&D Manager projection → refresh → locale → logout path.
- Added a separate pytest configuration for browser E2E.

## Evidence

Exact baseline:
- CI run 52168883516: queued at initial inspection.
- Pages run 52166166459: completed successfully.

Exact continuation commit and run links will be appended after each commit and CI completion.

## Acceptance state

No acceptance criterion is marked Verified merely because code has been added. PostgreSQL execution, browser execution, security hardening, Outbox recovery, audit, backup/restore and exact-head CI remain pending until supported by run evidence.

## Known defects observed in baseline

- Outbox delivery and R&D Manager projection are synchronous in the source request; retry, dead-letter, replay and independent consumer are absent.
- Record editing exists at API level but not in Workspace UI.
- Existing test suite uses SQLite; PostgreSQL-specific integration tests are required.
- Login throttling and a complete audit trail are absent.
- Current workspace flow and browser session restoration require E2E verification.
