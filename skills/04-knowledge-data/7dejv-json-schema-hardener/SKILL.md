---
name: 7dejv-json-schema-hardener
description: Repair ambiguous JSON Schema contracts with tested, backward-compatible constraints.
---

# JSON Schema hardener

## Procedure
1. Inspect the owning contract, declared dialect, actual consumers, fixtures and installed validator. Do not create a replacement schema for a product owned elsewhere.
2. Identify concrete observed invalid inputs or missing business constraints. Change only affected fields. Use explicit required fields, enums, types, conditional rules and additionalProperties as appropriate; distinguish missing, null and empty.
3. Check all existing valid fixtures plus boundary/negative cases in the same dialect. Verify format checking is actually enabled. Compare old/new acceptance; classify breaking changes and propose migration before rollout.
4. Keep semantic authorization and evidence verification at the execution boundary, not solely in JSON Schema.

## Output
Minimal diff, compatibility findings, exact test commands/results, migration/rollback and HOLD when execution evidence is missing.

## Limits
No destructive normalization, invented required values, permission changes or deployment.
