# 7dejv-agent-os

Central 7DEJV control-plane repository for shared agent infrastructure.

It is the canonical source of truth for:

- agents;
- skills;
- workflows;
- prompts;
- machine-readable registries and schemas;
- multi-agent coordination contracts;
- audit/migration decisions and evidence.

Product repositories remain the source of truth for their own product code and product-specific instructions.

**Canonical storage is not the same as runtime activation.** A skill, policy or workflow stored here is not automatically discovered or enforced by Codex in another repository. Target runtimes must use a supported, verified activation path (`AGENTS.md` hierarchy, `.agents/skills`, plugin, MCP/config/managed policy, or another explicitly documented mechanism). See `SOURCE_OF_TRUTH.md` and `docs/decisions/openai-platform-alignment-2026-09-04.md`.

## Operating model

1. GitHub is authoritative; inspect online state before acting.
2. Reuse existing canonical artifacts before creating new ones.
3. Historical source copies are indexed in `docs/archive/source-manifest.json` and preserved at a pinned Git commit; never treat them as active instructions.
4. Shared artifacts are promoted only after provenance and contract review.
5. Completion requires evidence; documentation alone does not establish runtime readiness.
6. Non-trivial changes use a branch and pass the repository quality gate.
7. For current external APIs/SDKs/platforms, verify current official documentation during the task rather than relying on historical examples or agent memory.

See `AGENTS.md` for instruction precedence, security, cleanup and multi-agent rules.
See `SOURCE_OF_TRUTH.md` for canonical/reference/runtime boundaries.

## Structure

- `agents/` — canonical contracted agent definitions.
- `skills/` — canonical native-skill source artifacts (`SKILL.md` + provenance where applicable); target-runtime discovery must be separately verified.
- `workflows/` — canonical global work procedures and gates.
- `prompts/` — reusable canonical prompt assets.
- `registry/` — machine-readable repositories, agents, skills, workflows and prompts.
- `schemas/` — formal contracts for registries/tasks and future machine-readable artifacts.
- `tasks/` — multi-agent task ownership and handoff protocol.
- `scripts/` — executable deterministic validation/audit helpers.
- `.github/workflows/` — CI quality gates.
- `inventory/` — human-readable inventory views.
- `docs/inventory/` — audit/inventory evidence.
- `docs/decisions/` — architecture, promotion and cleanup decisions.
- `docs/archive/` — pinned reference archive manifest, no copied instruction bodies.
- `candidates/` — HOLD-only artifacts, not executable or canonical.
- `tests/` — deterministic contract/regression tests.

## Canonical catalogs

Machine-readable routing starts from:

- `registry/repositories.json` — repository inventory snapshot;
- `registry/agents.json` — active contracted agents;
- `registry/skills.json` — canonical skills;
- `registry/workflows.json` — active global workflows/gates;
- `registry/prompts.json` — active canonical prompts.

An artifact under a canonical directory is not allowed to silently bypass its registry where CI enforcement exists.

## Current validation

Run:

```bash
python scripts/validate_repository.py
python scripts/validate_catalogs.py
python scripts/validate_skill_registry.py
python scripts/validate_schema_documents.py
python scripts/validate_archive.py
python -m unittest discover -s tests -v
```

GitHub Actions compiles and executes all validators on pull requests and pushes to `main`. The checks cover repository inventory consistency, canonical skill identity/frontmatter, agent/workflow/prompt registry uniqueness and path coverage, required paths, JSON Schema document integrity, and a small set of high-confidence secret patterns.

## Current migration status

- Canonical skill, agent, workflow and prompt counts are defined by the machine-readable registries; do not copy stale counts into downstream repositories.
- Imported candidates remain `HOLD` until their contracts, global/local scope and overlap are resolved.
- Historical source bodies are retained in Git history, not in the active tree.
- Conflicting router/reference variants remain reference-only until referenced capabilities can be resolved against canonical registries.

The current priority is executable governance, registry completeness, conflict consolidation, correct runtime activation and evidence-backed promotion—not increasing artifact count for its own sake.

## Selective upstream intake

See [pinned external references](candidates/upstream/README.md) and [intake decision](docs/decisions/skill-intake-and-prompt-minimalism-2026-12-02.md). The offline paired-evidence gate is scripts/evaluate_skill_candidate.py; it does not execute models. Keep prompts minimal and avoid duplicate instruction sources.
