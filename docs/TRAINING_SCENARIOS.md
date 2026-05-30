# Training Scenarios

Training scenarios will define repeatable simulator exercises for operators, developers, and autonomous mission testing.

## Planned Scenario Types

- Manual takeoff and landing.
- Auto mission waypoint navigation.
- Return-to-launch validation.
- Lost-link behavior.
- Wind disturbance handling.
- Obstacle avoidance practice.
- Geofence breach response.
- Battery failsafe simulation.

## Training Worlds

All training worlds are Gazebo Harmonic SDF files under `worlds/`. They are intentionally lightweight and use simple primitives so the simulator can preserve real-time factor during operator training.

Each world includes:

- Sun/light.
- Physics settings.
- Ground plane.
- Scene settings.
- `model://custom_quad`.

Available worlds:

- `training_field`: takeoff pad, landing pad, waypoint marker poles, boundary fence, and instructor observation area.
- `runway_test`: runway strip, takeoff zone, landing zone, and wind direction marker.
- `obstacle_course`: gates, poles, obstacle boxes, and clear landing zone.
- `urban_survey_area`: simple buildings, roads, survey target zone, and rooftop inspection area.
- `gps_challenge_area`: tall buildings, hill-like objects, marked GPS caution zone, and landing zone outside the caution zone.

## Launch Scripts

```bash
./scripts/ubuntu/start_world_training_field.sh
./scripts/ubuntu/start_world_runway_test.sh
./scripts/ubuntu/start_world_obstacle_course.sh
./scripts/ubuntu/start_world_urban_survey.sh
./scripts/ubuntu/start_world_gps_challenge.sh
```

These scripts call `scripts/ubuntu/start_gazebo_world.sh` with the appropriate world name.

## Scenario Assets

Scenarios may reference:

- A Gazebo world from `worlds/`.
- A vehicle model from `models/`.
- A mission file from `missions/`.
- An ArduPilot parameter file from `params/`.
- Backend scenario metadata from `config/`.

## Known Limitations

- Create scenario schema.
- Add sample scenario configuration.
- Add backend scenario APIs.
- Add frontend scenario runner.
- Add scoring and after-action reports.
