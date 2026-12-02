---
name: 7dejv-secret-scanner
description: Check scoped changes for accidental secrets before commit or release.
---

# 7dejv-secret-scanner

## Procedure
1. Use existing approved scanners; in Agent OS run scripts/validate_repository.py for high-confidence working-tree patterns.
2. For release check staged diff and relevant history with available approved tools; a working-tree scan does not cover history or all formats.
3. Report only file, line, rule and severity, never secret values.
4. Treat high-confidence exposure as BLOCKED and route rotation/revocation to authorized owner; removal alone is insufficient.
5. Report scan scope, exclusions and limitations.
6. Do not upload repositories or credentials to a new service.
