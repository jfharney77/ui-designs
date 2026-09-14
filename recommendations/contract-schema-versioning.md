# Contract Schema Versioning

- **Status:** shipped
- **Depends on:** none
- **Built so far:** `frontend/src/lib/contractSchema.js`. The spec asks for unit tests of migration ordering; there are none.

## Summary
Version the agent-contract schema so imports can declare which shape they follow and older exports keep working as the schema evolves. v1 is the current four-field contract; future versions migrate forward automatically on import, and everything downstream sees only the newest shape.

## Problem
The contract schema is implicit. If a field is added or renamed later, previously exported JSON and team-maintained contract files silently fail strict validation with no upgrade path, and there is no way to tell which shape a given file intends.

## Proposed solution
Define `schema_version` as an optional top-level field on imported JSON. Two accepted envelope forms: a bare contract/array (treated as v1, today's behavior, so nothing existing breaks) or a wrapper object `{"schema_version": 1, "contracts": [...]}`. A single migration module owns the rules: `CURRENT_VERSION`, per-version validators, and `migrate(contract, fromVersion)` functions that upgrade one version step at a time (v1→v2→…). ContractJsonImport routes every import through: detect version → validate against that version's rules → migrate to current → hand to `onadd`. Unknown or future versions are rejected with one clear error ("schema_version 3 is not supported; latest supported is 2"). As a concrete v2 candidate (illustrative, not required): add optional `owner: string`, defaulting to "" on migration from v1.

## Inputs / Outputs
- Input: JSON as today, plus the optional wrapper `{schema_version, contracts}`.
- Output: contracts normalized to the current version before `onadd`; main-page state and the `intake:submitted` event always contain current-version objects, and the event detail gains `contract_schema_version: CURRENT_VERSION` so consumers know what they received.
- The migration module is data-in/data-out with no DOM access, which makes it unit-testable in node.

## UI
Nearly invisible by design. ContractJsonImport's instruction line gains one sentence stating that files may include a schema_version and which versions are supported. When a migration ran, the success line reads "3 contracts imported (upgraded from schema v1)." in the existing muted #636363 style. Version errors render as plain #CE1126 lines like all other validation errors. No badges, pills, or highlighted text.

## Implementation notes
- Put versioned validation + migration in `contract-schema.js` next to support.js, loaded by ContractJsonImport (and any future importer) via a helmet `<script src="./contract-schema.js">` exposing `window.ContractSchema`. This removes today's duplication risk between importers and gives ContractManualEntry the same rules if it ever needs them.
- ContractJsonImport keeps its parse/error/success plumbing; only the validate step changes to `ContractSchema.validateAndMigrate(parsed)` returning `{contracts, fromVersion, errors}`.
- Main page passes through untouched except adding `contract_schema_version` to the submit event detail.
- Bare v1 input must remain accepted forever — the wrapper is opt-in.
- Helmet script tags are the sanctioned way to load sibling JS; template body script tags are not allowed. Serving over HTTP is required for dc-import children regardless.

## Effort
M — the module and detection logic are straightforward, but getting migration ordering, error copy, and back-compat right needs deliberate tests.
