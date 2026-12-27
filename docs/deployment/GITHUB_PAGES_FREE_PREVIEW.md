# PinoSys — GitHub-first development and free static preview

## Operating decision

PinoSys is developed as a complete software system in this repository. The free GitHub Pages deployment is only a static presentation/preview surface; it is not the production runtime for the API or database.

No paid hosting, managed database, paid add-on, external runtime, or DNS change is part of this deployment path.

## What remains fully developed in the repository

- React + TypeScript web application and shared UI foundation.
- FastAPI backend and versioned API.
- SQLAlchemy data model and explicit Alembic migrations.
- Authentication/session and organization-scoped authorization foundation.
- Research projects and records.
- Outbox events and R&D Manager projections with provenance.
- PostgreSQL integration tests, API tests, frontend checks, and container build validation in GitHub Actions.
- Dockerfile and local development configuration for reproducible full-stack execution.

The backend is not deleted, replaced with mock APIs, or reduced to static-only source. It remains part of the engineered product and is validated in CI.

## Free preview boundary

GitHub Pages serves only the compiled frontend assets. It does not execute FastAPI, persist application data in PostgreSQL, provide server-side sessions, or make multi-user workflows operational.

Consequently, a Pages preview must not claim that login, registration, workspace persistence, organization isolation, or R&D Manager live data are operational. Those capabilities require the backend and database to be running. Do not silently substitute browser-local mock data for server-owned records.

## Automated checks and publication

The GitHub Pages workflow runs on pull requests and on pushes to main:

1. npm ci
2. TypeScript type check
3. ESLint
4. Vitest
5. Vite production build

On a public repository, a push to main also publishes dist/ through GitHub Pages. The repository must be public for GitHub Free Pages hosting. This workflow does not change repository visibility or enable Pages settings by itself.

## Full-stack local execution

The Dockerfile and backend remain available for local full-stack execution. PostgreSQL is expected as a separate local service (for example through the repository's Docker Compose configuration). Apply migrations before running the API. Never commit credentials or production data.

## Release truth

A successful static build proves that the frontend compiles. It does not prove that the full-stack product is deployed, that a live database exists, or that end-to-end workflows work against a running service. Keep design, implementation, automated test, runtime verification, deployment, and owner acceptance as separate states.
