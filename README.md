# PinoSys R&D Ecosystem

**Mission:** `PINOSYS-ECOSYSTEM-FOUNDATION-001`  
**Architecture authority:** Original PinoSys ecosystem architecture, reconciled with [GAOE Mission #4](https://github.com/moja106/governed-ai-operating-environment/issues/4).  
**Status:** Foundation implementation in progress; not production-ready.

PinoSys is a bilingual (Persian/English), cloud-first ecosystem of independently bounded software products for research, technology development and product development, integrated with a central R&D management application.

## Architecture at a glance

- **PinoSys Web Platform / Portal & Product Hub:** public entry, product discovery and authenticated workspace navigation.
- **PinoSys Shared Platform:** identity/access, organization/team, project/workflow primitives, shared documents/knowledge, notifications, audit/activity and API/integration conventions.
- **Independent Product Applications:** Research & Knowledge, Technology Development and Product Development; each retains its domain boundaries, operational data ownership, versioning and release lifecycle.
- **PinoSys R&D Manager:** central portfolio and R&D management using governed projections and versioned contracts; it does not directly own or write product operational databases.
- **GAOE:** external engineering governance and evidence environment; never a PinoSys runtime dependency.

Initial implementation favors a modular architecture. Independently deployable product boundaries are preserved; microservices are not introduced without demonstrated need.

## Repository status

This repository is the PinoSys ecosystem foundation repository. It does not imply that every future product must share one repository. Repository boundaries must follow the approved product and platform boundaries.

## Documentation

- [Architecture baseline](docs/architecture/ARCHITECTURE_BASELINE.md)
- [Architecture traceability](docs/architecture/ARCHITECTURE_TRACEABILITY.md)
- [Decision register](docs/governance/DECISION_REGISTER.md)
- [Assumptions and blockers](docs/governance/ASSUMPTIONS_AND_BLOCKERS.md)

## Development status

The initial portal prototype (0.1.0) is a design/content reference only. It has no backend, authentication, persistence, real product workflows, API integration or deployment. No capability is considered operational until implemented and verified with evidence.

## Governance

Routine reversible engineering decisions may proceed when supported by the architecture. Production deployment, DNS changes, paid resources, secret/account changes, irreversible operations and merges into `main` require the applicable owner authorization. Technical verification and owner acceptance are separate states.
