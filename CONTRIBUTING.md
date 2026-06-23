# Contributing to wiki-keeper

Thanks for considering a contribution. `wiki-keeper` is a skill — its primary artifact is
**documentation that guides an agent's behavior** — so most contributions are prose, not code.

## Ways to contribute

- **New lane blueprints.** If you run a recurring maintenance routine others would benefit from,
  document it as a blueprint in `skills/wiki-keeper/references/task-blueprints.md` (purpose,
  schedule, inputs, outputs, hard rules).
- **Scheduler templates.** Add `launchd` / `systemd` / cron / GitHub Actions templates under
  `examples/schedulers/`.
- **Reference lanes.** Add a small, fully-generic example script under `examples/lanes/`.
- **Clarity fixes.** Tighten wording, fix ambiguity, improve an example.

## Ground rules for skill content

The skill's value is its discipline. Keep these invariants when editing references:

1. **Keep it vault-agnostic.** Never hard-code a private path, account, token, schedule, or vault
   name. Use placeholders (`<vault_root>`, `<user_im_id>`). See the redaction section in
   `platform-scheduling.md`.
2. **Preserve the compensation window.** Any lane prompt must resume from
   `last_success_at - overlap`, never "already ran today".
3. **No-op needs evidence.** Don't add guidance that allows a silent "nothing new".
4. **Detection ≠ action.** External actions (messages, calendar, tasks) require explicit user
   confirmation.
5. **State advances only on proof** — coverage + writeback + review + health + run artifact.

If a change weakens one of these, it will be asked to change before merge.

## Example scripts

- Must run with **standard library only** (no external dependencies) unless discussed first.
- Must be **generic**: no private schema, no client names, no machine-specific paths.
- Must include `--help` and a dry-run / read-only default where it touches files.
- Target Python 3.9+.

## Pull requests

1. Fork and branch from `main` (`feat/...`, `fix/...`, `docs/...`).
2. Keep PRs focused — one lane, one fix, one template.
3. Update `CHANGELOG.md` under `[Unreleased]`.
4. Run the checks locally (see CI in `.github/workflows/ci.yml`): markdown lint + `python -m py_compile`.
5. Describe *what* and *why*. Link any issue.

## Commit messages

Use [Conventional Commits](https://www.conventionalcommits.org/): `feat:`, `fix:`, `docs:`,
`refactor:`, `chore:`.

## Code of conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
