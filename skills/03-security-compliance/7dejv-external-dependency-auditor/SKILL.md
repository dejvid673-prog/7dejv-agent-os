---
name: 7dejv-external-dependency-auditor
description: Review an external dependency or skill package before adoption or version upgrade.
---

# 7dejv-external-dependency-auditor

## Procedure
1. Verify actual source, pinned revision, license for included files, integrity, maintenance and transitive dependencies.
2. Inspect executable scripts, install hooks, network/filesystem access, credentials and update behavior without running unreviewed code.
3. Reuse candidates/upstream/registry.json and existing security tooling; verify current advisories when material.
4. Prefer existing native functionality.
5. Return scoped findings, required permissions, reviewed version, risk, alternatives and rollback.
6. HOLD for missing evidence; BLOCKED for unsafe access or unreviewed execution.
7. No automatic import, install or approval.
