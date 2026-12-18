"""Terraced reactor settlement: 80 m wide, Z up, under 20,000 triangles.

Ground-centred closed meshes; rendering/export belong to the Blender tool.
"""

import math

import bpy


def material(name, colour, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1.0)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = 0.35
    mat.diffuse_color = (*colour, 1.0)
    return mat


def finish(name, mat):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def cylinder(name, location, radius, depth, mat, vertices=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    finish(name, mat)


def box(name, location, dimensions, mat, angle=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    bpy.context.object.dimensions = dimensions
    bpy.context.object.rotation_euler.z = angle
    finish(name, mat)


def terrain(mat):
    # Closed square terrain, with the cooling basin on a flat central shelf.
    count = 40
    vertices = []
    for bottom in (False, True):
        for row in range(count + 1):
            for column in range(count + 1):
                x, y = column / 2 - 10, row / 2 - 10
                ridge = max(0, math.hypot(x, y) - 7)
                height = 0.6 + ridge * (0.5 + 0.2 * math.cos(x * 1.5) * math.sin(y * 1.8))
                vertices.append((x, y, 0 if bottom else height))
    layer = (count + 1) ** 2
    faces = []
    for row in range(count):
        for column in range(count):
            a = row * (count + 1) + column
            quad = (a, a + 1, a + count + 2, a + count + 1)
            faces.append(quad)
            faces.append(tuple(index + layer for index in reversed(quad)))
    boundary = list(range(count + 1))
    boundary += [row * (count + 1) + count for row in range(1, count + 1)]
    boundary += [count * (count + 1) + column for column in range(count - 1, -1, -1)]
    boundary += [row * (count + 1) for row in range(count - 1, 0, -1)]
    for i, a in enumerate(boundary):
        b = boundary[(i + 1) % len(boundary)]
        faces.append((b, a, a + layer, b + layer))
    mesh = bpy.data.meshes.new("basalt_terrain")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("crater_highlands", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)


def build():
    bpy.context.scene.unit_settings.system = "METRIC"
    basalt = material("violet_basalt", (0.09, 0.055, 0.16))
    silver = material("titanium_housing", (0.45, 0.55, 0.65), 0.6)
    teal = material("turquoise_coolant", (0.02, 0.7, 0.63), 0.35)
    navy = material("midnight_towers", (0.025, 0.06, 0.14), 0.4)
    amber = material("amber_windows", (1, 0.4, 0.06), 0.2)
    terrain(basalt)
    cylinder("coolant_reservoir", (0, 0, 0.63), 6.8, 0.12, teal)
    cylinder("lower_terrace", (0, 0, 0.9), 5.5, 0.5, basalt)
    cylinder("terrace_rim", (0, 0, 1.18), 4.2, 0.1, silver)
    cylinder("upper_terrace", (0, 0, 1.4), 3.9, 0.4, basalt)
    cylinder("reactor_base", (0, 0, 1.9), 1.7, 0.6, silver)
    cylinder("reactor_core", (0, 0, 3.3), 0.7, 2.4, teal, 16)
    for i in range(3):
        bpy.ops.mesh.primitive_torus_add(major_segments=40, minor_segments=6, major_radius=1.45, minor_radius=0.13, location=(0, 0, 2.4 + i * 0.9))
        finish(f"containment_ring_{i}", silver)
    for i in range(4):
        angle = i * math.tau / 4
        box(f"containment_pylon_{i}", (1.5 * math.cos(angle), 1.5 * math.sin(angle), 3.2), (0.22, 0.22, 2.8), navy, angle)
    for i in range(9):
        angle = i * math.tau / 9
        x, y = 4.65 * math.cos(angle), 4.65 * math.sin(angle)
        height = 1.6 + (i % 3) * 0.7
        box(f"residential_tower_{i}", (x, y, 1.15 + height / 2), (1, 1.1, height), navy, angle)
        box(f"tower_crown_{i}", (x, y, 1.23 + height), (1.1, 1.2, 0.16), silver, angle)
        for floor in range(3):
            box(f"window_band_{i}_{floor}", (x, y, 1.55 + floor * 0.45), (1.035, 1.135, 0.12), amber, angle)
    for i in range(4):
        angle = math.pi / 4 + i * math.pi / 2
        box(f"radial_bridge_{i}", (5.8 * math.cos(angle), 5.8 * math.sin(angle), 1.25), (4, 0.65, 0.2), silver, angle)
        cylinder(f"bridge_pier_{i}", (6.8 * math.cos(angle), 6.8 * math.sin(angle), 0.85), 0.24, 0.5, navy, 8)
    for i in range(7):
        angle = i * math.tau / 7
        bpy.ops.mesh.primitive_cone_add(vertices=5, radius1=0.65, radius2=0.12, depth=1.2, location=(7.25 * math.cos(angle), 7.25 * math.sin(angle), 1.2))
        finish(f"crater_crystal_{i}", basalt)
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            for vertex in obj.data.vertices:
                vertex.co *= 4
