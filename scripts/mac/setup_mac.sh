#!/usr/bin/env bash
set -euo pipefail

DEFAULT_ARDUPILOT_DIR="~/uav-sim-workspace/ardupilot"

missing=()

check_command() {
  local name="$1"
  local command_name="$2"

  if command -v "${command_name}" >/dev/null 2>&1; then
    echo "[ok] ${name}: $(command -v "${command_name}")"
  else
    echo "[missing] ${name}"
    missing+=("${command_name}")
  fi
}

echo "Checking macOS development dependencies..."
echo ""

check_command "Homebrew" "brew"
check_command "Python 3" "python3"
check_command "Node.js" "node"
check_command "npm" "npm"
check_command "pnpm" "pnpm"
check_command "git" "git"
check_command "cmake" "cmake"
check_command "ninja" "ninja"

echo ""

if ((${#missing[@]} > 0)); then
  echo "Install missing packages with Homebrew where available:"
  echo ""
  echo "  brew install python node pnpm git cmake ninja"
  echo ""
else
  echo "All required command-line dependencies were found."
  echo ""
fi

if command -v blender >/dev/null 2>&1; then
  echo "[ok] Blender: $(command -v blender)"
else
  echo "[optional] Blender was not found. Install Blender if you need to generate custom_quad GLB meshes on macOS."
fi

if command -v node >/dev/null 2>&1; then
  NODE_MAJOR="$(node -p "Number(process.versions.node.split('.')[0])" 2>/dev/null || echo 0)"
  if [[ ! "${NODE_MAJOR}" =~ ^[0-9]+$ || "${NODE_MAJOR}" -lt 18 ]]; then
    echo "[warning] Node.js $(node --version 2>/dev/null || echo unknown) detected. The React/Vite frontend requires Node.js 18 or newer."
  fi
fi

echo ""

echo "ArduPilot is not installed automatically by this script."
echo "Clone upstream ArduPilot separately:"
echo ""
echo "  mkdir -p ~/uav-sim-workspace"
echo "  cd ~/uav-sim-workspace"
echo "  git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git"
echo "  cd ardupilot"
echo "  git submodule update --init --recursive"
echo ""
echo "Then set ARDUPILOT_DIR if you use a non-default location:"
echo ""
echo "  export ARDUPILOT_DIR=${DEFAULT_ARDUPILOT_DIR}"
echo ""
echo "Run ./scripts/mac/verify_mac.sh after cloning ArduPilot."
