#!/usr/bin/env bash
set -euo pipefail

ARDUPILOT_DIR="${ARDUPILOT_DIR:-${HOME}/uav-sim-workspace/ardupilot}"
SIM_VEHICLE="${ARDUPILOT_DIR}/Tools/autotest/sim_vehicle.py"
WIPE_ARG=""

if [[ "${1:-}" == "--wipe" ]]; then
  WIPE_ARG="--wipe"
elif [[ $# -gt 0 ]]; then
  echo "Usage: $0 [--wipe]" >&2
  exit 1
fi

if [[ ! -f "${SIM_VEHICLE}" ]]; then
  echo "sim_vehicle.py was not found at: ${SIM_VEHICLE}" >&2
  echo "Set ARDUPILOT_DIR or clone ArduPilot into ~/uav-sim-workspace/ardupilot." >&2
  exit 1
fi

cd "${ARDUPILOT_DIR}"

echo "Launching ArduPilot SITL"
echo "ArduPilot directory: ${ARDUPILOT_DIR}"
echo "Vehicle: ArduCopter"
echo "Frame: quad"
echo "Console: enabled"
echo "Map: enabled"
if [[ -n "${WIPE_ARG}" ]]; then
  echo "Wipe: enabled"
fi
echo ""

exec python3 "${SIM_VEHICLE}" -v ArduCopter -f quad --console --map ${WIPE_ARG}

