---
name: 7dejv-shipment-reconciliation
description: Reconcile paid orders and expected parcels with labels, handover scans and SLA evidence.
---

# Shipment reconciliation

Status: HOLD - candidate; not installed.

## Procedure
1. Use authorized read-only exports from OMS/order and carrier systems. Record account/channel, snapshot time, dispatch SLA and completeness of each feed. Use existing carrier/API adapters; do not create a parallel order store.
2. Join on account/channel/order/parcel identity; normalize timestamps and deduplicate events by stable source event ID. Preserve multiple parcels; flag unknown parcel mapping or tracking conflicts rather than merging orders.
3. Classify unpaid, no label, label only, handed over, delivered and unknown at parcel grain. An order is fully handed over/delivered only if every expected parcel qualifies and coverage is known. Missing carrier feed does not mean no scan.
4. Age exceptions from the documented dispatch-ready timestamp and cutoff. Distinguish carrier event time from import time. Return compact counts and exception IDs, with private evidence references, not customer data.
5. Verify totals against source counts. Recommend next checks; no booking or fulfillment changes.

## Output
Account-scoped reconciliation, parcel/order totals, aging, unknown coverage, conflicts and exception queue.

## Limits
No customer contact, status mutation, booking, cancellation or PII export.
