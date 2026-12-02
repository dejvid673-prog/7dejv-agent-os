---
name: 7dejv-catalog-router
description: Choose a shared workflow and owner across multiple agents, repositories or tool runtimes (including MCP audits); skip simple single-skill tasks.
---

# Catalog router

## Procedure
1. Identify target, owner, desired result and permissions. If a normal task needs no shared skill, use none; skip the router for an obvious single-skill request.
2. Read only the relevant registry entries and descriptions. Select one accountable agent, zero to three skills and a workflow only if needed. Avoid historical and HOLD artifacts.
3. Resolve explicit IDs with `python scripts/catalog_route.py <agent|skill|workflow> <name>` in the canonical repo. Load the selected skill body only when relevant. If the resolver is unavailable, verify the registry and file directly; report unresolved entries.
4. Check actual host discovery, authorized tools and target instructions. Prefer a tested existing procedure, API/CLI or bounded code to repeated broad tool calls when suitable.
5. Execute authorized work or report the exact blocker; a route is not permission or runtime activation.

## Output
Minimal selected IDs, paths, scope, acceptance evidence and unresolved dependencies. No extra agents or catalog dumps.
