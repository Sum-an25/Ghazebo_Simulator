#!/usr/bin/env python3
"""Generate low-poly GLB mesh assets for the custom Gazebo quadcopter.

Run with:
    blender --background --python tools/blender/create_custom_quad_model.py

Coordinate system and scale:
    - Units are meters.
    - X points forward.
    - Y points left.
    - Z points up.
    - The vehicle center of gravity is treated as the scene origin (0, 0, 0).
    - Unique vehicle parts are modeled in vehicle coordinates around the CG.
    - Reusable parts such as motor and propeller meshes are centered on their
      local mounting point so Gazebo/SDF can instance them at each rotor.

The output is intentionally low-poly for real-time Gazebo simulation. These
meshes are visual assets only; collision and inertia should be defined in SDF.
"""

from __future__ import annotations

import math
from pathlib import Path

import bpy
from mathutils import Vector


REPO_ROOT = Path(__file__).resolve().parents[2]
MESH_DIR = REPO_ROOT / "models" / "custom_quad" / "meshes"

ARM_LENGTH = 0.44
ARM_RADIUS = 0.018
MOTOR_XY = 0.34
MOTOR_Z = 0.02
BODY_SIZE = (0.34, 0.26, 0.10)
PROPELLER_RADIUS = 0.145


def log(message: str) -> None:
    print(f"[custom_quad_model] {message}")


def reset_scene() -> None:
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete()
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.scale_length = 1.0


def create_material(name: str, color: tuple[float, float, float, float]) -> bpy.types.Material:
    material = bpy.data.materials.new(name)
    material.diffuse_color = color
    return material


def assign_material(obj: bpy.types.Object, material: bpy.types.Material) -> None:
    obj.data.materials.append(material)


def export_scene(file_name: str) -> None:
    MESH_DIR.mkdir(parents=True, exist_ok=True)
    output = MESH_DIR / file_name
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(
        filepath=str(output),
        export_format="GLB",
        use_selection=True,
        export_yup=False,
        export_apply=True,
    )
    log(f"exported {output}")


def set_origin_to_cursor(obj: bpy.types.Object, location: tuple[float, float, float]) -> None:
    bpy.context.scene.cursor.location = location
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR", center="MEDIAN")


def add_beveled_cube(
    name: str,
    location: tuple[float, float, float],
    scale: tuple[float, float, float],
    material: bpy.types.Material,
    bevel: float = 0.02,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        modifier = obj.modifiers.new(name="small_bevel", type="BEVEL")
        modifier.width = bevel
        modifier.segments = 2
        obj.modifiers.new(name="weighted_normals", type="WEIGHTED_NORMAL")
    assign_material(obj, material)
    return obj


def add_cylinder_between(
    name: str,
    start: tuple[float, float, float],
    end: tuple[float, float, float],
    radius: float,
    vertices: int,
    material: bpy.types.Material,
) -> bpy.types.Object:
    start_v = Vector(start)
    end_v = Vector(end)
    midpoint = (start_v + end_v) * 0.5
    direction = end_v - start_v

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices,
        radius=radius,
        depth=direction.length,
        location=midpoint,
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    assign_material(obj, material)
    return obj


def export_body() -> None:
    reset_scene()
    dark = create_material("carbon_dark", (0.025, 0.03, 0.035, 1.0))
    blue = create_material("front_blue", (0.0, 0.28, 0.9, 1.0))
    red = create_material("rear_red", (0.75, 0.05, 0.03, 1.0))

    add_beveled_cube("central_body_shell", (0, 0, 0.03), BODY_SIZE, dark, bevel=0.035)
    add_beveled_cube("front_direction_nose", (0.205, 0, 0.04), (0.12, 0.09, 0.045), blue, bevel=0.018)
    add_beveled_cube("rear_service_panel", (-0.18, 0, 0.035), (0.055, 0.16, 0.035), red, bevel=0.01)

    export_scene("body.glb")


def export_arm(file_name: str, name: str, motor_xy: tuple[float, float]) -> None:
    reset_scene()
    carbon = create_material("carbon_arm", (0.02, 0.025, 0.028, 1.0))
    accent = create_material("arm_end_accent", (0.1, 0.1, 0.1, 1.0))

    x, y = motor_xy
    start = (0.11 * math.copysign(1, x), 0.08 * math.copysign(1, y), 0.02)
    end = (x, y, MOTOR_Z)
    add_cylinder_between(name, start, end, ARM_RADIUS, 16, carbon)
    add_beveled_cube(f"{name}_mount_plate", end, (0.09, 0.09, 0.012), accent, bevel=0.008)

    export_scene(file_name)


def export_motor() -> None:
    reset_scene()
    graphite = create_material("motor_graphite", (0.06, 0.065, 0.07, 1.0))
    metal = create_material("motor_metal", (0.45, 0.46, 0.47, 1.0))

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.042, depth=0.045, location=(0, 0, 0.025))
    motor = bpy.context.object
    motor.name = "brushless_motor_can"
    assign_material(motor, graphite)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.026, depth=0.012, location=(0, 0, 0.058))
    cap = bpy.context.object
    cap.name = "motor_top_cap"
    assign_material(cap, metal)

    export_scene("motor.glb")


def add_propeller_blade(
    name: str,
    angle: float,
    pitch_angle: float,
    material: bpy.types.Material,
) -> None:
    blade_length = PROPELLER_RADIUS * 0.92
    root_offset = 0.035
    bpy.ops.mesh.primitive_cube_add(size=1, location=(math.cos(angle) * (blade_length / 2), math.sin(angle) * (blade_length / 2), 0))
    blade = bpy.context.object
    blade.name = name
    blade.dimensions = (blade_length, 0.032, 0.006)
    blade.rotation_euler = (math.radians(pitch_angle), 0, angle)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    assign_material(blade, material)
    set_origin_to_cursor(blade, (math.cos(angle) * root_offset, math.sin(angle) * root_offset, 0))


def export_propeller(file_name: str, clockwise: bool) -> None:
    reset_scene()
    material = create_material("propeller_matte_black", (0.015, 0.016, 0.018, 1.0))
    hub_material = create_material("propeller_hub", (0.12, 0.12, 0.13, 1.0))
    pitch = 5 if clockwise else -5

    add_propeller_blade("blade_a", 0, pitch, material)
    add_propeller_blade("blade_b", math.pi, -pitch, material)

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.024, depth=0.014, location=(0, 0, 0.004))
    hub = bpy.context.object
    hub.name = "propeller_hub"
    assign_material(hub, hub_material)

    export_scene(file_name)


def export_landing_gear() -> None:
    reset_scene()
    black = create_material("landing_gear_black", (0.02, 0.022, 0.024, 1.0))

    skid_z = -0.16
    for side_name, y in (("left", 0.13), ("right", -0.13)):
        add_cylinder_between(f"{side_name}_skid", (-0.16, y, skid_z), (0.18, y, skid_z), 0.012, 12, black)
        add_cylinder_between(f"{side_name}_front_strut", (0.12, y, skid_z), (0.07, y * 0.65, -0.02), 0.009, 10, black)
        add_cylinder_between(f"{side_name}_rear_strut", (-0.12, y, skid_z), (-0.07, y * 0.65, -0.02), 0.009, 10, black)

    export_scene("landing_gear.glb")


def export_gps_module() -> None:
    reset_scene()
    shell = create_material("gps_shell", (0.09, 0.095, 0.1, 1.0))
    top = create_material("gps_top", (0.92, 0.92, 0.86, 1.0))

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.045, depth=0.018, location=(0, 0, 0.105))
    puck = bpy.context.object
    puck.name = "gps_puck_body"
    assign_material(puck, shell)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.039, depth=0.004, location=(0, 0, 0.116))
    face = bpy.context.object
    face.name = "gps_puck_top"
    assign_material(face, top)

    add_cylinder_between("gps_short_mast", (0, 0, 0.055), (0, 0, 0.096), 0.008, 12, shell)

    export_scene("gps_module.glb")


def main() -> None:
    log("generating custom quad mesh assets")
    log(f"mesh directory: {MESH_DIR}")

    export_body()
    export_arm("arm_front_left.glb", "front_left_arm", (MOTOR_XY, MOTOR_XY))
    export_arm("arm_front_right.glb", "front_right_arm", (MOTOR_XY, -MOTOR_XY))
    export_arm("arm_rear_left.glb", "rear_left_arm", (-MOTOR_XY, MOTOR_XY))
    export_arm("arm_rear_right.glb", "rear_right_arm", (-MOTOR_XY, -MOTOR_XY))
    export_motor()
    export_propeller("propeller_cw.glb", clockwise=True)
    export_propeller("propeller_ccw.glb", clockwise=False)
    export_landing_gear()
    export_gps_module()

    log("done")


if __name__ == "__main__":
    main()
