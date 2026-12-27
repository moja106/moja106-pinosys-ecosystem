# CONT-003 Requirement Traceability

| ID | Requirement | Implementation | Test / evidence | State |
|---|---|---|---|---|
| A01 | PostgreSQL integration tests | `backend/tests/test_postgres_integration.py`; PostgreSQL 17 CI service | Full-stack run pending exact-head execution | Implemented; verification pending |
| A02 | Fresh migration / rollback / re-upgrade | Alembic migrations 0001 and 0002 | Full-stack CI migration step | Implemented; verification pending |
| A03 | Persistence across new DB session | PostgreSQL integration test opens a new ORM session and HTTP client | PostgreSQL test suite | Implemented; verification pending |
| A04 | Browser authentication | Playwright browser workflow and one-time owner bootstrap | Browser E2E job | Implemented; verification pending |
| A05 | Session cookie and CSRF | Existing session implementation; mutating API requires CSRF | Existing API tests; browser workflow | Partial; deeper cookie assertions pending |
| A06 | Tenant isolation | Membership checks and organization-scoped queries | SQLite and PostgreSQL tenant tests | Implemented; verification pending |
| A07 | Research CRUD end-to-end | Workspace forms and API create/list/update | Browser E2E workflow | Implemented; verification pending |
| A08 | Refresh persistence | Browser reload and PostgreSQL-backed records | Browser E2E workflow | Implemented; verification pending |
| A09 | R&D Manager source projection | Independent Outbox worker creates source-traceable projection | PostgreSQL worker tests and browser E2E | Implemented; verification pending |
| A10 | Retry, dead-letter and replay | PostgreSQL worker; owner-only replay endpoint | PostgreSQL integration suite passed on f415c1f | Tested; exact-head verification pending |
| A11 | Idempotent event handling | Unique `source_event_id` and worker existence check | Duplicate-specific regression test still pending | Partial |
| A12 | Audit history | AuditLog model, writer, correlated request IDs, owner-scoped read API | PostgreSQL audit assertions passed on f415c1f | Implemented; exact-head verification pending |
| A13 | Unauthorized access | Session and membership checks | Existing API tests; broader negative E2E pending | Partial |
| A14 | Backup and restore | Not implemented yet | None | Not started |
| A15 | Versioned contract validation | Version 1.0 payload fields validated by worker | Worker tests; formal schema compatibility tests pending | Partial |
| A16 | Persian RTL | Existing Workspace RTL; browser E2E begins Persian | Browser E2E job | Implemented; verification pending |
| A17 | English LTR | Locale switch in Workspace | Browser E2E job | Implemented; verification pending |
| A18 | Free static preview | GitHub Pages Actions workflow | Baseline Pages deployment success; new preview rerun pending | Verified at baseline only |
| A19 | Reproducible local full stack | PostgreSQL Compose + API + separate Vite dev server + worker | Documentation and CI; clean-machine rehearsal pending | Implemented; verification pending |
| A20 | Documentation accuracy | CONT-003 record, runbook, traceability and evidence docs | Review in progress | Partial |

## State rules

- Implemented means code exists.
- Tested means a test was executed.
- Verified requires successful evidence against the exact evaluated commit.
- Blocked requires an identified external dependency.
- Not applicable requires explicit justification.

No pending test is represented as verified.
