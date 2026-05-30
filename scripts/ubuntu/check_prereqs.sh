#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "check_prereqs.sh is kept for compatibility."
echo "Running the canonical Ubuntu verifier instead."
echo ""

exec "${SCRIPT_DIR}/verify_ubuntu.sh"
