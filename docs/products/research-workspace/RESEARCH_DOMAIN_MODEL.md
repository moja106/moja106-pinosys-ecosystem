# Research Workspace — Typed Domain Model

- Product: PS-R-01 Research Workspace
- Mission: `PINOSYS-ECOSYSTEM-EVOLUTION-001-CONT-004`
- Maturity: DEVELOPMENT
- Backend model: `ResearchArtifact`, `ResearchArtifactLink`
- Migration: `0006_research_artifacts`
- Frontend: `src/ResearchArtifactsPanel.tsx`

## 1. Domain concepts

The first structured research vertical slice distinguishes nine artifact types:

| Type | Meaning |
|---|---|
| `question` | Research question the project investigates |
| `hypothesis` | Testable proposition related to a question |
| `method` | Research method or protocol |
| `activity` | Executable research activity |
| `observation` | Recorded observation produced by an activity |
| `evidence` | Evidence item with source provenance |
| `finding` | Evidence-informed research finding |
| `argument` | Structured reasoning using findings/evidence |
| `conclusion` | Conclusion supported or qualified by an argument |

These are typed domain artifacts, not interchangeable title/content notes. Each stores:
- Stable artifact ID and logical ID.
- Organization and project ownership.
- Artifact type.
- Title and narrative content.
- Lifecycle status.
- Version number.
- Structured JSON data for type-specific attributes.
- Provenance JSON.
- Creator and timestamps.
- Superseded-version reference.

The current model uses a shared typed artifact table with explicit type constraints and typed relations. It does not yet provide a separate physical table and dedicated schema for every artifact type.

## 2. Traceability relationships

Relationships are stored independently in `ResearchArtifactLink`, with foreign keys to both artifacts, project/organization ownership, relation type, creator and timestamp.

Allowed relationship matrix:

| Source | Target | Allowed relation |
|---|---|---|
| Question | Hypothesis | `motivates` |
| Question | Method | `investigates` |
| Hypothesis | Method | `tests` |
| Method | Activity | `guides` |
| Activity | Observation | `produces` |
| Evidence | Finding | `supports`, `challenges` |
| Finding | Argument | `premise_of` |
| Evidence | Argument | `supports`, `challenges` |
| Argument | Conclusion | `supports`, `qualifies` |
| Finding | Question | `answers` |

The API rejects invalid type/relation combinations, self-links, cross-project links and duplicate links.

## 3. Provenance and evidence

Evidence creation requires at least one source locator:
- `source_uri`
- `source_record_id`
- `content_sha256`
- `dataset_id`

The current UI captures a source URI. The API can retain the other provenance keys for integrations and later data-management capabilities. Evidence is not treated as verified merely because it was registered.

## 4. Version semantics

- A new artifact starts at version 1 with a stable logical ID.
- A new version is created as a separate row with the same logical ID and an incremented version.
- The new version references the previous version through `supersedes_id`.
- The previous version is retained and marked `superseded`; its content and provenance are not overwritten.
- Version creation must start from the latest version; branching from an older version is rejected.
- Archived artifacts cannot be versioned.

## 5. API surface

- `POST /api/v1/research/artifacts`
- `GET /api/v1/research/artifacts?project_id=...`
- `GET /api/v1/research/artifacts/{artifact_id}`
- `POST /api/v1/research/artifacts/{artifact_id}/links`
- `GET /api/v1/research/artifacts/{artifact_id}/links`
- `POST /api/v1/research/artifacts/{artifact_id}/versions`
- `GET /api/v1/research/artifacts/{artifact_id}/versions`

All operations are organization/project scoped. Read/write permissions are enforced server-side through the organization RBAC policy. Create, link and version operations write audit events.

## 6. User interface

The Research Workspace now provides a bilingual Persian/English panel to:
- Create and list typed research artifacts.
- Capture evidence source URI.
- Enter structured JSON attributes.
- Create valid traceability links.
- Inspect incoming/outgoing relations.
- Create a new artifact version without overwriting prior content.

The browser E2E workflow creates a question, evidence and finding, links evidence to finding, creates a new evidence version, and continues the existing record-to-R&D-Manager projection workflow.

## 7. Verification

Candidate `e555710f079202d5cfe6abaa45c12cca378aebce` passed:
- CI quality.
- TypeScript, lint, frontend unit tests and production build.
- PostgreSQL migration upgrade/downgrade/re-upgrade through migration 0006.
- SQLite API tests for all nine artifact types, provenance requirement, typed relationships, cross-project isolation, version history and viewer write denial.
- PostgreSQL integration and backup/restore.
- Docker build.
- Real-browser E2E including artifact creation, relation creation and versioning.
- Source manifest generation/verification and Gitleaks all-history.

Exact run links are in the canonical CONT-004 execution record.

## 8. Boundaries and remaining work

- The legacy `ResearchRecord` workflow remains in place for compatibility and currently feeds the R&D Manager projection through Outbox.
- New typed `ResearchArtifact` events are not yet published to the R&D Manager. A versioned contract, Outbox event mapping and projection reconciliation are required before management integration.
- Per-type structured schemas and validation are still needed; `structured_data` is currently a JSON extension point.
- Formal methodology templates, source discovery/citation management, file/dataset attachment management, collaboration, review/approval and controlled research lifecycle transitions remain incomplete.
- No conclusion or finding is automatically considered scientifically verified; review criteria and evidence sufficiency are not yet implemented.

This is a meaningful Research Workspace development slice, not a complete research information management product.
