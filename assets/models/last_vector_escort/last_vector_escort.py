"""Hunter-class escort of the enemy fleet, The Last Vector (v2).

Metres, Z up, bow toward -Y, ~120 m long. Same construction as the hero:
smooth bevelled armour plates lofted along Y over a dark core, medium features
(vents, hatches, fins), dense machinery only in pockets, the dorsal channel and the
engine bays, lathed nozzles. Swept blades and gun spines are joined to the hull by
root plates and struts that overlap it. ~1,000,000 evaluated faces; the mech cell
size is solved to hit the target.
"""
import math
import random
import bpy
import bmesh
from mathutils import Matrix, Vector

SEED = 5202
TARGET_FACES = 1_000_000
LENGTH = 120.0
PLATE_H = 0.3
PREFIX = 'escort_'
PALETTE = {  # name: (base colour, metallic, roughness, emission colour, strength)
    'ceramic_armor': ((0.20, 0.035, 0.03, 1), 0.0, 0.40, None, 0),
    'ceramic_light': ((0.32, 0.06, 0.045, 1), 0.0, 0.38, None, 0),
    'ceramic_dark': ((0.07, 0.06, 0.065, 1), 0.0, 0.44, None, 0),
    'brushed_metal': ((0.30, 0.30, 0.32, 1), 1.0, 0.34, None, 0),
    'heat_darkened': ((0.04, 0.035, 0.035, 1), 0.7, 0.55, None, 0),
    'engine_emissive': ((1.0, 0.8, 0.5, 1), 0.0, 0.2, (1.0, 0.7, 0.35, 1), 30.0),
    'engine_mid': ((1.0, 0.4, 0.1, 1), 0.0, 0.2, (1.0, 0.4, 0.1, 1), 9.0),
    'engine_glow': ((0.9, 0.2, 0.05, 1), 0.0, 0.2, (0.9, 0.2, 0.05, 1), 3.0),
}
DEFAULTS = dict(shape='box', slope=0.0, crown=0.0, side=1, bevel=0.14, c=1.0,
                tiers=(0.5, 0.3), depth=(0.05, 0.28), gap=0.1, recess=0.0,
                group=7, spin=None, steps=48)


WEAR = dict(noise=0.2, stern_y=58.0, stern_len=45.0, mark_scale=0.06, mark=(1.8, 0.20, 0.12, 1),
            band=(-8.0, -1.0))   # R2: wear parameters (object coordinates, metres)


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
    plate = val('MULTIPLY_ADD', rand, 0.5, 0.75)                        # (1) each plate its own shade, +-25 %
    odd = val('LESS_THAN', val('FRACT', val('MULTIPLY', rand, 13.7)), 0.1667)   # one plate in six: another batch
    sel = val('FRACT', val('MULTIPLY', rand, 5.9))
    plate = val('MULTIPLY', plate, val('ADD', 1.0, val('MULTIPLY', odd, val('MULTIPLY_ADD', sel, 0.9, -0.45))))
    pmap = N.new('ShaderNodeMapping')                                   # grime streaks run along the hull (Y), 10x
    pmap.inputs['Scale'].default_value = (1.0, 0.1, 1.0)
    L.new(obj, pmap.inputs['Vector'])
    zz = sy.outputs['Z']
    patch = val('MULTIPLY_ADD', noise(obj, w['noise'], 3.0), 1.5, 0.25)    # (1) soft patches across plates
    scuff = val('MULTIPLY_ADD', noise(obj, 1.3, 6.0), 0.8, 0.6)         # (1)/(2) scuffs and soot at metre scale
    patch = val('MULTIPLY', patch, scuff)
    edge = val('MULTIPLY', val('SUBTRACT', point, 0.5), 6.0, clamp=True)    # (3) convex edges
    cav = val('MULTIPLY', val('SUBTRACT', point, 0.5), -6.0, clamp=True)    # (2) concave corners and recesses
    heat_t = val('DIVIDE', val('SUBTRACT', y, w['stern_y'] - w['stern_len']), w['stern_len'], clamp=True)
    streak = val('MULTIPLY_ADD', noise(obj, w['noise'] * 3.0, 4.0), 0.9, 0.55)
    heat = val('MULTIPLY', val('SQRT', heat_t), streak, clamp=True)   # (5) stern staining
    lowr = val('MULTIPLY_ADD', zz, -0.04, 0.85, clamp=True)            # lower hull dirtier
    sg = val('MULTIPLY_ADD', noise(pmap.outputs[0], w['noise'] * 4.0, 5.0, 0.6), 4.5, -1.3, clamp=True)
    sg = val('MULTIPLY', sg, val('ADD', lowr, val('MULTIPLY', cav, 1.5), clamp=True))
    grime = val('SUBTRACT', 1.0, val('MULTIPLY', sg, 0.85))           # broad streaks, up to ~40 % dark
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
        vor = N.new('ShaderNodeTexVoronoi')
        vor.distance = 'CHEBYCHEV'
        vor.inputs['Scale'].default_value = w['mark_scale']
        L.new(obj, vor.inputs['Vector'])
        sep = N.new('ShaderNodeSeparateColor')
        L.new(vor.outputs['Color'], sep.inputs['Color'])
        blocks = val('GREATER_THAN', sep.outputs['Red'], 0.72)
        b0, b1 = w['band']
        band = val('MULTIPLY', val('GREATER_THAN', y, b0), val('LESS_THAN', y, b1))
        mask = val('MULTIPLY', val('ADD', blocks, band, clamp=True), 0.95)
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
        lo, hi = 0.01, 80.0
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
        off = min(p['bevel'], 0.3 * min(dx, dy, dz))
        narrow = min(p['s0'][1] - p['s0'][0], p['s1'][1] - p['s1'][0])
        if off < 0.02 or narrow < 2.2:  # thin tapered wedges fail the flipped-face rule when bevelled
            return
        edges = [e for e in bm.edges
                 if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.7]
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=off, offset_type='OFFSET',
                            segments=2, profile=0.5, affect='EDGES')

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
    S.lathe(M, (x, y, z), [(Rt + 0.9, 0), (R, L), (R - 0.7, L), (Rt, 0.3 * L), (Rt, 0.0)])
    for f in (0.45, 0.78):
        r = lerp(Rt + 0.9, R, f)
        yy = f * L
        S.lathe(H, (x, y, z), [(r - 0.2, yy - 0.3), (r + 0.45, yy - 0.3),
                               (r + 0.45, yy + 0.3), (r - 0.2, yy + 0.3)], steps=32)

    def r_in(yy):
        return lerp(Rt, R - 0.7, (yy - 0.3 * L) / (0.7 * L))
    for k in range(12):
        S.add('plate', M, y + 0.35 * L, y + L - 0.4,
              lambda yy: (x + r_in(yy - y) - 0.9, x + r_in(yy - y) + 0.3, z - 0.12, z + 0.12),
              spin=(k * math.tau / 12, (x, z)), c=0.5, bevel=0.03)
    S.disc('engine_glow', (x, y + 0.10 * L, z), Rt - 0.1, 0.25)
    S.disc('engine_mid', (x, y + 0.145 * L, z), 0.72 * Rt, 0.25)
    S.disc('engine_emissive', (x, y + 0.19 * L, z), 0.42 * Rt, 0.25)


def build():
    S = Hull(SEED, PREFIX)
    rng = S.rng
    M, H = 'brushed_metal', 'heat_darkened'
    SHADES = ['ceramic_armor'] * 5 + ['ceramic_light'] * 2 + ['ceramic_dark'] * 3
    G = 0.1

    HW = [(-62, 1.4), (-48, 4.5), (-30, 8.0), (0, 10.5), (40, 11.0), (58, 11.0)]
    DK = [(-62, 2.0), (-40, 3.4), (0, 5.0), (40, 5.6), (58, 5.6)]
    hw = lambda y: table(HW, y)
    dk = lambda y: table(DK, y)
    tw = lambda y: max(1.6, min(3.0, 1.6 + (y + 40) * 0.03))   # dorsal machinery channel

    def cuts(a, b):
        n = max(1, round((b - a) / 14.0))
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
                      lambda y: (sec(y)[0], sec(y)[1], sec(y)[3] - 3.0, sec(y)[3] - 0.8),
                      c=0.8, recess=0.25, tiers=(0.6, 0.4), side=side)
                for wy in (ya, yb - 0.4):
                    S.add('plate', H, wy, wy + 0.4,
                          lambda y: (sec(y)[0], sec(y)[1], sec(y)[3] - 0.8, sec(y)[3] - 0.12),
                          side=side, bevel=0.04)
                continue
            S.add('plate', rng.choice(SHADES), ya, yb, sec, slope=slope, crown=crown,
                  side=side)
            if feat and rng.random() < feat:
                yc = (ya + yb) / 2
                xin, xout = edge(yc)
                cx, w = side * (xin + xout) / 2, (xout - xin) * 0.55
                if rng.random() < 0.55:
                    ln = rng.uniform(2.0, 3.6)
                    S.add('plate', rng.choice(SHADES), yc - ln / 2, yc + ln / 2,
                          lambda y: (cx - w / 2, cx + w / 2, top(y) - 0.06, top(y) + 0.13),
                          bevel=0.05, c=0.6)
                else:
                    ln = rng.uniform(2.4, 4.0)
                    S.add('mech', H, yc - ln / 2, yc + ln / 2,
                          lambda y: (cx - w / 2, cx + w / 2, top(y) - 0.25, top(y) + 0.1),
                          c=0.6, recess=0.3, tiers=(0.6, 0.4))

    # core frame
    S.add('plate', H, -62, -45, lambda y: (-hw(y) + 0.4, hw(y) - 0.4, -5, dk(y) - 1.2),
          c=4, bevel=0.0)
    for y0, y1 in ((-45, -15), (-15, 25), (25, 58)):
        S.add('plate', H, y0, y1, lambda y: (-tw(y) - 0.1, tw(y) + 0.1, -5, dk(y) - 4.5),
              c=4, bevel=0.0)
        for s in (-1, 1):
            S.add('plate', H, y0, y1,
                  lambda y: tuple(sorted((s * tw(y), s * (hw(y) - 0.4)))) + (-5, dk(y) - 1.2),
                  c=4, bevel=0.0, side=s)

    xm = lambda y: tw(y) + 0.25 + 0.5 * (hw(y) - tw(y) - 0.45)
    for s in (-1, 1):
        course(-62, -45, lambda y: (0.0, hw(y)), dk, lambda y: dk(y) - 1.2, s, crown=0.2)
        course(-45, 58, lambda y: (tw(y) + 0.25, xm(y)), dk, lambda y: dk(y) - 1.2, s,
               crown=0.2, miss=0.09, feat=0.6)
        course(-30, 58, lambda y: (xm(y) + 0.2, hw(y) - 0.2), dk, lambda y: dk(y) - 1.2, s,
               slope=2.2, crown=0.1, miss=0.07)
        course(-62, 58, lambda y: (hw(y) - 0.9, hw(y)), lambda y: dk(y) - 2.2,
               lambda y: -5.0, s)
        course(-62, 58, lambda y: (0.3, hw(y) - 0.8), lambda y: -4.2, lambda y: -5.6, s)
        for y in range(-20, 50, 4):  # radiator fins on the flank
            S.add('plate', M, y, y + 0.25,
                  lambda yy: tuple(sorted((s * (hw(yy) - 0.8), s * (hw(yy) + 0.6))))
                  + (-3.5, dk(yy) - 3.5), c=0.6, bevel=0.04, side=s)

    # dorsal channel machinery, spinal gun, forward lance
    S.add('mech', M, -45, 56, lambda y: (-1.7, 1.7, dk(y) - 4.4, dk(y) - 1.6), c=0.8,
          tiers=(0.6, 0.4))
    for sx in (-1, 1):
        S.add('plate', M, -45, 56, lambda y: tuple(sorted((sx * 0.5, sx * 1.1)))
              + (dk(y) - 4.6, dk(y) - 0.4), bevel=0.06, side=sx)
    S.add('mech', M, -90, -52, (-1.3, 1.3, 0.6, 3.2), shape='cyl', c=0.45, tiers=(0.4, 0.2))
    S.add('mech', H, -96, -88, (-1.0, 1.0, 0.8, 3.0), shape='cyl', c=0.4, tiers=(0.4,))
    S.add('plate', 'engine_glow', -96.3, -96.0, (-0.8, 0.8, 0.9, 2.9), bevel=0.0, c=0.6)

    # swept blades with root plates, struts and gun spines, all overlapping the hull
    for s in (-1, 1):
        wing_in = lambda y: hw(y) - 3.5
        wing_out = lambda y: lerp(hw(y) + 6.0, hw(y) + 26.0, y / 50.0)
        for y0, y1 in ((-2, 14), (14, 32), (32, 50)):
            S.add('plate', rng.choice(SHADES), y0 + G, y1 - G,
                  lambda y: tuple(sorted((s * wing_in(y), s * (wing_out(y) - G)))) + (-0.6, 0.8),
                  crown=0.08, side=s)
            S.add('mech', H, y0 + G, y1 - G,
                  lambda y: tuple(sorted((s * (hw(y) + 0.5), s * (wing_out(y) - 1.0))))
                  + (-3.0, -0.4), c=0.8, recess=0.2, tiers=(0.6, 0.4), side=s)
        for y0 in (4, 30):
            S.add('plate', M, y0, y0 + 4, lambda y: tuple(sorted((s * (hw(y) - 4.0),
                  s * (wing_out(y) - 2.5)))) + (-4.5, 0.2), c=0.7, bevel=0.08, side=s)
        gx = s * lerp(hw(40) + 6.0, hw(40) + 26.0, 0.8)
        sx0 = s * (hw(33) + 14.0)
        S.add('mech', M, 14, 56, (gx - 1.8, gx + 1.8, -4.2, -0.6), shape='cyl', c=0.5,
              tiers=(0.5, 0.3))
        S.add('mech', H, -12, 14, (gx - 0.55, gx + 0.55, -3.2, -1.7), shape='cyl', c=0.35,
              tiers=(0.4,))
        S.add('plate', M, 30, 36, (min(gx, sx0) - 0.5, max(gx, sx0) + 0.5, -3.8, -0.6),
              c=0.7, bevel=0.08)  # strut from the blade to the gun spine
        S.disc('engine_mid', (gx, 56.4, -2.4), 1.4, 0.25)

    # engine block and nozzles
    S.add('plate', 'ceramic_dark', 52, 60, (-12.5, 12.5, -4.8, 5.2), crown=0.1)
    S.add('mech', H, 59.4, 61.0, (-12.2, 12.2, -4.5, 4.9), c=0.55, tiers=(0.6, 0.4))
    nozzle(S, 0.0, 60.0, 0.2, 3.4, 7.0)
    for s in (-1, 1):
        nozzle(S, s * 7.2, 60.0, 0.0, 2.4, 5.0)
    S.build()
