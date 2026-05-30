#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  start_full_sim.sh --vehicle custom_quad|gazebo_iris --world WORLD [options]

Worlds:
  training_field
  runway_test
  obstacle_course
  urban_survey_area
  gps_challenge_area
  iris_runway

Options:
  --qgc-ip IP              Optional QGroundControl target IP.
  --qgc-port PORT          Optional QGroundControl UDP port. Default: 14550.
  --herelink-ip IP         Optional Herelink target IP.
  --herelink-port PORT     Optional Herelink UDP port. Default: 14550.
  --mission PATH           Optional mission metadata for logs and reports.
  --scenario ID            Optional scenario metadata for logs and reports.
  --wipe                   Reset SITL state.
  --no-gazebo              Do not start Gazebo.
  --no-map                 Do not open the SITL map.
  -h, --help               Show this help.

Environment:
  ARDUPILOT_DIR          Defaults to ~/uav-sim-workspace/ardupilot.
  ARDUPILOT_GAZEBO_DIR   Defaults to ~/uav-sim-workspace/ardupilot_gazebo.
EOF
}

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ARDUPILOT_DIR="${ARDUPILOT_DIR:-${HOME}/uav-sim-workspace/ardupilot}"
ARDUPILOT_GAZEBO_DIR="${ARDUPILOT_GAZEBO_DIR:-${HOME}/uav-sim-workspace/ardupilot_gazebo}"
SIM_VEHICLE="${ARDUPILOT_DIR}/Tools/autotest/sim_vehicle.py"

VEHICLE=""
WORLD=""
QGC_IP=""
QGC_PORT="14550"
HERELINK_IP=""
HERELINK_PORT="14550"
MISSION=""
SCENARIO=""
WIPE=false
START_GAZEBO=true
START_MAP=true

GAZEBO_PID=""
SITL_PID=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --vehicle)
      VEHICLE="${2:-}"
      shift 2
      ;;
    --world)
      WORLD="${2:-}"
      shift 2
      ;;
    --qgc-ip)
      QGC_IP="${2:-}"
      shift 2
      ;;
    --qgc-port)
      QGC_PORT="${2:-}"
      shift 2
      ;;
    --herelink-ip)
      HERELINK_IP="${2:-}"
      shift 2
      ;;
    --herelink-port)
      HERELINK_PORT="${2:-}"
      shift 2
      ;;
    --mission)
      MISSION="${2:-}"
      shift 2
      ;;
    --scenario)
      SCENARIO="${2:-}"
      shift 2
      ;;
    --wipe)
      WIPE=true
      shift
      ;;
    --no-gazebo)
      START_GAZEBO=false
      shift
      ;;
    --no-map)
      START_MAP=false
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

case "${VEHICLE}" in
  custom_quad)
    SITL_FRAME="gazebo-custom_quad"
    ;;
  gazebo_iris)
    SITL_FRAME="gazebo-iris"
    ;;
  "")
    echo "--vehicle is required." >&2
    usage >&2
    exit 1
    ;;
  *)
    echo "Unsupported vehicle: ${VEHICLE}" >&2
    echo "Supported vehicles: custom_quad, gazebo_iris" >&2
    exit 1
    ;;
esac

case "${WORLD}" in
  training_field|runway_test|obstacle_course|urban_survey_area|gps_challenge_area|iris_runway)
    ;;
  "")
    echo "--world is required." >&2
    usage >&2
    exit 1
    ;;
  *)
    echo "Unsupported world: ${WORLD}" >&2
    echo "Supported worlds: training_field, runway_test, obstacle_course, urban_survey_area, gps_challenge_area, iris_runway" >&2
    exit 1
    ;;
esac

if [[ ! "${QGC_PORT}" =~ ^[0-9]+$ || ! "${HERELINK_PORT}" =~ ^[0-9]+$ ]]; then
  echo "UDP ports must be numeric." >&2
  exit 1
fi

if [[ ! -f "${SIM_VEHICLE}" ]]; then
  echo "sim_vehicle.py was not found at: ${SIM_VEHICLE}" >&2
  echo "Set ARDUPILOT_DIR or clone ArduPilot into ~/uav-sim-workspace/ardupilot." >&2
  exit 1
fi

PROJECT_WORLD="${PROJECT_ROOT}/worlds/${WORLD}.sdf"
ARDUPILOT_GAZEBO_WORLD="${ARDUPILOT_GAZEBO_DIR}/worlds/${WORLD}.sdf"

if [[ -f "${PROJECT_WORLD}" ]]; then
  WORLD_FILE="${PROJECT_WORLD}"
elif [[ -f "${ARDUPILOT_GAZEBO_WORLD}" ]]; then
  WORLD_FILE="${ARDUPILOT_GAZEBO_WORLD}"
else
  echo "World file was not found for '${WORLD}'." >&2
  echo "Checked:" >&2
  echo "  ${PROJECT_WORLD}" >&2
  echo "  ${ARDUPILOT_GAZEBO_WORLD}" >&2
  exit 1
fi

if [[ "${START_GAZEBO}" == true ]] && ! command -v gz >/dev/null 2>&1; then
  echo "gz was not found. Install Gazebo Harmonic or use --no-gazebo." >&2
  exit 1
fi

SESSION_ID="$(date +%Y%m%d_%H%M%S)"
SESSION_DIR="${PROJECT_ROOT}/logs/session_${SESSION_ID}"
mkdir -p "${SESSION_DIR}"

LAUNCHER_LOG="${SESSION_DIR}/launcher.log"
GAZEBO_LOG="${SESSION_DIR}/gazebo.log"
SITL_LOG="${SESSION_DIR}/sitl.log"
SESSION_METADATA="${SESSION_DIR}/session_metadata.json"

exec > >(tee -a "${LAUNCHER_LOG}") 2>&1

PLUGIN_PATHS=(
  "${ARDUPILOT_GAZEBO_DIR}/build"
  "${ARDUPILOT_GAZEBO_DIR}/build/src"
)

RESOURCE_PATHS=(
  "${PROJECT_ROOT}/models"
  "${PROJECT_ROOT}/worlds"
  "${ARDUPILOT_GAZEBO_DIR}/models"
  "${ARDUPILOT_GAZEBO_DIR}/worlds"
)

export GZ_SIM_SYSTEM_PLUGIN_PATH="$(IFS=:; echo "${PLUGIN_PATHS[*]}")${GZ_SIM_SYSTEM_PLUGIN_PATH:+:${GZ_SIM_SYSTEM_PLUGIN_PATH}}"
export GZ_SIM_RESOURCE_PATH="$(IFS=:; echo "${RESOURCE_PATHS[*]}")${GZ_SIM_RESOURCE_PATH:+:${GZ_SIM_RESOURCE_PATH}}"

cleanup() {
  local exit_code=$?
  echo ""
  echo "Stopping simulator child processes..."

  if [[ -n "${SITL_PID}" ]] && kill -0 "${SITL_PID}" >/dev/null 2>&1; then
    kill "${SITL_PID}" >/dev/null 2>&1 || true
  fi

  if [[ -n "${GAZEBO_PID}" ]] && kill -0 "${GAZEBO_PID}" >/dev/null 2>&1; then
    kill "${GAZEBO_PID}" >/dev/null 2>&1 || true
  fi

  wait "${SITL_PID:-}" >/dev/null 2>&1 || true
  wait "${GAZEBO_PID:-}" >/dev/null 2>&1 || true

  echo "Logs saved to: ${SESSION_DIR}"
  exit "${exit_code}"
}

trap cleanup INT TERM EXIT

echo "Full simulator launch"
echo "Session: ${SESSION_ID}"
echo "Logs: ${SESSION_DIR}"
echo "Project root: ${PROJECT_ROOT}"
echo "ArduPilot: ${ARDUPILOT_DIR}"
echo "ardupilot_gazebo: ${ARDUPILOT_GAZEBO_DIR}"
echo "Vehicle: ${VEHICLE}"
echo "SITL frame: ${SITL_FRAME}"
echo "World: ${WORLD}"
echo "World file: ${WORLD_FILE}"
echo "Gazebo enabled: ${START_GAZEBO}"
echo "SITL map enabled: ${START_MAP}"
echo "GZ_SIM_SYSTEM_PLUGIN_PATH=${GZ_SIM_SYSTEM_PLUGIN_PATH}"
echo "GZ_SIM_RESOURCE_PATH=${GZ_SIM_RESOURCE_PATH}"
echo ""

cat > "${SESSION_METADATA}" <<EOF
{
  "session_id": "session_${SESSION_ID}",
  "date_time": "$(date -Iseconds)",
  "selected_vehicle": "${VEHICLE}",
  "vehicle": "${VEHICLE}",
  "selected_world": "${WORLD}",
  "world": "${WORLD}",
  "selected_mission": "${MISSION:-TBD}",
  "mission": "${MISSION:-TBD}",
  "selected_scenario": "${SCENARIO:-TBD}",
  "scenario": "${SCENARIO:-TBD}",
  "qgc_ip": "${QGC_IP:-not configured}",
  "herelink_ip": "${HERELINK_IP:-not configured}",
  "sitl_terminal_log": "${SITL_LOG}",
  "gazebo_terminal_log": "${GAZEBO_LOG}",
  "instructor_remarks": "TBD",
  "pass_fail_status": "TBD",
  "result": "TBD",
  "flight_objective": "TBD",
  "trainee_actions": "TBD",
  "observed_issues": "TBD",
  "failsafe_events": "Placeholder: no automated failsafe extraction yet.",
  "landing_accuracy": "Placeholder: no automated landing accuracy scoring yet."
}
EOF
echo "Session metadata: ${SESSION_METADATA}"
echo ""

if [[ "${VEHICLE}" == "custom_quad" ]]; then
  echo "Note: custom_quad uses the planned ArduPilot frame '${SITL_FRAME}'."
  echo "Confirm that this frame is available in your ArduPilot checkout before flight testing."
  echo ""
fi

if [[ "${START_GAZEBO}" == true ]]; then
  echo "Starting Gazebo..."
  gz sim -v4 -r "${WORLD_FILE}" >"${GAZEBO_LOG}" 2>&1 &
  GAZEBO_PID=$!
  echo "Gazebo PID: ${GAZEBO_PID}"
  echo "Gazebo log: ${GAZEBO_LOG}"
  sleep 2
else
  echo "Skipping Gazebo startup because --no-gazebo was provided."
fi

sitl_cmd=(python3 "${SIM_VEHICLE}" -v ArduCopter -f "${SITL_FRAME}" --model JSON --console)

if [[ "${START_MAP}" == true ]]; then
  sitl_cmd+=(--map)
fi

if [[ -n "${QGC_IP}" ]]; then
  sitl_cmd+=(--out "udp:${QGC_IP}:${QGC_PORT}")
fi

if [[ -n "${HERELINK_IP}" ]]; then
  sitl_cmd+=(--out "udp:${HERELINK_IP}:${HERELINK_PORT}")
fi

if [[ "${WIPE}" == true ]]; then
  sitl_cmd+=(--wipe)
fi

echo ""
echo "Starting ArduPilot SITL..."
echo "SITL command: ${sitl_cmd[*]}"
(
  cd "${ARDUPILOT_DIR}"
  exec "${sitl_cmd[@]}"
) >"${SITL_LOG}" 2>&1 &
SITL_PID=$!
echo "SITL PID: ${SITL_PID}"
echo "SITL log: ${SITL_LOG}"

echo ""
echo "Connection status"
if [[ -n "${QGC_IP}" ]]; then
  echo "QGroundControl target: udp:${QGC_IP}:${QGC_PORT}"
else
  echo "QGroundControl target: not configured"
fi

if [[ -n "${HERELINK_IP}" ]]; then
  echo "Herelink target: udp:${HERELINK_IP}:${HERELINK_PORT}"
else
  echo "Herelink target: not configured"
fi

cat <<'EOF'

Next steps:
  1. Wait for Gazebo to finish loading the world.
  2. Open QGroundControl on the configured PC if --qgc-ip was provided.
  3. For Herelink, connect PC and Herelink to the same Wi-Fi, open QGC/Solex, and confirm heartbeat.
  4. Watch the SITL console and session logs for connection messages.
  5. Press Ctrl+C in this terminal to stop SITL and Gazebo.

Troubleshooting:
  - No heartbeat: check IP, UDP port, firewall, and Wi-Fi subnet.
  - Gazebo model missing: check GZ_SIM_RESOURCE_PATH and custom_quad mesh generation.
  - SITL exits early: inspect sitl.log in the session folder.
  - Gazebo exits early: inspect gazebo.log in the session folder.

EOF

echo "Simulator is running. Press Ctrl+C to stop."

while true; do
  if [[ -n "${GAZEBO_PID}" ]] && ! kill -0 "${GAZEBO_PID}" >/dev/null 2>&1; then
    echo "Gazebo process exited. Check ${GAZEBO_LOG}."
    exit 1
  fi

  if [[ -n "${SITL_PID}" ]] && ! kill -0 "${SITL_PID}" >/dev/null 2>&1; then
    echo "SITL process exited. Check ${SITL_LOG}."
    exit 1
  fi

  sleep 2
done
