# CONT-003 Test Evidence Ledger

## Verified exact candidate

Branch: `foundation/cont-003-operational-verification`  
Commit: `e4a73c51d45a597c0fd15421f2aa439a80b5e78b` (final exact-head candidate; earlier checkpoint evidence below is historical)

### Full-stack validation
- Final exact-head PR validation: https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52174011060 — **success**
- Final exact-head independent CI: https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52174005103 — **success**

Both runs completed all three jobs successfully.

**Backend and migrations**
- Python compilation.
- PostgreSQL 17 service.
- Alembic upgrade → downgrade → upgrade.
- SQLite unit/API regression suite.
- PostgreSQL integration suite, including fresh sessions, persistence, tenant isolation, audit entries, Outbox retry/dead-letter/replay and same-event redelivery.
- Logical backup, archive validation, restore to a separate database and restored-row assertion.

**Frontend and container**
- npm clean installation and dependency audit.
- TypeScript.
- ESLint.
- Vitest.
- Vite production build.
- Production Docker image build.

**Browser E2E**
- Real Chromium browser; no mocked primary workflow.
- Public portal → Workspace.
- One-time owner bootstrap.
- Organization creation and selection.
- Research project creation.
- Research record creation and retrieval.
- Independent Outbox worker delivery and R&D Manager projection.
- Research record edit through Workspace UI.
- Browser refresh and persisted data verification.
- Persian RTL and English LTR switch.
- Logout and protected API rejection.

### Independent CI
- Final exact-head Gitleaks: https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52174005118 and https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52174011015 — **success**.

### Historical failures retained
- Earlier TypeScript failure caused by missing bilingual edit labels; corrected.
- Earlier E2E failures exposed runner incompatibility, owner-bootstrap FK ordering, organization-selection reset/race and ambiguous duplicate record-title locators. Each defect was corrected and the final exact-head Full-stack runs passed.

### Evidence artifacts
The Full-stack runs upload Playwright screenshots and API/Vite/Outbox logs as `pinosys-browser-e2e-diagnostics` artifacts with seven-day retention. Gitleaks scanned all reachable branches/tags and history successfully on the exact candidate commit.

### Remaining evidence
- Perform final public content/privacy review.
- Generate a separate SHA-256 manifest for the significant source and evidence artifacts.
- Free public backend research remains informational only; no provider activated.
- Full production-readiness assessment and owner acceptance remain outstanding.

Do not reuse green runs from earlier commits as evidence for later commits.
