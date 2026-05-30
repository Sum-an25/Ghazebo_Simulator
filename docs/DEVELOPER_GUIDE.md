# Developer Guide

## Folder Structure

- `backend/`: FastAPI backend and orchestration services.
- `frontend/`: React, Vite, and Tailwind operator UI.
- `scripts/mac/`: macOS development helpers.
- `scripts/ubuntu/`: Ubuntu deployment and simulator launch scripts.
- `config/`: YAML catalogs for vehicles, worlds, and scenarios.
- `models/`: Gazebo models owned by this wrapper repository.
- `worlds/`: Gazebo Harmonic SDF worlds.
- `missions/`: QGC/MAVProxy-compatible mission files.
- `templates/`: Markdown report templates.
- `logs/`: Runtime logs and generated reports.

## How Scripts Work

Scripts in `scripts/ubuntu/` launch upstream tools without modifying upstream source. `start_full_sim.sh` exports Gazebo plugin/resource paths, starts Gazebo, starts ArduPilot SITL, forwards MAVLink to QGC and Herelink, and writes session logs.

## How Backend Starts Simulator

`backend/simulator_manager.py` calls `scripts/ubuntu/start_full_sim.sh` as a child process. It tracks one active process and rejects duplicate starts with a clear error.

## How Frontend Calls Backend

`frontend/src/api/client.js` wraps FastAPI endpoints. The UI calls `/sim/start`, `/sim/stop`, GCS endpoints, mission upload, scenario apply, logs, and reports.

## Add A New World

1. Create `worlds/<world_id>.sdf`.
2. Keep physics, scene, sun/light, ground plane, and resource usage lightweight.
3. Add the world to `config/worlds.yaml`.
4. Add the world id to `scripts/ubuntu/start_gazebo_world.sh` and `scripts/ubuntu/start_full_sim.sh`.
5. Add documentation in `docs/TRAINING_SCENARIOS.md` if it is a training world.

## Add A New Vehicle Model

1. Create `models/<vehicle_id>/model.config`.
2. Create `models/<vehicle_id>/model.sdf`.
3. Put visual meshes under `models/<vehicle_id>/meshes/`.
4. Use simple collision geometry in SDF.
5. Add the vehicle to `config/vehicles.yaml`.
6. Update launch scripts if the ArduPilot SITL frame differs from existing mappings.

## Add A New Scenario

1. Add a new scenario entry to `config/scenarios.yaml`.
2. Include objective, setup, simulator parameters, MAVLink/MAVProxy commands, instructor notes, expected trainee action, pass/fail criteria, and reset steps.
3. Test with:

```bash
python3 scripts/ubuntu/apply_scenario.py --scenario <scenario_id>
```

4. Confirm the frontend Scenario Training page displays the notes and criteria.

