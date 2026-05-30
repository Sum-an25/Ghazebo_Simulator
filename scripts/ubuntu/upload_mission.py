#!/usr/bin/env python3
"""Upload a QGC WPL 110 mission to ArduPilot SITL using pymavlink."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

try:
    from pymavlink import mavutil
except ImportError as exc:  # pragma: no cover - friendly CLI failure
    raise SystemExit(
        "pymavlink is required. Install it with: python3 -m pip install pymavlink"
    ) from exc


MISSION_ACK_ACCEPTED = 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Upload a QGC WPL 110 mission over MAVLink.")
    parser.add_argument("--mission", required=True, help="Path to .waypoints mission file.")
    parser.add_argument(
        "--connect",
        default="udp:127.0.0.1:14550",
        help="MAVLink connection string. Default: udp:127.0.0.1:14550",
    )
    parser.add_argument("--timeout", type=float, default=30.0, help="Timeout in seconds.")
    parser.add_argument(
        "--arm-and-start",
        action="store_true",
        help="Arm and switch to AUTO after upload. Disabled by default.",
    )
    return parser.parse_args()


def read_qgc_wpl(path: Path) -> list[mavutil.mavlink.MAVLink_mission_item_message]:
    if not path.exists():
        raise FileNotFoundError(f"Mission file not found: {path}")

    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "QGC WPL 110":
        raise ValueError("Mission file must start with 'QGC WPL 110'.")

    items: list[mavutil.mavlink.MAVLink_mission_item_message] = []
    for line_number, line in enumerate(lines[1:], start=2):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        parts = stripped.split()
        if len(parts) != 12:
            raise ValueError(f"Invalid waypoint line {line_number}: expected 12 fields.")

        seq = int(parts[0])
        current = int(parts[1])
        frame = int(parts[2])
        command = int(parts[3])
        param1 = float(parts[4])
        param2 = float(parts[5])
        param3 = float(parts[6])
        param4 = float(parts[7])
        x = float(parts[8])
        y = float(parts[9])
        z = float(parts[10])
        autocontinue = int(parts[11])

        items.append(
            mavutil.mavlink.MAVLink_mission_item_message(
                target_system=0,
                target_component=0,
                seq=seq,
                frame=frame,
                command=command,
                current=current,
                autocontinue=autocontinue,
                param1=param1,
                param2=param2,
                param3=param3,
                param4=param4,
                x=x,
                y=y,
                z=z,
            )
        )

    if not items:
        raise ValueError("Mission contains no waypoint items.")

    for expected_seq, item in enumerate(items):
        if item.seq != expected_seq:
            raise ValueError(f"Mission sequence mismatch: expected {expected_seq}, got {item.seq}.")

    return items


def wait_match(master: mavutil.mavfile, message_type: str, timeout: float):
    message = master.recv_match(type=message_type, blocking=True, timeout=timeout)
    if message is None:
        raise TimeoutError(f"Timed out waiting for {message_type}.")
    return message


def clear_mission(master: mavutil.mavfile, timeout: float) -> None:
    print("Clearing existing mission...")
    master.mav.mission_clear_all_send(master.target_system, master.target_component)

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        message = master.recv_match(type=["MISSION_ACK", "MISSION_COUNT"], blocking=True, timeout=1)
        if message is None:
            continue
        if message.get_type() == "MISSION_ACK":
            print(f"Clear mission ACK type: {message.type}")
            return

    raise TimeoutError("Timed out waiting for mission clear ACK.")


def upload_mission(
    master: mavutil.mavfile,
    mission_items: list[mavutil.mavlink.MAVLink_mission_item_message],
    timeout: float,
) -> None:
    print(f"Uploading mission count: {len(mission_items)}")
    master.mav.mission_count_send(master.target_system, master.target_component, len(mission_items))

    sent: set[int] = set()
    deadline = time.monotonic() + timeout

    while len(sent) < len(mission_items):
        if time.monotonic() > deadline:
            missing = sorted(set(range(len(mission_items))) - sent)
            raise TimeoutError(f"Timed out waiting for mission requests. Missing: {missing}")

        request = master.recv_match(
            type=["MISSION_REQUEST", "MISSION_REQUEST_INT"],
            blocking=True,
            timeout=1,
        )
        if request is None:
            continue

        seq = int(request.seq)
        if seq < 0 or seq >= len(mission_items):
            raise ValueError(f"Vehicle requested invalid mission sequence: {seq}")

        item = mission_items[seq]
        if request.get_type() == "MISSION_REQUEST_INT":
            mission_item_int = mavutil.mavlink.MAVLink_mission_item_int_message(
                target_system=master.target_system,
                target_component=master.target_component,
                seq=item.seq,
                frame=item.frame,
                command=item.command,
                current=item.current,
                autocontinue=item.autocontinue,
                param1=item.param1,
                param2=item.param2,
                param3=item.param3,
                param4=item.param4,
                x=int(round(item.x * 1e7)),
                y=int(round(item.y * 1e7)),
                z=item.z,
            )
            master.mav.send(mission_item_int)
        else:
            item.target_system = master.target_system
            item.target_component = master.target_component
            master.mav.send(item)
        sent.add(seq)
        print(f"Sent mission item {seq + 1}/{len(mission_items)}")

    ack = wait_match(master, "MISSION_ACK", timeout)
    print(f"Mission upload ACK type: {ack.type}")
    if int(ack.type) != MISSION_ACK_ACCEPTED:
        raise RuntimeError(f"Mission upload was not accepted. ACK type: {ack.type}")


def request_mission_count(master: mavutil.mavfile, timeout: float) -> int:
    master.mav.mission_request_list_send(master.target_system, master.target_component)
    count = wait_match(master, "MISSION_COUNT", timeout)
    return int(count.count)


def arm_and_start(master: mavutil.mavfile, timeout: float) -> None:
    print("Arming vehicle because --arm-and-start was provided...")
    master.arducopter_arm()
    master.motors_armed_wait()

    print("Switching to AUTO mode...")
    mode_id = master.mode_mapping().get("AUTO")
    if mode_id is None:
        raise RuntimeError("AUTO mode is not available in vehicle mode mapping.")
    master.set_mode(mode_id)

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        heartbeat = master.recv_match(type="HEARTBEAT", blocking=True, timeout=1)
        if heartbeat is None:
            continue
        if mavutil.mode_string_v10(heartbeat) == "AUTO":
            print("Vehicle is in AUTO mode.")
            return

    raise TimeoutError("Timed out waiting for AUTO mode.")


def main() -> int:
    args = parse_args()
    mission_path = Path(args.mission)

    try:
        mission_items = read_qgc_wpl(mission_path)
        print(f"Loaded mission: {mission_path}")
        print(f"Mission count: {len(mission_items)}")

        print(f"Connecting to {args.connect}...")
        master = mavutil.mavlink_connection(args.connect)

        print("Waiting for heartbeat...")
        master.wait_heartbeat(timeout=args.timeout)
        print(f"Heartbeat from system {master.target_system}, component {master.target_component}")

        clear_mission(master, args.timeout)
        upload_mission(master, mission_items, args.timeout)
        uploaded_count = request_mission_count(master, args.timeout)
        print(f"Mission count on vehicle: {uploaded_count}")

        if args.arm_and_start:
            arm_and_start(master, args.timeout)
        else:
            print("Upload complete. Vehicle was not armed.")
            print("Arm and switch to AUTO from QGroundControl or MAVProxy to start the mission.")

        return 0
    except Exception as exc:
        print(f"Mission upload failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
