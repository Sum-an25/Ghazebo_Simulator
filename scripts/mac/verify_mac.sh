#!/usr/bin/env bash
set -euo pipefail

ARDUPILOT_DIR="${ARDUPILOT_DIR:-${HOME}/uav-sim-workspace/ardupilot}"
SIM_VEHICLE="${ARDUPILOT_DIR}/Tools/autotest/sim_vehicle.py"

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

check_path() {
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

echo "Verifying macOS simulator development environment..."
echo ""

check_command "git" "git"
check_command "python3" "python3"
check_command "node" "node"
check_command "npm" "npm"
check_command "pnpm" "pnpm"
check_command "cmake" "cmake"
check_command "ninja" "ninja"
check_node_version
check_path "ARDUPILOT_DIR" "${ARDUPILOT_DIR}"
check_file "sim_vehicle.py" "${SIM_VEHICLE}"

if command -v blender >/dev/null 2>&1; then
  echo "[ok] blender: $(command -v blender)"
else
  echo "[optional] blender: not found. Required only for generating custom_quad GLB meshes locally."
fi

echo ""

if ((failures > 0)); then
  echo "Verification failed with ${failures} missing requirement(s)."
  echo "Run ./scripts/mac/setup_mac.sh for setup guidance."
  exit 1
fi

echo "macOS simulator development environment looks ready."
