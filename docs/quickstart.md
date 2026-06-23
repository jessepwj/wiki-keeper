# Quick start

This walkthrough takes you from "I have a folder of notes" to "my vault maintains itself."

## 0. Prerequisites

- An agent runtime: [Claude Code](https://code.claude.com) or [Codex](https://openai.com/codex).
- A knowledge base — ideally an LLM-wiki style vault (`.raw/` sources → `wiki/` pages →
  `index` / `log` / `hot`). A plain Obsidian vault works too.
- An always-on machine or runtime that can run scheduled tasks.

## 1. Install the skill

**Claude Code** (per-user skill):

```bash
git clone https://github.com/jessepwj/wiki-keeper.git
cp -r wiki-keeper/skills/wiki-keeper ~/.claude/skills/wiki-keeper
```

Or install the whole repo as a plugin if you manage a marketplace — see `.claude-plugin/`.

**Codex**: clone the repo and reference the skill folder by path. The default invocation prompt
lives in `skills/wiki-keeper/agents/openai.yaml`.

## 2. Start the interview

Open your agent in the vault directory and say something like:

```
Use wiki-keeper to set up automated maintenance for this vault.
Only update the wiki — do not send me messages. I'm on Windows.
Forbidden sources: anything under /private and my email.
```

wiki-keeper asks at most five questions first:

1. Which folder is the knowledge base?
2. Update-only, or also notify?
3. What to automate (health check, nightly reflection, web monitor, ...)?
4. Forbidden / sensitive sources?
5. Which OS / runtime runs the tasks?

## 3. Confirm a starter bundle

Rather than interrogating you, it proposes a small bundle. A cautious first bundle is:

```
Active:
1. Weekly wiki health check.
2. Daily monitor for 3 official URLs.
3. Nightly reflection reading only wiki hot/log + the monitor output.

Paused:
1. Chat ingestion (needs an explicit export folder).

Manual:
1. Public replies.
```

You confirm scopes, schedules, and notification policy. Only then does it build.

## 4. What gets created

For each active lane, wiki-keeper writes:

- a **runbook** — how to run it and how to recover it;
- a **state file** — `last_success_at`, overlap, pending queue, blockers;
- a **scheduler definition** — Task Scheduler / launchd / systemd / cron / CI / heartbeat;
- the first **run artifact** (a no-op or dry-run is fine) so a future agent has evidence.

If three or more lanes are active, it also creates an **operations status** page.

## 5. Verify

Ask wiki-keeper to verify before declaring done. At minimum it should:

- run the health check manually;
- dry-run one deterministic lane;
- confirm a no-op run leaves evidence (window + sources checked);
- confirm a blocked dependency does **not** advance state;
- confirm no example path or ID was copied into your setup.

## 6. Adapt an example

Want a concrete script to start from? Copy one from [`../examples/lanes/`](../examples/lanes/) and
point your scheduler at it with the [Windows template](../examples/schedulers/windows-task-scheduler.ps1).

## Troubleshooting

- **"It says it ran but nothing happened."** A scheduler firing is not a run. Check for a run
  artifact; the status panel should classify by run evidence, not scheduler status.
- **"It skipped a day."** Ensure the lane prompt uses the compensation window
  (`last_success_at - overlap`), not natural-day logic.
- **"Facts only live in daily logs."** Require object-level landing pages (people / projects /
  sources / concepts), and review them.
