from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

from .config_loader import ConfigLoader


class ScenarioService:
    def __init__(self, config_loader: ConfigLoader, repo_root: Path | None = None) -> None:
        self.config_loader = config_loader
        self.repo_root = repo_root or Path(__file__).resolve().parents[1]
        self.apply_script = self.repo_root / "scripts" / "ubuntu" / "apply_scenario.py"

    def list_scenarios(self) -> list[dict[str, Any]]:
        return self.config_loader.load_collection("scenarios")

    def get_scenario(self, scenario_id: str) -> dict[str, Any] | None:
        return self.config_loader.find_by_id("scenarios", scenario_id)

    def apply(self, scenario_id: str, connect: str, timeout: float) -> dict[str, object]:
        if self.get_scenario(scenario_id) is None:
            raise ValueError(f"Unknown scenario '{scenario_id}'.")
        if not self.apply_script.exists():
            raise FileNotFoundError(f"Scenario apply script not found: {self.apply_script}")

        command = [
            sys.executable,
            str(self.apply_script),
            "--scenario",
            scenario_id,
            "--connect",
            connect,
            "--timeout",
            str(timeout),
        ]
        result = subprocess.run(command, cwd=self.repo_root, text=True, capture_output=True, timeout=timeout + 15)
        return {
            "ok": result.returncode == 0,
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "command": command,
        }
