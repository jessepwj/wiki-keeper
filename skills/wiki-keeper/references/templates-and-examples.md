# Templates And Examples

Use this reference when drafting concrete artifacts after the user has selected sources and scheduler style.

## Table Of Contents

- [Task Card Template](#task-card-template)
- [User Confirmation Template](#user-confirmation-template)
- [Initial State Template](#initial-state-template)
- [Runbook Template](#runbook-template)
- [No-Op Run Template](#no-op-run-template)
- [Blocked Run Template](#blocked-run-template)
- [Automation Handoff Template](#automation-handoff-template)
- [Starter Bundle Example](#starter-bundle-example)
- [Prompt Example](#prompt-example)

## Task Card Template

```markdown
## <task name>

- `lane_id`: `<stable-lane-id>`
- `objective`: <what durable knowledge problem this solves>
- `source_scope`: <allowed source folders/accounts/APIs/pages>
- `forbidden_scope`: <what must not be read>
- `target_store`: <wiki folder/pages/status file>
- `cadence`: <frequency and rationale>
- `trigger`: <scheduler and trigger>
- `owner`: <user/team/agent lane>
- `permissions`: <credentials/scopes/login state>
- `approval_gate`: <what requires user confirmation>
- `success_criteria`: <evidence that the run succeeded>
- `stop_conditions`: <auth failure, captcha, health errors, privacy boundary>
- `audit_log`: <where plan/run/review evidence is written>
- `recovery`: <first action after failure>
```

Task card field rationale:

- `lane_id` gives scripts, state files, and status panels a stable key.
- `objective` prevents a lane from becoming a mechanical scrape with no durable knowledge purpose.
- `source_scope` and `forbidden_scope` are the privacy boundary.
- `target_store` tells future agents where durable knowledge and run evidence should land.
- `cadence` explains the timing tradeoff, so the schedule is not copied blindly.
- `trigger` names what wakes the job; the executor still needs to be named in the runbook or scheduler definition.
- `permissions` records required scopes or login state without storing secrets.
- `approval_gate` separates detection from external action.
- `success_criteria`, `audit_log`, and `recovery` define how another agent proves the lane worked or resumes it safely.

## User Confirmation Template

Use this before creating active automations:

```text
I am ready to create these lanes:

1. <lane name>: <purpose>, <cadence>, <runtime>
2. <lane name>: <purpose>, <cadence>, <runtime>

I will not touch:
- <forbidden source>
- <external action>

Before I activate them, please confirm:
- These source scopes are allowed.
- These schedules are acceptable.
- These notification channels are allowed.
- These actions require confirmation: <list>.
```

If the user already gave clear approval, summarize it and proceed.

## Initial State Template

```markdown
---
type: automation-state
title: "<Lane Name> State"
lane_id: "<lane-id>"
status: active
created: YYYY-MM-DD
updated: YYYY-MM-DD
last_success_at: YYYY-MM-DDTHH:MM:SS+TZ
last_success_run:
overlap_minutes: 10
pending_queue_status: none
---

# <Lane Name> State

## Purpose

<Why this lane exists.>

## Source Scope

- Allowed:
- Forbidden:

## Cursor

- Last success:
- Overlap:
- Next window:

## Pending Queue

None.

## Known Blockers

None.

## Recovery

If blocked, restart from `last_success_at - overlap_minutes`.
```

## Runbook Template

```markdown
# <Lane Name> Runbook

## Purpose

<The durable outcome, not just the action.>

## Source Access

- Tool/API/export:
- Required credentials:
- Auth check:
- Forbidden scope:

## Workflow

1. Read agent instructions, hot cache, this runbook, state, last run.
2. Compute compensation window.
3. Collect sources.
4. Write candidate ledger.
5. Process accepted candidates.
6. Write object-level wiki updates.
7. Run review.
8. Run health check.
9. Update shared entry points.
10. Advance or preserve state.

## Writeback Rules

- Primary landing page:
- Allowed page types:
- Shared indexes:
- No-op location:

## Review Rules

<When independent review is required and what it checks.>

## Health Gate

<Command or manual validation.>

## Blocked Recovery

<What to do for auth, missing source, failed health, pending queue, or user confirmation.>
```

## No-Op Run Template

```markdown
---
type: ingest-run
title: "<Lane Name> No-Op YYYY-MM-DD"
status: completed
created: YYYY-MM-DD
lane_id: "<lane-id>"
---

# <Lane Name> No-Op YYYY-MM-DD

## Window

- `window_start`:
- `window_end`:
- `overlap`:

## Checked Sources

| Source | Command/API/File | Result |
| --- | --- | --- |
| <source> | `<command or URL>` | <count/hash/status> |

## Decision

No durable wiki update was needed because <reason>.

## State

- Advance cursor: yes/no
- New `last_success_at`:
- Pending: none / <details>

## Health

- Command:
- Result:
```

## Blocked Run Template

```markdown
---
type: ingest-run
title: "<Lane Name> Blocked YYYY-MM-DD"
status: blocked
created: YYYY-MM-DD
lane_id: "<lane-id>"
---

# <Lane Name> Blocked YYYY-MM-DD

## Window Attempted

- `window_start`:
- `window_end`:

## Blocker

Key error or condition:

```text
<exact error if available>
```

## Impact

- State advanced: no
- Pending recorded: yes/no
- User action needed:

## Recovery

1. <first recovery step>
2. Re-run from `last_success_at - overlap`.
```

## Automation Handoff Template

```text
Objective:
<What this automation lane must accomplish.>

Hard boundaries:
- <forbidden source/action>
- <state advancement rule>
- <notification rule>

Current state:
- Last success:
- Pending:
- Latest run:

Acceptance:
- <run artifact>
- <object page update or no-op evidence>
- <health gate>
- <state decision>

Return:
- Report active/paused/blocked.
- Do not create external actions without explicit confirmation.
```

## Starter Bundle Example

For a cautious personal Obsidian vault:

```text
Active:
1. Weekly wiki health check.
2. Daily source monitor for 3 official URLs.
3. Nightly reflection that reads only wiki hot/log and source-monitor output.

Paused:
1. Chat ingestion, pending explicit export folder.
2. Reminder candidate watcher, pending notification policy.

Manual:
1. Public comment replies.
```

Why this bundle works:

- It proves the update loop without touching private chats.
- It creates state/runbook/health habits first.
- It leaves sensitive and public-action lanes paused until the user confirms.

## Prompt Example

```text
Maintain the <vault name> wiki by monitoring <source list>. Every trigger must read the lane state, compute the window from last_success_at minus overlap to trigger_start, collect only allowed sources, write a candidate ledger, update durable object pages only when source evidence supports it, run the health check, and advance state only after run evidence is complete. If there is no new source, write a no-op run with checked sources and counts. Do not send notifications or create external tasks unless explicitly allowed.
```
