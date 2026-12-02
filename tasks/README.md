# Tasks

This directory defines the coordination contract for work performed by multiple ChatGPT/Codex/agent instances.

## State machine

`BACKLOG -> CLAIMED -> IN_PROGRESS -> VERIFY -> PASSED -> DONE`

Any active state may move to `BLOCKED` when a material dependency, safety issue or missing evidence prevents progression.

## Ownership

1. One task has one current owner.
2. `CLAIMED` reserves the task before implementation begins.
3. Another agent must not modify the same task scope without an explicit handoff or owner release.
4. Non-trivial code/repository changes use a dedicated branch.
5. Parallel work is allowed only when scopes do not overlap or when coordination is explicitly documented.

## Required task fields

Task records must satisfy `schemas/task.schema.json` and include at least:

- id and title;
- status and owner;
- repository and branch;
- goal and bounded scope;
- acceptance criteria;
- evidence references.

## Handoff

A handoff must state:

- current status;
- branch/ref;
- files changed;
- validations/tests actually run;
- known failures and risks;
- exact next action;
- new owner when known.

Completion claims without evidence remain `VERIFY` or `HOLD`; they do not become `DONE` automatically.

## V2 operating contract

New tasks use contract_version 2: revision, priority, dependencies, capability IDs, explicit resource scope and budget. V1 historical records remain compatible with the original schema. The offline checks in scripts/foundation_contracts.py require v2. Native Hermes Kanban is the operational queue; this directory does not hold a second live task board. Task/result digest, independent review and per-criterion evidence are required before the offline review gate. Actual evidence authenticity and authorization must be verified before native completion. See docs/architecture/HERMES_RUNTIME_MAPPING.md.
