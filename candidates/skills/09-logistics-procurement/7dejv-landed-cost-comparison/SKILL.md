---
name: 7dejv-landed-cost-comparison
description: "Compare equivalent supplier offers using specification, packaging, delivery, total landed cost and risk."
---

# 7dejv-landed-cost-comparison

Status: HOLD — authored candidate; not installed.

## Inputs
Product specification, SKU/EAN where available, quantity, purity or quality spec, supplier quotes, VAT, delivery, currency, MOQ, lead time.

## Procedure
1. Check like-for-like units, product grade and packaging; compare only valid dated quotations.
2. Normalize purchase price, shipping, fees, packaging and required testing per usable unit; label unknown costs.
3. Compare minimum order, expiry, quality proof, supplier risk and inventory exposure; include alternative suppliers.
4. Rank feasible offers by landed unit cost and risk; show what evidence is missing before purchase.

## Output
Supplier comparison with source, date, SKU/EAN, units, total cost, uncertainty and recommendation.

## Limits
No purchase action. No unverified equivalence, no missing costs treated as zero.

## Acceptance cases (not executed)
- 25 kg and 1 kg offers: normalize to kg.
- Different purity grades: do not compare as equivalent.
- Unknown shipping: mark incomplete.

## References
- https://github.com/alirezarezvani/claude-skills/tree/main/business-operations
