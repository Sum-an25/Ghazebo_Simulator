#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "setup_deploy.sh is kept for compatibility."
echo "Running the canonical Ubuntu 22.04 setup helper instead."
echo ""

exec "${SCRIPT_DIR}/setup_ubuntu_22_04.sh"
