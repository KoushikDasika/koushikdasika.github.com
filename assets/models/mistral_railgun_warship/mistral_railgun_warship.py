"""Charging railgun warship; metres, Z up; 500,000 triangle ceiling.

Nominal envelope 90 x 44 x 22 m. Static charged state, not a firing beam.
"""
import math
import bpy
import bmesh


def material(name, colour, metallic=0.0, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*colour, 1)
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = 0.32
    shader.inputs['Emission Color'].default_value = (*colour, 1)
    shader.inputs['Emission Strength'].default_value = emission
    return mat


def finish(name, mat):
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def box(name, xyz, size, mat, bevel=0.18):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz)
    bpy.context.object.dimensions = size
    obj = finish(name, mat)
    if bevel:
        mod = obj.modifiers.new('machined_edges', 'BEVEL')
        mod.width = bevel
        mod.segments = 3
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return obj


def cylinder(name, xyz, radius, depth, mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=depth,
                                     location=xyz, rotation=(0, math.pi / 2, 0))
    return finish(name, mat)


def ring(name, xyz, radius, thickness, mat):
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=12,
                                   major_radius=radius, minor_radius=thickness,
                                   location=xyz, rotation=(0, math.pi / 2, 0))
    return finish(name, mat)


def hull(name, stations, mat):
    # Each station is x, half-width, bottom and top; closed chamfered octagons.
    vertices = []
    for x, w, low, high in stations:
        vertices.extend((x, y, z) for y, z in (
            (-w * .7, low), (w * .7, low), (w, low + 1.5),
            (w, high - 1.5), (w * .7, high), (-w * .7, high),
            (-w, high - 1.5), (-w, low + 1.5)))
    faces = [tuple(range(7, -1, -1))]
    for i in range(len(stations) - 1):
        for j in range(8):
            a = i * 8 + j
            b = i * 8 + (j + 1) % 8
            faces.append((a, b, b + 8, a + 8))
    faces.append(tuple(range(len(vertices) - 8, len(vertices))))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def build():
    bpy.context.scene.unit_settings.system = 'METRIC'
    dark = material('titanium_frame', (.035, .055, .085), .8)
    armor = material('blue_grey_armor', (.16, .24, .32), .7)
    ceramic = material('ivory_ceramic', (.68, .76, .8), .35)
    copper = material('copper_conductors', (.65, .24, .075), .8)
    glass = material('bridge_glass', (.015, .055, .085), .55)
    cyan = material('cyan_charging_plasma', (.015, .8, 1), .2, 7)
    blue = material('blue_engine_plasma', (.08, .3, 1), .1, 5)
    amber = material('amber_warning', (1, .22, .015), .1, 4)

    hull('armored_keel', [(-40, 8, 2, 10), (-30, 13, 0, 12),
                         (-5, 11, 1, 12), (18, 4, 4, 10)], dark)
    hull('upper_carapace', [(-37, 7, 9, 13), (-27, 11, 9, 16),
                            (-7, 8, 9, 15), (14, 3, 8, 12)], armor)
    for side in (-1, 1):
        # Swept outriggers and separate engine nacelles give a warship silhouette.
        box('outrigger_pylon', (-22, side * 13, 7), (23, 13, 3), dark)
        nacelle = hull('engine_nacelle', [(-42, 4, 3, 11), (-31, 5, 2, 13),
                                          (-8, 3, 5, 11)], armor)
        nacelle.location.y = side * 17
        cylinder('engine_shroud', (-42, side * 17, 7), 3.5, 4, dark)
        cylinder('engine_copper_lip', (-44, side * 17, 7), 2.8, .8, copper)
        cylinder('engine_core', (-44.5, side * 17, 7), 2.2, .3, blue)
        for x in (-31, -24, -17):
            box('nacelle_armor', (x, side * 17, 12), (5, 6, 1.2), ceramic)
            box('hazard_strip', (x, side * 20, 10), (2.5, .3, .5), amber, .08)
        for x in (-29, -21, -13, -5):
            box('deck_armor', (x, side * 6.5, 14), (6, 3, 1.2), ceramic)
            box('radiator', (x, side * 10, 11), (4, 1.3, 2), dark)
            for offset in (-1.2, 0, 1.2):
                box('radiator_fin', (x + offset, side * 11, 11), (.3, 2, 2.8), copper, .06)
        # Long separated rails frame a visible suspended charge.
        box('rail_spine', (20, side * 4, 11), (50, 2.2, 3), dark)
        box('rail_armor', (20, side * 4.7, 12.2), (49, 1.2, 1.2), ceramic)
        box('live_rail', (21, side * 2.8, 11.5), (46, .4, .7), cyan, .1)
        for x in (3, 10, 17, 24, 31, 38, 43):
            box('capacitor', (x, side * 5.4, 10.8), (3, 1, 2.4), copper)
            box('charge_indicator', (x, side * 6, 11.2), (1.8, .2, 1), cyan, .05)
    box('gun_breech', (0, 0, 10), (10, 13, 6), armor)
    cylinder('breech_reactor', (5, 0, 11.5), 2, 3, cyan)
    for x, radius in ((12, 2.1), (21, 2.0), (30, 1.8), (39, 1.6)):
        ring('accelerator_collar', (x, 0, 11.5), radius + .35, .28, copper)
        ring('charging_halo', (x + .15, 0, 11.5), radius, .14, cyan)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1,
                                       location=(37, 0, 11.5))
    bpy.context.object.scale = (3.5, .8, .8)
    finish('contained_charge', cyan)
    # Bridge above the aft deck, with a narrow panoramic window.
    box('bridge_plinth', (-23, 0, 16), (13, 8, 5), dark)
    box('bridge_crown', (-22, 0, 19), (12, 9, 3), ceramic)
    box('bridge_window', (-15.85, 0, 19), (.35, 7.5, 1.2), glass, .08)
    box('bridge_status', (-15.6, 0, 18.3), (.2, 7, .15), cyan, .04)
    box('sensor_mast', (-27, 0, 20), (1, 1, 4), dark)
    box('sensor_array', (-27, 0, 21.5), (3, 7, .7), ceramic)

    # Apply nacelle translations and group by material for compact gate reports.
    for mat in (dark, armor, ceramic, copper, glass, cyan, blue, amber):
        bpy.ops.object.select_all(action='DESELECT')
        objects = [o for o in bpy.context.scene.objects
                   if o.type == 'MESH' and o.data.materials[0] == mat]
        for obj in objects:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        bpy.ops.object.join()
        bpy.context.object.name = mat.name
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
