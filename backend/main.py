from __future__ import annotations

from typing import Any, Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .config_loader import ConfigLoader
from .gazebo_manager import GazeboManager
from .log_service import LogService
from .mavlink_manager import MavlinkManager
from .mission_service import MissionService
from .report_service import ReportService
from .scenario_service import ScenarioService
from .simulator_manager import SimulatorManager


class SimStartRequest(BaseModel):
    vehicle: Literal["custom_quad", "gazebo_iris"]
    world: Literal["training_field", "runway_test", "obstacle_course", "urban_survey_area", "gps_challenge_area", "iris_runway"]
    qgc_ip: str | None = None
    qgc_port: int = Field(default=14550, ge=1, le=65535)
    herelink_ip: str | None = None
    herelink_port: int = Field(default=14550, ge=1, le=65535)
    wipe: bool = False
    no_gazebo: bool = False
    no_map: bool = False
    mission: str | None = None
    scenario: str | None = None


class GcsConnectRequest(BaseModel):
    ip: str
    port: int = Field(default=14550, ge=1, le=65535)


class MissionUploadRequest(BaseModel):
    mission: str
    connect: str = "udp:127.0.0.1:14550"
    timeout: float = Field(default=30.0, gt=0)
    arm_and_start: bool = False


class ScenarioApplyRequest(BaseModel):
    scenario_id: str
    connect: str = "udp:127.0.0.1:14550"
    timeout: float = Field(default=30.0, gt=0)


class ReportGenerateRequest(BaseModel):
    session_id: str
    trainee_name: str | None = None
    instructor_name: str | None = None
    instructor_remarks: str | None = None
    result: Literal["pass", "fail", "TBD"] | None = None
    notes: str | None = None


app = FastAPI(
    title="Ghazebo Multicopter Simulator API",
    version="0.2.0",
    description="Backend API for simulator configuration, orchestration, missions, scenarios, logs, and reports.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

config_loader = ConfigLoader()
gazebo_manager = GazeboManager(config_loader)
simulator_manager = SimulatorManager()
mavlink_manager = MavlinkManager()
mission_service = MissionService()
scenario_service = ScenarioService(config_loader)
log_service = LogService()
report_service = ReportService()


def service_error(exc: Exception) -> HTTPException:
    if isinstance(exc, (FileNotFoundError, ValueError, RuntimeError)):
        return HTTPException(status_code=400, detail=str(exc))
    return HTTPException(status_code=500, detail=f"Unexpected backend error: {exc}")


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok", "service": "simulator-backend", "simulator": simulator_manager.status()}


@app.get("/vehicles")
def vehicles() -> list[dict[str, Any]]:
    return config_loader.load_collection("vehicles")


@app.get("/worlds")
def worlds() -> list[dict[str, Any]]:
    return gazebo_manager.list_worlds()


@app.get("/scenarios")
def scenarios() -> list[dict[str, Any]]:
    return scenario_service.list_scenarios()


@app.post("/sim/start")
def sim_start(request: SimStartRequest) -> dict[str, Any]:
    try:
        gazebo_manager.validate_world(request.world)
        return simulator_manager.start(**request.model_dump())
    except Exception as exc:
        raise service_error(exc) from exc


@app.post("/sim/stop")
def sim_stop() -> dict[str, Any]:
    try:
        return simulator_manager.stop()
    except Exception as exc:
        raise service_error(exc) from exc


@app.post("/gcs/qgc/connect")
def qgc_connect(request: GcsConnectRequest) -> dict[str, str | int]:
    return mavlink_manager.connect_qgc(request.ip, request.port)


@app.post("/gcs/herelink/connect")
def herelink_connect(request: GcsConnectRequest) -> dict[str, str | int]:
    return mavlink_manager.connect_herelink(request.ip, request.port)


@app.post("/mission/upload")
def mission_upload(request: MissionUploadRequest) -> dict[str, object]:
    try:
        result = mission_service.upload(request.mission, request.connect, request.timeout, request.arm_and_start)
        if not result["ok"]:
            raise RuntimeError(result.get("stderr") or result.get("stdout") or "Mission upload failed.")
        return result
    except Exception as exc:
        raise service_error(exc) from exc


@app.post("/scenario/apply")
def scenario_apply(request: ScenarioApplyRequest) -> dict[str, object]:
    try:
        result = scenario_service.apply(request.scenario_id, request.connect, request.timeout)
        if not result["ok"]:
            raise RuntimeError(result.get("stderr") or result.get("stdout") or "Scenario apply failed.")
        return result
    except Exception as exc:
        raise service_error(exc) from exc


@app.get("/logs/sessions")
def logs_sessions() -> list[dict[str, Any]]:
    return log_service.list_sessions()


@app.get("/reports/sessions")
def reports_sessions() -> list[dict[str, Any]]:
    return report_service.sessions()


@app.post("/reports/generate")
def reports_generate(request: ReportGenerateRequest) -> dict[str, Any]:
    try:
        return report_service.generate(
            session_id=request.session_id,
            trainee_name=request.trainee_name,
            instructor_name=request.instructor_name,
            instructor_remarks=request.instructor_remarks,
            result=request.result,
            notes=request.notes,
        )
    except Exception as exc:
        raise service_error(exc) from exc
