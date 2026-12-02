---
name: 7dejv-contribution-margin-reconciliation
description: "Reconcile SKU or order contribution margin with fees, product cost, returns and logistics using explicit tax treatment."
---

# 7dejv-contribution-margin-reconciliation

Status: HOLD — authored candidate; not installed.

## Inputs
Orders and refunds at line-item grain, fee invoices, cost of goods, packaging, carrier charges, discounts, VAT/tax handling, allocation rules.

## Procedure
1. Reconcile quantities, refunds and dates against source totals; prevent duplicate join keys and allocate shared shipment cost explicitly.
2. Calculate recognized revenue less known variable costs; name the result contribution before any unallocated fixed costs or taxes.
3. Show margin percent on a consistent revenue denominator; separate markup from margin and flag negative or zero denominator.
4. Report missing cost categories, unmatched rows and sensitivity; compare aggregate totals with independent source totals.

## Output
Reconciled contribution table, formula, data coverage, unmatched records and sensitivity.

## Limits
No tax advice or accounting close claim; no imputed zero costs; do not mix net/gross without documented treatment.

## Acceptance cases (not executed)
- Missing carrier invoice: result is partial.
- Refund duplicated by join: reject result.
- Zero revenue: margin percentage undefined.

## References
- https://github.com/alirezarezvani/claude-skills/tree/main/finance
