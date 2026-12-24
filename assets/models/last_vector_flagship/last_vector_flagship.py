"""Dominion-class flagship: the layered enemy capital ship of The Last Vector (v2).

Metres, Z up, bow toward -Y, ~700 m long. Same construction as the hero and the
escort: smooth bevelled armour plates lofted along Y over a dark core, stepped
terraces and a ziggurat tower built from plates, medium features (hatches, vents,
turrets, fins), dense machinery only in pockets, the lance trench and the engine
bays, lathed nozzles. The heavy weapon is a coil-wound spinal lance sunk into a trench
along the keel, ending in four dark prongs around a red aperture at the bow.
~1,000,000 evaluated faces; the mech cell size is solved to hit the target.
"""
import math
import random
import bpy
import bmesh
from mathutils import Matrix, Vector

SEED = 5303
TARGET_FACES = 1_000_000
LENGTH = 700.0
PLATE_H = 1.6
PREFIX = 'flagship_'
PALETTE = {  # name: (base colour, metallic, roughness, emission colour, strength)
    'ceramic_armor': ((0.15, 0.15, 0.17, 1), 0.0, 0.42, None, 0),
    'ceramic_light': ((0.22, 0.22, 0.24, 1), 0.0, 0.40, None, 0),
    'ceramic_dark': ((0.07, 0.07, 0.085, 1), 0.0, 0.46, None, 0),
    'brushed_metal': ((0.30, 0.31, 0.34, 1), 1.0, 0.34, None, 0),
    'heat_darkened': ((0.03, 0.028, 0.03, 1), 0.7, 0.55, None, 0),
    'weapon_red': ((1.0, 0.12, 0.06, 1), 0.0, 0.25, (1.0, 0.14, 0.07, 1), 25.0),
    'engine_emissive': ((1.0, 0.8, 0.6, 1), 0.0, 0.2, (1.0, 0.7, 0.4, 1), 30.0),
    'engine_mid': ((1.0, 0.35, 0.1, 1), 0.0, 0.2, (1.0, 0.35, 0.1, 1), 9.0),
    'engine_glow': ((0.9, 0.15, 0.05, 1), 0.0, 0.2, (0.9, 0.15, 0.05, 1), 3.0),
}
DEFAULTS = dict(shape='box', slope=0.0, crown=0.0, side=1, bevel=0.5, c=1.0,
                tiers=(0.5, 0.3), depth=(0.05, 0.28), gap=0.1, recess=0.0,
                group=7, spin=None, steps=48)


WEAR = dict(noise=0.04, stern_y=348.0, stern_len=200.0, mark_scale=0.012, mark=(1.5, 0.12, 0.08, 1),
            band=(120.0, 150.0))   # R2: wear parameters (object coordinates, metres)


def wear(mat, bsdf, color, w, marks, base_rough):
    """R2: a worn, varied hull from shader nodes only. Every coordinate is the part's OBJECT coordinate and the
    per-plate shade is the object's Random, so the marks stay fixed to the hull (never world or camera space).
    (1) plate-to-plate shade, (2) grime in cavities (pointiness) and round the machinery, (3) lighter worn edges,
    (4) varying roughness, (5) heat staining fading forward from the stern, (6) a few block/band markings,
    (7) fine bump. The node named wear_tint holds the colour, wear_mult the brightness variation."""
    nt = mat.node_tree
    N, L = nt.nodes, nt.links

    def val(kind, a=None, b=None, c=None, clamp=False):
        n = N.new('ShaderNodeMath')
        n.operation, n.use_clamp = kind, clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    def noise(vec, scale, detail, rough=0.5):
        n = N.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        L.new(vec, n.inputs['Vector'])
        return n.outputs['Fac']
    tint = N.new('ShaderNodeRGB')
    tint.name = 'wear_tint'
    tint.outputs[0].default_value = color
    co = N.new('ShaderNodeTexCoord')
    obj = co.outputs['Object']
    sy = N.new('ShaderNodeSeparateXYZ')
    L.new(obj, sy.inputs['Vector'])
    y = sy.outputs['Y']
    rand = N.new('ShaderNodeObjectInfo').outputs['Random']
    geo = N.new('ShaderNodeNewGeometry')
    point = geo.outputs['Pointiness']
    plate = val('MULTIPLY_ADD', rand, 0.16, 0.92)                       # (1) each plate its own shade, only +-8 % (dark hull, crisp panels)
    pmap = N.new('ShaderNodeMapping')                                   # grime streaks run along the hull (Y), 10x
    pmap.inputs['Scale'].default_value = (1.0, 0.1, 1.0)
    L.new(obj, pmap.inputs['Vector'])
    zz = sy.outputs['Z']
    patch = val('MULTIPLY_ADD', noise(obj, w['noise'], 3.0), 0.4, 0.8)     # (1) very soft patches across plates
    scuff = val('MULTIPLY_ADD', noise(obj, 1.3, 6.0), 0.2, 0.9)         # (1)/(2) faint scuffs at metre scale
    patch = val('MULTIPLY', patch, scuff)
    edge = val('MULTIPLY', val('SUBTRACT', point, 0.5), 6.0, clamp=True)    # (3) convex edges
    cav = val('MULTIPLY', val('SUBTRACT', point, 0.5), -6.0, clamp=True)    # (2) concave corners and recesses
    heat_t = val('DIVIDE', val('SUBTRACT', y, w['stern_y'] - w['stern_len']), w['stern_len'], clamp=True)
    streak = val('MULTIPLY_ADD', noise(obj, w['noise'] * 3.0, 4.0), 0.9, 0.55)
    heat = val('MULTIPLY', val('SQRT', heat_t), streak, clamp=True)   # (5) stern staining
    lowr = val('MULTIPLY_ADD', zz, -0.015, 0.85, clamp=True)           # lower hull dirtier
    sg = val('MULTIPLY_ADD', noise(pmap.outputs[0], w['noise'] * 4.0, 5.0, 0.6), 4.5, -1.3, clamp=True)
    sg = val('MULTIPLY', sg, val('ADD', lowr, val('MULTIPLY', cav, 1.5), clamp=True))
    grime = val('SUBTRACT', 1.0, val('MULTIPLY', sg, 0.5))            # thin streaks along the hull, up to ~25 % dark
    dark = val('MULTIPLY', val('MULTIPLY', val('SUBTRACT', 1.0, val('MULTIPLY', cav, 0.7)), grime),
               val('SUBTRACT', 1.0, val('MULTIPLY', heat, 0.9)))
    light = val('ADD', 1.0, val('MULTIPLY', edge, 0.8))
    mult = val('MULTIPLY', val('MULTIPLY', plate, patch), val('MULTIPLY', dark, light))
    mult.node.name = 'wear_mult'
    base = N.new('ShaderNodeMix')
    base.data_type, base.blend_type = 'RGBA', 'MULTIPLY'
    base.inputs[0].default_value = 1.0
    L.new(tint.outputs[0], base.inputs[6])
    L.new(mult, base.inputs[7])
    out = base.outputs[2]
    if marks:                                                           # (6) blocks and a band of a second colour
        b0, b1 = w['band']                       # one broad stripe and one thin one: sharp-edged, nothing spread over the hull
        band = val('MULTIPLY', val('GREATER_THAN', y, b0), val('LESS_THAN', y, b1))
        thin = val('MULTIPLY', val('GREATER_THAN', y, b1 + 22.0), val('LESS_THAN', y, b1 + 27.0))
        mask = val('MULTIPLY', val('ADD', band, thin, clamp=True), 0.95)
        mk = N.new('ShaderNodeMix')
        mk.data_type, mk.blend_type = 'RGBA', 'MULTIPLY'
        mk.inputs[0].default_value = 1.0
        mk.inputs[6].default_value = w['mark']
        L.new(mult, mk.inputs[7])
        mx = N.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        L.new(mask, mx.inputs[0])
        L.new(out, mx.inputs[6])
        L.new(mk.outputs[2], mx.inputs[7])
        out = mx.outputs[2]
    L.new(out, bsdf.inputs['Base Color'])
    r = val('MULTIPLY_ADD', noise(obj, 1.1, 5.0), 0.4, base_rough - 0.2)        # (4) roughness that varies
    r = val('SUBTRACT', val('MULTIPLY_ADD', cav, 0.2, r), val('MULTIPLY', edge, 0.12), clamp=True)
    L.new(r, bsdf.inputs['Roughness'])
    bump = N.new('ShaderNodeBump')                                      # (7) fine texture, far smaller than a plate
    bump.inputs['Strength'].default_value = 0.3
    bump.inputs['Distance'].default_value = 0.02
    L.new(noise(obj, 16.0, 8.0, 0.55), bump.inputs['Height'])
    L.new(bump.outputs['Normal'], bsdf.inputs['Normal'])


def material(name, prefix):
    mat = bpy.data.materials.get(prefix + name) or bpy.data.materials.new(prefix + name)
    color, metal, rough, emit, power = PALETTE[name]
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Roughness'].default_value = rough
    if emit:
        bsdf.inputs['Emission Color'].default_value = emit
        bsdf.inputs['Emission Strength'].default_value = power
    if (name.startswith('ceramic') or name == 'brushed_metal') and 'wear_tint' not in mat.node_tree.nodes:
        wear(mat, bsdf, color, WEAR, name.startswith('ceramic'), rough)
    mat.diffuse_color = color
    mat.metallic = metal
    mat.roughness = rough
    return mat


def hashf(a, b, c, seed):
    return ((a * 73856093 ^ b * 19349663 ^ c * 83492791 ^ seed * 2654435761)
            & 0xFFFFFF) / 0xFFFFFF


def lerp(a, b, t):
    return a + (b - a) * t


def table(points, y):
    if y <= points[0][0]:
        return points[0][1]
    for (y0, v0), (y1, v1) in zip(points, points[1:]):
        if y <= y1:
            return lerp(v0, v1, (y - y0) / (y1 - y0))
    return points[-1][1]


class Hull:
    """Collects lofted parts; plates have fixed density, mech cell size is solved."""

    def __init__(self, seed, prefix):
        self.seed = seed
        self.prefix = prefix
        self.rng = random.Random(seed)
        self.parts = []
        self.stats = {}

    def add(self, kind, mat, y0, y1, fa, **kw):
        s0 = fa(y0) if callable(fa) else fa
        s1 = fa(y1) if callable(fa) else fa
        d = dict(DEFAULTS)
        d.update(kw)
        d.update(kind=kind, mat=mat, y=(y0, y1), s0=s0, s1=s1)
        self.parts.append(d)

    def lathe(self, mat, at, prof, steps=48):
        d = dict(DEFAULTS)
        d.update(kind='lathe', mat=mat, at=at, prof=prof, steps=steps, c=1.0)
        self.parts.append(d)

    def disc(self, mat, at, r, thick, axis='y'):
        d = dict(DEFAULTS)
        d.update(kind='disc', mat=mat, at=at, r=r, thick=thick, axis=axis, c=1.0)
        self.parts.append(d)

    @staticmethod
    def dims(p):
        (a0, b0, z0, t0), (a1, b1, z1, t1) = p['s0'], p['s1']
        return (max(b0 - a0, b1 - a1), p['y'][1] - p['y'][0], max(t0 - z0, t1 - z1))

    def cells(self, p, h):
        n = [max(2, round(s / h)) for s in self.dims(p)]
        return n, 2 * (n[0] * n[1] + n[1] * n[2] + n[0] * n[2])

    def mech_faces(self, p, h):
        n, base = self.cells(p, h)
        per, grow = 5.0, 1.0
        for prob in p['tiers']:
            grow *= prob
            per += 4 * grow
        return base * per

    def solve(self, mech, target):
        lo, hi = 0.01, 200.0
        for _ in range(60):
            mid = (lo + hi) / 2
            total = sum(self.mech_faces(p, mid * p['c']) for p in mech)
            lo, hi = (mid, hi) if total > target else (lo, mid)
        return (lo + hi) / 2

    def build(self, target=TARGET_FACES):
        bms = [None] * len(self.parts)
        have = 0
        for i, p in enumerate(self.parts):
            if p['kind'] != 'mech':
                bms[i] = bmesh.new()
                self.make(bms[i], p, PLATE_H * p['c'])
                have += len(bms[i].faces)
        mech = [p for p in self.parts if p['kind'] == 'mech']
        scale = self.solve(mech, target - have)
        for i, p in enumerate(self.parts):
            if p['kind'] == 'mech':
                bms[i] = bmesh.new()
                self.make(bms[i], p, scale * p['c'])
        ys = [v.co.y for bm in bms for v in bm.verts]
        fit = LENGTH / (max(ys) - min(ys))
        mid = (max(ys) + min(ys)) / 2
        total = 0
        for i, (p, bm) in enumerate(zip(self.parts, bms)):
            for v in bm.verts:
                v.co = Vector((v.co.x, v.co.y - mid, v.co.z)) * fit
            if p['kind'] in ('plate', 'lathe'):
                for f in bm.faces:
                    f.smooth = True
            total += len(bm.faces)
            name = '%s%s_%03d' % (self.prefix, p['mat'], i)
            mesh = bpy.data.meshes.new(name)
            bm.to_mesh(mesh)
            bm.free()
            obj = bpy.data.objects.new(name, mesh)
            bpy.context.collection.objects.link(obj)
            mesh.materials.append(material(p['mat'], self.prefix))
        self.stats = dict(parts=len(self.parts), faces=total, plate_faces=have,
                          mech_scale=round(scale, 4), fit=round(fit, 4))
        print('BUILD', self.stats)

    def make(self, bm, p, h):
        kind = p['kind']
        if kind == 'disc':
            rot = Matrix.Rotation(math.pi / 2, 4, 'X' if p['axis'] == 'y' else 'Y')
            bmesh.ops.create_cone(
                bm, cap_ends=True, cap_tris=False, segments=48, radius1=p['r'],
                radius2=p['r'], depth=p['thick'],
                matrix=Matrix.Translation(p['at']) @ rot)
            return
        if kind == 'lathe':
            cx, cy, cz = p['at']
            verts = [bm.verts.new((cx + r, cy + y, cz)) for r, y in p['prof']]
            edges = [bm.edges.new((verts[i], verts[(i + 1) % len(verts)]))
                     for i in range(len(verts))]
            bmesh.ops.spin(bm, geom=verts + edges, cent=(cx, cy, cz), axis=(0, 1, 0),
                           dvec=(0, 0, 0), angle=math.tau, steps=p['steps'],
                           use_duplicate=False)
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            return
        n, _ = self.cells(p, h)
        v0, f0 = len(bm.verts), len(bm.faces)
        for axis in range(3):
            u, v = [i for i in range(3) if i != axis]
            for sign in (-0.5, 0.5):
                grid = bmesh.ops.create_grid(bm, x_segments=n[u], y_segments=n[v],
                                             size=1.0)
                verts = grid['verts']
                xs = [w.co.x for w in verts]
                ys = [w.co.y for w in verts]
                x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
                for w in verts:
                    q = [0.0, 0.0, 0.0]
                    q[u] = (w.co.x - x0) / (x1 - x0) - 0.5
                    q[v] = (w.co.y - y0) / (y1 - y0) - 0.5
                    q[axis] = sign
                    w.co = Vector(q)
        bm.verts.ensure_lookup_table()
        bmesh.ops.remove_doubles(bm, verts=bm.verts[v0:], dist=1e-5)
        bm.verts.ensure_lookup_table()
        bm.faces.ensure_lookup_table()
        faces = list(bm.faces[f0:])
        for w in bm.verts[v0:]:
            w.co = self.world(p, w.co)
        bmesh.ops.recalc_face_normals(bm, faces=faces)
        if kind == 'plate':
            self.bevel(bm, p)
        else:
            self.plates(bm, faces, h, p)

    @staticmethod
    def world(p, w):
        x, y, z = w
        if p['shape'] == 'cyl':
            big = max(abs(x), abs(z)) * 2
            length = math.hypot(x, z) * 2
            if length > 1e-9:
                x, z = x * big / length, z * big / length
        t = y + 0.5
        (a0, b0, z0, t0), (a1, b1, z1, t1) = p['s0'], p['s1']
        xa, xb = lerp(a0, a1, t), lerp(b0, b1, t)
        zb, zt = lerp(z0, z1, t), lerp(t0, t1, t)
        X = xa + (x + 0.5) * (xb - xa)
        Z = zb + (z + 0.5) * (zt - zb)
        frac = (x + 0.5) if p['side'] > 0 else (0.5 - x)
        Z -= p['slope'] * frac
        Z += p['crown'] * (1 - 4 * x * x) * (1 - 4 * y * y) * (z + 0.5)
        Y = p['y'][0] + t * (p['y'][1] - p['y'][0])
        if p['spin']:
            ang, (cx, cz) = p['spin']
            dx, dz = X - cx, Z - cz
            X = cx + dx * math.cos(ang) - dz * math.sin(ang)
            Z = cz + dx * math.sin(ang) + dz * math.cos(ang)
        return Vector((X, Y, Z))

    def bevel(self, bm, p):
        dx, dy, dz = self.dims(p)
        off = min(p['bevel'], 0.15 * min(dx, dy, dz))
        narrow = min(p['s0'][1] - p['s0'][0], p['s1'][1] - p['s1'][0])
        if off < 0.05 or narrow < 8.0:  # thin tapered wedges fail the flipped-face rule when bevelled
            return
        edges = [e for e in bm.edges
                 if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.7]
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=off, offset_type='OFFSET',
                            segments=2, profile=0.5, affect='EDGES')
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

    def plates(self, bm, faces, h, p):
        rng, g = self.rng, p['group']
        lo, hi = p['depth']
        tops = bmesh.ops.extrude_discrete_faces(bm, faces=faces)['faces']
        self.raise_tops(tops, h, p['gap'], rng, g, lo, hi, p['recess'])
        for tier, prob in enumerate(p['tiers'], 1):
            pick = [f for f in tops if rng.random() < prob]
            tops = bmesh.ops.extrude_discrete_faces(bm, faces=pick)['faces']
            self.raise_tops(tops, h * 0.4 ** tier, p['gap'] * 1.6, rng, g,
                            0.3, 0.9, p['recess'])

    def raise_tops(self, tops, h, gap, rng, g, lo, hi, recess):
        keep = 1 - gap
        for f in tops:
            c = f.calc_center_median()
            a, b, d0 = (w.co for w in f.verts[:3])
            n = (b - a).cross(d0 - b).normalized()
            key = hashf(math.floor(c.x / (h * g)), math.floor(c.y / (h * g)),
                        math.floor(c.z / (h * g)), self.seed)
            d = h * (lo + (hi - lo) * (0.7 * key + 0.3 * rng.random()))
            if rng.random() < recess:
                d = -d * 0.5
            for w in f.verts:
                w.co = c + (w.co - c) * keep + n * d


def nozzle(S, x, y, z, R, L):
    """Lathed bell: outer shell, rim, inner liner, ribs, rings, hot core falling off."""
    M, H = 'brushed_metal', 'heat_darkened'
    Rt = 0.55 * R
    k = R / 5.0
    S.lathe(M, (x, y, z), [(Rt + 0.9 * k, 0), (R, L), (R - 0.7 * k, L), (Rt, 0.3 * L), (Rt, 0.0)])
    for f in (0.45, 0.78):
        r = lerp(Rt + 0.9 * k, R, f)
        yy = f * L
        S.lathe(H, (x, y, z), [(r - 0.2 * k, yy - 0.3 * k), (r + 0.45 * k, yy - 0.3 * k),
                               (r + 0.45 * k, yy + 0.3 * k), (r - 0.2 * k, yy + 0.3 * k)],
                steps=32)

    def r_in(yy):
        return lerp(Rt, R - 0.7 * k, (yy - 0.3 * L) / (0.7 * L))
    for j in range(12):
        S.add('plate', M, y + 0.35 * L, y + L - 0.4 * k,
              lambda yy: (x + r_in(yy - y) - 0.9 * k, x + r_in(yy - y) + 0.3 * k,
                          z - 0.12 * k, z + 0.12 * k),
              spin=(j * math.tau / 12, (x, z)), c=0.5, bevel=0.03 * k)
    S.disc('engine_glow', (x, y + 0.10 * L, z), Rt - 0.1 * k, 0.25 * k)
    S.disc('engine_mid', (x, y + 0.145 * L, z), 0.72 * Rt, 0.25 * k)
    S.disc('engine_emissive', (x, y + 0.19 * L, z), 0.42 * Rt, 0.25 * k)


def build():
    S = Hull(SEED, PREFIX)
    rng = S.rng
    M, H = 'brushed_metal', 'heat_darkened'
    SHADES = ['ceramic_armor'] * 5 + ['ceramic_light'] * 3 + ['ceramic_dark'] * 2
    G = 0.35   # half panel gap
    T = 5.0    # plate thickness
    BOT = -38.0
    FLOOR = -28.0

    HW = [(-300, 24.0), (-260, 45.0), (-200, 72.0), (-60, 92.0), (200, 88.0), (330, 70.0), (372, 70.0)]
    DK = [(-300, 14.0), (-200, 28.0), (0, 42.0), (330, 40.0), (372, 40.0)]
    hw = lambda y: table(HW, y)
    dk = lambda y: table(DK, y)
    tw = lambda y: max(10.0, min(30.0, 10.0 + (y + 290) * 0.3))   # lance trench half width

    def xm(y):
        f = 1.0 - 0.55 * min(1.0, max(0.0, (y + 250) / 40))
        return tw(y) + 1.0 + f * (hw(y) - tw(y) - 2.0)

    def cuts(a, b):
        n = max(1, round((b - a) / 45.0))
        w = [rng.uniform(0.65, 1.35) for _ in range(n)]
        ys = [a]
        for k in range(n):
            ys.append(ys[-1] + (b - a) * w[k] / sum(w))
        ys[-1] = b
        return ys

    def course(a, b, edge, top, bot, side, slope=0.0, crown=0.0, miss=0.0, feat=0.0):
        ys = cuts(a, b)
        for y0, y1 in zip(ys, ys[1:]):
            ya, yb = y0 + G, y1 - G

            def sec(y):
                xin, xout = edge(y)
                xa, xb = sorted((side * (xin + G), side * (xout - G)))
                return (xa, xb, bot(y), top(y))
            if miss and rng.random() < miss:
                S.add('mech', M, ya, yb,
                      lambda y: (sec(y)[0], sec(y)[1], sec(y)[3] - 14.0, sec(y)[3] - 3.0),
                      c=2.0, recess=0.25, tiers=(0.6, 0.4), side=side)
                for wy in (ya, yb - 2.0):
                    S.add('plate', H, wy, wy + 2.0,
                          lambda y: (sec(y)[0], sec(y)[1], sec(y)[3] - 3.0, sec(y)[3] - 0.5),
                          side=side, bevel=0.2)
                continue
            S.add('plate', rng.choice(SHADES), ya, yb, sec, slope=slope, crown=crown,
                  side=side)
            if feat and rng.random() < feat and (edge((ya + yb) / 2)[1] - edge((ya + yb) / 2)[0]) > 14.0:
                yc = (ya + yb) / 2
                xin, xout = edge(yc)
                cx, w = side * (xin + xout) / 2, (xout - xin) * 0.55
                r = rng.random()
                if r < 0.4:
                    ln = rng.uniform(9.0, 16.0)
                    S.add('plate', rng.choice(SHADES), yc - ln / 2, yc + ln / 2,
                          lambda y: (cx - w / 2, cx + w / 2, top(y) - 0.3, top(y) + 0.6),
                          bevel=0.2, c=1.5)
                elif r < 0.7:
                    ln = rng.uniform(10.0, 18.0)
                    S.add('mech', H, yc - ln / 2, yc + ln / 2,
                          lambda y: (cx - w / 2, cx + w / 2, top(y) - 1.2, top(y) + 0.4),
                          c=2.0, recess=0.3, tiers=(0.6, 0.4))
                elif xout - xin > 24:  # heavy turret with twin barrels
                    t = top(yc)
                    S.add('mech', M, yc - 7, yc + 7, (cx - 7, cx + 7, t - 1.0, t + 5.5),
                          shape='cyl', c=1.5, tiers=(0.5, 0.3))
                    for dxb in (-2.4, 2.4):
                        S.add('mech', H, yc - 26, yc - 5,
                              (cx + dxb - 0.9, cx + dxb + 0.9, t + 2.0, t + 3.8),
                              shape='cyl', c=1.0, tiers=(0.4,))

    # ---- core frame --------------------------------------------------------
    S.add('plate', H, -300, -250, lambda y: (-hw(y) + 1.0, hw(y) - 1.0, BOT, dk(y) - 5.0),
          c=6, bevel=0.0)
    stations = [-250, -120, 0, 150, 330]
    for y0, y1 in zip(stations, stations[1:]):
        S.add('plate', H, y0, y1, lambda y: (-tw(y) - 0.5, tw(y) + 0.5, BOT, FLOOR),
              c=6, bevel=0.0)
        for s in (-1, 1):
            S.add('plate', H, y0, y1,
                  lambda y: tuple(sorted((s * tw(y), s * (hw(y) - 1.0)))) + (BOT, dk(y) - 5.0),
                  c=6, bevel=0.0, side=s)

    # ---- armour courses ------------------------------------------------------------
    bridge = (70, 210)
    for s in (-1, 1):
        course(-300, -250, lambda y: (0.0, hw(y)), dk, lambda y: dk(y) - T, s, crown=1.2)
        course(-250, 330, lambda y: (tw(y) + 1.0, xm(y)), dk, lambda y: dk(y) - T, s,
               crown=1.0, miss=0.08, feat=0.55)
        course(-210, 330, lambda y: (xm(y) + 1.0, hw(y) - 1.0), dk, lambda y: dk(y) - T, s,
               slope=16.0, crown=0.6, miss=0.07)
        topf = lambda y: dk(y) - 12.0
        botu = lambda y: min(0.0, dk(y) - 24.0)
        course(-300, 330, lambda y: (hw(y) - 4.0, hw(y)), topf, botu, s)
        course(-300, 330, lambda y: (hw(y) - 4.0, hw(y)), lambda y: botu(y) - 1.0,
               lambda y: BOT, s)
        course(-300, 330, lambda y: (1.0, hw(y) - 4.0), lambda y: BOT + 2.0,
               lambda y: BOT - 3.0, s)  # belly
        # terraces: two stepped plate courses over the deck lanes
        course(-140, 250, lambda y: (tw(y) + 6.0, xm(y) - 4.0), lambda y: dk(y) + 16.0,
               lambda y: dk(y) - 1.0, s, crown=0.8, feat=0.5)
        course(-70, 190, lambda y: (tw(y) + 16.0, xm(y) - 14.0), lambda y: dk(y) + 30.0,
               lambda y: dk(y) + 15.0, s, crown=0.6, feat=0.4)
        # step courses filling the well between the terraces and the outer lane
        course(-120, 280, lambda y: (tw(y) + 0.8, tw(y) + 5.2), lambda y: dk(y) + 8.0,
               lambda y: dk(y) - 1.0, s, crown=0.5)
        course(-100, 270, lambda y: (xm(y) - 3.5, xm(y) + 0.8), lambda y: dk(y) + 7.0,
               lambda y: dk(y) - 1.0, s, crown=0.5)
        # lower hull: a dark keel wedge below the belly, wider than the lance trench
        course(-230, 300, lambda y: (tw(y) + 2.0, hw(y) * 0.6), lambda y: BOT - 2.0,
               lambda y: BOT - 16.0, s, crown=1.0)
        # gun batteries: turrets with twin barrels along both terraces
        for yc in range(-110, 240, 38):
            cx = s * (tw(yc) + 6.0 + xm(yc) - 4.0) / 2
            t = dk(yc) + 16.0
            S.add('mech', M, yc - 6, yc + 6, (cx - 6, cx + 6, t - 1.0, t + 6.0), shape='cyl',
                  c=1.2, tiers=(0.5, 0.3))
            for dxb in (-2.2, 2.2):
                S.add('mech', H, yc - 24, yc - 4,
                      (cx + dxb - 0.9, cx + dxb + 0.9, t + 2.0, t + 3.8), shape='cyl',
                      c=0.9, tiers=(0.4,))
        # lit windows for scale: rows of small emissive panes along the flank and the tower
        for y in range(-200, 300, 11):
            S.add('plate', 'engine_glow', y, y + 4.0,
                  lambda yy: tuple(sorted((s * (hw(yy) - 0.3), s * (hw(yy) + 0.3))))
                  + (dk(yy) - 17.0, dk(yy) - 15.8), bevel=0.0, c=1.0, side=s)
        for y in range(bridge[0] + 8, bridge[1] - 8, 12):
            for z0 in (6.0, 16.0):
                S.add('plate', 'engine_glow', y, y + 5.0,
                      lambda yy: tuple(sorted((s * 52.0, s * 52.7))) + (dk(yy) + z0, dk(yy) + z0 + 1.4),
                      bevel=0.0, c=1.0, side=s)
        for y in [150 + 5.5 * i for i in range(34)]:  # radiator fins on the flank aft
            S.add('plate', M, y, y + 1.4,
                  lambda yy: tuple(sorted((s * (hw(yy) - 4.0), s * (hw(yy) + 3.0))))
                  + (-30.0, dk(yy) - 25.0), c=0.8, bevel=0.1, side=s)

    # ---- scorch patches ---------------------------------------------------------------
    for _ in range(10):
        y = rng.uniform(-180, 300)
        s = rng.choice((-1, 1))
        cx = s * (tw(y) + 1.0 + xm(y)) / 2
        S.add('plate', H, y - rng.uniform(6, 12), y + rng.uniform(6, 12),
              lambda yy: (cx - 8, cx + 8, dk(yy) - 0.4, dk(yy) + 0.6), bevel=0.2, c=1.2)

    # ---- the lance: housing, coil rings, prongs, red aperture --------------------------------
    S.add('mech', M, -352, -20, (-23, 23, -23, 23), shape='cyl', c=2.2, tiers=(0.5, 0.3))
    S.add('mech', M, -250, 150, lambda y: (-26, 26, FLOOR - 0.5, FLOOR + 12), c=2.5,
          tiers=(0.6, 0.4))
    for i in range(9):
        y = -320 + i * 34
        S.add('mech', M, y, y + 11, (-27, 27, -27, 27), shape='cyl', c=1.6, tiers=(0.4, 0.2))
    for i in range(8):
        y = -300 + i * 34
        S.add('plate', H, y + 11, y + 34, (-24.2, 24.2, -24.2, 24.2), shape='cyl', c=2.0,
              bevel=0.0)
    for sx in (-1, 1):  # prongs framing the aperture
        S.add('plate', H, -352, -318, (sx * 25 - 2.5, sx * 25 + 2.5, -7, 7), c=0.8, bevel=0.3)
        S.add('plate', H, -352, -318, (-7, 7, sx * 25 - 2.5, sx * 25 + 2.5), c=0.8, bevel=0.3)
    S.lathe(H, (0, -352, 0), [(17.5, -2.0), (24.0, -2.0), (24.0, 3.0), (17.5, 3.0)], steps=48)
    S.disc('weapon_red', (0, -354.2, 0), 17.0, 1.0)
    S.lathe('weapon_red', (0, -352, 0), [(14.0, -1.8), (16.5, -1.8), (16.5, -0.6), (14.0, -0.6)],
            steps=48)

    # ---- ziggurat tower bridging the trench aft of the lance -----------------------------
    d = lambda y: dk(y)
    S.add('plate', 'ceramic_dark', bridge[0], bridge[1], lambda y: (-52, 52, d(y) - 2, d(y) + 22),
          crown=1.5)
    S.add('plate', 'ceramic_armor', bridge[0] + 20, bridge[1] - 20,
          lambda y: (-38, 38, d(y) + 21, d(y) + 44), crown=1.2)
    S.add('plate', 'ceramic_light', bridge[0] + 38, bridge[1] - 38,
          lambda y: (-24, 24, d(y) + 43, d(y) + 66), crown=1.0)
    S.add('plate', 'engine_glow', bridge[0] + 36, bridge[0] + 38.5,
          lambda y: (-20, 20, d(y) + 48, d(y) + 60), bevel=0.0, c=1.0)
    S.add('mech', M, 140, 144, (-3, 3, 107, 175), shape='cyl', c=0.9, tiers=(0.3,))
    for sx in (-1, 1):
        S.add('mech', H, bridge[0] + 10, bridge[1] - 10,
              lambda y: tuple(sorted((sx * 52, sx * 53.5))) + (d(y) - 1, d(y) + 20), c=2.0,
              recess=0.3, tiers=(0.6, 0.4), side=sx)

    # ---- stepped engine block and five nozzles ------------------------------------------------
    S.add('plate', 'ceramic_dark', 325, 345, (-69, 69, BOT + 2, 38.0), crown=1.0)
    S.add('plate', 'ceramic_armor', 344, 360, (-66, 66, BOT + 6, 30.0), crown=0.8)
    S.add('plate', 'ceramic_dark', 359, 370, (-64, 64, BOT + 10, 24.0), crown=0.6)
    S.add('mech', H, 369, 373, (-63, 63, BOT + 11, 23.0), c=2.0, tiers=(0.6, 0.4))
    for s in (-1, 1):
        S.add('mech', M, 327, 343, lambda y: tuple(sorted((s * 20, s * 66))) + (37.5, 38.6),
              c=1.6, recess=0.3, tiers=(0.6, 0.4), side=s)
    nozzle(S, 0.0, 372.0, 0.0, 16.0, 30.0)
    for s in (-1, 1):
        nozzle(S, s * 30.0, 372.0, -2.0, 12.0, 24.0)
        nozzle(S, s * 53.0, 372.0, 4.0, 9.0, 18.0)
    S.build()
