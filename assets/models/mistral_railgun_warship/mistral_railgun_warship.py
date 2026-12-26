"""Asterion heavy railgun carrier. Metres, Z up; 500,000 triangles maximum.

A 98 m combat hull with capital-ship architecture, not a proprietary ship replica.
Closed armor shells, pressure vessels and conduits are grouped by material.
"""
import math
import bpy
import bmesh
from mathutils import Vector


class Geometry:
    def __init__(self, material):
        self.material = material
        self.vertices = []
        self.faces = []

    def add(self, vertices, faces):
        offset = len(self.vertices)
        self.vertices.extend(vertices)
        self.faces.extend(tuple(offset + i for i in face) for face in faces)

    def shell(self, stations, y=0):
        # Chamfered cross-sections; changing widths/heights creates swept armor.
        vertices = []
        for x, width, low, high in stations:
            c = min((high - low) * .25, width * .3)
            vertices.extend((x, y + a, b) for a, b in (
                (-width + c, low), (width - c, low),
                (width, low + c), (width, high - c),
                (width - c, high), (-width + c, high),
                (-width, high - c), (-width, low + c)))
        faces = [tuple(range(7, -1, -1))]
        for i in range(len(stations) - 1):
            for j in range(8):
                a = i * 8 + j
                b = i * 8 + (j + 1) % 8
                faces.append((a, b, b + 8, a + 8))
        faces.append(tuple(range(len(vertices) - 8, len(vertices))))
        self.add(vertices, faces)

    def box(self, xyz, size):
        x, y, z = xyz
        a, b, c = (v / 2 for v in size)
        self.shell([(x-a, b, z-c, z+c), (x+a, b, z-c, z+c)], y)

    def tube(self, start, end, radius, segments=16):
        a, b = Vector(start), Vector(end)
        axis = (b - a).normalized()
        u = axis.cross(Vector((0, 0, 1)))
        if u.length < .01:
            u = axis.cross(Vector((0, 1, 0)))
        u.normalize()
        v = axis.cross(u)
        vertices = [tuple(p + radius * (u * math.cos(i*math.tau/segments)
                                      + v * math.sin(i*math.tau/segments)))
                    for p in (a, b) for i in range(segments)]
        faces = [tuple(range(segments-1, -1, -1)),
                 tuple(range(segments, 2*segments))]
        faces.extend((i, (i+1) % segments, (i+1) % segments+segments,
                      i+segments) for i in range(segments))
        self.add(vertices, faces)

    def ring(self, xyz, radius, thickness, major=64, minor=12):
        x, y, z = xyz
        vertices = []
        for i in range(major):
            a = i * math.tau / major
            for j in range(minor):
                b = j * math.tau / minor
                r = radius + thickness * math.cos(b)
                vertices.append((x + thickness*math.sin(b),
                                 y + r*math.cos(a), z + r*math.sin(a)))
        faces = []
        for i in range(major):
            for j in range(minor):
                faces.append((i*minor+j, ((i+1) % major)*minor+j,
                              ((i+1) % major)*minor+(j+1) % minor,
                              i*minor+(j+1) % minor))
        self.add(vertices, faces)

    def nozzle(self, x, y, z, radius):
        # Closed annular bell: flared exterior and deeply recessed inner throat.
        profile = [(x+4, radius*.65), (x+2, radius*.8),
                   (x, radius), (x-.4, radius),
                   (x-.4, radius*.84), (x+1.8, radius*.61),
                   (x+3.5, radius*.4), (x+4, radius*.4)]
        n = 96
        vertices = [(a, y+r*math.cos(i*math.tau/n), z+r*math.sin(i*math.tau/n))
                    for a, r in profile for i in range(n)]
        faces = [(j*n+i, j*n+(i+1) % n,
                  ((j+1) % len(profile))*n+(i+1) % n,
                  ((j+1) % len(profile))*n+i)
                 for j in range(len(profile)) for i in range(n)]
        self.add(vertices, faces)

    def finish(self, bevel=0):
        mesh = bpy.data.meshes.new(self.material.name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(self.material.name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(self.material)
        if bevel:
            bpy.context.view_layer.objects.active = obj
            mod = obj.modifiers.new('armor_edge_machining', 'BEVEL')
            mod.width = bevel
            mod.segments = 3
            bpy.ops.object.modifier_apply(modifier=mod.name)
            # Tiny armor fasteners can collapse during beveling; merge only
            # zero-area geometry before the closed-mesh gate inspects it.
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.dissolve_degenerate(bm, dist=.00001, edges=list(bm.edges))
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bm.to_mesh(obj.data)
            bm.free()
            obj.data.update()
        for polygon in obj.data.polygons:
            polygon.use_smooth = len(polygon.vertices) == 4 and not bevel


def material(name, colour, metallic, emission=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*colour, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*colour, 1)
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = .38
    shader.inputs['Emission Color'].default_value = (*colour, 1)
    shader.inputs['Emission Strength'].default_value = emission
    return Geometry(mat)


def build():
    bpy.context.scene.unit_settings.system = 'METRIC'
    frame = material('titanium_frame', (.045, .065, .08), .8)
    armor = material('blue_grey_armor', (.19, .27, .31), .65)
    pale = material('ivory_ceramic', (.58, .65, .65), .4)
    copper = material('copper_conductors', (.5, .22, .08), .8)
    glass = material('bridge_glass', (.025, .12, .16), .6, .4)
    cyan = material('cyan_charging_plasma', (.015, .65, 1), .2, 6)
    blue = material('blue_engine_plasma', (.08, .25, 1), .1, 5)
    amber = material('amber_warning', (1, .26, .025), .2, 3)

    # Deep armored belly and raised aft citadel, narrowing into a split lance.
    frame.shell([(-43, 11, 6, 18), (-33, 18, 0, 22),
                 (-12, 17, 1, 21), (10, 10, 4, 17), (32, 3, 8, 14)])
    armor.shell([(-42, 10, 13, 22), (-32, 15, 13, 25),
                 (-16, 13, 14, 24), (1, 6, 13, 20)])
    for side in (-1, 1):
        frame.shell([(-40, 5, 7, 18), (-28, 8, 5, 20),
                     (-8, 5, 8, 18), (11, 2, 10, 15)], side*19)
        # Overlapping swept cheek armor and long, substantial forward prongs.
        armor.shell([(-7, 6, 7, 20), (12, 5.5, 6, 20),
                     (34, 3.7, 8, 18), (48, 1.5, 11, 16)], side*9)
        for i in range(7):
            x = -38 + i*6
            w = 6.5 - i*.43
            top = 24 - max(0, i-2)*1.2
            armor.shell([(x, w, top-4, top),
                         (x+4.8, w-.8, top-3.5, top-.6)], side*(10-i*.5))
            pale.shell([(x+.4, w*.65, top-.15, top+.55),
                        (x+3.7, w*.59, top-.6, top+.2)], side*(10-i*.5))
        # Outboard shoulders carry segmented armor, recessed radiators and pipes.
        for i in range(6):
            x = -37+i*5.5
            armor.shell([(x, 4.8, 10, 20), (x+4.5, 4.1, 11, 19)], side*21)
            frame.box((x+2, side*25.3, 14), (4, 1, 5))
            for j in range(9):
                copper.box((x+.3+j*.43, side*25.9, 14), (.16, .65, 3.7))
            for dz in (11, 16):
                copper.tube((x, side*26, dz), (x+4, side*26, dz), .16)
            amber.box((x+2, side*26.3, 17.2), (2, .16, .3))
        # Fine-scale maintenance hatches, fasteners and deck services establish size.
        for i in range(17):
            x = -38+i*2.5
            for j in range(3):
                y = side*(4+j*3)
                z = 25.1 if x < -16 else 24.2-(x+16)*.2
                frame.box((x, y, z), (1.9, 2.4, .18))
                pale.box((x, y, z+.18), (1.5, 1.9, .2))
                for dx in (-.59, .59):
                    copper.tube((x+dx, y-.7, z+.27),
                                (x+dx, y-.7, z+.42), .085, 12)
        # Six massive bells plus four smaller auxiliary thrusters.
        for y, z, radius in ((side*18, 10, 4.5), (side*9, 8, 3.6),
                              (side*18, 19, 3.2), (side*6, 18, 2.4),
                              (side*25, 12, 1.6)):
            frame.nozzle(-49, y, z, radius)
            # Engine mount: runs from the bell throat into the aft hull sections.
            frame.tube((-45.5, y, z), (-36, y, z), radius*.8, 32)
            copper.ring((-48.9, y, z), radius*.93, .18)
            blue.tube((-46.7, y, z), (-46.4, y, z), radius*.59, 64)
            for k in range(12):
                a = k*math.tau/12
                yy, zz = y+radius*.87*math.cos(a), z+radius*.87*math.sin(a)
                armor.tube((-48.5, yy, zz), (-45.5, yy*.97, zz), .13)
        # Rail casing has stepped ceramic jackets, cooling fins and exposed busbars.
        frame.shell([(-5, 2.8, 12, 20), (34, 2.5, 12, 19),
                     (48.5, 1.8, 12.5, 18)], side*4.6)
        for i in range(12):
            x = -2+i*4.1
            pale.shell([(x, 2.3, 17.6, 20.4),
                        (x+3.3, 2.1, 17.4, 20)], side*4.9)
            copper.tube((x, side*7, 15), (x+3.5, side*7, 15), .3, 24)
            cyan.box((x+1.5, side*2.15, 16.5), (3, .28, .65))
            for j in range(4):
                frame.box((x+j*.72, side*7.4, 17.2), (.28, 1.2, 2))
        # Individual pressure capacitors with ceramic cores, collars and feeds.
        for i in range(16):
            x = -20+i*3.5
            for row in range(2):
                y, z = side*(8.2+row*2), 15.5-row*3
                pale.tube((x-.8, y, z), (x+.8, y, z), .69, 32)
                for dx in (-.72, .72):
                    copper.ring((x+dx, y, z), .71, .12, 40, 8)
                cyan.ring((x, y, z), .7, .075, 40, 8)
                copper.tube((x, y, z-.7), (x, side*6, z-1.3), .16)
        for z in (10, 11, 12):
            copper.tube((-30, side*15, z), (13, side*12, z), .23, 24)
        # Lateral structural ribs and lower anti-spall armor.
        for i in range(11):
            x = -32+i*4
            frame.tube((x, side*7, 4), (x-2, side*16, 14), .35, 16)
            armor.shell([(x, 3, 3, 7), (x+3.1, 2.7, 4, 7)], side*10)

    # Integrated wedge bridge, not a box sitting on a flat slab.
    frame.shell([(-36, 7, 20, 25), (-27, 7, 20, 28), (-13, 3, 20, 26)])
    glass.shell([(-31, 6.1, 25, 26), (-26, 6.2, 26, 27), (-17, 3.5, 24, 25)])
    armor.shell([(-33, 6.8, 26, 27), (-26, 6.9, 27, 28.2), (-15, 3.6, 25, 26)])
    for y in (-4, 0, 4):
        frame.tube((-31, y, 26), (-30, y, 29.5), .16)
        pale.box((-30, y, 29), (2, .6, 1))
    for i in range(10):
        amber.box((-29+i, -6.4+i*.25, 25.8), (.35, .18, .35))

    # The charge remains suspended inside the open accelerator, not a firing beam.
    for i in range(8):
        x = 2+i*5.6
        radius = 2.1-i*.06
        copper.ring((x, 0, 16), radius+.35, .24, 96, 16)
        cyan.ring((x+.15, 0, 16), radius, .13, 96, 12)
        for k in range(8):
            a = k*math.tau/8
            frame.tube((x, (radius+.3)*math.cos(a), 16+(radius+.3)*math.sin(a)),
                       (x, (radius+1)*math.cos(a), 16+(radius+1)*math.sin(a)), .12)
    # Helical energy filaments coil around a contained axial charge.
    for phase in (0, math.pi):
        for i in range(96):
            a, b = i/96, (i+1)/96
            def point(t):
                return (10+32*t, 1.15*math.cos(t*math.tau*4+phase),
                        16+1.15*math.sin(t*math.tau*4+phase))
            cyan.tube(point(a), point(b), .09, 8)
    cyan.tube((35, 0, 16), (42, 0, 16), .38, 48)
    for shape, bevel in ((frame, .065), (armor, .12), (pale, .055),
                         (copper, 0), (glass, 0), (cyan, 0), (blue, 0), (amber, .02)):
        shape.finish(bevel)

    # Beveling can lift the lowest armor edge by a fraction of a millimetre.
    # Move the complete assembly, not individual parts, to preserve its design.
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
    lowest = min(vertex.co.z for obj in meshes for vertex in obj.data.vertices)
    for obj in meshes:
        for vertex in obj.data.vertices:
            vertex.co.z -= lowest
        obj.data.update()
