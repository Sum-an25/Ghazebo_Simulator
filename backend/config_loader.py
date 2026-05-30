from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml


class ConfigLoader:
    """Loads YAML configuration files from the repository config directory."""

    def __init__(self, config_dir: Path | None = None) -> None:
        self.repo_root = Path(__file__).resolve().parents[1]
        env_config_dir = os.getenv("SIM_CONFIG_DIR")
        self.config_dir = config_dir or (Path(env_config_dir) if env_config_dir else self.repo_root / "config")

    def load_all(self) -> dict[str, Any]:
        if not self.config_dir.exists():
            raise FileNotFoundError(f"Config directory not found: {self.config_dir}")

        documents: dict[str, Any] = {}
        for path in sorted([*self.config_dir.glob("*.yaml"), *self.config_dir.glob("*.yml")]):
            with path.open("r", encoding="utf-8") as file:
                documents[path.stem] = yaml.safe_load(file) or {}
        return documents

    def load_collection(self, name: str) -> list[dict[str, Any]]:
        document = self.load_all().get(name, {})

        if isinstance(document, list):
            return [item for item in document if isinstance(item, dict)]

        if isinstance(document, dict):
            collection = document.get(name, [])
            if isinstance(collection, list):
                return [item for item in collection if isinstance(item, dict)]

        return []

    def find_by_id(self, collection: str, item_id: str) -> dict[str, Any] | None:
        for item in self.load_collection(collection):
            if item.get("id") == item_id:
                return item
        return None

