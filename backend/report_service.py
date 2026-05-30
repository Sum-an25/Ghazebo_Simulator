from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


class ReportService:
    def __init__(self, repo_root: Path | None = None) -> None:
        self.repo_root = repo_root or Path(__file__).resolve().parents[1]
        self.logs_root = self.repo_root / "logs"
        self.reports_root = self.repo_root / "reports"
        self.generator = self.repo_root / "scripts" / "ubuntu" / "generate_report.py"

    def sessions(self) -> list[dict[str, Any]]:
        session_roots = [self.logs_root, self.logs_root / "backend_sessions"]
        sessions: list[dict[str, Any]] = []

        for root in session_roots:
            if not root.exists():
                continue
            for metadata_path in sorted(root.glob("session_*/session_metadata.json")):
                metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
                sessions.append(
                    {
                        "session_id": metadata.get("session_id", metadata_path.parent.name),
                        "date_time": metadata.get("date_time"),
                        "vehicle": metadata.get("vehicle") or metadata.get("selected_vehicle"),
                        "world": metadata.get("world") or metadata.get("selected_world"),
                        "mission": metadata.get("mission") or metadata.get("selected_mission"),
                        "scenario": metadata.get("scenario") or metadata.get("selected_scenario"),
                        "qgc_ip": metadata.get("qgc_ip"),
                        "herelink_ip": metadata.get("herelink_ip"),
                        "pass_fail_status": metadata.get("pass_fail_status") or metadata.get("result"),
                        "metadata_path": str(metadata_path),
                        "session_dir": str(metadata_path.parent),
                    }
                )

        return sessions

    def generate(
        self,
        session_id: str,
        trainee_name: str | None = None,
        instructor_name: str | None = None,
        instructor_remarks: str | None = None,
        result: str | None = None,
        notes: str | None = None,
    ) -> dict[str, Any]:
        if not self.generator.exists():
            raise FileNotFoundError(f"Report generator not found: {self.generator}")

        command = [sys.executable, str(self.generator), "--session", session_id]
        if trainee_name:
            command.extend(["--trainee-name", trainee_name])
        if instructor_name:
            command.extend(["--instructor-name", instructor_name])
        if instructor_remarks or notes:
            command.extend(["--instructor-remarks", instructor_remarks or notes or ""])
        if result:
            command.extend(["--result", result])

        completed = subprocess.run(command, cwd=self.repo_root, text=True, capture_output=True, timeout=20)
        if completed.returncode != 0:
            raise RuntimeError(completed.stderr or completed.stdout or "Report generation failed.")

        report_path = completed.stdout.strip().replace("Generated report: ", "")
        return {
            "generated_at": datetime.now().isoformat(timespec="seconds"),
            "session_id": session_id,
            "path": report_path,
            "stdout": completed.stdout,
        }
