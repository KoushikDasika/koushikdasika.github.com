"""Orbital transit gate: 48 m across, ground-centred, budget 5,000 triangles."""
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


def build():
    bpy.context.scene.unit_settings.system = 'METRIC'
    dark = material('navy_alloy', (0.025, 0.06, 0.12))
    silver = material('silver_structure', (0.5, 0.62, 0.7))
    cyan = material('cyan_transit_lights', (0.02, 0.8, 0.9))
    box('landing_island', (0, 0, 1), (48, 40, 2), dark)
    box('arrival_causeway', (0, -8, 2.3), (10, 23, 0.6), silver)
    for i, x in enumerate((-12, 12)):
        box(f'gate_pier_{i}', (x, 4, 8), (4, 7, 12), silver)
    for i, (radius, thickness, mat) in enumerate(((13, 1, silver), (11.5, 0.3, cyan))):
        bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=8, major_radius=radius, minor_radius=thickness, location=(0, 4, 18), rotation=(math.pi / 2, 0, 0))
        finish(f'transit_ring_{i}', mat)
    for i in range(8):
        box(f'runway_marker_{i}', (-3 if i % 2 else 3, -16 + (i // 2) * 4, 2.7), (0.5, 2, 0.3), cyan)
    for i, x in enumerate((-19, 19)):
        box(f'control_tower_{i}', (x, 8, 6), (5, 5, 8), dark)
        box(f'control_window_{i}', (x, 5.4, 8), (4, 0.2, 2), cyan)
