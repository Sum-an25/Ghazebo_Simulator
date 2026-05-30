from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GcsTarget:
    ip: str
    port: int


class MavlinkManager:
    """Tracks desired GCS forwarding targets for future orchestration."""

    def __init__(self) -> None:
        self.qgc: GcsTarget | None = None
        self.herelink: GcsTarget | None = None

    def connect_qgc(self, ip: str, port: int) -> dict[str, str | int]:
        self.qgc = GcsTarget(ip=ip, port=port)
        return {"target": "qgc", "ip": ip, "port": port, "status": "configured_for_next_launch"}

    def connect_herelink(self, ip: str, port: int) -> dict[str, str | int]:
        self.herelink = GcsTarget(ip=ip, port=port)
        return {"target": "herelink", "ip": ip, "port": port, "status": "configured_for_next_launch"}
