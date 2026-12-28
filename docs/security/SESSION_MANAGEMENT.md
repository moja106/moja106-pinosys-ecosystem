# Session Inventory and Revocation — CONT-004

- Version: 1.0.0
- Migration: `0005_session_inventory`
- Implementation: `backend/app/security.py`, `backend/app/main.py`
- Tests: `backend/tests/test_api.py`

## Session metadata

Each authenticated session now stores:
- Stable session ID.
- User ID.
- Created-at timestamp.
- Last-seen timestamp.
- Expiration timestamp.
- Hashed session token and CSRF token.

The raw bearer cookie value is not returned by the API. `last_seen_at` is refreshed at most once per five minutes to avoid writing on every request.

## Self-service API

- `GET /api/v1/auth/sessions` — list the current user's unexpired sessions, with creation/last-seen/expiry timestamps and a `current` indicator.
- `DELETE /api/v1/auth/sessions/{session_id}` — revoke one of the user's other sessions. Revoking the current session through this route returns 409; use logout instead.
- `DELETE /api/v1/auth/sessions/others` — revoke all other sessions while preserving the current session.
- `POST /api/v1/auth/logout` — revoke the current session and clear the cookie.

All mutation endpoints require an authenticated session and CSRF token.

## Organization-owner API

- `DELETE /api/v1/organizations/{org_id}/members/{membership_id}/sessions` — an organization owner can revoke all sessions belonging to a member. If the target is the acting owner, the current session is preserved.

The API records audit actions:
- `auth.session.revoked`
- `auth.sessions.others_revoked`
- `organization.member.sessions_revoked`

## Verification

Candidate `6decc794c6e6d6ec0e59eed40a38709719c93aaf` passed:
- Alembic upgrade/downgrade/re-upgrade including migration 0005.
- SQLite API tests for inventory, specific-session revocation, revoke-others, current-session protection, owner-driven member-session revocation and audit record.
- PostgreSQL integration and backup/restore.
- Frontend quality/build, Docker build, real-browser E2E, source manifest generation/verification and Gitleaks all-history.

Exact-head evidence for `6decc794c6e6d6ec0e59eed40a38709719c93aaf`:
- CI quality: SUCCESS https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52239276087
- Full-stack validation: SUCCESS https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52239276001
- Gitleaks all-history: SUCCESS https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52239276844

See `docs/engineering/CONT-004_EXECUTION_RECORD.md` for the canonical checkpoint and corpus details.

## Limitations

- No device fingerprint, user-agent or IP-based device metadata is stored; the inventory identifies sessions by ID and timestamps only.
- There is no global platform-superadmin session console.
- Organization-owner revocation is limited to members of that organization.
- User suspension, account recovery, email verification, MFA and adaptive risk-based session controls remain future work.
