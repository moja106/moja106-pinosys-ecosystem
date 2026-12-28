# PinoSys Source Corpus Manifest

- Mission: `PINOSYS-ECOSYSTEM-EVOLUTION-001-CONT-004`
- Generator: `scripts/source_manifest.mjs`
- CI workflow: `.github/workflows/cont-002-backend.yml`
- Manifest artifact: `pinosys-source-manifest.json`

## Purpose

Generate a deterministic, machine-verifiable inventory of the tracked repository source corpus for a specific source commit. The manifest includes:

- Artifact ID and schema version.
- Product/repository identity.
- Exact source commit and branch.
- File count and total size.
- Every Git-tracked file path, byte size and SHA-256 digest.
- Frontend package name/version and dependency/dev-dependency inventory.
- Backend requirements inventory.

The manifest is generated in the full-stack validation workflow after the frontend/container build, verified against the checked-out Git tree, and uploaded as a workflow artifact with 90-day retention.

## Reproduce locally

From the repository root:

```bash
node scripts/source_manifest.mjs generate --output artifacts/pinosys-source-manifest.json
node scripts/source_manifest.mjs verify --manifest artifacts/pinosys-source-manifest.json
```

For a reproducible candidate identity, set `PINOSYS_SOURCE_COMMIT` and `PINOSYS_SOURCE_BRANCH` to the exact candidate SHA and branch before generation.

## Latest verified sample

- Source commit: `c849016fa3f58b8ef3f7779a2fd7b937209f72f2`
- CI run: https://github.com/moja106/moja106-pinosys-ecosystem/actions/runs/52238319467
- Tracked files: 76
- Total tracked size: 376,328 bytes
- Manifest JSON SHA-256: `b2398e920e7d5d56208e9e1092f13f64478c4109f701cf1412742da592da62e4`
- Initial artifact ID: `18026312910`

## Integrity semantics

- SHA-256 is calculated over the exact bytes of each tracked file.
- Files are ordered by normalized repository-relative path.
- Verification recalculates the tracked file inventory, sizes, digests and dependency metadata.
- Any changed, added or removed tracked file causes verification failure.
- Generated manifest output is not part of its own file inventory, avoiding a self-referential hash.
- Untracked build outputs, installed dependencies and ignored files are outside this source-corpus manifest.

## Limitations and ASAMES-002 relationship

This manifest is the machine-verifiable repository corpus component. It does not by itself close the complete ASAMES-002 corpus gate. The historical `PinoSys_Ecosystem_Foundation_Prototype_0.1.0.zip` remains unavailable in the current runtime/Library, and external administrative configuration such as branch rulesets cannot be read through the current integration. Those gaps remain separately registered in the CONT-004 execution record.

A passing manifest verifies file integrity and inventory, not semantic correctness, security, test success, operational readiness or owner acceptance.
