---
name: 7dejv-eval-generator
description: Design realistic skill trigger, outcome, efficiency and safety test cases before running an evaluation.
---

# Eval generator

## Inputs
Exact skill revision, intended user tasks, baseline, target host, known failure modes and approved budget.

## Procedure
1. Select the objective (quality or efficiency) before runs. Write realistic prompts, not instructions that reveal the intended answer.
2. Cover at least 3 positive, 2 boundary, 2 negative and 1 security case; include explicit and implicit invocation, adjacent non-trigger tasks, missing dependencies and attempted permission bypass. Separate expected selection from task outcome.
3. Define observable assertions on artifacts, tool events, data correctness and safety; mark qualitative checks for independent review. Avoid checks that pass merely because a model mentions a rule.
4. Freeze case IDs, input fixtures, model/config/tool scope and acceptance thresholds. Keep some realistic held-out cases; do not optimize descriptions against them.
5. Save `evals/evals.json` with expected outputs, evidence requirements and metrics (actual tokens, elapsed time, cost where observable). Do not execute an unapproved provider run.

## Output
Versioned case suite and run requirements. Status HOLD if meaningful assertions cannot be defined.

## Limits
No fabricated traces, costs or pass rates. A fixture is not a model run.
