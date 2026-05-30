# Frontend

React frontend for simulator control, mission selection, log review, report generation, and training scenario operations.

## Responsibilities

- Select custom worlds, vehicle models, missions, and training scenarios.
- Start and stop simulation runs through the backend.
- Display simulator state, configured GCS targets, selected training context, logs, and report outputs.
- Provide operator-friendly status and logs.

## Known Limitations

- Live telemetry visualization is not implemented yet.
- Mission progress should be monitored in QGroundControl until telemetry streaming is added.

## Development

```bash
pnpm install
pnpm dev
```

The frontend expects the backend at `http://127.0.0.1:8000` by default. Override with:

```bash
VITE_API_BASE_URL=http://127.0.0.1:8000 pnpm dev
```
