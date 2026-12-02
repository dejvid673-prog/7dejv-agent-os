# Code-first execution — incremental implementation

Status: HOLD for runtime activation; offline implementation and evaluation only.
Use the existing Hermes/Codex execution mechanisms before adding a service, new MCP, model router or job queue.

## Routing contract
For each authorized task, check the existing deterministic procedure, supported API, CLI/SDK, then native HTTP extraction, browser code, narrowly scoped MCP, and Vision fallback. Rank by correctness, security and measured latency, not protocol alone. For visually dependent tasks use a compatible method. A route is a recommendation, not an authorization. The current runtime-access policy remains binding; external writes must be authorized and checked at the actual boundary.

## Offline commands
```bash
python scripts/code_first.py inventory
python scripts/code_first.py audit-config /path/to/config.toml --format toml
python scripts/code_first.py audit-config /path/to/config.yaml --format yaml
python scripts/code_first.py audit-schema /private/tools-list.json
python scripts/code_first.py route --available api cli mcp
python scripts/code_first.py extract /private/rows.json --fields id price
python scripts/code_first.py benchmark --repeats 30
python -m unittest discover -s tests -v
```
YAML support requires an already available PyYAML runtime; no dependencies auto-installed. Config audit reports counts without values or credentials. Schema audit counts bytes, not model tokens. Keep private exports out of this public repository. Projection returns requested fields and must be applied only to authorized data. Benchmark is synthetic serialization only.

## Implementation backlog and acceptance
1. P0: Audit configured vs discovered tools, enabled/disabled/filter settings, processes, actual provider token usage and p50/p95. Record versions; never log secrets. Do not equate config counts with loaded tools.
2. P0: Validate installed Hermes tool search, browser_exec and execute_code in an isolated profile. Current documentation explicitly excludes direct MCP tool calls from execute_code; verify version before use. Prefer native web_extract for public research.
3. P0: Use persistent isolated browser sessions with bounded concurrency, one per access scope. Test batch actions, compact DOM extraction, selector robustness, smart waits, fallback, resource filtering per domain; never expose CDP. Avoid global CSS/JS blocking.
4. P0: Record repeatable procedures as reviewed versioned code with schema, owner, side effects, scope, idempotency, timeouts, rollback, fixtures and correctness checks. Reconcile ambiguous writes; no automatic replay.
5. P1: Pilot Playwright CLI/SDK, MCPorter (explicit imports and server allowlist), Agent Browser, Lightpanda and PinchTab only if baseline warrants them. Pin releases and verify licensing, integrity and dependencies. Keep MCP for clients without terminal/API access and defer discovery where supported.
6. P1: Use existing official API clients for Allegro, ERLI, PrestaShop, GitHub, n8n and other domains; reuse domain contracts. No duplicate credentials, business logic or queue. Add CLI adapters only after inspecting actual target code. No new endpoints assumed.
7. P1: Cache only authorized results by account/domain/version/TTL, invalidate on writes, never store secrets in public repositories. Parallelize independent reads within rate limits; budget retries and abort loops.
8. P1: Compare lightweight models vs baseline on the same fixtures, real browser tasks and read-only API tasks. Track successful task latency p50/p95, actual input/output/cached tokens, model turns, RAM, errors, retries and cost per successful task. Match correctness and permissions before comparing speed. Use a staged rollback; disable redundant MCP only after verified replacement.
9. P2: Consider shared gateway only if native tools and reusable CLI do not cover the observed need; no second scheduler/DB or public CDP.

## Sources (current documentation, checked 2026-12-02)
- https://hermes-agent.nousresearch.com/docs/user-guide/features/tool-search
- https://hermes-agent.nousresearch.com/docs/user-guide/features/code-execution
- https://hermes-agent.nousresearch.com/docs/user-guide/features/browser
- https://hermes-agent.nousresearch.com/docs/user-guide/features/web-search
- https://github.com/microsoft/playwright-cli
- https://github.com/openclaw/mcporter

No runtime config change, connector disablement, install, or production performance claim is implied by these files.

## Browser implementation pilot

See [BROWSER_BATCH.md](BROWSER_BATCH.md) for the real Chrome/Playwright DOM projection benchmark, dynamic pagination fixture and read-only public sandbox comparison. Use the existing runtime; no new browser MCP or gateway. Scope remains test-only until host-specific runtime evidence and review exist.
