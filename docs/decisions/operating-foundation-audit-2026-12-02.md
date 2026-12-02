# Operating foundation audit — 2026-12-02

Scope: task v2, profile factory, tool-contract registry, action planning, evidence review, knowledge and decision record interfaces. First implementation was reviewed before merge.

Findings and repairs:
- Native Kanban exists in the installed CLI; custom queue is not justified. Preserve native state and do not infer deployment from help output.
- A task marked DONE/PASSED without evidence references could previously pass shape validation. Added a mandatory evidence reference check and negative fixture; authenticity still requires real review.
- Draft profile could contain a capability gap without explicit coverage output. Added a read-only report showing catalog coverage versus unverified runtime and permanent deployment HOLD for drafts.
- Knowledge and decision schemas originally described structure without a semantic freshness check. Added reproducible date checks, stale/retracted handling, reviewer/approver requirements and negative tests.
- Scope checks and budget estimates remain caller-supplied planning data, not a trusted ledger or runtime permission. External action gate cannot grant actual permission. All examples synthetic, no external actions.

Remaining HOLD: actual Hermes board/profile integration, authentic identity/evidence verification, private storage adapter and record lineage checks, verified provider model/cost ledger, real end-to-end/behavior tests. JSON Schema documents are checked for structure; the Python helpers implement selected semantic constraints, not full Draft 2020-12 validation. No dependency was installed. No claim of production readiness.
