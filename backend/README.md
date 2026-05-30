# Backend

FastAPI backend for simulator orchestration, scenario control, mission upload, GCS target configuration, logs, and draft report generation.

## Responsibilities

- Start, stop, and monitor simulator processes.
- Expose scenario and mission control endpoints.
- Read YAML config from `config/`.
- Prevent duplicate simulator sessions.
- Call wrapper scripts without modifying upstream ArduPilot or `ardupilot_gazebo`.
- List simulator log sessions and generate draft reports.

## Known Limitations

- Add telemetry adapter abstraction.
- Add automated tests.
- Add WebSocket status streaming.

## Development

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

## API

- `GET /health`
- `GET /vehicles`
- `GET /worlds`
- `GET /scenarios`
- `POST /sim/start`
- `POST /sim/stop`
- `POST /gcs/qgc/connect`
- `POST /gcs/herelink/connect`
- `POST /mission/upload`
- `POST /scenario/apply`
- `GET /logs/sessions`
- `GET /reports/sessions`
- `POST /reports/generate`
