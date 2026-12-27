# ADR-013 — Initial backend implementation technology

**Status:** Provisional implementation decision; review required before production architecture freeze.  
**Date:** 2026-12-27  
**Mission:** PINOSYS-ECOSYSTEM-FOUNDATION-001 / CONT-002

## Context

The existing Portal is React + TypeScript + Vite. The first operational slice requires a durable relational backend, authentication/session handling, tenant-scoped APIs, research persistence and versioned integration.

The architecture baseline names a TypeScript backend as preferable where technically justified, but does not mandate it. PostgreSQL, modular boundaries, product-owned data and versioned contracts are binding; backend language/framework is an implementation choice.

## Decision made for this continuation

The first backend slice was implemented with Python 3.12, FastAPI, SQLAlchemy 2, Psycopg 3 and Alembic, with PostgreSQL as the intended production database. The API remains a modular application boundary; this does not authorize splitting into microservices.

## Rationale

- FastAPI provides typed request validation and generated OpenAPI documentation with a small implementation surface.
- SQLAlchemy and Alembic provide relational persistence and schema evolution.
- The API can be independently packaged and deployed while preserving the approved product/shared-platform boundaries.
- The choice enabled delivery of a tested vertical API slice without adding a Node backend framework and another large dependency graph to the existing Vite frontend.

## Trade-offs and unresolved validation

- This introduces a Python runtime alongside the TypeScript frontend.
- A TypeScript backend could reduce language fragmentation and improve shared schema/type reuse.
- The current implementation does not yet include generated TypeScript clients from OpenAPI.
- The decision has not been validated against actual cloud hosting, operational support capacity or a full comparative benchmark.

## Consequences

- Keep API contracts language-neutral and versioned; do not expose SQLAlchemy models as public contracts.
- Generate or validate frontend API types from OpenAPI before expanding the integration surface.
- Reassess FastAPI versus a TypeScript backend before production architecture freeze, based on deployment constraints, maintainability, security and developer workflow.
- No rewrite is authorized solely to achieve language uniformity; retain the current implementation unless evidence justifies a change.
