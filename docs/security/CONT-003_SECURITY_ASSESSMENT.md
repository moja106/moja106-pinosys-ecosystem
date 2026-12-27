# CONT-003 Security Assessment

## Implemented controls

- Salted scrypt password hashes.
- Random opaque session token; only SHA-256 token hash is stored.
- HttpOnly, SameSite=Lax session cookie; production Docker image defaults to Secure cookies.
- CSRF token required for state-changing authenticated operations.
- Session expiration and logout revocation.
- Organization membership checked server-side.
- Public registration disabled by default.
- One-time owner bootstrap requires a separate environment secret and is serialized with a PostgreSQL advisory transaction lock.
- Outbox replay is restricted to organization owners.
- PostgreSQL-backed Outbox processing uses row locks, retry backoff and dead-letter state.
- Audit rows record tested authentication, organization, research and replay actions; request correlation IDs are returned in response headers.
- Audit reads are owner-scoped and ordinary application routes expose no update/delete operation for audit rows.
- Test identities and credentials are synthetic only.

## Findings and limitations

1. Login/bootstrap throttling and broader abuse protection are not implemented.
2. Audit history is implemented but does not yet cover every membership/role change or every worker failure as a separate audit row.
3. Session inventory and administrative revocation are not implemented.
4. Password reset, email verification and MFA are not implemented.
5. Role/permission model remains minimal (owner/member), not a complete authorization policy.
6. Projection reconciliation, rebuild, tombstone handling and full out-of-order policy remain incomplete.
7. Bootstrap secret must be removed/rotated after first-owner setup; no automated secret rotation is implemented.
8. No comprehensive penetration test or privacy/PII review has been performed.

## Secret scan

The earlier repository-wide Gitleaks scan passed on the earlier repository state. A new scan over all reachable branches/tags is being triggered for the final CONT-003 code. Gitleaks detects supported secret patterns; it is not proof of absence of all vulnerabilities, personal data or confidential business information.

## Audit history

The append-only application audit table and writer are implemented. Recorded actions include registration/bootstrap/login/logout, organization creation, research project/record creation and updates, and owner-triggered Outbox replay. Failed login attempts are recorded without passwords or tokens. Outbox processing failures remain in Outbox retry/dead-letter state and structured worker logs; they are not yet copied into AuditLog.

Application-level append-only behavior does not prevent database administrators from modifying the underlying table.

## Assessment

Security hardening is materially improved and tested, but remains partial. The current state is not production-ready and must not be described as such.
