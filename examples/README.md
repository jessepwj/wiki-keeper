# Examples

Minimal, fully-generic reference implementations distilled from a production Obsidian automation
system. They exist to show **one concrete shape** of the patterns the skill teaches — not to be a
framework you depend on. Copy one, read it, adapt it to your vault.

All scripts:

- use the **Python standard library only** (no `pip install`);
- default to **read-only / dry-run** where they touch files;
- take `--help`;
- target Python 3.9+.

## Lanes

### `lanes/health_check.py`

A deterministic **wiki health check** lane. Scans a vault of Markdown files and reports:

- dead wikilinks (`[[Target]]` with no matching page),
- malformed YAML frontmatter,
- orphan pages (no inbound wikilinks).

```bash
python examples/lanes/health_check.py --vault ~/notes
python examples/lanes/health_check.py --vault ~/notes --report ~/notes/wiki/meta/lint-report.md
```

Exit code is non-zero when issues are found, so a scheduler or CI step can gate on it.

### `lanes/operations_status.py`

Generate the **operations status** dashboard from per-lane state files. Reads each lane's
`last_success_at` and expected cadence and classifies it as `fresh` / `due` / `stale` / `blocked` /
`unknown`.

```bash
python examples/lanes/operations_status.py --state-dir ~/notes/wiki/meta/state
python examples/lanes/operations_status.py --state-dir ~/notes/wiki/meta/state --output ~/notes/wiki/meta/operations-status.md
```

State files are Markdown with YAML-style frontmatter (see the template in
`skills/wiki-keeper/references/templates-and-examples.md`).

## Schedulers

### `schedulers/windows-task-scheduler.ps1`

Register a lane script as a recurring **Windows Scheduled Task**. The vault root is resolved
relative to the script, so there are no hard-coded paths.

```powershell
# Run from the folder containing your lane script:
./windows-task-scheduler.ps1 -TaskName "VaultHealthCheck" `
    -ScriptPath "./health_check.py" -At "06:15" -RunNow
```

> macOS `launchd` and Linux `systemd` templates are on the roadmap — contributions welcome.

## A note on authenticity

These scripts are illustrative scaffolding written for this repository. The reusable intellectual
property is the **skill** (`skills/wiki-keeper/`): the interview flow, the control-plane discipline,
and the lane blueprints. The skill is what makes your vault self-maintaining; the examples just show
what a single lane can look like in code.
