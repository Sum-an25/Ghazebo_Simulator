#!/usr/bin/env bash
set -euo pipefail

cat <<'EOF'
MAVLink routing is currently handled by ArduPilot sim_vehicle.py --out arguments in:
  scripts/ubuntu/start_sitl_with_gcs.sh
  scripts/ubuntu/start_full_sim.sh

Future dedicated routing can be added here if the project adopts mavlink-router
or a backend telemetry bridge. This script intentionally makes no network changes.
EOF
