# Mac To Ubuntu Workflow

This repository is designed for macOS development and Ubuntu 22.04 deployment.

## macOS Development

Use macOS for documentation, mission authoring, frontend/backend development, Blender mesh generation, and wrapper-script editing.

```bash
cp .env.example .env
./scripts/mac/setup_mac.sh
./scripts/mac/verify_mac.sh
make backend
make frontend
```

ArduPilot is not installed automatically. If SITL is needed on macOS, clone upstream ArduPilot into `~/uav-sim-workspace/ardupilot` or set `ARDUPILOT_DIR`.

## Ubuntu Deployment

Use Ubuntu 22.04 for Gazebo Harmonic, `ardupilot_gazebo`, ArduPilot SITL, QGroundControl/Herelink integration, and full simulator runs.

```bash
./scripts/ubuntu/setup_ubuntu_22_04.sh
./scripts/ubuntu/build_ardupilot_gazebo.sh
./scripts/ubuntu/verify_ubuntu.sh
make ubuntu-start
```

## Source Boundary

Keep upstream ArduPilot and upstream `ardupilot_gazebo` outside this repository. This project should only orchestrate those upstream projects through paths, scripts, configuration, models, worlds, missions, backend APIs, and frontend UI.

