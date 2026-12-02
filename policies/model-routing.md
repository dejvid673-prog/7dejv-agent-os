# Model routing policy — design

Use deterministic code or a native API for reproducible mechanical work. Use an existing local model when a task's quality and privacy requirements are met by observed tests; escalate to an authorized stronger model only when needed. Independent review needs a different reviewer/session and evidence, not necessarily a more expensive model. No automatic paid fallback, no credential sharing and no upload of confidential business data without a permitted route.

Record model/provider version, configuration, input/toolset digests, measured task outcome, tokens, cost currency and cost source. Maintain observed model capabilities and cost estimates privately; do not hardcode changing public prices or infer that a subscription makes API calls free. The task budget is a maximum, not a target. If budget/cost is unknown or exhausted, HOLD and report the blocker.

The current implementation is an offline profile and action-plan check. It does not choose a model, dispatch an agent or measure actual usage.
