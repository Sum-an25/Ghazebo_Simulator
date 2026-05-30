#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ARDUPILOT_DIR="${ARDUPILOT_DIR:-${HOME}/uav-sim-workspace/ardupilot}"
ARDUPILOT_GAZEBO_DIR="${ARDUPILOT_GAZEBO_DIR:-${HOME}/uav-sim-workspace/ardupilot_gazebo}"
SIM_VEHICLE="${ARDUPILOT_DIR}/Tools/autotest/sim_vehicle.py"
PLUGIN_BUILD_DIR="${ARDUPILOT_GAZEBO_DIR}/build"

failures=0

check_command() {
  local name="$1"
  local command_name="$2"

  if command -v "${command_name}" >/dev/null 2>&1; then
    echo "[ok] ${name}: $(command -v "${command_name}")"
  else
    echo "[missing] ${name}: ${command_name}"
    failures=$((failures + 1))
  fi
}

check_dir() {
  local name="$1"
  local path="$2"

  if [[ -d "${path}" ]]; then
    echo "[ok] ${name}: ${path}"
  else
    echo "[missing] ${name}: ${path}"
    failures=$((failures + 1))
  fi
}

check_file() {
  local name="$1"
  local path="$2"

  if [[ -f "${path}" ]]; then
    echo "[ok] ${name}: ${path}"
  else
    echo "[missing] ${name}: ${path}"
    failures=$((failures + 1))
  fi
}

check_node_version() {
  if ! command -v node >/dev/null 2>&1; then
    return
  fi

  local major
  major="$(node -p "Number(process.versions.node.split('.')[0])" 2>/dev/null || echo 0)"
  if [[ "${major}" =~ ^[0-9]+$ && "${major}" -ge 18 ]]; then
    echo "[ok] node version: $(node --version)"
  else
    echo "[missing] node version: $(node --version 2>/dev/null || echo unknown). Node.js 18+ is required for Vite."
    failures=$((failures + 1))
  fi
}

check_plugin_build() {
  local plugin
  plugin="$(find "${PLUGIN_BUILD_DIR}" -type f \( -name "libArduPilotPlugin.so" -o -name "libardupilot_gazebo*.so" -o -name "*ArduPilot*.so" \) 2>/dev/null | head -n 1 || true)"

  if [[ -n "${plugin}" ]]; then
    echo "[ok] ardupilot_gazebo build plugin: ${plugin}"
  else
    echo "[missing] ardupilot_gazebo build plugin under ${PLUGIN_BUILD_DIR}"
    failures=$((failures + 1))
  fi
}

echo "Verifying Ubuntu simulator deployment environment..."
echo ""

check_command "gz" "gz"
check_command "cmake" "cmake"
check_command "python3" "python3"
check_command "node" "node"
check_command "pnpm" "pnpm"
check_node_version
check_file "sim_vehicle.py" "${SIM_VEHICLE}"
check_plugin_build
check_dir "custom model folder" "${PROJECT_ROOT}/models/custom_quad"
check_dir "custom worlds folder" "${PROJECT_ROOT}/worlds"

echo ""

if ((failures > 0)); then
  echo "Verification failed with ${failures} missing requirement(s)."
  echo "Run ./scripts/ubuntu/setup_ubuntu_22_04.sh and ./scripts/ubuntu/build_ardupilot_gazebo.sh as needed."
  exit 1
fi

echo "Ubuntu simulator deployment environment looks ready."
