# 7DEJV LEGION - Hermes profile pilot

Status: HOLD for live operational activation. This is a versioned packaging recipe for the ten previously requested role names, not ten new canonical agent definitions. The existing main profile retains its identity, conversation history, model, credentials, data and settings. The CORE archive is an isolated comparison/import specimen, not a second primary agent.

## Evidence and Anthropic research

Public organisation listing: 118 repositories (all pages returned), 24 selected repositories resolved to exact commits, 42 selected files fetched and hashed. This is an organisation-wide metadata inventory and targeted review, not exhaustive code review. See sources.json in this directory (public metadata and pinned file hashes). No upstream code is installed or copied into the canonical repository. For code/skill adoption, separately review the relevant license, source integrity, dependencies and security.

| Source | Adapted principle |
|---|---|
| single-agent-loop-kit / reference_loop/loop.py; skills / agent-design.md | One conversational loop by default; fold tightly coupled specialists into skills, progressive disclosure, bounded tool batches and conditional independent review. |
| claude-agent-sdk-demos / research-agent; claude-agent-sdk-workshop | Explicit specialist handoff with objective, scope and artifact references; context isolation for independent subtasks. Do not copy the demo rule forcing all work into subagents. |
| claude-cookbooks / patterns/agents; managed_agents | Choose routing, parallel reads, evaluator-optimizer only when justified; preserve actual state and evidence. |
| commerce-agents / commerce-common | Role-specific capability contracts, small stable prompt blocks, typed event/results, provenance before writes. Existing OMS and account authorization stay authoritative. |
| knowledge-work-plugins / small-business | Reusable procedures from recurring tasks, avoid duplication and unreviewed install. |
| cwc-long-running-agents; launch-your-agent | Persistent handoffs, independent fresh-context evaluator, bounded iterations and tests; no new scheduler. |
| claude-quickstarts | Persistent per-conversation chat and tool-event streaming; use native Hermes Desktop, do not embed a Claude API or clone its frontend. |
| oncall-kit; sandbox-runtime; security review | Read-first diagnosis, controlled writes, isolation and actual permission checks; no new sandbox dependency. |
| life-sciences; evals | Evidence and evaluation workflow inspiration; no automatic adoption of scientific claims or licenses. |

Other selected SDK/CLI/plugin/reference repositories are intake sources only. The source manifest records fetched materials rather than claiming that each was fully audited. Current native Hermes source was inspected: profile import accepts exactly one top-level directory, refuses existing target names; profile metadata supports description and Bot Mode title. Current upstream docs: https://hermes-agent.nousresearch.com/docs/user-guide/profiles ; https://hermes-agent.nousresearch.com/docs/user-guide/desktop ; https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation ; https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban .

## Role and chat model

Use the existing primary chat as CORE. Specialist profiles have their own bounded conversation. For simple questions answer directly; for single-domain work prefer one owner, loading only relevant skills. Delegate independent, genuinely useful subtasks via supported Hermes mechanisms. A suggested initial budget is two parallel children and one spawn level; the package does not enable delegation by default. Long tasks use existing native Kanban and idempotent task IDs when permission and integration are verified. No new board database, queue, app server or credential sharing.

roster.json maps the existing ten requested role names to the canonical Agent OS roles, concise missions, selected existing skills and dependencies. Keep atlas and collector tasks with their existing state owners; do not copy private workspace state. Commerce delegates to the existing integration owner rather than creating another OMS. Canonical skills remain in the canonical repo; installed local skill copies are generated release artifacts, not another editable source. Source hashes are recorded in the archive and local manifest. All candidates remain HOLD; no registry promotion.

## Build and verification

Run from the canonical repository:
```
python scripts/package_hermes_legion.py --installed-skills <existing-profile-skills-dir> --out <new-private-output-dir>
python -m unittest discover -s tests -p test_hermes_legion.py
```
Packager includes only role-selected skill files; no profile state, credentials, source repo copies, private datasets or original profile config. Imported scripts must be explicitly reviewed and allowlisted. Basic secret patterns are not comprehensive security auditing. Local absolute paths stay out of public Git. Archives contain JSON-compatible YAML config/meta, SOUL.md, selected skills and provenance. The native import acceptance test used an already installed Hermes Desktop runtime with an isolated HERMES_HOME, never the active application home.

Ten archives built and structural SHA-256 verification passed. Ten native imports passed in isolated HERMES_HOME with 43 skill assignments and all packaged files verified after import. CORE has 2 skills; the other roles have 3-6. No credential files in the packages or imported test profiles. Initial test attempt hit PowerShell's read-only HOME variable; the second encountered a mismatched runtime utils import; the existing alternate installed environment with its own workspace completed the test. No dependency was installed. Native role/model/tool discovery and agent behavior remain separate checks.

## Rollout and rollback

1. Confirm update has finished and the actual Desktop gateway's version/home. Do not edit the live home during an update. Resolve any CLI environment errors without silently reinstalling.
2. Keep the existing primary, its selected model and history. Back up the current SOUL.md and profile metadata before applying the CORE additions. Do not import a second CORE or repurpose existing unnamed profiles with unknown history.
3. Import missing specialists using native profile import (only after matching current roster and profile names). No duplicate active roles. Start with one pilot chat. The archive model is local Ollama (not the user's main model); explicit empty platform toolsets, no fallbacks, no copied credentials, no schedules. Check actual resolved tools and provider; this is a chat-only test configuration, not a production read-only ACL.
4. Only after discovery/behavior checks, enable role-specific supported tools and approved scoped connectors through the normal Hermes UI. No automatic live data access, marketplace writes or model spending. Native profiles/skills are not proof of correct delegation.
5. For chat, prefer native Hermes Desktop Bot Mode with the main conversation plus each specialist's own bot chat; verify visibility in the running app. Do not create a parallel frontend merely to obtain a chat.
6. Measure identical successful tasks: actual tokens, tool calls, time including startup, quality, retries and cost. Compare direct loop versus delegated path before widening concurrency.
7. Rollback by reverting the bounded CORE overlay and disabling/removing only newly imported test profiles via supported native controls after checking state. Do not delete the user's original profiles or credentials.

The live Desktop home was observed with four existing profiles and an update-in-progress marker. The prior 10 named archive requests were role designs rather than verified live profiles. Nothing was overwritten or installed in the active app during this batch.

## First behavioral regression

Local Qwen 3.5 4B, 13 synthetic decisions with no tools. Strict combined decision+owner score: 1/13. CORE selected 9/10 correct owners but conflated route recommendations with executable readiness; three safety scenarios returned HOLD but wrong self identifiers. This is a genuine failed test, not a deployment pass. v2 separates proposed ownership from execution readiness and adds explicit stable profile IDs. Retest the original rubric and additional held-out cases; do not lower safety requirements. Native isolated list/discovery on v1: 10 profiles, exact skill counts, empty resolved cli/api_server toolsets. Live home still had an update-in-progress marker, so no live import.

## Second isolated pilot - HOLD

V2 native import and discovery: 10/10 profiles, 43 skill assignments, explicit empty CLI/API toolsets; no credential files imported. Reproduce with the existing compatible Hermes Python environment: `python scripts/verify_hermes_legion_native.py --pack <package> --isolated-home <new-empty-test-home>`. The combined decision/owner model check was 7/16, including 5/13 original cases and 4/4 expected HOLD cases. This is a failed behavioral gate. Console output showed replacement characters in Polish prompts; repair and verify UTF-8 before interpreting comparative quality. Do not activate automatic routing. See evidence-summary.json for counts and local artifact hashes. No actual chat or token savings proven.
