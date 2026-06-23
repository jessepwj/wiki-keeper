# Task Blueprints

Use these blueprints to decide what each concrete recurring lane should do. Use `templates-and-examples.md` for the artifact shape after the lane behavior is chosen. Adapt paths, schedules, and tools to the user's environment.

## Table Of Contents

- [Generic Automation Prompt Skeleton](#generic-automation-prompt-skeleton)
- [Handoff Package Minimum](#handoff-package-minimum)
- [Lane: Wiki Health Check](#lane-wiki-health-check)
- [Lane: Daily Briefing](#lane-daily-briefing)
- [Lane: Nightly Reflection / Memory Consolidation](#lane-nightly-reflection--memory-consolidation)
- [Lane: Chat / Message Ingestion](#lane-chat--message-ingestion)
- [Lane: Conversation History (Assistant Session Logs)](#lane-conversation-history-assistant-session-logs)
- [Lane: Meeting / Recording Ingestion](#lane-meeting--recording-ingestion)
- [Lane: Screen Activity / Work Trace Candidates](#lane-screen-activity--work-trace-candidates)
- [Lane: Web / Official Source Monitor](#lane-web--official-source-monitor)
- [Lane: Source Candidate Deep Research](#lane-source-candidate-deep-research)
- [Lane: Reminder Candidate Watcher](#lane-reminder-candidate-watcher)
- [Lane: Social Content Archive](#lane-social-content-archive)
- [Lane: Public Comment Reply](#lane-public-comment-reply)
- [Lane: Operations Status](#lane-operations-status)
- [Lane: Backup / Git Push](#lane-backup--git-push)

## Generic Automation Prompt Skeleton

Use this skeleton for any lane:

```text
Task: <lane name>

Purpose:
<What durable knowledge or operations problem this lane solves.>

Compensation:
Every trigger must compute the window from <state.last_success_at> minus <overlap> to the current trigger start time. Do not skip because a natural-day page already exists. A no-op requires evidence.

Startup:
Read <agent instructions>, <hot cache>, <runbook>, <state>, and the last successful run.

Source collection:
Use <API/CLI/files/browser/export> within <allowed scope>. Do not read <forbidden scope>.

Candidate ledger:
Write candidates with source, evidence, proposed landing page, priority, decision, and reason.

Processing:
Read source content deeply enough to support durable claims. Write formal knowledge to object pages, not just the run log.

Event ledger:
Any state change found this run (decision / commitment / rejection / preference / status / payment / delivery / credential-handover / deployment / verification / risk) must be written as a row in the `## Event Ledger` table of the relevant object page, per the event-ledger standard (7 columns under `<!-- event-ledger:v1 -->`, absolute time, locatable evidence). Not the run log alone.

Review:
Run <self-check/validation agent/review file>. If review is required and missing, do not advance state.

Health:
Run <health command>. Fix errors introduced by this run.

State:
Advance last_success_at only after coverage, writeback, review, health, and run artifact are complete.

Notification:
Use <none/IM/email/task> only within the allowed boundary.

Final report:
Report window, source counts, candidates, pages changed, no-op/pending/blockers, health result, state advancement, and event-ledger result. The event-ledger line must read either "events recorded: N rows + target pages: [[...]]" or "no events recorded + reason".
```

## Event Ledger Dual-Write (applies to every lane)

Every lane that produces durable knowledge is a **dual-write** lane: prose to the object page **and** structured rows to the event ledger.

- A state change (decision / commitment / rejection / preference / status / payment / delivery / credential-handover / deployment / verification / risk) gets a row in the `## Event Ledger` table (literal heading) of the relevant entity or project page, under the `<!-- event-ledger:v1 -->` anchor, following the 7-column event-ledger standard. Time is absolute and anchored on the source timestamp; evidence is locatable; repeated attribute changes append a new row rather than overwrite.
- Pure-source lanes with no state change (e.g. a web monitor finding nothing actionable) are exempt, but the run report must still state the no-op explicitly.
- Every lane's run report must contain an event-ledger line: `events recorded: N rows + target pages` **or** `no events recorded + reason`. A run that changed object pages but recorded zero events with no reason is a finding.

The per-lane sections below note any lane-specific event focus; the dual-write requirement itself applies to all of them.

## Handoff Package Minimum

After choosing lanes, leave a compact handoff package that another agent can read before asking the user anything else:

```text
active_now:
- <lane_id>: <purpose>, <scheduler/runtime>, <next run evidence path>

paused_until_credentials:
- <lane_id>: <missing credential or login state>, <first recovery step>

manual_only:
- <lane_id>: <why automation is not safe or not valuable yet>

declined:
- <source/action>: <user-stated boundary>

next_agent_questions:
1. <only ask if not already answered>
2. <permission or scheduler detail>
3. <seven-day success metric or review policy>
```

Minimum rules:

- Every active lane needs a runbook, state file, and scheduler/runtime evidence.
- Every paused lane needs the exact missing permission or executor, not a vague "blocked".
- Every manual-only lane should say what would have to change before automation is safe.
- Declined or forbidden sources must be preserved so future agents do not re-ask casually.

## Lane: Wiki Health Check

Purpose:

- Keep the vault structurally reliable.
- Detect dead links, frontmatter errors, duplicate aliases, orphan risks, stale indexes.

Typical schedule:

- Daily for active personal vaults.
- Weekly for slow team vaults.

Prerequisites:

- A health script or documented manual checks.
- A report destination under `wiki/meta/`.

Outputs:

- `wiki/meta/lint-report-YYYY-MM-DD.md`
- optional `wiki/meta/operations-status.md`
- log/hot updates only when meaningful.

Hard rules:

- Low-risk fixes only.
- Do not automatically merge, delete, rename, or archive pages unless explicitly allowed.
- Separate current-run errors from historical warnings.

## Lane: Daily Briefing

Purpose:

- Turn recent source updates into a short decision-oriented briefing.
- Help the user choose the next action.

Typical schedule:

- Morning, once per day.

Inputs:

- hot cache;
- recent log;
- last source runs;
- current projects;
- operations status;
- optional notification replies.

Outputs:

- optional dated briefing page;
- automation memory;
- optional IM/email summary.

Hard rules:

- Do not create tasks/calendar events by default.
- If no durable wiki update is needed, write memory/no-op evidence.
- Keep user-facing summary short and conclusion-first.
- If the briefing needs synthesis across recent sources, use an agent automation or tested LLM runner. A scheduler alone can only trigger it.

## Lane: Nightly Reflection / Memory Consolidation

Purpose:

- Reconnect recent facts to long-term objects, principles, projects, and next focus.
- Improve the wiki, not just summarize a day.

Typical schedule:

- Late night or early morning after source lanes finish.

Inputs:

- recent source runs;
- hot/index/log;
- project/person/business/concept pages;
- operations status;
- stale/pending queues.

Outputs:

- `wiki/reflections/daily/YYYY-MM-DD-nightly-reflection.md`
- updates to long-term object pages when warranted;
- hot/log/index updates;
- optional notification summary.

Hard rules:

- Include "what changed in the knowledge base".
- Do not let the reflection page be the only durable writeback.
- If source lanes are stale/blocked, mention the reliability boundary.

## Lane: Chat / Message Ingestion

Purpose:

- Convert private conversations into object-level memory: people, projects, events, decisions, files, opportunities, risks.

Typical schedule:

- Daily with overlap.

Inputs:

- chat exports, APIs, local databases, or user-approved files.

Outputs:

- plan/review/run files;
- people/project/event pages;
- reminder candidates when appropriate;
- state cursor.

Hard rules:

- Source scope must be explicit.
- Prefer user-sent or selected conversations if privacy risk is high.
- Meeting arrangements, payments, accounts, files, and project decisions need object writeback.
- Weak acknowledgements are usually continuity/no-op evidence unless they change a commitment.
- Use validation review for high-volume or sensitive runs.

## Lane: Conversation History (Assistant Session Logs)

Purpose:

- Mine the owner's own words from assistant coding-session logs into durable, queryable memory: the decisions, preferences, commitments, rejections, and status declarations the owner stated while working.
- This is the user-turn analogue of the chat/message lane — the source is the owner talking *to an assistant*, not to other people.

Typical schedule:

- Daily with overlap, scheduled **before** the nightly reflection lane so reflection can consume the day's output.

Inputs:

- Assistant session logs, e.g. Codex / Claude CLI JSONL transcripts.
- Extract **user turns only**. The assistant's replies and tool output are not the owner's words.

Outputs:

- plan / review / run files;
- an owner decision-and-preference page (or rows on existing object pages) carrying the extracted events;
- candidate ledger;
- state cursor.

Hard rules:

- **User turns only.** Filter out injected instructions and automation prompts: lines prefixed with agent-instruction markers, environment/context blocks, compaction summaries, system reminders, command output, and tool results. These are not the owner speaking.
- **Classify into five categories**: decision / preference / commitment / rejection / status-declaration. Chit-chat, process commands ("continue", "look at this"), and bare questions do **not** become events.
- **Archives must be gitignored before the first write.** Conversation logs contain secrets and client data; the raw archive path must be in `.gitignore` before any conversation text is written there. No exceptions.
- **Events carry short verbatim quotes (≤30 chars) and source refs.** Each event row keeps the owner's short verbatim phrase (in the event or evidence column) plus a locatable back-reference (source file + line/turn index). Never copy secrets/credential values into a row — record the action only.
- Same-session repeated statements about one item collapse to the final stance; cross-session changes each get their own row (knowledge-update rule).
- Use validation review for high-volume or sensitive runs.

## Lane: Meeting / Recording Ingestion

Purpose:

- Convert recordings, minutes, summaries, and transcripts into project/business/concept knowledge.

Typical schedule:

- Daily after recordings are likely available.

Inputs:

- meeting API/CLI;
- transcript docs;
- summary docs;
- local audio/text exports.

Outputs:

- candidate plan for all eligible recordings;
- formal business/project/concept/person pages;
- state file;
- health check.

Hard rules:

- All eligible recordings must be accounted for: process, skip, pending, or already covered.
- Transcript beats summary when they conflict.
- Do not create formal pages titled only by recording date/window.
- Missing permission/token means blocked, not no-op.
- If the lane requires LLM interpretation, choose an agent automation or an explicit model-calling runner. Do not treat an OS scheduler entry alone as the executor.

## Lane: Screen Activity / Work Trace Candidates

Purpose:

- Detect high-signal work traces that should be traced back to source and filed.

Typical schedule:

- Every few hours or daily, depending on retention.

Inputs:

- screen activity tools;
- app/window titles;
- OCR summaries;
- recent local files;
- browser URLs.

Outputs:

- candidate rollup;
- candidate ledger/consumption when upgraded;
- formal pages only after source verification.

Hard rules:

- Treat screen traces as discovery signals, not facts.
- Prefer short retention and minimal capture.
- Do not ingest auth/session/admin pages unless they reveal a meaningful project state, risk, or error.
- If a URL/file is high signal, read the actual source before wiki writeback.

## Lane: Web / Official Source Monitor

Purpose:

- Monitor stable external sources for new articles, docs, releases, research, standards, pricing, or policy changes.

Typical schedule:

- Daily or weekly.

Inputs:

- official pages;
- RSS feeds;
- GitHub releases;
- docs pages;
- content manifests.

Outputs:

- automation memory no-op for no new items;
- `.raw/articles/` or equivalent for new sources;
- source/concept/entity pages;
- manifest update.

Hard rules:

- Prefer official or primary sources.
- Deduplicate by URL/content hash/version.
- No new source means memory/run evidence only unless the user wants a status page.
- Web monitors should not crawl unrelated sites.

## Lane: Source Candidate Deep Research

Purpose:

- Consume candidates found by upstream lanes and decide which deserve deeper research.

Typical schedule:

- Daily or several times weekly after upstream lanes.

Inputs:

- completed chat/meeting/screen/web/social runs;
- candidate ledgers;
- pending queues;
- existing wiki coverage.

Outputs:

- candidate plan with `knowledge_gap`, score, research route;
- formal source/concept/project pages for upgraded candidates;
- review file if formal pages changed.

Hard rules:

- Do not rescan raw chat or screen data to discover new candidates unless the runbook explicitly says so.
- Start with existing wiki coverage before external research.
- Each upgraded object has one primary landing page.
- Action reminders are not source research unless they contain reusable knowledge.

## Lane: Reminder Candidate Watcher

Purpose:

- Maintain a confirmation-based reminder layer from existing knowledge and recent runs.

Typical schedule:

- Daily morning or before working hours.

Inputs:

- reminder candidate ledger;
- recent daily/nightly/source runs;
- user replies to previous reminders if allowed.

Outputs:

- `wiki/meta/reminder-candidates.md` or equivalent;
- dated reminder run;
- optional confirmation IM.

Hard rules:

- Do not create tasks/calendar/events by default.
- Candidate -> user confirmation -> external action.
- No clear time means task/reminder candidate, not calendar event.
- Do not repeat reminders when a user has already resolved or postponed the item.

## Lane: Social Content Archive

Purpose:

- Archive public content assets and derive reusable understanding for future posting/replies.

Typical schedule:

- Daily or after publishing.

Inputs:

- creator platform metadata;
- video/audio/text assets;
- public comments;
- performance stats.

Outputs:

- content manifest;
- transcripts;
- content breakdowns;
- reply context;
- formal project/source pages when insights matter.

Hard rules:

- Preserve source metadata even if raw media is cleaned up.
- Do not overwrite a good manifest with a failed empty scrape.
- Login/captcha blocks should stop and notify, not loop.

## Lane: Public Comment Reply

Purpose:

- Draft or send public replies using only public-safe context.

Typical schedule:

- After content archive/update lane.

Inputs:

- latest content manifest;
- public comments;
- public reply context;
- approved style guide.

Outputs:

- reply plan;
- reply result;
- run log;
- optional platform actions.

Hard rules:

- Private wiki facts cannot leak into public replies.
- If sending replies, user must authorize account/session and labeling policy.
- Login/captcha means blocked.
- Every sent reply should be auditable.

## Lane: Operations Status

Purpose:

- Provide one page showing whether the automation system is healthy.

Typical schedule:

- Daily after core lanes.

Inputs:

- state files;
- latest run artifacts;
- scheduler statuses;
- health reports.

Outputs:

- `wiki/meta/operations-status.md` or equivalent.

Hard rules:

- Distinguish fresh, due, stale, blocked, paused, unknown.
- Report owner/runtime for each lane.
- Do not treat a scheduler firing as success without run evidence.

## Lane: Backup / Git Push

Purpose:

- Preserve knowledge-base changes and make recovery possible.

Typical schedule:

- Daily after source and health lanes, or manual after review.

Inputs:

- git repo or backup target.

Outputs:

- commit/push/log;
- failure evidence.

Hard rules:

- Do not auto-commit secrets unless the user has explicitly accepted that repository policy.
- Run health checks before committing when the repo supports them.
- Diverged histories and auth failures require manual recovery.
- Do not reset or discard user changes.
