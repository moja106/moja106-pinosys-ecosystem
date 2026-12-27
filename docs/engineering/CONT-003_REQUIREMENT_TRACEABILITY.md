# CONT-003 Requirement Traceability

| ID | Requirement | Implementation | Exact-head evidence | State |
|---|---|---|---|---|
| A01 | PostgreSQL integration tests | Dedicated suite and PostgreSQL 17 CI service | Full-stack run 52173775423 | Verified |
| A02 | Fresh migrations and rollback/re-upgrade | Alembic 0001–0003 | Full-stack run 52173775423 | Verified |
| A03 | Persistence across new DB session | New ORM session and HTTP client assertions | PostgreSQL suite in 52173775423 | Verified |
| A04 | Browser authentication | One-time owner bootstrap and session workflow | Playwright in 52173775423 | Verified |
| A05 | Session/CSRF enforcement | Hashed opaque session, HttpOnly/SameSite cookie, CSRF checks | API suite and browser logout/protected route in 52173410595 | Verified for tested paths; broader cookie/expiry cases remain |
| A06 | Tenant isolation | Server-side membership and organization scoping | PostgreSQL tenant tests in 52173410595 | Verified |
| A07 | Research CRUD end-to-end | Workspace create/list/edit and API | Playwright in 52173775423 | Verified |
| A08 | Refresh persistence | Browser reload and DB-backed records | Playwright in 52173775423 | Verified |
| A09 | R&D Manager projection | Independent Outbox worker and source provenance | PostgreSQL + browser E2E in 52173775423 | Verified |
| A10 | Retry, dead-letter and replay | Backoff, terminal state and owner-only replay | PostgreSQL integration suite in 52173775423 | Verified |
| A11 | Idempotent event handling | Stable event ID and unique source-event projection check | Same-event redelivery test in 52173410595 | Verified |
| A12 | Audit history | AuditLog writer, correlation ID and owner-scoped read API | PostgreSQL audit assertions in 52173775423 | Tested; coverage of all admin/membership actions remains partial |
| A13 | Unauthorized access | Session and tenant authorization | PostgreSQL tests and browser post-logout 401 in 52173410595 | Verified for tested paths |
| A14 | Backup and restore | pg_dump/pg_restore scripts and clean target restore | Backup/restore step in 52173775423 | Verified |
| A15 | Versioned contract validation | Version 1.0 payload validation and unsupported-version rejection | Outbox integration tests in 52173410595 | Tested; formal compatibility matrix remains |
| A16 | Persian RTL | Existing RTL Workspace | Browser E2E in 52173775423 | Verified |
| A17 | English LTR | Locale switch with persisted session | Browser E2E in 52173775423 | Verified |
| A18 | Free static preview | GitHub Pages GitHub Actions workflow | Earlier Pages deployment success; this PR branch is not deployed | Verified at prior preview baseline only |
| A19 | Reproducible local full stack | Compose PostgreSQL/API/worker and documented Vite frontend | Equivalent stack exercised in CI; local clean-machine rehearsal not separately performed | Tested in CI; local rehearsal pending |
| A20 | Documentation accuracy | Implementation, traceability, test, security, database and deployment records | Review in progress on this candidate | Partial pending final review |

## State rules

- Implemented means code exists.
- Tested means a test was executed.
- Verified requires successful evidence against the exact evaluated commit.
- Blocked requires an identified external dependency.
- Not applicable requires explicit justification.

No pending item is represented as verified.
