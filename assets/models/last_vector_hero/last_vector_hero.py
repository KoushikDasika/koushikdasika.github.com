"""Kestrel-class gunship "Vector": the scarred hero of The Last Vector (v2).

Metres, Z up, bow toward -Y, ~180 m long. Seeded and procedural.
Surface in three sizes:
  large   smooth bevelled, slightly crowned armour plates (12-30 m, thin even gaps)
  medium  hatches, vents, turrets, radiator fins, pipes, sensor blisters
  small   dense machinery ("mech" parts: grids cut into raised panels) only in the
          spine trench, missing-plate pockets, engine bays and nozzles
Every part is lofted between two rectangular sections along Y, so plates follow the
hull profile. One mesh per part. The mech cell size is solved so the total lands on
~1,000,000 evaluated faces; plates, lathes and discs have fixed density.
Materials: three ceramic shades, brushed_metal, heat_darkened, engine emissives.
"""
import math
import random
import bpy
import bmesh
from mathutils import Matrix, Vector

SEED = 5101
TARGET_FACES = 1_000_000
LENGTH = 180.0
PLATE_H = 0.4      # plate cell size in metres (before the part's own factor c)
PREFIX = 'hero_'
PALETTE = {  # name: (base colour, metallic, roughness, emission colour, strength)
    'ceramic_armor': ((0.72, 0.70, 0.64, 1), 0.0, 0.42, None, 0),
    'ceramic_light': ((0.82, 0.80, 0.75, 1), 0.0, 0.40, None, 0),
    'ceramic_dark': ((0.56, 0.54, 0.50, 1), 0.0, 0.46, None, 0),
    'brushed_metal': ((0.42, 0.45, 0.50, 1), 1.0, 0.32, None, 0),
    'heat_darkened': ((0.05, 0.045, 0.045, 1), 0.7, 0.55, None, 0),
    'engine_emissive': ((0.7, 0.85, 1.0, 1), 0.0, 0.2, (0.6, 0.8, 1.0, 1), 30.0),
    'engine_mid': ((0.2, 0.5, 1.0, 1), 0.0, 0.2, (0.25, 0.55, 1.0, 1), 9.0),
    'engine_glow': ((0.1, 0.3, 1.0, 1), 0.0, 0.2, (0.1, 0.3, 1.0, 1), 3.0),
}
DEFAULTS = dict(shape='box', slope=0.0, crown=0.0, side=1, bevel=0.14, c=1.0,
                tiers=(0.5, 0.3), depth=(0.05, 0.28), gap=0.1, recess=0.0,
                group=7, spin=None, steps=48)


WEAR = dict(noise=0.15, stern_y=91.0, stern_len=70.0, mark_scale=0.04, mark=(0.30, 0.45, 0.80, 1),
            band=(24.0, 30.0))   # R2: wear parameters (object coordinates, metres)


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

    # ---- part declarations -------------------------------------------------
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

    # ---- sizing -------------------------------------------------------------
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

    # ---- building -------------------------------------------------------------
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
        if off < 0.02:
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
    M, H, E = 'brushed_metal', 'heat_darkened', 'engine_emissive'
    SHADES = ['ceramic_armor'] * 5 + ['ceramic_light'] * 3 + ['ceramic_dark'] * 2
    G = 0.12  # half panel gap

    HW = [(-101, 2.4), (-80, 6.0), (-60, 11.0), (-20, 16.5), (40, 20.5), (92, 21.0), (115, 21.0)]
    DK = [(-101, 3.5), (-60, 6.5), (-20, 9.0), (40, 10.0), (92, 10.5), (115, 10.5)]

    def hw(y):
        return table(HW, y)

    def dk(y):
        return table(DK, y)

    def tw(y):  # spine trench half width
        return max(2.4, min(5.2, 2.4 + (y + 90) * 0.06))

    def cuts(a, b, lo=12.0, hi=30.0):
        n = max(1, round((b - a) / 21.0))
        w = [rng.uniform(0.65, 1.35) for _ in range(n)]
        ys = [a]
        for k in range(n):
            ys.append(ys[-1] + (b - a) * w[k] / sum(w))
        ys[-1] = b
        return ys

    def course(a, b, edge, top, bot, side, slope=0.0, crown=0.0, miss=0.0, feat=0.0,
               skip=None):
        ys = cuts(a, b)
        for y0, y1 in zip(ys, ys[1:]):
            ya, yb = y0 + G, y1 - G

            def sec(y):
                xin, xout = edge(y)
                xa, xb = sorted((side * (xin + G), side * (xout - G)))
                return (xa, xb, bot(y), top(y))
            if skip and skip(y0, y1):
                continue
            if miss and rng.random() < miss:
                s0, s1 = sec(ya), sec(yb)
                lo = lambda s: (s[0], s[1], s[3] - 3.6, s[3] - 1.0)
                S.add('mech', M, ya, yb, lambda y: lo(sec(y)), c=0.8, recess=0.25,
                      tiers=(0.6, 0.4), side=side)
                for wy in (ya, yb - 0.5):
                    S.add('plate', H, wy, wy + 0.5,
                          lambda y: (sec(y)[0], sec(y)[1], sec(y)[3] - 1.0, sec(y)[3] - 0.15),
                          side=side, bevel=0.05)
                continue
            sa = sec(ya)
            thin = min(sa[1] - sa[0], sa[3] - sa[2]) < 3.6   # narrow or low plates trip the flipped-face check when bevelled
            S.add('plate', rng.choice(SHADES), ya, yb, sec, slope=slope, crown=crown,
                  side=side, **({'bevel': 0.0} if thin else {}))
            if feat and rng.random() < feat:
                feature((ya + yb) / 2, edge, top, side)

    def feature(yc, edge, top, side):
        xin, xout = edge(yc)
        cx = side * (xin + xout) / 2
        w = (xout - xin) * 0.6
        kind = rng.random()
        if kind < 0.45:  # hatch
            ln = rng.uniform(2.6, 4.5)
            S.add('plate', rng.choice(SHADES), yc - ln / 2, yc + ln / 2,
                  lambda y: (cx - w / 2, cx + w / 2, top(y) - 0.08, top(y) + 0.16),
                  bevel=0.06, c=0.6)
        elif kind < 0.75:  # vent
            ln = rng.uniform(3.0, 5.0)
            S.add('mech', H, yc - ln / 2, yc + ln / 2,
                  lambda y: (cx - w / 2, cx + w / 2, top(y) - 0.3, top(y) + 0.12),
                  c=0.6, recess=0.3, tiers=(0.6, 0.4))
        elif xout - xin > 5:  # point-defence turret with twin barrels
            t = top(yc)
            S.add('mech', M, yc - 1.6, yc + 1.6, (cx - 1.6, cx + 1.6, t - 0.3, t + 1.3),
                  shape='cyl', c=0.5, tiers=(0.5, 0.3))
            for dxb in (-0.5, 0.5):
                S.add('mech', H, yc - 4.8, yc - 1.0,
                      (cx + dxb - 0.2, cx + dxb + 0.2, t + 0.55, t + 0.95), shape='cyl',
                      c=0.35, tiers=(0.4,))

    # ---- core frame: dark body seen in the panel gaps -----------------------
    stations = [-90, -60, -20, 40, 92]
    S.add('plate', H, -101, -90, lambda y: (-hw(y) + 0.5, hw(y) - 0.5, -9, dk(y) - 1.4),
          c=4, bevel=0.0)
    for y0, y1 in zip(stations, stations[1:]):
        S.add('plate', H, y0, y1, lambda y: (-tw(y) - 0.1, tw(y) + 0.1, -9, dk(y) - 7.2),
              c=4, bevel=0.0)
        for s in (-1, 1):
            S.add('plate', H, y0, y1,
                  lambda y: tuple(sorted((s * tw(y), s * (hw(y) - 0.5)))) + (-9, dk(y) - 1.4),
                  c=4, bevel=0.0, side=s)

    # ---- armour courses ---------------------------------------------------------
    course(-101, -90, lambda y: (0.0, hw(y)), lambda y: dk(y), lambda y: dk(y) - 1.5, 1,
           crown=0.3)  # prow cap, right half
    course(-101, -90, lambda y: (0.0, hw(y)), lambda y: dk(y), lambda y: dk(y) - 1.5, -1,
           crown=0.3)
    def xm(y):  # lane1/lane2 boundary; lane1 takes the whole deck on the narrow prow
        f = 1.0 - 0.55 * min(1.0, max(0.0, (y + 76) / 10))
        return tw(y) + 0.3 + f * (hw(y) - tw(y) - 0.5)
    bridge = (28, 56)
    for s in (-1, 1):
        skip = (lambda y0, y1: y0 >= bridge[0] - 0.1 and y1 <= bridge[1] + 0.1) if s > 0 else None
        for a, b in ((-90, 28), (28, 56), (56, 92)):
            course(a, b, lambda y: (tw(y) + 0.3, xm(y)), lambda y: dk(y),
                   lambda y: dk(y) - 1.5, s, crown=0.25, miss=0.09, feat=0.6,
                   skip=skip if (a, b) == (28, 56) else None)
        course(-66, 92, lambda y: (xm(y) + 0.2, hw(y) - 0.2), lambda y: dk(y),
               lambda y: dk(y) - 1.5, s, slope=3.4, crown=0.15, miss=0.07)
        # flank skin in two rows, radiator bank instead of plates aft of y=55
        topf = lambda y: dk(y) - 3.0
        botu = lambda y: min(0.5, dk(y) - 4.5)
        for a, b in ((-101, 55), ):
            course(a, b, lambda y: (hw(y) - 1.2, hw(y)), topf, botu, s)
            course(a, b, lambda y: (hw(y) - 1.2, hw(y)), lambda y: botu(y) - 0.24,
                   lambda y: -8.0, s)
        course(-101, 92, lambda y: (0.3, hw(y) - 1.0), lambda y: -7.7,
               lambda y: -9.2, s)  # belly
        y = 56.5
        while y < 90:  # radiator fins on the flank
            S.add('plate', M, y, y + 0.28,
                  lambda yy: (s * (hw(yy) - 1.0), s * (hw(yy) + 0.7), -6.5, dk(yy) - 4.5)
                  if s > 0 else (s * (hw(yy) + 0.7), s * (hw(yy) - 1.0), -6.5, dk(yy) - 4.5),
                  c=0.6, bevel=0.04)
            y += 1.15

    # ---- scorch patches ------------------------------------------------------------
    for _ in range(9):
        y = rng.uniform(-70, 85)
        if bridge[0] - 4 < y < bridge[1] + 4:
            continue
        s = rng.choice((-1, 1))
        cx = s * (tw(y) + 0.3 + xm(y)) / 2
        S.add('plate', H, y - rng.uniform(1.5, 3.0), y + rng.uniform(1.5, 3.0),
              lambda yy: (cx - 1.6, cx + 1.6, dk(yy) - 0.1, dk(yy) + 0.12),
              bevel=0.05, c=0.7)

    # ---- spine trench: railgun, capacitors, pipes, radiators ----------------------
    for y0, y1 in ((-60, -8), (-8, 44), (44, 92)):
        S.add('mech', M, y0, y1, lambda y: (-3.9, 3.9, dk(y) - 7.0, dk(y) - 3.6),
              c=0.9, tiers=(0.6, 0.4))
    for s in (-1, 1):
        a, b = (1.0, 2.4) if s > 0 else (-2.4, -1.0)
        S.add('plate', M, -94, 94, lambda y: (a, b, dk(y) - 7.4, dk(y) - 0.7), bevel=0.1)
        S.add('mech', H, -105, -94, lambda y: (a - 0.1, b + 0.1, dk(y) - 4.8, dk(y) - 0.9),
              c=0.6, tiers=(0.5, 0.3))
        for y in range(-58, 90, 12):  # rail clamps
            S.add('mech', M, y, y + 1.6, lambda yy: (a - 0.5, b + 0.5, dk(yy) - 6.0,
                                                       dk(yy) - 1.1), c=0.45)
        for y0 in (-50, 8, 60):  # pipework along the housing
            S.add('mech', M, y0, y0 + 38, lambda y: (s * 3.4 - 0.45, s * 3.4 + 0.45,
                                                      dk(y) - 3.5, dk(y) - 2.6),
                  shape='cyl', c=0.4, tiers=(0.4,))
        for y in range(-52, 90, 3):  # radiator fins on the trench walls
            if (y // 3) % 2:
                continue
            S.add('plate', M, y, y + 0.3, lambda yy: (s * (tw(yy) - 0.6), s * tw(yy) + 0.2 * s,
                                                      dk(yy) - 7.0, dk(yy) - 2.0)
                  if s > 0 else (s * tw(yy) + 0.2 * s, s * (tw(yy) - 0.6), dk(yy) - 7.0,
                                 dk(yy) - 2.0), c=0.6, bevel=0.04)
    for i in range(7):  # capacitor drums
        y = -62 + i * 18
        S.add('mech', M, y, y + 5, lambda yy: (-2.8, 2.8, dk(yy) - 7.0, dk(yy) - 1.6),
              shape='cyl', c=0.45, tiers=(0.4, 0.2))
        for sx in (-1, 1):
            S.add('plate', M, y - 0.3, y + 5.3,
                  lambda yy: (sx * 2.9 - 0.3, sx * 2.9 + 0.3, dk(yy) - 6.8, dk(yy) - 1.8),
                  c=0.6, bevel=0.04)

    # ---- bridge set into a pocket on the starboard shoulder -------------------------
    b0, b1 = bridge
    S.add('mech', M, b0, b1, lambda y: (tw(y) + 0.4, xm(y) + 0.2, dk(y) - 4.2, dk(y) - 1.8),
          c=0.7, recess=0.2, tiers=(0.6, 0.4))
    for y0, y1, shade in ((31, 37.6, 'ceramic_dark'), (37.6, 45.2, 'ceramic_armor'),
                          (45.2, 53, 'ceramic_dark')):  # superstructure in panelled blocks
        S.add('plate', shade, y0 + G, y1 - G, lambda y: (8.2, 16.4, dk(y) - 1.8, dk(y) + 2.6),
              crown=0.2)
    for y0, y1 in ((33, 38.6), (38.6, 44.6), (44.6, 50)):
        S.add('plate', rng.choice(SHADES), y0 + G, y1 - G,
              lambda y: (9.0, 15.6, dk(y) + 2.0, dk(y) + 2.9 + (y - 33) * 0.28),
              c=0.7, bevel=0.05)
    roof = lambda y: dk(y) + 2.9 + (y - 33) * 0.28
    S.add('plate', 'ceramic_light', 35, 37.4, lambda y: (9.6, 12.0, roof(y) - 0.1, roof(y) + 0.3),
          bevel=0.06, c=0.6)                                           # roof hatch
    S.add('mech', H, 40, 44, lambda y: (11.0, 14.4, roof(y) - 0.2, roof(y) + 0.1), c=0.5,
          recess=0.25, tiers=(0.6, 0.4))                               # roof vents
    for y0, y1 in ((32.5, 36), (46, 52)):
        S.add('mech', M, y0, y1, (16.2, 16.9, dk(y0) - 1.0, dk(y0) + 1.8), c=0.5, recess=0.2,
              tiers=(0.6, 0.4))                                        # side wall louvres
    S.add('plate', 'engine_glow', 32.5, 33.1,
          lambda y: (9.4, 15.2, dk(y) + 2.8, dk(y) + 4.8), bevel=0.0, c=0.6)
    S.add('mech', H, 41, 43.4, (11.7, 13.3, 11.0, 19.0), shape='cyl', c=0.4, tiers=(0.3,))  # plain dark sensor mast
    S.add('mech', M, 44, 48, (10.2, 14.4, 13.0, 14.2), shape='cyl', c=0.4, tiers=(0.4,))

    # ---- railgun muzzle bay lights and bow blister ---------------------------------------
    S.add('plate', 'engine_glow', -105.3, -105.0,
          lambda y: (-1.6, 1.6, dk(-100) - 4.0, dk(-100) - 1.4), bevel=0.0, c=0.8)

    # ---- sponsons with real pylons, gun pods and lateral thruster pods ---------------------
    out = lambda y: lerp(28.0, 37.0, (y - 10) / 75)
    for s in (-1, 1):
        def span(y, a=None, b=None):
            lo_, hi_ = (a, b)
            return tuple(sorted((s * lo_, s * hi_)))
        for y0, y1 in ((10, 32), (32, 58), (58, 85)):
            S.add('plate', rng.choice(SHADES), y0 + G, y1 - G,
                  lambda y: span(y, hw(y) - 2.0, out(y) - G) + (0.0, 1.8), crown=0.12,
                  side=s)
            S.add('mech', H if rng.random() < 0.5 else M, y0 + G, y1 - G,
                  lambda y: span(y, hw(y) + 1.0, out(y) - 1.2) + (-4.2, -0.2), c=0.9,
                  recess=0.2, tiers=(0.6, 0.4))
        for y0 in (22, 56):  # structural pylons from hull core to the sponson
            S.add('plate', M, y0, y0 + 6, lambda y: span(y, hw(y) - 5.0, out(y) - 3.0)
                  + (-6.5, 0.4), c=0.8, bevel=0.1, side=s)
        S.add('mech', M, 47, 80, (s * 40.5 - 3.5, s * 40.5 + 3.5, -4.5, 2.5)
              if s > 0 else (s * 40.5 - 3.5, s * 40.5 + 3.5, -4.5, 2.5), shape='cyl',
              c=0.6, tiers=(0.5, 0.3))
        S.add('plate', M, 57, 63, lambda y: tuple(sorted((s * 31.0, s * 39.0))) + (-3.4, 0.9),
              c=0.7, bevel=0.1, side=s)  # strut: sponson edge to pod
        S.add('mech', H, 38, 48, (s * 40.5 - 0.8, s * 40.5 + 0.8, -1.3, 0.3), shape='cyl',
              c=0.35, tiers=(0.4,))
        S.add('mech', M, 80, 82, (s * 40.5 - 2.9, s * 40.5 + 2.9, -4.0, 2.0), shape='cyl',
              c=0.4, tiers=(0.4,))
        S.disc('engine_mid', (s * 40.5, 82.4, -1.0), 2.4, 0.3)
        # lateral thruster pod low on the flank, joined by overlapping root
        xo = hw(-2)
        S.add('mech', H, -9, 5, lambda y: tuple(sorted((s * (xo - 1.0), s * (xo + 4.5))))
              + (-5.5, 0.5), c=0.6, recess=0.2, tiers=(0.5, 0.3), side=s)
        S.disc('engine_mid', (s * (xo + 4.7), -2.0, -2.5), 3.0, 0.3, axis='x')
        S.disc('engine_emissive', (s * (xo + 4.8), -2.0, -2.5), 1.4, 0.3, axis='x')

    # ---- stepped engine block, bay vents and nozzles ---------------------------------------
    S.add('plate', 'ceramic_dark', 89.5, 100, (-19.5, 19.5, -7.5, 9.0), crown=0.2)
    S.add('plate', 'ceramic_armor', 99.5, 108, (-17.5, 17.5, -6.0, 6.8), crown=0.15)
    S.add('plate', 'ceramic_dark', 107.5, 114, (-15.5, 15.5, -4.8, 5.4), crown=0.1)
    S.add('mech', H, 113.4, 115.2, (-15.2, 15.2, -4.6, 5.2), c=0.55, tiers=(0.6, 0.4))
    for s in (-1, 1):
        S.add('mech', M, 91, 99, lambda y: tuple(sorted((s * 10.0, s * 17.5))) + (8.9, 9.25),
              c=0.5, recess=0.3, tiers=(0.6, 0.4), side=s)
        S.add('mech', H, 100.5, 107, lambda y: tuple(sorted((s * 6.0, s * 15.0))) + (6.7, 7.0),
              c=0.5, recess=0.3, tiers=(0.6, 0.4), side=s)
        for k in range(5):  # side vent louvres
            S.add('plate', M, 92 + k * 1.8, 92.8 + k * 1.8,
                  lambda y: tuple(sorted((s * 19.3, s * 19.9))) + (-3.0, 7.0), c=0.6,
                  bevel=0.04, side=s)
    nozzle(S, 0.0, 112.5, 0.4, 5.2, 10.0)
    for s in (-1, 1):
        nozzle(S, s * 9.6, 112.5, -0.8, 3.6, 7.0)
        nozzle(S, s * 12.8, 112.5, 4.8, 2.0, 4.2)

    # ---- hull sensor blisters ---------------------------------------------------------------
    for y, s in ((-70, 1), (-45, -1), (65, 1), (12, -1)):
        cx = s * (tw(y) + 0.3 + xm(y)) / 2
        S.add('mech', M, y - 1.4, y + 1.4, (cx - 1.4, cx + 1.4, dk(y) - 0.3, dk(y) + 1.1),
              shape='cyl', c=0.4, tiers=(0.3,))
    S.build()
