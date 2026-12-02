# Scripts

Executable, deterministic helpers used to validate and maintain the canonical 7DEJV Agent OS repository.

## `validate_repository.py`

Current static quality gate. It:

- validates required canonical paths;
- validates `registry/repositories.json` structure and uniqueness;
- checks that the Markdown repository index contains every registered repository;
- validates canonical `skills/<domain>/<skill>/SKILL.md` frontmatter and duplicate skill names;
- scans canonical text surfaces for a small set of high-confidence secret patterns;
- historical sources are stored in Git history and indexed in docs/archive/source-manifest.json; the current tree is scanned;
- exits non-zero when blocking errors are found.

Run from the repository root:

```bash
python scripts/validate_repository.py
```

The GitHub Actions workflow `.github/workflows/repository-quality.yml` compiles and executes the validator on pull requests and pushes to `main`.

## Rules

- Keep scripts deterministic and dependency-light where practical.
- Never print complete secret values.
- Do not silently mutate audited files.
- Add tests/fixtures before materially broadening detection rules.

The domain validator checks canonical paths, capability coverage and removal of the standalone prompt layer. Use registry/skills.json for portable source paths, not hardcoded old paths.

## Operating foundation

foundation_contracts.py checks v2 task envelopes, dependency graphs, draft profiles, offline action plans and review records. It can generate a draft profile using existing capability and Skill IDs. No model/tool execution or native state change. See templates/foundation/README.md for synthetic examples. The validate_foundation.py CI check validates the registry and examples; unit tests exercise negative paths.

foundation_readiness.py reports source coverage for a draft profile and checks knowledge/decision records with an explicit as-of date. It does not validate evidence authenticity or authorize deployment/publication.

## Skill quality

Run `python scripts/validate_repository.py --skills-only` for metadata and normalized size metrics. The parser supports this repository's metadata subset, not arbitrary YAML. `evaluate_skill_candidate.py` supports the default quality objective and an explicitly selected efficiency objective with matched actual evidence. See [the decision](../docs/decisions/skill-quality-correction-2026-12-02.md). No runtime activation is implied.

## Code-first diagnostics

code_first.py inventories CLI availability, audits MCP configuration and schema byte counts, recommends routes, projects JSON fields and benchmarks synthetic serialization. No execution authorization or runtime activation. See docs/architecture/CODE_FIRST_EXECUTION.md.

## Capability census

capability_census.py compares a saved API Markdown inventory with complete MCP discovery JSON pages and optionally a prior discovery export. Distinguishes API counts, exact mappings, previews and registered tools. No execution or permission claim. Keep real exports private.

## Browser batch

browser_batch.mjs uses an existing Playwright/Chrome installation for compact DOM projection, bounded offline HTML extraction, synthetic benchmark and dynamic workflow tests, plus a two-page public sandbox smoke test. See [browser pilot](../docs/architecture/BROWSER_BATCH.md). Run node --test tests/test_browser_batch.mjs for pure input-contract checks; browser integration tests need the installed runtime. No new service, login or browser profile reuse.

## Hermes LEGION pilot

package_hermes_legion.py builds credential-free, role-scoped test profile archives from existing canonical and explicitly selected installed skill sources. See [legion](../candidates/hermes/legion/README.md). Never installs to a live Hermes home.
