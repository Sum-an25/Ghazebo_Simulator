# Gazebo Model Guide

This repository contains the project-owned custom multicopter model at `models/custom_quad/`.

## Model Goals

- Work with Gazebo Harmonic.
- Integrate with ArduPilot SITL through `ardupilot_gazebo`.
- Represent the target multicopter frame, mass, inertia, motors, propellers, sensors, and visual geometry.
- Remain independent of upstream ArduPilot and upstream `ardupilot_gazebo` source trees.

## Files

- `models/custom_quad/model.config`: Gazebo model metadata.
- `models/custom_quad/model.sdf`: SDF model with base link, arms, motors, rotors, IMU, GPS, simple collisions, fallback primitive visuals, and an ArduPilot Gazebo plugin block for validation.
- `models/custom_quad/meshes/`: Generated GLB visual meshes from `tools/blender/create_custom_quad_model.py`.

## Known Limitations

- Validate inertia and thrust model.
- Generate GLB meshes before final visual review.
- Validate plugin motor mapping against the upstream Iris model on Ubuntu.
- Add model tests or Gazebo launch checks.
