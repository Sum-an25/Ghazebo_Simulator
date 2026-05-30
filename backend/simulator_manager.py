from __future__ import annotations

import os
import signal
import subprocess
import threading
import json
from datetime import datetime
from pathlib import Path
from typing import Any


class SimulatorManager:
    """Owns the lifecycle of the full simulator launcher process."""

    def __init__(self, repo_root: Path | None = None) -> None:
        self.repo_root = repo_root or Path(__file__).resolve().parents[1]
        self.script_path = self.repo_root / "scripts" / "ubuntu" / "start_full_sim.sh"
        self.logs_root = self.repo_root / "logs" / "backend_sessions"
        self._lock = threading.Lock()
        self._process: subprocess.Popen[str] | None = None
        self._session_dir: Path | None = None
        self._command: list[str] | None = None

    def status(self) -> dict[str, Any]:
        with self._lock:
            running = self._process is not None and self._process.poll() is None
            return {
                "running": running,
                "pid": self._process.pid if running and self._process else None,
                "session_dir": str(self._session_dir) if self._session_dir else None,
                "command": self._command or [],
            }

    def start(
        self,
        *,
        vehicle: str,
        world: str,
        qgc_ip: str | None = None,
        qgc_port: int = 14550,
        herelink_ip: str | None = None,
        herelink_port: int = 14550,
        wipe: bool = False,
        no_gazebo: bool = False,
        no_map: bool = False,
        mission: str | None = None,
        scenario: str | None = None,
    ) -> dict[str, Any]:
        with self._lock:
            if self._process is not None and self._process.poll() is None:
                raise RuntimeError("Simulator is already running. Stop it before starting another session.")

            if not self.script_path.exists():
                raise FileNotFoundError(f"Full simulator launcher not found: {self.script_path}")

            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            session_dir = self.logs_root / f"session_{session_id}"
            session_dir.mkdir(parents=True, exist_ok=True)
            backend_log = session_dir / "backend_launcher.log"
            metadata_path = session_dir / "session_metadata.json"

            command = [
                str(self.script_path),
                "--vehicle",
                vehicle,
                "--world",
                world,
                "--qgc-port",
                str(qgc_port),
                "--herelink-port",
                str(herelink_port),
            ]

            if qgc_ip:
                command.extend(["--qgc-ip", qgc_ip])
            if herelink_ip:
                command.extend(["--herelink-ip", herelink_ip])
            if wipe:
                command.append("--wipe")
            if no_gazebo:
                command.append("--no-gazebo")
            if no_map:
                command.append("--no-map")
            if mission:
                command.extend(["--mission", mission])
            if scenario:
                command.extend(["--scenario", scenario])

            metadata = {
                "session_id": session_dir.name,
                "date_time": datetime.now().isoformat(timespec="seconds"),
                "selected_vehicle": vehicle,
                "vehicle": vehicle,
                "selected_world": world,
                "world": world,
                "selected_mission": mission or "TBD",
                "mission": mission or "TBD",
                "selected_scenario": scenario or "TBD",
                "scenario": scenario or "TBD",
                "qgc_ip": qgc_ip or "not configured",
                "herelink_ip": herelink_ip or "not configured",
                "sitl_terminal_log": str(session_dir / "sitl.log"),
                "gazebo_terminal_log": str(session_dir / "gazebo.log"),
                "instructor_remarks": "TBD",
                "pass_fail_status": "TBD",
                "result": "TBD",
                "flight_objective": "TBD",
                "trainee_actions": "TBD",
                "observed_issues": "TBD",
                "failsafe_events": "Placeholder: no automated failsafe extraction yet.",
                "landing_accuracy": "Placeholder: no automated landing accuracy scoring yet.",
            }
            metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

            log_file = backend_log.open("a", encoding="utf-8")
            try:
                self._process = subprocess.Popen(
                    command,
                    cwd=self.repo_root,
                    stdout=log_file,
                    stderr=subprocess.STDOUT,
                    text=True,
                    start_new_session=os.name == "posix",
                )
            except Exception:
                log_file.close()
                raise

            self._session_dir = session_dir
            self._command = command

            return {
                "started": True,
                "pid": self._process.pid,
                "session_dir": str(session_dir),
                "log_file": str(backend_log),
                "metadata_file": str(metadata_path),
                "command": command,
            }

    def stop(self) -> dict[str, Any]:
        with self._lock:
            if self._process is None or self._process.poll() is not None:
                self._process = None
                return {"stopped": False, "message": "Simulator is not running."}

            pid = self._process.pid
            if os.name == "posix":
                os.killpg(os.getpgid(pid), signal.SIGTERM)
            else:
                self._process.terminate()

            try:
                self._process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                if os.name == "posix":
                    os.killpg(os.getpgid(pid), signal.SIGKILL)
                else:
                    self._process.kill()
                self._process.wait(timeout=5)

            self._process = None
            return {"stopped": True, "pid": pid, "session_dir": str(self._session_dir) if self._session_dir else None}
