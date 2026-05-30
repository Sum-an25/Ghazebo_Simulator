#!/usr/bin/env python3
"""Generate a Markdown trainee report from simulator session metadata."""

from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
TEMPLATE_PATH = REPO_ROOT / "templates" / "trainee_report_template.md"
LOGS_DIR = REPO_ROOT / "logs"
REPORTS_DIR = REPO_ROOT / "reports"


DEFAULTS = {
    "trainee_name": "TBD",
    "instructor_name": "TBD",
    "flight_objective": "TBD",
    "trainee_actions": "TBD",
    "observed_issues": "TBD",
    "failsafe_events": "Placeholder: no automated failsafe extraction yet.",
    "landing_accuracy": "Placeholder: no automated landing accuracy scoring yet.",
    "instructor_remarks": "TBD",
    "result": "TBD",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate a trainee report for a simulator session.")
    parser.add_argument("--session", required=True, help="Session id, session directory, or metadata JSON path.")
    parser.add_argument("--trainee-name", default=None)
    parser.add_argument("--instructor-name", default=None)
    parser.add_argument("--instructor-remarks", default=None)
    parser.add_argument("--result", choices=["pass", "fail", "TBD"], default=None)
    return parser.parse_args()


def resolve_metadata_path(session: str) -> Path:
    candidate = Path(session)
    if candidate.is_file():
        return candidate
    if candidate.is_dir():
        return candidate / "session_metadata.json"

    for root in (LOGS_DIR, LOGS_DIR / "backend_sessions"):
        path = root / session / "session_metadata.json"
        if path.exists():
            return path
        path = root / f"session_{session}" / "session_metadata.json"
        if path.exists():
            return path

    raise FileNotFoundError(f"Could not find session metadata for: {session}")


def render_template(template: str, values: dict[str, object]) -> str:
    rendered = template
    for key, value in values.items():
        rendered = rendered.replace(f"{{{{{key}}}}}", str(value if value is not None else "TBD"))
    return rendered


def main() -> int:
    args = parse_args()
    metadata_path = resolve_metadata_path(args.session)
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    values = {**DEFAULTS, **metadata}
    if args.trainee_name:
        values["trainee_name"] = args.trainee_name
    if args.instructor_name:
        values["instructor_name"] = args.instructor_name
    if args.instructor_remarks:
        values["instructor_remarks"] = args.instructor_remarks
    if args.result:
        values["result"] = args.result

    values.setdefault("date_time", datetime.now().isoformat(timespec="seconds"))
    values.setdefault("mission", "TBD")
    values.setdefault("scenario", "TBD")

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_id = f"trainee_report_{values.get('session_id', metadata_path.parent.name)}"
    output_path = REPORTS_DIR / f"{report_id}.md"
    output_path.write_text(render_template(TEMPLATE_PATH.read_text(encoding="utf-8"), values), encoding="utf-8")

    print(f"Generated report: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
