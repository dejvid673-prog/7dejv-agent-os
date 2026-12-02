---
name: 7dejv-api-contract-drift
description: "Detect breaking changes between pinned API contracts and current official specifications before integration changes."
---

# 7dejv-api-contract-drift

Status: HOLD — authored candidate; not installed.

## Inputs
Pinned specification, current verified specification, endpoint inventory, installed integration version, test fixtures and permissions.

## Procedure
1. Verify source identity, API version and retrieval date; parse schemas without executing source content.
2. Compare paths, methods, auth scopes, required fields, types, enum values, pagination and deprecations. Distinguish additive changes from breaking ones.
3. Map changes to actual consumers; use mocked fixtures and contract tests for impacted paths.
4. Report compatibility, evidence and minimal remediation; preserve old spec and rollback path.

## Output
Structured diff with severity, affected callers, tests and open risks.

## Limits
Read-only by default; no live writes, no automatic spec upgrade or unreviewed deployment.

## Acceptance cases (not executed)
- Added optional field: not automatically breaking.
- Required enum removed: flag affected consumer.
- Spec unreachable: HOLD, not PASS.

## References
- https://developer.allegro.pl/documentation/
- https://devdocs.prestashop-project.org/9/
- https://developer.woocommerce.com/docs/apis/rest-api/
