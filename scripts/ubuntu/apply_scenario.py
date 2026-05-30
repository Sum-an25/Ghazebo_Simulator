#!/usr/bin/env python3
"""Apply simulation-only training scenario parameters to a running SITL vehicle."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]
SCENARIO_FILE = REPO_ROOT / "config" / "scenarios.yaml"
yaml = None
mavutil = None


def require_yaml():
    global yaml
    if yaml is None:
        try:
            import yaml as yaml_module
        except ImportError as exc:  # pragma: no cover
            raise SystemExit("PyYAML is required. Install it with: python3 -m pip install pyyaml") from exc
        yaml = yaml_module
    return yaml


def require_mavutil():
    global mavutil
    if mavutil is None:
        try:
            from pymavlink import mavutil as mavutil_module
        except ImportError as exc:  # pragma: no cover
            raise SystemExit("pymavlink is required. Install it with: python3 -m pip install pymavlink") from exc
        mavutil = mavutil_module
    return mavutil


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Apply a simulation-only training scenario to SITL.")
    parser.add_argument("--scenario", required=True, help="Scenario id from config/scenarios.yaml.")
    parser.add_argument(
        "--connect",
        default="udp:127.0.0.1:14550",
        help="MAVLink connection string. Default: udp:127.0.0.1:14550",
    )
    parser.add_argument("--timeout", type=float, default=30.0, help="Timeout in seconds.")
    parser.add_argument("--list", action="store_true", help="List available scenarios and exit.")
    return parser.parse_args()


def load_scenarios() -> list[dict[str, Any]]:
    yaml_module = require_yaml()
    document = yaml_module.safe_load(SCENARIO_FILE.read_text(encoding="utf-8")) or {}
    scenarios = document.get("scenarios", [])
    if not isinstance(scenarios, list):
        raise ValueError("config/scenarios.yaml must contain a scenarios list.")
    return [scenario for scenario in scenarios if isinstance(scenario, dict)]


def find_scenario(scenarios: list[dict[str, Any]], scenario_id: str) -> dict[str, Any]:
    for scenario in scenarios:
        if scenario.get("id") == scenario_id:
            return scenario
    available = ", ".join(str(scenario.get("id")) for scenario in scenarios)
    raise KeyError(f"Unknown scenario '{scenario_id}'. Available: {available}")


def set_parameter(master: mavutil.mavfile, name: str, value: float, timeout: float) -> None:
    master.mav.param_set_send(
        master.target_system,
        master.target_component,
        name.encode("ascii"),
        float(value),
        mavutil.mavlink.MAV_PARAM_TYPE_REAL32,
    )

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        message = master.recv_match(type="PARAM_VALUE", blocking=True, timeout=1)
        if message is None:
            continue
        param_id = message.param_id
        if isinstance(param_id, bytes):
            param_id = param_id.decode("ascii", errors="ignore")
        if param_id.strip("\x00") == name:
            print(f"  {name} = {message.param_value}")
            return

    raise TimeoutError(f"Timed out waiting for PARAM_VALUE confirmation for {name}")


def print_scenario_summary(scenario: dict[str, Any]) -> None:
    print(f"Scenario: {scenario['id']}")
    print(f"Title: {scenario.get('title', scenario['id'])}")
    print(f"Objective: {scenario.get('objective', '')}")
    print("")
    print("MAVLink/MAVProxy commands:")
    for command in scenario.get("mavlink_commands", []):
        print(f"  {command}")
    print("")
    print("Expected trainee action:")
    for action in scenario.get("expected_trainee_action", []):
        print(f"  - {action}")
    print("")
    print("Reset command guidance:")
    for step in scenario.get("reset_steps", []):
        print(f"  {step}")


def main() -> int:
    args = parse_args()

    try:
        scenarios = load_scenarios()
        if args.list:
            for scenario in scenarios:
                print(f"{scenario.get('id')}: {scenario.get('title', scenario.get('name', ''))}")
            return 0

        scenario = find_scenario(scenarios, args.scenario)
        mavutil_module = require_mavutil()
        parameters = scenario.get("simulator_parameters", {})
        if not isinstance(parameters, dict):
            raise ValueError("Scenario simulator_parameters must be a mapping.")

        print("SIMULATION ONLY: do not use this script on real aircraft.")
        print_scenario_summary(scenario)
        print("")
        print(f"Connecting to {args.connect}...")
        master = mavutil_module.mavlink_connection(args.connect)

        print("Waiting for heartbeat...")
        master.wait_heartbeat(timeout=args.timeout)
        print(f"Heartbeat from system {master.target_system}, component {master.target_component}")
        print("")
        print("Applying scenario parameters:")

        if not parameters:
            print("  No parameter changes defined.")
        else:
            for name, value in parameters.items():
                set_parameter(master, str(name), float(value), args.timeout)

        print("")
        print("Changed parameters:")
        for name, value in parameters.items():
            print(f"  param set {name} {value}")

        print("")
        print("Reset command:")
        print(f"  Review reset_steps for '{scenario['id']}' in config/scenarios.yaml")
        for step in scenario.get("reset_steps", []):
            print(f"  {step}")
        return 0
    except Exception as exc:
        print(f"Failed to apply scenario: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
