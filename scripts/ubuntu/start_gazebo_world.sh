#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  start_gazebo_world.sh --world training_field|runway_test|obstacle_course|urban_survey_area|gps_challenge_area|iris_runway

Environment:
  ARDUPILOT_GAZEBO_DIR  Upstream ardupilot_gazebo checkout. Defaults to ~/uav-sim-workspace/ardupilot_gazebo.
EOF
}

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ARDUPILOT_GAZEBO_DIR="${ARDUPILOT_GAZEBO_DIR:-${HOME}/uav-sim-workspace/ardupilot_gazebo}"
WORLD=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --world)
      WORLD="${2:-}"
      shift 2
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
    echo "Valid worlds: training_field, runway_test, obstacle_course, urban_survey_area, gps_challenge_area, iris_runway" >&2
    exit 1
    ;;
esac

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

echo "Starting Gazebo Harmonic world"
echo "World: ${WORLD}"
echo "World file: ${WORLD_FILE}"
echo "GZ_SIM_SYSTEM_PLUGIN_PATH=${GZ_SIM_SYSTEM_PLUGIN_PATH}"
echo "GZ_SIM_RESOURCE_PATH=${GZ_SIM_RESOURCE_PATH}"
echo ""

exec gz sim -v4 -r "${WORLD_FILE}"

