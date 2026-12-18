"""Polar listening array: 56 m wide, ground-centred, budget 5,000 triangles."""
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
    ice = material('glacier_blue', (0.3, 0.65, 0.8))
    snow = material('snow_ceramic', (0.85, 0.92, 0.95))
    navy = material('polar_alloy', (0.035, 0.07, 0.15))
    orange = material('rescue_orange', (1, 0.22, 0.035))
    box('glacial_shelf', (0, 0, 1), (56, 48, 2), ice)
    box('research_habitat', (0, -10, 4), (16, 8, 4), snow)
    box('observation_window', (0, -14.1, 4.5), (13, 0.2, 1.6), navy)
    box('habitat_roof', (0, -10, 6.3), (17, 9, 0.6), orange)
    for i, x in enumerate((-16, 0, 16)):
        box(f'antenna_pedestal_{i}', (x, 6, 6), (2, 2, 8), navy)
        # Tilted receiving panels with a visible orange feed above each face.
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=1, location=(x, 6, 12))
        bpy.context.object.scale = (6, 2, 6)
        bpy.context.object.rotation_euler.x = -0.4
        finish(f'receiver_{i}', snow)
        box(f'feed_{i}', (x, 2, 12), (0.8, 7, 0.8), orange)
    for i in range(8):
        x = -24 + i * 7
        bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=3, radius2=0.2, depth=5 + i % 3, location=(x, 19, 4.5 + (i % 3) / 2))
        finish(f'ice_spire_{i}', ice)
