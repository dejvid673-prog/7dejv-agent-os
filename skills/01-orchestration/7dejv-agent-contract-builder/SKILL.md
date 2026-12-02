---
name: 7dejv-agent-contract-builder
description: Build a draft agent profile when a new role or runtime integration needs an explicit contract.
---

# 7dejv-agent-contract-builder

## Procedure
1. Read the current role registry, target workflow, permissions policy and existing profile.
2. Reuse an existing role if equivalent.
3. Use scripts/foundation_contracts.py factory with templates/foundation/factory-input.example.json as the input example; validate the result with profile mode.
4. Do not copy fixture approvals or zero budgets into real records.
5. Specify one owner, inputs, outputs, explicit grants, budgets, retry/stop conditions and handoff.
6. Report unresolved dependencies rather than inventing tools.
7. Return draft profile, validation evidence and HOLD for runtime deployment.
8. No grant, activation or promotion is implied.
