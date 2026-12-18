"""A wind-twisted pavilion; build() is the reproducible Blender source.

Metres, Z up, ground-centred origin. Rendering belongs to the Blender tool.
"""

import math

import bpy


def material(name, colour, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1.0)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = 0.38
    mat.diffuse_color = (*colour, 1.0)
    return mat


def finish(name, mat):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def build():
    bpy.context.scene.unit_settings.system = "METRIC"
    stone = material("navy_basalt", (0.025, 0.07, 0.1))
    copper = material("copper_edges", (0.8, 0.32, 0.09), 0.6)
    colours = [
        material("lagoon", (0.025, 0.4, 0.4)),
        material("sea_glass", (0.06, 0.62, 0.48)),
        material("pale_mint", (0.38, 0.8, 0.63)),
    ]
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.35, depth=0.2, location=(0, 0, 0.1))
    finish("pavilion_foundation", stone)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.16, depth=2.8, location=(0, 0, 1.6))
    finish("central_mast", copper)

    # Open square frames made from closed beams: the centre stays visible.
    for level in range(15):
        angle = level * math.pi / 18
        half = 0.86 - level * 0.018
        height = 0.34 + level * 0.175
        for side in range(4):
            theta = angle + side * math.pi / 2
            x, y = -half * math.sin(theta), half * math.cos(theta)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, height))
            obj = bpy.context.object
            obj.dimensions = (half * 2 + 0.1, 0.1, 0.085)
            obj.rotation_euler.z = theta
            finish(f"frame_{level:02d}_beam_{side}", copper if level % 5 == 0 else colours[level // 5])

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.22, location=(0, 0, 3.05))
    finish("copper_finial", copper)
