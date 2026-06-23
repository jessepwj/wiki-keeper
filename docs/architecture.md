# Architecture

wiki-keeper is a **skill**, not a runtime. It encodes a control plane for automated knowledge-base
maintenance that an agent (Claude Code, Codex) executes. This document explains the mental model.
The authoritative detail lives in
[`skills/wiki-keeper/references/`](../skills/wiki-keeper/references/).

## Five layers

An automated knowledge-update system is easiest to reason about as five layers. Most failures come
from collapsing two of them — treating a run log as knowledge, a source signal as truth, or a
notification as completion.

```
1. Source layer        chat exports, transcripts, web pages, files, APIs, screen traces
        │  (collect within an allowed scope)
        ▼
2. Candidate layer     what *might* matter, with evidence, gap assessment, and priority
        │  (triage: process / update / pending / skip — skips need reasons)
        ▼
3. Knowledge layer     durable OBJECT pages: people, projects, sources, concepts, events, risks
        │  (writeback + cross-reference + optional event ledger)
        ▼
4. Operations layer    state files, run artifacts, reviews, health reports, status panel
        │  (proof that the window was covered)
        ▼
5. Notification layer  IM / email / task / calendar — only when explicitly allowed
```

## The compensation window

The single most important rule. Every recurring task computes its window from the last *verified*
coverage point, not from the calendar:

```
window_start = last_success_at - overlap
window_end   = trigger_start_time
```

`last_success_at` advances **only** if the window was actually covered, candidates were processed
or queued, any required review passed, the health gate passed (or no writes were made), and a run
artifact was written. The overlap absorbs late-arriving edits, delayed transcripts, and clock skew.

This is what makes the system robust to missed runs, reboots, and downtime — a skipped night is
caught up on the next trigger instead of silently lost.

## State files

Each lane owns a state file (YAML frontmatter or JSON). The minimum cursor:

```yaml
last_success_at: 2026-06-23T05:30:00+08:00
last_success_run: wiki/meta/ingest-runs/2026-06-23-health-run.md
overlap_minutes: 10
pending_queue_status: none
blocked_reason: null
```

State plus runbooks plus run artifacts are what let a **fresh agent recover** after context loss.
They are not bureaucracy; they are the resume token.

## Object-level writeback

Knowledge lands on pages organized around **objects** — a person, a project, a source, a concept,
an event, a risk — not on a pile of dated run logs. A daily run may *link* to object pages, but it
must not be the only place a fact lives. Otherwise the vault accumulates logs nobody queries and the
"current state" of anything becomes un-findable.

Optionally, durable state changes also get a row in a structured **event ledger** (a 7-column table
under an `<!-- event-ledger:v1 -->` anchor) so that time-and-state questions — "what changed in
May", "where do I host X *now*", "how many times did the price change" — become mechanical lookups
instead of re-reads.

## Scheduler vs executor

A trigger is not an executor. Task Scheduler, launchd, systemd, cron, and CI **wake a job up**; they
do not provide LLM judgment, source triage, or conversation continuity. wiki-keeper always names
both: what fires the lane, and what actually does the work (a deterministic script, a CLI, or an
agent runner that calls a model). A scheduler entry alone is never the implementation of a semantic
lane.

Choose the runtime by continuity need:

| Need | Use |
|---|---|
| Accumulated context, a visible follow-up thread | Agent heartbeat |
| Independent LLM-judgment task, fresh each time | Agent cron / local |
| Fully deterministic script | OS scheduler (Task Scheduler / launchd / systemd / cron) |
| Repository-only checks | CI (GitHub Actions) |

## Safety model

- **Forbidden sources** are a first-class interview input, not an afterthought.
- **Detection ≠ action**: reminders, messages, and calendar events need explicit confirmation.
- **No private-to-public leak**: public outputs draw only from a public-safe context layer.
- **No secrets in artifacts**: runbooks record credential *requirements*, never values.
- **Conversation archives are gitignored before first write.**

## Where to read more

| Topic | Reference |
|---|---|
| Interview flow, configuration matrix, starter bundles | `references/interview-and-selection.md` |
| Compensation window, state schema, runbooks, health gates | `references/control-plane.md` |
| Scheduler selection per platform | `references/platform-scheduling.md` |
| 13 concrete lane blueprints | `references/task-blueprints.md` |
| Task cards, state / runbook / run templates | `references/templates-and-examples.md` |
| Validation, dry-run, review, failure modes | `references/validation-review.md` |
