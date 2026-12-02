---
name: 7dejv-skill-factory
description: Create, improve, test and audit Agent Skills for 7DEJV. Use whenever a workflow or agent needs a new SKILL.md, an existing skill needs optimization, or skill triggering, tests, safety and repository compliance must be evaluated.
---

# 7DEJV Skill Factory

## Procedure
1. Search canonical registries, installed capabilities and trusted upstream catalogs. Prefer a suitable existing skill to new code; record a pinned source, full-package license/security review and overlap decision.
2. Capture intent, triggering contexts, expected output and dependencies.
3. Define the input/output contract and stop conditions.
4. Create or selectively adapt a self-contained skill folder with `SKILL.md`. Keep the description targeted and the body concise; defer detailed references or scripts until needed.
5. Add realistic positive, boundary and negative test prompts.
6. Compare matched baseline and candidate runs with the same model, configuration, inputs, tools and budget. Use scripts/evaluate_skill_candidate.py for the offline acceptance gate; do not treat fixture tests as behavior evals.
7. Improve the skill and repeat the audit.
8. Prepare a report and PR.

## Required checks
- valid YAML frontmatter,
- unique lowercase hyphenated name,
- precise triggering description,
- minimal permissions,
- no secrets or client data,
- no copied external code without full-package license and security review,
- no bulk installation or automatic update of unreviewed sources,
- no destructive behavior,
- measurable success criteria.

## Output
Return the created paths, test coverage, findings, unresolved risks and status: `DRAFT`, `TESTING`, `HOLD`, `BLOCKED`, `READY_FOR_REVIEW` or `APPROVED`.

## Limits
Do not overwrite an approved skill without a versioned review. Do not copy external code without license and security checks. Do not store secrets, widen permissions or mark a skill `APPROVED` without completed tests and human approval.
