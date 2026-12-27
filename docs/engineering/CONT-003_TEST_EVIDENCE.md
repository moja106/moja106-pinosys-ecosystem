# CONT-003 Test Evidence Ledger

## Current exact-head checks

Working branch: `foundation/cont-003-operational-verification`

Last confirmed commit at the time of this record: `7202b2fc66a4c7dc7f541c37eac0ee7209387858`.

- CI run 52169564285: **success** on the exact commit above. npm dependency audit, TypeScript, ESLint, Vitest and Vite production build all passed.
- Full-stack run 52169893040 on `f415c1fea54897ffed384fbde7e558fc33313f83`: backend/migration and frontend/container jobs succeeded, including PostgreSQL integration and backup/restore. Browser job failed before app startup because Playwright 1.52.0 does not support Ubuntu 26.04. Runner was changed to Ubuntu 24.04; a fresh exact-head run is required.
- Earlier Full-stack run 52169308630 failed at TypeScript because the bilingual edit/save/cancel labels were missing. That defect was corrected in commit `7202b2f`; the exact-head CI run then passed. The earlier failed run is retained as failure evidence, not concealed.

## Test layers added

1. Existing SQLite API regression suite: `backend/tests/test_api.py`.
2. PostgreSQL-backed integration suite: `backend/tests/test_postgres_integration.py`.
3. Real browser suite: `backend/tests/test_browser_e2e.py`, configured by `backend/pytest-e2e.ini`.
4. PostgreSQL migration upgrade → downgrade → upgrade in the full-stack workflow.
5. Outbox worker tests cover success, persistence, retry, dead-letter and owner replay.

## Evidence still required

- Successful exact-head Full-stack validation.
- Successful exact-head browser E2E job.
- Playwright screenshot/trace or artifact from a successful run.
- Backup and restore rehearsal.
- Security and dependency scan against final candidate.
- Public Pages deployment corresponding to the final approved preview branch head.

Do not reuse a green run from an earlier commit as evidence for later commits.
