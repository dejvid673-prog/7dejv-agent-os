---
name: 7dejv-product-pipeline-router
description: Select the next authorized STAW EXPERT product-development stage from a current workflow record.
---

# 7dejv-product-pipeline-router

## Procedure
1. Resolve actual workflow owner, record/schema revision and transition matrix; use existing data-contract validator at the handoff.
2. Do not infer stage order from skill names or the historical schema.
3. Check current stage, status, evidence, missing data and human approval.
4. Select only the permitted next skill or human gate; avoid replaying completed work.
5. Return record ID/version, stage, next stage, missing data, risks and HOLD/BLOCKED/ERROR when appropriate.
6. No automatic promotion, purchasing, dosage approval, production or publication.
