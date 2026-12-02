# Decision: prefer selective external skill intake and minimal prompts

**Superseded in part:** standalone prompt assets have been removed from the live tree by skill-domains-2026-12-02.md. The following preserves the earlier decision; selective intake and evidence gate remain applicable.

Retain the two existing reusable prompt entry points as compatibility assets; they must not contain a second independently maintained procedure. Keep task input and evaluation fixtures separate from instruction contracts. New standalone prompts require a concrete use case not covered by a skill, agent contract or workflow. Prefer a shorter task brief and a reference to the canonical artifact.

Use the Agent Skills format as the portability boundary, not a claim of runtime installation. Keep one maintained skill per capability; compare the installed implementation against a pinned candidate, using identical model, configuration, task input and allowed tools. Prefer runtime-native official authoring tools where available. Do not copy entire libraries. The canonical skill factory and grader own intake and evidence evaluation.

Source reading: https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra ; https://developers.openai.com/blog/eval-skills ; pinned repository references in candidates/upstream/registry.json. The upstream registry is dated reference metadata, not dependency authorization.

The evaluation gate below is an offline evidence aggregator, not an LLM grader or an execution harness. Its thresholds are initial defaults for engineering review, not universal scientific performance standards. Actual paired runs with an authorized model, versioned artifacts, independent grading and case-level evidence remain necessary. Do not fabricate runs.
