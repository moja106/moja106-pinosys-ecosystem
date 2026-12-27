# PinoSys Platform API — operational vertical slice

FastAPI modular API foundation for identity/session handling, organization membership, Research Workspace persistence, versioned integration events and the initial R&D Manager projection.

## Reproducible local run

Requirements: Docker Compose, Node.js 22+, npm.

1. Copy the environment template and set two independent random secrets:

```bash
cd backend
cp .env.example .env
```

Edit `.env` and replace both `POSTGRES_PASSWORD` and `BOOTSTRAP_TOKEN`. Do not commit `.env`.

2. Start PostgreSQL and the API (the API container applies Alembic migrations before serving):

```bash
docker compose up --build -d
docker compose logs -f api worker
```

3. In a second terminal, start the frontend:

```bash
cd ..
npm ci
npm run dev
```

Open http://localhost:5173 and select Workspace. Use **Initial owner setup** once with the exact `BOOTSTRAP_TOKEN` value from `backend/.env`. The bootstrap endpoint creates the first owner and initial PinoSys organization and is disabled unless a non-empty token is configured. Public registration remains disabled by default.

API readiness: http://localhost:8000/health/ready  
API documentation: http://localhost:8000/docs

Stop services with `docker compose down`. Persistent PostgreSQL data remains in the named volume. To remove the local database volume intentionally, use `docker compose down -v`; this is destructive.

## Local Python-only development

For isolated unit tests, the existing API suite uses an in-memory SQLite database. This is not a substitute for PostgreSQL acceptance tests. For PostgreSQL integration, set `DATABASE_URL` to a disposable PostgreSQL database and run:

```bash
python -m pip install -r requirements.txt
DATABASE_URL='postgresql+psycopg://…' python -m pytest -q tests/test_postgres_integration.py
```

## Authentication and ownership

- Passwords use salted scrypt hashes.
- Session tokens are random and stored as SHA-256 hashes.
- The session cookie is HttpOnly and SameSite=Lax.
- Mutating authenticated endpoints require the session CSRF token.
- Organization membership is checked server-side for tenant-scoped endpoints.
- Set `COOKIE_SECURE=true` when serving the application over HTTPS.
- Keep CORS origins exact; do not use wildcard origins with credentials.

The one-time bootstrap secret is an initial-owner mechanism, not a general registration or invitation system. Rotate/remove it after bootstrap. Login/registration throttling, password recovery, email verification, MFA and full audit history remain separate implementation work.

## Integration boundary and current limitation

Research Workspace owns its source records. The API writes a versioned outbox event in the same transaction as the research operation. The current baseline still creates the first R&D Manager projection synchronously in that transaction; it is **not** yet an independently running dispatcher and does not provide retry, dead-letter or replay semantics. CONT-003 is intended to close that gap.

## Deployment boundary

GitHub Pages is a static public preview only. It does not host this API, PostgreSQL, server sessions or background workers. Use the local Compose stack and CI for operational verification until a genuinely free persistent backend can be verified without a billing commitment.

See `docs/engineering/CONT-003_IMPLEMENTATION_RECORD.md` for current implementation and evidence status.
