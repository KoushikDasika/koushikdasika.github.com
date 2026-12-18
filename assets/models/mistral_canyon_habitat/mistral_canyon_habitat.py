"""Elevated canyon settlement: 60 m wide, budget 5,000 triangles, Z up."""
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
    stone = material('canyon_ochre', (0.5, 0.15, 0.07))
    dark = material('bridge_graphite', (0.035, 0.055, 0.085))
    white = material('habitat_porcelain', (0.8, 0.77, 0.65))
    green = material('hydroponic_glass', (0.05, 0.65, 0.4))
    box('canyon_floor', (0, 0, 0.5), (60, 40, 1), stone)
    for side in (-1, 1):
        for i in range(4):
            height = 10 + i * 2
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=8, radius2=5, depth=height, location=(side * 21, -13 + i * 9, 1 + height / 2))
            finish(f'mesa_{side}_{i}', stone)
    for i, y in enumerate((-9, 9)):
        box(f'skybridge_{i}', (0, y, 17), (46, 4, 1.2), dark)
        for edge in (-1, 1):
            box(f'rail_{i}_{edge}', (0, y + edge * 1.9, 18), (46, 0.2, 1), white)
        for j, x in enumerate((-15, -5, 5, 15)):
            box(f'habitat_{i}_{j}', (x, y, 20), (6, 7, 5), white)
            box(f'greenhouse_{i}_{j}', (x, y - 3.6, 20.5), (5, 0.2, 2.5), green)
            box(f'roof_{i}_{j}', (x, y, 22.8), (6.5, 7.5, 0.6), dark)
    box('central_lift', (0, 0, 10), (3, 3, 18), green)
    box('connecting_deck', (0, 0, 17), (4, 18, 1), dark)
