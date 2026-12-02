---
name: 7dejv-skill-linter
description: Run static Skill metadata, registry, reference and package checks before review or release.
---

# Skill linter

## Procedure
1. In the canonical repo run `python scripts/validate_repository.py --skills-only` and `python scripts/validate_skill_registry.py`. Use the reported metrics and errors rather than manually recounting files. Run full repository validation before release.
2. Review changed skill descriptions for specific trigger and non-trigger intent. Check referenced scripts/resources exist in the target package or documented repo; verify dependency and license review. Inspect only relevant files.
3. Check duplicated purpose, unsafe instructions, unavailable tools and unnecessary context. Use the existing dependency/security checks when needed. Never print secret values.
4. Report blocking findings separately from advisory size metrics. If scripts are unavailable, report the limitation; do not invent their results.

## Output
Path, rule, severity, evidence, minimal correction; static PASS/HOLD/BLOCKED. No claim of behavioral efficacy or runtime activation.

## Limits
Read-only by default. A static validator is not a full YAML parser, permission check or security sandbox; use native host validation before installation.
