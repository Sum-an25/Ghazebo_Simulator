# macOS Development

This guide describes the intended macOS development workflow for the simulator wrapper repository.

## Scope

macOS is used for local development, documentation, backend/frontend work, mission authoring, and simulator workflow validation where supported. Ubuntu 22.04 remains the deployment target.

## Prerequisites

- macOS with Homebrew.
- Git.
- Python 3.
- Node.js.
- Gazebo Harmonic tooling where available.
- QGroundControl.
- Local upstream ArduPilot checkout.
- Local upstream `ardupilot_gazebo` checkout or build output.

## Setup

```bash
cp .env.example .env
./scripts/mac/setup_mac.sh
```

Update `.env` with local absolute paths to ArduPilot and `ardupilot_gazebo`.

The macOS setup script checks for:

- Homebrew.
- Python 3.
- Node.js.
- pnpm.
- Git.
- cmake.
- ninja.

It does not install or modify ArduPilot automatically. Clone upstream ArduPilot outside this wrapper repository:

```bash
mkdir -p ~/uav-sim-workspace
cd ~/uav-sim-workspace
git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git
cd ardupilot
git submodule update --init --recursive
```

If you use a non-default location, set `ARDUPILOT_DIR`:

```bash
export ARDUPILOT_DIR=/absolute/path/to/ardupilot
```

## Verify

Run:

```bash
./scripts/mac/verify_mac.sh
```

This verifies `git`, `python3`, `node`, `npm`, `pnpm`, `cmake`, `ninja`, the `ARDUPILOT_DIR` path, and `Tools/autotest/sim_vehicle.py`. It also reports Blender as optional for local GLB mesh generation.

By default, `ARDUPILOT_DIR` is:

```text
~/uav-sim-workspace/ardupilot
```

## Start ArduPilot SITL

Start ArduCopter quad SITL:

```bash
./scripts/mac/start_sitl_mac.sh
```

The script uses `ARDUPILOT_DIR` when set, otherwise it defaults to `~/uav-sim-workspace/ardupilot`.

## Development Rules

- Do not modify upstream ArduPilot source from this repository.
- Do not modify upstream `ardupilot_gazebo` source from this repository.
- Keep custom models under `models/`.
- Keep custom worlds under `worlds/`.
- Keep missions under `missions/`.
- Keep ArduPilot parameter overlays under `params/`.

## Known Limitations

- Document tested Homebrew packages.
- Add Gazebo Harmonic launch workflow.
- Add backend and frontend local development commands.
- Add troubleshooting for Apple Silicon and Intel Macs.
