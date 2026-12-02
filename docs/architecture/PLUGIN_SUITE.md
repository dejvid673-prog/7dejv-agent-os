# 7DEJV Plugin Suite — start here

Status: DRAFT architecture. Existing Workspace Pilot is packaged/offline-tested, not runtime-active. This document is the single roadmap for shared plugin integration; do not make competing copies or another agent control plane.

## Ownership and boundaries

| Component | Owner / source | Responsibility |
|---|---|---|
| Shared skills, workflows, plugin manifests/build scripts, evaluations | Agent OS (this repository) | Source artifacts; generated packages are versioned releases, never independently edited |
| OpenLinker domain extensions | Verified OpenLinker product fork/worktree | Native plugin SDK for adapters and domain contracts; no direct access to private storage from an agent plugin |
| Hermes adapter | Native Hermes runtime + shared Skill package | Native terminal, tools and Kanban; no duplicate agent manager or scheduler |
| Codex + Work + ChatGPT | One portable OpenAI plugin package, distributed using supported host mechanisms | Skills; explicitly scoped integrations only; runtime activation checked separately for each host |
| MCP integration services | Existing approved implementation repo and its capability registry | Auth, scopes, account partitioning, idempotency, preview/approval/execute, audit |
| Allegro/ERLI/PrestaShop domain rules | Existing domain source-of-truth repos | API contracts and business semantics; do not duplicate providers |
| Coordination and status | Command Center | Links to authoritative repositories; no second skill catalog |

Read SOURCE_OF_TRUTH.md, AGENTS.md, registry/repositories.json and target repository instructions before making changes. Never treat archived copies, similarly named repos, old audit counts, or uncommitted changes as an active release. Confirm upstream commit, target fork, branch, dirty status and current deployment separately. A dirty worktree requires preservation and handoff, not reset or migration. Private runtime inventories and account data stay outside this public repo.

## Plugin catalog — planned boundaries, not installed plugins

| Package | Hosts | First useful workflow | Status |
|---|---|---|---|
| Workspace Core | Codex, Work, ChatGPT, Hermes (native skill) | Batch local extraction, routing, tool census | Offline pilot exists; HOLD activation |
| OpenLinker Operator | Hermes; Codex/Work/ChatGPT via shared portable plugin | Read-only orders and integration health; compact summaries | HOLD pending actual API contract, scopes and isolated fixture test |
| Commerce | Same clients | Compare offers, order reconciliation, shipping audits | HOLD pending reuse of existing domain adapter |
| Research | Same clients | Sources, provenance, DOI, structured extraction | HOLD pending compare existing scientific skills |
| Knowledge | Same clients | Search relevant knowledge, evidence and artifact lookup | HOLD pending existing storage contract |
| Browser | Same clients where supported | Native batch browser code / approved API rather than per-click calls | HOLD pending measured browser benchmark |
| Quality and performance | Same clients | Reproducible inventory, contract drift, evaluation and benchmark | Offline components exist; HOLD runtime |
| Operations and logistics | Same clients | Picking/packing exceptions, shipment reconciliation | HOLD pending commerce domain contracts |

Do not split packages by provider or agent without measured need. A single skill may be distributed in several formats, from a single source. Prefer domain workflows to exposing every API endpoint to the model. OpenLinker AdapterPlugin is intended for integration adapters; an AI client calling the app should first use its supported public API, not necessarily register an AdapterPlugin. Do not invent endpoints. No new sync engine, queue, database, general remote shell, unscoped HTTP proxy, shared credentials or automatic writes. Use the existing runtime-access policy and approved API scopes. Authorization is enforced at the execution boundary, not by skill wording.

## Mandatory preflight

1. Read the actual repo README and instructions; verify Git ref and clean isolated branch.
2. Locate existing implementation, capability registry, tests, official API/SDK contract, package licensing and runtime support. Record missing evidence.
3. Identify the exact task, owner, target and minimal permissions. Compare existing skills before creating new ones.
4. Save the baseline: API operation set (method+path+operationId), implemented mapping, paginated runtime tools/list, client-discovered subset, permission gates and successful execution evidence. Count each separately, including shared tools and preview/execute pairs. Do not add across unrelated versions or servers.
5. For performance, run identical inputs, model, tools, environment and budgets; report median and p95 latency, success, retries, actual input/output/cached tokens and actual cost where observed. Missing metric is unknown, never zero. No claim about subscription limits without platform evidence.
6. Build one small read-only use case first; verify exact outputs, negative cases, account isolation, and rollback. Then review and activate supported distribution surface. No production writes before explicit authorization and reconciliation.

## Delivery sequence

P0: inventory and source reconciliation, documentation and reproducible offline audit; improve existing skill factory/evals using pinned upstream references. P0: one Workspace Core pilot smoke test inside each actual host. P1: inspect the product fork's native public contract and SDK; implement ONE read-only OpenLinker operation through its supported interface, with fixture, contract and account tests. P1: expose the same operation through approved Hermes and Codex/Work adapters, not duplicate business logic. P1: compare real matched task runs. P2: add remaining domains only after evidence shows reuse and value. Each item must have owner, inputs, artifact, tests, status, rollback and measured result. Store production inventories privately and publish only generic fixtures.

## Sources reviewed 2026-12-02

- https://developers.openai.com/plugins/build/plugins — portable root plugin.json, skills directory, local marketplace and host activation.
- https://developers.openai.com/plugins/build/skills — trigger, negative/boundary tests and declared tool dependencies.
- https://github.com/openai/skills/tree/main/skills/.system/skill-creator — concise skill construction; existing upstream registry pins reviewed source.
- https://github.com/openai/skills/tree/main/skills/.curated/cli-creator — candidate for native CLI adapters; inspect full folder/license before import.
- https://github.com/anthropics/skills/tree/main/skills/skill-creator — paired behavior/trigger evaluation and reviewer feedback; existing upstream registry pins reviewed source.
- https://github.com/openlinker-project/openlinker — native SDK; inspect installed product version and docs/plugin-author-guide.md before any adapter changes.

Do not import external skill folders en masse. Prefer existing runtime-native creators, selective reviewed references and deterministic tests. Existing skills that only describe a procedure do not prove execution competence. See the existing candidate evaluation gate; for performance-only optimization, require noninferior correctness/safety and independently measured improvement rather than falsely claiming quality gains. Keep this as a separate review criterion until tested.

## Start

- CODE_FIRST_EXECUTION.md: routing and diagnostic commands.
- WORKSPACE_PILOT.md: existing test-only package and activation steps.
- scripts/capability_census.py: compare saved API inventory and complete discovery exports locally; no network calls or credentials.
