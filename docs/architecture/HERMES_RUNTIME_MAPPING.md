# Hermes compatibility — CLI observation

Observed installed Hermes v0.21.5+4972.g7239625 (upstream 7239625a; release build date 2026-09-24) through read-only version/help commands. This is a dated observation, not a current deployment guarantee. Upstream documentation: https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation ; https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban ; https://hermes-agent.nousresearch.com/docs/user-guide/profiles ; https://hermes-agent.nousresearch.com/docs/user-guide/security .

| Foundation concept | Observed installed CLI surface | Verification |
|---|---|---|
| Profile | profile list/create/install | Help only; not created |
| Task and scope | kanban create: title, --body-file, --assignee, --workspace, --branch | Help only |
| Dependencies | --parent and kanban link | Help only; native task IDs require mapping |
| Duplicate avoidance | --idempotency-key | Help only |
| Limits | --max-runtime, --max-retries | Help only; retries flag is failure threshold, not extra retries |
| Skills | --skill | Help only; actual discovery and activation remain unverified |
| Review | kanban request-review --reviewer --metadata | Help only; do not use --force to bypass claim |
| Completion | kanban complete --summary --metadata, create --completion-contract | Help only; actual criteria/evidence/authenticity checked separately |
| Ownership/recovery | claim, reclaim, runs, heartbeat | Help only; atomic semantics described by CLI |
| Tools | tools and per-session toolsets | Help only; no permissions changed |

Native status names need explicit mapping to the 7DEJV contract at the adapter boundary (e.g. ready/todo are not automatically identical to BACKLOG, review is not DONE). Do not mirror the board into GitHub as a competing queue. Store task contract as a private attached artifact or metadata with version/digest and stable idempotency key. Verify exact installed flag behavior on isolated synthetic board before enabling dispatch. Preserve actual native run IDs and authorization boundaries. No new profile, board, cron, provider call, dependency installation or runtime configuration change occurred in this stage. No automatic Hermes update.
