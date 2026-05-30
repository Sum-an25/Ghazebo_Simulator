from __future__ import annotations

import subprocess
import sys
from pathlib import Path


class MissionService:
    def __init__(self, repo_root: Path | None = None) -> None:
        self.repo_root = repo_root or Path(__file__).resolve().parents[1]
        self.upload_script = self.repo_root / "scripts" / "ubuntu" / "upload_mission.py"

    def upload(self, mission: str, connect: str, timeout: float, arm_and_start: bool) -> dict[str, object]:
        mission_path = Path(mission)
        if not mission_path.is_absolute():
            mission_path = self.repo_root / mission_path
        if not mission_path.exists():
            raise FileNotFoundError(f"Mission file not found: {mission_path}")
        if not self.upload_script.exists():
            raise FileNotFoundError(f"Mission upload script not found: {self.upload_script}")

        command = [
            sys.executable,
            str(self.upload_script),
            "--mission",
            str(mission_path),
            "--connect",
            connect,
            "--timeout",
            str(timeout),
        ]
        if arm_and_start:
            command.append("--arm-and-start")

        result = subprocess.run(command, cwd=self.repo_root, text=True, capture_output=True, timeout=timeout + 15)
        return {
            "ok": result.returncode == 0,
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "command": command,
        }
