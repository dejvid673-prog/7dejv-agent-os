# 7DEJV operating foundation — first implementation

## Boundaries

Keep one control-plane repository; keep private operational data outside public GitHub. Hermes remains the native execution runtime. No second queue, state DB, dispatcher, model router service or permission enforcement service is introduced by this change.

## Contract map

- schemas/task.schema.json: additive v2 extension of the legacy task envelope. Existing v1 records remain valid under the original fields; the new offline validator deliberately requires v2 for new work.
- schemas/task-result.schema.json: one result per task revision with worker, independent reviewer, per-criterion evidence, actual usage and blockers.
- schemas/agent-profile.schema.json: design-only agent instance; role and capability IDs come from the existing capability map, canonical Skill IDs from the existing registry.
- registry/tool-contracts.json: proposed logical operations and role eligibility. No actual integrations, credentials or endpoints are asserted.
- schemas/knowledge-record.schema.json and schemas/decision-record.schema.json: versioned private knowledge/decision exchange formats; no private records are committed.
- scripts/foundation_readiness.py: profile source coverage and dated knowledge/decision record checks; no publication or approval authority.
- scripts/foundation_contracts.py: deterministic offline factory, task/graph checks, action-plan gate and review-record check. This is not a full JSON Schema validator or runtime authorization engine.

## Lifecycle

Owner assigns bounded v2 task → native Hermes Kanban handles atomic claim, dependency scheduling and execution → worker records artifacts → independent review checks every acceptance criterion and actual usage → authorized coordinator checks authenticity and uses native review/completion flow. A canonical role, valid profile or structural PASS never proves deployment. The result validator checks declared evidence shape and task digest, not authenticity. Preserve Git ref, source versions, logs and rollback. The state transition helper does not persist state.

## Source of truth

GitHub: contracts, policies, code and tests. Hermes Kanban: actual tasks/claims/runs. Private knowledge store: verified business facts and decisions. Provider/carrier/store systems: actual external transaction state. Do not create another live copy of these data sets.

## Stage gates

1. Contract and offline checks: implemented with fixtures.
2. Actual adapter validation against isolated Hermes board/profile: pending authorization and execution evidence; no board created.
3. Private knowledge schema mapping and storage: pending selection of authoritative store and data privacy review.
4. Production usage/cost and enforcement: pending verified tool bindings and measured tests.
5. Agent factory deployment: pending profile installation test. Hermes first, sales next.
