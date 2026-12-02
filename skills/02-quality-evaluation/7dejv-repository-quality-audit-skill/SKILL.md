---
name: 7dejv-repository-quality-audit-skill
description: Audit a scoped repository change against its actual quality and readiness gates.
---

# 7dejv-repository-quality-audit-skill

## Procedure
1. Read target instructions, diff and workflows/quality/repository-quality-gate.md when auditing Agent OS.
2. Run applicable existing validators and tests once; reuse matching CI evidence.
3. Verify changed behavior, security and docs, then distinguish static checks, local execution and production tests.
4. Cite exact refs and findings; prioritize blockers over arbitrary scores.
5. If a score is requested, state rubric and unknown categories.
6. Return PASS/HOLD/BLOCKED for the claimed readiness level, evidence, risks and next action.
7. Do not invent execution results.
