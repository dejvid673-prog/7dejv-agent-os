---
name: 7dejv-agent-overlap-detector
description: Detect duplicate ownership or unsafe responsibility overlap across existing agent profiles.
---

# 7dejv-agent-overlap-detector

## Procedure
1. Compare only relevant registry entries, workflow stages and actual grants.
2. Distinguish shared read capabilities from conflicting write ownership.
3. Identify ownerless stages and multiple primary owners; cite exact paths.
4. Verify native workflow/permission evidence before claiming overlap.
5. Recommend the smallest boundary correction and preserve cooperation.
6. Return pairs, evidence, severity, proposed owner and HOLD for ambiguous ownership; BLOCKED for conflicting unsafe write authority.
7. Do not merge/delete agents or change grants.
