---
name: 7dejv-skill-contract-builder
description: Resolve missing or conflicting workflow inputs, outputs and stop conditions before a skill is revised.
---

# Skill contract builder

Use only when the existing skill cannot be executed reliably because its contract is unclear. For straightforward edits, use the factory directly.

## Procedure
- Read the actual skill and one representative task. Identify what the model cannot safely infer.
- Specify required inputs, optional defaults, expected artifacts, tool availability, permission boundary and observable success. Separate domain requirements from global policy.
- Define failure and partial-result behavior. For unknown dependencies, state the gap; do not invent commands or APIs.
- Keep the root instructions short. Add supporting resources only for a demonstrated need. Avoid duplicating policy, eval procedures or ordinary model knowledge.

## Output
A minimal proposed patch, unresolved assumptions, concrete acceptance assertions and status DRAFT/HOLD/READY_FOR_REVIEW.

## Limits
Preserve the business purpose and permissions; do not approve or activate the skill.
