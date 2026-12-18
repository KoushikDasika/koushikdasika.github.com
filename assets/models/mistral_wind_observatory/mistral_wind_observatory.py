"""mistral_wind_observatory: one asset, built by build() from an empty scene.

The script is the model. The blender tool runs it fresh, in a factory-empty
Blender, before every action, so there is no .blend to go stale. It must
not render, export, save a .blend, or read files outside its own folder:
the tool's actions do those.

Conventions the tool checks, and the Godot side relies on:
  * units are metres and Z is up; the front faces -Y (Blender's front view);
  * the origin is on the ground at the centre of the base (z = 0 there);
  * every mesh has a named material with a base colour;
  * transforms are applied: build the geometry at its real size, leave each
    object's scale 1 and rotation 0.
"""

import math

import bpy


def material(name, colour, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1.0)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = 0.32
    mat.diffuse_color = (*colour, 1.0)
    return mat


def finish(name, mat):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def build():
    bpy.context.scene.unit_settings.system = "METRIC"
    stone = material("midnight_ceramic", (0.025, 0.08, 0.12))
    brass = material("warm_brass", (0.75, 0.38, 0.08), 0.65)
    coral = material("coral_enamel", (0.8, 0.12, 0.055))
    jade = material("jade_enamel", (0.035, 0.5, 0.4))

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.2, depth=0.24, location=(0, 0, 0.12))
    finish("observatory_plinth", stone)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.18, depth=1.7, location=(0, 0, 1.09))
    finish("brass_spindle", brass)

    # Three nested orbital hoops, each in a different plane.
    for index, (radius, rotation, mat) in enumerate([
        (1.0, (math.pi / 2, 0.25, 0.2), brass),
        (0.82, (0.55, math.pi / 2, -0.35), jade),
        (0.63, (1.1, 0.4, -0.8), coral),
    ]):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=48, minor_segments=8,
            major_radius=radius, minor_radius=0.045,
            location=(0, 0, 1.65), rotation=rotation,
        )
        finish(f"orbital_hoop_{index}", mat)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.3, location=(0, 0, 1.65))
    finish("faceted_sun", coral)
    for index in range(5):
        angle = math.tau * index / 5
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=1, radius=0.105,
            location=(0.98 * math.cos(angle), 0.98 * math.sin(angle), 0.36),
        )
        finish(f"five_markers_{index}", brass)
