# Interview And Selection

Use this reference when starting with a new user or turning an existing manual knowledge-base routine into automations.

## Table Of Contents

- [Conversation Goal](#conversation-goal)
- [First Five Questions](#first-five-questions)
- [Required Configuration Matrix](#required-configuration-matrix)
- [Source Selection Questions](#source-selection-questions)
- [Starter Bundles](#starter-bundles)
- [Convert Answers Into Tasks](#convert-answers-into-tasks)
- [Do Not Over-Ask](#do-not-over-ask)

## Conversation Goal

The conversation should produce a deployable automation plan, not a broad wish list. Keep asking until you can answer:

- What is the knowledge base?
- Which sources are allowed?
- Which sources are high value enough to automate now?
- Which system will run recurring jobs?
- What must never be read, stored, or sent?
- What output proves the system worked?

## First Five Questions

Ask these first unless the answers are already obvious from local files:

1. Which folder or cloud workspace is the knowledge base?
2. Should the automation only update the wiki, or should it also notify you?
3. What should be updated automatically: chats, meetings, web articles, local work traces, social content, reminders, daily summaries, health checks, or backups?
4. Which sources are forbidden or sensitive?
5. What operating system or always-on machine will run the tasks?

Explain why these questions matter:

- Folder scope prevents accidental crawling of unrelated personal data.
- Notification policy separates private knowledge maintenance from external actions.
- Source selection keeps the first setup small enough to succeed.
- Forbidden sources are a safety boundary, not an afterthought.
- OS/runtime determines scheduling and credential storage.

## Required Configuration Matrix

Capture answers in this shape before creating tasks:

| Field | Meaning | Example |
| --- | --- | --- |
| `vault_root` | Root folder containing `wiki/` or intended knowledge base | `~/notes/wiki-vault` |
| `raw_layer` | Whether raw sources are stored separately | `.raw/`, `sources/raw/`, none |
| `primary_language` | Language for wiki pages and summaries | Chinese, English |
| `allowed_sources` | Sources the user explicitly allows | Lark minutes, selected local folders |
| `forbidden_sources` | Sources not to scan | personal photos, salary sheets |
| `notification_channels` | Where summaries or prompts may be sent | IM only, email, none |
| `scheduler` | Runtime for recurring tasks | Codex heartbeat, cron, Task Scheduler |
| `review_policy` | Whether independent review is required | simple self-check, validation agent |
| `backup_policy` | How changes are preserved | git commit, cloud sync, none |

## Source Selection Questions

### Chat Or Messaging

Ask:

- Which chat app or export source is allowed?
- Is direct database access allowed, or only exported files?
- Should the system capture all messages, only messages from the user, or only selected conversations?
- What counts as durable knowledge: people, tasks, decisions, project facts, meeting arrangements, links, files?
- Should the automation create reminders, or only write reminder candidates for confirmation?

Purpose:

- Chat is noisy. The automation must convert messages into object updates, not daily chat summaries.
- Sender filtering can reduce privacy risk and processing cost.
- Reminder extraction needs a separate confirmation layer to avoid unwanted external actions.

### Meeting Or Recording Systems

Ask:

- Which meeting/minutes system is used?
- Does the user have API or CLI access?
- Should summaries and transcripts both be read?
- Are participant names, client names, or financial details allowed in the wiki?
- Should all recordings be processed or only owner/participant matches?

Purpose:

- Meeting summaries are often incomplete; transcripts provide evidence.
- Owner/participant filters prevent scanning unrelated company material.
- Recording systems often require refreshed tokens and explicit scopes.

### Screen Activity Or Local Work Traces

Ask:

- Is screen or app activity tracking already installed?
- Is OCR/screenshot collection allowed?
- Should audio be disabled?
- What retention period is acceptable?
- Should the system only surface candidates, or also ingest content after tracing back to the source?

Purpose:

- Screen traces are powerful but high risk. Use them as discovery signals first.
- Short retention and disabled audio reduce privacy impact.
- OCR/window titles are not enough for wiki facts; formal writeback still needs source verification.

### Web Or Official Source Monitors

Ask:

- Which official pages, RSS feeds, repositories, or docs should be monitored?
- Should non-official sources be allowed?
- What counts as new: URL, title, content hash, release version, or changed date?
- Should no-op checks update the wiki or only automation memory?

Purpose:

- Monitors should deduplicate by stable source identity.
- Official sources reduce rumor ingestion.
- No-op should leave audit evidence without polluting the wiki.

### Social Content Or Public Replies

Ask:

- Is the goal archiving content, understanding performance, drafting replies, or posting replies?
- Which account/session may be used?
- Are login/captcha interruptions expected?
- What public knowledge may be used in replies?
- Must AI-generated labels be included?

Purpose:

- Public replies have a different privacy boundary from private knowledge.
- Login and captcha should block safely, not trigger repeated retries.
- The reply system should not leak private wiki content.

### Reminders And Action Candidates

Ask:

- Should the system only detect reminder candidates, or also create tasks/calendar events?
- Which channel should ask for confirmation?
- What minimum time/date certainty is required?
- What should happen when a candidate expires?

Purpose:

- Reminder detection and task creation are separate permissions.
- Users often want "candidate -> confirm -> execute", not silent calendar/task creation.

### Daily Summary Or Nightly Reflection

Ask:

- Is the output a daily briefing, a durable memory operation, or both?
- Should it send a short notification?
- Should it update long-term pages, principles, or only write a dated note?
- What should the "one thing to do next" optimize for?

Purpose:

- A daily briefing helps attention; a nightly reflection rewires the wiki.
- The task should not mistake a receipt page for actual memory consolidation.

## Starter Bundles

### Minimal Personal Vault

Use when the user is cautious or setup is new:

1. Wiki health check.
2. Daily or nightly summary.
3. One manually supplied inbox or web monitor.
4. Weekly backup.

### Source-Heavy Second Brain

Use when the user already has chat/meeting/work traces:

1. Chat or meeting ingestion.
2. Source candidate deep research.
3. Daily summary.
4. Nightly reflection.
5. Operations status.
6. Health check.

### Public Content Operator

Use when the knowledge base supports social content:

1. Public content archive.
2. Public reply candidate/reply lane.
3. Private/public boundary review.
4. Daily performance/idea summary.
5. Backup and health check.

## Convert Answers Into Tasks

For each selected source, produce:

- Task name.
- Purpose in one sentence.
- Source scope.
- Schedule and why.
- Required credentials.
- Output pages.
- State file.
- Run artifact path.
- Health gate.
- User-facing notification behavior.
- Blockers before activation.

Then group tasks into:

- `active_now`: safe to create and run.
- `paused_until_credentials`: create docs/state but do not schedule.
- `manual_only`: user must run intentionally.
- `declined`: explicitly out of scope.

## Do Not Over-Ask

If the user wants momentum, ask the first five questions, propose a starter bundle, and continue. Save detailed per-source questions until the user selects that source.
