---
name: 7dejv-readiness-status-calculator
description: Assess source, test, runtime and deployment readiness using existing evidence records.
---

# 7dejv-readiness-status-calculator

## Procedure
1. Read the exact target ref and applicable quality gate.
2. Use scripts/foundation_readiness.py coverage with the actual profile; validate knowledge or decision records separately when relevant.
3. Treat its output as source coverage only, not runtime proof.
4. Verify actual CI, discovered skills, model behavior, end-to-end results, permissions and rollback independently.
5. Missing/stale/mismatched evidence means HOLD; critical integrity/security failure means BLOCKED.
6. Return evidence per level, timestamp, missing prerequisites and next check.
7. Never claim production readiness from a local test.
