---
name: repository-inventory-skill
description: Inventory scoped Git repositories before migration, normalization or cross-repository capability review.
---

# repository-inventory-skill

## Procedure
1. Resolve repository, ref, artifact types and boundaries.
2. Use Git tracked paths or existing repository inventory first; avoid recursive dumps of generated caches and credentials.
3. Inspect only matching artifacts, record path, blob/commit, type, purpose and provenance.
4. Distinguish canonical, candidate, archive and runtime-discovered state; count separately.
5. Compare previous inventories only on equivalent scopes.
6. Return coverage, exclusions, evidence, unresolved artifacts and PASS/HOLD/BLOCKED.
7. No executing discovered content, cleanup or promotion.
