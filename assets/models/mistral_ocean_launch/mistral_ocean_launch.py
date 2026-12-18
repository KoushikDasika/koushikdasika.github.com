"""Ocean launch platform: 64 m wide, budget 5,000 triangles, Z up."""
import math
import bpy


def material(name, colour):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour, 1)
    return mat


def finish(name, mat):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def box(name, xyz, size, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz)
    bpy.context.object.dimensions = size
    finish(name, mat)


def cylinder(name, xyz, radius, depth, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth, location=xyz)
    finish(name, mat)


def build():
    bpy.context.scene.unit_settings.system = 'METRIC'
    sea = material('deep_ocean', (0.015, 0.2, 0.35))
    dark = material('platform_alloy', (0.06, 0.09, 0.13))
    white = material('shuttle_ceramic', (0.85, 0.88, 0.9))
    orange = material('launch_safety_amber', (1, 0.4, 0.025))
    box('ocean_tile', (0, 0, 0.5), (64, 56, 1), sea)
    for i, x in enumerate((-12, 12)):
        for j, y in enumerate((-10, 10)):
            cylinder(f'platform_leg_{i}_{j}', (x, y, 4), 2, 6, dark)
    cylinder('launch_deck', (0, 0, 7), 19, 2, dark)
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=6, major_radius=14, minor_radius=0.25, location=(0, 0, 8.2))
    finish('landing_circle', orange)
    cylinder('shuttle_body', (0, 0, 16), 2.8, 14, white)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=2.8, radius2=0, depth=6, location=(0, 0, 26))
    finish('shuttle_nose', white)
    for i in range(4):
        angle = i * math.tau / 4
        cylinder(f'engine_pod_{i}', (3.5 * math.cos(angle), 3.5 * math.sin(angle), 12), 1, 7, orange)
    box('service_tower', (10, 5, 18), (4, 4, 20), dark)
    box('service_arm', (6, 5, 24), (8, 2, 2), orange)
    for i in range(6):
        box(f'wave_crest_{i}', (-22 + i * 8, -22, 1.1), (5, 0.3, 0.2), white)
