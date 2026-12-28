# CONT-003 Security Assessment

## Implemented controls

- Salted scrypt password hashes.
- Random opaque session token; only SHA-256 token hash is stored.
- HttpOnly, SameSite=Lax session cookie; production Docker image defaults to Secure cookies.
- CSRF token required for state-changing authenticated operations.
- Session expiration and logout revocation.
- Organization membership checked server-side.
- Centralized server-side RBAC for owner/admin/member/viewer, with deny-by-default behavior for unknown roles.
- Organization member list/add/role-update/removal APIs; owner-only membership management and immutable owner membership through ordinary member routes.
- Membership add/role-change/removal actions are written to AuditLog.
- Users can inventory/revoke their own sessions; owners can revoke a member's sessions; session creation/last-seen timestamps and revocation audit events are implemented.
- Public registration disabled by default.
- Login, bootstrap and registration use database-backed atomic fixed-window throttles (default 10/5/5 attempts per client address per minute); hashed bucket keys avoid storing raw client addresses.
- Throttle counters are persisted in PostgreSQL and use atomic upsert semantics across API workers; SQLite implementation is exercised by unit/API tests.
- One-time owner bootstrap requires a separate environment secret and is serialized with a PostgreSQL advisory transaction lock.
- Outbox replay is restricted to organization owners.
- PostgreSQL-backed Outbox processing uses row locks, retry backoff and dead-letter state.
- Audit rows record tested authentication, organization, research and replay actions; request correlation IDs are returned in response headers.
- Audit reads are owner-scoped and ordinary application routes expose no update/delete operation for audit rows.
- Test identities and credentials are synthetic only.

## Findings and limitations

1. Initial login/bootstrap/registration throttling is implemented; edge-level abuse protection, per-account throttling, adaptive controls, alerting and distributed attack monitoring remain incomplete.
2. Audit history now covers implemented membership add/role-change/removal actions, but does not yet cover every administrative operation or every worker failure as a separate audit row.
3. Self-service session inventory/revocation and organization-owner member-session revocation are implemented and tested; device-aware session context and platform-wide user suspension remain incomplete.
4. Password reset, email verification and MFA are not implemented.
5. Initial four-role policy (owner/admin/member/viewer) and membership lifecycle are implemented and tested; custom roles, invitations, ownership transfer, user suspension and full product-specific permission namespaces remain incomplete.
6. Projection reconciliation, rebuild, tombstone handling and full out-of-order policy remain incomplete.
7. Bootstrap secret must be removed/rotated after first-owner setup; no automated secret rotation is implemented.
8. No comprehensive penetration test or privacy/PII review has been performed.

## Secret scan

The repository-wide Gitleaks scan passed on the exact candidate commit: push run 52173775354 and PR run 52173783668. Both scanned all reachable branch/tag history. Gitleaks detects supported secret patterns; it is not proof of absence of all vulnerabilities, personal data or confidential business information.

## Audit history

The append-only application audit table and writer are implemented. Recorded actions include registration/bootstrap/login/logout, organization creation, research project/record creation and updates, and owner-triggered Outbox replay. Failed login attempts are recorded without passwords or tokens. Outbox processing failures remain in Outbox retry/dead-letter state and structured worker logs; they are not yet copied into AuditLog.

Application-level append-only behavior does not prevent database administrators from modifying the underlying table.

## Assessment

The CONT-004 rate-limit and initial RBAC/membership lifecycle and session inventory/revocation code, migrations and tests passed exact-head validation at commit `6decc794c6e6d6ec0e59eed40a38709719c93aaf`. Evidence: CI https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52239276087; Full-stack validation (PostgreSQL migration rollback/re-upgrade, SQLite API/RBAC tests, PostgreSQL integration, backup/restore, Docker build and real-browser E2E) https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52239276001; Gitleaks all-history https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52239276844. This verifies the current tested slice only. Security hardening remains partial; the system is not production-ready.
