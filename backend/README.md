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

2. Start PostgreSQL, API and Outbox worker (the API container applies Alembic migrations before serving):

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

Open http://localhost:5173 and select Workspace. Use **Initial owner setup** once with the exact `BOOTSTRAP_TOKEN` value from `backend/.env`. The bootstrap endpoint creates the first owner and initial PinoSys organization. Public registration remains disabled by default.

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

The one-time bootstrap secret is an initial-owner mechanism, not a general registration or invitation system. Rotate/remove it after bootstrap. Login, bootstrap and registration endpoints use database-backed fixed-window rate limits (defaults: 10, 5 and 5 attempts per client address per minute). The counters use atomic PostgreSQL/SQLite upserts and store only a SHA-256 digest of the scope and client address. Configure `AUTH_RATE_LIMIT_LOGIN_PER_MINUTE`, `AUTH_RATE_LIMIT_BOOTSTRAP_PER_MINUTE` and `AUTH_RATE_LIMIT_REGISTER_PER_MINUTE` to tune them. When behind a reverse proxy, configure the ASGI server's trusted proxy addresses explicitly; the application does not trust arbitrary `X-Forwarded-For` values. These controls are an initial abuse-resistance layer, not a substitute for edge/WAF protection or distributed attack monitoring. Password recovery, email verification and MFA remain deferred. The application audit trail is implemented for the documented actions, but full administrative/membership coverage remains outstanding.

## Integration boundary

Research Workspace owns its source records. Research operations write a versioned Outbox event in the same PostgreSQL transaction as the source operation. A separate PostgreSQL-backed worker processes events with row locking, at-least-once delivery, retry backoff, dead-letter state and owner-only replay. R&D Manager projections preserve source product, record, organization and event provenance. Same-event redelivery is idempotent. Exactly-once delivery is not claimed.

Projection reconciliation/rebuild, tombstone handling and full out-of-order event policy remain future work.

## Deployment boundary

GitHub Pages is a static public preview only. It does not host this API, PostgreSQL, server sessions or background workers. Use the local Compose stack and CI for operational verification until a genuinely free persistent backend can be verified without a billing commitment.

See `docs/engineering/CONT-003_IMPLEMENTATION_RECORD.md` for current implementation and evidence status.
