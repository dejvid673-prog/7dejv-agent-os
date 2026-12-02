---
name: 7dejv-offer-analysis-skill
description: Compare a supplied or researched shortlist of competitor offers on like-for-like terms.
---

# Offer analysis

## Inputs
Shortlisted listings, source links, pack/specification, market/date and comparison goal. Reuse prior research unless stale or incomplete.

## Procedure
1. Normalize pack and unit price, VAT basis, delivery and effective delivered cost. Record EAN or unknown; compare dose-based cost only if dose and comparable use are documented. Do not mix different formulations or pack sizes silently.
2. Separate observed price/attributes, manufacturer claims and independent evidence. Identify repeated review themes with count/sample limits; do not invent demand or sales.
3. Compare function, packaging, differentiation, known costs and safety/legal uncertainty. Do not report profit or margin when material costs are missing.
4. Present concrete opportunity hypotheses and the evidence needed to validate them. Product names/links may identify sources for internal analysis; never copy competitor creative assets or distinctive branding into a new offer.

## Calculation helper
For verified comparable retail offers with known gross amounts, run `python scripts/compare_offers.py path/to/offers.json` from this skill folder. See `assets/sample-offers.json` for the input shape (decimal strings; null for missing amounts; reviewer-assigned equivalence group). It computes delivered unit prices and refuses mixed VAT bases or unverified group ranking. Use the same helper for future supplier comparisons only within its explicit scope; it is not a full landed-cost/margin calculator.

## Output
Comparable matrix, calculations and assumptions, evidence links, gaps and next validation steps. Mark unmatched products separately.

## Limits
No product-safety or efficacy claim without suitable evidence; no marketplace writes.
