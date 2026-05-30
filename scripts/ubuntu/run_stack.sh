#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "run_stack.sh is kept for compatibility."
echo "Use the canonical full simulator launcher arguments after this script name."
echo ""

exec "${SCRIPT_DIR}/start_full_sim.sh" "$@"
