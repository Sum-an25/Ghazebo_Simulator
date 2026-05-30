#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "run_sitl.sh is kept for compatibility."
echo "Running the canonical macOS SITL launcher instead."
echo ""

exec "${SCRIPT_DIR}/start_sitl_mac.sh"
