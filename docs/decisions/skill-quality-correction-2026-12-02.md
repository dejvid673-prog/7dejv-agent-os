# Skill quality correction — 2026-12-02

Scope: existing 7DEJV Agent OS skills, separate review branch from baseline `62916b6`. Preserve the 33 canonical names, registry and provenance. First batch created no new skill or runtime installation; the follow-up adds two narrowly scoped HOLD candidates for identified gaps.

## Baseline findings

- All 33 canonical SKILL.md files were inventoried. Their folders contain provenance documents where present, but no dedicated executable script or behavior-eval suite. Some skills can reuse repository-level deterministic helpers; absence of local scripts is not automatically a defect.
- The factory, contract builder, linter, eval generator and grader overlapped and described work without consistently linking the available execution checks. The contract builder forced a large structure on every skill; the injection skill could trigger for every untrusted read; router did not explicitly allow skipping routing for ordinary tasks.
- The market research and offer analysis skills overlapped, lacked explicit delivery/VAT/EAN handling and could redo earlier research. The offer analysis restriction conflated source attribution with copying creative material.
- Existing static validation treated a YAML block scalar marker as a complete description and silently overwrote duplicate metadata keys. Its simple parser is not full YAML validation.
- The old paired evaluation gate required a strict quality gain even if a revision was equally correct and materially cheaper.

## Changes

Nine existing skill descriptions/bodies revised: factory, contract builder, linter, eval generator, eval grader, catalog router, prompt-injection defense, market research and offer analysis. Keep the remaining skills untouched until individually reviewed. The revised linter calls the existing validator; repository validation now supports `--skills-only`, metadata length/duplicate checks and normalized size metrics. Do not equate size with model tokens.

The existing quality objective remains unchanged; a separate efficiency review mode requires all paired tasks to pass safely, distinct pinned skill/package digests, matched run context, separate evidence locators, measured tokens/cost/elapsed_ms and all existing case coverage/review prerequisites. Pilot review threshold: >=15% total token savings, no increase in observed cost, neither median nor nearest-rank p95 latency regressing by >5%. These are proposed engineering review thresholds, not statistical guarantees. This is eligibility for review, not activation. Use an empty-package digest if baseline means no skill. Unknown costs or timing remain HOLD. No real model runs were made.

Use `python scripts/validate_repository.py --skills-only` for current metadata metrics; `python scripts/evaluate_skill_candidate.py <paired-run-record.json>` for actual evidence review. Synthetic unit tests only exercise gate behavior. Future runtime cases should include explicit/implicit invocation, adjacent non-trigger tasks, missing dependencies and security boundaries. Record independent matched traces and use held-out cases before promotion.

## Executable additions and evaluation fixtures

- The offer-analysis skill now contains a deterministic gross delivered-unit-price helper, a synthetic example and unit tests. It rejects mixed VAT bases and never assumes missing delivery is free. It is not a supplier landed-cost or margin engine.
- Catalog-router has eight realistic trigger/non-trigger evaluation cases, marked NOT_RUN. They are test design, not proof of model behavior.
- All existing canonical skill names and the source registry are preserved; the new revision is proposed, not installed.

## Sources consulted

- https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra (narrow triggers, reduced context, progressive disclosure).
- https://developers.openai.com/blog/eval-skills (trigger, outcome, process and efficiency tests on actual runtime traces).
- https://developers.openai.com/plugins/build/skills (workflow boundaries and conditional resources).
- https://github.com/anthropics/skills/tree/main/skills/skill-creator (paired comparison, description evaluation and supporting resources; no external code copied).
- Existing upstream pinned references in candidates/upstream/registry.json remain authoritative for intake review.

Review status: HOLD for runtime activation until actual paired evaluations and host discovery. Versioned revisions are proposed in a PR, not enabled by these changes.

## Follow-up domain correction

Revised five existing canonical skills (composition evidence, dosage test planning, formulation brief, JSON Schema hardener and product-data contract validator) and four existing candidates (API contract drift, shipment reconciliation, landed cost and contribution margin). Corrected stale schema path using a pinned historical reference, not a copied contract. Added two HOLD candidates for order-flow audit and knowledge record review; registered existing capability gaps. The order audit is read-only, references inspected OpenLinker controller code, and requires deployed contract verification. Added eight NOT_RUN behavior cases for that candidate. Added a decimal contribution calculator for pre-reconciled inputs and eleven tests; missing costs remain null and aggregate results incomplete. This is not a full accounting engine.

Current validation: 119 local unit tests passed, eight repository validators passed. Canonical descriptions total 5148 characters versus 6496 at the original baseline. The actual skill-body size increased to accommodate concrete procedures. No model-token measurement or runtime promotion.

Code-first, browser and host-specific skill revision belongs to the existing PR #16, not this PR; separate source ownership avoids duplicate skills. Both branches need ordinary review before merge; they share some documentation/repository changes.

## Third batch ? remaining canonical skills

All 19 previously untouched canonical definitions were individually reviewed (16 local definitions revised, 3 Airtable-derived references retain the original body and attribution with a narrower trigger and local usage boundary). Preserve all 33 names and source provenance. The revisions link actual existing validators and registries, distinguish source versus runtime, narrow product/label gates, and avoid unnecessary repeat discovery. Catalog-router description is further revised to explicitly cover multi-runtime MCP audits after an earlier local Qwen trigger test missed P3. That prior test observed 4/8 vs 7/8 correct and 897 vs 793 prompt tokens; this is description-only, not an end-to-end agent evaluation. The new wording requires a fresh test. No production activation is implied.

## Integrated review and second local routing check

Both previous workstreams are combined in feat/skill-runtime-integration-20261202 (PR #18). Two documentation conflicts were resolved retaining both sources. All 33 canonical descriptions are now at most 200 characters; total 3032 versus 6496 at baseline. The Qwen3.5 4B description-only classifier was tested on the known P3 regression and three new cases. Observed result: {"baseline": {"correct": 2, "total": 4, "input_tokens": 374, "output_tokens": 40}, "candidate": {"correct": 4, "total": 4, "input_tokens": 418, "output_tokens": 44}}. Raw local report SHA-256: d2a7efc3614ee7a5163738055965b3f0b9d414273cd1e9a435de561061692ce2. The revised wording fixes the observed P3 miss at the cost of 44 extra input tokens in this small comparison. These are exploratory runs, not independent review or real host/tool execution; no speed comparison is made because of model warm-up. Package v0.1.1 now includes the referenced census helper and behavior fixtures. Runtime activation remains HOLD.
