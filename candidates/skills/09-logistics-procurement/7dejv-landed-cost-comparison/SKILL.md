---
name: 7dejv-landed-cost-comparison
description: Compare equivalent supplier quotations by landed cost per usable unit and procurement risk.
---

# Landed cost

Status: HOLD - candidate; not installed.

## Procedure
1. Record dated source, supplier, SKU/EAN, grade/purity, pack size, MOQ, lead time and usable quantity. Group only independently verified equivalents. Record tax treatment and currency; don't mix gross/net.
2. Use existing offer-analysis helper for simple gross delivered retail price; landed cost adds confirmed freight, fees, packaging, testing, loss and other relevant charges. Use explicit allocation and decimal arithmetic. Unknown costs are null, not zero; show partial totals separately.
3. Compare equivalent quotes on same currency/tax basis and per usable kg/l/unit. Include expiry, quality evidence and stock risk. For comparable Polish retail offers verify current Allegro price, delivery and unit cost.
4. Verify calculations independently; report missing data and quote expiry before ranking. No purchasing action.

## Output
Comparable totals, per-unit basis, EAN/unknown, source date, cost components, uncertainty and HOLD where incomplete.

## Limits
No invented exchange rates, quality equivalence or missing cost assumptions.
