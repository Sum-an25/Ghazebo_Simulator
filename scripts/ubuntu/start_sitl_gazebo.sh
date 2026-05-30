#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  start_sitl_gazebo.sh [--model gazebo-iris] [--wipe]

Environment:
  ARDUPILOT_DIR  Upstream ArduPilot checkout. Defaults to ~/uav-sim-workspace/ardupilot.

Notes:
  The first supported Gazebo JSON model is gazebo-iris.
  custom_quad support will be added after the custom SDF and plugin channel mapping are finalized.
EOF
}

ARDUPILOT_DIR="${ARDUPILOT_DIR:-${HOME}/uav-sim-workspace/ardupilot}"
SIM_VEHICLE="${ARDUPILOT_DIR}/Tools/autotest/sim_vehicle.py"
MODEL="gazebo-iris"
WIPE=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --model)
      MODEL="${2:-}"
      shift 2
      ;;
    --wipe)
      WIPE=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

case "${MODEL}" in
  gazebo-iris)
    ;;
  custom_quad)
    echo "custom_quad SITL-Gazebo launch is not wired yet." >&2
    echo "Use --model gazebo-iris for the first integration test." >&2
    exit 1
    ;;
  *)
    echo "Unsupported Gazebo SITL model: ${MODEL}" >&2
    echo "Supported now: gazebo-iris" >&2
    echo "Planned later: custom_quad" >&2
    exit 1
    ;;
esac

if [[ ! -f "${SIM_VEHICLE}" ]]; then
  echo "sim_vehicle.py was not found at: ${SIM_VEHICLE}" >&2
  echo "Set ARDUPILOT_DIR or clone ArduPilot into ~/uav-sim-workspace/ardupilot." >&2
  exit 1
fi

cmd=(python3 "${SIM_VEHICLE}" -v ArduCopter -f "${MODEL}" --model JSON --console --map)

if [[ "${WIPE}" == true ]]; then
  cmd+=(--wipe)
fi

cd "${ARDUPILOT_DIR}"

echo "Starting ArduPilot SITL for Gazebo"
echo "ArduPilot directory: ${ARDUPILOT_DIR}"
echo "Vehicle: ArduCopter"
echo "Frame: ${MODEL}"
echo "Model backend: JSON"
echo "Console: enabled"
echo "Map: enabled"
if [[ "${WIPE}" == true ]]; then
  echo "Wipe: enabled"
fi
echo ""
echo "Start Gazebo separately with ./scripts/ubuntu/start_gazebo_world.sh --world iris_runway or another valid world."
echo "Command: ${cmd[*]}"
echo ""

exec "${cmd[@]}"

