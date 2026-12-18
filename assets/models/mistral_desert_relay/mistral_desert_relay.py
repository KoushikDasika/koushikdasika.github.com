"""Desert relay landscape: 80 m across, Z up, under 20,000 triangles.

build() only constructs geometry; the Blender tool renders and exports it.
"""

import math

import bpy


def material(name, colour, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*colour, 1.0)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = 0.4
    mat.diffuse_color = (*colour, 1.0)
    return mat


def finish(name, mat):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def box(name, location, dimensions, mat, angle=0, tilt=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    bpy.context.object.dimensions = dimensions
    bpy.context.object.rotation_euler.z = angle
    bpy.context.object.rotation_euler.x = tilt
    return finish(name, mat)


def cylinder(name, location, radius, depth, mat, vertices=12):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    return finish(name, mat)


def terrain(mat):
    # Closed 80 m square after scaling: flat settlement, ridged hinterland.
    count = 40
    vertices = []
    for bottom in (False, True):
        for row in range(count + 1):
            for column in range(count + 1):
                x, y = column / 2 - 10, row / 2 - 10
                radius = math.hypot(x, y)
                ridge = max(0, radius - 6.8)
                height = 0.6 + ridge * (0.45 + 0.18 * math.sin(x * 1.7) * math.cos(y * 1.3))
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
    mesh = bpy.data.meshes.new("regolith_terrain")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("ridged_desert_landscape", mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)


def build():
    bpy.context.scene.unit_settings.system = "METRIC"
    sand = material("ochre_regolith", (0.55, 0.22, 0.08))
    rock = material("red_sandstone", (0.32, 0.09, 0.045))
    white = material("ivory_habitat", (0.75, 0.8, 0.77), 0.25)
    dark = material("graphite_structure", (0.035, 0.065, 0.09), 0.5)
    blue = material("cyan_signal", (0.02, 0.65, 0.8), 0.3)
    solar = material("indigo_solar_cells", (0.04, 0.1, 0.35), 0.5)
    terrain(sand)
    for i, (x, y, height) in enumerate([(-5, 3, 3.2), (-3.5, 4.5, 4.6), (-1.8, 5, 2.7), (5, 3.5, 2.2)]):
        bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=1.4, radius2=0.7, depth=height, location=(x, y, 0.6 + height / 2))
        finish(f"mesa_{i}", rock)
    cylinder("relay_footing", (0, 1, 0.9), 1.5, 0.6, dark)
    cylinder("relay_spire", (0, 1, 3.6), 0.24, 5.4, white)
    for i in range(4):
        cylinder(f"signal_band_{i}", (0, 1, 4.4 + i * 0.5), 0.42, 0.13, blue)
    # A vertical antenna halo, not a dish: open sightlines through the centre.
    bpy.ops.mesh.primitive_torus_add(major_segments=40, minor_segments=6, major_radius=1.5, minor_radius=0.13, location=(0, 1, 6.3), rotation=(math.pi / 2, 0, 0))
    finish("relay_antenna_halo", white)
    for i, x in enumerate([-3.2, 3.2]):
        box(f"habitat_{i}", (x, -0.7, 1.25), (2.7, 2, 1.3), white)
        box(f"window_{i}", (x, -1.72, 1.4), (2.1, 0.06, 0.4), blue)
        box(f"roof_{i}", (x, -0.7, 1.98), (2.9, 2.2, 0.16), dark)
        box(f"walkway_{i}", (x / 2, -0.7, 0.85), (3.2, 0.65, 0.18), dark)
    for i in range(4):
        x = -4.5 + i * 3
        cylinder(f"solar_stalk_{i}", (x, -4, 1.1), 0.1, 1, dark)
        box(f"solar_panel_{i}", (x, -4, 1.65), (2.2, 1.35, 0.12), solar, tilt=0.35)
        for j in range(3):
            box(f"panel_contact_{i}_{j}", (x - 0.7 + j * 0.7, -4, 1.72), (0.035, 1.1, 0.04), white, tilt=0.35)
    for i in range(6):
        box(f"landing_guide_{i}", (-1 + (i % 2) * 2, -2.7 - (i // 2) * 1.1, 0.64), (0.25, 0.55, 0.08), blue)
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            for vertex in obj.data.vertices:
                vertex.co *= 4
