"""The Last Vector: the stranger, one of the third people on the giant's bridge. 2.2 m, no face, no insignia.

Metres, Z up, the figure faces -Y, origin at the soles. Seeded. Same joint tree as the other characters (pelvis >
torso > head, shoulder > upper arm > forearm > hand > fingers, hip > thigh > shin > foot) so the scene poses it with
rotation keys. Only the outline is meant to show: a tall tapering spade helm, narrow raised shoulder blades, a long
straight robe to the floor, long arms and gloves. One dark material; nothing in it is coloured or lit.
The body is the 1.8 m skeleton scaled x1.0 wide, x1.0 deep and x1.222 tall.
"""
import math
import random
import bpy
import bmesh
from mathutils import Euler, Vector

SEED = 8207
PREFIX = 'stranger_'
SX, SY, SZ = 1.0, 1.0, 1.222
JW = {}
SIDES = ((1, 'l'), (-1, 'r'))


def P(v):
    return Vector((v[0] * SX, v[1] * SY, v[2] * SZ))


def mat(name, color, rough=0.5, metal=0.0):
    m = bpy.data.materials.new(PREFIX + name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = color
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    m.diffuse_color, m.metallic, m.roughness = color, metal, rough
    return m


def J(name, parent, world):
    o = bpy.data.objects.new(PREFIX + name, None)
    bpy.context.collection.objects.link(o)
    w = P(world)
    o.parent = parent
    o.location = w - (JW[parent] if parent else Vector())
    JW[o] = w
    return o


def smooth_sub(ob, levels=1):
    """R5a: one level of subdivision surface, applied (the evaluated mesh replaces the cage): soft, rounded forms."""
    bpy.context.view_layer.update()
    m_ = ob.modifiers.new('sub', 'SUBSURF')
    m_.levels = m_.render_levels = levels
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me2 = bpy.data.meshes.new_from_object(ev)
    old = ob.data
    ob.modifiers.remove(m_)
    ob.data = me2
    bpy.data.meshes.remove(old)
    for p in me2.polygons:
        p.use_smooth = True


def finish(name, bm, material, parent, smooth=True, sub=0):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(PREFIX + name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(material)
    ob = bpy.data.objects.new(PREFIX + name, me)
    bpy.context.collection.objects.link(ob)
    ob.parent = parent
    if sub:
        smooth_sub(ob, sub)
    return ob


def loft(name, parent, secs, material, n=24, e=2.0):
    o = JW[parent]
    bm = bmesh.new()
    rings = []
    for s in secs:
        z, rx, ry = s[:3]
        cx = s[3] if len(s) > 3 else 0.0
        cy = s[4] if len(s) > 4 else 0.0
        ring = []
        for k in range(n):
            a = math.tau * k / n
            c, sn = math.cos(a), math.sin(a)
            x = rx * math.copysign(abs(c) ** (2 / e), c)
            y = ry * math.copysign(abs(sn) ** (2 / e), sn)
            ring.append(bm.verts.new(P((cx + x, cy + y, z)) - o))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((r0[k], r0[(k + 1) % n], r1[(k + 1) % n], r1[k]))
    for ring, s in ((rings[0], secs[0]), (rings[-1], secs[-1])):
        c = bm.verts.new(P((s[3] if len(s) > 3 else 0.0, s[4] if len(s) > 4 else 0.0, s[0])) - o)
        for k in range(n):
            bm.faces.new((ring[k], ring[(k + 1) % n], c))
    return finish(name, bm, material, parent, sub=1)


def rbox(name, parent, centre, size, material, bev=0.012, rot=(0, 0, 0)):
    o = JW[parent]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    rm = Euler(rot, 'XYZ').to_matrix()
    for v in bm.verts:
        v.co = P(rm @ Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(centre)) - o
    # R5a/f: rounded forms (a wide bevel in three segments, smooth shaded), less blocky outlines
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev * 1.7, 0.42 * min(size)), segments=3, affect='EDGES')
    return finish(name, bm, material, parent, smooth=True, sub=1)


def build():
    random.Random(SEED)
    m_d = mat('dark', (0.012, 0.012, 0.015, 1), rough=0.55, metal=0.2)
    m_g = mat('glove', (0.01, 0.01, 0.012, 1), rough=0.6)

    root = J('root', None, (0, 0, 0))
    pelvis = J('pelvis', root, (0, 0, 0.93))
    torso = J('torso', pelvis, (0, 0, 1.05))
    head = J('head', torso, (0, 0, 1.56))
    loft('hips', pelvis, [(0.84, 0.12, 0.09), (0.90, 0.15, 0.105), (0.97, 0.15, 0.10), (1.03, 0.13, 0.09)], m_d, e=2.4)
    loft('chest_body', torso, [(0.99, 0.12, 0.09), (1.11, 0.13, 0.095), (1.24, 0.15, 0.105), (1.36, 0.17, 0.11),
                               (1.45, 0.15, 0.095), (1.52, 0.065, 0.065)], m_d, e=2.4)
    loft('neck', torso, [(1.44, 0.05, 0.052), (1.62, 0.045, 0.048)], m_g)
    # a long straight robe from the shoulders to the floor, split by nothing: one tall column of cloth
    loft('robe', pelvis, [(1.36, 0.19, 0.125), (1.0, 0.2, 0.135), (0.6, 0.25, 0.16), (0.3, 0.29, 0.18), (0.04, 0.32, 0.2)],
         m_d, n=28, e=2.4)
    loft('robe_hem', pelvis, [(0.07, 0.325, 0.205), (0.02, 0.33, 0.21)], m_g, n=28, e=2.4)
    # the head: a tall tapering spade helm, taller than any helmet of the other crews, a neck ring under it
    loft('neck_ring', torso, [(1.5, 0.085, 0.085), (1.56, 0.09, 0.09)], m_g, n=20)
    H = [(1.56, 0.062, 0.07), (1.64, 0.078, 0.092), (1.74, 0.088, 0.104), (1.84, 0.074, 0.092), (1.96, 0.05, 0.06),
         (2.08, 0.026, 0.03), (2.18, 0.006, 0.008)]
    loft('helm', head, H, m_d, n=32, e=2.2)
    rbox('helm_band', head, (0, -0.0, 1.78), (0.19, 0.2, 0.02), m_g, bev=0.004)
    # narrow raised shoulder blades, a different outline from the pilot, the crew and the commander
    for sx, s in SIDES:
        rbox('shoulder_blade_' + s, torso, (sx * 0.2, 0.0, 1.55), (0.04, 0.12, 0.2), m_d, bev=0.008, rot=(0, sx * 0.2, 0))
    # long arms
    for sx, s in SIDES:
        up = J('arm_%s_up' % s, torso, (sx * 0.185, 0, 1.45))
        fore = J('arm_%s_fore' % s, up, (sx * 0.19, 0, 1.17))
        hand = J('hand_%s' % s, fore, (sx * 0.20, 0, 0.91))
        fing = J('fingers_%s' % s, hand, (sx * 0.20, 0, 0.80))
        loft('shoulder_%s' % s, up, [(1.39, 0.012, 0.012, sx * 0.185), (1.41, 0.048, 0.048, sx * 0.185),
                                      (1.45, 0.058, 0.058, sx * 0.185), (1.49, 0.048, 0.048, sx * 0.185),
                                      (1.51, 0.012, 0.012, sx * 0.185)], m_d, n=14)
        loft('upper_arm_%s' % s, up, [(1.47, 0.048, 0.05, sx * 0.185), (1.40, 0.05, 0.052, sx * 0.186),
                                       (1.28, 0.043, 0.045, sx * 0.188), (1.16, 0.035, 0.037, sx * 0.19)], m_d, n=20)
        loft('elbow_%s' % s, fore, [(1.13, 0.012, 0.012, sx * 0.19), (1.15, 0.038, 0.04, sx * 0.19),
                                     (1.18, 0.04, 0.042, sx * 0.19), (1.205, 0.012, 0.012, sx * 0.19)], m_d, n=14)
        loft('forearm_%s' % s, fore, [(1.19, 0.036, 0.038, sx * 0.19), (1.08, 0.038, 0.04, sx * 0.195),
                                       (0.97, 0.03, 0.032, sx * 0.2), (0.90, 0.027, 0.029, sx * 0.2)], m_d, n=20)
        rbox('cuff_%s' % s, fore, (sx * 0.2, 0.0, 0.93), (0.082, 0.088, 0.05), m_g, bev=0.012)
        loft('palm_%s' % s, hand, [(0.925, 0.036, 0.024, sx * 0.2), (0.87, 0.05, 0.026, sx * 0.2),
                                    (0.80, 0.05, 0.024, sx * 0.2)], m_g, n=14, e=2.6)
        loft('finger_block_%s' % s, fing, [(0.805, 0.05, 0.023, sx * 0.2), (0.76, 0.048, 0.021, sx * 0.2),
                                            (0.715, 0.036, 0.015, sx * 0.2)], m_g, n=14, e=2.8)
        for g in (-1, 0, 1):
            rbox('finger_groove_%s_%d' % (s, g), fing, (sx * 0.2 + g * 0.026, -0.021, 0.76), (0.004, 0.004, 0.09), m_d, bev=0.001)
        loft('thumb_%s' % s, hand, [(0.88, 0.013, 0.013, sx * 0.155, -0.022), (0.83, 0.012, 0.012, sx * 0.158, -0.03),
                                     (0.79, 0.01, 0.01, sx * 0.165, -0.036)], m_g, n=8)
    # legs under the robe (hidden, but the tree matches the other figures)
    for sx, s in SIDES:
        th = J('thigh_%s' % s, pelvis, (sx * 0.09, 0, 0.93))
        sh = J('shin_%s' % s, th, (sx * 0.09, 0, 0.50))
        J('foot_%s' % s, sh, (sx * 0.09, 0, 0.09))
        loft('thigh_mesh_%s' % s, th, [(0.96, 0.09, 0.092, sx * 0.09), (0.80, 0.085, 0.09, sx * 0.09),
                                        (0.62, 0.07, 0.075, sx * 0.09), (0.50, 0.058, 0.06, sx * 0.09)], m_d, n=20)
        loft('calf_%s' % s, sh, [(0.51, 0.056, 0.058, sx * 0.09), (0.40, 0.058, 0.064, sx * 0.09, 0.008),
                                  (0.25, 0.045, 0.05, sx * 0.09), (0.12, 0.038, 0.04, sx * 0.09)], m_d, n=20)
        rbox('boot_%s' % s, sh, (sx * 0.09, -0.05, 0.04), (0.11, 0.27, 0.1), m_g, bev=0.02)
