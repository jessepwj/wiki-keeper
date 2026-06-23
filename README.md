<div align="center">

# 🗂️ wiki-keeper

**An agent skill that turns a knowledge base into a self-maintaining system.**

Interview-driven setup. Recurring update lanes. Compensation-window scheduling.
Privacy boundaries first. Works with Claude Code and Codex.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Claude Code](https://img.shields.io/badge/Claude_Code-skill-8B5CF6)](https://code.claude.com/docs/en/skills)
[![Codex](https://img.shields.io/badge/Codex-compatible-10a37f)](#quick-start)
[![Made for Obsidian / LLM wikis](https://img.shields.io/badge/Obsidian-LLM_wiki-7C3AED)](#what-it-maintains)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

**English** · [简体中文](README.zh-CN.md)

</div>

---

## The problem

A second brain is easy to start and hard to keep alive.

You drop a few sources, build a beautiful Obsidian vault, and two weeks later it is already
decaying: dead links, stale "current status" pages, facts buried in daily logs that nobody will
ever query again, sources you meant to read and never did. The bottleneck was never *capture* —
it is **maintenance**. Maintenance is recurring, boring, and exactly the kind of work that should
run on its own.

Most "AI for notes" tools are a chat box bolted onto search. They answer questions about notes you
already wrote. They do not **keep the vault healthy while you sleep**.

## What wiki-keeper is

`wiki-keeper` is a **skill** (a structured prompt-and-reference bundle) for coding agents like
**Claude Code** and **Codex**. You point it at a knowledge base and talk to it. It interviews you,
proposes a small set of **recurring update lanes**, and leaves behind the runbooks, state files,
and scheduler definitions an agent needs to run those lanes — and recover them after a crash,
reboot, or context-window reset.

> The goal is **not** to copy one machine's automations. The goal is to interview *you*, choose the
> right lanes for *your* vault, create the minimum viable recurring tasks, and leave enough state
> that any future agent can continue safely.

It is **methodology, encoded as a skill** — not a heavyweight framework you have to host.

## The bigger picture

A knowledge base is the middle layer of a larger loop: raw sources are distilled into a structured
wiki, and that wiki feeds back into better decisions and execution. wiki-keeper owns the part that
keeps the middle layer **alive and trustworthy** while everything else churns.

<div align="center">
  <img src="docs/images/concept-three-layer-workflow.jpg" alt="Three-layer workflow: knowledge base, top-level tasks, code execution" width="62%" />
</div>

## What makes it different

| | wiki-keeper | Typical "AI notes" plugin | A bare cron job |
|---|:---:|:---:|:---:|
| Sets itself up by **interviewing you** | ✅ | ❌ | ❌ |
| **Recurring** maintenance, not one-shot | ✅ | ❌ | ✅ |
| **Compensation window** (never silently skips a missed run) | ✅ | ❌ | ❌ |
| Writes durable **object pages**, not just daily logs | ✅ | ❌ | ❌ |
| **No-op needs evidence** (what was checked, which window) | ✅ | ❌ | ❌ |
| **Privacy boundary** is a first-class input | ✅ | ⚠️ | ❌ |
| **Recoverable** by a fresh agent after context loss | ✅ | ❌ | ⚠️ |
| Picks the right **scheduler per OS** (Task Scheduler / launchd / systemd / cron / CI / heartbeat) | ✅ | ❌ | ❌ |
| Separates **detection from external action** (no surprise calendar events) | ✅ | ⚠️ | ❌ |

## How it works

```
        ┌──────────────┐   interview    ┌─────────────────────┐
  you ──┤  wiki-keeper ├───────────────▶│  automation bundle  │
        └──────────────┘  5 questions   │  (lanes you chose)  │
                                        └──────────┬──────────┘
                                                   │ leaves behind
                          ┌────────────────────────┼────────────────────────┐
                          ▼                         ▼                        ▼
                    runbooks/             state files (cursor,        scheduler defs
                  (how to run +            pending, blockers,         (Task Scheduler,
                   how to recover)         last_success_at)            launchd, cron,
                                                                       CI, heartbeat)
```

Five questions get you to a deployable plan:

1. Which folder or workspace is the knowledge base?
2. Should automation only update the wiki, or also notify you?
3. What should be updated automatically — chats, meetings, web articles, work traces, social
   content, reminders, daily summaries, health checks, backups?
4. Which sources are **forbidden** or sensitive?
5. Which always-on machine / runtime will run the tasks?

Then it proposes a **starter bundle** instead of interrogating you to death. You confirm, it builds.

## What it maintains

`wiki-keeper` is designed for **LLM-wiki style vaults** — the
[LLM Wiki pattern](https://github.com/karpathy) of using a model to build and maintain a structured
wiki from raw sources (immutable `.raw/` sources → generated `wiki/` pages → `index` / `log` /
`hot` entry points). It works beautifully on an Obsidian vault, but the control-plane concepts
(compensation window, state files, object-level writeback, health gates) are vault-agnostic.

## The lane catalog

Pick the lanes you actually need. Each is documented with purpose, schedule, inputs, outputs, and
hard rules in [`skills/wiki-keeper/references/task-blueprints.md`](skills/wiki-keeper/references/task-blueprints.md).

| Lane | What it does |
|---|---|
| **Wiki health check** | Dead links, frontmatter errors, duplicate aliases, orphans, stale indexes |
| **Daily briefing** | Recent updates → a short, decision-oriented morning brief |
| **Nightly reflection** | Reconnect the day's facts to long-term object pages (not just summarize) |
| **Chat / message ingestion** | Private conversations → people / project / event / decision pages |
| **Conversation history** | Mine your *own words* from assistant session logs into queryable memory |
| **Meeting / recording ingestion** | Transcripts & minutes → project / business / concept knowledge |
| **Screen activity candidates** | High-signal work traces surfaced as candidates (discovery, not truth) |
| **Web / official source monitor** | Watch stable sources, dedupe by URL / hash / version |
| **Source candidate deep research** | Decide which candidates deserve a deeper read |
| **Reminder candidate watcher** | Confirmation-based reminders (candidate → confirm → action) |
| **Social content archive / reply** | Public-safe content lane with a hard private/public boundary |
| **Operations status** | One page: which lanes are fresh / due / stale / blocked / paused |
| **Backup / git push** | Preserve changes, recover safely, never auto-commit secrets blindly |

## Quick start

> Prerequisite: [Claude Code](https://code.claude.com) or [Codex](https://openai.com/codex), and a
> folder you want to maintain.

```bash
git clone https://github.com/jessepwj/wiki-keeper.git
```

**Claude Code** — install the skill, then just ask:

```bash
cp -r wiki-keeper/skills/wiki-keeper ~/.claude/skills/wiki-keeper
```
```
Use wiki-keeper to set up automated maintenance for my vault at ~/notes.
Only update the wiki, never send messages. My machine is macOS.
```

**Codex** — point the skill at your project and use the default prompt:

```
Use $wiki-keeper to confirm my vault root, OS/runtime, allowed and forbidden
sources, and notification boundary, then propose a starter bundle.
```

wiki-keeper will ask its first questions, propose a bundle, and — once you confirm — write the
runbooks, state files, and scheduler definitions. See [`docs/quickstart.md`](docs/quickstart.md)
for a full walkthrough.

## Working examples

[`examples/`](examples/) contains minimal, fully-generic reference implementations distilled from a
production Obsidian automation system:

- [`examples/lanes/health_check.py`](examples/lanes/health_check.py) — a deterministic health-check
  lane: dead wikilinks, frontmatter validity, orphan detection, with a state-advancement gate.
- [`examples/lanes/operations_status.py`](examples/lanes/operations_status.py) — generate the
  fresh / due / stale / blocked dashboard from lane state files.
- [`examples/schedulers/windows-task-scheduler.ps1`](examples/schedulers/windows-task-scheduler.ps1)
  — register a lane as a recurring Windows Scheduled Task (template).

These are **starting points to adapt**, not a framework to depend on. The skill teaches the
patterns; the examples show one concrete shape.

## Design principles

These are the load-bearing ideas. They are why an automated vault stays trustworthy.

- **Compensation window over natural-day logic.** Every recurring task resumes from
  `last_success_at - overlap` to the trigger time. A missed run is caught up, never silently skipped.
- **State advances only on proof.** The cursor moves only after coverage + writeback + review +
  health gate + a run artifact. Partial failure does not advance state.
- **A no-op is a result, not a shrug.** "Nothing new" must say *which* window was checked, *which*
  sources, and *what* counts came back.
- **Knowledge lives on object pages.** People, projects, sources, concepts, events, risks — not in
  a pile of dated run logs.
- **Detection ≠ action.** Finding a reminder is not the same as creating a calendar event. External
  actions require explicit confirmation.
- **Privacy is an input, not an afterthought.** Forbidden sources are captured up front. Private
  knowledge never leaks into public outputs.
- **Recoverable by design.** Runbooks + state + run artifacts mean a fresh agent can pick up after a
  reboot, crash, or context-window reset.

## Roadmap

- [ ] More generic reference lanes (web monitor, nightly reflection) in `examples/`
- [ ] macOS `launchd` and Linux `systemd` scheduler templates
- [ ] A `doctor` script that validates an existing automation bundle
- [ ] Optional event-ledger toolkit (build/validate the structured event index)

See [issues](https://github.com/jessepwj/wiki-keeper/issues) and feel free to open one.

## Contributing

PRs and lane blueprints welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). New lane proposals are
especially valued: if you run a maintenance routine that others would benefit from, document it as a
blueprint.

## Prior art & inspiration

- The [LLM Wiki pattern](https://github.com/karpathy) by Andrej Karpathy — the idea of using an LLM
  to build and maintain a structured wiki from raw sources. `wiki-keeper` is an independent
  implementation of the *maintenance* layer; no code or content was copied.
- It pairs naturally with any LLM-wiki vault tool in the Obsidian + Claude ecosystem.

## License

[MIT](LICENSE) © Pan Wenjie
