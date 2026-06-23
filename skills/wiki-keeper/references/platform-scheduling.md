# Platform Scheduling

Use this reference when deciding how recurring knowledge-base tasks should run across Codex App, Windows, macOS, Linux, hosted CI, or project-specific environments.

## Table Of Contents

- [Scheduler Choice](#scheduler-choice)
- [Heartbeat Vs Cron](#heartbeat-vs-cron)
- [Codex App Automation Tool](#codex-app-automation-tool)
- [Windows Notes](#windows-notes)
- [macOS Notes](#macos-notes)
- [Linux Notes](#linux-notes)
- [Hosted CI Notes](#hosted-ci-notes)
- [Project Root Differences](#project-root-differences)
- [Credentials And Permissions](#credentials-and-permissions)
- [Path And Identity Redaction](#path-and-identity-redaction)
- [Activation States](#activation-states)

## Scheduler Choice

Separate the trigger from the executor:

- Trigger: what wakes the job up, such as Codex heartbeat, Codex cron, Task Scheduler, launchd, systemd, cron, CI.
- Executor: what actually performs the work, such as an agent thread, a local Python/PowerShell script, a CLI, a browser session, or a workflow that calls an LLM API.

Do not say "use Task Scheduler" or "use cron" as the whole implementation for a semantic lane. Also identify what command, script, or agent prompt will run after the trigger fires.

Choose the runtime by the job's continuity needs:

| Runtime | Use For | Avoid For |
| --- | --- | --- |
| Codex heartbeat | tasks that benefit from a fixed thread, accumulated context, and proactive continuation | deterministic scripts that do not need conversation state |
| Codex cron/local | independent recurring audits, monitors, backups, status panels | tasks that must continue the same conversation thread |
| Codex worktree cron | codebase automation needing clean branch/worktree isolation | live personal vault writes unless user wants branch-based review |
| Windows Task Scheduler | deterministic local scripts on Windows | conversational tasks needing an agent thread |
| macOS launchd | deterministic local scripts on macOS | tasks requiring user-session UI unless configured carefully |
| Linux systemd timer/cron | server-style recurring scripts | desktop apps or locked user sessions |
| GitHub Actions/CI | repository-only checks, static site build, remote backups | private local sources, desktop chats, browser sessions |

Fast decision tree:

1. If the lane needs conversation continuity, accumulated judgment, or a visible follow-up thread, use a Codex heartbeat or equivalent agent-thread automation.
2. If the lane is an independent agent task that can start fresh but still needs LLM judgment, use Codex cron/local/worktree or another tested agent runner.
3. If the lane is fully deterministic, use the OS scheduler or CI to run the exact script/CLI and write logs.
4. If the lane touches desktop-only apps, private chats, browser sessions, or logged-in UI state, prefer the local machine and confirm session availability.
5. If no tested executor exists, create the runbook/state and mark the lane `proposed`, `manual`, or `paused_until_executor`; do not call the scheduler itself the implementation.

## Heartbeat Vs Cron

Use heartbeat when:

- the task should continue a specific thread;
- the prompt is complex and benefits from accumulated memory;
- the user expects the same visible automation conversation;
- plan-review/final-review or rich judgment is required;
- the source requires interactive desktop/session handling.

Use cron/scheduler when:

- the job is deterministic and scriptable;
- the job should not depend on previous conversation context;
- it only produces a status page or health report;
- it should run even if no user-facing thread is open;
- the environment must be fresh each time.

Do not convert heartbeat business tasks into cron just to work around a local bug unless the user explicitly accepts losing thread continuity.

## Codex App Automation Tool

If the Codex automation tool is available:

1. Inspect existing automations first.
2. Prefer updating an existing automation over creating a duplicate.
3. Preserve fields not discussed with the user.
4. Use `heartbeat` with `destination=thread` or a real `targetThreadId` when continuity is required.
5. Use `cron` with `cwds` and `executionEnvironment` for detached workspace jobs.
6. Use suggested create/update when local environment setup needs user review.
7. Do not show raw RRULE strings unless the user asks.

Every automation prompt should be self-sufficient. Do not rely on the scheduler name to explain the task.

If the Codex automation tool is not available, the minimum acceptable deliverable is:

- a task card for each selected lane;
- a runbook and initial state file for each recurring lane;
- scheduler-specific instructions or scripts marked `proposed` or `manual`;
- a clear statement that no live automation was created.

Do not claim a recurring task is active until the target scheduler or automation system confirms it.

## Windows Notes

Windows-specific considerations:

- Paths may contain spaces or non-ASCII characters. Use quoted `-LiteralPath` in PowerShell.
- Prefer PowerShell scripts for Task Scheduler, with explicit working directory.
- If a job touches files, set "Start in" to the vault root.
- Interactive desktop apps may not be available in background sessions.
- Browser or chat app automations may require the user to stay logged in.
- Some systems distinguish `C:\...` from `\\?\C:\...`; do not string-normalize paths casually when repairing local state.
- Do not run broad automatic SQLite/state repairs without backups and integrity checks.

Task Scheduler is good for:

- wiki health check scripts;
- cache generation;
- operations status;
- git backup;
- deterministic archive/cleanup reports.
- waking a local agent/LLM runner script if that script is explicitly built and tested.

Task Scheduler is weak for:

- agent judgment;
- long interactive browser workflows;
- tasks that need the same conversation context.
- source triage or meeting/chat interpretation when no deterministic executor exists.

## macOS Notes

macOS options:

- `launchd` for per-user recurring jobs.
- `cron` for simple command schedules, though launchd is usually better.
- Shortcuts or Automator only when UI automation is truly needed.

Considerations:

- Grant Full Disk Access / Automation permissions when reading local app data.
- Desktop chat apps and screen capture require privacy permissions.
- Use absolute paths and set working directory in plist.
- Keychain access may not be available in non-interactive sessions.

## Linux Notes

Linux options:

- `systemd --user` timers for user-level jobs.
- system-wide systemd timers for server jobs.
- cron for simple recurring commands.

Considerations:

- Headless servers cannot read desktop apps without exports/API.
- Secrets should come from environment files or a secret manager, not checked into the vault.
- Use service logs as part of the run evidence.

## Hosted CI Notes

Use hosted CI only for repository-contained tasks:

- lint wiki links;
- build docs;
- run tests;
- create health reports;
- back up to a remote.

Do not use hosted CI for:

- private desktop chats;
- local browser sessions;
- local files outside the repository;
- credentials that the user has not explicitly provided.

## Project Root Differences

Do not assume the vault is the current repository root. Determine:

- where `wiki/` lives;
- where `.raw/` or source storage lives;
- whether the vault is a git repo;
- whether the automation should run in the vault, a code repo, or both;
- whether several projects share one knowledge vault.

When a project writes to a separate vault, record both:

- `source_project_root`
- `knowledge_vault_root`

## Credentials And Permissions

Store credential requirements in the runbook, but do not store secrets in the skill, runbook, or automation prompt.

For each credential, record:

- provider;
- required scopes;
- auth check command;
- refresh behavior;
- failure symptom;
- recovery step.

If credentials are missing, create state/runbook and leave the automation paused or blocked. Do not fake success.

## Path And Identity Redaction

When turning an existing user's setup into a reusable skill:

- Replace local paths with placeholders.
- Replace user IDs, chat IDs, thread IDs, account names, and API tokens.
- Replace platform-specific account details with "ask the user".
- Keep the pattern, not the private value.

Examples:

```text
BAD: <copied-local-absolute-path-to-another-user-automation-memory>
GOOD: <CODEX_HOME>/automations/<lane-id>/memory.md

BAD: <copied-real-user-im-id>
GOOD: <user_im_id>
```

## Activation States

Use clear activation states:

- `active`: scheduled and should run.
- `paused`: configured but intentionally not running.
- `blocked`: should run but cannot because a dependency is missing.
- `proposed`: plan exists; user has not approved creation.
- `manual`: user or agent must run intentionally.

Never report `active` unless the scheduler or automation was actually created and enabled.
