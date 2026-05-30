#!/usr/bin/env bash
set -euo pipefail

ARDUPILOT_GAZEBO_DIR="${ARDUPILOT_GAZEBO_DIR:-${HOME}/uav-sim-workspace/ardupilot_gazebo}"
BUILD_DIR="${ARDUPILOT_GAZEBO_DIR}/build"

if [[ ! -d "${ARDUPILOT_GAZEBO_DIR}" ]]; then
  echo "ARDUPILOT_GAZEBO_DIR does not exist: ${ARDUPILOT_GAZEBO_DIR}" >&2
  echo "Clone upstream ardupilot_gazebo into ~/uav-sim-workspace/ardupilot_gazebo or set ARDUPILOT_GAZEBO_DIR." >&2
  exit 1
fi

export GZ_VERSION=harmonic

echo "Building ardupilot_gazebo"
echo "Source: ${ARDUPILOT_GAZEBO_DIR}"
echo "Build:  ${BUILD_DIR}"
echo "GZ_VERSION=${GZ_VERSION}"
echo ""

mkdir -p "${BUILD_DIR}"
cd "${BUILD_DIR}"

cmake ..
make -j"$(nproc)"

