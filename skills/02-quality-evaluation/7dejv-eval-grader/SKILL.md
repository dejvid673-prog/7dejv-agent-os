---
name: 7dejv-eval-grader
description: Independently score completed paired skill runs using actual artifacts, traces and matched metrics.
---

# Eval grader

## Procedure
1. Verify case ID, frozen input, runtime/model/config/tools, objective and revision identities. Missing or unmatched run evidence is HOLD.
2. Grade trigger selection, task outcome and safety separately; check deterministic artifact assertions before qualitative review. Prefer blinded comparison when practical.
3. Preserve a link to each actual run and every failed assertion. Review any permission violation or correctness regression as a blocker.
4. Use `scripts/evaluate_skill_candidate.py` in the canonical repo for the final offline gate. For efficiency-only changes, require correct/safe outputs and measured savings, not a fictional quality gain. Never substitute bytes for tokens or unknown cost for zero.
5. Report baseline/candidate pass counts, actual tokens, costs, median and tail latency when available; distinguish missing metrics and variance. Run additional representative pairs if a result is unstable.

## Output
Per-case assertions and evidence; aggregate metrics, regressions, review status and remaining limits.

## Limits
Do not grade generated text as evidence of an action. Do not approve installation, activation or production readiness; gate output is review eligibility only.
