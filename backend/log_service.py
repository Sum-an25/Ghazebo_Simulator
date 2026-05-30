from __future__ import annotations

from pathlib import Path
from typing import Any


class LogService:
    def __init__(self, repo_root: Path | None = None) -> None:
        self.repo_root = repo_root or Path(__file__).resolve().parents[1]
        self.logs_root = self.repo_root / "logs"

    def list_sessions(self) -> list[dict[str, Any]]:
        if not self.logs_root.exists():
            return []

        sessions: list[dict[str, Any]] = []
        for path in sorted(self.logs_root.glob("session_*")) + sorted((self.logs_root / "backend_sessions").glob("session_*")):
            if not path.is_dir():
                continue
            files = []
            for file_path in sorted(path.glob("*")):
                if file_path.is_file():
                    files.append({"name": file_path.name, "path": str(file_path), "size_bytes": file_path.stat().st_size})
            sessions.append({"id": path.name, "path": str(path), "files": files})
        return sessions

