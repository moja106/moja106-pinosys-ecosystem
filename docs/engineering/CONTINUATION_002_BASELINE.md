# Continuation 002 — Recovery Baseline

**Mission:** `PINOSYS-ECOSYSTEM-FOUNDATION-001`  
**Continuation:** `PINOSYS-ECOSYSTEM-CONT-002`  
**Recovery date:** 2026-12-27

## Verified GitHub state

- Primary repository: `moja106/moja106-pinosys-ecosystem` — private; default branch `main`.
- `main`: `d464307327e416fbf58a26f0292c05f7b0774d2a`.
- CONT-001 branch: `foundation/cont-001-architecture-bootstrap` at `6f944056c4792dc2984fd73963e7a8af52e0c0d6`.
- PR #1: open, draft, unmerged; head is CONT-001 branch; base is `main`.
- GAOE mission control: [Issue #4](https://github.com/moja106/governed-ai-operating-environment/issues/4).
- Public Preview: `moja106/pinosys-preview`, public and Pages-enabled; it is not the backend or private source repository.
- Latest observed CONT-001 PR CI: run [52144568662](https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52144568662), success, for SHA `6f944056...`.
- Preview artifact workflow run [52144566291](https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52144566291), success, same SHA.

## Architecture preserved

The existing baseline and decision register retain Web Platform, Shared Platform, independently bounded Product Applications, R&D Manager and external GAOE governance. Product-owned data, versioned contracts, modular-first architecture and no direct cross-product database writes remain binding.

## CONT-002 branch

A separate branch was created from the verified CONT-001 head: `foundation/cont-002-operational-ecosystem`. No changes were made to `main`; PR #1 was not merged or rewritten.

## Initial implementation added

- Python/FastAPI API application, SQLAlchemy persistence model and PostgreSQL driver.
- User registration/login, opaque hashed session tokens, HttpOnly cookie, CSRF header validation, organization membership and server-side tenant scoping.
- Research project and record APIs.
- Transactional outbox event and R&D Manager projection for research record creation, contract version `1.0`.
- Dockerfile, Compose development environment, environment example and Alembic migration scaffold.
- API tests and a least-privilege GitHub Actions validation workflow.

## Important implementation limitations

- The API has not yet been deployed or connected to the React Portal.
- The initial projection is created transactionally alongside the outbox event; a separately scheduled/retrying dispatcher is not implemented.
- Registration remains open for bootstrap/testing and must be restricted before public exposure.
- Password reset, email verification, MFA, login rate limiting, full audit history, update propagation, document storage and notifications are not yet implemented.
- Schema creation via `AUTO_CREATE_SCHEMA` is intended only for local bootstrap; production must use Alembic migrations.
- The current implementation is a backend vertical-slice foundation, not a production-ready identity platform.

## Verification

Verification is pending the first CONT-002 workflow run. No test or deployment success is claimed in this baseline.
