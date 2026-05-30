#!/usr/bin/env bash
set -euo pipefail

if [[ -f ".env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source ".env"
  set +a
fi

PROJECT_ROOT="${PROJECT_ROOT:-$(pwd)}"
GAZEBO_MODEL_PATH="${GAZEBO_MODEL_PATH:-models}"
GAZEBO_WORLD="${GAZEBO_WORLD:-worlds/training_field.sdf}"

