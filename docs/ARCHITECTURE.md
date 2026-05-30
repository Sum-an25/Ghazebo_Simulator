# Architecture

This repository is a wrapper and orchestration project for multicopter simulation. It does not vendor or patch upstream ArduPilot or upstream `ardupilot_gazebo`.

## Boundaries

- Upstream ArduPilot lives outside this repository, by default at `~/uav-sim-workspace/ardupilot`.
- Upstream `ardupilot_gazebo` lives outside this repository, by default at `~/uav-sim-workspace/ardupilot_gazebo`.
- This repository owns launch scripts, configuration, custom Gazebo models, custom worlds, missions, parameter overlays, backend code, frontend code, and documentation.

## Runtime Components

- ArduPilot SITL runs the vehicle firmware simulation.
- Gazebo Harmonic provides the physics world and vehicle model simulation.
- `ardupilot_gazebo` bridges Gazebo and ArduPilot SITL.
- QGroundControl connects over MAVLink UDP for operator control.
- Herelink GCS connects over Wi-Fi MAVLink UDP when configured.
- FastAPI exposes configuration and future orchestration APIs.
- React provides the operator dashboard.

## Ubuntu SITL Launchers

The Ubuntu launcher scripts start ArduCopter SITL directly from the upstream ArduPilot checkout:

```bash
./scripts/ubuntu/start_sitl_quad.sh
./scripts/ubuntu/start_sitl_hexa.sh
./scripts/ubuntu/start_sitl_octa.sh
./scripts/ubuntu/start_sitl_y6.sh
```

Each launcher:

- Uses `ARDUPILOT_DIR` when set.
- Defaults to `~/uav-sim-workspace/ardupilot`.
- Verifies `Tools/autotest/sim_vehicle.py` before launching.
- Starts `ArduCopter` with `--console` and `--map`.
- Accepts optional `--wipe` to reset SITL state.

Example:

```bash
ARDUPILOT_DIR=~/uav-sim-workspace/ardupilot ./scripts/ubuntu/start_sitl_quad.sh --wipe
```

## Gazebo Launchers

Gazebo Harmonic is launched separately from SITL during the initial integration phase:

```bash
./scripts/ubuntu/start_gazebo_world.sh --world training_field
```

The world launcher validates the requested world name, resolves SDF files from this repository first, then from upstream `ardupilot_gazebo/worlds`, and exports:

- `GZ_SIM_SYSTEM_PLUGIN_PATH`
- `GZ_SIM_RESOURCE_PATH`

The resource path includes:

- This repository's `models/`
- This repository's `worlds/`
- Upstream `ardupilot_gazebo/models/`
- Upstream `ardupilot_gazebo/worlds/`

ArduPilot SITL can be launched for the first Gazebo JSON bridge test with:

```bash
./scripts/ubuntu/start_sitl_gazebo.sh --model gazebo-iris
```

The `custom_quad` model is intentionally not wired yet. It should be enabled after the custom SDF, motor mapping, sensor definitions, and `ardupilot_gazebo` plugin channels are validated.

## Planned Orchestration

The current scripts launch individual pieces. Future orchestration should coordinate:

- Selected vehicle frame.
- Selected Gazebo world.
- Selected model and parameter file.
- MAVLink routing to QGroundControl, Herelink, and backend telemetry.
- Backend process supervision.
- Frontend status and controls.
