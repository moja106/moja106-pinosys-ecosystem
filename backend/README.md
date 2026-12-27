# PinoSys Platform API — initial operational slice

FastAPI modular API foundation for identity/session handling, organization membership, Research Workspace persistence, a versioned integration outbox and the first R&D Manager research projection.

## Run locally

Requires Python 3.12+ and PostgreSQL 17+ (or Docker Compose).

```bash
cd backend
cp .env.example .env
# Set POSTGRES_PASSWORD in the shell before starting Compose.
export POSTGRES_PASSWORD='use-a-long-random-local-secret'
docker compose up --build
```

API documentation: http://localhost:8000/docs

For local development with SQLite, install `requirements.txt`, set `DATABASE_URL=sqlite:///./pinosys.db` and `AUTO_CREATE_SCHEMA=true`, then run `uvicorn app.main:app --reload`.

## First-use flow

1. POST `/api/v1/auth/register` or `/api/v1/auth/login`.
2. Keep the returned `csrf_token` in application memory; the session cookie is HttpOnly.
3. POST `/api/v1/organizations` with `X-CSRF-Token`.
4. Use the returned organization ID in `X-Organization-Id`.
5. Create projects and research records under `/api/v1/research`.
6. Read the management projection from `/api/v1/rdm/research-projections`.

The API currently creates a transactionally coupled outbox event and projection for a new research record. This proves the first integration path but is not yet a separately scheduled outbox dispatcher. Schema auto-creation is for local bootstrap only; production requires versioned migrations before deployment.

## Security notes

Passwords are stored as salted scrypt hashes. Session tokens are random, stored only as SHA-256 hashes, and issued in HttpOnly SameSite=Lax cookies. Mutating authenticated endpoints require the session CSRF token. Set `COOKIE_SECURE=true` behind HTTPS. Configure exact CORS origins; do not use wildcard origins with credentials.

Registration is currently open for bootstrap/testing. Before public deployment, registration must be invitation-controlled or otherwise protected and rate-limited. Password reset, email verification, MFA, rate limiting, account recovery and full audit trails are not yet implemented.

## Status

Implemented source, not yet CI-verified or deployed. See mission continuation evidence for tested scope and limitations.
