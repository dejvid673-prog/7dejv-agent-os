---
name: 7dejv-api-contract-drift
description: Detect API contract drift and missing implementation or discovery evidence before changing integrations.
---

# API contract drift

Status: HOLD - candidate; not installed.

## Procedure
1. Identify official spec URL, version/hash, previous snapshot and actual client ref. Reuse the domain's existing generator/parser and contract tests; do not install a second parser or overwrite pinned specs.
2. Compare method/path/operation ID sets, request/response constraints, auth/scopes, pagination, enums, deprecation and asynchronous completion. New endpoints do not establish implementation. For Allegro use its existing OpenAPI inventory/checker where verified.
3. Map changed operations to existing provider methods, shared tools and actual consumers. Keep distinct counters for API inventory, implemented, fixture-tested, registered MCP, host-discovered and live-verified. Use capability_census.py if available from the reviewed Code-first package; otherwise perform the same distinction using existing discovery, not guessed counts.
4. Run relevant positive, negative, pagination, rate-limit and auth tests on an isolated fixture/sandbox. Do not send live mutations. Unknown upstream or partial discovery is HOLD; preserve rollback and old spec.

## Output
Pinned source refs, added/removed/changed IDs, compatibility, affected callers, executed tests and unresolved gates.

## Limits
No credentials in reports; no generic API executor, live writes or automatic schema migration.
