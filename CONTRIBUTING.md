# Contributing to PinoSys

## Working principles

- Read the architecture baseline and decision register before changing boundaries.
- Preserve product ownership, versioned contracts and the separation between product data and R&D Manager projections.
- Do not introduce microservices without an evidence-backed decision.
- Keep changes small, reproducible and testable.
- Never commit secrets or real customer/research data.
- Distinguish implemented, tested, verified and owner-accepted states.

## Branching

Use a descriptive working branch. Do not push implementation directly to `main`. Propose integration through a pull request; do not merge without owner authorization.

## Changes

Include relevant tests and update architecture traceability when an implementation changes a requirement or boundary. Document decisions that affect data ownership, API contracts, security or deployment.

## Localization

New user-facing features must support Persian and English and must not assume left-to-right layout. Prefer logical CSS properties and test both directions.

## Verification

Record the exact commands and results. A successful build does not prove security, accessibility, integration correctness or production readiness.
