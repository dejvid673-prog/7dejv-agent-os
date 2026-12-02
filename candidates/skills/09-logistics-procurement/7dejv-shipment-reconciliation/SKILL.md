---
name: 7dejv-shipment-reconciliation
description: "Audit paid orders against shipment creation, carrier handover and delivery events without external writes."
---

# 7dejv-shipment-reconciliation

Status: HOLD — authored candidate; not installed.

## Inputs
Order and fulfillment exports, carrier tracking events, timestamps, account/channel scope, expected dispatch rules and source coverage.

## Procedure
1. Normalize identifiers, account boundaries and timestamps; deduplicate events without collapsing separate parcels.
2. Join expected fulfillment to labels and handover scans; classify unpaid, ready, label only, handed over, delivered and unknown.
3. Calculate aging only from a documented start timestamp; identify missing or conflicting events, multiple parcels and SLA exceptions.
4. Prioritize actionable cases; provide evidence and safe next actions without changing shipment state.

## Output
Reconciliation counts, aging buckets, unmatched records, evidence and exception queue.

## Limits
No booking, cancellation, status write, customer contact or PII export. A label is not proof of dispatch.

## Acceptance cases (not executed)
- Label exists but no carrier scan: classify label only.
- Two accounts share order ID: preserve account key.
- Missing tracking feed: mark unknown.

## References
- https://developer.allegro.pl/documentation/
