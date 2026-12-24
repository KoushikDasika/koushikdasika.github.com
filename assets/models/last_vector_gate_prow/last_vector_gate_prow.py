"""Bow kit for the third side's ship, built in the native metres of assets/models/mistral_railgun_warship
(98 m long, bow on +X, stern nozzles at x = -49). Placed under that ship so it inherits its scale and pose.

A spearhead prow (pointed in plan and in profile) swallows the two rail prongs and the lance, a blade ridge runs
along it, four forward guns project ahead of it, a raked bridge tower stands 40 percent back from the bow with a
strip of small amber windows on its FRONT face, and a keel fin hangs under the hull. Nothing on the front third glows.
"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix


def material(name, colour, metallic, rough=0.45, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = (*colour, 1)
    shader.inputs['Metallic'].default_value = metallic
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Emission Color'].default_value = (*colour, 1)
    shader.inputs['Emission Strength'].default_value = emission
    mat.diffuse_color = (*colour, 1)
    return mat


class Part:
    def __init__(self, mat):
        self.mat = mat
        self.bm = bmesh.new()

    def loft(self, stations):
        """(x, half width, z low, z high) cross-sections joined into a chamfered closed shell."""
        rings = []
        for x, hw, zl, zh in stations:
            c = min((zh - zl) * 0.25, hw * 0.3)
            pts = ((-hw + c, zl), (hw - c, zl), (hw, zl + c), (hw, zh - c),
                   (hw - c, zh), (-hw + c, zh), (-hw, zh - c), (-hw, zl + c))
            rings.append([self.bm.verts.new((x, a, b)) for a, b in pts])
        self.bm.faces.new(rings[0][::-1])
        for r0, r1 in zip(rings, rings[1:]):
            for j in range(8):
                k = (j + 1) % 8
                self.bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
        self.bm.faces.new(rings[-1])

    def rect_loft(self, secs):
        """(z, x front, x back, half width) rectangles stacked upward: a raked tower."""
        rings = []
        for z, xf, xb, hw in secs:
            rings.append([self.bm.verts.new(p) for p in ((xb, -hw, z), (xf, -hw, z), (xf, hw, z), (xb, hw, z))])
        self.bm.faces.new(rings[0][::-1])
        for r0, r1 in zip(rings, rings[1:]):
            for j in range(4):
                k = (j + 1) % 4
                self.bm.faces.new((r0[j], r0[k], r1[k], r1[j]))
        self.bm.faces.new(rings[-1])

    def tube(self, a, b, radius, segments=16):
        a, b = Vector(a), Vector(b)
        axis = b - a
        rot = axis.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(self.bm, cap_ends=True, cap_tris=False, segments=segments, radius1=radius,
                              radius2=radius, depth=axis.length, matrix=Matrix.Translation((a + b) / 2) @ rot)

    def box(self, centre, size):
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=Matrix.Translation(centre) @ Matrix.Diagonal(
            (size[0], size[1], size[2], 1.0)))

    def finish(self, name, bevel=0.0):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        mesh = bpy.data.meshes.new(name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(self.mat)
        if bevel:
            bpy.context.view_layer.objects.active = obj
            mod = obj.modifiers.new('edge', 'BEVEL')
            mod.width, mod.segments = bevel, 2
            bpy.ops.object.modifier_apply(modifier=mod.name)
        for poly in obj.data.polygons:
            poly.use_smooth = False
        return obj


# the spearhead's cross-sections: x, half width, z low, z high (it closes over prongs at y +-9 and the lance)
PROW = [(30.0, 12.5, 4.5, 21.5), (38.0, 12.3, 5.5, 21.0), (46.0, 11.8, 7.0, 19.8), (54.0, 8.4, 8.8, 17.6),
        (62.0, 4.2, 10.4, 15.6), (70.0, 1.4, 11.8, 14.2), (76.0, 0.3, 12.5, 13.3)]


def prow_at(x):
    for a, b in zip(PROW, PROW[1:]):
        if a[0] <= x <= b[0]:
            u = (x - a[0]) / (b[0] - a[0])
            return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
    return PROW[-1][1:]


def build():
    bpy.context.scene.unit_settings.system = 'METRIC'
    armor = Part(material('giant_prow_armor', (0.2, 0.22, 0.26), 0.6))
    frame = Part(material('giant_prow_frame', (0.1, 0.11, 0.13), 0.7))
    amber = Part(material('amber_warning', (1.0, 0.62, 0.15), 0.2, emission=3.0))

    armor.loft(PROW)
    for x0 in (36.0, 44.0, 52.0, 60.0):             # raised panel bands round the spearhead
        hw, zl, zh = prow_at(x0 + 0.3)
        armor.loft([(x0, hw + 0.25, zl - 0.25, zh + 0.25), (x0 + 0.8, hw + 0.2, zl - 0.2, zh + 0.2)])
    # the blade ridge along the top and a thinner one under it
    top = [(36.0, 0.7, prow_at(36.0)[2] - 0.4, prow_at(36.0)[2] + 3.0),
           (50.0, 0.5, prow_at(50.0)[2] - 0.3, prow_at(50.0)[2] + 1.8),
           (64.0, 0.25, prow_at(64.0)[2] - 0.2, prow_at(64.0)[2] + 0.5)]
    frame.loft(top)
    frame.loft([(34.0, 0.5, prow_at(34.0)[1] - 2.6, prow_at(34.0)[1] + 0.4),
                (52.0, 0.35, prow_at(52.0)[1] - 1.2, prow_at(52.0)[1] + 0.3)])
    # four forward guns, long thin barrels parallel to the axis, two beside the prow and two under it
    for sy in (-1, 1):
        frame.box((31.0, sy * 12.9, 12.0), (7.0, 1.6, 3.2))
        frame.tube((30.0, sy * 12.9, 12.0), (80.0, sy * 12.9, 12.0), 0.42)
        frame.tube((78.0, sy * 12.9, 12.0), (82.5, sy * 12.9, 12.0), 0.62)
        frame.box((34.0, sy * 5.2, 3.6), (7.0, 2.4, 2.2))
        frame.tube((33.0, sy * 5.2, 3.6), (74.0, sy * 5.2, 3.6), 0.36)
        frame.tube((72.0, sy * 5.2, 3.6), (76.0, sy * 5.2, 3.6), 0.55)
    # the bridge tower 40 percent back from the bow, its front face raked back
    sections = [(14.0, 30.0, 12.0, 5.0), (22.0, 26.0, 12.5, 4.4), (30.0, 21.5, 13.0, 3.0), (33.0, 20.0, 14.0, 2.2)]
    armor.rect_loft(sections)
    frame.rect_loft([(32.5, 21.0, 13.5, 3.4), (34.0, 20.0, 14.5, 3.0), (36.5, 18.0, 15.0, 0.9)])
    frame.tube((16.5, 0, 36.0), (16.5, 0, 42.0), 0.12, 8)
    for i, z in enumerate((17.5, 20.0, 22.5, 25.0, 27.5)):           # amber windows on the front face only
        t = (z - 14.0) / 8.0 if z < 22.0 else 1.0 + (z - 22.0) / 8.0
        xf = 30.0 + (26.0 - 30.0) * t if t <= 1.0 else 26.0 + (21.5 - 26.0) * (t - 1.0)
        hw = 4.4 - 0.15 * i
        for k in range(7 - i // 2):
            yy = (k - (6 - i // 2) / 2.0) * (2 * hw - 1.0) / max(1, 6 - i // 2)
            amber.box((xf + 0.12, yy, z), (0.3, 0.55, 0.42))
    # a keel fin under the hull and two cheek fins beside the aft citadel
    frame.loft([(-24.0, 0.5, -3.0, 6.0), (4.0, 0.7, -5.2, 8.0), (28.0, 0.5, -2.0, 8.0), (40.0, 0.3, 1.0, 8.0)])
    armor.finish('giant_prow_armor_mesh', 0.1)
    frame.finish('giant_prow_frame_mesh', 0.05)
    amber.finish('giant_tower_windows')
