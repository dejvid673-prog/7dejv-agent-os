---
name: 7dejv-repo-index-generator
description: Update existing canonical registries after a verified structural change.
---

# 7dejv-repo-index-generator

## Procedure
1. Start with registry/README.md and existing registries.
2. Compare tracked paths to entries, preserve stable names, owner, provenance and approval fields.
3. Update only affected entries; never infer canonical or active status from a filename.
4. Sort deterministically where schema permits.
5. Run scripts/validate_catalogs.py, validate_skill_registry.py and validate_skill_domains.py as applicable.
6. Report additions/removals, unresolved metadata and exact tests.
7. Do not overwrite registries with a generated guess or create a second catalog.
