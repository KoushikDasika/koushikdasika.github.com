"""The Last Vector: the flagship's commander, 2.0 m (head 0.27 m, 7.5 heads), broader than the crew, no face.

Metres, Z up, the figure faces -Y, origin at the soles. Seeded. Same construction as the pilot: lofted body
parts in smooth shading under a bevelled hard-surface kit, a parented tree of joint empties (pelvis > torso >
head, shoulder > upper arm > forearm > hand > fingers, hip > thigh > shin > foot) posed by rotation keys.
Black armour and a long black coat with red trim (open front flaps and a rear skirt hanging from the belt), a
cloak, a high armoured collar, layered pauldrons, a horned helm with a glowing red slit and a tall crest.
The body is the 1.8 m figure scaled x1.2 wide, x1.15 deep and x1.111 tall.
"""
import math
import random
import bpy
import bmesh
from mathutils import Euler, Vector

SEED = 8103
PREFIX = 'villain_'
SX, SY, SZ = 1.2, 1.15, 1.111
JW = {}
SIDES = ((1, 'l'), (-1, 'r'))


def P(v):
    return Vector((v[0] * SX, v[1] * SY, v[2] * SZ))


def shade(m, kind):
    """R5b: procedural surface in object coordinates (fixed to the part). 'cloth': fine weave bump, stitched seams,
    soft mottling. 'plate': satin clearcoat, worn lighter edges, varied roughness, panel lines."""
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    base = tuple(b.inputs['Base Color'].default_value)
    rough0 = b.inputs['Roughness'].default_value
    tc = N.new('ShaderNodeTexCoord')

    def tex(typ, scale, **kw):
        n = N.new(typ)
        n.inputs['Scale'].default_value = scale
        for k, v in kw.items():
            n.inputs[k].default_value = v
        L.new(tc.outputs['Object'], n.inputs['Vector'])
        return n

    def mix(a, c, fac, blend='MIX'):
        n = N.new('ShaderNodeMix')
        n.data_type, n.blend_type = 'RGBA', blend
        if isinstance(fac, (int, float)):
            n.inputs[0].default_value = fac
        else:
            L.new(fac, n.inputs[0])
        for i, v in ((6, a), (7, c)):
            if isinstance(v, tuple):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[2]

    def bump(height, strength, dist):
        bn = N.new('ShaderNodeBump')
        bn.inputs['Strength'].default_value, bn.inputs['Distance'].default_value = strength, dist
        L.new(height, bn.inputs['Height'])
        L.new(bn.outputs['Normal'], b.inputs['Normal'])
    white, black = (1, 1, 1, 1), (0, 0, 0, 1)
    seams = tex('ShaderNodeTexBrick', 3.5 if kind == 'cloth' else 2.2,
                **{'Mortar Size': 0.012 if kind == 'cloth' else 0.006, 'Mortar Smooth': 0.4,
                   'Color1': white, 'Color2': white, 'Mortar': black})
    seam_tint = mix((0.4, 0.4, 0.4, 1), white, seams.outputs['Color'])
    if kind == 'cloth':
        weave = tex('ShaderNodeTexBrick', 380.0, **{'Mortar Size': 0.1, 'Brick Width': 1.0, 'Row Height': 0.5})
        bump(weave.outputs['Fac'], 0.4, 0.003)
        mott = tex('ShaderNodeTexNoise', 14.0, Detail=5.0)
        tint = mix((1.14, 1.14, 1.15, 1), (0.82, 0.82, 0.84, 1), mott.outputs['Fac'])
        col = mix(mix(base, tint, 1.0, 'MULTIPLY'), seam_tint, 1.0, 'MULTIPLY')
    else:
        wear = tex('ShaderNodeTexNoise', 22.0, Detail=8.0, Roughness=0.6)
        ramp = N.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.52, 0.72
        L.new(wear.outputs['Fac'], ramp.inputs['Fac'])
        lighter = tuple(min(1.0, c * 1.7 + 0.03) for c in base[:3]) + (1,)
        col = mix(mix(base, lighter, ramp.outputs['Color']), seam_tint, 1.0, 'MULTIPLY')
        rr = N.new('ShaderNodeMath')
        rr.operation = 'MULTIPLY_ADD'
        L.new(ramp.outputs['Color'], rr.inputs[0])
        rr.inputs[1].default_value, rr.inputs[2].default_value = 0.25, rough0
        L.new(rr.outputs[0], b.inputs['Roughness'])
        b.inputs['Coat Weight'].default_value, b.inputs['Coat Roughness'].default_value = 0.5, 0.12
        fine = tex('ShaderNodeTexNoise', 140.0, Detail=3.0)
        bump(fine.outputs['Fac'], 0.12, 0.002)
    L.new(col, b.inputs['Base Color'])


def mat(name, color, rough=0.5, metal=0.0, emit=0.0, kind='plain'):
    m = bpy.data.materials.new(PREFIX + name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = color
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = color
        b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color, m.metallic, m.roughness = color, metal, rough
    if kind != 'plain' and not emit:
        shade(m, kind)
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


def loft(name, parent, secs, material, n=24, e=2.0, fold=None):
    """fold=(amplitude m, count): cloth folds modelled into the mesh (ripples across the width that drift down)."""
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
            if fold:
                y += fold[0] * math.copysign(1.0, sn) * math.sin(fold[1] * a + 3.1 * z) * min(1.0, rx / 0.2)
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


def tube(name, parent, pts, hw, th, material, wdir=(1, 0, 0), taper=1.0):
    o = JW[parent]
    wd = Vector(wdir)
    bm = bmesh.new()
    rings, count = [], len(pts)
    for i, p in enumerate(pts):
        t = (Vector(pts[min(i + 1, count - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        nrm = wd.cross(t).normalized()
        k = 1 + (taper - 1) * i / (count - 1)
        rings.append([bm.verts.new(P(Vector(p) + wd * hw * k * a + nrm * th * k * b) - o)
                      for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(4):
            bm.faces.new((r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    return finish(name, bm, material, parent)


def rbox(name, parent, centre, size, material, bev=0.012, rot=(0, 0, 0)):
    o = JW[parent]
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    rm = Euler(rot, 'XYZ').to_matrix()
    for v in bm.verts:
        v.co = P(rm @ Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2])) + Vector(centre)) - o
    # R5a: rounded, padded forms (a wide bevel in three segments, smooth shaded) instead of hard boxes
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev * 1.7, 0.42 * min(size)), segments=3, affect='EDGES')
    return finish(name, bm, material, parent, smooth=True, sub=1)


def build():
    rng = random.Random(SEED)
    m_k = mat('armour_black', (0.025, 0.025, 0.03, 1), rough=0.35, metal=0.7, kind='plate')
    m_c = mat('coat_black', (0.03, 0.03, 0.035, 1), rough=0.7, kind='cloth')
    m_r = mat('trim_red', (0.45, 0.02, 0.02, 1), rough=0.45, kind='cloth')
    m_g = mat('glove_black', (0.02, 0.02, 0.022, 1), rough=0.55, kind='cloth')
    m_s = mat('mask_slit', (1.0, 0.04, 0.02, 1), rough=0.3, emit=40.0)
    m_m = mat('fittings', (0.25, 0.25, 0.28, 1), rough=0.3, metal=1.0)

    root = J('root', None, (0, 0, 0))
    pelvis = J('pelvis', root, (0, 0, 0.93))
    torso = J('torso', pelvis, (0, 0, 1.05))
    head = J('head', torso, (0, 0, 1.56))
    loft('hips', pelvis, [(0.84, 0.13, 0.095), (0.90, 0.165, 0.115), (0.97, 0.165, 0.112), (1.03, 0.14, 0.10)], m_k, e=2.4)
    loft('chest_body', torso, [(0.99, 0.135, 0.10), (1.11, 0.145, 0.108), (1.24, 0.172, 0.125), (1.36, 0.185, 0.132),
                               (1.45, 0.165, 0.11), (1.52, 0.07, 0.07)], m_c, e=2.4)
    loft('neck', torso, [(1.44, 0.052, 0.054), (1.60, 0.048, 0.05)], m_g)
    loft('belt', pelvis, [(0.955, 0.172, 0.12), (1.005, 0.172, 0.12)], m_r, n=28, e=2.6)
    rbox('belt_buckle', pelvis, (0, -0.124, 0.98), (0.08, 0.025, 0.06), m_m)
    rbox('chest_plate', torso, (0, -0.132, 1.33), (0.3, 0.07, 0.22), m_k, bev=0.018)
    rbox('chest_trim', torso, (0, -0.172, 1.33), (0.05, 0.016, 0.22), m_r, bev=0.005)
    rbox('chest_lower_plate', torso, (0, -0.122, 1.13), (0.2, 0.05, 0.1), m_k, bev=0.014)
    # high armoured collar: two side blades and a tall rear plate round the neck
    for sx, s in SIDES:
        rbox('collar_blade_' + s, torso, (sx * 0.095, -0.02, 1.58), (0.035, 0.15, 0.17), m_k, bev=0.008, rot=(0, sx * 0.25, 0))
        rbox('collar_trim_' + s, torso, (sx * 0.112, -0.02, 1.665), (0.012, 0.15, 0.02), m_r, bev=0.004, rot=(0, sx * 0.25, 0))
    rbox('collar_back', torso, (0, 0.085, 1.6), (0.2, 0.04, 0.22), m_k, bev=0.01)
    # coat: a rear skirt and two front flaps from the belt to the shins, red hems
    loft('coat_back', pelvis, [(1.0, 0.17, 0.02, 0, 0.10), (0.7, 0.2, 0.022, 0, 0.125), (0.36, 0.25, 0.026, 0, 0.145),
                               (0.3, 0.25, 0.026, 0, 0.145)], m_c, n=20, e=3.6)
    rbox('coat_back_hem', pelvis, (0, 0.145, 0.31), (0.5, 0.036, 0.05), m_r, bev=0.008)
    for sx, s in SIDES:
        loft('coat_flap_' + s, pelvis, [(1.0, 0.075, 0.018, sx * 0.1, -0.115), (0.7, 0.085, 0.02, sx * 0.125, -0.125),
                                          (0.4, 0.1, 0.022, sx * 0.15, -0.135), (0.34, 0.1, 0.022, sx * 0.15, -0.135)],
             m_c, n=18, e=3.2)
        rbox('coat_flap_hem_' + s, pelvis, (sx * 0.15, -0.135, 0.33), (0.2, 0.034, 0.05), m_r, bev=0.008)
    # cloak behind the shoulders
    # R5c: thicker cloth, folds in the mesh, and a heavier hem (the last two sections), same place as before
    loft('cloak', torso, [(1.5, 0.19, 0.03, 0, 0.14), (1.35, 0.22, 0.034, 0, 0.155), (1.2, 0.25, 0.034, 0, 0.17),
                          (1.0, 0.28, 0.036, 0, 0.19), (0.8, 0.31, 0.036, 0, 0.21), (0.6, 0.325, 0.038, 0, 0.23),
                          (0.42, 0.34, 0.04, 0, 0.25), (0.39, 0.34, 0.06, 0, 0.25)], m_r, n=48, e=3.4, fold=(0.022, 9))
    # head: horned helm, red slit, crest
    H = [(1.56, 0.07, 0.08), (1.60, 0.087, 0.10), (1.65, 0.093, 0.108), (1.70, 0.095, 0.11),
         (1.74, 0.088, 0.104), (1.775, 0.06, 0.075), (1.80, 0.018, 0.022)]
    loft('helm', head, H, m_k, n=32, e=2.4)
    rbox('helm_brow', head, (0, -0.1, 1.735), (0.17, 0.04, 0.03), m_k, bev=0.008, rot=(0.25, 0, 0))
    rbox('mask_slit', head, (0, -0.113, 1.7), (0.15, 0.014, 0.022), m_s, bev=0.004)
    rbox('mask_jaw', head, (0, -0.092, 1.6), (0.1, 0.05, 0.075), m_m, bev=0.01, rot=(-0.25, 0, 0))
    tube('crest', head, [(0, -0.04, 1.795), (0, 0.0, 1.88), (0, 0.07, 1.93), (0, 0.14, 1.9)], 0.01, 0.03, m_k, taper=0.6)
    for sx, s in SIDES:
        tube('horn_' + s, head, [(sx * 0.085, 0.0, 1.75), (sx * 0.14, 0.0, 1.8), (sx * 0.19, 0.0, 1.9), (sx * 0.18, 0.0, 2.02)],
             0.018, 0.018, m_k, wdir=(0, 1, 0), taper=0.25)
    # arms
    for sx, s in SIDES:
        up = J('arm_%s_up' % s, torso, (sx * 0.185, 0, 1.45))
        fore = J('arm_%s_fore' % s, up, (sx * 0.19, 0, 1.17))
        hand = J('hand_%s' % s, fore, (sx * 0.20, 0, 0.91))
        fing = J('fingers_%s' % s, hand, (sx * 0.20, 0, 0.80))
        loft('shoulder_%s' % s, up, [(1.39, 0.012, 0.012, sx * 0.185), (1.41, 0.05, 0.05, sx * 0.185),
                                      (1.45, 0.062, 0.062, sx * 0.185), (1.49, 0.05, 0.05, sx * 0.185),
                                      (1.51, 0.012, 0.012, sx * 0.185)], m_c, n=14)
        loft('upper_arm_%s' % s, up, [(1.47, 0.05, 0.052, sx * 0.185), (1.40, 0.053, 0.056, sx * 0.186),
                                       (1.28, 0.045, 0.048, sx * 0.188), (1.16, 0.037, 0.04, sx * 0.19)], m_c, n=20)
        loft('elbow_%s' % s, fore, [(1.13, 0.012, 0.012, sx * 0.19), (1.15, 0.04, 0.042, sx * 0.19),
                                     (1.18, 0.042, 0.044, sx * 0.19), (1.205, 0.012, 0.012, sx * 0.19)], m_k, n=14)
        loft('forearm_%s' % s, fore, [(1.19, 0.038, 0.04, sx * 0.19), (1.08, 0.04, 0.043, sx * 0.195),
                                       (0.97, 0.032, 0.034, sx * 0.2), (0.90, 0.028, 0.03, sx * 0.2)], m_c, n=20)
        rbox('gauntlet_%s' % s, fore, (sx * 0.196, -0.004, 1.0), (0.098, 0.104, 0.2), m_k, bev=0.016)
        rbox('gauntlet_trim_%s' % s, fore, (sx * 0.196, -0.004, 1.115), (0.104, 0.11, 0.016), m_r, bev=0.004)
        rbox('pauldron_%s' % s, up, (sx * 0.225, 0.0, 1.5), (0.13, 0.17, 0.05), m_k, bev=0.014, rot=(0, -sx * 0.5, 0))
        rbox('pauldron_upper_%s' % s, up, (sx * 0.215, 0.0, 1.535), (0.1, 0.14, 0.04), m_k, bev=0.012, rot=(0, -sx * 0.4, 0))
        rbox('pauldron_trim_%s' % s, up, (sx * 0.258, 0.0, 1.462), (0.018, 0.17, 0.04), m_r, bev=0.004, rot=(0, -sx * 0.5, 0))
        rbox('glove_cuff_%s' % s, hand, (sx * 0.2, 0.0, 0.915), (0.086, 0.086, 0.05), m_g, bev=0.012)
        loft('palm_%s' % s, hand, [(0.925, 0.036, 0.024, sx * 0.2), (0.87, 0.05, 0.026, sx * 0.2),
                                    (0.80, 0.05, 0.024, sx * 0.2)], m_g, n=14, e=2.6)
        loft('finger_block_%s' % s, fing, [(0.805, 0.05, 0.023, sx * 0.2), (0.76, 0.048, 0.021, sx * 0.2),
                                            (0.715, 0.036, 0.015, sx * 0.2)], m_g, n=14, e=2.8)
        for g in (-1, 0, 1):
            rbox('finger_groove_%s_%d' % (s, g), fing, (sx * 0.2 + g * 0.026, -0.021, 0.76), (0.004, 0.004, 0.09), m_k, bev=0.001)
        loft('thumb_%s' % s, hand, [(0.88, 0.014, 0.014, sx * 0.155, -0.022), (0.83, 0.013, 0.013, sx * 0.158, -0.03),
                                     (0.79, 0.011, 0.011, sx * 0.165, -0.036)], m_g, n=8)
    # legs under the coat
    for sx, s in SIDES:
        th = J('thigh_%s' % s, pelvis, (sx * 0.095, 0, 0.93))
        sh = J('shin_%s' % s, th, (sx * 0.095, 0, 0.50))
        ft = J('foot_%s' % s, sh, (sx * 0.095, 0, 0.09))
        loft('thigh_mesh_%s' % s, th, [(0.96, 0.098, 0.1, sx * 0.095), (0.80, 0.092, 0.098, sx * 0.095),
                                        (0.62, 0.076, 0.082, sx * 0.095), (0.50, 0.062, 0.066, sx * 0.095)], m_c, n=20)
        loft('calf_%s' % s, sh, [(0.51, 0.06, 0.064, sx * 0.095), (0.40, 0.062, 0.07, sx * 0.095, 0.008),
                                  (0.25, 0.048, 0.054, sx * 0.095), (0.12, 0.04, 0.042, sx * 0.095)], m_c, n=20)
        rbox('knee_pad_%s' % s, sh, (sx * 0.095, -0.064, 0.50), (0.1, 0.05, 0.12), m_k, bev=0.014)
        loft('boot_shaft_%s' % s, sh, [(0.075, 0.058, 0.062, sx * 0.095), (0.2, 0.058, 0.062, sx * 0.095),
                                        (0.3, 0.056, 0.06, sx * 0.095)], m_k, n=20)
        rbox('boot_%s' % s, ft, (sx * 0.095, -0.05, 0.05), (0.115, 0.27, 0.1), m_k, bev=0.02)
        rbox('boot_trim_%s' % s, sh, (sx * 0.095, 0.0, 0.3), (0.126, 0.13, 0.018), m_r, bev=0.004)
    for k in range(3):
        rbox('chest_stud_%d' % k, torso, (-0.09 + 0.09 * k + rng.uniform(-0.004, 0.004), -0.172, 1.42), (0.02, 0.012, 0.02), m_m,
             bev=0.003)
