#!/usr/bin/env python3
"""Wiki health-check lane (reference implementation).

A deterministic, read-only health check for a Markdown knowledge vault. It reports three classes of
problem that quietly rot a wiki:

  1. dead wikilinks   -- ``[[Target]]`` references with no matching page
  2. bad frontmatter  -- a YAML frontmatter block that does not parse as ``key: value`` lines
  3. orphan pages     -- pages with no inbound wikilinks (discovery risk)

This is a *reference* lane for the wiki-keeper skill. It uses the standard library only, never
writes to your source files, and exits non-zero when issues are found so a scheduler or CI step can
gate on it.

Usage:
    python health_check.py --vault PATH [--report REPORT.md] [--quiet]

The optional ``--report`` writes a Markdown report; without it, results print to stdout.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

WIKILINK = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")


@dataclass
class Findings:
    dead_links: list[tuple[str, str]] = field(default_factory=list)  # (page, target)
    bad_frontmatter: list[str] = field(default_factory=list)         # page
    orphans: list[str] = field(default_factory=list)                 # page

    @property
    def total(self) -> int:
        return len(self.dead_links) + len(self.bad_frontmatter) + len(self.orphans)


def iter_markdown(vault: Path) -> list[Path]:
    """All Markdown files, skipping dot-folders (e.g. .git, .obsidian, .raw)."""
    return [
        p
        for p in vault.rglob("*.md")
        if not any(part.startswith(".") for part in p.relative_to(vault).parts)
    ]


def page_name(path: Path) -> str:
    """Obsidian addresses pages by unique filename stem, no path."""
    return path.stem


def extract_frontmatter(text: str) -> tuple[str | None, bool]:
    """Return (frontmatter_block, is_valid). is_valid is True when there is no frontmatter."""
    if not text.startswith("---\n"):
        return None, True
    end = text.find("\n---", 4)
    if end == -1:
        return None, False  # opened but never closed
    block = text[4:end]
    # Minimal validation: every non-blank, non-list, non-continuation line is ``key: value``.
    for line in block.splitlines():
        if not line.strip() or line.startswith((" ", "\t", "-")):
            continue
        if ":" not in line:
            return block, False
    return block, True


def check_vault(vault: Path) -> Findings:
    pages = iter_markdown(vault)
    known = {page_name(p) for p in pages}
    findings = Findings()
    inbound: dict[str, int] = {page_name(p): 0 for p in pages}

    for path in pages:
        name = page_name(path)
        text = path.read_text(encoding="utf-8", errors="replace")

        _, ok = extract_frontmatter(text)
        if not ok:
            findings.bad_frontmatter.append(name)

        for target in WIKILINK.findall(text):
            target = target.strip()
            if target in inbound:
                inbound[target] += 1
            if target not in known:
                findings.dead_links.append((name, target))

    findings.orphans = sorted(n for n, count in inbound.items() if count == 0)
    return findings


def render_report(vault: Path, findings: Findings) -> str:
    lines = [
        f"# Wiki health check",
        "",
        f"- Vault: `{vault}`",
        f"- Issues found: **{findings.total}**",
        "",
    ]

    def section(title: str, items: list[str]) -> None:
        lines.append(f"## {title} ({len(items)})")
        lines.append("")
        if not items:
            lines.append("None.")
        else:
            lines.extend(f"- {item}" for item in items)
        lines.append("")

    section("Dead wikilinks", [f"`{p}` -> `[[{t}]]`" for p, t in findings.dead_links])
    section("Bad frontmatter", [f"`{p}`" for p in findings.bad_frontmatter])
    section("Orphan pages", [f"`{p}`" for p in findings.orphans])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read-only health check for a Markdown wiki vault.")
    parser.add_argument("--vault", required=True, type=Path, help="Path to the vault root.")
    parser.add_argument("--report", type=Path, help="Write a Markdown report to this path.")
    parser.add_argument("--quiet", action="store_true", help="Suppress the stdout summary.")
    args = parser.parse_args(argv)

    vault: Path = args.vault.expanduser()
    if not vault.is_dir():
        parser.error(f"vault is not a directory: {vault}")

    findings = check_vault(vault)
    report = render_report(vault, findings)

    if args.report:
        args.report.expanduser().parent.mkdir(parents=True, exist_ok=True)
        args.report.expanduser().write_text(report + "\n", encoding="utf-8")

    if not args.quiet:
        print(report)

    # Non-zero exit lets a scheduler / CI step gate on health.
    return 1 if findings.total else 0


if __name__ == "__main__":
    raise SystemExit(main())
