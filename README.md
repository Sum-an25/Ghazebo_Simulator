# Ghazebo Multicopter Simulator

Professional wrapper and orchestration repository for a multicopter simulator built around ArduPilot SITL, Gazebo Harmonic, `ardupilot_gazebo`, QGroundControl, Herelink MAVLink over Wi-Fi, a custom Gazebo multicopter model, custom worlds, auto mission simulation, a FastAPI backend, and a React frontend.

This repository intentionally does not vendor or modify upstream simulator projects. It provides configuration, scripts, documentation, custom models, worlds, missions, and application scaffolding around upstream tools.

## Goals

- Keep ArduPilot and `ardupilot_gazebo` as upstream dependencies.
- Provide separate workflows for macOS development and Ubuntu 22.04 deployment.
- Support Gazebo Harmonic with custom multicopter assets and worlds.
- Support MAVLink UDP connectivity for QGroundControl and Herelink GCS.
- Provide a future FastAPI backend and React frontend for scenario control, mission simulation, and telemetry visualization.

## Repository Layout

```text
docs/                  Project documentation and operator guides
scripts/mac/           macOS development scripts
scripts/ubuntu/        Ubuntu 22.04 deployment scripts
scripts/common/        Shared helper scripts
backend/               FastAPI backend skeleton
frontend/              React frontend skeleton
config/                Simulator and service configuration
models/custom_quad/    Custom Gazebo multicopter model
worlds/                Custom Gazebo worlds
missions/              Auto mission files
params/                ArduPilot parameter files
logs/                  Local runtime logs, ignored by git except placeholder
```

## Quick Start

```bash
cp .env.example .env
make help
```

Backend:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
make backend
```

Frontend:

```bash
cd frontend
npm install
cd ..
make frontend
```

macOS development:

```bash
make mac-verify
```

Ubuntu deployment:

```bash
make ubuntu-verify
make ubuntu-build-gazebo
```

Ubuntu SITL launchers:

```bash
./scripts/ubuntu/start_sitl_quad.sh
./scripts/ubuntu/start_sitl_hexa.sh
./scripts/ubuntu/start_sitl_octa.sh
./scripts/ubuntu/start_sitl_y6.sh
```

Each launcher uses `ARDUPILOT_DIR` if set, defaults to `~/uav-sim-workspace/ardupilot`, and accepts optional `--wipe`.

Full simulator launcher examples:

Local QGroundControl only:

```bash
./scripts/ubuntu/start_full_sim.sh --vehicle gazebo_iris --world iris_runway --qgc-ip 127.0.0.1
```

Herelink only:

```bash
./scripts/ubuntu/start_full_sim.sh --vehicle gazebo_iris --world iris_runway --herelink-ip <HERELINK_IP>
```

QGroundControl and Herelink together:

```bash
./scripts/ubuntu/start_full_sim.sh --vehicle gazebo_iris --world iris_runway --qgc-ip 127.0.0.1 --herelink-ip <HERELINK_IP>
```

Gazebo custom world:

```bash
./scripts/ubuntu/start_full_sim.sh --vehicle custom_quad --world training_field --qgc-ip 127.0.0.1 --wipe
```

Iris test world:

```bash
./scripts/ubuntu/start_full_sim.sh --vehicle gazebo_iris --world iris_runway --qgc-ip 127.0.0.1 --wipe
```

Makefile shortcut:

```bash
make ubuntu-start
make ubuntu-start SIM_VEHICLE=custom_quad SIM_WORLD=training_field QGC_IP=127.0.0.1
make ubuntu-start SIM_VEHICLE=gazebo_iris SIM_WORLD=iris_runway HERELINK_IP=<HERELINK_IP>
```

## Upstream Boundaries

Do not edit upstream ArduPilot or upstream `ardupilot_gazebo` source inside this repository. If a change is needed upstream, submit it to the relevant upstream project. This repository should remain a wrapper that references upstream checkouts, packages, or system installations.

## Current Status

The repository now includes wrapper scripts, Gazebo worlds and model scaffolding, a FastAPI backend, React dashboard, mission upload tooling, scenario definitions, logs, and trainee report generation. Telemetry streaming and automated scoring remain planned work.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [User guide](docs/USER_GUIDE.md)
- [Developer guide](docs/DEVELOPER_GUIDE.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Mac to Ubuntu workflow](docs/MAC_TO_UBUNTU_WORKFLOW.md)
- [macOS development](docs/MAC_DEVELOPMENT.md)
- [Ubuntu deployment](docs/UBUNTU_DEPLOYMENT.md)
- [GCS connection](docs/GCS_CONNECTION.md)
- [Herelink connection](docs/HERELINK_CONNECTION.md)
- [Gazebo model guide](docs/GAZEBO_MODEL_GUIDE.md)
- [Training scenarios](docs/TRAINING_SCENARIOS.md)
- [Logs and reports](docs/LOGS_AND_REPORTS.md)
