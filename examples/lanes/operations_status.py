#!/usr/bin/env python3
"""Operations-status lane (reference implementation).

Reads the per-lane *state files* of an automation bundle and renders one dashboard answering the
only question that matters during recovery: **is each lane healthy?**

Each lane is classified from its ``last_success_at`` cursor and expected cadence:

  fresh    -- ran within one cadence window
  due      -- between one and two cadence windows (late, not yet an incident)
  stale    -- older than two cadence windows (investigate)
  blocked  -- the state file declares a blocker
  unknown  -- no usable cursor

A status panel must classify by **run evidence**, never by "the scheduler fired". This script only
reads state files; it never trusts a scheduler's own success flag.

State files are Markdown with a YAML-style frontmatter block (see the template in
``skills/wiki-keeper/references/templates-and-examples.md``) or plain JSON. Recognised fields:

    lane_id            stable name (falls back to the filename)
    last_success_at    ISO-8601 timestamp of the last verified run
    cadence_hours      expected interval in hours (default 24)
    status             optional; "paused" is surfaced as-is
    blocked_reason     optional; when set, the lane is "blocked"

Usage:
    python operations_status.py --state-dir DIR [--output STATUS.md] [--now ISO8601]
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

FRONTMATTER_LINE = re.compile(r"^([A-Za-z0-9_]+)\s*:\s*(.*)$")

ORDER = {"blocked": 0, "stale": 1, "due": 2, "unknown": 3, "paused": 4, "fresh": 5}


@dataclass
class Lane:
    lane_id: str
    status: str
    last_success_at: str
    cadence_hours: float
    note: str = ""


def parse_state(path: Path) -> dict:
    """Extract a flat key/value dict from a JSON or frontmatter Markdown state file."""
    text = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".json":
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            return {}
    data: dict[str, str] = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        block = text[3:end] if end != -1 else ""
        for line in block.splitlines():
            m = FRONTMATTER_LINE.match(line)
            if m:
                key, value = m.group(1), m.group(2).strip().strip('"').strip("'")
                data[key] = value
    return data


def parse_dt(value: str) -> datetime | None:
    if not value or value.lower() in {"null", "none"}:
        return None
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def classify(data: dict, now: datetime) -> Lane:
    lane_id = str(data.get("lane_id") or data.get("title") or "lane")
    raw_status = str(data.get("status", "")).lower()
    blocked = str(data.get("blocked_reason", "")).strip()
    last_raw = str(data.get("last_success_at", ""))
    cadence = float(data.get("cadence_hours", 24) or 24)

    if blocked and blocked.lower() not in {"null", "none"}:
        return Lane(lane_id, "blocked", last_raw, cadence, blocked)
    if raw_status == "paused":
        return Lane(lane_id, "paused", last_raw, cadence, "intentionally paused")

    last = parse_dt(last_raw)
    if last is None:
        return Lane(lane_id, "unknown", last_raw or "-", cadence, "no cursor")

    age_h = (now - last).total_seconds() / 3600
    if age_h <= cadence:
        status = "fresh"
    elif age_h <= 2 * cadence:
        status = "due"
    else:
        status = "stale"
    return Lane(lane_id, status, last_raw, cadence, f"{age_h:.1f}h since success")


def collect(state_dir: Path, now: datetime) -> list[Lane]:
    files = sorted(p for p in state_dir.iterdir() if p.suffix in {".md", ".json"})
    lanes = [classify(parse_state(p), now) for p in files]
    lanes.sort(key=lambda l: (ORDER.get(l.status, 9), l.lane_id))
    return lanes


def render(state_dir: Path, lanes: list[Lane], now: datetime) -> str:
    counts: dict[str, int] = {}
    for lane in lanes:
        counts[lane.status] = counts.get(lane.status, 0) + 1
    summary = ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) or "no lanes"

    lines = [
        "# Operations status",
        "",
        f"- Generated: {now.isoformat(timespec='seconds')}",
        f"- State dir: `{state_dir}`",
        f"- Summary: {summary}",
        "",
        "| Lane | Status | Last success | Cadence (h) | Notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for lane in lanes:
        lines.append(
            f"| {lane.lane_id} | {lane.status} | {lane.last_success_at} | "
            f"{lane.cadence_hours:g} | {lane.note} |"
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render an operations-status dashboard from lane state files.")
    parser.add_argument("--state-dir", required=True, type=Path, help="Directory of per-lane state files.")
    parser.add_argument("--output", type=Path, help="Write the dashboard here (otherwise stdout).")
    parser.add_argument("--now", type=str, help="Override the reference time (ISO-8601); for testing.")
    args = parser.parse_args(argv)

    state_dir: Path = args.state_dir.expanduser()
    if not state_dir.is_dir():
        parser.error(f"state-dir is not a directory: {state_dir}")

    now = parse_dt(args.now) if args.now else datetime.now(timezone.utc)
    if now is None:
        parser.error(f"could not parse --now: {args.now}")

    lanes = collect(state_dir, now)
    dashboard = render(state_dir, lanes, now)

    if args.output:
        args.output.expanduser().parent.mkdir(parents=True, exist_ok=True)
        args.output.expanduser().write_text(dashboard, encoding="utf-8")
    else:
        print(dashboard)

    # Non-zero when any lane needs attention.
    return 1 if any(l.status in {"stale", "blocked"} for l in lanes) else 0


if __name__ == "__main__":
    raise SystemExit(main())
