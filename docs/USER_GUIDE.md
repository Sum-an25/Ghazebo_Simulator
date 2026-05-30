# User Guide

This guide describes the instructor workflow for running simulator training.

## Instructor Workflow

1. Start simulator.
2. Connect QGC.
3. Connect Herelink.
4. Select mission.
5. Start auto mission.
6. Apply scenario.
7. Observe trainee action.
8. Stop simulator.
9. Generate report.

## 1. Start Simulator

Start backend and frontend:

```bash
make backend
make frontend
```

Open the frontend at:

```text
http://127.0.0.1:5173/
```

For a direct Ubuntu launch:

```bash
make ubuntu-start SIM_VEHICLE=gazebo_iris SIM_WORLD=iris_runway QGC_IP=127.0.0.1
```

## 2. Connect QGC

Open QGroundControl and confirm MAVLink heartbeat. The default UDP port is `14550`.

## 3. Connect Herelink

Connect the simulator PC and Herelink to the same Wi-Fi network. Find the Herelink IP and configure it in the Herelink page or launch script.

## 4. Select Mission

Use Mission Control in the frontend or QGroundControl Plan view. Sample missions are in `missions/`.

## 5. Start Auto Mission

Upload the mission, arm in QGroundControl or MAVProxy, then switch to `AUTO`. The frontend does not show fake telemetry; monitor vehicle state in QGroundControl until telemetry streaming is implemented.

## 6. Apply Scenario

Use Scenario Training to apply simulation-only parameters. Review instructor notes and reset steps before applying a scenario.

## 7. Observe Trainee Action

Observe callouts, mode awareness, failsafe response, mission monitoring, and landing discipline.

## 8. Stop Simulator

Use the Stop Simulator button or press `Ctrl+C` in the terminal that launched the stack.

## 9. Generate Report

Use the Reports page or command line:

```bash
python3 scripts/ubuntu/generate_report.py --session session_YYYYMMDD_HHMMSS --trainee-name "Name" --instructor-name "Name" --result pass
```

