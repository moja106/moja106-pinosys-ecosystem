# Organization RBAC Policy — CONT-004

- Version: 1.0.0
- Mission: `PINOSYS-ECOSYSTEM-EVOLUTION-001-CONT-004`
- Implementation: `backend/app/authorization.py`
- API: `backend/app/main.py`
- Tests: `backend/tests/test_api.py`

## Roles and permissions

Authorization is evaluated server-side for every organization-scoped request. A membership is required before a permission is evaluated; missing membership is returned as 404 to avoid disclosing organization existence.

| Permission | Owner | Admin | Member | Viewer |
|---|---:|---:|---:|---:|
| `organization.members.read` | Yes | Yes | No | No |
| `organization.members.manage` | Yes | No | No | No |
| `research.read` | Yes | Yes | Yes | Yes |
| `research.write` | Yes | Yes | Yes | No |
| `audit.read` | Yes | Yes | No | No |
| `integration.read` | Yes | Yes | Yes | Yes |
| `integration.replay` | Yes | Yes | No | No |

Unknown or malformed persisted role values grant no permissions.

## Membership lifecycle API

All mutation endpoints require a valid authenticated session and CSRF token.

- `GET /api/v1/organizations/{org_id}/members` — owner/admin.
- `POST /api/v1/organizations/{org_id}/members` — owner only; adds an existing account by normalized email and assigns admin/member/viewer.
- `PATCH /api/v1/organizations/{org_id}/members/{membership_id}` — owner only; changes an existing non-owner membership role.
- `DELETE /api/v1/organizations/{org_id}/members/{membership_id}` — owner only; removes a non-owner membership without deleting the user account.

Membership changes write audit actions:
- `organization.member.added`
- `organization.member.role_changed`
- `organization.member.removed`

## Safety constraints

- An owner membership cannot be changed or removed through the member-management endpoints.
- The API does not permit assigning the owner role through ordinary member creation or role update.
- Member addition requires an existing user account; email invitation/delivery is not implemented.
- All authorization checks occur server-side; hiding UI controls is not a security boundary.
- Product-owned records remain organization-scoped and are not directly mutated by R&D Manager projections.

## Verification

The exact candidate `028247c52f6ca6ecf6cf2b15751ed27f8f835bf9` passed:
- SQLite API tests for viewer read-only behavior, member write permission, owner-only membership management, role changes, removal and owner immutability.
- PostgreSQL integration and migration tests.
- Frontend type/lint/unit/build and container build.
- Real-browser E2E for the existing Research Workspace workflow.
- Gitleaks all-history scan.

See the canonical execution record for exact workflow run links. The RBAC implementation itself was introduced and first tested at `7aeaebf97b01b690ce308892f0604e06ceb2d4ad`; subsequent candidate c849 re-ran the same tests successfully.

## Session controls

- Users can list their own unexpired sessions, revoke an individual other session, or revoke all other sessions while preserving the current session.
- Logout revokes the current session.
- Organization owners can revoke all sessions for a member; the acting owner session is preserved.
- Session creation, last-seen and expiry timestamps are available; revocation actions are audited.
- Details and limits are specified in `docs/security/SESSION_MANAGEMENT.md`.

## Known limitations

This is an initial organization RBAC implementation, not a complete IAM product. Still required:
- Invitation and account activation lifecycle.
- Ownership transfer and recovery of an organization with no active owner.
- Fine-grained custom roles and product-specific permission namespaces.
- User-facing membership administration UI.
- Session inventory, per-session revocation and administrative user suspension.
- MFA, password reset and email verification.
- Authorization decision audit for denied access and a broader policy regression matrix.
