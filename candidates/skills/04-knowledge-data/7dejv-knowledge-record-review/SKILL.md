---
name: 7dejv-knowledge-record-review
description: Review and deduplicate versioned knowledge before retrieval, reuse or publication.
---

# Knowledge record review

Status: HOLD - candidate; not installed.

## Procedure
1. Search the existing knowledge source by task, domain, ID, exact source hash/DOI and version. Retrieve only relevant records and necessary passages; do not bulk-import or create another knowledge store.
2. Compare source identity, content and scope before merging. Same subject or similar title is not a duplicate. Preserve contradictions, newer revisions, retractions and historical evidence.
3. Use the canonical schemas/knowledge-record.schema.json and existing scripts/foundation_readiness.py knowledge path/to/record.json --as-of YYYY-MM-DD in the Agent OS repo for record structure and review freshness. A structurally current record is not proof of source authenticity. Verify actual primary evidence and access scope separately.
4. Record claim type (fact, calculation, interpretation, hypothesis, decision or lesson), source locator/version/date, owner, limitations, review state and supersedes relations. No private contents in public Git.
5. Return relevant record IDs, evidence and missing information. Respect existing storage policy; any update requires the authorized destination and review state.

## Output
Compact provenance-aware result, duplicate/conflict decision, freshness, privacy classification and HOLD where evidence is missing.

## Limits
No automatic deletion, source overwrite, publishing, or approval from structure alone.
