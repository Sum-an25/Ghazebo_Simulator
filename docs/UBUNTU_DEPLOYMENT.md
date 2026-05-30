# Ubuntu 22.04 Deployment

This guide describes the intended deployment workflow for Ubuntu 22.04.

## Target Environment

- Ubuntu 22.04 LTS.
- Gazebo Harmonic.
- ArduPilot SITL.
- `ardupilot_gazebo` plugin.
- QGroundControl or remote GCS clients over MAVLink UDP.
- Optional Herelink GCS over Wi-Fi.
- FastAPI backend.
- React frontend.

## Setup

```bash
cp .env.example .env
./scripts/ubuntu/setup_ubuntu_22_04.sh
```

The setup script installs or checks the base Ubuntu packages required for development and deployment:

- `git`
- `python3`, `python3-pip`, `python3-venv`
- `cmake`, `g++`, `make`, `ninja-build`
- `nodejs`, `npm`, `pnpm`
- `libgz-sim8-dev`
- `rapidjson-dev`
- `libopencv-dev`
- GStreamer tools, plugins, and development headers

The frontend uses Vite and requires Node.js 18 or newer. If Ubuntu apt provides an older Node.js, install a current LTS Node.js release before running `make frontend`.

## Upstream Checkouts

This repository remains a wrapper project. Do not modify upstream ArduPilot or upstream `ardupilot_gazebo` source here.

Clone ArduPilot outside this repository:

```bash
mkdir -p ~/uav-sim-workspace
cd ~/uav-sim-workspace
git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git
cd ardupilot
git submodule update --init --recursive
```

Clone `ardupilot_gazebo` outside this repository:

```bash
mkdir -p ~/uav-sim-workspace
cd ~/uav-sim-workspace
git clone https://github.com/ArduPilot/ardupilot_gazebo.git
```

If you use non-default locations, set:

```bash
export ARDUPILOT_DIR=/absolute/path/to/ardupilot
export ARDUPILOT_GAZEBO_DIR=/absolute/path/to/ardupilot_gazebo
```

## Build ardupilot_gazebo

```bash
./scripts/ubuntu/build_ardupilot_gazebo.sh
```

The build script uses `ARDUPILOT_GAZEBO_DIR` or defaults to:

```text
~/uav-sim-workspace/ardupilot_gazebo
```

It exports:

```bash
GZ_VERSION=harmonic
```

Then it creates the upstream build directory, runs `cmake ..`, and runs `make`.

## Verify

```bash
./scripts/ubuntu/verify_ubuntu.sh
```

The verification script checks:

- `gz`
- `cmake`
- `python3`
- `node`
- `pnpm`
- ArduPilot `sim_vehicle.py`
- Built `ardupilot_gazebo` plugin
- Local `models/custom_quad/`
- Local `worlds/`

## Gazebo Launch

Start a supported Gazebo world:

```bash
./scripts/ubuntu/start_gazebo_world.sh --world training_field
```

Valid world names:

- `training_field`
- `runway_test`
- `obstacle_course`
- `urban_survey_area`
- `gps_challenge_area`
- `iris_runway`

The launcher exports:

- `GZ_SIM_SYSTEM_PLUGIN_PATH`
- `GZ_SIM_RESOURCE_PATH`

Those paths include this repository's `models/` and `worlds/`, plus upstream `ardupilot_gazebo` `models/` and `worlds/`.

Start ArduPilot SITL for the first Gazebo JSON integration test:

```bash
./scripts/ubuntu/start_sitl_gazebo.sh --model gazebo-iris
```

Add `--wipe` to reset SITL state:

```bash
./scripts/ubuntu/start_sitl_gazebo.sh --model gazebo-iris --wipe
```

`custom_quad` support is planned after the custom model SDF and plugin channel mapping are finalized.

## Runtime Plan

The deployment stack will eventually start:

- Gazebo Harmonic with the selected world.
- ArduPilot SITL using the selected vehicle frame and parameter file.
- MAVLink routing to QGroundControl, Herelink, and backend telemetry consumers.
- FastAPI backend.
- React frontend.

## Networking

Open UDP ports required for MAVLink traffic. The default local QGroundControl port is `14550`; Herelink and routed telemetry ports should be configured in `.env` and `config/simulator.yaml`.

## Known Limitations

- Add systemd service templates.
- Add firewall configuration examples.
- Add deployment health checks.
