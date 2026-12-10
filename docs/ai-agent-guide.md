# GCC Bot contributor and agent guide

This is the single repository guide for human contributors and coding agents.
Direct instructions from the GCC owner for a task take precedence over this guide.
Use [`CONTRIBUTING.md`](../CONTRIBUTING.md) for the public contribution process.

## Before changing anything

1. Read [`docs/todo.md`](todo.md) and the newest entries of
   [`docs/project-log.md`](project-log.md). Follow the first active task unless
   the GCC owner changes the order. A deferred item is open, not completed.
2. Read the files and relevant topic docs for that task. Check `git status` and
   start from the latest `main` on a short-lived branch. Preserve unrelated work.
3. State the intended scope and the current production boundary. If a decision
   needs a content or access owner, gather the reviewable facts before asking.

## Runtime map

- `main.py` starts the Bot; `gcc_agent/telegram/app.py` receives updates and
  applies private/group routing. `gcc_agent/access/` controls user eligibility;
  `gcc_agent/admin/` handles privileged commands.
- `gcc_agent/qa/` chooses deterministic answers and approved evidence before
  any model response. `gcc_agent/knowledge/` validates and gates case/history
  data. `gcc_agent/common/persistence/` owns SQLite storage.
- `gcc_agent/applications/handoff.py` directs applicants to official external
  forms. Do not restore in-Bot applications or scoring.
- `gcc_agent/ops/`, `.github/workflows/fly.yml` and
  [`docs/operations-runbook.md`](operations-runbook.md) cover deployment,
  health, retention and recovery.

The source of a fact matters. Current official programme pages, reviewed
canonical cases, time-bounded history and frozen legacy project links serve
different questions. Read [`docs/project-case-runtime.md`](project-case-runtime.md),
[`docs/project-data-pipeline.md`](project-data-pipeline.md) and
[`docs/qa-fact-boundaries.md`](qa-fact-boundaries.md) before changing answers.
`projects.yaml` is frozen; new structured cases go to
`data/project-case-seeds.yaml` and cannot reach Bot QA by schema validity alone.

## Evidence, privacy and access

- Keep proposal approval, planned milestone, actual payment and accepted
  delivery separate. Unknown outcomes stay unknown. Preserve the source
  currency; do not infer a payment token or current wallet address.
- Only public or approved redacted evidence may enter this public repository.
  Exclude voter-level identity, wallet/ENS, access codes, private applications,
  raw conversations and internal review material. Do not copy secrets into
  prompts, PRs, issues, tests, logs or documentation. See
  [`docs/privacy-data-map.md`](privacy-data-map.md).
- `internal/private/` is local and Git-ignored. It is not a publication path.
  Do not paste its contents into external tools or treat it as a portable team
  store.
- The `PRODUCTION_ACCESS_OPERATOR` role and platform permissions are separate.
  A GitHub write collaborator can indirectly deploy via `main`; that does
  not grant routine production-data access. Production data, secrets, Fly
  settings, GitHub rulesets, history rewrites and direct releases need the
  relevant GCC authorization and the runbook. Never force-push `main`.

## Verify and finish

For code or runtime changes, run `python -m tests` and the relevant validators
(`python -m gcc_agent.knowledge.validate_cases`,
`python -m gcc_agent.knowledge.validate_history`). Run the Affine Node tests
when changing that integration. Document meaningful test results and limits;
do not add tests that only restate a low-impact edit.

Open a PR against `main` with scope, evidence/privacy impact, test results,
deployment impact and rollback. Merging `main` triggers production deployment,
so a passing PR check is not production acceptance. After merge, verify the
required live path where relevant, then record the PR, result and remaining
risks in the project log and move the task to Done only when its exit criteria
are met. If a task is deferred, record who decided that and what resumes it.
