# Control Plane

Use this reference to design the reusable state, runbook, run artifacts, and health gates behind automated knowledge updates.

## Table Of Contents

- [Mental Model](#mental-model)
- [Compensation Window](#compensation-window)
- [State File Schema](#state-file-schema)
- [Runbook Contents](#runbook-contents)
- [Ingest-Run Artifacts](#ingest-run-artifacts)
- [Candidate Ledger](#candidate-ledger)
- [Object-Level Writeback](#object-level-writeback)
- [Shared Entry Points](#shared-entry-points)
- [Health Gates](#health-gates)
- [No-Op Rules](#no-op-rules)
- [Pending Rules](#pending-rules)
- [Operations Status Panel](#operations-status-panel)

## Mental Model

An automated knowledge update system has five layers:

1. Source layer: chat exports, meeting transcripts, web pages, local files, APIs, browser sessions, screen traces.
2. Candidate layer: what might matter, with evidence and priority.
3. Knowledge layer: durable object pages in the wiki.
4. Operations layer: state, run records, reviews, health reports, status panels.
5. Notification layer: IM/email/task/calendar only when explicitly allowed.

Do not collapse these layers. Most failures come from treating a run log as knowledge, a source signal as truth, or a notification as completion.

## Compensation Window

Every recurring source task needs a coverage cursor.

Default rule:

```text
window_start = last_success_at - overlap
window_end = trigger_start_time
```

Advance `last_success_at` only if:

- the source query covered the intended window;
- candidate processing completed or pending was recorded;
- required review passed;
- health gate passed or no wiki writes were made;
- run artifact and state update are written.

Reasons:

- Natural-day logic loses data after missed runs.
- Overlap catches late-arriving edits and clock skew.
- State advancement is the audit boundary between "covered" and "maybe missed".

## State File Schema

Use Markdown with YAML frontmatter or JSON. Markdown is easier for agents to read; JSON is easier for scripts. Pick one and stay consistent.

Minimum fields:

```yaml
---
type: automation-state
title: "Lane Name State"
status: active
lane_id: lane-id
last_success_at: 2026-01-01T00:00:00+08:00
last_success_run: null
last_checked_window_start: null
last_checked_window_end: null
overlap_minutes: 10
pending_queue_status: none
pending_items: []
blocked_reason: null
updated: 2026-01-01
---
```

Body sections:

- Purpose.
- Source scope.
- Current cursor.
- Pending queue.
- Known blockers.
- Last successful evidence.
- Recovery steps.

Frequent field rationale:

- `last_success_at` is the coverage cursor. It says what time range has actually been processed and verified.
- `last_checked_window_start` / `last_checked_window_end` record the most recent attempted window, even when the run blocked or produced no durable update.
- `overlap_minutes` catches late-arriving edits, delayed transcripts, clock skew, and source APIs that revise recent items.
- `pending_queue_status` and `pending_items` prevent unresolved candidates from being lost when the main cursor advances.
- `blocked_reason` explains why the lane cannot progress without pretending the run succeeded.
- `last_success_run` points future agents to the evidence they should inspect before changing state.

For high-volume lanes add:

- `source_manifest_path`
- `last_source_hash`
- `last_notification_id`
- `last_health_check`
- `backfill_needed`
- `paused_reason`

High-volume field rationale:

- `source_manifest_path` and `last_source_hash` support cheap delta checks without rereading every source.
- `last_notification_id` prevents duplicate messages when a run is retried.
- `last_health_check` separates source success from wiki integrity success.
- `backfill_needed` marks known uncovered history instead of hiding it behind a fresh cursor.
- `paused_reason` explains whether the lane is paused for credentials, user approval, privacy review, or platform limits.

## Runbook Contents

Every lane that runs repeatedly needs a runbook. Include:

1. Purpose: what durable knowledge problem the lane solves.
2. Source permissions and forbidden scopes.
3. Startup context files.
4. Source collection commands or APIs.
5. Candidate ledger format.
6. Object-level writeback rules.
7. Review rules.
8. Health check.
9. State advancement.
10. Notification policy.
11. Blocked recovery.
12. Examples of no-op, pending, completed, and blocked runs.

Runbooks should explain why each guardrail exists. Future agents should not remove a step because it looks slow.

## Ingest-Run Artifacts

Use dated run files for audit and recovery:

```text
wiki/meta/ingest-runs/YYYY-MM-DD-lane-plan.md
wiki/meta/ingest-runs/YYYY-MM-DD-lane-run.md
wiki/meta/ingest-runs/YYYY-MM-DD-lane-review.md
```

For simple lanes, one `run.md` can be enough. For source-heavy lanes, keep plan/run/review separate.

Plan fields:

- `window_start`
- `window_end`
- source query commands
- candidates
- proposed landing page
- decision
- reason
- priority
- pending/skip/deep-process

Run fields:

- executed window
- source files/URLs/API results
- pages created/updated
- no-op evidence
- blockers
- health result
- state decision

Review fields:

- reviewer identity or review method
- candidates missed?
- source evidence sufficient?
- object landing pages correct?
- privacy boundary respected?
- health gate passed?
- state may advance?

## Candidate Ledger

Candidates prevent two bad outcomes: missing important sources and flooding the wiki.

Each candidate should include:

| Field | Purpose |
| --- | --- |
| `candidate_id` | stable reference |
| `source_pipeline` | where it came from |
| `original_signal` | raw clue, link, title, message, file |
| `candidate_type` | article, meeting, person, project, reminder, risk |
| `user_context` | why it matters to the user |
| `existing_wiki` | current coverage |
| `knowledge_gap` | covered, shallow, mentioned-only, new, stale/conflict |
| `score` | priority or confidence |
| `decision` | process, update, pending, skip |
| `landing_page` | one primary object page |
| `reason` | why this decision was made |

No source should disappear just because it was skipped. Skips need reasons.

## Object-Level Writeback

Durable wiki pages should be organized around objects:

- People: identity, relationship, facts, events, open questions.
- Projects: state, decisions, risks, next actions, evidence.
- Sources: article/doc/report contents and claims.
- Concepts: reusable patterns, definitions, tradeoffs.
- Events: what happened, when, who, evidence, outcome.
- Risks: evidence, impact, mitigation, owner.

Avoid formal pages titled only by date or automation run unless they are run artifacts. A daily run can link to object pages, but it should not be the only place where facts live.

## Shared Entry Points

After meaningful knowledge changes, update the user's equivalent of:

- `wiki/index.md`: catalog and discovery.
- `wiki/log.md`: chronological operation record.
- `wiki/hot.md`: recent context cache.
- domain `_index.md` pages: local discovery.
- operations status: current automation health.

If there are no durable wiki changes, do not force hot/log updates. Write no-op evidence to automation memory or run artifacts.

## Health Gates

Use whatever health checks the vault supports. Common checks:

- dead wikilinks;
- frontmatter validity;
- duplicate aliases;
- orphan pages;
- index coverage;
- JSON/YAML parseability;
- git status;
- scheduler status;
- source API auth status.

Health check failure rules:

- If the failure was caused by this run, fix before advancing state.
- If it is pre-existing, report it and avoid broad cleanup unless requested.
- If the check cannot run, mark the run blocked or completed-with-warning depending on whether wiki writes occurred.

## No-Op Rules

A no-op is valid only when it says:

- what window was checked;
- which source commands/API/pages were used;
- what counts were returned;
- what was already known;
- why no durable knowledge update was needed;
- whether state advanced.

No-op is not valid when it only says "nothing new" or `DONT_NOTIFY`.

## Pending Rules

Use pending when:

- source access failed but may recover;
- review did not pass;
- a candidate needs user confirmation;
- a page needs manual merge/delete/rename;
- a login/captcha/permission gate stopped the run;
- source data was too noisy to trust.

Pending should include a concrete recovery action and should prevent cursor advancement unless the uncovered window is safely represented in the pending queue.

## Operations Status Panel

Create an operations status page when there are at least three recurring lanes.

Minimum table:

| Lane | Frequency | Status | Last success | Owner/runtime | Notes |
| --- | --- | --- | --- | --- | --- |

Statuses:

- `fresh`: ran within expected window.
- `due`: may be late but not yet incident.
- `stale`: needs investigation.
- `blocked`: known blocker.
- `paused`: intentionally stopped.
- `unknown`: no state evidence.

This panel is for session recovery. It should be generated by script where possible, but a manual page is acceptable for small systems.
