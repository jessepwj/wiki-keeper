# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Generic reference lanes for web monitor and nightly reflection (planned).
- macOS `launchd` and Linux `systemd` scheduler templates (planned).

## [1.0.0] - 2026-06-23

### Added
- `wiki-keeper` skill: interview-driven setup, lane selection, and automation-bundle design for
  maintaining LLM-wiki style knowledge bases.
- Six reference documents:
  - `interview-and-selection.md` — first questions, configuration matrix, starter bundles.
  - `control-plane.md` — compensation window, state schema, runbooks, candidate ledger, health gates.
  - `platform-scheduling.md` — scheduler selection across Codex / Windows / macOS / Linux / CI.
  - `task-blueprints.md` — 13 concrete lane blueprints.
  - `templates-and-examples.md` — task cards, state files, runbooks, no-op / blocked run templates.
  - `validation-review.md` — setup validation, dry-run, independent review, common failure modes.
- Codex `agents/openai.yaml` interface manifest.
- Working examples: deterministic health-check lane, operations-status generator, Windows Task
  Scheduler registration template.
- Bilingual README (English + Simplified Chinese) with concept illustrations under `docs/images/`.
- Mature open-source scaffolding: README, contribution guide, code of conduct, security policy,
  issue / PR templates, `.gitattributes`, and CI.

[Unreleased]: https://github.com/jessepwj/wiki-keeper/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/jessepwj/wiki-keeper/releases/tag/v1.0.0
