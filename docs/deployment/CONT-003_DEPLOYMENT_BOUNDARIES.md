# CONT-003 Deployment Boundaries

## Public preview

https://moja106.github.io/moja106-pinosys-ecosystem/

GitHub Pages serves static frontend assets only. It does not run FastAPI, PostgreSQL, server sessions, the Outbox worker or persistent multi-user workflows. Do not enter credentials or research data into a static preview that is not connected to a backend.

## Local operational environment

The reproducible target is:
- PostgreSQL 17 via Docker Compose.
- FastAPI container with Alembic migrations.
- Separate PostgreSQL-backed Outbox worker.
- Vite development server for the frontend.

The local HTTP Compose configuration sets `COOKIE_SECURE=false`; HTTPS deployments must set it to true.

## CI environment

GitHub Actions runs backend, PostgreSQL, frontend/container and browser validation. CI services are ephemeral test infrastructure and do not provide a persistent public application backend.

## Hosting and cost boundary

No paid host, managed database, paid cloud VM, trial, billing change or DNS modification is authorized. A persistent public backend remains unavailable until a free provider can be verified against quotas, persistence, sleep behavior, regions and account requirements without financial commitment.

## Deployment claims

A Pages deployment is not a backend deployment. A Docker image build is not a running service. A successful CI run is not production readiness or owner acceptance.
