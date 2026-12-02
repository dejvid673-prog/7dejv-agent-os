---
name: 7dejv-sales-opportunity-audit
description: "Evaluate sales opportunities using observed funnel, offer and contribution margin data without changing live offers."
---

# 7dejv-sales-opportunity-audit

Status: HOLD — authored candidate; not installed.

## Inputs
Date range, channel, SKU/EAN, impressions/clicks/orders/returns, stock, price, costs, and permitted source access; mark missing data.

## Procedure
1. Confirm grain, attribution window, currency, units, VAT treatment and completeness. Do not mix sessions with impressions or orders with items.
2. Segment by channel, SKU and availability; distinguish exposure, click-through and conversion bottlenecks from stock/price constraints.
3. Estimate contribution impact under explicit assumptions; rank by evidence, effort, downside and measurability.
4. Propose one small reversible experiment per high-priority issue; define baseline, success metric, duration, stop rule and evaluation owner.

## Output
Evidence table; prioritized opportunity backlog; experiment design; unknowns.

## Limits
Read-only analysis. No publishing, spend, unsupported product claims or guaranteed uplift. Missing costs are not zero.

## Acceptance cases (not executed)
- Missing impressions: do not infer CTR.
- Revenue rises but contribution falls: do not mark as a win.
- Confounded seasonal promotion: report uncertainty.

## References
- https://github.com/coreyhaines31/marketingskills
- https://developer.allegro.pl/documentation/
