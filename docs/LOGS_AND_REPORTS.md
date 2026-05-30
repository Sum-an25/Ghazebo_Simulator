# Logs And Reports

Every full simulator launch creates a session folder under `logs/`:

```text
logs/session_YYYYMMDD_HHMMSS/
```

Backend-launched sessions also create metadata under:

```text
logs/backend_sessions/session_YYYYMMDD_HHMMSS/
```

## Session Contents

Each session stores:

- Session id.
- Date/time.
- Selected vehicle.
- Selected world.
- Selected mission.
- Selected scenario.
- QGroundControl IP.
- Herelink IP.
- SITL terminal log path.
- Gazebo terminal log path.
- Instructor remarks placeholder.
- Pass/fail status placeholder.

The canonical metadata file is:

```text
session_metadata.json
```

## Generate A Report

From the command line:

```bash
python3 scripts/ubuntu/generate_report.py \
  --session session_YYYYMMDD_HHMMSS \
  --trainee-name "Trainee Name" \
  --instructor-name "Instructor Name" \
  --result pass
```

Reports are written to:

```text
reports/
```

## Backend APIs

- `GET /reports/sessions`: list sessions with report metadata.
- `POST /reports/generate`: generate a Markdown trainee report.

Example payload:

```json
{
  "session_id": "session_YYYYMMDD_HHMMSS",
  "trainee_name": "Trainee Name",
  "instructor_name": "Instructor Name",
  "instructor_remarks": "Good checklist discipline.",
  "result": "pass"
}
```

## Report Fields

The report template includes:

- Trainee name.
- Instructor name.
- Vehicle.
- World.
- Mission.
- Scenario.
- Flight objective.
- Trainee actions.
- Observed issues.
- Failsafe events placeholder.
- Landing accuracy placeholder.
- Instructor remarks.
- Result: pass/fail.
