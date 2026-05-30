#!/usr/bin/env bash
set -euo pipefail

REQUIRED_PACKAGES=(
  git
  python3
  python3-pip
  python3-venv
  cmake
  g++
  make
  ninja-build
  nodejs
  npm
  pnpm
  libgz-sim8-dev
  rapidjson-dev
  libopencv-dev
  gstreamer1.0-tools
  gstreamer1.0-plugins-base
  gstreamer1.0-plugins-good
  gstreamer1.0-plugins-bad
  gstreamer1.0-plugins-ugly
  libgstreamer1.0-dev
  libgstreamer-plugins-base1.0-dev
)

echo "Ubuntu 22.04 simulator dependency setup"
echo ""

if [[ -r /etc/os-release ]]; then
  # shellcheck disable=SC1091
  source /etc/os-release
  if [[ "${ID:-}" != "ubuntu" || "${VERSION_ID:-}" != "22.04" ]]; then
    echo "Warning: this script is intended for Ubuntu 22.04. Detected ${PRETTY_NAME:-unknown}."
    echo ""
  fi
fi

if ! command -v apt-get >/dev/null 2>&1; then
  echo "apt-get was not found. Run this script on Ubuntu 22.04." >&2
  exit 1
fi

echo "Installing/checking required apt packages:"
printf '  %s\n' "${REQUIRED_PACKAGES[@]}"
echo ""

sudo apt-get update
sudo apt-get install -y "${REQUIRED_PACKAGES[@]}"

if ! command -v pnpm >/dev/null 2>&1 && command -v npm >/dev/null 2>&1; then
  echo ""
  echo "pnpm was not found after apt install. Installing pnpm with npm:"
  sudo npm install -g pnpm
fi

if command -v node >/dev/null 2>&1; then
  NODE_MAJOR="$(node -p "Number(process.versions.node.split('.')[0])" 2>/dev/null || echo 0)"
  if [[ ! "${NODE_MAJOR}" =~ ^[0-9]+$ || "${NODE_MAJOR}" -lt 18 ]]; then
    echo ""
    echo "Warning: detected Node.js $(node --version 2>/dev/null || echo unknown)."
    echo "The React/Vite frontend requires Node.js 18 or newer."
    echo "If Ubuntu apt installed an older Node.js, install a current LTS release before running the frontend."
  fi
fi

echo ""
echo "ArduPilot is not cloned automatically by this script."
echo "Clone upstream ArduPilot separately:"
echo ""
echo "  mkdir -p ~/uav-sim-workspace"
echo "  cd ~/uav-sim-workspace"
echo "  git clone --recurse-submodules https://github.com/ArduPilot/ardupilot.git"
echo "  cd ardupilot"
echo "  git submodule update --init --recursive"
echo ""
echo "ardupilot_gazebo is not cloned automatically by this script."
echo "Clone upstream ardupilot_gazebo separately:"
echo ""
echo "  mkdir -p ~/uav-sim-workspace"
echo "  cd ~/uav-sim-workspace"
echo "  git clone https://github.com/ArduPilot/ardupilot_gazebo.git"
echo ""
echo "Then build the Gazebo plugin:"
echo ""
echo "  ./scripts/ubuntu/build_ardupilot_gazebo.sh"
echo ""
echo "Finally verify deployment prerequisites:"
echo ""
echo "  ./scripts/ubuntu/verify_ubuntu.sh"
