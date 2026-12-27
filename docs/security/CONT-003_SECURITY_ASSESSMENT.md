# CONT-003 Security Assessment

## Implemented baseline controls

- Salted scrypt password hashes.
- Random opaque session token; only SHA-256 token hash is stored.
- HttpOnly, SameSite=Lax session cookie.
- CSRF token required for state-changing authenticated operations.
- Session expiration and logout revocation.
- Organization membership checked server-side.
- Public registration disabled by default.
- One-time owner bootstrap requires a separately configured secret and is serialized with a PostgreSQL advisory transaction lock.
- Outbox replay is restricted to organization owners.
- Compose uses local HTTP cookie configuration; HTTPS deployments must set `COOKIE_SECURE=true`.
- Test identities and credentials are synthetic only.

## Findings and limitations

1. Login and bootstrap throttling are not implemented.
2. Full audit history is not implemented.
3. Session inventory and administrative revocation are not implemented.
4. Password reset, email verification and MFA are not implemented.
5. Role/permission model is currently minimal; owner/member is not yet a complete authorization policy.
6. The public Pages site is static and must not collect or store credentials.
7. Bootstrap secret must be removed/rotated after first-owner setup; no automated secret rotation is implemented.
8. No comprehensive penetration test or privacy/PII review has been performed.

## Security scan evidence

The earlier repository-wide Gitleaks scan passed on the earlier repository state. It is not proof of absence of all vulnerabilities or personal information. Re-run secret scanning after CONT-003 changes and review screenshots, fixtures, logs and public docs before final delivery.

## Audit history

An append-only application audit table and writer are now implemented. Successful registration/bootstrap/login/logout, organization creation, research project/record creation and updates, and owner-triggered Outbox replay are recorded. Request correlation IDs are attached to responses and associated audit entries. Audit reads are owner-scoped. The application exposes no ordinary update/delete endpoint for audit rows; database administrators remain outside this application-level immutability boundary.

Failed login attempts are recorded without storing passwords or tokens. Outbox processing failures are retained in the event's retry/dead-letter state and structured worker logs; they are not yet copied into the audit table.

## Assessment

Security hardening is partial. The current state is not production-ready and must not be described as such.
