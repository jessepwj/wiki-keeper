# Validation And Review

Use this reference before declaring an automated knowledge-base setup complete, after editing automation prompts, or after a failed/stale run.

## Table Of Contents

- [Review Philosophy](#review-philosophy)
- [Setup Validation Checklist](#setup-validation-checklist)
- [Prompt Review Checklist](#prompt-review-checklist)
- [Filesystem Review](#filesystem-review)
- [Scheduler Review](#scheduler-review)
- [Dry Run](#dry-run)
- [Independent Review Agents](#independent-review-agents)
- [Forward Test Prompts](#forward-test-prompts)
- [Acceptance Criteria](#acceptance-criteria)
- [Common Failure Modes](#common-failure-modes)
- [Final Report Template](#final-report-template)

## Review Philosophy

A recurring automation is complete only when another agent can recover it after context loss. Documentation, state, and scheduler definitions are part of the product.

Review should answer:

- Will it run?
- Will it read only allowed sources?
- Will it write durable knowledge, not just logs?
- Will it stop safely when blocked?
- Can a future agent see what happened?

## Setup Validation Checklist

For each lane:

- Automation or scheduler exists, or is explicitly marked proposed/paused/manual.
- The scheduler uses the correct workspace/root.
- The prompt or command is self-sufficient.
- Runbook exists for recurring lanes.
- State file exists and has initial cursor/pending fields.
- Output paths are defined.
- Health gate is defined.
- Privacy boundaries are explicit.
- State advancement rules are explicit.
- Notification behavior is explicit.
- Recovery step exists for auth/login/captcha/API failures.

## Prompt Review Checklist

A good automation prompt includes:

- Real purpose, not just task name.
- Compensation window rule.
- Startup files.
- Source collection method.
- Candidate ledger fields.
- Object-level writeback requirements.
- No-op evidence requirements.
- Pending/blocked behavior.
- Review requirement if any.
- Health check.
- State advancement conditions.
- Final report fields.

Reject prompts that:

- say "run daily" but omit cursor logic;
- allow silent `DONT_NOTIFY`;
- skip source evidence;
- write only dated summaries;
- advance state before review/health;
- mix private knowledge into public outputs;
- create tasks/calendar/events without confirmation.

## Filesystem Review

Check:

- No example private path was copied into the user's new setup.
- No user IDs, API keys, chat IDs, tokens, or thread IDs were copied from a template.
- New files live under the intended vault/project.
- `.raw/` source files are not modified except manifests when the vault convention allows it.
- Shared files such as hot/log/index were reread before patching in a busy vault.
- Generated files are linked from an index or discoverable status page.

## Scheduler Review

For Codex automations:

- `kind=heartbeat` for contextful tasks.
- `kind=cron` for detached deterministic jobs.
- `target_thread_id` present only when intentionally binding to a thread.
- `cwds` correct for cron jobs.
- Status is active/paused as intended.

For OS schedulers:

- command path exists;
- working directory is set;
- interpreter path exists;
- executor is identified: script, CLI, agent runner, or model-calling workflow;
- account/user context has file permissions;
- log or report path is available;
- timeout is reasonable;
- overlapping runs are handled or avoided.

Reject scheduler plans that say "Task Scheduler/cron will do the meeting summary" without specifying the script, agent automation, or LLM runner that performs the semantic work.

Treat a scheduler success with no run artifact as a failed automation, not a completed run. The scheduler only proves the trigger fired; the run artifact proves the executor actually covered the intended window.

## Dry Run

Prefer this sequence:

1. Run health check manually.
2. Run one deterministic lane manually.
3. Trigger one agent lane with a small safe window, or create it paused and inspect prompt/state.
4. Confirm a no-op run produces evidence.
5. Confirm a blocked dependency does not advance state.

If a source is sensitive or external-action capable, dry-run should not send messages, create tasks, post replies, or alter third-party state unless the user explicitly requests it.

## Independent Review Agents

For complex setups, use separate reviews:

1. Configuration review: scheduler, paths, state, runbooks.
2. Knowledge quality review: object-level writeback and source evidence.
3. Privacy review: forbidden sources, public/private boundary, notifications.
4. Recovery review: blocked, stale, pending, no-op, missed runs.

Do not pass the review agent your desired answer. Pass the created artifacts and ask it to find blockers.

## Forward Test Prompts

Use realistic prompts like:

```text
Use $wiki-keeper at <skill_path> to design a starter automation bundle for a macOS Obsidian vault that should monitor RSS feeds, create a nightly reflection, and run weekly health checks. Ask only essential questions first, then propose the setup.
```

```text
Use $wiki-keeper at <skill_path> to inspect this existing vault and propose which recurring lanes should be active, paused, or manual. Do not create external tasks.
```

Replace `<skill_path>` with the actual skill folder path before sending a forward-test prompt.

Avoid prompts like:

- "Review whether the compensation-window rule is present."
- "Find the bug I think exists."

Forward tests should reveal whether the skill guides behavior naturally.

## Acceptance Criteria

A setup passes when:

- the user can name which lanes are active and why;
- each active lane has a scheduler/runtime;
- each recurring lane has state and recovery instructions;
- recurring lanes have real state files and at least one dry-run, no-op, or sample run artifact;
- one no-op or dry-run is evidenced;
- health check or equivalent validation has run;
- private/public boundaries are documented;
- future agents can inspect an operations status or run artifacts before acting.

## Common Failure Modes

### Natural-Day Skip

Symptom: task says "already ran today" and exits.

Fix: enforce `last_success_at -> trigger_start` compensation, with overlap.

### Log-Only Knowledge

Symptom: daily run files contain all facts; project/person/source pages stay stale.

Fix: require object-level landing pages and review them.

### Silent No-Op

Symptom: no new wiki page and no evidence.

Fix: no-op must write memory/run artifact with window and source counts.

### Overeager Notifications

Symptom: automation creates tasks/calendar/events or sends messages without confirmation.

Fix: split detection from external action; require user confirmation.

### Private-To-Public Leak

Symptom: public reply/post uses private chat/wiki facts.

Fix: create a public-safe context layer and forbid private sources.

### State Advance After Failure

Symptom: `last_success_at` moves despite failed source, missing review, or auth block.

Fix: restore cursor, write pending/blocker, retry from last safe cursor.

### Scheduler Fired But Work Did Not Happen

Symptom: OS scheduler last result is success, but no run artifact exists.

Fix: status panels should use run evidence, not only scheduler status.

## Final Report Template

```text
Setup result:
- Active lanes:
- Paused/proposed lanes:
- Manual-only lanes:
- Source permissions still needed:
- Files created/updated:
- Scheduler/runtime:
- Verification:
- Known risks:
- First recovery step:
- Seven-day success metric:
```
