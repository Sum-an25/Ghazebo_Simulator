#!/usr/bin/env bash
set -euo pipefail

usage() {
  cat <<'EOF'
Usage:
  start_sitl_with_gcs.sh --frame quad|hexa|octa|y6 [options]

Options:
  --frame FRAME            Required. ArduCopter frame: quad, hexa, octa, or y6.
  --qgc-ip IP              Optional QGroundControl target IP.
  --qgc-port PORT          Optional QGroundControl UDP port. Default: 14550.
  --herelink-ip IP         Optional Herelink target IP.
  --herelink-port PORT     Optional Herelink UDP port. Default: 14550.
  --wipe                   Optional. Reset SITL state.
  -h, --help               Show this help.
EOF
}

ARDUPILOT_DIR="${ARDUPILOT_DIR:-${HOME}/uav-sim-workspace/ardupilot}"
SIM_VEHICLE="${ARDUPILOT_DIR}/Tools/autotest/sim_vehicle.py"

FRAME=""
QGC_IP=""
QGC_PORT="14550"
HERELINK_IP=""
HERELINK_PORT="14550"
WIPE=false

while [[ $# -gt 0 ]]; do
  case "$1" in
    --frame)
      FRAME="${2:-}"
      shift 2
      ;;
    --qgc-ip)
      QGC_IP="${2:-}"
      shift 2
      ;;
    --qgc-port)
      QGC_PORT="${2:-}"
      shift 2
      ;;
    --herelink-ip)
      HERELINK_IP="${2:-}"
      shift 2
      ;;
    --herelink-port)
      HERELINK_PORT="${2:-}"
      shift 2
      ;;
    --wipe)
      WIPE=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

case "${FRAME}" in
  quad|hexa|octa|y6)
    ;;
  "")
    echo "--frame is required." >&2
    usage >&2
    exit 1
    ;;
  *)
    echo "Unsupported frame: ${FRAME}" >&2
    echo "Supported frames: quad, hexa, octa, y6" >&2
    exit 1
    ;;
esac

if [[ ! "${QGC_PORT}" =~ ^[0-9]+$ || ! "${HERELINK_PORT}" =~ ^[0-9]+$ ]]; then
  echo "UDP ports must be numeric." >&2
  exit 1
fi

if [[ ! -f "${SIM_VEHICLE}" ]]; then
  echo "sim_vehicle.py was not found at: ${SIM_VEHICLE}" >&2
  echo "Set ARDUPILOT_DIR or clone ArduPilot into ~/uav-sim-workspace/ardupilot." >&2
  exit 1
fi

cmd=(python3 "${SIM_VEHICLE}" -v ArduCopter -f "${FRAME}" --console --map)

if [[ -n "${QGC_IP}" ]]; then
  cmd+=(--out "udp:${QGC_IP}:${QGC_PORT}")
fi

if [[ -n "${HERELINK_IP}" ]]; then
  cmd+=(--out "udp:${HERELINK_IP}:${HERELINK_PORT}")
fi

if [[ "${WIPE}" == true ]]; then
  cmd+=(--wipe)
fi

cd "${ARDUPILOT_DIR}"

echo "Launching ArduPilot SITL with GCS forwarding"
echo "ArduPilot directory: ${ARDUPILOT_DIR}"
echo "Vehicle: ArduCopter"
echo "Frame: ${FRAME}"
echo "Console: enabled"
echo "Map: enabled"

if [[ -n "${QGC_IP}" ]]; then
  echo "QGroundControl MAVLink out: udp:${QGC_IP}:${QGC_PORT}"
else
  echo "QGroundControl MAVLink out: not configured"
fi

if [[ -n "${HERELINK_IP}" ]]; then
  echo "Herelink MAVLink out: udp:${HERELINK_IP}:${HERELINK_PORT}"
else
  echo "Herelink MAVLink out: not configured"
fi

if [[ "${WIPE}" == true ]]; then
  echo "Wipe: enabled"
fi

cat <<'EOF'

Herelink connection checklist:
  1. Connect PC and Herelink to same Wi-Fi.
  2. Find Herelink IP.
  3. Run script with --herelink-ip.
  4. Open QGC/Solex on Herelink.
  5. Confirm heartbeat.

Troubleshooting:
  - firewall: allow inbound/outbound MAVLink UDP traffic.
  - wrong IP: confirm the target device IP before launch.
  - different Wi-Fi subnet: keep simulator PC and GCS on reachable networks.
  - wrong UDP port: confirm QGC/Herelink is listening on the configured port.
  - QGC already connected to another vehicle: disconnect stale links before testing.

EOF

echo "Command: ${cmd[*]}"
echo ""

exec "${cmd[@]}"

