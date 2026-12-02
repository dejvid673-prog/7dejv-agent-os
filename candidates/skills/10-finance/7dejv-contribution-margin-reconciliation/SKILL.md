---
name: 7dejv-contribution-margin-reconciliation
description: Reconcile order or SKU contribution after known variable costs without double-counting refunds or fees.
---

# Contribution margin

Status: HOLD - candidate; not installed.

## Procedure
1. Require account/order/line identifiers, currency, explicit VAT treatment, recognized revenue after refunds/discounts, COGS, marketplace fees, packaging, logistics and other variable costs. Record reporting period and source totals. Deduplicate stable IDs before joining.
2. Use authorized exports and deterministic decimal calculations; allocate shared costs by declared method. Reconcile amounts to independent control totals; do not silently assign unknown costs to zero.
3. Calculate contribution = recognized revenue - known variable costs. Only call it complete for the declared cost scope when every required cost is known; otherwise show a partial subtotal with missing categories. Margin uses revenue denominator; markup uses cost denominator; undefined for zero or unsuitable denominator.
4. Separate contribution from operating/net profit, taxes and unallocated fixed costs. Do not infer settlement cash flow from recognized revenue. Preserve currency and exact tax basis.
5. Report aggregate reconciliation, exceptions and coverage; review before decisions.

## Calculation helper
For pre-reconciled and allocated lines, run python scripts/contribution.py path/to/input.json from this skill directory. See assets/sample.json. The script enforces account/order/line uniqueness, explicit currency/tax basis and declared cost categories. It does not reconcile source totals, allocations or taxes.

## Output
Formula, per-order/SKU and aggregate results, scope, missing components, reconciled totals, evidence and HOLD for incomplete/conflicting inputs.

## Limits
No accounting close, tax filing, live finance writes or assumed zero costs.
