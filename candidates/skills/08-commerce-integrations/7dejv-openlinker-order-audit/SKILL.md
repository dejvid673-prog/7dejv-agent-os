---
name: 7dejv-openlinker-order-audit
description: Audit OpenLinker order flow and Allegro synchronization using scoped read-only evidence.
---

# OpenLinker order audit

Status: HOLD - candidate; not installed.

## Procedure
1. Resolve actual deployment version, product fork, supported API, actor/account permissions and required data. Existing OpenLinker local baseline 0.21.0 includes orders controller read endpoints for count, status-summary, SLA-summary and lifecycle-summary with admin/operator/viewer roles. Verify deployed contract, API prefix, DTO and auth; never assume these paths or roles alone authorize access.
2. Prefer supported summary/aggregate reads, then bounded paginated detail for exceptions. Use existing OpenLinker and Allegro adapters, not duplicate OAuth clients or direct database queries. For Allegro use the official provider contract and existing API inventory; preserve account/channel scope. If no approved read interface, report HOLD and analyze authorized exported data only.
3. Compare source events and mapped order IDs, counts, cursors, status and timestamps. Separate missing data, stale synchronization, duplicate mapping, errors and genuine exceptions. Do not classify labels as dispatched; delegate parcel reconciliation to existing shipment skill if needed.
4. Return only requested counts and exception IDs. Validate completeness, pagination, source timestamps, currency/status definitions and account partitions. Respect rate limits; do not retry ambiguous writes.
5. Hermes/Codex/Work: use their supported read interfaces or approved scoped CLI only; no GUI terminal workaround, secrets in model context, or new general-purpose proxy.

## Output
Deployment/source refs, covered accounts, exact counters, exception list, evidence, missing scope and HOLD if unverified.

## Limits
No status updates, resync, fulfillment, messages, credentials, production changes, or PII export.
