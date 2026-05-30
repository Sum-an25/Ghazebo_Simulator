# Multicopter Simulator Professional Verification Report

Date: 2026-05-31

## 1. Overall Result

**PARTIAL PASS**

The repository is a credible wrapper/orchestration skeleton for a professional multicopter training simulator. The required structure exists, the main scripts are readable and safe, the backend imports and serves the expected API, the frontend builds and presents a real instructor-oriented dark UI, the SDF files are XML-valid, the training worlds are visually meaningful rather than empty ground planes, and the custom model now has fallback primitive visuals in addition to GLB mesh references.

This is not a full PASS yet because the final runtime target is Ubuntu 22.04 and the full Gazebo Harmonic + ArduPilot SITL + ardupilot_gazebo + QGroundControl + Herelink workflow still needs live validation on Ubuntu. The custom quad SITL frame and plugin motor mapping also remain experimental until tested against a running ArduPilot/Gazebo stack.

## 2. Executive Summary

The project is organized correctly as a wrapper repository and does not vendor or patch upstream ArduPilot or upstream ardupilot_gazebo. macOS is documented and scripted as a development workflow; Ubuntu 22.04 remains the deployment/runtime target.

The strongest areas are repository structure, documentation coverage, backend route coverage, frontend dashboard coverage, QGC/Herelink forwarding arguments, mission/scenario definitions, report generation, and lightweight Gazebo world content.

The main readiness risks are runtime integration risks: no local `gz` command, no local ArduPilot checkout, no local ardupilot_gazebo build, missing generated GLB meshes, and an unproven `custom_quad` SITL frame/plugin mapping. Those are appropriate to keep as manual Ubuntu tests rather than pretending they already work.

## 3. Summary Table

| Area | Status | Notes |
| --- | --- | --- |
| Repository structure | PASS | Required directories and root files exist. No nested duplicate project folder found. Runtime/build outputs are ignored. |
| Documentation | PASS | Required docs exist and now better match actual scripts and limitations. |
| macOS workflow | PASS | macOS setup/verify/start scripts exist, are executable, avoid forced ArduPilot install, and now check npm, ninja, Node version, and optional Blender. |
| Ubuntu workflow | PARTIAL PASS | Scripts are present and syntactically valid. Live Ubuntu package/Gazebo/SITL validation remains manual. |
| ArduPilot SITL | PARTIAL PASS | Basic quad/hexa/octa/y6 launchers are valid. Iris Gazebo fallback is scaffolded. `custom_quad` SITL frame is experimental. |
| QGroundControl | PASS | QGC IP/port support is present in scripts, backend, frontend, and docs. Default port is `14550`. |
| Herelink | PASS | Herelink IP/port support is present, optional, and can be combined with QGC. Defaults no longer assume a specific Herelink IP. |
| Gazebo integration | PARTIAL PASS | Gazebo world launcher exports project and ardupilot_gazebo paths. Worlds parse as XML. Live `gz sim` and `gz sdf -k` still need Ubuntu. |
| Custom 3D model | PARTIAL PASS | SDF is valid, has simple collisions, inertials, rotor layout, plugin block, materials, and fallback visuals. GLB meshes are still missing until Blender is run. |
| Blender generator | PASS | Script exists, compiles, exports expected GLBs, uses meter scale, and logs exports. Not executed because Blender is not installed locally. |
| Gazebo worlds | PASS | All requested worlds include light/sun, physics, scene, ground plane, `custom_quad`, and training objects. |
| Missions | PASS | Required mission files exist and pass basic QGC WPL 110 format checks. Upload script does not arm unless requested. |
| Scenarios | PASS | All 10 scenarios exist with required fields and valid mission references. |
| Backend | PASS | FastAPI imports, routes exist, config loading works, Uvicorn served health/world/GCS endpoints locally. |
| Frontend UI | PASS | React/Vite/Tailwind UI builds, has sidebar, dashboard cards, pages, forms, error states, and no fake telemetry. Browser smoke test passed at desktop/tablet widths. |
| Logs/reports | PASS | Session metadata/report paths are consistent with root `reports/`; Markdown report generation works. |
| Makefile | PASS | Required targets exist and call correct scripts. `clean` now removes generated reports as well as logs/frontend build output. |
| Git hygiene | PASS | `.gitignore` covers logs, reports, venvs, node_modules, build outputs, caches, DataFlash-style logs, and temp files. |

## 4. Critical Issues

No critical repository-blocking issues remain after the simple fixes applied during this review.

Do not mark the simulator as fully working until the Ubuntu end-to-end checklist has been completed with live Gazebo, SITL, QGC, and Herelink validation.

## 5. Major Issues

1. **Full Ubuntu runtime stack is untested**

   This review ran on macOS. `make ubuntu-verify` correctly fails here because `gz`, ArduPilot `sim_vehicle.py`, and the ardupilot_gazebo build plugin are not installed locally.

2. **`custom_quad` SITL integration is experimental**

   `scripts/ubuntu/start_full_sim.sh` maps `custom_quad` to `gazebo-custom_quad`. That frame/model strategy must be validated in the target ArduPilot checkout without modifying upstream ArduPilot. `scripts/ubuntu/start_sitl_gazebo.sh` correctly keeps the first Gazebo integration test on `gazebo-iris`.

3. **Generated GLB visual meshes are missing**

   The SDF references the required GLB files, but `models/custom_quad/meshes/` only contains the placeholder until Blender is run. Fallback primitive visuals were added so the model should remain visible, but the professional mesh review still requires:

   ```bash
   blender --background --python tools/blender/create_custom_quad_model.py
   ```

4. **Gazebo plugin dynamics are not flight-validated**

   The `ArduPilotPlugin` block follows the intended style, but motor order, rotor direction, multipliers, force/velocity behavior, lockstep timing, and IMU naming need to be compared against a known-working Iris test.

5. **Live simulator control through backend/frontend requires Ubuntu validation**

   The backend starts `scripts/ubuntu/start_full_sim.sh` safely and prevents duplicate sessions, but live start/stop, mission upload, scenario apply, logs, and report generation need to be tested against an actual running SITL.

## 6. Minor Issues

1. Local ignored artifacts exist from development checks: `backend/.venv/`, `frontend/node_modules/`, `frontend/dist/`, Python caches, and generated test reports. They are ignored and should not be committed.

2. Frontend loading states are basic. Buttons have disabled styling and errors are visible, but long-running API actions do not yet show detailed per-action progress.

3. Live telemetry is intentionally not implemented. The UI states this clearly and does not show fake telemetry.

4. `iris_runway.sdf` depends on upstream `model://iris_with_ardupilot`; it will only load once ardupilot_gazebo models are in `GZ_SIM_RESOURCE_PATH`.

5. Session metadata generated in shell is simple. It is acceptable for constrained CLI values, but Python or `jq` would be safer if arbitrary text fields are added to launch scripts.

## 7. Professional UI Review

The frontend is no longer a default Vite placeholder. It has a professional dark UAV simulator style with a sidebar, dashboard cards, setup pages, mission/scenario controls, logs/reports pages, and settings.

Positive findings:

- Clear navigation for instructors.
- Dashboard shows SITL, Gazebo, QGC, Herelink, selected vehicle, selected world, and selected scenario.
- Herelink IP is no longer pre-filled with a guessed LAN address.
- QGC/Herelink status says target configured rather than pretending a live heartbeat exists.
- API errors are visible; backend offline state showed a clear `Failed to fetch` notice during browser smoke testing.
- No fake telemetry is displayed as real telemetry.
- Browser smoke test showed no horizontal overflow at `1366x768` desktop or `820x768` tablet-size viewport.

Remaining polish work:

- Add per-button loading states for Start, Stop, Connect, Upload, Apply, and Generate Report.
- Add confirmation before Stop Simulator.
- Add backend telemetry streaming later if real status/position data is required.
- Add screenshots after Ubuntu/Gazebo/QGC validation.

## 8. Professional Gazebo Scene Review

The worlds are lightweight and visually meaningful. They include sun/light, physics settings, scene settings, ground plane, `custom_quad`, and practical training objects.

World review:

- `training_field.sdf`: takeoff pad, landing pad, waypoint marker poles, boundary fence, and instructor observation area.
- `runway_test.sdf`: runway strip, centerline, takeoff zone, landing zone, and wind marker.
- `obstacle_course.sdf`: gates, poles, obstacle boxes, and clear landing zone.
- `urban_survey_area.sdf`: roads, buildings, survey target zone, and rooftop inspection marker.
- `gps_challenge_area.sdf`: tall buildings, hill-like objects, GPS caution zone, and safe landing zone.
- `iris_runway.sdf`: lightweight Iris integration world using upstream `iris_with_ardupilot`.

Fixed during review:

- Physics type was changed from `ignore` to `ignored`, matching common Gazebo Sim SDF examples.

Remaining visual/runtime checks:

- Run each world in Gazebo Harmonic and inspect lighting, scale, object spacing, model placement, and real-time factor.
- Run `gz sdf -k` on Ubuntu if available.
- Confirm `model://custom_quad` and `model://iris_with_ardupilot` resolve correctly through `GZ_SIM_RESOURCE_PATH`.

## 9. Professional 3D Model Review

The `custom_quad` SDF is a credible early-stage UAV model:

- `base_link` exists.
- Four arms, four motors, four rotors, landing gear, GPS, and IMU link exist.
- Rotor positions are symmetric.
- Rotor direction comments are included.
- Inertial properties are present for physical links.
- Collision geometry is simple primitives rather than GLB mesh collision.
- Plugin mapping comments identify where motor channels are configured.
- Fallback primitive visuals and materials now keep the aircraft visible if GLB assets are missing.
- A blue front-direction fallback marker was added to make orientation clear before mesh generation.

Limitations:

- GLB mesh assets still need to be generated.
- Professional visual judgment of the mesh model requires Blender output and Gazebo rendering.
- Flight behavior is not validated.
- Mass/inertia and thrust/drag values are placeholders for simulation bring-up.

## 10. Fixed During Review

Files changed or created during this professional review:

- `VERIFY_PROFESSIONAL_REVIEW.md`
- `.env.example`
- `.gitignore`
- `Makefile`
- `README.md`
- `backend/mavlink_manager.py`
- `backend/mission_service.py`
- `backend/report_service.py`
- `backend/scenario_service.py`
- `backend/README.md`
- `config/network.yaml`
- `config/simulator.yaml`
- `config/simulator.example.yaml`
- `docs/GCS_CONNECTION.md`
- `docs/HERELINK_CONNECTION.md`
- `docs/GAZEBO_MODEL_GUIDE.md`
- `docs/MAC_DEVELOPMENT.md`
- `docs/TRAINING_SCENARIOS.md`
- `docs/UBUNTU_DEPLOYMENT.md`
- `frontend/README.md`
- `frontend/src/App.jsx`
- `missions/sample_auto_mission.waypoints`
- `models/custom_quad/README.md`
- `models/custom_quad/model.sdf`
- `scripts/common/mavlink_routes.sh`
- `scripts/mac/check_prereqs.sh`
- `scripts/mac/run_gazebo.sh`
- `scripts/mac/run_sitl.sh`
- `scripts/mac/setup_dev.sh`
- `scripts/mac/setup_mac.sh`
- `scripts/mac/verify_mac.sh`
- `scripts/ubuntu/check_prereqs.sh`
- `scripts/ubuntu/run_stack.sh`
- `scripts/ubuntu/setup_deploy.sh`
- `scripts/ubuntu/setup_ubuntu_22_04.sh`
- `scripts/ubuntu/verify_ubuntu.sh`
- `worlds/gps_challenge_area.sdf`
- `worlds/iris_runway.sdf`
- `worlds/obstacle_course.sdf`
- `worlds/runway_test.sdf`
- `worlds/training_field.sdf`
- `worlds/urban_survey_area.sdf`

Fix summary:

- Backend subprocesses now use `sys.executable` so mission/scenario/report scripts use the active backend environment.
- QGC/Herelink backend responses now say `configured_for_next_launch` instead of implying live connection.
- Frontend Herelink IP default is blank, with validation and clearer status language.
- Frontend report copy now correctly says reports are Markdown files.
- macOS scripts now check npm, ninja, Node.js 18+, and optional Blender.
- Ubuntu verify/setup now warn/fail for Node.js versions too old for Vite.
- `.gitignore` now covers more caches, temp files, Gazebo folders, reports, and flight logs.
- Gazebo worlds now use `type="ignored"` physics.
- Legacy compatibility scripts now delegate to canonical scripts instead of printing rough TODO placeholders.
- Custom quad SDF now has fallback primitive visuals and materials.
- Documentation TODO headings were reframed as known limitations.
- Placeholder sample mission was replaced with a valid small QGC WPL 110 mission.
- Makefile help no longer suggests a fixed Herelink IP and `make clean` also removes generated reports.

## 11. Remaining Manual Ubuntu Tests

These commands still need to be run on Ubuntu 22.04:

```bash
make ubuntu-verify
```

```bash
./scripts/ubuntu/setup_ubuntu_22_04.sh
```

```bash
./scripts/ubuntu/build_ardupilot_gazebo.sh
```

```bash
gz sdf -k models/custom_quad/model.sdf
```

```bash
gz sdf -k worlds/training_field.sdf
gz sdf -k worlds/runway_test.sdf
gz sdf -k worlds/obstacle_course.sdf
gz sdf -k worlds/urban_survey_area.sdf
gz sdf -k worlds/gps_challenge_area.sdf
```

```bash
./scripts/ubuntu/start_sitl_quad.sh
```

```bash
./scripts/ubuntu/start_gazebo_world.sh --world training_field
```

```bash
./scripts/ubuntu/start_full_sim.sh --vehicle gazebo_iris --world iris_runway --qgc-ip 127.0.0.1
```

```bash
./scripts/ubuntu/start_full_sim.sh --vehicle custom_quad --world training_field --qgc-ip 127.0.0.1
```

```bash
./scripts/ubuntu/start_sitl_with_gcs.sh --frame quad --qgc-ip <QGC_IP> --herelink-ip <HERELINK_IP>
```

```bash
./scripts/ubuntu/upload_mission.py --mission missions/square_mission.waypoints --connect udp:127.0.0.1:14550
```

```bash
./scripts/ubuntu/apply_scenario.py --scenario high_wind --connect udp:127.0.0.1:14550
```

```bash
./scripts/ubuntu/generate_report.py --session logs/<session_id>/session_metadata.json --trainee-name "<name>" --instructor-name "<name>" --result pass
```

## 12. Ubuntu End-to-End Test Checklist

### A. Fresh Ubuntu Setup

1. Clone repository.
2. From the repository root, run:

   ```bash
   make ubuntu-verify
   ```

3. Install/check dependencies:

   ```bash
   ./scripts/ubuntu/setup_ubuntu_22_04.sh
   ```

4. Confirm Node.js is version 18 or newer:

   ```bash
   node --version
   ```

### B. ArduPilot Setup

1. Clone ArduPilot:

   ```bash
   mkdir -p ~/uav-sim-workspace
   git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git ~/uav-sim-workspace/ardupilot
   ```

2. Run ArduPilot prerequisite setup from the upstream checkout according to ArduPilot documentation.
3. Verify `sim_vehicle.py`:

   ```bash
   test -f ~/uav-sim-workspace/ardupilot/Tools/autotest/sim_vehicle.py
   ```

### C. ardupilot_gazebo Setup

1. Clone ardupilot_gazebo:

   ```bash
   git clone https://github.com/ArduPilot/ardupilot_gazebo.git ~/uav-sim-workspace/ardupilot_gazebo
   ```

2. Build the plugin:

   ```bash
   make ubuntu-build-gazebo
   ```

3. Verify a plugin library exists under:

   ```text
   ~/uav-sim-workspace/ardupilot_gazebo/build
   ```

### D. Basic SITL Test

1. Run quad SITL without Gazebo:

   ```bash
   ./scripts/ubuntu/start_sitl_quad.sh
   ```

2. Confirm MAVProxy starts.
3. Confirm console/map starts.
4. Confirm local QGroundControl heartbeat on UDP `14550`.

### E. Gazebo Iris Test

1. Start Iris test world:

   ```bash
   ./scripts/ubuntu/start_gazebo_world.sh --world iris_runway
   ```

2. Start Iris SITL:

   ```bash
   ./scripts/ubuntu/start_sitl_gazebo.sh --model gazebo-iris
   ```

3. Confirm model appears.
4. Confirm vehicle connects to SITL.
5. Confirm QGroundControl heartbeat.

### F. Custom Model Test

1. Generate Blender meshes if needed:

   ```bash
   blender --background --python tools/blender/create_custom_quad_model.py
   ```

2. Start training field:

   ```bash
   ./scripts/ubuntu/start_gazebo_world.sh --world training_field
   ```

3. Confirm `custom_quad` appears.
4. Confirm scale and orientation.
5. Confirm model is not falling through ground.
6. Confirm no missing mesh errors. If GLBs are absent, confirm fallback primitive visuals are visible.

### G. Custom World Visual Test

Open each world:

```bash
./scripts/ubuntu/start_gazebo_world.sh --world training_field
./scripts/ubuntu/start_gazebo_world.sh --world runway_test
./scripts/ubuntu/start_gazebo_world.sh --world obstacle_course
./scripts/ubuntu/start_gazebo_world.sh --world urban_survey_area
./scripts/ubuntu/start_gazebo_world.sh --world gps_challenge_area
```

Check lighting, ground, model placement, training objects, scale, professional visual appearance, and frame rate / real-time factor.

### H. QGroundControl Test

1. Connect local QGC.
2. Confirm heartbeat.
3. Upload mission.
4. Arm/takeoff only in SITL.
5. Run auto mission.
6. Command RTL.
7. Land.

### I. Herelink Test

1. Connect Ubuntu PC and Herelink to the same Wi-Fi.
2. Find Herelink IP.
3. Start simulator with Herelink IP:

   ```bash
   ./scripts/ubuntu/start_full_sim.sh --vehicle gazebo_iris --world iris_runway --herelink-ip <HERELINK_IP>
   ```

4. Open Herelink QGC/Solex.
5. Confirm heartbeat.
6. Confirm map/telemetry.
7. Upload mission from Herelink if applicable.
8. Run mission.

### J. Scenario Test

Apply:

- `high_wind`
- `gps_failure_auto`
- `rc_failsafe`
- `low_battery`
- `rtl_training`
- `landing_accuracy`

For each, check that the scenario applies, reset steps work, instructor notes are clear, and the expected trainee action is observable.

### K. Backend Test

1. Start backend:

   ```bash
   make backend
   ```

2. Visit `/health`.
3. Check `/vehicles`.
4. Check `/worlds`.
5. Check `/scenarios`.
6. Start simulator from API.
7. Stop simulator from API.

### L. Frontend Test

1. Start frontend:

   ```bash
   make frontend
   ```

2. Open dashboard.
3. Select vehicle.
4. Select world.
5. Enter QGC IP.
6. Enter Herelink IP.
7. Start simulator.
8. Apply scenario.
9. Generate report.
10. Confirm UI looks professional at laptop, desktop, and tablet-sized widths.

### M. Logs and Reports Test

1. Confirm session folder created under `logs/`.
2. Confirm terminal logs are saved.
3. Generate trainee report.
4. Confirm report content includes trainee, instructor, vehicle, world, mission, scenario, QGC, Herelink, objective, actions, issues, remarks, and result.

## 13. Recommended Next Fixes

1. Run the Ubuntu checklist with `gazebo_iris` first; do not start with `custom_quad`.
2. Generate GLB meshes and visually inspect the custom model in Gazebo.
3. Validate `custom_quad` motor mapping against the upstream Iris model.
4. Decide and document the exact upstream-safe custom SITL frame strategy.
5. Add backend tests with `pytest` and `httpx`.
6. Add frontend loading states and a Stop Simulator confirmation.
7. Add screenshots to docs after Ubuntu visual validation.
8. Add a small Python helper for robust session metadata JSON if launch scripts gain free-form instructor fields.
9. Add optional `gz sdf -k` checks to Ubuntu verification when `gz` is installed.
10. Add a tested firewall checklist for QGC and Herelink UDP traffic.

## 14. Final Notes

Commands run during this review:

- `find . -maxdepth 3 -type d | sort`
- `rg --files ...`
- `git status --short --ignored`
- `bash -n scripts/mac/*.sh scripts/ubuntu/*.sh scripts/common/*.sh`
- `python3 -m py_compile backend/*.py backend/app/*.py scripts/ubuntu/*.py tools/blender/*.py`
- `python3 -c "import xml.etree.ElementTree as ET ..."`
- `ruby -e "require 'yaml'; Dir['config/*.yaml']..."`
- `awk ... missions/*.waypoints`
- `npm run build` in `frontend/`
- `backend/.venv/bin/python -c "from backend.main import app ..."`
- `backend/.venv/bin/python -c "from backend.config_loader import ConfigLoader ..."`
- `python3 scripts/ubuntu/apply_scenario.py --help`
- `python3 scripts/ubuntu/upload_mission.py --help`
- Scenario field and mission reference checker
- `make help`
- `make mac-verify` expected local failure due missing ArduPilot checkout
- `make ubuntu-verify` expected local failure due missing `gz`, ArduPilot checkout, and ardupilot_gazebo plugin
- `python3 scripts/ubuntu/generate_report.py ...`
- `backend/.venv/bin/uvicorn backend.main:app --host 127.0.0.1 --port 8766`
- `curl` checks for `/health`, `/worlds`, and `/gcs/herelink/connect`
- `scripts/ubuntu/start_full_sim.sh --help`
- `scripts/ubuntu/start_gazebo_world.sh --help`
- `scripts/ubuntu/start_sitl_with_gcs.sh --help`
- `scripts/mac/setup_mac.sh`
- Browser smoke test for frontend at `1366x768` and `820x768`

Commands not run because required runtime dependencies are unavailable on this macOS host:

- `gz sdf -k ...`
- `gz sim ...`
- ArduPilot `sim_vehicle.py`
- ardupilot_gazebo build
- Live QGroundControl heartbeat test
- Live Herelink heartbeat test
- Live mission upload to a running vehicle
- Live scenario apply to a running vehicle
- Blender GLB generation

Exact next command to run on Ubuntu from the repository root:

```bash
make ubuntu-verify
```

Then run:

```bash
./scripts/ubuntu/setup_ubuntu_22_04.sh
```
