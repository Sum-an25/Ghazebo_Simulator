#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "setup_dev.sh is kept for compatibility."
echo "Running the canonical macOS setup helper instead."
echo ""

exec "${SCRIPT_DIR}/setup_mac.sh"
