---
name: 7dejv-stage-registry-builder
description: Define or repair deterministic workflow stage transitions when an approved workflow changes.
---

# 7dejv-stage-registry-builder

## Procedure
1. Read the owning workflow, current transition matrix and actual schema revision.
2. Reuse its native registry; do not make a parallel state machine.
3. Assign one owner or human gate per stage.
4. Explicitly define valid statuses, inputs, guarded transitions, terminal states and bounded retries.
5. Compare enums to the schema and test reachability, illegal jumps, cycles and approval bypass.
6. Preserve existing behavior unless a migration is approved.
7. Return minimal diff, fixtures, executed tests and unresolved transitions.
8. BLOCKED for approval bypass or unknown routes; HOLD if authoritative workflow is missing.
