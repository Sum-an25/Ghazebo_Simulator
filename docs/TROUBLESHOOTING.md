# Troubleshooting

## Backend Will Not Start

- Install dependencies: `pip install -r backend/requirements.txt`.
- Run from the repository root: `uvicorn backend.main:app --reload`.
- Check that YAML files in `config/` parse correctly.

## Frontend Cannot Reach Backend

- Confirm backend is running at `http://127.0.0.1:8000`.
- Set `VITE_API_BASE_URL` if using another backend host.
- Check browser console errors.

## Gazebo Does Not Start

- Run `make ubuntu-verify`.
- Confirm `gz` is installed.
- Confirm `GZ_SIM_RESOURCE_PATH` includes this repository's `models/` and `worlds/`.
- Confirm `GZ_SIM_SYSTEM_PLUGIN_PATH` includes the `ardupilot_gazebo` build folder.

## custom_quad Is Invisible

- Generate GLB meshes with Blender.
- Confirm `models/custom_quad/meshes/*.glb` exists.
- Check `model://custom_quad` resolves through `GZ_SIM_RESOURCE_PATH`.

## SITL Does Not Connect To Gazebo

- Build `ardupilot_gazebo`: `make ubuntu-build-gazebo`.
- Confirm `ArduPilotPlugin` is discoverable.
- Confirm SITL is launched with `--model JSON`.
- Inspect `logs/session_*/sitl.log` and `gazebo.log`.

## No QGroundControl Heartbeat

- Check QGC IP and UDP port.
- Allow UDP traffic through firewall.
- Ensure QGC is not connected to another vehicle.
- Keep simulator host and GCS on reachable networks.

## Herelink Does Not Connect

- Confirm PC and Herelink are on the same Wi-Fi.
- Confirm Herelink IP address.
- Confirm UDP port, usually `14550`.
- Open QGC/Solex on Herelink and wait for heartbeat.

## Mission Upload Fails

- Install `pymavlink`.
- Confirm SITL is running and reachable on the selected UDP endpoint.
- Confirm mission file starts with `QGC WPL 110`.

## Scenario Apply Fails

- Install `pymavlink` and `PyYAML`.
- Confirm the scenario id exists in `config/scenarios.yaml`.
- Some parameters may depend on the ArduPilot build; inspect the script output.

## Real-Time Factor Too Low

- Use lightweight worlds.
- Avoid mesh collisions.
- Close extra Gazebo clients.
- Reduce sensor update rates.
- Use simpler visual meshes.

