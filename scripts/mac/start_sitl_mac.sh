#!/usr/bin/env bash
set -euo pipefail

ARDUPILOT_DIR="${ARDUPILOT_DIR:-${HOME}/uav-sim-workspace/ardupilot}"
SIM_VEHICLE="${ARDUPILOT_DIR}/Tools/autotest/sim_vehicle.py"

if [[ ! -d "${ARDUPILOT_DIR}" ]]; then
  echo "ARDUPILOT_DIR does not exist: ${ARDUPILOT_DIR}" >&2
  echo "Set ARDUPILOT_DIR or clone ArduPilot into ~/uav-sim-workspace/ardupilot." >&2
  exit 1
fi

if [[ ! -f "${SIM_VEHICLE}" ]]; then
  echo "sim_vehicle.py was not found at: ${SIM_VEHICLE}" >&2
  echo "Check that ArduPilot submodules are initialized." >&2
  exit 1
fi

cd "${ARDUPILOT_DIR}"

echo "Starting ArduPilot SITL from ${ARDUPILOT_DIR}"
echo "Vehicle: ArduCopter"
echo "Frame: quad"
echo ""

exec python3 "${SIM_VEHICLE}" -v ArduCopter -f quad --console --map

