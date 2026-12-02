---
name: 7dejv-skill-factory
description: Create or revise a reusable Agent Skill and verify its benefit against the current workflow.
---

# Skill factory

## Inputs
User goal, target host/repo, existing skill (if any), representative tasks and permitted tools.

## Procedure
1. Inspect the target instructions and current skill registry; reuse a suitable skill or native creator. Compare any external candidate at a pinned revision, including license, scripts, dependencies and permissions.
2. Identify the recurring failure or wasted work. For a simple edit, patch the existing skill; use the contract builder only if the workflow is ambiguous. Do not create another variant of the same capability.
3. Write a narrow description with clear trigger boundaries. Put reusable decisions in SKILL.md, deterministic steps in tested scripts, and detailed examples/references in files loaded only when needed. Prefer native tools over new wrappers.
4. Use the existing eval generator for realistic trigger/non-trigger, outcome and safety cases. Compare the old version (or no skill) with the revision under matched model, tools, inputs and budgets; grade actual artifacts/traces independently.
5. Apply the repository's `scripts/evaluate_skill_candidate.py` when available. Choose quality or efficiency objective before running. A syntax pass or smaller file is not proof of better behavior. Revise failed cases without tuning on held-out cases.
6. Deliver an isolated diff, provenance, measured results, remaining risks and activation instructions. If runtime/evidence is missing, record HOLD and finish independent offline work.

## Limits
No extra permission, paid execution, automatic import, installation or activation implied. Preserve existing approval/security rules and version history. Do not turn routine user requests into skill-development tasks.

## Output
Changed paths, old/new versions, test evidence, review status and next action.
