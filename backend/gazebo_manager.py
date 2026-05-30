from __future__ import annotations

from pathlib import Path
from typing import Any

from .config_loader import ConfigLoader


class GazeboManager:
    def __init__(self, config_loader: ConfigLoader, repo_root: Path | None = None) -> None:
        self.config_loader = config_loader
        self.repo_root = repo_root or Path(__file__).resolve().parents[1]

    def list_worlds(self) -> list[dict[str, Any]]:
        return self.config_loader.load_collection("worlds")

    def validate_world(self, world_id: str) -> None:
        known = {world.get("id") for world in self.list_worlds()}
        valid_script_worlds = {
            "training_field",
            "runway_test",
            "obstacle_course",
            "urban_survey_area",
            "gps_challenge_area",
            "iris_runway",
        }
        if world_id not in known and world_id not in valid_script_worlds:
            raise ValueError(f"Unknown world '{world_id}'.")

