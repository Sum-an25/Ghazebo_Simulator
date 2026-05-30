# Auto Missions

Mission files use the MAVLink/QGroundControl waypoint format `QGC WPL 110`, which is also compatible with common MAVProxy workflows.

## Included Missions

- `square_mission.waypoints`: takeoff, fly a small square, then RTL.
- `survey_grid.waypoints`: takeoff, fly a lightweight lawnmower survey grid, then RTL.
- `rtl_test.waypoints`: takeoff, fly two points, then return to launch.
- `landing_accuracy.waypoints`: takeoff, approach the landing area, then land.

The sample latitude and longitude values are tiny offsets around the SITL home location. They are intended for local SITL testing, not real aircraft.

## Upload Through QGroundControl

1. Start SITL and connect QGroundControl.
2. Open the Plan view.
3. Use file import/open and select one of the `.waypoints` files in this folder.
4. Review the route and altitudes.
5. Upload the mission to the vehicle.

## Upload Through Script

Install backend/SITL Python dependencies with `pymavlink` available, then run:

```bash
python3 scripts/ubuntu/upload_mission.py --mission missions/square_mission.waypoints --connect udp:127.0.0.1:14550
```

The script waits for a heartbeat, clears the old mission, uploads the selected mission, and prints the mission count. It does not arm automatically by default.

To arm and start AUTO mode after upload:

```bash
python3 scripts/ubuntu/upload_mission.py --mission missions/square_mission.waypoints --connect udp:127.0.0.1:14550 --arm-and-start
```

## Start Mission

Without `--arm-and-start`, use QGroundControl or MAVProxy to:

1. Verify GPS/home position and mission upload.
2. Arm the vehicle.
3. Switch to `AUTO`.

## Monitor Mission

- Watch QGroundControl mission progress and vehicle mode.
- Watch SITL console messages.
- Confirm waypoint advancement and altitude behavior.
- Keep the simulator logs for review.

## RTL And Land Tests

- Use `rtl_test.waypoints` to validate return-to-launch behavior.
- Use `landing_accuracy.waypoints` to validate descent and landing behavior.
- Confirm the vehicle disarms after landing where expected.
- If RTL or Land behavior is unexpected, inspect failsafe parameters, home position, EKF status, and mission command order.

