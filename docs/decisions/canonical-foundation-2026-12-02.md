# Canonical foundation cleanup — 2026-12-02

Decision: replace 246 historical source bodies in the current tree with a manifest referencing immutable public Git history at 0c320c756db088c47565e42f7415616f7c8f6b5a. All 246 paths and blob hashes are preserved in docs/archive/source-manifest.json. The pre-change repository is also backed up locally as a verified Git bundle. This is a cleanup of the live tree, not deletion of Git history.

The existing canonical contracts remain unchanged except for explicit archive-boundary updates. Repair the dangling skills-organizer-agent reference and introduce a narrow catalog router with deterministic resolution tests. Hermes is a HOLD candidate until its actual configuration can be compared and runtime-tested.

Private source repository remains private. No previously unpublished private file is moved into this public tree. The private source is a migration staging area, not another authoritative catalog; private implementations and validation tools must be reviewed there before future promotion.

Promotion requires source/target comparison, scope, privacy, test evidence, and registry update. Keep historical audit documents as dated evidence, not current instructions.
