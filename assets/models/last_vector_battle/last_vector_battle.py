"""The Last Vector: a 48.6 s space battle. 24 fps, frames 1-1166 inclusive (the end frame is computed: END2).

Metres, Z up, ships face -Y. Ships are shared instances of the three ship assets
(load_asset); everything else is effect geometry built here. Every moving thing is an
empty (or camera/light) with object keyframes; meshes stay at identity.
Beats (seconds): 0-5 close-up and pullback; 5-10 incoming fire, plate shed, dive;
10-16 slip between two escorts while the flagship charges; 16-22 the shot tears
through the escorts as the hero dashes sideways; 22-26 hero turns and charges its
railgun; 26-30 jump aperture and a larger silhouette; cut to black before firing.
Look: near-black space with crisp stars and one faint dust band, one hard key sun, a dim
cool fill, coloured point lights keyed to engines, beams, explosions and the aperture;
beams are a white-hot core inside a saturated glow that fades by viewing angle.
"""
import math
import random
import bpy
import bmesh
from mathutils import Euler, Matrix, Quaternion, Vector, noise

SEED = 7001
FPS = 24
LAST = 720
TINY = (0.001,) * 3


def fr(t):
    return 1 + round(t * FPS)


def ft(f):
    return (f - 1) / FPS


# Film frames of the cuts (720 frames, 24 fps). People sets are cut in between the battle shots.
CUT_A, CUT_CK1, CUT_V1, CUT_B, CUT_C1, CUT_C2, CUT_CK2, CUT_V2, CUT_DODGE, CUT_C3, CUT_V3, CUT_D, CUT_E, CUT_F = (
    1, 73, 109, 157, 241, 289, 353, 389, 413, 437, 470, 494, 542, 614)
F_DOT0 = 292                # the first targeting dash appears at the muzzle
F_TIGHT = 337               # the hunting line has settled on the hero: dashes blink fastest from here
F_JINK = 415                # the hero's side thrusters fire and it jinks
F_BEAM = 437                # the beam fires down the committed line
BEAM_R, BEAM_CORE_R = 10.0, 2.0     # beam: 20 m glow diameter, 4 m white core; the aperture is 34 m across
DOT_R, DOT_CORE_R, DOT_LEN, DOT_PITCH = 0.4, 0.125, 22.0, 46.0   # aiming dashes: 0.8 m glow, 0.25 m core (hair-thin)
CK = (-4500.0, 0.0, 0.0)    # cockpit set, 4.5 km from the battle
BR = (4500.0, 0.0, 0.0)     # flagship bridge set


# ---------------------------------------------------------------- materials
def tree(name):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    return mat, nt, nt.nodes.new('ShaderNodeOutputMaterial')


def node(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def make_mat(name, color, emit=0.0, rough=0.5, metal=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Roughness'].default_value = rough
    if emit:
        bsdf.inputs['Emission Color'].default_value = color
        bsdf.inputs['Emission Strength'].default_value = emit
    mat.diffuse_color = color
    mat.metallic = metal
    mat.roughness = rough
    return mat


def glow_mat(name, color, power, falloff=1.0, streaks=0.0):
    """Saturated emission that turns transparent toward the silhouette (soft glow).
    streaks > 0 modulates the strength with noise stretched along the object's Y axis."""
    mat, nt, out = tree(name)
    mat.diffuse_color = color
    lw = node(nt, 'ShaderNodeLayerWeight', Blend=0.5)
    pw = node(nt, 'ShaderNodeMath')
    pw.operation = 'POWER'
    pw.inputs[1].default_value = falloff
    em = node(nt, 'ShaderNodeEmission', Color=color, Strength=power)
    if streaks:
        co = node(nt, 'ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1.0, 14.0, 1.0)
        nz = node(nt, 'ShaderNodeTexNoise', Scale=2.5, Detail=3.0, Roughness=0.5)
        mul = nt.nodes.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY_ADD'
        mul.inputs[1].default_value = streaks
        mul.inputs[2].default_value = 1.0 - streaks / 2
        pm = nt.nodes.new('ShaderNodeMath')
        pm.operation = 'MULTIPLY'
        pm.inputs[1].default_value = power
        nt.links.new(co.outputs['Object'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
        nt.links.new(nz.outputs['Fac'], mul.inputs[0])
        nt.links.new(mul.outputs[0], pm.inputs[0])
        nt.links.new(pm.outputs[0], em.inputs['Strength'])
    inv = nt.nodes.new('ShaderNodeMath')   # opacity = (1 - facing) ** falloff: smooth to nothing at the edge
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    tr = node(nt, 'ShaderNodeBsdfTransparent')
    mx = node(nt, 'ShaderNodeMixShader')
    nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    nt.links.new(inv.outputs[0], pw.inputs[0])
    nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return mat


def fire_mat(name, dark, mid, hot, power, edge=0.7):
    """Noisy fire: colour from a noise ramp, transparent at the silhouette."""
    mat, nt, out = tree(name)
    mat.diffuse_color = mid
    co = node(nt, 'ShaderNodeTexCoord')
    nz = node(nt, 'ShaderNodeTexNoise', Scale=2.6, Detail=8.0, Roughness=0.6, Distortion=0.6)
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = dark
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = hot
    mid_el = ramp.color_ramp.elements.new(0.55)
    mid_el.color = mid
    em = node(nt, 'ShaderNodeEmission', Strength=power)
    lw = node(nt, 'ShaderNodeLayerWeight', Blend=0.5)
    pw = nt.nodes.new('ShaderNodeMath')
    pw.operation = 'POWER'
    pw.inputs[1].default_value = edge
    inv = nt.nodes.new('ShaderNodeMath')   # opacity = (1 - facing) ** edge: clear edges, dense centre
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    tr = node(nt, 'ShaderNodeBsdfTransparent')
    mx = node(nt, 'ShaderNodeMixShader')
    nt.links.new(co.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    nt.links.new(lw.outputs['Facing'], inv.inputs[1])
    nt.links.new(inv.outputs[0], pw.inputs[0])
    nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return mat


def smoke_mat(name):
    mat, nt, out = tree(name)
    mat.diffuse_color = (0.03, 0.025, 0.025, 1)
    co = node(nt, 'ShaderNodeTexCoord')
    nz = node(nt, 'ShaderNodeTexNoise', Scale=3.0, Detail=6.0, Roughness=0.6, Distortion=0.5)
    lw = node(nt, 'ShaderNodeLayerWeight', Blend=0.5)
    add = nt.nodes.new('ShaderNodeMath')
    add.operation = 'ADD'
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = 0.8
    mul.use_clamp = True
    df = node(nt, 'ShaderNodeBsdfDiffuse', Color=(0.035, 0.03, 0.03, 1))
    tr = node(nt, 'ShaderNodeBsdfTransparent')
    mx = node(nt, 'ShaderNodeMixShader')
    nt.links.new(co.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(lw.outputs['Facing'], add.inputs[0])
    nt.links.new(nz.outputs['Fac'], add.inputs[1])
    nt.links.new(add.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], mx.inputs[0])
    nt.links.new(df.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return mat


def chunk_mat(name, base, rim, power=7.0):
    """Dark hull ceramic with a glowing edge (emission by facing angle)."""
    mat, nt, out = tree(name)
    mat.diffuse_color = base
    pr = node(nt, 'ShaderNodeBsdfPrincipled')
    pr.inputs['Base Color'].default_value = base
    pr.inputs['Roughness'].default_value = 0.7
    lw = node(nt, 'ShaderNodeLayerWeight', Blend=0.35)
    edge = nt.nodes.new('ShaderNodeMath')   # only the very rim glows: a torn edge, not a lit face
    edge.operation = 'POWER'
    edge.inputs[1].default_value = 3.0
    nt.links.new(lw.outputs['Facing'], edge.inputs[0])
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    heat = nt.nodes.new('ShaderNodeValue')   # keyed 1 -> 0 as the torn edges cool
    heat.name = 'heat'
    heat.outputs[0].default_value = power
    nt.links.new(heat.outputs[0], mul.inputs[1])
    em = node(nt, 'ShaderNodeEmission', Color=rim)
    ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(edge.outputs[0], mul.inputs[0])
    nt.links.new(mul.outputs[0], em.inputs['Strength'])
    nt.links.new(pr.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs['Surface'])
    return mat


R4_SIMPLE = False
# ---------------------------------------------------------------- R4 effect materials
def mth(nt, op, a, b=None, c=None, clamp=False):
    """A Math node on sockets or floats; returns its output socket."""
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b, c)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def crawl_value(nt, per_frame):
    """A Value node named 'crawl', keyed linearly from 0 at frame 1 to per_frame * LAST at LAST: a texture offset
    that streaks use to crawl with time (the object itself never moves)."""
    v = nt.nodes.new('ShaderNodeValue')
    v.name = 'crawl'
    sock = v.outputs[0]
    pref = bpy.context.preferences.edit
    pref.keyframe_new_interpolation_type = 'LINEAR'
    sock.default_value = 0.0
    sock.keyframe_insert('default_value', frame=1)
    sock.default_value = per_frame * LAST
    sock.keyframe_insert('default_value', frame=LAST)
    pref.keyframe_new_interpolation_type = 'BEZIER'
    return sock


def plume_mat(name, color, power, core=False, rate=0.06):
    """Engine plume on a cone whose object-space y runs 0 (nozzle) to 1 (tip): brightest and whitest at the nozzle,
    fading to nothing at the tip, soft edges, fine axial streaks crawling with time."""
    mat, nt, out = tree(name)
    mat.diffuse_color = color
    try:
        mat.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    co = node(nt, 'ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(co.outputs['Object'], sep.inputs[0])
    y = sep.outputs[1]
    grad = mth(nt, 'SUBTRACT', 1.0, y, clamp=True)
    fade = mth(nt, 'POWER', grad, 1.8 if core else 2.4)       # STATUS 92: gone well before the tip
    hot = mth(nt, 'POWER', mth(nt, 'SUBTRACT', 1.0, mth(nt, 'MULTIPLY', y, 8.0), clamp=True), 2.0)   # white only at the nozzle
    mix = nt.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value = color
    mix.inputs[2].default_value = (1.0, 0.97, 0.92, 1)
    nt.links.new(hot, mix.inputs[0])
    crawl = crawl_value(nt, rate)
    cz = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(mth(nt, 'MULTIPLY', crawl, -1.0), cz.inputs[1])
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (9.0, 2.5, 9.0)
    nt.links.new(co.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(cz.outputs[0], mp.inputs['Location'])
    nz = node(nt, 'ShaderNodeTexNoise', Scale=1.0, Detail=3.0, Roughness=0.5)
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    sfac = mth(nt, 'MULTIPLY_ADD', nz.outputs['Fac'], 0.5, 0.6)     # gentle streaks, not bands
    em = node(nt, 'ShaderNodeEmission')
    nt.links.new(mix.outputs[0], em.inputs['Color'])
    lw = node(nt, 'ShaderNodeLayerWeight', Blend=0.5)
    edge = mth(nt, 'POWER', mth(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']), 1.0 if core else 1.6)
    # the strength carries the same edge falloff as the alpha, so the rim is as soft as the middle (no bright outline)
    nt.links.new(mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', fade, sfac), edge), power), em.inputs['Strength'])
    alpha = mth(nt, 'MULTIPLY', edge, mth(nt, 'POWER', grad, 1.0), clamp=True)
    tr = node(nt, 'ShaderNodeBsdfTransparent')
    mx = node(nt, 'ShaderNodeMixShader')
    nt.links.new(alpha, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return mat


def flash_mat(name, power=40.0):
    """The white flash of an explosion: a sphere whose edge is torn by 3D noise (object coordinates), so the first two or
    three frames are an irregular burst and never a clean disc."""
    mat, nt, out = tree(name)
    mat.diffuse_color = (1.0, 0.9, 0.7, 1)
    try:
        mat.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    co = node(nt, 'ShaderNodeTexCoord')
    nz = node(nt, 'ShaderNodeTexNoise', Scale=4.5, Detail=5.0, Roughness=0.65, Distortion=0.4)
    nt.links.new(co.outputs['Object'], nz.inputs['Vector'])
    lw = node(nt, 'ShaderNodeLayerWeight', Blend=0.5)
    edge = mth(nt, 'POWER', mth(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']), 1.0)
    fac = mth(nt, 'ADD', mth(nt, 'SUBTRACT', mth(nt, 'MULTIPLY', edge, 1.3), mth(nt, 'MULTIPLY', nz.outputs['Fac'], 1.3)), 0.45,
              clamp=True)
    em = node(nt, 'ShaderNodeEmission', Color=(1.0, 0.92, 0.75, 1), Strength=power)
    tr = node(nt, 'ShaderNodeBsdfTransparent')
    mx = node(nt, 'ShaderNodeMixShader')
    nt.links.new(fac, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return mat


def beam_mat(name, color, power, falloff, turb):
    """The flagship beam on a cylinder (object y 0..1 along its length): a turbulent sheath that flickers and crawls
    along the length (4D noise), soft outer edge by facing angle, the same width everywhere. turb 0 = steady core."""
    mat, nt, out = tree(name)
    mat.diffuse_color = color
    try:
        mat.cycles.emission_sampling = 'NONE'
    except Exception:
        pass
    co = node(nt, 'ShaderNodeTexCoord')
    crawl = crawl_value(nt, 0.5)
    cz = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(mth(nt, 'MULTIPLY', crawl, -1.0), cz.inputs[1])
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (4.0, 70.0, 4.0)
    nt.links.new(co.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(cz.outputs[0], mp.inputs['Location'])
    nz = node(nt, 'ShaderNodeTexNoise', Scale=1.0, Detail=4.0, Roughness=0.55, Distortion=0.6)
    nz.noise_dimensions = '4D'
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(mth(nt, 'MULTIPLY', crawl, 0.3), nz.inputs['W'])
    sfac = mth(nt, 'MULTIPLY_ADD', nz.outputs['Fac'], 1.3 * turb, 1.0 - 0.6 * turb)
    em = node(nt, 'ShaderNodeEmission', Color=color)
    lw = node(nt, 'ShaderNodeLayerWeight', Blend=0.5)
    edge = mth(nt, 'POWER', mth(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']), falloff)
    # STATUS 92: the strength also follows the edge falloff (square root), so a close camera sees a soft rim and not a
    # clipped, hard-edged tube
    soft = mth(nt, 'POWER', mth(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']), 0.5 * falloff)
    gain = nt.nodes.new('ShaderNodeValue')   # keyed down while a close camera sees the tube (gun insert)
    gain.name = 'gain'
    gain.outputs[0].default_value = 1.0
    nt.links.new(mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', sfac, power), soft), gain.outputs[0]),
                 em.inputs['Strength'])
    tr = node(nt, 'ShaderNodeBsdfTransparent')
    mx = node(nt, 'ShaderNodeMixShader')
    nt.links.new(edge, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return mat


def _vol_shape(nt, scale, falloff_pow=0.9, cut=0.55, gain=2.0):
    """Shared volume density shape: 3D noise in object coordinates x a radial falloff that is zero at radius 1 (the
    mesh is a sphere of radius 1.8, so no surface shows). Returns the 0..1 shape socket."""
    co = node(nt, 'ShaderNodeTexCoord')
    ln = nt.nodes.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    nt.links.new(co.outputs['Object'], ln.inputs[0])
    rad = mth(nt, 'POWER', mth(nt, 'SUBTRACT', 1.0, ln.outputs['Value'], clamp=True), falloff_pow)
    if R4_SIMPLE:
        return rad
    nz = node(nt, 'ShaderNodeTexNoise', Scale=scale, Detail=3.0, Roughness=0.6, Distortion=0.0)
    nt.links.new(co.outputs['Object'], nz.inputs['Vector'])
    body = mth(nt, 'SUBTRACT', mth(nt, 'MULTIPLY', nz.outputs['Fac'], gain), cut, clamp=True)
    return mth(nt, 'MULTIPLY', body, rad, clamp=True)


def vol_fire_mat(name, r, power, deep=False):
    """A fire shell as a volume: emission from a colour ramp on density times a 'heat' Value node (keyed 1 -> 0 by
    boom()), plus absorption, so it cools into dark smoke. r is the shell's real radius in metres."""
    mat, nt, out = tree(name)
    mat.diffuse_color = (1.0, 0.4, 0.05, 1)
    shaped = _vol_shape(nt, 1.7 if not deep else 1.3)
    heat = nt.nodes.new('ShaderNodeValue')
    heat.name = 'heat'
    heat.outputs[0].default_value = 1.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0.3, 0.012, 0.0, 1)
    els[1].position, els[1].color = 1.0, ((1.0, 0.8, 0.4, 1) if deep else (1.0, 0.95, 0.7, 1))
    e1 = els.new(0.3)
    e1.color = (0.9, 0.10, 0.01, 1)
    e2 = els.new(0.65)
    e2.color = (1.0, 0.5, 0.08, 1)
    nt.links.new(shaped, ramp.inputs['Fac'])
    em = node(nt, 'ShaderNodeEmission')
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    nt.links.new(mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', shaped, heat.outputs[0]), power / r), em.inputs['Strength'])
    ab = node(nt, 'ShaderNodeVolumeAbsorption', Color=(0.25, 0.12, 0.08, 1))
    nt.links.new(mth(nt, 'MULTIPLY', shaped, 3.0 / r), ab.inputs['Density'])
    sc = node(nt, 'ShaderNodeVolumeScatter', Color=(0.1, 0.08, 0.07, 1))
    nt.links.new(mth(nt, 'MULTIPLY', shaped, 1.0 / r), sc.inputs['Density'])
    a1 = nt.nodes.new('ShaderNodeAddShader')
    a2 = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(em.outputs[0], a1.inputs[0])
    nt.links.new(ab.outputs[0], a1.inputs[1])
    nt.links.new(a1.outputs[0], a2.inputs[0])
    nt.links.new(sc.outputs[0], a2.inputs[1])
    nt.links.new(a2.outputs[0], out.inputs['Volume'])
    for attr, val in (('volume_sampling', 'DISTANCE'), ('volume_interpolation', 'LINEAR')):
        try:
            setattr(mat.cycles, attr, val)
        except Exception:
            pass
    return mat


def vol_smoke_mat(name, r):
    """A dark, thin, scattering smoke volume (lit by the boom's own light); r is the wisp's real radius."""
    mat, nt, out = tree(name)
    mat.diffuse_color = (0.04, 0.035, 0.035, 1)
    shaped = _vol_shape(nt, 2.2, cut=0.45)
    ab = node(nt, 'ShaderNodeVolumeAbsorption', Color=(0.35, 0.3, 0.28, 1))
    nt.links.new(mth(nt, 'MULTIPLY', shaped, 1.6 / r), ab.inputs['Density'])
    sc = node(nt, 'ShaderNodeVolumeScatter', Color=(0.16, 0.14, 0.13, 1))
    nt.links.new(mth(nt, 'MULTIPLY', shaped, 2.4 / r), sc.inputs['Density'])
    ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(ab.outputs[0], ad.inputs[0])
    nt.links.new(sc.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs['Volume'])
    return mat


def tear_mat(name):
    """The exposed inner face of a torn wreck piece: dark metal with glowing cracks that cool with a 'heat' Value."""
    mat, nt, out = tree(name)
    mat.diffuse_color = (0.02, 0.012, 0.01, 1)
    pr = node(nt, 'ShaderNodeBsdfPrincipled')
    pr.inputs['Base Color'].default_value = (0.02, 0.013, 0.011, 1)
    pr.inputs['Roughness'].default_value = 0.85
    co = node(nt, 'ShaderNodeTexCoord')
    nz = node(nt, 'ShaderNodeTexNoise', Scale=5.0, Detail=5.0, Roughness=0.6)
    nt.links.new(co.outputs['Object'], nz.inputs['Vector'])
    crack = mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', mth(nt, 'MULTIPLY', nz.outputs['Fac'], 2.4), 0.95, clamp=True), 1.0)
    heat = nt.nodes.new('ShaderNodeValue')
    heat.name = 'heat'
    heat.outputs[0].default_value = 2.2
    em = node(nt, 'ShaderNodeEmission', Color=(1.0, 0.32, 0.05, 1))
    nt.links.new(mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', crack, heat.outputs[0]), 3.0), em.inputs['Strength'])
    ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(pr.outputs[0], ad.inputs[0])
    nt.links.new(em.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], out.inputs['Surface'])
    return mat


def show_between(root, f0, f1):
    """Render-visibility keys on a volume's mesh child: hidden outside [f0, f1), so a frame with no live explosion
    carries no volume at all (a scene with a heterogeneous volume renders about three times slower)."""
    ch = root.children[0]
    for fr_, hid in ((1, True), (f0, False), (f1, True)):
        ch.hide_render = hid
        ch.keyframe_insert('hide_render', frame=fr_)


def torn_mesh(name, seed, kind, mat_outer, mat_inner):
    """A box or slab cut by 3-5 random planes (missing corners), the cuts filled as dark inner faces (material 1), then
    bent a little. kind 'beam'/'cone' pieces run along +y from the origin like the shapes they replace."""
    r = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    if kind == 'cone':
        for v in bm.verts:
            s = 1.0 - 0.55 * (v.co.y + 0.5)
            v.co.x *= s
            v.co.z *= s
    for _ in range(r.randint(3, 5)):
        n = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
        if n.length < 0.1:
            continue
        n.normalize()
        res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                     plane_co=n * r.uniform(0.2, 0.44), plane_no=n, clear_outer=True)
        border = [e for e in bm.edges if e.is_boundary]
        if border:
            for f in bmesh.ops.holes_fill(bm, edges=border, sides=0)['faces']:
                f.material_index = 1
    off = Vector((seed * 1.7, seed * 0.9, 3.1))
    for v in bm.verts:
        v.co += Vector((noise.noise(v.co * 2.3 + off), noise.noise(v.co * 2.3 + off + Vector((7, 0, 0))),
                        noise.noise(v.co * 2.3 + off + Vector((0, 7, 0))))) * 0.09
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-4, edges=bm.edges[:])
    if kind in ('beam', 'cone'):
        bmesh.ops.translate(bm, verts=bm.verts[:], vec=(0, 0.5, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    mesh.materials.append(mat_outer)
    mesh.materials.append(mat_inner)
    return mesh


def aperture_ring_mat(name):
    """Bright, uneven ring: emission strength modulated by noise."""
    mat, nt, out = tree(name)
    mat.diffuse_color = (0.5, 0.8, 1.0, 1)
    co = node(nt, 'ShaderNodeTexCoord')
    nz = node(nt, 'ShaderNodeTexNoise', Scale=3.5, Detail=7.0, Roughness=0.65, Distortion=0.8)
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.05, 0.25, 1.0, 1)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = (0.35, 0.7, 1.0, 1)
    em = node(nt, 'ShaderNodeEmission', Strength=3.5)   # R6d: lower so the band keeps its blue and its gaps instead of clipping white
    gaps =nt.nodes.new('ShaderNodeValToRGB')   # the ring breaks into bright arcs and dark gaps
    # T3: a SOFT glow: uneven along its length, brightness between about 40 % and 100 %, no gap to black, no hard edge
    gaps.color_ramp.elements[0].position = 0.25
    gaps.color_ramp.elements[0].color = (0.4, 0.4, 0.4, 1)
    gaps.color_ramp.elements[1].position = 0.75
    gaps.color_ramp.elements[1].color = (1, 1, 1, 1)
    gmul = nt.nodes.new('ShaderNodeMath')
    gmul.operation = 'MULTIPLY'
    gmul.inputs[1].default_value = 1.8     # R6d: this value (not Emission Strength, which is linked over) sets the brightness
    nz.inputs['Scale'].default_value = 7.0
    # R6d: the rim is a turbulent band: 4D noise whose W crawls with time (a Value node keyed in the material, the object
    # never moves) plus a finer wisp layer, so arcs of light creep round the ring and tear into filaments
    nz.noise_dimensions = '4D'
    crawl_r = crawl_value(nt, 0.35)
    nt.links.new(mth(nt, 'MULTIPLY', crawl_r, 0.5), nz.inputs['W'])
    nt.links.new(co.outputs['Object'], nz.inputs['Vector'])
    wz = node(nt, 'ShaderNodeTexNoise', Scale=19.0, Detail=6.0, Roughness=0.7, Distortion=1.6)
    wz.noise_dimensions = '4D'
    nt.links.new(co.outputs['Object'], wz.inputs['Vector'])
    nt.links.new(mth(nt, 'MULTIPLY', crawl_r, -0.8), wz.inputs['W'])
    wisp = mth(nt, 'MULTIPLY_ADD', wz.outputs['Fac'], 0.5, 0.75, clamp=True)   # T3: gentle shimmer, never near black
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(nz.outputs['Fac'], gaps.inputs['Fac'])
    nt.links.new(gaps.outputs['Color'], gmul.inputs[0])
    nt.links.new(mth(nt, 'MULTIPLY', gmul.outputs[0], wisp), em.inputs['Strength'])
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    tr = node(nt, 'ShaderNodeBsdfTransparent')
    lw = node(nt, 'ShaderNodeLayerWeight', Blend=0.5)
    pw = nt.nodes.new('ShaderNodeMath')
    pw.operation = 'POWER'
    pw.inputs[1].default_value = 1.5
    mx = node(nt, 'ShaderNodeMixShader')
    nt.links.new(lw.outputs['Facing'], pw.inputs[0])
    nt.links.new(pw.outputs[0], mx.inputs[0])
    nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return mat


def aperture_disc_mat(name):
    """Dark swirling centre brightening toward the rim."""
    mat, nt, out = tree(name)
    mat.diffuse_color = (0.05, 0.15, 0.6, 1)
    co = node(nt, 'ShaderNodeTexCoord')
    ln = nt.nodes.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    nz = node(nt, 'ShaderNodeTexNoise', Scale=2.2, Detail=5.0, Roughness=0.6, Distortion=3.0)
    sub = nt.nodes.new('ShaderNodeMath')
    sub.operation = 'SUBTRACT'
    sub.inputs[1].default_value = 0.5
    mulw = nt.nodes.new('ShaderNodeMath')
    mulw.operation = 'MULTIPLY'
    mulw.inputs[1].default_value = 0.5
    sq = nt.nodes.new('ShaderNodeMath')
    sq.operation = 'POWER'
    sq.inputs[1].default_value = 2.0
    add = nt.nodes.new('ShaderNodeMath')
    add.operation = 'ADD'
    add.use_clamp = True
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.15
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.01, 1)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (0.25, 0.55, 1.0, 1)
    mid = ramp.color_ramp.elements.new(0.6)
    mid.color = (0.03, 0.12, 0.7, 1)
    em = node(nt, 'ShaderNodeEmission', Strength=4.0)
    fade = nt.nodes.new('ShaderNodeMath')   # 1 inside, falling to 0 over the outer 30 % of the radius
    fade.operation = 'SUBTRACT'
    fade.inputs[0].default_value = 1.0
    fade2 = nt.nodes.new('ShaderNodeMath')
    fade2.operation = 'MULTIPLY'
    fade2.inputs[1].default_value = 2.5
    fade2.use_clamp = True
    fade3 = nt.nodes.new('ShaderNodeMath')
    fade3.operation = 'POWER'
    fade3.inputs[1].default_value = 1.6
    tr = node(nt, 'ShaderNodeBsdfTransparent')
    mx = node(nt, 'ShaderNodeMixShader')
    nt.links.new(ln.outputs['Value'], fade.inputs[1])
    nt.links.new(fade.outputs[0], fade2.inputs[0])
    nt.links.new(fade2.outputs[0], fade3.inputs[0])
    nt.links.new(fade3.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    nt.links.new(co.outputs['Object'], ln.inputs[0])
    nt.links.new(co.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(ln.outputs['Value'], sq.inputs[0])
    nt.links.new(nz.outputs['Fac'], sub.inputs[0])
    nt.links.new(sub.outputs[0], mulw.inputs[0])
    nt.links.new(sq.outputs[0], add.inputs[0])
    nt.links.new(mulw.outputs[0], add.inputs[1])
    # T3: the disc is back to its pre-R6 material: the swirl round a dark centre
    nt.links.new(add.outputs[0], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    return mat


# ---------------------------------------------------------------- objects
def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), scale=(1, 1, 1)):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.location, obj.rotation_euler, obj.scale = loc, rot, scale
    obj.parent = parent
    return obj


def shape(name, kind, material, parent, shadow=False, **kw):
    """Identity-transform mesh child; kind: sphere, spindle, blob, beam (+Y, base at origin),
    cone, box, wedge, ring, disc."""
    bm = bmesh.new()
    if kind == 'sphere':
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1.0)
    elif kind == 'spindle':
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
    elif kind == 'blob':
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
        off = Vector((kw.get('seed', 0) * 7.7, kw.get('seed', 0) * 3.1, 1.3))
        for v in bm.verts:
            d = v.co.normalized()
            v.co = d * (1.0 + 0.42 * noise.noise(d * 2.1 + off) + 0.18 * noise.noise(d * 5.3 + off))
    elif kind == 'volsphere':   # the closed bound of a volume: radius 1.8, its density is zero beyond radius 1
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.15)
    elif kind in ('beam', 'cone'):
        top = kw.get('top', 1.0)
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=24,
                              radius1=1.0, radius2=top, depth=1.0,
                              matrix=Matrix.Translation((0, 0.5, 0))
                              @ Matrix.Rotation(-math.pi / 2, 4, 'X'))
    elif kind == 'box':
        bmesh.ops.create_cube(bm, size=1.0)
    elif kind == 'rbox':   # bevelled box: the toy-soldier look of the people and sets
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=kw.get('bev', 0.1), segments=2, affect='EDGES')
    elif kind == 'cap':    # closed dome: a unit sphere cut open at the front and bottom, then capped (a helmet)
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=1.0)
        for co, no in (((0, -0.35, 0), (0, -1, 0)), ((0, 0, -0.45), (0, 0, -1))):
            cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                         plane_co=co, plane_no=no, clear_outer=True)
            border = [e for e in bm.edges if e.is_boundary]
            bmesh.ops.holes_fill(bm, edges=border, sides=0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    elif kind == 'slab':   # jagged broken plate: a cube cut in a grid, then torn by noise
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
        off = Vector((kw.get('seed', 0) * 5.3, kw.get('seed', 0) * 2.9, 0.7))
        for v in bm.verts:
            v.co += Vector((noise.noise(v.co * 3.1 + off), noise.noise(v.co * 3.1 + off + Vector((9, 0, 0))),
                            noise.noise(v.co * 3.1 + off + Vector((0, 9, 0))))) * 0.11
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    elif kind == 'wedge':
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            if v.co.z > 0:
                v.co.y *= 0.35
                v.co.x *= 0.7
    elif kind == 'disc':
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=96,
                              radius1=1.0, radius2=1.0, depth=0.02)
    elif kind == 'ring':
        circle = bmesh.ops.create_circle(
            bm, cap_ends=False, segments=16, radius=kw['minor'],
            matrix=Matrix.Translation((1.0, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        bmesh.ops.spin(bm, geom=circle['verts'] + list({e for v in circle['verts']
                                                        for e in v.link_edges}),
                       cent=(0, 0, 0), axis=(0, 0, 1), angle=math.tau, steps=96,
                       use_merge=True)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    if kind in ('blob', 'sphere', 'spindle', 'cone', 'beam', 'cap'):
        for p in mesh.polygons:
            p.use_smooth = True
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.visible_shadow = shadow
    return obj


def fx(name, kind, material, loc=(0, 0, 0), parent=None, rot=(0, 0, 0),
       scale=(1, 1, 1), shadow=False, **kw):
    """An animatable root empty with an identity mesh child."""
    root = empty(name, loc, parent, rot, scale)
    shape(name + '_mesh', kind, material, root, shadow=shadow, **kw)
    return root


def key(obj, frames):
    """frames: [(frame, {'location':..., 'rotation_euler':..., 'scale':...})]; >= 2 keys."""
    for f, props in frames:
        for path, value in props.items():
            setattr(obj, path, value)
            obj.keyframe_insert(path, frame=f)
    obj.animation_data.action.name = obj.name.lower() + '_action'


def grow(obj, pts):
    """pts: [(frame, uniform size)]; size 0 means hidden."""
    key(obj, [(f, {'scale': (max(s, 0.001),) * 3}) for f, s in pts])


def point_light(name, color, loc, parent=None, radius=5.0):
    data = bpy.data.lights.new(name, 'POINT')
    data.color, data.shadow_soft_size, data.energy = color, radius, 0.0
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location, obj.parent = loc, parent
    return data


def light_keys(data, name, pts):
    for f, e in pts:
        data.energy = e
        data.keyframe_insert('energy', frame=f)
    data.animation_data.action.name = name + '_energy_action'


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- hero path
# (t seconds, x, y, z, yaw, roll). Compressed 0.8x in y after 10 s so the flagship stays near.
HERO = [(0, 0, 0, 0, 0, 0), (2.5, 0, -22, 0, 0.12, 0.1), (5, 0, -70, 0, 0, 0),
        (6.5, -90, -230, 10, 0, 0.5),
        (7.5, 70, -380, -20, 0, -0.6), (8.5, -40, -500, 20, 0, 0.4),
        (10, 0, -560, 0, 0, 0), (11.5, 0, -640, 0, 0, 0), (12.5, 0, -690, 0, 0, 0),
        (ft(F_JINK), 0, -730, 0, 0, 0),
        # H4: the dodge is a barrel roll: the keys here are only the ends of it (the corkscrew itself is keyed on every
        # frame after the time gaps are opened); the hero ends level 190 m to one side (+x) and 70 m further on
        (ft(F_BEAM - 1), 190, -800, 0, 0, 0),
        (20.2, 250, -900, 0, 0.1, 0),
        (22, 330, -1010, 0, 0.4, 0),
        (25, 300, -1040, 0, -0.354, 0), (30, 300, -1104, 0, -0.354, 0)]


def hero_at(t):
    for a, b in zip(HERO, HERO[1:]):
        if a[0] <= t <= b[0]:
            u = smooth((t - a[0]) / (b[0] - a[0]))
            return tuple(a[i] + (b[i] - a[i]) * u for i in range(1, 6))
    return HERO[-1][1:]


GLARE_THRESHOLD, GLARE_STRENGTH, GLARE_SIZE, GRAIN = 6.0, 0.8, 0.5, 0.04
GLARE_MAX = 12.0
RAIL_LIGHT_K = 0.3
DEBUG_REPORT = False   # temporarily raises the numbers so the tool shows them
DEBUG_KEYS = ('K6 outside-stretch',)


def build():
    REPORT = ['report 7 (H5 fire off)']
    rng = random.Random(SEED)
    scene = bpy.context.scene
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 1, LAST
    scene.render.engine = 'CYCLES'
    scene.view_settings.view_transform = 'AgX'
    for look in ('AgX - Punchy', 'Punchy'):
        try:
            scene.view_settings.look = look
            break
        except TypeError:
            continue
    scene.render.use_motion_blur = True   # R1a: a short shutter, so fast ships, debris and tracers streak a little
    scene.render.motion_blur_shutter = 0.3

    # ------------------------------------------------------------ world: near black, crisp stars, one dust band
    world = bpy.data.worlds.new('deep_space')
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes['Background']
    bg.inputs['Strength'].default_value = 1.0
    texco = nt.nodes.new('ShaderNodeTexCoord')
    vor = nt.nodes.new('ShaderNodeTexVoronoi')
    vor.inputs['Scale'].default_value = 420.0
    disk = nt.nodes.new('ShaderNodeValToRGB')   # star disc from distance to the cell point
    disk.color_ramp.elements[0].position = 0.0
    disk.color_ramp.elements[0].color = (1, 1, 1, 1)
    disk.color_ramp.elements[1].position = 0.17
    disk.color_ramp.elements[1].color = (0, 0, 0, 1)
    sep = nt.nodes.new('ShaderNodeSeparateColor')
    pick = nt.nodes.new('ShaderNodeValToRGB')   # keeps ~10 % of cells, brightness 0..1
    pick.color_ramp.elements[0].position = 0.985   # ~1.5 % of cells: a third of the earlier count
    pick.color_ramp.elements[0].color = (0, 0, 0, 1)
    pick.color_ramp.elements[1].position = 1.0
    pick.color_ramp.elements[1].color = (1, 1, 1, 1)
    faint = pick.color_ramp.elements.new(0.995)    # most stars faint, a few bright
    faint.color = (0.07, 0.07, 0.07, 1)
    star = nt.nodes.new('ShaderNodeMix')
    star.data_type, star.blend_type = 'RGBA', 'MULTIPLY'
    star.inputs[0].default_value = 1.0
    boost = nt.nodes.new('ShaderNodeMix')
    boost.data_type, boost.blend_type = 'RGBA', 'MULTIPLY'
    boost.inputs[0].default_value = 1.0
    boost.inputs[7].default_value = (60.0, 60.0, 60.0, 1)
    sxyz = nt.nodes.new('ShaderNodeSeparateXYZ')
    band_a = nt.nodes.new('ShaderNodeMath')
    band_a.operation = 'MULTIPLY_ADD'
    band_a.inputs[1].default_value = 0.4
    band_b = nt.nodes.new('ShaderNodeMath')
    band_b.operation = 'SUBTRACT'
    band_b.inputs[1].default_value = 0.15
    band_c = nt.nodes.new('ShaderNodeMath')
    band_c.operation = 'ABSOLUTE'
    band_d = nt.nodes.new('ShaderNodeMath')
    band_d.operation = 'MULTIPLY'
    band_d.inputs[1].default_value = 3.0
    band_e = nt.nodes.new('ShaderNodeMath')
    band_e.operation = 'SUBTRACT'
    band_e.inputs[0].default_value = 1.0
    band_e.use_clamp = True
    neb_n = nt.nodes.new('ShaderNodeTexNoise')
    neb_n.inputs['Scale'].default_value = 2.4
    neb_n.inputs['Detail'].default_value = 6.0
    neb_n.inputs['Distortion'].default_value = 0.5
    neb_r = nt.nodes.new('ShaderNodeValToRGB')
    neb_r.color_ramp.elements[0].position = 0.38
    neb_r.color_ramp.elements[1].position = 0.78
    neb_m = nt.nodes.new('ShaderNodeMath')
    neb_m.operation = 'MULTIPLY'
    neb_c = nt.nodes.new('ShaderNodeMix')
    neb_c.data_type = 'RGBA'
    neb_c.inputs[6].default_value = (0, 0, 0, 1)
    neb_c.inputs[7].default_value = (0.05, 0.03, 0.10, 1)
    total = nt.nodes.new('ShaderNodeMix')
    total.data_type, total.blend_type = 'RGBA', 'ADD'
    total.inputs[0].default_value = 1.0
    total.inputs[6].default_value = (0.0006, 0.0008, 0.0016, 1)
    final = nt.nodes.new('ShaderNodeMix')
    final.data_type, final.blend_type = 'RGBA', 'ADD'
    final.inputs[0].default_value = 1.0
    ln = nt.links.new
    ln(texco.outputs['Generated'], vor.inputs['Vector'])
    ln(vor.outputs['Distance'], disk.inputs['Fac'])
    ln(vor.outputs['Color'], sep.inputs['Color'])
    ln(sep.outputs['Red'], pick.inputs['Fac'])
    ln(disk.outputs['Color'], star.inputs[6])
    ln(pick.outputs['Color'], star.inputs[7])
    ln(star.outputs[2], boost.inputs[6])
    ln(texco.outputs['Generated'], sxyz.inputs['Vector'])
    ln(sxyz.outputs['Z'], band_a.inputs[2])
    ln(sxyz.outputs['X'], band_a.inputs[0])
    ln(band_a.outputs[0], band_b.inputs[0])
    ln(band_b.outputs[0], band_c.inputs[0])
    ln(band_c.outputs[0], band_d.inputs[0])
    ln(band_d.outputs[0], band_e.inputs[1])
    ln(texco.outputs['Generated'], neb_n.inputs['Vector'])
    ln(neb_n.outputs['Fac'], neb_r.inputs['Fac'])
    ln(neb_r.outputs['Color'], neb_m.inputs[0])
    ln(band_e.outputs[0], neb_m.inputs[1])
    ln(neb_m.outputs[0], neb_c.inputs[0])
    ln(neb_c.outputs[2], total.inputs[7])
    # R3: two more broad, dim nebula colours (teal, rose) beside the violet band; camera rays see them as dim sky,
    # every other ray (diffuse fill, hull and visor reflections) sees them R3_FILL times brighter, so the sky reads
    # black while the metal picks up a soft coloured fill. Stars stay out of the boost.
    R3_FILL = 20.0
    tcol = ('ShaderNodeTexNoise', 'ShaderNodeValToRGB')
    prev = total.outputs[2]
    for scale, lo, hi, colour, shift in ((1.5, 0.50, 0.82, (0.004, 0.022, 0.030, 1), (7.0, 1.0, 3.0)),
                                         (1.1, 0.52, 0.84, (0.032, 0.006, 0.012, 1), (-3.0, 5.0, -2.0))):
        add = nt.nodes.new('ShaderNodeVectorMath')
        add.operation = 'ADD'
        add.inputs[1].default_value = shift
        ln(texco.outputs['Generated'], add.inputs[0])
        n2 = nt.nodes.new('ShaderNodeTexNoise')
        n2.inputs['Scale'].default_value = scale
        n2.inputs['Detail'].default_value = 5.0
        n2.inputs['Distortion'].default_value = 0.6
        ln(add.outputs[0], n2.inputs['Vector'])
        r2 = nt.nodes.new('ShaderNodeValToRGB')
        r2.color_ramp.elements[0].position = lo
        r2.color_ramp.elements[1].position = hi
        ln(n2.outputs['Fac'], r2.inputs['Fac'])
        c2 = nt.nodes.new('ShaderNodeMix')
        c2.data_type, c2.blend_type = 'RGBA', 'MULTIPLY'
        c2.inputs[0].default_value = 1.0
        c2.inputs[7].default_value = colour
        ln(r2.outputs['Color'], c2.inputs[6])
        a2 = nt.nodes.new('ShaderNodeMix')
        a2.data_type, a2.blend_type = 'RGBA', 'ADD'
        a2.inputs[0].default_value = 1.0
        ln(prev, a2.inputs[6])
        ln(c2.outputs[2], a2.inputs[7])
        prev = a2.outputs[2]
    lp = nt.nodes.new('ShaderNodeLightPath')
    k1 = nt.nodes.new('ShaderNodeMath')   # 1 + (1 - is_camera) * (R3_FILL - 1)
    k1.operation = 'MULTIPLY_ADD'
    k1.inputs[1].default_value = -(R3_FILL - 1.0)
    k1.inputs[2].default_value = R3_FILL
    ln(lp.outputs['Is Camera Ray'], k1.inputs[0])
    fillmix = nt.nodes.new('ShaderNodeMix')
    fillmix.data_type, fillmix.blend_type = 'RGBA', 'MULTIPLY'
    fillmix.inputs[0].default_value = 1.0
    ln(prev, fillmix.inputs[6])
    ln(k1.outputs[0], fillmix.inputs[7])   # float into a colour socket: grey of that value
    ln(fillmix.outputs[2], final.inputs[6])
    ln(boost.outputs[2], final.inputs[7])
    ln(final.outputs[2], bg.inputs['Color'])
    scene.world = world

    # ------------------------------------------------------------ lights
    sun_dir = Vector((-0.6, 0.7, 0.55)).normalized()
    sun = bpy.data.lights.new('key_sun', 'SUN')
    sun.color, sun.angle = (1.0, 0.93, 0.82), 0.008
    sun_obj = bpy.data.objects.new('key_sun', sun)
    bpy.context.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (-sun_dir).to_track_quat('-Z', 'Y').to_euler()
    light_keys(sun, 'key_sun', ((1, 7.0), (fr(25), 7.0), (fr(29.5), 2.0)))
    fill = bpy.data.lights.new('fill_sun', 'SUN')
    fill.energy, fill.color, fill.angle = 0.12, (0.45, 0.6, 1.0), 0.05
    fill_obj = bpy.data.objects.new('fill_sun', fill)
    bpy.context.collection.objects.link(fill_obj)
    fill_obj.rotation_euler = Vector((0.2, -0.8, -0.3)).to_track_quat('-Z', 'Y').to_euler()
    side_fill = bpy.data.lights.new('side_fill_sun', 'SUN')   # weak cool light from the left, for the opening
    side_fill.color, side_fill.angle = (0.5, 0.65, 1.0), 0.1
    side_fill_obj = bpy.data.objects.new('side_fill_sun', side_fill)
    bpy.context.collection.objects.link(side_fill_obj)
    side_fill_obj.rotation_euler = Vector((0.8, -0.15, 0.45)).to_track_quat('-Z', 'Y').to_euler()
    light_keys(side_fill, 'side_fill_sun', ((1, 0.55), (fr(4), 0.45), (fr(6), 0.12), (LAST, 0.12)))
    # the side view between the escorts looks at the hull's shadow side: a cool rim from the flagship's side
    flank = bpy.data.lights.new('flank_fill_sun', 'SUN')
    flank.color, flank.angle = (0.55, 0.68, 1.0), 0.1
    flank_obj = bpy.data.objects.new('flank_fill_sun', flank)
    bpy.context.collection.objects.link(flank_obj)
    flank_obj.rotation_euler = Vector((-0.85, 0.15, -0.35)).to_track_quat('-Z', 'Y').to_euler()
    light_keys(flank, 'flank_fill_sun', ((1, 0), (fr(9.7), 0), (fr(10), 2.2), (fr(12), 2.2), (fr(12.4), 0), (LAST, 0)))

    # R3 event lights (new, fixed lamps: strength only, nothing moves). Each lights the ships' bows or flanks while the
    # event it stands for is on screen.
    def event_sun(name, colour, travel, pts, up='Y'):
        d_ = bpy.data.lights.new(name, 'SUN')
        d_.color, d_.angle = colour, 0.2
        o_ = bpy.data.objects.new(name, d_)
        bpy.context.collection.objects.link(o_)
        o_.rotation_euler = Vector(travel).normalized().to_track_quat('-Z', up).to_euler()
        light_keys(d_, name, [(1, 0.0)] + list(pts) + [(1057, 0.0)])
    # the flagship's beam sweeping the hero and the escorts: red-white from ahead (travel +Y), 499-506 and 519-543
    event_sun('r3_beam_wash', (1.0, 0.32, 0.18), (0.1, 1.0, -0.15),
              ((497, 0.0), (499, 2.6), (506, 2.6), (508, 0.0), (517, 0.0), (519, 2.6), (543, 2.6), (546, 0.0)), up='X')
    # the jump gate's blue on the flagship and hero while it is open
    event_sun('r3_gate_wash', (0.18, 0.42, 1.0), (-0.65, 0.76, -0.05),
              ((790, 0.0), (812, 2.2), (950, 2.2), (965, 1.0), (975, 0.0)), up='Z')
    # the railgun's charge on the hero's bow: deep red from ahead, building 640-687
    event_sun('r3_rail_charge', (1.0, 0.12, 0.06), (0.0, 1.0, -0.1),
              ((640, 0.0), (687, 3.2), (690, 0.0)), up='X')

    # ------------------------------------------------------------ materials
    g_orange = glow_mat('bolt_glow', (1.0, 0.28, 0.04, 1), 12.0, 2.0)
    g_red = glow_mat('flagship_glow', (1.0, 0.03, 0.01, 1), 4.0, 1.5)
    # R4d: a turbulent, crawling sheath and a white-hot core, soft edges, same width everywhere (material only)
    g_beam = beam_mat('flagship_beam_glow', (1.0, 0.03, 0.01, 1), 4.5, 2.5, turb=1.0)
    g_beam_core = beam_mat('flagship_beam_core', (1.0, 0.9, 0.8, 1), 50.0, 2.0, turb=0.2)
    g_blue = glow_mat('hero_plasma_glow', (0.1, 0.35, 1.0, 1), 3.0, 1.5)
    m_core = make_mat('white_hot', (1.0, 0.92, 0.75, 1), emit=120)
    m_core_b = make_mat('hero_core', (0.7, 0.88, 1.0, 1), emit=45)
    m_spark = make_mat('spark', (1.0, 0.4, 0.08, 1), emit=30)
    m_fire_a = fire_mat('fire_hot', (0.5, 0.04, 0.0, 1), (1.0, 0.35, 0.05, 1),
                        (1.0, 0.85, 0.5, 1), 7.0, edge=1.8)
    m_fire_b = fire_mat('fire_deep', (0.2, 0.01, 0.0, 1), (0.8, 0.12, 0.02, 1),
                        (1.0, 0.45, 0.1, 1), 4.5, edge=1.8)
    m_smoke = smoke_mat('smoke')
    DEBRIS_BASE, DEBRIS_RIM = (0.05, 0.012, 0.010, 1), (1.0, 0.22, 0.03, 1)
    m_debris = chunk_mat('debris_escort_armour', DEBRIS_BASE, DEBRIS_RIM, 0.0)   # cold, unlit armour
    m_plate = make_mat('shed_plate', (0.72, 0.70, 0.64, 1), rough=0.42)   # hero's pale hull colour
    m_ring = aperture_ring_mat('aperture_ring')
    m_disc = aperture_disc_mat('aperture_disc')
    m_black = make_mat('cut_black', (0, 0, 0, 1), rough=1.0)

    # ------------------------------------------------------------ ships
    giant_tpl = load_asset('mistral_railgun_warship')   # loaded first: it must not shift the other templates
    hero_tpl = load_asset('last_vector_hero')
    esc_tpl = load_asset('last_vector_escort')
    flag_tpl = load_asset('last_vector_flagship')
    FLAG = (0, -1850, 150)
    MUZZLE = Vector((0, -1495.8, 150))   # centre of the lance's red aperture (34 m across), turned by pi
    LOCK = Vector((0, -730, 0))          # the hero's place when the gun locks on
    # the two chasers end close behind the hero on the muzzle -> hero line (it descends 150 m over 766 m, so
    # z = -36 and -60 there); one each side of the line, 125 m apart so they never touch
    TRAP_SITES = [(-13.0, -545.0, -36.0), (13.0, -420.0, -60.0)]
    # H3: every escort flies in formation with the hero from frame 1: same heading, same speed, a fixed slot (offset
    # from the hero, world axes). Escorts 0 and 1 sit on the muzzle -> hero line behind it from the start (the beam's
    # two victims); 2-5 are wingmen. Slots hold until the beam; the hero's jink does not drag them off the line.
    SLOTS = [(-13.0, 185.0, -36.0), (13.0, 310.0, -60.0), (-250.0, -120.0, 40.0), (250.0, -80.0, -40.0),
             (-430.0, 80.0, 90.0), (440.0, 100.0, -80.0)]

    def chaser_at(i, t):
        """World position of escort i: the hero's place (frozen once it jinks) plus its fixed formation slot."""
        hx, hy, hz, _, _ = hero_at(min(max(t, 0.0), ft(F_JINK)))
        dx, dy, dz = SLOTS[i]
        return Vector((hx + dx, hy + dy, hz + dz))
    # the jump gate: a ring 3,400 m across whose normal n is +Y. The camera looks at it from the hero's side,
    # about 33 degrees off n, so the ring reads as an ellipse
    APERT = (5000, -7160, 400)
    GATE_R = 1700.0
    # G2: the gate and the ship's path are turned about the vertical axis so the ring's normal n (and the line of travel)
    # points at the midpoint between the hero (300, -1103, 0) and the flagship (0, -1850, 150): from the ring centre that
    # direction is (-4850, 5685, -325), a yaw of 40.5 degrees toward -X
    GATE_YAW = math.atan2(4850.0, 5685.0)
    GATE_ROT = (math.pi / 2, 0, GATE_YAW)
    GATE_N = Vector((-math.sin(GATE_YAW), math.cos(GATE_YAW), 0))   # n points out of the front, toward the fleet
    GATE_P = Vector((math.cos(GATE_YAW), math.sin(GATE_YAW), 0))    # horizontal, perpendicular to n
    # the giant: its own design (a long dark wedge, 2,400 m wide, 6,000 m long), forward axis = n, velocity along n,
    # position = gate centre + n * d(t); d runs from wholly behind the plane (bow tip 100 m behind it) to 3,000 m out
    G_LEN, G_WID, G_HGT = 4312.0, 2376.0, 1298.0
    D0, D1 = -100.0 - G_LEN / 2, 2300.0 - G_LEN / 2    # by the last frame the bow is 5.4 km out and the whole hull is through
    GIANT0 = tuple(Vector(APERT) + GATE_N * D0)
    GIANT1 = tuple(Vector(APERT) + GATE_N * D1)
    hero = hero_tpl.place('hero', (0, 0, 0), (0, 0, 0), (1, 1, 1))
    flag = flag_tpl.place('flagship', FLAG, (0, 0, math.pi), (1, 1, 1))
    m_giant = make_mat('giant_hull', (0.07, 0.075, 0.095, 1), rough=0.45, metal=0.5)
    m_runlight = make_mat('giant_running_lights', (0.9, 0.68, 0.12, 1), emit=25)
    giant = empty('giant_silhouette', GIANT0, None, (0, 0, GATE_YAW), (1, 1, 1))
    # the gate ship is a real warship model (assets/models/mistral_railgun_warship, 98 m long, a different design from
    # the three film ships) staged at 48x: about 4.7 km long, 1.4 km wide, 2.6 km tall, so it fits inside the ring.
    # Its own bow axis is +X; yaw +90 degrees puts the bow on +Y (= the ring normal n). Every material is replaced
    # by the lifted near-black hull or the amber running-light material, both clipped at the ring's plane below.
    G_SC = 44.0
    # R2a: the measured hull spans z -590..591 at 40x (x +-1080, y -1976..1940), so a -14.75*G_SC offset centres it on
    # the ring's axis; at 44x it is 2,376 m wide, 1,298 m tall, about 80 percent of the 3,400 m ring in the diagonal
    giant_ship = giant_tpl.place('giant_ship', (0, 0, -14.75 * G_SC), (0, 0, math.pi / 2), (G_SC, G_SC, G_SC))
    giant_ship.parent = giant
    # G8: the bow must read as a bow. A spearhead prow (pointed in plan and profile) closes over the rail tips,
    # four forward guns, a raked bridge tower with amber windows on its FRONT face only, a keel fin
    # (assets/models/last_vector_gate_prow, in the warship's native metres, so it inherits the 44x scale).
    # Nothing glows on the front third: the charge plasma between the rails is plain hull. The stern is the end that
    # glows: the engine bells burn blue-white (strongest at the nozzles, x = -49).
    prow_kit = load_asset('last_vector_gate_prow').place('giant_prow', (0, 0, 0), (0, 0, 0), (1, 1, 1))
    prow_kit.parent = giant_ship
    m_engine = make_mat('giant_engine_glow', (0.45, 0.7, 1.0, 1), emit=90.0)
    for ch_ in giant_ship.children_recursive:
        if ch_.type != 'MESH':
            continue
        for sl_ in ch_.material_slots:
            nm_ = sl_.material.name if sl_.material else ''
            if 'blue_engine' in nm_:
                sl_.material = m_engine
            else:
                sl_.material = m_runlight if 'amber' in nm_ else m_giant
    nt_r = m_giant.node_tree                 # thin cool rim light from the gate on the silhouette's edges
    lw_r = nt_r.nodes.new('ShaderNodeLayerWeight')
    lw_r.inputs['Blend'].default_value = 0.5
    rim_s = nt_r.nodes.new('ShaderNodeMath')
    rim_s.operation = 'POWER'
    rim_s.inputs[1].default_value = 4.5           # a little broader than before so the keel and decks show their edges
    rim_g = nt_r.nodes.new('ShaderNodeMath')
    rim_g.operation = 'MULTIPLY'
    rim_g.inputs[1].default_value = 6.0
    bsdf_r = nt_r.nodes['Principled BSDF']
    bsdf_r.inputs['Emission Color'].default_value = (0.25, 0.45, 1.0, 1)
    nt_r.links.new(lw_r.outputs['Fresnel'], rim_s.inputs[0])     # (Facing is bright on camera-facing faces: it washed the hull grey)
    nt_r.links.new(rim_s.outputs[0], rim_g.inputs[0])
    rim_s = rim_g
    nt_r.links.new(rim_s.outputs[0], bsdf_r.inputs['Emission Strength'])
    # R2 (lightly): the third side's hull gets plate-to-plate shade, varying roughness and a fine bump, all in the
    # object coordinates of each part (fixed to the hull)
    bs_gw = m_giant.node_tree.nodes['Principled BSDF']
    nt_gw = m_giant.node_tree
    co_gw = nt_gw.nodes.new('ShaderNodeTexCoord')
    nz_gw = nt_gw.nodes.new('ShaderNodeTexNoise')
    nz_gw.inputs['Scale'].default_value = 0.004
    nz_gw.inputs['Detail'].default_value = 4.0
    nt_gw.links.new(co_gw.outputs['Object'], nz_gw.inputs['Vector'])
    oi_gw = nt_gw.nodes.new('ShaderNodeObjectInfo')
    sh_gw = nt_gw.nodes.new('ShaderNodeMath')
    sh_gw.operation = 'MULTIPLY_ADD'
    sh_gw.inputs[1].default_value = 0.3
    sh_gw.inputs[2].default_value = 0.85
    nt_gw.links.new(oi_gw.outputs['Random'], sh_gw.inputs[0])
    sh2_gw = nt_gw.nodes.new('ShaderNodeMath')
    sh2_gw.operation = 'MULTIPLY_ADD'
    sh2_gw.inputs[1].default_value = 0.3
    sh2_gw.inputs[2].default_value = 0.85
    nt_gw.links.new(nz_gw.outputs['Fac'], sh2_gw.inputs[0])
    sh3_gw = nt_gw.nodes.new('ShaderNodeMath')
    sh3_gw.operation = 'MULTIPLY'
    nt_gw.links.new(sh_gw.outputs[0], sh3_gw.inputs[0])
    nt_gw.links.new(sh2_gw.outputs[0], sh3_gw.inputs[1])
    mx_gw = nt_gw.nodes.new('ShaderNodeMix')
    mx_gw.data_type, mx_gw.blend_type = 'RGBA', 'MULTIPLY'
    mx_gw.inputs[0].default_value = 1.0
    mx_gw.inputs[6].default_value = tuple(bs_gw.inputs['Base Color'].default_value)
    nt_gw.links.new(sh3_gw.outputs[0], mx_gw.inputs[7])
    nt_gw.links.new(mx_gw.outputs[2], bs_gw.inputs['Base Color'])
    nz2_gw = nt_gw.nodes.new('ShaderNodeTexNoise')
    nz2_gw.inputs['Scale'].default_value = 0.02
    nz2_gw.inputs['Detail'].default_value = 5.0
    nt_gw.links.new(co_gw.outputs['Object'], nz2_gw.inputs['Vector'])
    rg_gw = nt_gw.nodes.new('ShaderNodeMath')
    rg_gw.operation = 'MULTIPLY_ADD'
    rg_gw.inputs[1].default_value = 0.4
    rg_gw.inputs[2].default_value = 0.25
    nt_gw.links.new(nz2_gw.outputs['Fac'], rg_gw.inputs[0])
    nt_gw.links.new(rg_gw.outputs[0], bs_gw.inputs['Roughness'])
    for mat_g in (m_giant, m_runlight, m_engine):   # nothing behind the gate's plane (y < APERT.y) is ever visible
        nt_g = mat_g.node_tree
        geo = nt_g.nodes.new('ShaderNodeNewGeometry')
        vs_g = nt_g.nodes.new('ShaderNodeVectorMath')      # signed distance from the ring's plane, along n
        vs_g.operation = 'SUBTRACT'
        vs_g.inputs[1].default_value = APERT
        vd_g = nt_g.nodes.new('ShaderNodeVectorMath')
        vd_g.operation = 'DOT_PRODUCT'
        vd_g.inputs[1].default_value = tuple(GATE_N)
        lt = nt_g.nodes.new('ShaderNodeMath')
        lt.operation = 'LESS_THAN'
        lt.inputs[1].default_value = 0.0
        tr_g = nt_g.nodes.new('ShaderNodeBsdfTransparent')
        mx_g = nt_g.nodes.new('ShaderNodeMixShader')
        bsdf_g = nt_g.nodes['Principled BSDF']
        out_g = nt_g.nodes['Material Output']
        nt_g.links.new(geo.outputs['Position'], vs_g.inputs[0])
        nt_g.links.new(vs_g.outputs[0], vd_g.inputs[0])
        nt_g.links.new(vd_g.outputs['Value'], lt.inputs[0])
        nt_g.links.new(lt.outputs[0], mx_g.inputs[0])
        nt_g.links.new(bsdf_g.outputs[0], mx_g.inputs[1])
        nt_g.links.new(tr_g.outputs[0], mx_g.inputs[2])
        nt_g.links.new(mx_g.outputs[0], out_g.inputs['Surface'])
    # B2: a blue light sitting just in front of the ring's plane, so the hull washes blue where it crosses the portal
    cross_glow = point_light('giant_portal_crossing_light', (0.25, 0.5, 1.0),
                             tuple(Vector(APERT) + GATE_N * 150.0), None, 60.0)
    light_keys(cross_glow, 'giant_portal_crossing_light', ((1, 0), (fr(25.5) + 20, 0), (fr(25.5) + 60, 6e7), (LAST + 300, 6e7)))
    # R6d: the gate's light falls on the hull as it comes out (new light, same keys as the crossing glow)
    # R6a: flank fittings on the hero (new objects under the hero root, placed by ray-casts onto the flanks)
    _hr = bpy.data.objects.get('hero')
    if _hr is not None:
        bpy.context.view_layer.update()
        _dg6 = bpy.context.evaluated_depsgraph_get()
        _inv6 = _hr.matrix_world.inverted()
        _m3 = _hr.matrix_world.to_3x3()
        _mh = make_mat('r6_hatch_grey', (0.55, 0.57, 0.6, 1), 0.45, 0.5)
        _mv = make_mat('r6_vent_dark', (0.03, 0.03, 0.035, 1), 0.7, 0.6)
        _mp = make_mat('r6_pipe_metal', (0.3, 0.3, 0.32, 1), 0.4, 0.8)
        _rf = random.Random(6001)

        def _anc_is_hero(o_):
            while o_ is not None:
                if o_ == _hr:
                    return True
                o_ = o_.parent
            return False
        _nf = 0
        for _side in (1, -1):
            for _i in range(130):
                _y = _rf.uniform(-92, 100)
                _z = _rf.uniform(-6, 8)
                _o = _hr.matrix_world @ Vector((_side * 60.0, _y, _z))
                _d = (_m3 @ Vector((-_side, 0, 0))).normalized()
                _hit, _loc, _nrm, _ix, _ob, _mx = bpy.context.scene.ray_cast(_dg6, _o, _d)
                if not _hit or not _anc_is_hero(_ob):
                    continue
                _ll = _inv6 @ _loc
                _p = _ll + Vector((_side * 0.05, 0, 0))
                _k = _i % 6
                _nm = 'r6_flank_%d_%d' % (_side, _i)
                # T4: fittings wear the hull plate's own material, so they show by shadow and edge, not by colour
                _hm_ = _ob.data.materials[0] if getattr(_ob.data, 'materials', None) and len(_ob.data.materials) else None
                if _hm_ is not None:
                    _mh = _mv = _mp = _hm_
                if _k in (0, 1):
                    fx(_nm, 'box', _mh, tuple(_p), _hr, (0, 0, 0), (0.3, _rf.uniform(2.5, 4.5), _rf.uniform(1.5, 2.6)))
                elif _k == 2:
                    fx(_nm, 'box', _mv, tuple(_p), _hr, (0, 0, 0), (0.35, _rf.uniform(2.0, 3.5), 1.1))
                elif _k == 3:
                    fx(_nm, 'box', _mp, tuple(_p + Vector((_side * 0.2, 0, 0))), _hr, (0, 0, 0),
                       (0.45, _rf.uniform(8.0, 20.0), 0.45))
                elif _k == 4:
                    fx(_nm, 'sphere', _mp, tuple(_p), _hr, (0, 0, 0), (0.55, 0.55, 0.55))
                else:
                    fx(_nm, 'box', _mp, tuple(_p + Vector((_side * 0.4, 0, 0))), _hr, (0, 0, 0),
                       (0.15, _rf.uniform(6.0, 12.0), 0.15))
                _nf += 1
        # rail coil housings: short collars along both rails, ray-cast down just outside each rail
        _mc = make_mat('r6_coil_housing', (0.12, 0.12, 0.14, 1), 0.35, 0.9)
        _nc = 0
        for _side in (1, -1):
            for _j in range(15):
                _y = -88.0 + _j * 12.0
                _o = _hr.matrix_world @ Vector((_side * 2.9, _y, 40.0))
                _d = (_m3 @ Vector((0, 0, -1))).normalized()
                _hit, _loc, _nrm, _ix, _ob, _mx = bpy.context.scene.ray_cast(_dg6, _o, _d)
                if not _hit or not _anc_is_hero(_ob):
                    continue
                _ll = _inv6 @ _loc
                fx('r6_coil_%d_%d' % (_side, _j), 'box', _mc, tuple(_ll + Vector((0, 0, 0.5))), _hr, (0, 0, 0),
                   (1.1, 3.4, 1.1))
                _nc += 1
        # hull numbers: three short lit bars per side on the flank
        _mn = make_mat('r6_hull_number', (0.9, 0.95, 1.0, 1), 0.5, 0.0, 2.0)
        for _side in (1, -1):
            for _b in range(4):
                _o = _hr.matrix_world @ Vector((_side * 60.0, -70.0 + _b * 2.2, 1.5))
                _d = (_m3 @ Vector((-_side, 0, 0))).normalized()
                _hit, _loc, _nrm, _ix, _ob, _mx = bpy.context.scene.ray_cast(_dg6, _o, _d)
                if _hit and _anc_is_hero(_ob):
                    _ll = _inv6 @ _loc
                    fx('r6_number_%d_%d' % (_side, _b), 'box', _mn, tuple(_ll + Vector((_side * 0.08, 0, 0))), _hr,
                       (0, 0, 0), (0.06, 0.7, 2.4 if _b % 2 == 0 else 1.6))
        REPORT.append('R6a coil housings: %d' % _nc) if 'REPORT' in dir() else None
        REPORT.append('R6a hero flank fittings: %d' % _nf) if 'REPORT' in dir() else None
    # R6c: mast / antenna clusters and beacons standing on the gate ship's hull (new objects under giant_ship)
    _gs = bpy.data.objects.get('giant_ship')
    if _gs is not None:
        bpy.context.view_layer.update()
        _dg = bpy.context.evaluated_depsgraph_get()
        _inv = _gs.matrix_world.inverted()
        _pts = [_inv @ (_gs.matrix_world @ Vector(c)) for o_ in [_gs] + list(_gs.children_recursive)
                if o_.type == 'MESH' for c in o_.bound_box]
        if _pts:
            _lo = Vector((min(p.x for p in _pts), min(p.y for p in _pts), min(p.z for p in _pts)))
            _hi = Vector((max(p.x for p in _pts), max(p.y for p in _pts), max(p.z for p in _pts)))
            _m_mast = make_mat('r6_mast_metal', (0.05, 0.05, 0.055, 1), 0.5, 0.8)
            # slow navigation strobes: three beacon materials whose emission strength is keyed (material animation only)
            _m_strobes = []
            for _sp in range(3):
                _ms = make_mat('r6_strobe_%d' % _sp, (1.0, 0.55, 0.15, 1), 0.5, 0.0, 0.0)
                _es = _ms.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
                for _kf in range(1, 1300, 48):
                    _t0 = _kf + _sp * 16
                    for _fr_, _v_ in ((_t0, 0.0), (_t0 + 3, 40.0), (_t0 + 9, 40.0), (_t0 + 12, 0.0)):
                        _es.default_value = _v_
                        _es.keyframe_insert('default_value', frame=_fr_)
                _m_strobes.append(_ms)
            _m_beacon = _m_strobes[0]
            _rng6 = random.Random(6006)
            _n_ok = 0
            for _i in range(90):
                _fx = _lo.x + (_hi.x - _lo.x) * _rng6.uniform(0.1, 0.9)
                _fy = _lo.y + (_hi.y - _lo.y) * _rng6.uniform(0.1, 0.9)
                _o_w = _gs.matrix_world @ Vector((_fx, _fy, _hi.z + 5.0))
                _d_w = (_gs.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
                _hit, _loc, _nrm, _idx, _ob, _mx = bpy.context.scene.ray_cast(_dg, _o_w, _d_w)
                if not _hit:
                    continue
                _ll = _inv @ _loc
                _h = (_hi.z - _lo.z) * _rng6.uniform(0.03, 0.07)
                _w = _h * 0.06
                _base = _ll - Vector((0, 0, _h * 0.1))
                fx('r6_mast_%d' % _i, 'box', _m_mast, tuple(_base + Vector((0, 0, _h * 0.5))), _gs, (0, 0, 0),
                   (_w, _w, _h), False)
                if _i % 3 == 0:
                    fx('r6_mast_arm_%d' % _i, 'box', _m_mast, tuple(_base + Vector((0, 0, _h * 0.8))), _gs, (0, 0, 0),
                       (_h * 0.4, _w, _w), False)
                if _i % 2 == 0:
                    fx('r6_beacon_%d' % _i, 'sphere', _m_strobes[(_i // 2) % 3], tuple(_base + Vector((0, 0, _h))), _gs,
                       (0, 0, 0), (_w * 3.0, _w * 3.0, _w * 3.0), False)
                _n_ok += 1
            # three lit hangar bays: flat amber panels on the hull flanks (ray-cast along the ship's local x)
            _m_bay = make_mat('r6_bay_lit', (1.0, 0.65, 0.25, 1), 0.6, 0.0, 3.0)
            _nb = 0
            for _bi, _fy in enumerate((0.3, 0.52, 0.72)):
                _by = _lo.y + (_hi.y - _lo.y) * _fy
                _bz = _lo.z + (_hi.z - _lo.z) * 0.4
                _o_w = _gs.matrix_world @ Vector((_hi.x + 5.0, _by, _bz))
                _d_w = (_gs.matrix_world.to_3x3() @ Vector((-1, 0, 0))).normalized()
                _hit, _loc, _nrm, _idx, _ob, _mx = bpy.context.scene.ray_cast(_dg, _o_w, _d_w)
                if _hit:
                    _ll = _inv @ _loc
                    fx('r6_bay_%d' % _bi, 'box', _m_bay, tuple(_ll + Vector((0.02, 0, 0))), _gs, (0, 0, 0),
                       (0.02, (_hi.y - _lo.y) * 0.022, (_hi.z - _lo.z) * 0.035), False)   # R6c: small bays, not slabs
                    _nb += 1
            # long dark trenches along the deck (flat dark strips on the hull, ray-cast down)
            _m_tr = make_mat('r6_trench', (0.004, 0.004, 0.005, 1), 0.9, 0.0)
            for _ti, _tx in enumerate((-0.3, -0.15, 0.15, 0.3)):
                # T2: a trench must lie wholly on the hull: ray-cast both ends and the middle, shorten until all hit
                # (<= 20% of the hull length), flush with the surface at the middle
                _dn = (_gs.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
                _tx_l = (_lo.x + _hi.x) * 0.5 + (_hi.x - _lo.x) * _tx
                _tr_done = False
                for _cy in (0.5, 0.42, 0.58, 0.34, 0.66):
                    for _fl in (0.18, 0.12, 0.08, 0.05):
                        _ylen = (_hi.y - _lo.y) * _fl
                        _yc = _lo.y + (_hi.y - _lo.y) * _cy
                        _zs = []
                        for _yy in (_yc - _ylen * 0.5, _yc, _yc + _ylen * 0.5):
                            _o_w = _gs.matrix_world @ Vector((_tx_l, _yy, _hi.z + 5.0))
                            _h3, _l3, _n3, _i3, _ob3, _m3x = bpy.context.scene.ray_cast(_dg, _o_w, _dn)
                            if not _h3:
                                break
                            _zs.append((_inv @ _l3).z)
                        if len(_zs) == 3 and max(_zs) - min(_zs) < _ylen * 0.02 + 2.0:
                            fx('r6_trench_%d' % _ti, 'box', _m_tr, (_tx_l, _yc, _zs[1] + 0.02), _gs, (0, 0, 0),
                               ((_hi.x - _lo.x) * 0.012, _ylen, 0.02), False)
                            _tr_done = True
                            break
                    if _tr_done:
                        break
            REPORT.append('R6c bays: %d' % _nb) if 'REPORT' in dir() else None
            REPORT.append('R6c masts placed: %d' % _n_ok) if 'REPORT' in dir() else None
    spill = point_light('r6_gate_spill', (0.3, 0.55, 1.0), tuple(Vector(APERT) + GATE_N * 1100.0 + Vector((0, 0, 500))), None, 200.0)
    light_keys(spill, 'r6_gate_spill', ((1, 0), (fr(25.5) + 20, 0), (fr(25.5) + 60, 3e7), (LAST + 300, 3e7)))
    # B4: uneven amber light clusters over the gate ship's decks and superstructure (a few larger ones)
    rng_b = random.Random(SEED + 404)
    m_amb = (1.0, 0.62, 0.15)
    for k in range(26):
        big = k % 7 == 0
        ly = rng_b.uniform(-1900, 1900)
        lx = rng_b.uniform(-950, 950) * (0.4 if abs(ly) > 1400 else 1.0)
        lz = rng_b.uniform(100, 700) if abs(lx) < 300 else rng_b.uniform(-450, 350)
        al = point_light('giant_amber_%d' % k, m_amb, (lx, ly, lz), giant, 40.0 if big else 12.0)
        light_keys(al, 'giant_amber_%d' % k, ((1, 0), (fr(25.5) + 30, 0), (fr(25.5) + 60, 2.5e6 if big else 8e5),
                                               (LAST + 300, 2.5e6 if big else 8e5)))
    # G8: the stern is the glowing end: a blue-white engine light behind the stern nozzles spills forward along the
    # hull's rear edges (the stern is still inside the portal at first, so its light comes from behind the ring)
    stern_light = point_light('giant_stern_light', (0.5, 0.72, 1.0), (0.0, -2330.0, 0.0), giant, 60.0)
    light_keys(stern_light, 'giant_stern_light', ((1, 0), (fr(25.5) + 30, 0), (fr(25.5) + 60, 1.2e7), (LAST + 300, 1.2e7)))
    escort_sites = [(-320, -640, 0), (320, -640, 0), (-520, -520, 60),
                    (520, -560, -60), (-420, -1300, 160), (440, -1400, -150)]
    escorts = [esc_tpl.place('escort_%d' % i, s, (0, 0, math.pi), (1, 1, 1))
               for i, s in enumerate(escort_sites)]
    # sides: the hero is pale with one bold blue stripe (a spine stripe plus a band round the hull, so every
    # camera sees it); the enemy is dark with red markings. Colours only: the ship assets stay as exported.
    def blue_stripe(mat_name, blue):
        mat = bpy.data.materials[mat_name]
        nt_ = mat.node_tree
        bsdf = nt_.nodes['Principled BSDF']
        # R2: the hull's own worn base colour (ship script) feeds the stripe; the stripe's blue keeps the wear's brightness
        lk_ = bsdf.inputs['Base Color'].links
        base_sock = lk_[0].from_socket if lk_ else None
        base = tuple(bsdf.inputs['Base Color'].default_value)
        co_ = nt_.nodes.new('ShaderNodeTexCoord')
        sp = nt_.nodes.new('ShaderNodeSeparateXYZ')
        nt_.links.new(co_.outputs['Object'], sp.inputs['Vector'])

        def op(kind, a=None, b=None, clamp=False):
            n_ = nt_.nodes.new('ShaderNodeMath')
            n_.operation, n_.use_clamp = kind, clamp
            for i_, v_ in enumerate((a, b)):
                if isinstance(v_, (int, float)):
                    n_.inputs[i_].default_value = v_
                elif v_ is not None:
                    nt_.links.new(v_, n_.inputs[i_])
            return n_.outputs[0]
        spine = op('LESS_THAN', op('ABSOLUTE', sp.outputs['X']), 4.5)
        band = op('MULTIPLY', op('GREATER_THAN', sp.outputs['Y'], -40.0), op('LESS_THAN', sp.outputs['Y'], -26.0))
        mask = op('ADD', spine, band, clamp=True)
        mix = nt_.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        if base_sock is not None:
            nt_.links.new(base_sock, mix.inputs[6])
            bw_ = nt_.nodes.new('ShaderNodeMix')
            bw_.data_type, bw_.blend_type = 'RGBA', 'MULTIPLY'
            bw_.inputs[0].default_value = 1.0
            bw_.inputs[6].default_value = blue
            wm_ = nt_.nodes.get('wear_mult')
            if wm_ is not None:
                nt_.links.new(wm_.outputs[0], bw_.inputs[7])
            else:
                bw_.inputs[7].default_value = (1, 1, 1, 1)
            nt_.links.new(bw_.outputs[2], mix.inputs[7])
        else:
            mix.inputs[6].default_value = base
            mix.inputs[7].default_value = blue
        nt_.links.new(mask, mix.inputs[0])
        nt_.links.new(mix.outputs[2], bsdf.inputs['Base Color'])
    for n_ in ('hero_ceramic_armor', 'hero_ceramic_light', 'hero_ceramic_dark'):
        blue_stripe(n_, (0.01, 0.10, 0.85, 1))
    for n_ in ('flagship_ceramic_light', 'flagship_ceramic_armor'):
        # R2: the colour lives in the wear node group's tint node (the Base Color socket is linked to the wear network)
        bpy.data.materials[n_].node_tree.nodes['wear_tint'].outputs[0].default_value = (
            (0.30, 0.015, 0.015, 1) if n_.endswith('light') else (0.09, 0.09, 0.10, 1))
    def r6_detail(mat, s_panel, s_win, s_cluster, win_strength, win_col, bump_dist, bump_k, seam=0.04):
        """R6a/c: mid-scale surface detail in the shader only: bevelled panel seams (bump), plate shade, and rows of
        small lit windows in clusters on the near-vertical faces. Object coordinates (fixed to the hull)."""
        nt_ = mat.node_tree
        bsdf = nt_.nodes['Principled BSDF']
        out_n = nt_.nodes['Material Output']
        tc = nt_.nodes.new('ShaderNodeTexCoord')
        sp = nt_.nodes.new('ShaderNodeSeparateXYZ')
        sn = nt_.nodes.new('ShaderNodeSeparateXYZ')
        nt_.links.new(tc.outputs['Object'], sp.inputs[0])
        nt_.links.new(tc.outputs['Normal'], sn.inputs[0])
        u_ = mth(nt_, 'ADD', sp.outputs[0], sp.outputs[1])
        vs = nt_.nodes.new('ShaderNodeCombineXYZ')
        nt_.links.new(u_, vs.inputs[0])
        nt_.links.new(sp.outputs[2], vs.inputs[1])
        vt = nt_.nodes.new('ShaderNodeCombineXYZ')
        nt_.links.new(sp.outputs[0], vt.inputs[0])
        nt_.links.new(sp.outputs[1], vt.inputs[1])
        top = mth(nt_, 'GREATER_THAN', mth(nt_, 'ABSOLUTE', sn.outputs[2]), 0.6)
        side = mth(nt_, 'SUBTRACT', 1.0, mth(nt_, 'MULTIPLY', top, 0.4))
        mv = nt_.nodes.new('ShaderNodeMix')
        mv.data_type = 'VECTOR'
        nt_.links.new(top, mv.inputs[0])
        nt_.links.new(vs.outputs[0], mv.inputs[4])
        nt_.links.new(vt.outputs[0], mv.inputs[5])

        def brick(scale, mortar, c1, c2, smooth_=0.0):
            b = nt_.nodes.new('ShaderNodeTexBrick')
            b.inputs['Scale'].default_value = scale
            b.inputs['Mortar Size'].default_value = mortar
            b.inputs['Mortar Smooth'].default_value = smooth_
            b.inputs['Color1'].default_value = c1
            b.inputs['Color2'].default_value = c2
            b.inputs['Mortar'].default_value = (0, 0, 0, 1)
            b.offset = 0.0       # a grid of panels, not a brick wall
            b.inputs['Brick Width'].default_value = 1.0
            b.inputs['Row Height'].default_value = 0.5
            nt_.links.new(mv.outputs[1], b.inputs['Vector'])
            return b
        pan = brick(s_panel, seam, (1, 1, 1, 1), (0.9, 0.9, 0.92, 1), 0.2)
        bw_p = nt_.nodes.new('ShaderNodeRGBToBW')
        nt_.links.new(pan.outputs['Color'], bw_p.inputs[0])
        bm_ = nt_.nodes.new('ShaderNodeBump')
        bm_.inputs['Strength'].default_value = bump_k
        bm_.inputs['Distance'].default_value = bump_dist
        nt_.links.new(bw_p.outputs[0], bm_.inputs['Height'])
        nl = bsdf.inputs['Normal'].links
        if nl:
            nt_.links.new(nl[0].from_socket, bm_.inputs['Normal'])
        nt_.links.new(bm_.outputs[0], bsdf.inputs['Normal'])
        bl = bsdf.inputs['Base Color'].links
        mx = nt_.nodes.new('ShaderNodeMix')
        mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
        mx.inputs[0].default_value = 1.0
        if bl:
            nt_.links.new(bl[0].from_socket, mx.inputs[6])
        else:
            mx.inputs[6].default_value = tuple(bsdf.inputs['Base Color'].default_value)
        nt_.links.new(pan.outputs['Color'], mx.inputs[7])
        nt_.links.new(mx.outputs[2], bsdf.inputs['Base Color'])
        win = brick(s_win, 0.12,(1, 1, 1, 1), (0, 0, 0, 1))
        bw_w = nt_.nodes.new('ShaderNodeRGBToBW')
        nt_.links.new(win.outputs['Color'], bw_w.inputs[0])
        nz = nt_.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = s_cluster
        nz.inputs['Detail'].default_value = 3.0
        nt_.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        clus = mth(nt_, 'GREATER_THAN', nz.outputs['Fac'], 0.66 if abs(s_win - 1.2) < 1e-6 else 0.56)   # T4: hero windows, about half as many
        wmask = mth(nt_, 'MULTIPLY', mth(nt_, 'MULTIPLY', mth(nt_, 'GREATER_THAN', bw_w.outputs[0], 0.75), clus), side)
        em = nt_.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = win_col
        nt_.links.new(mth(nt_, 'MULTIPLY', wmask, win_strength), em.inputs['Strength'])
        sock_in = out_n.inputs['Surface']
        src_n = sock_in.links[0].from_node
        if src_n.type == 'MIX_SHADER':
            sock_in = src_n.inputs[1]
        prev = sock_in.links[0].from_socket
        add = nt_.nodes.new('ShaderNodeAddShader')
        nt_.links.new(prev, add.inputs[0])
        nt_.links.new(em.outputs[0], add.inputs[1])
        nt_.links.new(add.outputs[0], sock_in)
    for n_ in ('hero_ceramic_armor', 'hero_ceramic_light', 'hero_ceramic_dark'):
        # T4: windows a third of the size (scale x3), about half as many (cluster threshold up), strength 0.8
        r6_detail(bpy.data.materials[n_], 0.07, 1.2, 0.09, 0.8, (1.0, 0.78, 0.4, 1), 0.08, 0.35, 0.015)
    r6_detail(m_giant, 0.8, 2.2, 0.16, 8.0, (1.0, 0.7, 0.3, 1), 0.01, 0.5)
    hero_frames = sorted(set(range(1, LAST + 1, 6)) | set(range(F_JINK - 3, F_JINK + 28)) | {LAST})
    for f in hero_frames:   # every frame through the jink so the lurch keeps its shape
        x, y, z, yaw, roll = hero_at((f - 1) / FPS)
        key(hero, [(f, {'location': (x, y, z), 'rotation_euler': (0, roll, yaw)})])
    hero.animation_data.action.name = 'hero_flight_action'
    for i, e in enumerate(escorts):
        # H3: the formation flies parallel to the hero: its heading (bow to -Y, yaw copied from the hero), the hero's
        # speed, a fixed slot; no roll copied (they hold their own straight course through the jink)
        pts_e = []
        for f in range(1, fr(ft(F_JINK) + 0.5), 4):
            t = ft(f)
            yaw = hero_at(min(t, ft(F_JINK)))[3]
            pts_e.append((f, {'location': tuple(chaser_at(i, t)), 'rotation_euler': (0, 0, yaw)}))
        hold_e = chaser_at(i, ft(F_JINK))
        if i < 2:        # they stay on the gun line behind the hero's old place until the beam arrives
            pts_e.append((fr(30), {'location': tuple(TRAP_SITES[i]), 'rotation_euler': (0, 0, 0)}))
        else:            # wingmen coast on, still parallel
            pts_e.append((fr(30), {'location': (hold_e.x, hold_e.y - 40, hold_e.z + 20), 'rotation_euler': (0, 0, 0)}))
        key(e, pts_e)
    # H3 check: heading difference and offset from the hero every 24 frames up to the beam (printed in the run output)
    def all_fcurves(act):
        return [fc for layer in act.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]

    def ev_(obj, path, idx, f):
        for fc_ in all_fcurves(obj.animation_data.action):
            if fc_.data_path == path and fc_.array_index == idx:
                return fc_.evaluate(f)
        return 0.0
    for f_chk in range(1, F_BEAM + 1, 24):
        hz_ = ev_(hero, 'rotation_euler', 2, f_chk)
        row_ = []
        for i, e in enumerate(escorts):
            dyaw = math.degrees(ev_(e, 'rotation_euler', 2, f_chk) - hz_)
            off = tuple(round(ev_(e, 'location', k, f_chk) - ev_(hero, 'location', k, f_chk)) for k in range(3))
            row_.append('e%d %+.1fdeg %s' % (i, dyaw, off))
        REPORT.append('H3 f%d: ' % f_chk + ' | '.join(row_))
    key(flag, [(1, {'location': FLAG}), (fr(30), {'location': FLAG})])
    # hidden (zero scale) until the aperture is fully open, so it never shows as a dark blot earlier
    # it then comes forward out of the gate and grows past the gate's width
    # bow first along the gate's axis (+Y, the ring's normal): fixed scale and heading, it only translates
    # emergence frames (659-711). Moving them later to the gate shots (726-888) made the hull vanish from the render
    # in every test (cause not found), so they stay at the timing that renders
    # G4b: a third of the hull is through by the end of the first gate shot (bow 1,550 m out at 794) and three
    # quarters by 879 (bow 3,400 m out); the ship starts coming through as soon as the ring is full (frame 752)
    G_IN, G_MID, G_OUT = 640, 683, 711
    GIANT_MID = tuple(Vector(APERT) + GATE_N * (1550.0 - G_LEN / 2))
    GIANT1 = tuple(Vector(APERT) + GATE_N * (3400.0 - G_LEN / 2))
    key(giant, [(1, {'location': GIANT0, 'scale': TINY}), (G_IN - 1, {'location': GIANT0, 'scale': TINY}),
                (G_IN, {'location': GIANT0, 'scale': (1, 1, 1)}),
                (G_MID, {'location': GIANT_MID, 'scale': (1, 1, 1)}),
                (G_OUT, {'location': GIANT1, 'scale': (1, 1, 1)}),
                (888, {'location': GIANT1, 'scale': (1, 1, 1)})])

    # item B2: a soft blue glow lying in the ring's plane where the hull crosses the portal (centred on the hull's
    # cross-section, 2,300 x 1,300 m, inside the 3,400 m ring); it appears with the bow
    # (tried a blue glow ellipse here: it read as an opaque pale patch behind the hull, so it is not used; the aperture
    # ring and disc already light the hull's edge)

    # shade for the giant: an invisible disc between it and the key sun, so it is a black
    # silhouette; it casts shadow but is not visible to the camera
    shade = fx('giant_shade', 'disc', m_black, tuple(Vector(GIANT0) + sun_dir * 2600), None,
               scale=(2600,) * 3, shadow=True)
    shade.rotation_euler = sun_dir.to_track_quat('Z', 'Y').to_euler()
    shade.children[0].visible_camera = False
    key(shade, [(1, {'location': tuple(Vector(GIANT0) + sun_dir * 2600), 'scale': (2600,) * 3}),
                (G_IN, {'location': tuple(Vector(GIANT0) + sun_dir * 2600), 'scale': (2600,) * 3}),
                (G_MID, {'location': tuple(Vector(GIANT_MID) + sun_dir * 2600), 'scale': (2600,) * 3}),
                (G_OUT, {'location': tuple(Vector(GIANT1) + sun_dir * 2600), 'scale': (2600,) * 3}),
                (888, {'location': tuple(Vector(GIANT1) + sun_dir * 2600), 'scale': (2600,) * 3})])

    # ------------------------------------------------------------ hero engines, thrusters, railgun, plate
    nozzles = [((0, 91, 0.3), 4.2, 1.4), ((-7.6, 91, -0.6), 2.9, 1.0), ((7.6, 91, -0.6), 2.9, 1.0)]
    g_blue_plume = glow_mat('hero_plume_glow', (0.15, 0.45, 1.0, 1), 3.5, 3.0)    # softer: edges fade out fully
    m_plume_core_b = make_mat('hero_plume_core', (0.75, 0.9, 1.0, 1), emit=10)
    # R4b: plume materials with a nozzle-to-tip gradient, soft edges and crawling axial streaks (material only)
    pm_blue = plume_mat('hero_plume_gradient', (0.15, 0.45, 1.0, 1), 6.0)
    pm_blue_core = plume_mat('hero_plume_core_gradient', (0.75, 0.9, 1.0, 1), 18.0, core=True, rate=0.09)
    pm_red = plume_mat('enemy_plume_gradient', (1.0, 0.22, 0.03, 1), 7.0)
    pm_red_core = plume_mat('enemy_plume_core_gradient', (1.0, 0.7, 0.4, 1), 40.0, core=True, rate=0.09)
    for i, (loc, r, k) in enumerate(nozzles):
        r *= 0.85                      # the plume starts narrower than the bell so the rings stay visible
        loc = (loc[0], loc[1] + 2.5, loc[2])
        outer = fx('hero_plume_%d' % i, 'cone', pm_blue, loc, hero, top=0.15)
        key(outer, [(1, {'scale': (r * 0.9, 20 * k, r * 0.9)}),
                    (fr(5), {'scale': (r * 1.0, 24 * k, r * 1.0)}),
                    (fr(8), {'scale': (r * 1.2, 54 * k, r * 1.2)}),
                    (fr(13), {'scale': (r * 1.2, 66 * k, r * 1.2)}),
                    (fr(22), {'scale': (r * 0.95, 30 * k, r * 0.95)}),
                    (LAST, {'scale': (r * 0.85, 22 * k, r * 0.85)})])
        inner = fx('hero_plume_core_%d' % i, 'cone', pm_blue_core, loc, hero, top=0.1)
        key(inner, [(1, {'scale': (r * 0.3, 12 * k, r * 0.3)}),
                    (fr(8), {'scale': (r * 0.35, 28 * k, r * 0.35)}),
                    (fr(13), {'scale': (r * 0.35, 34 * k, r * 0.35)}),
                    (LAST, {'scale': (r * 0.25, 10 * k, r * 0.25)})])
    # enemy plumes: red-orange, a bright core and a long translucent tapering flame; they lengthen while the escorts
    # close in on the hero (to ~14 s) and flicker every few frames
    g_orange = glow_mat('enemy_plume_glow', (1.0, 0.22, 0.03, 1), 4.0, 1.5)
    m_core_o = make_mat('enemy_plume_core', (1.0, 0.7, 0.4, 1), emit=40)
    rng_p = random.Random(SEED + 9)

    def enemy_plume(tag, parent, loc, r, length_cruise, length_push):
        for part, mat_, rr, ll in (('glow', pm_red, r, 1.0), ('core', pm_red_core, r * 0.45, 0.45)):
            pl = fx('%s_plume_%s' % (tag, part), 'cone', mat_, loc, parent, top=0.12)
            pts_pl = []
            for f in range(1, LAST + 1, 4):
                push = 1.0 - smooth((ft(f) - 12.0) / 3.0)          # accelerating until the trap, then coasting
                ln = (length_cruise + (length_push - length_cruise) * push) * ll * rng_p.uniform(0.88, 1.12)
                pts_pl.append((f, {'scale': (rr * rng_p.uniform(0.95, 1.08), ln, rr)}))
            key(pl, pts_pl)
    for i, e in enumerate(escorts):
        enemy_plume('escort_%d' % i, e, (0, 58, 0), 6.5, 62.0, 95.0)
    for j, xo in enumerate((-60.0, 0.0, 60.0)):
        enemy_plume('flagship_%d' % j, flag, (xo, 348, 0), 24.0, 320.0, 360.0)
    eng_light = point_light('hero_engine_light', (0.3, 0.55, 1.0), (0, 96, 2), hero, 6.0)
    light_keys(eng_light, 'hero_engine_light', ((1, 1.0e6), (fr(8), 2.5e6), (fr(13), 3e6),
                                                  (fr(22), 1.5e6), (LAST, 1.0e6)))
    # H4: no side thrusters: the dodge is a barrel roll with the main engines lit
    bar = empty('railgun_charge', (0, 60, 4.0), hero, (0, 0, math.pi))
    shape('railgun_charge_glow', 'beam', g_blue, bar)
    key(bar, [(1, {'scale': TINY}), (fr(22), {'scale': TINY}),
              (fr(22.5), {'scale': (1.2, 6, 1.2)}), (fr(29.4), {'scale': (2.6, 146, 2.6)}),
              (LAST, {'scale': (2.6, 146, 2.6)})])
    barc = empty('railgun_charge_core', (0, 60, 4.0), hero, (0, 0, math.pi))
    shape('railgun_charge_core_mesh', 'beam', m_core_b, barc)
    key(barc, [(1, {'scale': TINY}), (fr(22), {'scale': TINY}),
               (fr(22.5), {'scale': (0.35, 6, 0.35)}), (fr(29.4), {'scale': (0.6, 146, 0.6)}),
               (LAST, {'scale': (0.6, 146, 0.6)})])
    glow = fx('railgun_muzzle_glow', 'sphere', g_blue, (0, -90, 1.6), hero)
    grow(glow, [(1, 0), (fr(24), 0), (fr(26), 3), (fr(29.4), 11), (LAST, 11)])
    glow_core = fx('railgun_muzzle_core', 'sphere', m_core_b, (0, -90, 1.6), hero)
    grow(glow_core, [(1, 0), (fr(24), 0), (fr(26), 1.0), (fr(29.4), 3.2), (LAST, 3.2)])
    rail_light = point_light('railgun_light', (0.45, 0.7, 1.0), (0, -70, 8), hero, 4.0)
    light_keys(rail_light, 'railgun_light', ((1, 0), (fr(22), 0), (fr(26), 7e5), (fr(29.4), 2.2e6), (LAST, 2.2e6)))   # R1x: was 2e6/7e6, which blew the bow out
    # lies flush in the port deck lane (deck top z ~9.2 at y = -10), hull ceramic, until the hit
    PLATE = (-10.45, -10, 8.5)
    plate = fx('shed_plate', 'box', m_plate, PLATE, hero, scale=(5.5, 22, 1.1), shadow=True)
    key(plate, [(1, {'location': PLATE, 'rotation_euler': (0, 0, 0)}),
                (fr(7.5), {'location': PLATE, 'rotation_euler': (0, 0, 0)}),
                (fr(9), {'location': (-70, 120, -30), 'rotation_euler': (2.2, 1.1, 3.0)}),
                (fr(10), {'location': (-110, 260, -60), 'rotation_euler': (3.4, 1.9, 4.6), 'scale': (5.5, 22, 1.1)}),
                (fr(10) + 1, {'scale': TINY})])

    # ------------------------------------------------------------ explosions
    def boom(name, f, loc, r, light=4e7, seed=1, vol=True):
        """White flash, two noisy fire shells, smoke, sparks and a light. vol=False (the distant escort deaths, STATUS 92):
        the shells and wisps are soft noisy surface blobs, because live volumes tripled the frame cost."""
        flash = fx(name + '_flash', 'sphere', flash_mat('boom_flash_' + name), loc)    # R4c: a torn, noisy edge
        grow(flash, [(f - 1, 0), (f, r * 0.3), (f + 2, r * 0.5), (f + 4, 0)])
        cy_ = bpy.context.scene.cycles        # R4: coarse volumes, at most one scattering bounce
        for attr_, val_ in (('volume_bounces', 0), ('volume_step_rate', 3.0), ('volume_max_steps', 48)):
            if hasattr(cy_, attr_):
                setattr(cy_, attr_, val_)
        for k, (big, life) in enumerate(((1.0, 13), (1.2, 20))):
            # R4a: a volume shell: 3D noise x a radial falloff that is zero before the mesh, emission from a ramp on
            # density x a per-boom heat value keyed 1 -> 0, so the fire cools into dark smoke
            if vol:
                mat_ = vol_fire_mat('fire_vol_%s_%d' % (name, k), r * big * 1.05, 11.0 if k == 0 else 8.0, deep=bool(k))
                heat_ = mat_.node_tree.nodes['heat'].outputs[0]
                for f_h, v_h in ((f, 1.0), (f + int(life * 0.45), 0.5), (f + life, 0.0)):
                    heat_.default_value = v_h
                    heat_.keyframe_insert('default_value', frame=f_h)
            else:
                mat_ = fire_mat('fire_srf_%s_%d' % (name, k), (0.3, 0.02, 0.0, 1), (1.0, 0.35, 0.05, 1),
                                (1.0, 0.85, 0.5, 1), 16.0 if k == 0 else 11.0, edge=2.4)    # soft, clear at the rim
            shell = fx('%s_fire%d' % (name, k), 'volsphere' if vol else 'blob', mat_, loc, seed=seed + k,
                       rot=(rng.uniform(0, 6), rng.uniform(0, 6), 0))
            grow(shell, [(f - 1, 0), (f + 1, r * 0.25 * big), (f + 8 + 3 * k, r * 0.8 * big),
                         (f + life, r * 1.05 * big), (f + life + 8, 0)])
            shell.animation_data.action.name = shell.name.lower() + '_scale_action'
            show_between(shell, f - 1, f + life + 9)
            shell.rotation_euler = (rng.uniform(0, 6), rng.uniform(0, 6), 0)
            shell.keyframe_insert('rotation_euler', frame=f)
            shell.rotation_euler = (shell.rotation_euler[0] + 1.4, shell.rotation_euler[1] + 1.0, 0.8)
            shell.keyframe_insert('rotation_euler', frame=f + life + 8)
        m_smoke_v = vol_smoke_mat('smoke_vol_' + name, r * 0.55) if vol else smoke_mat('smoke_srf_' + name)   # R4a
        for j in range(5):      # several small wisps drifting apart instead of one big ball
            d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
            smoke = fx('%s_smoke_%d' % (name, j), 'volsphere' if vol else 'blob', m_smoke_v, loc, seed=seed + 5 + j,
                       shadow=False)
            far = Vector(loc) + d * r * rng.uniform(0.8, 1.6)
            life = rng.randint(32, 48)
            key(smoke, [(f + 2, {'scale': TINY, 'location': loc}),
                        (f + 10, {'scale': (r * 0.28,) * 3, 'location': loc}),
                        (f + life, {'scale': (r * 0.55,) * 3, 'location': tuple(far)}),
                        (f + life + 8, {'scale': TINY, 'location': tuple(far)})])
            show_between(smoke, f + 2, f + life + 9)
        for j in range(16):
            d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
            sp = fx('%s_spark_%d' % (name, j), 'spindle', m_spark, loc,
                    rot=d.to_track_quat('Y', 'Z').to_euler())
            dist = r * rng.uniform(2.5, 6.0)
            L = max(0.8, r * 0.05)
            key(sp, [(f - 1, {'scale': TINY, 'location': loc}),
                     (f, {'scale': (L * 0.08, L * 3, L * 0.08), 'location': loc}),
                     (f + 26, {'scale': (L * 0.05, L * 2, L * 0.05),
                               'location': tuple(Vector(loc) + d * dist)}),
                     (f + 28, {'scale': TINY, 'location': tuple(Vector(loc) + d * dist)})])
        lt = point_light(name + '_light', (1.0, 0.5, 0.15), loc, None, max(3.0, r * 0.3))
        light_keys(lt, name + '_light', ((f - 1, 0), (f + 1, light), (f + 14, light * 0.35),
                                          (f + 34, 0), (LAST, 0)))

    px, py, pz, _, _ = hero_at(7.5)
    boom('plate_hit', fr(7.6), (px - 10.45, py - 10, pz + 9.5), 20, light=6e6, seed=3)

    # ------------------------------------------------------------ enemy fire (5-10 s)
    # the two blockers ahead fire head-on first (5-10 s); from the slip shot the two chasers fire from the hero's tail
    shots_fire = [(5.0 + i * 0.33 + rng.uniform(0, 0.1), 2 + i % 2) for i in range(14)]   # the two wingmen fire from their slots
    shots_fire += [(10.0 + k * 0.3 + rng.uniform(0, 0.08), k % 2) for k in range(14)]
    for i, (t0, src) in enumerate(shots_fire):
        sx, sy, sz = tuple(chaser_at(src, t0)) if isinstance(src, int) else src
        hx, hy, hz, _, _ = hero_at(t0 + 0.2)
        miss = Vector((rng.uniform(-70, 70), 0, rng.uniform(-50, 50)))
        a = Vector((sx, sy, sz))
        b = Vector((hx, hy, hz)) + miss
        d = (b - a).normalized()
        end = b + d * 700
        rot = d.to_track_quat('Y', 'Z').to_euler()
        f0, f1 = fr(t0), fr(t0) + 8   # a thin streak that crosses the picture in a few frames
        for tag, mat_, w, ln_ in (('glow', g_orange, 0.7, 95), ('core', m_core, 0.18, 85)):
            bolt = fx('enemy_bolt_%s_%d' % (tag, i), 'spindle', mat_, tuple(a), rot=rot)
            key(bolt, [(max(1, f0 - 1), {'scale': TINY, 'location': tuple(a)}),
                       (f0, {'scale': (w, ln_, w), 'location': tuple(a)}),
                       (f1, {'scale': (w, ln_, w), 'location': tuple(end)}),
                       (f1 + 1, {'scale': TINY, 'location': tuple(end)})])
        flash = fx('muzzle_flash_%d' % i, 'sphere', m_core, tuple(a))
        grow(flash, [(max(1, f0 - 1), 0), (f0, 10), (f0 + 3, 0)])
        mlt = point_light('muzzle_light_%d' % i, (1.0, 0.45, 0.1), tuple(a), None, 4.0)
        light_keys(mlt, 'muzzle_light_%d' % i, ((max(1, f0 - 1), 0), (f0, 3e6), (f0 + 4, 0), (LAST, 0)))

    # ------------------------------------------------------------ flagship charge + trap
    ldir = LOCK - MUZZLE
    LLEN, ldn = ldir.length, ldir.normalized()
    lrot = ldn.to_track_quat('Y', 'Z').to_euler()      # one line for the dashes, the solid line and the beam
    # the charging orb stays inside the 34 m aperture; it brightens as the gun powers up
    # superlaser-style charge-up: 7 emitters round the rim of the 34 m aperture fire thin tributary rays inward,
    # switching on one after another, to one focal point 40 m ahead of the muzzle where a ball of light grows
    FOCAL = MUZZLE + ldn * 40.0
    # the lance's aperture reads as a flat white disc in close-up: a deep-red plug just in front of it, so the
    # charge rays and the ball show against a dark red mouth
    root_ch = empty('charge_rays_root', tuple(MUZZLE), None, tuple(lrot))
    m_plug = make_mat('aperture_plug_red', (0.12, 0.004, 0.002, 1), emit=1.0)
    # R6b: the plug is the back of the barrel: concentric focusing rings, iris blades, a dark centre (material only)
    nt_pl = m_plug.node_tree
    bs_pl = nt_pl.nodes['Principled BSDF']
    bs_pl.inputs['Emission Color'].default_value = (0.9, 0.03, 0.012, 1)
    co_pl = nt_pl.nodes.new('ShaderNodeTexCoord')
    sp_pl = nt_pl.nodes.new('ShaderNodeSeparateXYZ')
    nt_pl.links.new(co_pl.outputs['Object'], sp_pl.inputs[0])
    rad_pl = mth(nt_pl, 'POWER', mth(nt_pl, 'ADD', mth(nt_pl, 'POWER', sp_pl.outputs[0], 2.0),
                                      mth(nt_pl, 'POWER', sp_pl.outputs[1], 2.0)), 0.5)
    # T1: the ring faces are dark metal; light comes only from the thin gaps between rings (about 12 % of the area)
    rings_pl = mth(nt_pl, 'GREATER_THAN', mth(nt_pl, 'PINGPONG', mth(nt_pl, 'MULTIPLY', rad_pl, 9.0), 1.0), 0.88)
    ang_pl = mth(nt_pl, 'ARCTAN2', sp_pl.outputs[1], sp_pl.outputs[0])
    blade_pl = mth(nt_pl, 'ABSOLUTE', mth(nt_pl, 'SINE', mth(nt_pl, 'ADD', mth(nt_pl, 'MULTIPLY', ang_pl, 6.0),
                                                           mth(nt_pl, 'MULTIPLY', rad_pl, 5.0))))
    blade_pl = mth(nt_pl, 'MULTIPLY_ADD', blade_pl, 0.7, 0.3)
    centre_pl = mth(nt_pl, 'MULTIPLY_ADD', rad_pl, 1.4, 0.12, clamp=True)
    lit_pl = mth(nt_pl, 'MULTIPLY', mth(nt_pl, 'MULTIPLY', rings_pl, 1.3), mth(nt_pl, 'MULTIPLY', blade_pl, centre_pl))
    gain_pl = nt_pl.nodes.new('ShaderNodeValue')      # T1: keyed in the K4b block: the mouth follows the old charge / dark hold / flare
    gain_pl.name = gain_pl.label = 'mouth_gain'
    gain_pl.outputs[0].default_value = 1.0
    nt_pl.links.new(mth(nt_pl, 'MULTIPLY', mth(nt_pl, 'MULTIPLY', lit_pl, 1.2), gain_pl.outputs[0]),
                    bs_pl.inputs['Emission Strength'])
    plug = fx('aperture_plug', 'disc', m_plug,
              tuple(MUZZLE + ldn * 4.0), scale=(16.6, 16.6, 16.6), rot=tuple(ldn.to_track_quat('Z', 'Y').to_euler()))
    # R6b: hoops in front of the plug, a pod at each of the seven ray starts, heat-sink fins behind the ring
    m_hoop = make_mat('gun_focus_ring', (0.05, 0.05, 0.06, 1), rough=0.35, metal=0.8)
    m_pod = make_mat('gun_emitter_pod', (0.08, 0.08, 0.09, 1), rough=0.4, metal=0.7)
    m_lens = make_mat('gun_emitter_lens', (1.0, 0.1, 0.05, 1), emit=30.0)
    m_fin = make_mat('gun_heat_fin', (0.035, 0.03, 0.03, 1), rough=0.55, metal=0.6)
    for k_h, (y_h, r_h) in enumerate(((4.6, 17.0), (6.4, 15.6), (8.2, 14.0))):
        fx('gun_hoop_%d' % k_h, 'ring', m_hoop, (0, y_h, 0), root_ch, rot=(math.pi / 2, 0, 0), scale=(r_h,) * 3, minor=0.03)
    for i_p in range(7):
        a_p = i_p * math.tau / 7
        c_p, s_p = math.cos(a_p), math.sin(a_p)
        fx('gun_pod_%d' % i_p, 'box', m_pod, (18.4 * c_p, -0.4, 18.4 * s_p), root_ch, rot=(0, -a_p, 0), scale=(3.0, 3.6, 3.4))
        fx('gun_lens_%d' % i_p, 'box', m_lens, (17.3 * c_p, 1.5, 17.3 * s_p), root_ch, rot=(0, -a_p, 0), scale=(1.2, 0.4, 1.4))
    for i_f in range(18):
        a_f = i_f * math.tau / 18
        fx('gun_fin_%d' % i_f, 'box', m_fin, (20.5 * math.cos(a_f), -7.0, 20.5 * math.sin(a_f)), root_ch,
           rot=(0, -a_f, 0), scale=(5.0, 11.0, 0.5))
    ball_r = lambda f: 3.0 + 6.0 * smooth((f - (F_DOT0 - 20)) / (F_BEAM - 1 - (F_DOT0 - 20)))
    ball_r = lambda f: 3.0 + 6.0 * smooth((f - (F_DOT0 - 20)) / (F_BEAM - 1 - (F_DOT0 - 20)))
    charge = fx('flagship_charge', 'sphere', g_red, tuple(FOCAL))
    charge_core = fx('flagship_charge_core', 'sphere', m_core, tuple(FOCAL))
    ball_pts, f_, per_ = [(1, 0.0), (F_DOT0 - 21, 0.0)], F_DOT0 - 20, 14.0
    while f_ < F_BEAM - 1:                                # the ball pulses, faster and faster
        r0 = ball_r(f_)
        ball_pts += [(f_, r0 * 0.8), (min(F_BEAM - 1, f_ + int(per_ / 2)), r0 * 1.2)]
        f_ += max(3, int(per_))
        per_ = max(3.0, per_ * 0.82)
    ball_pts += [(F_BEAM - 1, 9.0), (F_BEAM, 24.0), (F_BEAM + 3, 12.0), (F_BEAM + 7, 0.0), (LAST, 0.0)]
    ball_pts = sorted({f: s for f, s in ball_pts}.items())
    grow(charge, ball_pts)
    grow(charge_core, [(f, s * 0.4) for f, s in ball_pts])
    g_trib = glow_mat('charge_tributary_glow', (1.0, 0.06, 0.03, 1), 45.0, 1.5)
    for i_r in range(7):
        ang_r = i_r * math.tau / 7
        rim = Vector((17.0 * math.cos(ang_r), 0.0, 17.0 * math.sin(ang_r)))
        d_r = Vector((0.0, 40.0, 0.0)) - rim
        ray = fx('charge_ray_%d' % i_r, 'beam', g_trib, tuple(rim), root_ch,
                 rot=tuple(d_r.normalized().to_track_quat('Y', 'Z').to_euler()))
        on_f = F_DOT0 - 20 + i_r * 9
        key(ray, [(1, {'scale': TINY}), (on_f - 1, {'scale': TINY}), (on_f, {'scale': (0.5, d_r.length, 0.5)}),
                  (F_BEAM - 1, {'scale': (0.9, d_r.length, 0.9)}), (F_BEAM, {'scale': (1.6, d_r.length, 1.6)}),
                  (F_BEAM + 6, {'scale': TINY}), (LAST, {'scale': TINY})])
    charge_light = point_light('flagship_charge_light', (1.0, 0.1, 0.05), tuple(MUZZLE + Vector((0, 40, 0))), None, 30.0)
    light_keys(charge_light, 'flagship_charge_light', ((1, 0), (F_DOT0 - 30, 0), (F_TIGHT, 5e5),
                                                         (F_BEAM - 1, 1e6), (F_BEAM + 40, 0), (LAST, 0)))

    # targeting: a DOTTED line, never solid, from the muzzle to the hero. It builds dash by dash from the muzzle,
    # hunts (the far end wanders round the hero, overshoots, drifts off and comes back), tightens and blinks
    # faster as the gun charges, ends AT the hero and stays on his old place while he jinks. The first solid
    # thing is the beam itself. Every dash has the same thin width.
    g_dash = glow_mat('target_line_glow', (1.0, 0.04, 0.02, 1), 40.0, 1.5)   # thin, so bright
    m_dash = make_mat('target_line_core', (1.0, 0.55, 0.45, 1), emit=300)
    F_FREEZE = F_JINK - 6

    def steps(states, size):
        """[(frame, visible)] -> one-frame on/off keys (no in-between sizes)."""
        out, prev = [], None
        for f, on in states:
            if prev is not None and prev[1] != on:
                out.append((f - 1, {'scale': size if prev[1] else TINY}))
            out.append((f, {'scale': size if on else TINY}))
            prev = (f, on)
        return out

    def aim_at(f):
        """The line's far end: the hero plus a wander that shrinks as the gun charges; frozen on his old place."""
        if f >= F_FREEZE:
            return Vector(LOCK)
        hx, hy, hz, _, _ = hero_at(ft(f))
        s1 = smooth((f - F_DOT0) / (F_TIGHT - F_DOT0))
        s2 = smooth((f - F_TIGHT) / (F_FREEZE - F_TIGHT))
        amp = 130 * (1 - s1) + 14 * (1 - s2)
        return Vector((hx + amp * (math.sin(0.21 * f) + 0.5 * math.sin(0.53 * f + 1.0)),
                       hy + amp * 0.8 * math.sin(0.12 * f + 0.5),
                       hz + amp * 0.6 * (math.cos(0.17 * f + 2.0) + 0.4 * math.sin(0.4 * f))))

    pivot = empty('target_pivot', tuple(MUZZLE))
    aim_len, prev_rot, pts_p = {}, None, []
    for f in list(range(F_DOT0 - 2, F_BEAM, 2)) + [F_BEAM - 1, F_BEAM]:
        d_ = aim_at(f) - MUZZLE
        aim_len[f] = d_.length
        q_ = d_.normalized().to_track_quat('Y', 'Z')
        prev_rot = q_.to_euler('XYZ', prev_rot) if prev_rot else q_.to_euler()
        pts_p.append((f, {'rotation_euler': tuple(prev_rot)}))
    key(pivot, [(1, {'rotation_euler': tuple(pts_p[0][1]['rotation_euler'])})] + pts_p)

    def length_at(f):
        return aim_len[min(aim_len, key=lambda g: abs(g - f))]
    # blink: half-period shrinks from 12 to 4 frames, on 60 % of each period
    blink, f_, on_ = {}, F_DOT0 + 28, True
    while f_ < F_BEAM:
        per = max(4, round(12 - 8 * (f_ - F_DOT0 - 28) / (F_BEAM - F_DOT0 - 28)))
        n_on = round(per * 0.6)
        for g in range(f_, min(F_BEAM, f_ + per)):
            blink[g] = (g - f_) < n_on
        f_ += per
    # irregular streaming dashes (seeded): lengths 15-120 m, gaps 10-90 m, each born at the focal point and flying
    # toward the hero at 28 m a frame; single dashes flicker and drop out; the global blink speeds up as the gun charges
    rng_d = random.Random(SEED + 5)
    SPEED = 28.0
    t_sp, n_d = F_DOT0, 0
    while t_sp < F_BEAM - 4:
        L_d = rng_d.uniform(15, 120)
        gap_d = rng_d.uniform(10, 90)
        s0, born = 40.0, t_sp
        t_sp += max(1, round((L_d + gap_d) / SPEED))
        states = [(1, False)]
        last_f = born
        for g in range(born, F_BEAM):
            s_g = s0 + SPEED * (g - born)
            alive = s_g + L_d <= length_at(g) and not (g > F_TIGHT and s_g > length_at(g) - 5)
            if not alive:
                break
            states.append((g, blink.get(g, True) and rng_d.random() > 0.12))
            last_f = g
        states.append((last_f + 1, False))
        comp = [states[0]] + [s for prev_s, s in zip(states, states[1:]) if s[1] != prev_s[1]]
        for part, mat_, r in (('glow', g_dash, DOT_R), ('core', m_dash, DOT_CORE_R)):
            dash = fx('target_dash_%s_%d' % (part, n_d), 'beam', mat_, (0, s0, 0), pivot)
            key(dash, steps(comp, (r, L_d, r)))
            bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'   # constant speed
            key(dash, [(born, {'location': (0, s0, 0)}), (last_f + 1, {'location': (0, s0 + SPEED * (last_f + 1 - born), 0)})])
            bpy.context.preferences.edit.keyframe_new_interpolation_type = 'BEZIER'
        n_d += 1

    # the beam: ONE cylinder, 20 m across with a 4 m core, out of the centre of the 34 m aperture, the same
    # width from the muzzle to its far end in every shot; it lengthens from the muzzle and retracts to it
    BL = 3500
    f_hits = (F_BEAM + 1, F_BEAM + 2)
    for name, mat_, r in (('flagship_beam_core', g_beam_core, BEAM_CORE_R), ('flagship_beam', g_beam, BEAM_R)):
        beam = fx(name, 'beam', mat_, tuple(MUZZLE), rot=lrot, top=1.0)
        key(beam, [(1, {'scale': TINY}), (F_BEAM - 1, {'scale': TINY}),
                   (F_BEAM, {'scale': (r, BL, r)}), (F_BEAM + 1, {'scale': (r, BL, r)}),   # K1: full length from its first frame
                   (F_BEAM + 30, {'scale': (r, BL, r)}), (F_BEAM + 35, {'scale': (r, 80, r)}),
                   (F_BEAM + 36, {'scale': TINY}), (LAST, {'scale': TINY})])
    mflash = fx('flagship_muzzle_flash', 'sphere', m_core, tuple(MUZZLE))   # 36 m across: under twice the beam
    grow(mflash, [(1, 0), (F_BEAM - 1, 0), (F_BEAM, 18), (F_BEAM + 3, 10), (F_BEAM + 5, 0)])
    for k, d_ in enumerate((150, 450, 750)):
        bl = point_light('beam_light_%d' % k, (1.0, 0.15, 0.08), tuple(MUZZLE + ldn * d_), None, 40.0)
        light_keys(bl, 'beam_light_%d' % k, ((1, 0), (F_BEAM - 1, 0), (F_BEAM + 1, 4.5e7),
                                              (F_BEAM + 32, 4.5e7), (F_BEAM + 37, 0), (LAST, 0)))

    # escorts of the trap break into large pieces as the beam crosses them
    pieces = [  # (offset in escort space, size, kind, drift): jagged hull slabs, wings, guns, an engine
        ((0, -42, 0), (12, 34, 6), 'slab', (0, -1, 0.15)),
        ((0, -8, 0), (24, 34, 7), 'slab', (0.1, -0.4, 0.5)),
        ((0, 34, 0), (26, 30, 8), 'slab', (-0.1, 0.8, -0.3)),
        ((-28, 12, 0), (40, 13, 2.0), 'slab', (-1, 0.1, 0.4)),     # wings
        ((28, 12, 0), (40, 13, 2.0), 'slab', (1, 0.1, -0.4)),
        ((-36, 22, -2), (2.4, 54, 2.4), 'beam', (-0.9, 0.5, -0.6)),  # gun spines
        ((36, 22, -2), (2.4, 54, 2.4), 'beam', (0.9, 0.5, 0.6)),
        ((0, 56, 0), (9, 24, 9), 'cone', (0, 1, 0.7)),              # engine
    ] + [((rng.uniform(-30, 30), rng.uniform(-45, 50), rng.uniform(-5, 5)),
          (rng.uniform(3, 9), rng.uniform(3, 10), rng.uniform(0.8, 3.0)), 'slab',
          (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) for _ in range(14)]
    for i in (0, 1):
        x0, y0, z0 = escort_sites[i]
        s = 1 if x0 > 0 else -1
        e = escorts[i]
        f_hit = f_hits[i]
        e.animation_data.action.name = 'escort_%d_approach_action' % i
        e.scale = (1, 1, 1)
        e.keyframe_insert('scale', frame=f_hit - 1)
        e.scale = TINY
        e.keyframe_insert('scale', frame=f_hit)
        base = Vector(TRAP_SITES[i])
        m_hot = chunk_mat('debris_escort_torn_%d' % i, DEBRIS_BASE, DEBRIS_RIM, 2.2)   # glowing torn edges
        for f_heat, v_heat in ((f_hit, 2.2), (f_hit + 20, 1.3), (f_hit + 110, 0.0)):  # that cool
            heat = m_hot.node_tree.nodes['heat'].outputs[0]
            heat.default_value = v_heat
            heat.keyframe_insert('default_value', frame=f_heat)
        m_tear = tear_mat('torn_edge_%d' % i)          # R4c: dark inner faces, glowing cracks that cool with the chunks
        for f_heat, v_heat in ((f_hit, 2.2), (f_hit + 20, 1.3), (f_hit + 110, 0.0)):
            heat = m_tear.node_tree.nodes['heat'].outputs[0]
            heat.default_value = v_heat
            heat.keyframe_insert('default_value', frame=f_heat)
        boom('escort_%d_death' % i, f_hit, tuple(base + Vector((0, -10, 0))), 26, 3e7, seed=11 + i, vol=False)
        boom('escort_%d_death2' % i, f_hit + 5, tuple(base + Vector((s * 10, 30, 10))), 18, 2e7,
             seed=21 + i, vol=False)
        for j, (off, size, kind, drift) in enumerate(pieces):
            o = Vector(off)       # by now the escorts have swung round: bow to -Y, no turn about Z
            start = base + o
            d = Vector(drift).normalized()
            end = start + d * rng.uniform(110, 260) + Vector((s * 60, -230, 0))   # drifts across the breakout shot
            chunk = fx('wreck_%d_%d' % (i, j), kind, m_hot if j % 4 == 1 else m_debris, tuple(start),
                       scale=size, shadow=True, seed=i * 31 + j, top=0.6)
            # R4c: a torn piece (box/slab cut by 3-5 planes) instead of the whole slab; own seeded stream, never `rng`
            old_me = chunk.children[0].data
            chunk.children[0].data = torn_mesh('wreck_%d_%d_torn' % (i, j), SEED * 3 + i * 31 + j, kind,
                                               m_hot if j % 4 == 1 else m_debris, m_tear)
            bpy.data.meshes.remove(old_me)
            spin = rng.uniform(0.4, 4.0)                # each piece tumbles at its own speed
            axis = [rng.uniform(-1, 1) * spin for _ in range(3)]
            key(chunk, [(f_hit - 1, {'location': tuple(start), 'scale': TINY,
                                      'rotation_euler': (0, 0, 0)}),
                        (f_hit, {'location': tuple(start), 'scale': size,
                                 'rotation_euler': (0, 0, 0)}),
                        (f_hit + 110, {'location': tuple(end), 'scale': size,
                                       'rotation_euler': tuple(axis)})])
        # R4c: 40-60 small shards and glints per death, from the chunks' start point and time, gone within 62 frames.
        # Own random stream (never `rng`), shared mesh data (a handful of torn meshes), new objects only.
        rs = random.Random(SEED + 600 + i)
        shard_meshes = [torn_mesh('shard_%d_dark_%d' % (i, q), SEED + 700 + i * 9 + q, 'slab', m_debris, m_debris)
                        for q in range(3)] + [torn_mesh('shard_%d_glint_%d' % (i, q), SEED + 800 + i * 9 + q, 'slab',
                                                        m_spark, m_spark) for q in range(2)]
        for k in range(rs.randint(40, 60)):
            glint = rs.random() < 0.4
            me_s = shard_meshes[3 + rs.randrange(2)] if glint else shard_meshes[rs.randrange(3)]
            size_s = rs.uniform(0.4, 1.2) if glint else rs.uniform(0.8, 4.0)
            sp0 = base + Vector((rs.uniform(-14, 14), rs.uniform(-34, 34), rs.uniform(-6, 6)))
            dv = Vector((rs.uniform(-1, 1), rs.uniform(-1, 1), rs.uniform(-1, 1)))
            dv = (dv.normalized() if dv.length > 0.1 else Vector((0, 0, 1))) * rs.uniform(90, 300) \
                + Vector((s * 35, -130, 0))
            sp1 = sp0 + dv
            life_s = rs.randint(34, 62)
            root_s = empty('shard_%d_%d' % (i, k), tuple(sp0))
            o_s = bpy.data.objects.new('shard_%d_%d_mesh' % (i, k), me_s)
            bpy.context.collection.objects.link(o_s)
            o_s.parent = root_s
            o_s.visible_shadow = False
            spin_s = rs.uniform(1.0, 7.0)
            ax_s = tuple(rs.uniform(-1, 1) * spin_s for _ in range(3))
            sz = (size_s, size_s * rs.uniform(0.5, 1.6), size_s * rs.uniform(0.2, 0.6))
            key(root_s, [(f_hit - 1, {'location': tuple(sp0), 'scale': TINY, 'rotation_euler': (0, 0, 0)}),
                         (f_hit, {'location': tuple(sp0), 'scale': sz, 'rotation_euler': (0, 0, 0)}),
                         (f_hit + life_s - 6, {'scale': sz}),
                         (f_hit + life_s, {'location': tuple(sp1), 'scale': TINY, 'rotation_euler': ax_s})])

    # ------------------------------------------------------------ jump aperture and the larger ship
    gate = empty('jump_aperture', APERT, None, GATE_ROT)
    shape('jump_aperture_ring', 'ring', m_ring, gate, minor=0.02)
    shape('jump_aperture_disc', 'disc', m_disc, gate)
    key(gate, [(1, {'scale': TINY}), (fr(25.5), {'scale': TINY}),
               (fr(25.5) + 1, {'scale': TINY}), (fr(25.5) + 5, {'scale': (GATE_R * 0.55,) * 3}),
               (fr(25.5) + 10, {'scale': (GATE_R * 0.9,) * 3}), (fr(25.5) + 16, {'scale': (GATE_R,) * 3}),
               (LAST, {'scale': (GATE_R * 1.04,) * 3})])
    # item A: the gate shot opens on a flash and the ring is full size 24 frames later (the time gap shifts frame 614+
    # to 726+, so these read 726 flash, 750 full ring)
    g_bloom = glow_mat('gate_bloom', (0.5, 0.72, 1.0, 1), 2.0, 4.0)   # R3: a soft bloom, no hard disc edge
    gate_flash = fx('jump_aperture_flash', 'sphere', g_bloom, APERT)
    grow(gate_flash, [(1, 0), (fr(25.5) + 1, 0), (fr(25.5) + 6, 800), (fr(25.5) + 13, 0), (LAST, 0)])
    # the aperture's light sits behind the larger ship, so it rims the ship's edges and spills outward
    ap_light = point_light('aperture_light', (0.35, 0.6, 1.0),
                           tuple(Vector(APERT) - GATE_N * 700.0 + Vector((0, 0, 100))), None, 300.0)
    light_keys(ap_light, 'aperture_light', ((1, 0), (fr(25.5), 0), (fr(26.5), 1.5e8), (fr(29.6), 5e8), (LAST, 5e8)))

    # ------------------------------------------------------------ the background fleet battle
    # Cheap silhouette ships (a few hundred faces each, shared mesh data per design), 2-12 km from the action:
    # 52 dark red-marked enemy ships of 4 designs and 8 pale blue-striped hero-side ships that are losing.
    rng_f = random.Random(SEED + 77)

    def fleet_mesh(name, boxes, mat, wedge=False):
        bm_f = bmesh.new()
        for c, s in boxes:
            bmesh.ops.create_cube(bm_f, size=1.0, matrix=Matrix.Translation(c) @ Matrix.Diagonal((s[0], s[1], s[2], 1.0)))
        if wedge:                                   # arrow design: the bow end narrows to a point
            for v in bm_f.verts:
                if v.co.y < -0.2:
                    v.co.x *= max(0.05, 1.0 + (v.co.y + 0.2) * 2.2)
        bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
        me_f = bpy.data.meshes.new(name)
        bm_f.to_mesh(me_f)
        bm_f.free()
        me_f.materials.append(mat)
        return me_f
    m_fe_hull = make_mat('fleet_enemy_hull', (0.04, 0.03, 0.035, 1), rough=0.5, metal=0.4)
    m_fe_mark = make_mat('fleet_enemy_red', (0.5, 0.02, 0.02, 1), emit=3.0)
    m_ff_hull = make_mat('fleet_friend_hull', (0.55, 0.53, 0.48, 1), rough=0.45)
    m_ff_mark = make_mat('fleet_friend_blue', (0.01, 0.08, 0.7, 1), emit=0.6)
    DESIGNS = {   # name: (hull boxes, marking boxes, wedge); unit length along Y, bow -Y, stern +Y
        'lancer': ([((0, 0, 0), (0.12, 1, 0.12)), ((0, -0.58, 0), (0.05, 0.2, 0.05)), ((-0.14, 0.2, 0), (0.2, 0.25, 0.02)),
                    ((0.14, 0.2, 0), (0.2, 0.25, 0.02)), ((0, 0.1, 0.1), (0.06, 0.2, 0.1))],
                   [((0, -0.2, 0.062), (0.04, 0.3, 0.01))], False),
        'slab': ([((0, 0, 0), (0.3, 1, 0.15)), ((0, -0.2, 0.15), (0.18, 0.4, 0.12)), ((-0.2, 0.35, 0), (0.1, 0.3, 0.1)),
                  ((0.2, 0.35, 0), (0.1, 0.3, 0.1))], [((0, 0.2, 0.08), (0.2, 0.1, 0.01))], False),
        'arrow': ([((0, 0, 0), (0.28, 1, 0.1)), ((0, 0.25, 0.1), (0.08, 0.3, 0.08))],
                  [((0, -0.1, 0.052), (0.06, 0.4, 0.01))], True),
        'twin': ([((-0.1, 0, 0), (0.08, 1, 0.1)), ((0.1, 0, 0), (0.08, 1, 0.1)), ((0, 0.1, 0.03), (0.2, 0.2, 0.04)),
                  ((0, -0.3, 0.07), (0.05, 0.2, 0.06))], [((0, 0.1, 0.055), (0.12, 0.08, 0.01))], False),
        'frigate': ([((0, 0, 0), (0.14, 1, 0.12)), ((0, -0.1, 0.1), (0.08, 0.3, 0.08)), ((0, 0.4, 0.09), (0.05, 0.1, 0.06))],
                    [((0, 0.05, 0.062), (0.15, 0.12, 0.01))], False),
        'corvette': ([((0, 0, 0), (0.2, 1, 0.1)), ((-0.18, 0.3, 0), (0.12, 0.4, 0.03)), ((0.18, 0.3, 0), (0.12, 0.4, 0.03))],
                     [((0, -0.1, 0.052), (0.22, 0.1, 0.01))], False),
    }
    fleet_meshes = {}
    for dn, (hb, mb, wd) in DESIGNS.items():
        enemy = dn not in ('frigate', 'corvette')
        fleet_meshes[dn] = (fleet_mesh('fleet_%s_hull' % dn, hb, m_fe_hull if enemy else m_ff_hull, wd),
                            fleet_mesh('fleet_%s_mark' % dn, mb, m_fe_mark if enemy else m_ff_mark, wd))
    CENTRE = Vector((0, -900, 0))
    SB = (0.0, 4600.0, 1500.0)      # the third people's bridge: a small interior set far off the action
    keep_out = [(Vector(CK), 1500.0), (Vector(BR), 1500.0), (Vector(SB), 1500.0), (Vector(APERT), 5200.0),
                (Vector((0, -900, 0)), 1900.0)]

    def fleet_ship(name, design, length, friendly=False, dead=False, span=(2000, 12000), plume=True, group=None):
        for _ in range(200):
            if group is None:
                d_ = Vector((rng_f.gauss(0, 1), rng_f.gauss(0, 1), rng_f.gauss(0, 0.5))).normalized()
                pos = CENTRE + d_ * rng_f.uniform(*span)
            else:                                     # loose group: a gaussian cloud round the group's anchor
                pos = group + Vector((rng_f.gauss(0, 1), rng_f.gauss(0, 1), rng_f.gauss(0, 0.4))) * span[0]
            if all((pos - c_).length > r_ for c_, r_ in keep_out):
                break
        # R5: a low-detail ship stays under ~30 px long at 960 wide from any camera near the action
        length = min(length, max(60.0, ((pos - CENTRE).length - 1500.0) / 32.0))
        root_f = empty(name, tuple(pos), None, (0, 0, rng_f.uniform(0, math.tau)), (length,) * 3)
        for suffix, me_f in zip(('hull', 'mark'), fleet_meshes[design]):
            o_f = bpy.data.objects.new('%s_%s' % (name, suffix), me_f)
            bpy.context.collection.objects.link(o_f)
            o_f.parent = root_f
            o_f.visible_shadow = False
        drift_v = Vector((rng_f.uniform(-1, 1), rng_f.uniform(-1, 1), rng_f.uniform(-0.3, 0.3))).normalized() * (
            rng_f.uniform(150, 450) if not dead else rng_f.uniform(40, 120))
        key(root_f, [(1, {'location': tuple(pos)}), (LAST, {'location': tuple(pos + drift_v)})])
        if dead:                                      # tumbling slowly
            root_f.rotation_euler = (0, 0, root_f.rotation_euler.z)
            key(root_f, [(1, {'rotation_euler': (0.0, 0.0, root_f.rotation_euler.z)}),
                         (LAST, {'rotation_euler': (rng_f.uniform(-1.2, 1.2), rng_f.uniform(-1.2, 1.2),
                                                    root_f.rotation_euler.z + rng_f.uniform(-1, 1))})])
        elif plume:                                   # an engine plume, red-orange (enemy) or blue-white (friend)
            pl_f = fx(name + '_plume', 'cone', pm_blue if friendly else pm_red, (0, 0.5, 0), root_f,
                      scale=(0.045, 0.3, 0.045), top=0.12)
        return root_f, pos
    enemies, friends = [], []
    for i in range(52):
        dn = ('lancer', 'slab', 'arrow', 'twin')[i % 4]
        enemies.append(fleet_ship('fleet_enemy_%d' % i, dn, rng_f.uniform(300, 1600)))
    for i in range(8):
        dn = ('frigate', 'corvette')[i % 2]
        friends.append(fleet_ship('fleet_friend_%d' % i, dn, rng_f.uniform(400, 1000), friendly=True, dead=(i in (4, 5))))
    # N10 depth tiers, instanced low-polygon ships in loose groups (shared mesh data, two location keys each):
    # near 40 ships at 2-5 km (the five designs, <= 60 faces here), middle 150 at 5-15 km, far 300 slivers at 15-40 km
    m_far_speck = make_mat('fleet_far_speck', (1.0, 0.25, 0.08, 1), emit=2.0)
    far_mesh = (fleet_mesh('fleet_sliver_hull', [((0, 0, 0), (0.1, 1, 0.1))], m_fe_hull),
                fleet_mesh('fleet_sliver_mark', [((0, 0.5, 0), (0.12, 0.08, 0.12))], m_far_speck))
    fleet_meshes['sliver'] = far_mesh
    bg_list = []
    # item D: low-detail ships stay far enough that none is more than ~75 px long at 960 wide from any camera
    tiers = (('near', 40, (6000, 10000), 6, 250, (150, 450), True), ('mid', 150, (8000, 18000), 14, 600, (150, 500), False),
             ('far', 300, (15000, 40000), 20, 1500, (150, 500), False))
    for tn, count, rng_r, n_groups, spread, lens, plume_on in tiers:
        anchors = []
        for _ in range(n_groups):
            a_d = Vector((rng_f.gauss(0, 1), rng_f.gauss(0, 1), rng_f.gauss(0, 0.35))).normalized()
            anchors.append(CENTRE + a_d * rng_f.uniform(*rng_r))
        for i in range(count):
            dn = 'sliver' if tn == 'far' else ('lancer', 'slab', 'arrow', 'twin')[i % 4]
            if tn == 'near' and i % 10 == 9:          # a few losing blue ships among the near tier
                dn = 'frigate'
            r_t, p_t = fleet_ship('fleet_%s_%d' % (tn, i), dn, rng_f.uniform(*lens), friendly=(dn == 'frigate'),
                                  span=(spread, 0), plume=plume_on, group=anchors[i % n_groups])
            if tn != 'far':
                bg_list.append((r_t, p_t, dn == 'frigate'))
    for i in (0, 1):                                  # burning: a fire on the hull and a smoke wisp
        root_b, pos_b = friends[i]
        fb = fx('fleet_friend_%d_fire' % i, 'blob', m_fire_b, (0, 0.1, 0.05), root_b, scale=(0.1, 0.1, 0.1), seed=3 + i)
        pts_fb = [(f, {'scale': (rng_f.uniform(0.07, 0.13),) * 3}) for f in range(1, LAST + 1, 5)]
        key(fb, pts_fb)
    for i in (2, 3):                                  # breaking up: a piece separates and drifts away, tumbling
        root_b, pos_b = friends[i]
        frag = fx('fleet_friend_%d_piece' % i, 'slab', m_ff_hull, (0, 0.2, 0), root_b, scale=(0.12, 0.4, 0.07), seed=9 + i)
        key(frag, [(1, {'location': (0, 0.2, 0), 'rotation_euler': (0, 0, 0)}),
                   (LAST, {'location': (0.8, 1.2, 0.3), 'rotation_euler': (1.7, 0.9, 2.4)})])
    # sparse tracer fire and thin beams between distant ships, flashes and small fireballs somewhere in the depth
    g_far_red = glow_mat('fleet_tracer_red', (1.0, 0.1, 0.03, 1), 6.0, 1.5)
    g_far_blue = glow_mat('fleet_tracer_blue', (0.2, 0.5, 1.0, 1), 6.0, 1.5)
    for k in range(14):
        a_pos = enemies[rng_f.randrange(len(enemies))][1]
        b_pos = friends[rng_f.randrange(len(friends))][1]
        src, dst = (a_pos, b_pos) if k % 5 else (b_pos, a_pos)   # now and then a friend fires back
        mat_t = g_far_red if src is a_pos else g_far_blue
        dv = dst - src
        rot_t = tuple(dv.normalized().to_track_quat('Y', 'Z').to_euler())
        f0 = rng_f.randrange(5, LAST - 40)
        if k < 6:                                      # a thin beam that lights for four frames
            bm_t = fx('fleet_beam_%d' % k, 'beam', mat_t, tuple(src), None, rot=rot_t)
            key(bm_t, [(1, {'scale': TINY}), (f0 - 1, {'scale': TINY}), (f0, {'scale': (4, dv.length, 4)}),
                       (f0 + 4, {'scale': (4, dv.length, 4)}), (f0 + 5, {'scale': TINY}), (LAST, {'scale': TINY})])
        else:                                          # a bolt that crosses the gap in 24 frames
            bt = fx('fleet_bolt_%d' % k, 'beam', mat_t, tuple(src), None, rot=rot_t)
            key(bt, [(1, {'scale': TINY}), (f0 - 1, {'scale': TINY}),
                     (f0, {'scale': (3, 260, 3), 'location': tuple(src)}),
                     (f0 + 24, {'scale': (3, 260, 3), 'location': tuple(dst)}),
                     (f0 + 25, {'scale': TINY, 'location': tuple(dst)}), (LAST, {'scale': TINY})])
    for k in range(22):
        tgt = (enemies + friends)[rng_f.randrange(len(enemies) + len(friends))][1]
        f0 = rng_f.randrange(5, LAST - 30)
        rr = rng_f.uniform(60, 150)
        ball = fx('fleet_fireball_%d' % k, 'blob', m_fire_a, tuple(tgt), seed=40 + k)
        grow(ball, [(1, 0), (f0 - 1, 0), (f0, rr * 0.4), (f0 + 10, rr), (f0 + 26, 0)])
        flash_f = fx('fleet_flash_%d' % k, 'sphere', m_core_o, tuple(tgt))
        grow(flash_f, [(1, 0), (f0 - 1, 0), (f0, rr * 0.5), (f0 + 3, 0)])
    for k in range(5):                                 # a few slow-tumbling wrecks
        wp = CENTRE + Vector((rng_f.gauss(0, 1), rng_f.gauss(0, 1), rng_f.gauss(0, 0.4))).normalized() * rng_f.uniform(2600, 9000)
        wreck = fx('fleet_wreck_%d' % k, 'slab', m_debris, tuple(wp), None,
                   scale=(rng_f.uniform(40, 120), rng_f.uniform(80, 220), rng_f.uniform(15, 40)), seed=60 + k)
        key(wreck, [(1, {'rotation_euler': (0, 0, 0), 'location': tuple(wp)}),
                    (LAST, {'rotation_euler': (rng_f.uniform(-2, 2), rng_f.uniform(-2, 2), rng_f.uniform(-2, 2)),
                            'location': tuple(wp + Vector((60, 40, 20)))})])

    # N10 timed activity: a seeded schedule of 4 events in every second of the film (a fireball and flash, a tracer bolt
    # between neighbouring ships, a thin beam), all among the near and middle tiers 2-15 km out, so every wide shot has
    # something alive in the depth each second; six near ships burn throughout. Dim (small, far) next to the foreground.
    rng_s = random.Random(SEED + 311)
    burners = [b for b in bg_list if not b[2]][:6]
    for k, (r_b, p_b, _fr) in enumerate(burners):
        fb2 = fx('bg_burning_%d' % k, 'blob', m_fire_a, (0, 0.1, 0.05), r_b, scale=(0.08, 0.08, 0.08), seed=120 + k)
        key(fb2, [(f, {'scale': (rng_s.uniform(0.05, 0.1),) * 3}) for f in range(1, 889, 6)])
    n_ev = 0
    for sec in range(0, 888 // 24 + 1):
        for slot in range(4):
            f0 = sec * 24 + 1 + slot * 6 + rng_s.randrange(0, 5)
            if f0 > 888 - 30:
                continue
            a_s = bg_list[rng_s.randrange(len(bg_list))]
            kind = (slot + sec) % 4
            n_ev += 1
            near_b = [b for b in bg_list if b is not a_s and 300 < (b[1] - a_s[1]).length < 3000]
            if kind in (0, 3) or not near_b:             # a flash and a small fireball on a hull
                rr = rng_s.uniform(50, 130)
                ball = fx('bg_fireball_%d' % n_ev, 'blob', m_fire_a, tuple(a_s[1]), seed=200 + n_ev)
                grow(ball, [(1, 0), (f0 - 1, 0), (f0, rr * 0.4), (f0 + 9, rr), (f0 + 22, 0)])
                fl = fx('bg_flash_%d' % n_ev, 'sphere', m_core_o, tuple(a_s[1]))
                grow(fl, [(1, 0), (f0 - 1, 0), (f0, rr * 0.45), (f0 + 3, 0)])
            else:
                b_s = near_b[rng_s.randrange(len(near_b))]
                src, dst = a_s[1], b_s[1]
                dv = dst - src
                rot_t = tuple(dv.normalized().to_track_quat('Y', 'Z').to_euler())
                mat_t = g_far_blue if a_s[2] else g_far_red
                if kind == 1:                              # a thin beam that lights for five frames
                    bmx = fx('bg_beam_%d' % n_ev, 'beam', mat_t, tuple(src), None, rot=rot_t)
                    key(bmx, [(1, {'scale': TINY}), (f0 - 1, {'scale': TINY}), (f0, {'scale': (3, dv.length, 3)}),
                              (f0 + 5, {'scale': (3, dv.length, 3)}), (f0 + 6, {'scale': TINY}), (888, {'scale': TINY})])
                else:                                      # a tracer bolt that crosses the gap in 18 frames
                    btx = fx('bg_tracer_%d' % n_ev, 'beam', mat_t, tuple(src), None, rot=rot_t)
                    key(btx, [(1, {'scale': TINY}), (f0 - 1, {'scale': TINY}),
                              (f0, {'scale': (3, 200, 3), 'location': tuple(src)}),
                              (f0 + 18, {'scale': (3, 200, 3), 'location': tuple(dst)}),
                              (f0 + 19, {'scale': TINY, 'location': tuple(dst)}), (888, {'scale': TINY})])

    # ------------------------------------------------------------ cameras
    def camera(name, lens, loc, target, parent=None):
        cam_data = bpy.data.cameras.new(name)
        cam_data.lens, cam_data.clip_start, cam_data.clip_end = lens, 0.3, 200000
        cam = bpy.data.objects.new(name, cam_data)
        bpy.context.collection.objects.link(cam)
        cam.parent = parent
        cam.location = loc
        con = cam.constraints.new('TRACK_TO')
        con.target = target
        con.track_axis, con.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'
        return cam

    def drift(cam, base, t0, t1, amp=1.5, step=36):
        """Slow hand-held style drift: keys every `step` frames around the base location."""
        pts = []
        for f in range(fr(t0), fr(t1) + 1, step):
            ph = f * 0.07
            pts.append((f, {'location': (base[0] + amp * math.sin(ph), base[1] + amp * math.cos(ph * 0.8),
                                         base[2] + amp * 0.6 * math.sin(ph * 1.3))}))
        key(cam, pts)

    def hero_world(local, t):
        """World position of a point fixed to the hero (yaw only; the roll is small where this is used)."""
        x, y, z, yaw, _ = hero_at(t)
        return Vector((x, y, z)) + Matrix.Rotation(yaw, 3, 'Z') @ Vector(local)

    # the pull-back orbits from the starboard quarter round to the port side, so the hull's
    # perspective keeps changing while the hero stays big and centred
    look_a = empty('look_a', (0, -25, 12))
    cam_a = camera('cam_a_pullback', 28, (26, -25, 24), look_a)
    pts_a, pts_la = [], []
    for f in list(range(1, CUT_CK1, 6)) + [CUT_CK1 - 1]:    # close-up, then a half orbit while pulling back
        t = ft(f)
        u = smooth(t / ft(CUT_CK1))
        phi, rad, height = 2.33 - 3.5 * u, 36 + 170 * u, 24 + 36 * u
        pts_a.append((f, {'location': tuple(Vector(hero_at(t)[:3])
                                            + Vector((rad * math.sin(phi), rad * math.cos(phi), height)))}))
        pts_la.append((f, {'location': tuple(hero_world((0, -25 + 20 * u, 12), t))}))
    key(cam_a, pts_a)
    key(look_a, pts_la)

    # ============================================================ people sets (far from the battle)
    mk = make_mat
    ASSET_SCALE = {'pilot': (1.0, 1.0, 1.0), 'lackey': (1.0, 1.0, 1.0), 'villain': (1.2, 1.15, 1.111),
                   'stranger': (1.0, 1.0, 1.222)}

    def part(name, kind, mat, parent, loc=(0, 0, 0), size=(1, 1, 1), rot=(0, 0, 0), **kw):
        return fx(name, kind, mat, loc, parent, rot, size, shadow=True, **kw)

    def joint(name, parent, loc=(0, 0, 0), rot=(0, 0, 0)):
        return empty(name, loc, parent, rot)

    def strut(name, mat, parent, a, b, thick):
        d = Vector(b) - Vector(a)
        up = 'Z' if abs(d.normalized().z) < 0.98 else 'X'
        return part(name, 'box', mat, parent, tuple((Vector(a) + Vector(b)) / 2), (thick, d.length, thick),
                    tuple(d.normalized().to_track_quat('Y', up).to_euler()))

    def show(obj, states, size=(1, 1, 1)):
        key(obj, steps(states, size))

    def aim_q(v):
        """Rotation taking a limb hanging along -Z onto direction v, local Y kept toward world Y. H1: the reference
        axis blends smoothly to X as v nears +-Y (a hard switch at |v.y| = 0.9 twisted the arm by 90 degrees in one frame)."""
        # shortest arc from the hanging pose: continuous everywhere except an arm straight up
        return Vector((0, 0, -1)).rotation_difference(v.normalized())

    def arm_rots(S, H, hint, prev, l1, l2, roll=0.0):
        """Two-bone reach for a limb hanging along -Z: joint rotations (upper, forearm-relative) putting the
        wrist at H (both in the parent's space)."""
        S, H = Vector(S), Vector(H)
        d = H - S
        dist = max(0.05, min(d.length, l1 + l2 - 0.004))
        dn = d.normalized()
        a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
        h = math.sqrt(max(l1 * l1 - a * a, 0.0))
        hint = Vector(hint)
        perp = hint - dn * hint.dot(dn)
        perp = perp.normalized() if perp.length > 1e-6 else Vector((0, 0, -1))
        E = S + dn * a + perp * h
        Hc = S + dn * dist
        q1, q2 = aim_q(E - S), aim_q(Hc - E)
        e1 = q1.to_euler('XZY', prev[0]) if prev else q1.to_euler('XZY')
        rel = q1.inverted() @ q2
        if roll:     # J8: roll the forearm (and the hand and fingers under it) about its own length
            rel = rel @ Quaternion((0.0, 0.0, 1.0), roll)
        e2 = rel.to_euler('XZY', prev[1]) if prev else rel.to_euler('XZY')
        return e1, e2

    ARM_LOG = []      # (figure+side, frame, hand target, upper-arm euler, forearm euler) for the smoothness check

    def pose_track(fig, keys, f0, f1, hint, sit=False, hand_fn=None):
        """H1: pose `fig` on EVERY frame f0..f1 by easing between the key poses `keys` = [(frame, {pel, tor, head, hl, hr,
        cl, cr})]; each segment eases in and out (equal neighbouring keys are a hold) and the arm is solved per frame with
        one constant elbow hint, so the elbow never pops between two solutions. hand_fn(f, side) may override a hand."""
        def lerp3(a, b, u):
            return tuple(a[k] + (b[k] - a[k]) * u for k in range(len(a)))
        for f in range(f0, f1 + 1):
            for (fa, pa), (fb, pb) in zip(keys, keys[1:]):
                if fa <= f <= fb:
                    break
            else:
                pa = pb = keys[-1][1]
                fa, fb = keys[-1][0], keys[-1][0] + 1
            u = smooth((f - fa) / float(fb - fa)) if fb > fa else 1.0
            g = lambda n: lerp3(pa[n], pb[n], u)
            hl, hr = g('hl'), g('hr')
            if hand_fn:
                hl, hr = hand_fn(f, 'l', hl), hand_fn(f, 'r', hr)
            fig.pose(f, pel=g('pel'), tor=g('tor'), head=g('head'), hand_l=hl, hand_r=hr,
                     curl_l=pa['cl'] + (pb['cl'] - pa['cl']) * u, curl_r=pa['cr'] + (pb['cr'] - pa['cr']) * u,
                     sit=sit, hint=hint, roll_r=pa.get('rr', 0.0) + (pb.get('rr', 0.0) - pa.get('rr', 0.0)) * u)

    class Fig:
        """A placed character asset: finds its joint empties and poses them with object keys.
        All positions are in the figure's own space (origin at the soles, facing -Y)."""

        def __init__(self, asset, tag, loc, yaw=0.0):
            name = asset.replace('last_vector_', '')
            self.pre = name + '_'
            self.sx, self.sy, self.sz = ASSET_SCALE[name]
            self.root = load_asset(asset).place(tag, loc, (0, 0, yaw), (1, 1, 1))
            self.j = {}
            for o in self.root.children_recursive:
                if o.type == 'EMPTY':
                    n = o.name[:-4] if o.name[-4:-3] == '.' else o.name
                    self.j[n[n.rfind(self.pre) + len(self.pre):]] = o
            self.prev = {'l': None, 'r': None}
            assert 'pelvis' in self.j and 'arm_l_up' in self.j, sorted(self.j)
            for s_ in 'lr':   # H1: twist (Z) as the middle axis keeps gimbal lock away from every arm direction
                self.j['arm_%s_up' % s_].rotation_mode = 'XZY'
                self.j['arm_%s_fore' % s_].rotation_mode = 'XZY'

        def pose(self, f, pel=(0, 0, 0), pel_rot=(0, 0, 0), tor=(0, 0, 0), head=(0, 0, 0), hand_l=None, hand_r=None,
                 curl_l=0.0, curl_r=0.0, sit=False, hint=(0.6, 0.5, -0.5), roll_r=0.0):
            j, sz, sx_ = self.j, self.sz, self.sx
            ppos = Vector((0, 0, 0.93 * sz)) + Vector(pel)
            key(j['pelvis'], [(f, {'location': tuple(ppos), 'rotation_euler': pel_rot})])
            key(j['torso'], [(f, {'rotation_euler': tor})])
            key(j['head'], [(f, {'rotation_euler': head})])
            Rp = Euler(pel_rot, 'XYZ').to_matrix()
            Rt = Rp @ Euler(tor, 'XYZ').to_matrix()
            t0 = ppos + Rp @ Vector((0, 0, 0.12 * sz))
            for side, sgn, hand in (('l', 1, hand_l), ('r', -1, hand_r)):
                up, fore = j['arm_%s_up' % side], j['arm_%s_fore' % side]
                if hand is None:
                    e1 = e2 = (0.0, sgn * 0.05, 0.0)
                else:
                    S = Vector((sgn * 0.185 * sx_, 0, 0.40 * sz))
                    H = Rt.inverted() @ (Vector(hand) - t0)
                    e1, e2 = arm_rots(S, H, (sgn * hint[0], hint[1], hint[2]), self.prev[side], 0.28 * sz, 0.26 * sz,
                                     roll_r if side == 'r' else 0.0)
                    self.prev[side] = (e1, e2)
                    ARM_LOG.append((self.pre + side, f, Vector(hand), Vector(e1), Vector(e2)))
                key(up, [(f, {'rotation_euler': tuple(e1)})])
                key(fore, [(f, {'rotation_euler': tuple(e2)})])
                curl = curl_l if side == 'l' else curl_r
                key(j['fingers_%s' % side], [(f, {'rotation_euler': (0, sgn * 1.5 * curl, 0)})])
            for side, sgn in (('l', 1), ('r', -1)):
                th, sh = j['thigh_%s' % side], j['shin_%s' % side]
                key(th, [(f, {'rotation_euler': (-1.55 if sit else 0.0, 0, sgn * (0.06 if sit else 0.0))})])
                key(sh, [(f, {'rotation_euler': (1.55 if sit else 0.0, 0, 0)})])

    # ---- materials for the sets
    m_ck_wall = mk('cockpit_wall', (0.16, 0.18, 0.22, 1), rough=0.5, metal=0.3)
    m_ck_dark = mk('cockpit_dark', (0.05, 0.055, 0.065, 1), rough=0.5, metal=0.4)
    m_ck_seat = mk('cockpit_seat', (0.06, 0.1, 0.28, 1), rough=0.8)
    m_strap = mk('cockpit_strap', (0.03, 0.03, 0.035, 1), rough=0.8)
    m_ck_blue = mk('cockpit_blue_trim', (0.05, 0.25, 1.0, 1), emit=3.0)
    m_screen = mk('cockpit_screen', (0.05, 0.2, 0.35, 1), emit=2.5)
    m_blue_mark = mk('tac_blue_mark', (0.1, 0.5, 1.0, 1), emit=14)
    m_red_mark = mk('tac_red_mark', (1.0, 0.06, 0.03, 1), emit=12)
    m_lamp_g = mk('cockpit_lamp_green', (0.2, 1.0, 0.4, 1), emit=7)
    m_lamp_a = mk('cockpit_lamp_amber', (1.0, 0.6, 0.1, 1), emit=7)
    m_lamp_r = mk('cockpit_lamp_warning', (1.0, 0.05, 0.03, 1), emit=14)
    m_stickm = mk('cockpit_stick', (0.03, 0.03, 0.035, 1), rough=0.5, metal=0.5)
    m_br_floor = mk('bridge_floor', (0.05, 0.05, 0.06, 1), rough=0.35, metal=0.6)
    m_br_wall = mk('bridge_wall', (0.07, 0.07, 0.085, 1), rough=0.5, metal=0.4)
    m_br_red = mk('bridge_red_light', (1.0, 0.04, 0.02, 1), emit=14)
    m_br_cons = mk('bridge_console', (0.05, 0.05, 0.06, 1), rough=0.4, metal=0.5)
    m_br_screen = mk('bridge_screen', (1.0, 0.25, 0.05, 1), emit=5)
    m_holo = mk('holo_disc', (0.03, 0.2, 0.6, 1), emit=1.0)
    m_holo_line = mk('holo_line', (0.2, 0.55, 1.0, 1), emit=6)
    m_fleet = mk('backdrop_fleet_light', (1.0, 0.18, 0.05, 1), emit=30)
    m_enemy_hull = mk('backdrop_enemy_hull', (0.03, 0.03, 0.036, 1), rough=0.5, metal=0.3)
    m_enemy_red = mk('backdrop_enemy_red', (0.25, 0.015, 0.015, 1), rough=0.5, metal=0.3)

    # ---- R5 surface detail for the two sets (new nodes, new objects; nothing keyed changes). The sets never move, so
    # their panel patterns use the position relative to the set's origin (coarse features only: the sets sit km out).
    def principled_of(m_):
        return next(n_ for n_ in m_.node_tree.nodes if n_.type == 'BSDF_PRINCIPLED')

    def grit(m_, origin, scale=0.9, seam=0.012, brick=(1.6, 0.6), shade=0.8, rough_amp=0.3, fine=0.0):
        """Panel seams, plate-to-plate shade steps, varied roughness and a bump from the seams and a fine noise."""
        N_, L_ = m_.node_tree.nodes, m_.node_tree.links
        b_ = principled_of(m_)
        base_ = tuple(b_.inputs['Base Color'].default_value)
        rough_ = b_.inputs['Roughness'].default_value
        geo = N_.new('ShaderNodeNewGeometry')
        sub = N_.new('ShaderNodeVectorMath')
        sub.operation = 'SUBTRACT'
        sub.inputs[1].default_value = tuple(origin)
        L_.new(geo.outputs['Position'], sub.inputs[0])
        br_ = N_.new('ShaderNodeTexBrick')
        br_.inputs['Scale'].default_value = scale
        br_.inputs['Mortar Size'].default_value = seam
        br_.inputs['Mortar Smooth'].default_value = 0.3
        br_.inputs['Brick Width'].default_value, br_.inputs['Row Height'].default_value = brick
        br_.inputs['Color1'].default_value = (1, 1, 1, 1)
        br_.inputs['Color2'].default_value = (shade, shade, shade, 1)
        br_.inputs['Mortar'].default_value = (0.12, 0.12, 0.12, 1)
        L_.new(sub.outputs[0], br_.inputs['Vector'])
        mixc = N_.new('ShaderNodeMix')
        mixc.data_type, mixc.blend_type = 'RGBA', 'MULTIPLY'
        mixc.inputs[0].default_value = 1.0
        mixc.inputs[6].default_value = base_
        L_.new(br_.outputs['Color'], mixc.inputs[7])
        L_.new(mixc.outputs[2], b_.inputs['Base Color'])
        nz = N_.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = 2.5, 5.0
        L_.new(sub.outputs[0], nz.inputs['Vector'])
        rr_ = N_.new('ShaderNodeMath')
        rr_.operation = 'MULTIPLY_ADD'
        rr_.inputs[1].default_value, rr_.inputs[2].default_value = rough_amp, max(0.05, rough_ - rough_amp * 0.5)
        L_.new(nz.outputs['Fac'], rr_.inputs[0])
        L_.new(rr_.outputs[0], b_.inputs['Roughness'])
        bp = N_.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.6, 0.02
        L_.new(br_.outputs['Fac'], bp.inputs['Height'])
        L_.new(bp.outputs['Normal'], b_.inputs['Normal'])

    def screen_mat(name, rgb, strength, plane):
        """A screen with drawn content from nodes: scan lines, rows of lit bars, contact dots."""
        m_ = bpy.data.materials.new(name)
        m_.use_nodes = True
        N_, L_ = m_.node_tree.nodes, m_.node_tree.links
        for n_ in list(N_):
            N_.remove(n_)
        out_ = N_.new('ShaderNodeOutputMaterial')
        em_ = N_.new('ShaderNodeEmission')
        em_.inputs['Strength'].default_value = strength
        tc_ = N_.new('ShaderNodeTexCoord')
        sp_ = N_.new('ShaderNodeSeparateXYZ')
        cb_ = N_.new('ShaderNodeCombineXYZ')
        L_.new(tc_.outputs['Generated'], sp_.inputs[0])
        ax_ = {'x': 'X', 'y': 'Y', 'z': 'Z'}
        L_.new(sp_.outputs[ax_[plane[0]]], cb_.inputs['X'])
        L_.new(sp_.outputs[ax_[plane[1]]], cb_.inputs['Y'])

        def ramp_(src, lo, hi):
            r_ = N_.new('ShaderNodeValToRGB')
            r_.color_ramp.elements[0].position, r_.color_ramp.elements[1].position = lo, hi
            L_.new(src, r_.inputs['Fac'])
            return r_.outputs['Color']
        wave = N_.new('ShaderNodeTexWave')
        wave.bands_direction = 'Y'
        wave.inputs['Scale'].default_value = 16.0
        L_.new(cb_.outputs[0], wave.inputs['Vector'])
        lines = ramp_(wave.outputs['Fac'], 0.55, 0.62)
        # a clean bar chart: 8 columns, each lit up to its own height, with a gap between columns
        xy_ = N_.new('ShaderNodeSeparateXYZ')
        L_.new(cb_.outputs[0], xy_.inputs[0])

        def mth_(op, a_=None, b_=None, av=None, bv=None):
            n_ = N_.new('ShaderNodeMath')
            n_.operation = op
            for i_, (s_, v_) in enumerate(((a_, av), (b_, bv))):
                if s_ is not None:
                    L_.new(s_, n_.inputs[i_])
                elif v_ is not None:
                    n_.inputs[i_].default_value = v_
            return n_.outputs[0]
        xs_ = mth_('MULTIPLY', xy_.outputs['X'], None, None, 8.0)
        cell_ = mth_('FLOOR', xs_)
        hh_ = mth_('MULTIPLY_ADD', mth_('ABSOLUTE', mth_('SINE', mth_('MULTIPLY', cell_, None, None, 7.3))), None, None, 0.6)
        hh2_ = mth_('ADD', hh_, None, None, 0.15)
        below_ = mth_('LESS_THAN', xy_.outputs['Y'], hh2_)
        gap_ = mth_('LESS_THAN', mth_('FRACT', xs_), None, None, 0.78)
        bars = N_.new('ShaderNodeMath')
        bars.operation = 'MULTIPLY'
        L_.new(below_, bars.inputs[0])
        L_.new(gap_, bars.inputs[1])
        vo = N_.new('ShaderNodeTexVoronoi')
        vo.inputs['Scale'].default_value = 8.0
        L_.new(cb_.outputs[0], vo.inputs['Vector'])
        dots = N_.new('ShaderNodeMath')
        dots.operation = 'MULTIPLY'
        inv = N_.new('ShaderNodeMath')
        inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 1.0
        inv.use_clamp = True
        mul = N_.new('ShaderNodeMath')
        mul.operation = 'MULTIPLY'
        mul.inputs[1].default_value = 9.0
        L_.new(vo.outputs['Distance'], mul.inputs[0])
        L_.new(mul.outputs[0], inv.inputs[1])
        g2 = N_.new('ShaderNodeTexNoise')
        g2.inputs['Scale'].default_value = 12.0
        L_.new(cb_.outputs[0], g2.inputs['Vector'])
        L_.new(inv.outputs[0], dots.inputs[0])
        dots.inputs[1].default_value = 0.0   # no speckle: bars and scan lines only
        lm = N_.new('ShaderNodeMath')
        lm.operation = 'MULTIPLY'
        lm.inputs[1].default_value = 0.35
        L_.new(lines, lm.inputs[0])
        mx1 = N_.new('ShaderNodeMath')
        mx1.operation = 'MAXIMUM'
        L_.new(lm.outputs[0], mx1.inputs[0])
        L_.new(bars.outputs[0], mx1.inputs[1])
        mx2 = N_.new('ShaderNodeMath')
        mx2.operation = 'MAXIMUM'
        L_.new(mx1.outputs[0], mx2.inputs[0])
        L_.new(dots.outputs[0], mx2.inputs[1])
        lvl = N_.new('ShaderNodeMath')
        lvl.operation = 'MULTIPLY_ADD'
        lvl.inputs[1].default_value, lvl.inputs[2].default_value = 1.0, 0.12
        L_.new(mx2.outputs[0], lvl.inputs[0])
        col_ = N_.new('ShaderNodeMix')
        col_.data_type, col_.blend_type = 'RGBA', 'MULTIPLY'
        col_.inputs[0].default_value = 1.0
        col_.inputs[6].default_value = rgb
        L_.new(lvl.outputs[0], col_.inputs[7])
        L_.new(col_.outputs[2], em_.inputs['Color'])
        L_.new(em_.outputs[0], out_.inputs['Surface'])
        return m_

    def kit(name, parent, boxes, mat_):
        """One mesh object of many small boxes (switch banks, ribs, bolts); `boxes` = [(centre, size)] in the parent's space."""
        bm_ = bmesh.new()
        for c_, s_ in boxes:
            r_ = bmesh.ops.create_cube(bm_, size=1.0, matrix=Matrix.Translation(c_) @ Matrix.Diagonal((s_[0], s_[1], s_[2], 1.0)))
            es_ = list({e_ for v_ in r_['verts'] for e_ in v_.link_edges})
            bmesh.ops.bevel(bm_, geom=es_, offset=0.3 * min(s_), segments=2, affect='EDGES')   # soft, rounded edges
        bmesh.ops.recalc_face_normals(bm_, faces=bm_.faces)
        me_ = bpy.data.meshes.new(name)
        bm_.to_mesh(me_)
        bm_.free()
        for p_ in me_.polygons:
            p_.use_smooth = True
        me_.materials.append(mat_)
        o_ = bpy.data.objects.new(name, me_)
        bpy.context.collection.objects.link(o_)
        o_.parent = parent
        return o_
    grit(m_br_wall, BR, scale=0.8, brick=(1.8, 0.7), shade=0.78)
    grit(m_br_cons, BR, scale=1.6, seam=0.02, brick=(1.0, 0.5), shade=0.82)
    grit(m_br_floor, BR, scale=5.0, seam=0.3, brick=(1.0, 0.35), shade=0.9, rough_amp=0.15)   # slots: floor grating
    grit(m_ck_wall, CK, scale=2.0, seam=0.02, brick=(1.2, 0.6), shade=0.8)
    grit(m_ck_dark, CK, scale=3.0, seam=0.02, brick=(1.0, 0.5), shade=0.85)
    m_seat_nz = principled_of(m_ck_seat)    # padded leather: pebbled grain bump
    _v = m_ck_seat.node_tree.nodes.new('ShaderNodeTexVoronoi')
    _v.inputs['Scale'].default_value = 60.0
    _tc = m_ck_seat.node_tree.nodes.new('ShaderNodeTexCoord')
    m_ck_seat.node_tree.links.new(_tc.outputs['Generated'], _v.inputs['Vector'])
    _b = m_ck_seat.node_tree.nodes.new('ShaderNodeBump')
    _b.inputs['Strength'].default_value, _b.inputs['Distance'].default_value = 0.5, 0.004
    m_ck_seat.node_tree.links.new(_v.outputs['Distance'], _b.inputs['Height'])
    m_ck_seat.node_tree.links.new(_b.outputs['Normal'], m_seat_nz.inputs['Normal'])
    m_screen_xy = screen_mat('cockpit_screen_xy', (0.15, 0.55, 1.0, 1), 3.2, 'xy')
    m_screen_xz = screen_mat('cockpit_screen_xz', (0.15, 0.55, 1.0, 1), 3.2, 'xz')
    m_br_screen_yz = screen_mat('bridge_screen_yz', (1.0, 0.22, 0.05, 1), 6.0, 'yz')
    m_rubber = mk('cockpit_rubber', (0.012, 0.012, 0.014, 1), rough=0.9)
    m_conduit = mk('bridge_conduit', (0.09, 0.07, 0.06, 1), rough=0.35, metal=0.85)
    m_switch = mk('cockpit_switch', (0.02, 0.02, 0.024, 1), rough=0.35, metal=0.6)
    m_key_b = mk('cockpit_key_blue', (0.2, 0.6, 1.0, 1), emit=6.0)

    # ======== cockpit: a tight canopy cell round the pilot; +y is aft, the canopy looks toward -y
    ck = joint('cockpit_set', None, CK)
    part('ck_floor', 'rbox', m_ck_dark, ck, (0, -0.3, -0.04), (1.9, 3.0, 0.08), bev=0.02)
    part('ck_seat_cushion', 'rbox', m_ck_seat, ck, (0, 0.04, 0.2), (0.58, 0.6, 0.4), bev=0.17)
    part('ck_seat_back', 'rbox', m_ck_seat, ck, (0, 0.42, 0.82), (0.62, 0.2, 0.98), (-0.1, 0, 0), bev=0.1)
    part('ck_headrest', 'rbox', m_ck_seat, ck, (0, 0.44, 1.42), (0.34, 0.14, 0.26), (-0.1, 0, 0), bev=0.07)
    for sx in (-1, 1):
        part('ck_seat_wing_%d' % sx, 'rbox', m_ck_seat, ck, (sx * 0.34, 0.32, 0.72), (0.1, 0.3, 0.34), bev=0.045)
        strut('ck_strap_low_%d' % sx, m_strap, ck, (sx * 0.2, 0.3, 0.55), (sx * 0.06, -0.14, 0.7), 0.04)
        # side consoles close on both sides of the seat, with lit screens and lamps
        part('ck_side_console_%d' % sx, 'rbox', m_ck_dark, ck, (sx * 0.6, -0.2, 0.36), (0.34, 1.3, 0.72), bev=0.04)
        part('ck_side_screen_%d' % sx, 'rbox', m_screen_xy, ck, (sx * 0.6, -0.42, 0.735), (0.26, 0.5, 0.014), bev=0.2)
        part('ck_side_trim_%d' % sx, 'rbox', m_ck_blue, ck, (sx * 0.43, -0.2, 0.62), (0.012, 1.2, 0.02), bev=0.3)
    for j_ in range(5):
        part('ck_lamp_%d' % j_, 'rbox', m_lamp_g if j_ % 2 else m_lamp_a, ck,
             (0.5 + 0.0, 0.1 - 0.12 * j_, 0.745), (0.04, 0.05, 0.02), bev=0.2)
        part('ck_lamp_l_%d' % j_, 'rbox', m_lamp_a if j_ % 2 else m_lamp_g, ck,
             (-0.5, 0.1 - 0.12 * j_, 0.745), (0.04, 0.05, 0.02), bev=0.2)
    part('ck_console', 'rbox', m_ck_dark, ck, (0, -1.02, 0.5), (1.5, 0.8, 1.0), bev=0.05)
    part('ck_console_top', 'rbox', m_ck_wall, ck, (0, -0.74, 1.0), (1.46, 0.3, 0.05), (0.3, 0, 0), bev=0.2)
    part('ck_console_stripe', 'rbox', m_ck_blue, ck, (0, -0.58, 0.9), (1.4, 0.02, 0.03), bev=0.1)
    # canopy frame: arched ribs, a header and side spars; the glass is open to the stars and the fleet
    def arch(y, thick):
        pts = [(0.95 * math.cos(a), y, 0.62 + 1.35 * math.sin(a)) for a in [k * math.pi / 10 for k in range(11)]]
        for k_, (a, b) in enumerate(zip(pts, pts[1:])):
            strut('ck_rib_%.1f_%d' % (-y, k_), m_ck_wall, ck, a, b, thick)
    arch(-1.75, 0.1)
    arch(-1.0, 0.07)
    arch(-0.2, 0.07)
    arch(0.55, 0.08)
    for x_, z_ in ((0.67, 1.57), (-0.67, 1.57), (0.93, 0.95), (-0.93, 0.95)):
        strut('ck_spar_%.2f_%.2f' % (x_, z_), m_ck_wall, ck, (x_, -1.75, z_), (x_, 0.55, z_), 0.06)
    part('ck_front_sill', 'rbox', m_ck_dark, ck, (0, -1.72, 0.65), (1.9, 0.12, 0.1), bev=0.03)
    part('ck_front_trim', 'rbox', m_ck_blue, ck, (0, -1.665, 0.68), (1.7, 0.014, 0.025), bev=0.3)
    # R5d: the seat with padded, piped panels; switch banks and lit keys; two more screens; a rubber seal and bolts
    seat_y = lambda z_: 0.315 + 0.1 * (z_ - 0.82)
    kit('ck_seat_pads', ck, [((0, seat_y(z_), z_), (0.46, 0.05, 0.13)) for z_ in (0.45, 0.62, 0.79, 0.96, 1.13)]
        + [((sx_ * 0.14, 0.04, 0.41), (0.26, 0.5, 0.03)) for sx_ in (-1, 1)]
        + [((0, 0.44 - 0.05, 1.42), (0.28, 0.04, 0.2))], m_ck_seat)
    kit('ck_seat_piping', ck, [((0, seat_y(z_), z_), (0.5, 0.03, 0.014)) for z_ in (0.535, 0.705, 0.875, 1.045)]
        + [((0, 0.04, 0.428), (0.012, 0.5, 0.012)), ((0, 0.34, 0.44), (0.5, 0.012, 0.012))], m_switch)
    kit('ck_harness', ck, [((sx_ * 0.2, seat_y(z_) - 0.02, z_), (0.05, 0.012, 0.16)) for sx_ in (-1, 1)
                           for z_ in (0.62, 0.8, 0.98, 1.16, 1.3)]
        + [((sx_ * 0.3, 0.0, 0.425), (0.05, 0.3, 0.012)) for sx_ in (-1, 1)], m_strap)
    kit('ck_harness_hardware', ck, [((sx_ * 0.2, seat_y(0.5) - 0.03, 0.5), (0.07, 0.02, 0.05)) for sx_ in (-1, 1)]
        + [((sx_ * 0.3, -0.16, 0.43), (0.06, 0.05, 0.018)) for sx_ in (-1, 1)], m_ck_wall)
    sw_boxes, sw_stems, keys_b, keys_g, keys_a = [], [], [], [], []
    for sx_ in (-1, 1):
        for c_, x_ in enumerate((0.5, 0.6, 0.7)):
            for r_, y_ in enumerate((0.22, 0.28, 0.34, 0.40)):
                sw_boxes.append(((sx_ * x_, y_, 0.729), (0.05, 0.045, 0.014)))
                sw_stems.append(((sx_ * x_, y_, 0.755), (0.012, 0.012, 0.04)))
            for y_ in (-0.74, -0.79, -0.84):
                (keys_b, keys_g, keys_a)[(c_ + int(y_ * 50)) % 3].append(((sx_ * x_, y_, 0.724), (0.04, 0.036, 0.01)))
    for sx_ in (-1, 1):
        for c_, x_ in enumerate((0.42, 0.5, 0.58, 0.66)):
            for r_, y_ in enumerate((-0.95, -1.03, -1.11, -1.19, -1.27)):
                (keys_b, keys_g, keys_a)[(c_ + r_) % 3].append(((sx_ * x_ + sx_ * 0.0, y_, 1.01), (0.055, 0.05, 0.016)))
        sw_boxes.append(((sx_ * 0.62, -1.36, 1.01), (0.34, 0.05, 0.016)))
        for x_ in (0.5, 0.58, 0.66, 0.74):
            sw_stems.append(((sx_ * x_, -1.36, 1.035), (0.014, 0.014, 0.045)))
    kit('ck_switch_bases', ck, sw_boxes, m_switch)
    kit('ck_switch_stems', ck, sw_stems, m_ck_wall)
    kit('ck_keys_blue', ck, keys_b, m_key_b)
    kit('ck_keys_green', ck, keys_g, m_lamp_g)
    kit('ck_keys_amber', ck, keys_a, m_lamp_a)
    for sx_ in (-1, 1):
        part('ck_main_screen_%d' % sx_, 'rbox', m_screen_xy, ck, (sx_ * 0.58, -1.12, 1.012), (0.32, 0.26, 0.01), bev=0.2)
        part('ck_main_screen_bezel_%d' % sx_, 'rbox', m_ck_dark, ck, (sx_ * 0.58, -1.12, 1.006), (0.36, 0.3, 0.012), bev=0.3)
    seal_pts = []
    for y_ in (-1.75, -1.0):
        ell = [(0.9 * math.cos(a_), y_, 0.62 + 1.3 * math.sin(a_)) for a_ in [k_ * math.pi / 10 for k_ in range(11)]]
        for k_, (a_, b_) in enumerate(zip(ell, ell[1:])):
            strut('ck_seal_%.1f_%d' % (-y_, k_), m_rubber, ck, a_, b_, 0.045)
    bolts = []
    for y_ in (-1.75, -1.0, -0.2, 0.55):
        for k_ in range(11):
            a_ = k_ * math.pi / 10
            bolts.append(((0.86 * math.cos(a_), y_ + 0.0, 0.62 + 1.25 * math.sin(a_)), (0.03, 0.03, 0.03)))
    bolts += [((x_, -1.69, 0.68), (0.03, 0.03, 0.03)) for x_ in (-0.8, -0.55, -0.3, 0.0, 0.3, 0.55, 0.8)]
    kit('ck_canopy_bolts', ck, bolts, m_switch)
    # tactical display on the console: one blue mark facing many red ones
    tac = joint('ck_tactical', ck, (0.0, -0.74, 1.04), (1.1, 0, 0))
    part('ck_tac_bezel', 'rbox', m_ck_dark, tac, (0, -0.012, 0), (0.62, 0.03, 0.38), bev=0.1)
    part('ck_tac_screen', 'box', m_screen_xz, tac, (0, 0.003, 0), (0.56, 0.01, 0.32))
    part('ck_tac_blue', 'cone', m_blue_mark, tac, (0, 0.007, -0.1), (0.04, 0.07, 0.04), (math.pi / 2, 0, 0), top=0.2)
    tac_red = []
    for i_ in range(9):
        row, col = divmod(i_, 3)
        red = joint('ck_tac_red_%d' % i_, tac, (-0.18 + 0.18 * col + 0.03 * row, 0.012, 0.03 + 0.065 * row))
        part('ck_tac_red_%d_mesh' % i_, 'rbox', m_red_mark, red, (0, 0, 0), (0.034, 0.012, 0.034), (0, 0.8, 0))
        tac_red.append(red)
    warn = fx('ck_warning_lamp', 'rbox', m_lamp_r, (0.3, -0.62, 1.05), ck, scale=(0.12, 0.06, 0.05), shadow=True)
    # the side stick on the pilot's right (his right is -x)
    STICK_B = Vector((-0.5, -0.3, 0.74))
    stick = joint('ck_stick', ck, tuple(STICK_B))
    part('ck_stick_shaft', 'beam', m_stickm, stick, (0, 0, 0), (0.02, 0.2, 0.02), (-math.pi / 2, 0, 0))
    part('ck_stick_grip', 'rbox', m_stickm, stick, (0, 0, 0.22), (0.05, 0.05, 0.1), bev=0.3)
    part('ck_stick_base', 'rbox', m_ck_dark, stick, (0, 0, 0.0), (0.1, 0.1, 0.04), bev=0.3)
    STICK_A, STICK_B2 = 404, 409
    key(stick, [(1, {'rotation_euler': (0, 0, 0)}), (381, {'rotation_euler': (0, 0, 0)}),
                (385, {'rotation_euler': (0, 0.8, 0)}), (LAST, {'rotation_euler': (0, 0.8, 0)})])

    def stick_wrist(th):
        return (STICK_B.x + 0.16 * math.sin(th), STICK_B.y, STICK_B.z + 0.16 * math.cos(th))

    # the pilot, seated: pelvis 0.43 m lower than standing, thighs forward, shins down
    pilot = Fig('last_vector_pilot', 'pilot', CK)
    SIT = (0.0, 0.05, -0.43)
    rest_l = (0.5, -0.12, 0.8)        # item F: resting on the side console's edge, away from the bottom-centre of shot 1
    sw = [(0.0, -0.66, 1.06), (0.2, -0.66, 1.06), (0.4, -0.64, 1.06), (0.1, -0.68, 1.06)]
    hi = lambda p, dz=0.2: (p[0], p[1] + 0.08, p[2] + dz)
    top0 = stick_wrist(0.0)
    P_ = pilot.pose
    # cockpit shot 1 (73-108): calm; the helmet looks down at the display, then tilts up to the fleet
    P_(1, pel=SIT, tor=(-0.05, 0, 0), head=(0.35, 0, 0), hand_r=top0, hand_l=rest_l, sit=True)
    P_(CUT_CK1, pel=SIT, tor=(-0.05, 0, 0), head=(0.32, 0, 0.12), hand_r=top0, hand_l=rest_l, sit=True)
    P_(88, pel=SIT, tor=(-0.08, 0, 0), head=(-0.38, 0, 0.0), hand_r=top0, hand_l=rest_l, sit=True)
    P_(CUT_CK2 - 12, pel=SIT, tor=(-0.08, 0, 0), head=(-0.4, 0, -0.05), hand_r=top0, hand_l=rest_l, sit=True)
    # cockpit shot 2 (353-388): the lock warning, the whole body jolts back and the helmet snaps to the red light,
    # both hands fly up, then scramble across the switches; he leans into the stick slam
    P_(CUT_CK2 - 1, pel=SIT, tor=(-0.08, 0, 0), head=(-0.4, 0, -0.05), hand_r=top0, hand_l=rest_l, sit=True)
    # (H1: the rest of this shot, 353 to 424, is posed on every frame further down, after the gap that lengthens it)
    for i_, red in enumerate(tac_red):          # the red marks flicker
        show(red, [(1, True)] + [(f_, (f_ // 6 + i_) % 5 != 0) for f_ in range(80, 112, 6)] + [(112, True)])
    wl = [(1, False)]
    for f_ in range(F_TIGHT, 413, 6):           # the warning lamp and the red lock light flash while the line tightens
        wl += [(f_, True), (f_ + 3, False)]
    show(warn, wl, (0.12, 0.06, 0.05))
    # the cell is dark: instrument light (blue-white) and, from the lock, a red warning light
    ck_glow = point_light('ck_console_glow', (0.45, 0.65, 1.0), (0.0, -0.55, 1.25), ck, 0.25)
    light_keys(ck_glow, 'ck_console_glow', ((1, 70), (LAST, 70)))
    ck_cool = point_light('ck_cool_fill', (0.6, 0.72, 1.0), (0.6, 0.4, 1.9), ck, 0.4)
    light_keys(ck_cool, 'ck_cool_fill', ((1, 45), (LAST, 45)))
    ck_rim = point_light('ck_rim', (0.7, 0.8, 1.0), (-0.5, 0.9, 1.8), ck, 0.4)
    light_keys(ck_rim, 'ck_rim', ((1, 30), (LAST, 30)))
    ck_red = point_light('ck_lock_light', (1.0, 0.05, 0.03), (0.3, -0.6, 1.3), ck, 0.15)
    cl = [(1, 0), (F_TIGHT - 1, 0)]
    for f_ in range(F_TIGHT, 413, 6):
        cl += [(f_, 170), (f_ + 3, 70)]
    cl += [(413, 0), (LAST, 0)]
    light_keys(ck_red, 'ck_lock_light', cl)
    # the sun stays out: an invisible shield behind and above the cell still casts shadow
    ck_shield = fx('ck_sun_shield', 'box', m_black, tuple(Vector(CK) + sun_dir * 4.0), None, scale=(30, 0.3, 24), shadow=True)
    ck_shield.rotation_euler = sun_dir.to_track_quat('Y', 'Z').to_euler()
    ck_shield.children[0].visible_camera = False
    # through the canopy: stars (the sky), the enemy flagship with its red aperture, escorts and fleet lights
    # H4: the backdrop hangs on a pivot on the ship's long axis, so it can turn as the hero starts to roll
    ckb = joint('ck_backdrop_pivot', ck, (0, 0, 0))
    part('ck_backdrop_flagship', 'rbox', m_enemy_hull, ckb, (-140, -1500, 110), (300, 760, 80), bev=0.02)
    part('ck_backdrop_flagship_red', 'rbox', m_enemy_red, ckb, (-140, -1130, 160), (200, 30, 14), bev=0.02)
    part('ck_backdrop_aperture', 'disc', m_br_red, ckb, (-140, -1100, 120), (22, 22, 22), (math.pi / 2, 0, 0))
    for j_, (ex, ey, ez) in enumerate(((160, -900, 20), (-330, -820, -30), (330, -1250, 60), (-30, -700, 90))):
        part('ck_backdrop_escort_%d' % j_, 'wedge', m_enemy_red, ckb, (ex, ey, ez), (30, 60, 12), (math.pi / 2, 0, math.pi))
    for j_ in range(14):
        part('ck_fleet_light_%d' % j_, 'sphere', m_fleet, ckb,
             (rng.uniform(-420, 300), rng.uniform(-1800, -700), rng.uniform(-60, 220)), (rng.uniform(1.5, 3.5),) * 3)
    # cameras: shot 1 over the pilot's left shoulder with the fleet beyond the canopy; shot 2 close on the helmet
    look_ck1 = empty('look_ck1', (CK[0] - 0.05, CK[1] - 1.1, 1.3))
    # front three-quarter from the pilot's left: visor, chest stripe and both arms read, the fleet shows past the helmet
    cam_ck1 = camera('cam_ck1_pilot_calm', 30, (CK[0] + 1.05, CK[1] - 0.95, 1.5), look_ck1)
    key(cam_ck1, [(CUT_CK1, {'location': (CK[0] + 1.05, CK[1] - 0.95, 1.5)}),
                  (CUT_V1 - 1, {'location': (CK[0] + 0.9, CK[1] - 0.8, 1.45)})])
    key(look_ck1, [(CUT_CK1, {'location': (CK[0], CK[1] + 0.05, 1.12)}),
                   (CUT_V1 - 1, {'location': (CK[0] - 0.02, CK[1] + 0.02, 1.1)})])
    look_ck2 = empty('look_ck2', (CK[0], CK[1] + 0.0, 1.2))
    cam_ck2 = camera('cam_ck2_pilot_shock', 50, (CK[0] + 0.3, CK[1] - 1.7, 1.55), look_ck2)
    key(look_ck2, [(CUT_CK2, {'location': (CK[0], CK[1], 1.2)}), (CUT_V2 - 1, {'location': (CK[0] - 0.05, CK[1] - 0.05, 1.18)})])
    pts_k = []
    for f in range(CUT_CK2, CUT_V2):
        j = 0.012 * (1 if f > CUT_CK2 + 4 else 0)
        pts_k.append((f, {'location': (CK[0] + 0.3 + j * math.sin(f * 2.3), CK[1] - 1.7 + j * math.sin(f * 1.7 + 1),
                                       1.55 + j * math.sin(f * 3.1 + 2))}))
    key(cam_ck2, pts_k)

    # ======== flagship bridge: dark and red; the commander on the dais over the hologram table, six crew
    br = joint('bridge_set', None, BR)
    part('br_floor', 'rbox', m_br_floor, br, (0, -0.75, -0.1), (9.4, 11.0, 0.2), bev=0.02)
    part('br_roof', 'rbox', m_br_wall, br, (0, -0.75, 4.7), (9.4, 11.0, 0.2), bev=0.02)
    part('br_wall_l', 'rbox', m_br_wall, br, (-4.6, -0.75, 2.3), (0.2, 11.0, 4.6), bev=0.02)
    part('br_wall_r', 'rbox', m_br_wall, br, (4.6, -0.75, 2.3), (0.2, 11.0, 4.6), bev=0.02)
    part('br_wall_front', 'rbox', m_br_wall, br, (0, -6.3, 2.3), (9.4, 0.2, 4.6), bev=0.02)
    part('br_sill', 'rbox', m_br_wall, br, (0, 4.7, 0.55), (9.4, 0.4, 1.1), bev=0.05)
    part('br_header', 'rbox', m_br_wall, br, (0, 4.7, 4.2), (9.4, 0.4, 1.0), bev=0.05)
    for sx in (-1, 1):
        part('br_pier_%d' % sx, 'rbox', m_br_wall, br, (sx * 4.0, 4.7, 2.3), (1.2, 0.4, 4.6), bev=0.05)
        part('br_mullion_%d' % sx, 'rbox', m_br_wall, br, (sx * 1.6, 4.7, 2.65), (0.2, 0.4, 3.1), bev=0.1)
        part('br_redstrip_%d' % sx, 'rbox', m_br_red, br, (sx * 4.45, -0.75, 3.9), (0.05, 10.0, 0.08), bev=0.1)
        part('br_floorstrip_%d' % sx, 'rbox', m_br_red, br, (sx * 3.4, -0.75, 0.01), (0.06, 9.0, 0.02), bev=0.1)
    part('br_ceil_strip', 'rbox', m_br_red, br, (0, -0.75, 4.58), (0.1, 10.0, 0.05), bev=0.1)
    # R5e: ribbed, panelled walls (dark metal that the red lights rake across), conduit runs, housings round the light
    # strips, a dado band, deep window frames
    rib_y = [-5.6 + 1.3 * i_ for i_ in range(9)]
    kit('br_wall_ribs', br, [((sx_ * 4.42, y_, 2.3), (0.16, 0.2, 4.4)) for sx_ in (-1, 1) for y_ in rib_y]
        + [((0, y_, 4.52), (9.0, 0.2, 0.16)) for y_ in rib_y], m_br_wall)
    kit('br_dado', br, [((sx_ * 4.43, -0.75, 0.62), (0.14, 10.6, 0.5)) for sx_ in (-1, 1)]
        + [((sx_ * 4.46, -0.75, 1.0), (0.08, 10.6, 0.06)) for sx_ in (-1, 1)], m_br_cons)
    cond = []
    for sx_ in (-1, 1):
        for z_ in (2.9, 3.1, 3.3):
            cond.append(((sx_ * 4.36, -0.75, z_), (0.09, 10.4, 0.09)))
        for y_ in rib_y:
            cond.append(((sx_ * 4.38, y_, 3.1), (0.12, 0.1, 0.5)))
    for y_ in (-5.9, 5.0 - 0.8):
        cond.append(((0, y_, 3.0), (8.8, 0.09, 0.09)))
    kit('br_conduits', br, cond, m_conduit)
    kit('br_strip_housings', br, [((sx_ * 4.485, -0.75, 3.9), (0.03, 10.1, 0.17)) for sx_ in (-1, 1)]
        + [((sx_ * 4.46, -0.75, 3.9 + dz_), (0.08, 10.1, 0.02)) for sx_ in (-1, 1) for dz_ in (-0.09, 0.09)]
        + [((0, -0.75, 4.64), (0.2, 10.1, 0.04))]
        + [((sx_ * 3.4, -0.75, 0.03), (0.14, 9.2, 0.05)) for sx_ in (-1, 1)], m_switch)
    kit('br_window_frame', br, [((0, 4.34, 3.62), (7.2, 0.34, 0.18)), ((0, 4.34, 1.18), (7.2, 0.34, 0.18))]
        + [((sx_ * 3.45, 4.34, 2.4), (0.18, 0.34, 2.5)) for sx_ in (-1, 1)]
        + [((sx_ * 1.6, 4.4, z_), (0.32, 0.44, 0.12)) for sx_ in (-1, 1) for z_ in (1.24, 3.56)]
        + [((sx_ * 1.6, 4.4, 2.4), (0.06, 0.5, 2.3)) for sx_ in (-1, 1)], m_br_cons)
    kit('br_dais_steps', br, [((0, 1.4, 0.1), (4.6, 0.3, 0.2)), ((0, 1.6, 0.3), (4.5, 0.3, 0.2)),
                              ((0, 1.76, 0.6), (4.4, 0.18, 0.1))], m_br_cons)
    shield = fx('br_sun_shield', 'box', m_black, (0, 9.0, 3.0), br, scale=(30, 0.3, 24), shadow=True)
    shield.children[0].visible_camera = False
    for j_ in range(16):
        part('br_fleet_light_%d' % j_, 'sphere', m_fleet, br,
             (rng.uniform(-70, 70), rng.uniform(60, 400), rng.uniform(-10, 50)), (rng.uniform(0.7, 2.0),) * 3)
    part('br_dais', 'rbox', m_br_cons, br, (0, 2.9, 0.45), (4.4, 2.6, 0.9), bev=0.04)
    part('br_dais_trim', 'rbox', m_br_red, br, (0, 1.58, 0.82), (4.2, 0.04, 0.05), bev=0.1)
    table = joint('br_holo_table', br, (0, -0.3, 1.0))
    part('br_table_column', 'rbox', m_br_cons, table, (0, 0, -0.5), (0.7, 0.7, 1.0), bev=0.1)
    part('br_table_top', 'rbox', m_br_cons, table, (0, 0, -0.02), (2.4, 2.4, 0.06), bev=0.15)
    part('br_holo_disc', 'disc', m_holo, table, (0, 0, 0.03), (1.05, 1.05, 1.0))
    for rr in (0.4, 0.75, 1.05):
        part('br_holo_ring_%d' % int(rr * 100), 'ring', m_holo_line, table, (0, 0, 0.04), (rr, rr, rr), minor=0.008 / rr)
    part('br_holo_blue', 'cone', m_blue_mark, table, (0, 0, 0.06), (0.07, 0.22, 0.07), (math.pi / 2, 0, 0), top=0.15)
    holo_red = []
    for j_ in range(9):
        a_ = j_ * math.tau / 9 + 0.3
        rr = 0.62 + 0.2 * ((j_ % 3) / 2)
        hr = joint('br_holo_red_%d' % j_, table, (rr * math.cos(a_), rr * math.sin(a_), 0.16))
        part('br_holo_red_%d_mesh' % j_, 'rbox', m_red_mark, hr, (0, 0, 0), (0.09, 0.09, 0.12), (0.5, 0.5, a_), bev=0.2)
        holo_red.append(hr)
    for j_, hr in enumerate(holo_red):
        show(hr, [(1, True)] + [(f_, (f_ // 5 + j_) % 6 != 0) for f_ in range(CUT_V1, CUT_V1 + 50, 5)] + [(CUT_V1 + 50, True)])
    # the commander on the dais: turns the mask slowly to the display, closes a fist; later raises the arm and drops
    # the hand (the order to fire); after the beam he does not move
    vil = Fig('last_vector_villain', 'villain', (BR[0], BR[1] + 2.85, 0.9))
    V_ = vil.pose
    VB = {'l': (0.25, -0.32, 1.3), 'r': (-0.25, -0.32, 1.3)}   # figures face -Y: in front of the chest, forearms bent (never a straight arm)
    V_(1, head=(0.12, 0, 0.5), hand_l=VB['l'], hand_r=VB['r'], hint=(0.5, 0.6, -0.6))
    V_(CUT_V1, head=(0.12, 0, 0.45), hand_l=VB['l'], hand_r=VB['r'], hint=(0.5, 0.6, -0.6))
    V_(CUT_V1 + 20, head=(0.3, 0, 0.0), hand_l=VB['l'], hand_r=VB['r'], hint=(0.5, 0.6, -0.6))
    V_(CUT_V1 + 36, head=(0.34, 0, 0.0), tor=(0.05, 0, 0), hand_l=VB['l'], hand_r=VB['r'], curl_r=1.0, hint=(0.5, 0.6, -0.6))
    V_(CUT_V1 + 47, head=(0.34, 0, 0.0), tor=(0.05, 0, 0), hand_l=VB['l'], hand_r=VB['r'], curl_r=1.0, hint=(0.5, 0.6, -0.6))
    V_(CUT_V2 - 1, head=(0.2, 0, 0.0), hand_l=VB['l'], hand_r=VB['r'], curl_r=1.0, hint=(0.5, 0.6, -0.6))
    # H1: the order (24 frames): the arm rises over 10 frames, holds 4, drops over 9; solved on every frame with one
    # elbow hint (the cut hides the change from the previous shot's hint)
    V_k = lambda tor, head, hr, cr: dict(pel=(0, 0, 0), tor=tor, head=head, hl=VB['l'], hr=hr, cl=0.0, cr=cr)
    # J3: the order is a point. The right hand comes up in front of the chest (below the shoulder), then goes FORWARD,
    # hand leading, until the arm is nearly straight (elbow bent ~25 degrees) pointing level-to-slightly-down, holds
    # the point 9 frames, then lowers. The other fingers stay in a fist (curl 1.0) and a separate index finger
    # (villain_index_r) shows only during the gesture; everywhere else it is zero-scale inside the palm.
    P_REST, P_CHEST, P_POINT = VB['r'], (-0.20, -0.20, 1.50), (-0.23, -0.585, 1.56)

    def bez_(a, b, c, s):
        return tuple((1 - s) ** 2 * a[k] + 2 * (1 - s) * s * b[k] + s * s * c[k] for k in range(3))

    # the hand is placed by its direction from the shoulder and by the elbow angle (87 -> 30 degrees, eased linearly in
    # angle), so the forearm joint never swings more than ~0.25 rad a frame even as the arm nears straight
    SHO_ = Vector((-0.222, 0.0, 1.61))

    def reach_(sd, st):
        d0v, d1v = Vector(P_REST) - SHO_, Vector(P_POINT) - SHO_
        dv = (d0v.normalized() * (1 - sd) + d1v.normalized() * sd).normalized()
        cc = lambda t_: math.cos(math.radians(87 + (30 - 87) * t_) / 2)
        d_ = d0v.length + (d1v.length - d0v.length) * (cc(st) - cc(0)) / (cc(1) - cc(0))
        return tuple(SHO_ + dv * d_)

    def point_path(f, side, h):
        if side != 'r':
            return h
        g_ = f - CUT_V2
        if g_ <= 9:
            u_ = g_ / 9.0
        elif g_ <= 17:
            u_ = 1.0
        else:
            u_ = 1.0 - (g_ - 17) / 6.0
        if u_ <= 0.0:
            return P_REST
        if u_ >= 1.0:
            return P_POINT
        return reach_(smooth(min(1.0, 1.25 * u_)), smooth(u_))
    m_idx = mk('villain_index_glove', (0.02, 0.02, 0.022, 1), rough=0.55)
    idx_r = fx('villain_index_r', 'rbox', m_idx, (0.03, -0.01, -0.06), vil.j['hand_r'], (-math.pi / 2, 0, 0), TINY,
               shadow=True, bev=0.15)
    key(idx_r, [(1, {'scale': TINY, 'location': (0.03, -0.01, -0.06)}),
                (CUT_V2 + 4, {'scale': TINY, 'location': (0.03, -0.01, -0.06)}),
                (CUT_V2 + 9, {'scale': (0.024, 0.17, 0.024), 'location': (0.03, -0.015, -0.185)}),
                (CUT_V2 + 17, {'scale': (0.024, 0.17, 0.024), 'location': (0.03, -0.015, -0.185)}),
                (CUT_V2 + 22, {'scale': TINY, 'location': (0.03, -0.01, -0.06)}),
                (LAST, {'scale': TINY, 'location': (0.03, -0.01, -0.06)})])
    pt_pose = V_k((0.0, 0, 0), (0.12, 0, 0), P_POINT, 1.0)
    pose_track(vil, [(CUT_V2, V_k((0, 0, 0), (0.2, 0, 0), VB['r'], 1.0)),
                     (CUT_V2 + 9, pt_pose), (CUT_V2 + 17, pt_pose),
                     (CUT_V2 + 23, V_k((0.04, 0, 0), (0.1, 0, 0), VB['r'], 0.8))],
               CUT_V2, CUT_V2 + 23, hint=(-0.6, 0.4, -0.3), hand_fn=point_path)
    for e_ in ARM_LOG:
        if e_[0] == 'villain_r' and e_[1] == CUT_V2 + 13:
            REPORT.append('J3 held point (f%d): hand forward travel from rest %.2f m, from chest %.2f m, hand z %.2f (shoulder ~1.61), '
                          'elbow bend %.1f deg' % (e_[1], P_REST[1] - P_POINT[1], P_CHEST[1] - P_POINT[1], P_POINT[2],
                                                     math.degrees(Euler(e_[4], 'XZY').to_quaternion().angle)))
    V_(CUT_V3 - 5, head=(0.1, 0, 0.0), tor=(0.08, 0, 0), hand_l=VB['l'], hand_r=VB['r'], curl_r=0.8, hint=(-0.6, 0.4, -0.3))
    V_(LAST, head=(0.1, 0, 0.0), tor=(0.08, 0, 0), hand_l=VB['l'], hand_r=VB['r'], curl_r=0.8, hint=(-0.6, 0.4, -0.3))
    # six identical crew at consoles, three to a side, facing the table
    LK_STATIONS = [(-2.5, -2.0, 1), (-2.5, -0.4, 1), (-2.5, 1.2, 1), (2.5, -2.0, -1), (2.5, -0.4, -1), (2.5, 1.2, -1)]
    lackey_figs = []
    for i_, (lx, ly, side_) in enumerate(LK_STATIONS):
        lk = Fig('last_vector_lackey', 'lackey_%d' % i_, (BR[0] + lx, BR[1] + ly, 0.0), side_ * math.pi / 2)
        lackey_figs.append((lk, side_))
        part('lackey_%d_console' % i_, 'rbox', m_br_cons, br, (lx + side_ * 0.62, ly, 0.5), (0.5, 0.9, 1.0), bev=0.05)
        part('lackey_%d_screen' % i_, 'rbox', m_br_screen_yz, br, (lx + side_ * 0.4, ly, 1.12), (0.02, 0.7, 0.3), (0, 0, 0), bev=0.1)
        key_frames = list(range(CUT_V1 - 2, CUT_V1 + 52, 6)) + list(range(CUT_V3 - 2, CUT_V3 + 28, 6))
        key_frames = [1] + key_frames
        for f_ in key_frames:
            bob = 0.04 * math.sin(f_ * 0.9 + i_ * 1.7)
            turn = 0.0
            if f_ >= CUT_V3 + 6:   # the crew's helmets turn to the commander (shot 3); he does not move
                turn = side_ * 0.95 * smooth((f_ - CUT_V3 - 5 - i_ % 3 * 2) / 8.0)
            lk.pose(f_, tor=(0.2, 0, 0), head=(0.1 - 0.2 * (turn != 0), 0, turn),
                    hand_l=(0.17, -0.42, 1.03 + bob), hand_r=(-0.17, -0.42, 1.03 - bob), curl_l=0.5, curl_r=0.5)
        lk.pose(LAST, tor=(0.2, 0, 0), head=(-0.1, 0, side_ * 0.95), hand_l=(0.17, -0.42, 1.03),
                hand_r=(-0.17, -0.42, 1.03), curl_l=0.5, curl_r=0.5)
    br_a = point_light('br_red_left', (1.0, 0.08, 0.04), (-2.8, 0.0, 4.2), br, 0.4)
    light_keys(br_a, 'br_red_left', ((1, 500), (LAST, 500)))
    br_b = point_light('br_red_right', (1.0, 0.08, 0.04), (2.8, 0.0, 4.2), br, 0.4)
    light_keys(br_b, 'br_red_right', ((1, 500), (LAST, 500)))
    br_c = point_light('br_red_back', (1.0, 0.1, 0.05), (0.0, 3.9, 3.6), br, 0.4)
    light_keys(br_c, 'br_red_back', ((1, 260), (LAST, 260)))
    br_d = point_light('br_holo_glow', (0.2, 0.45, 1.0), (0.0, -0.3, 1.45), br, 0.3)
    light_keys(br_d, 'br_holo_glow', ((1, 160), (LAST, 160)))
    br_e = point_light('br_front_fill', (0.9, 0.2, 0.15), (0.0, -4.5, 3.0), br, 0.5)
    light_keys(br_e, 'br_front_fill', ((1, 600), (LAST, 600)))
    br_f = point_light('br_villain_under', (1.0, 0.18, 0.1), (0.0, 1.5, 0.95), br, 0.25)   # red, from below
    light_keys(br_f, 'br_villain_under', ((1, 220), (LAST, 220)))
    br_g = point_light('br_villain_key', (1.0, 0.3, 0.2), (-1.6, 0.6, 2.7), br, 0.3)
    light_keys(br_g, 'br_villain_key', ((1, 120), (LAST, 120)))
    look_v1 = empty('look_v1', (BR[0], BR[1] + 1.4, 1.6))
    cam_v1 = camera('cam_v1_villain', 30, (BR[0] - 1.6, BR[1] - 1.9, 1.35), look_v1)
    key(cam_v1, [(CUT_V1, {'location': (BR[0] - 1.6, BR[1] - 1.9, 1.35)}),
                 (CUT_B - 1, {'location': (BR[0] - 1.0, BR[1] - 1.2, 1.5)})])
    key(look_v1, [(CUT_V1, {'location': (BR[0], BR[1] + 1.6, 1.6)}), (CUT_B - 1, {'location': (BR[0], BR[1] + 2.4, 2.0)})])
    # shot 2: low angle, waist up, the commander lit from below by the table and a red lamp
    look_v2 = empty('look_v2', (BR[0], BR[1] + 2.85, 2.1))
    # (the commander stands on a 0.9 m dais: the camera sits at chest height and the lens is wide enough that the
    # raised glove, at about z 2.85, stays inside the frame through the whole gesture)
    # J3: from his right front side, so the arm pointing forward (-Y) is seen along its length with the finger at its end
    cam_v2 = camera('cam_v2_order', 26, (BR[0] - 2.6, BR[1] + 1.7, 1.95), look_v2)
    key(cam_v2, [(CUT_V2, {'location': (BR[0] - 2.6, BR[1] + 1.7, 1.95)}),
                 (CUT_DODGE - 1, {'location': (BR[0] - 2.35, BR[1] + 1.95, 1.95)})])
    key(look_v2, [(CUT_V2, {'location': (BR[0] - 0.1, BR[1] + 2.4, 2.45)}), (CUT_DODGE - 1, {'location': (BR[0] - 0.1, BR[1] + 2.4, 2.45)})])
    cam_v3 = camera('cam_v3_crew', 26, (BR[0], BR[1] - 5.4, 1.9), empty('look_v3', (BR[0], BR[1] + 0.8, 1.7)))
    key(cam_v3, [(CUT_V3, {'location': (BR[0] + 0.5, BR[1] - 5.6, 1.9)}),
                 (CUT_D - 1, {'location': (BR[0] - 0.2, BR[1] - 4.6, 1.95)})])

    cam_b = camera('cam_b_chase', 30, (62, 170, 46), hero, hero)
    drift(cam_b, (62, 170, 46), 5, 10, 1.2)
    # the slip: from the hero's starboard flank, the chasers swinging in behind it from both flanks
    look_c1 = empty('look_c1', (0, -560, 0))
    cam_c1 = camera('cam_c1_slip', 28, (300, -620, 60), look_c1)
    pts_c1, pts_l1 = [], []
    for f in list(range(CUT_C1, CUT_C2, 8)) + [CUT_C2 - 1]:
        hp = Vector(hero_at(ft(f))[:3])
        pts_c1.append((f, {'location': tuple(hp + Vector((330 - 0.8 * (f - CUT_C1), -70 + 0.5 * (f - CUT_C1), 60)))}))
        pts_l1.append((f, {'location': tuple(hp + Vector((-20, 120, 0)))}))
    key(cam_c1, pts_c1)
    key(look_c1, pts_l1)
    # the trap: from the port side, hero and both chasers filling the frame, the line coming in from the gun at
    # the right edge; a slow push-in over 289-352
    look_c = empty('look_c', (0, -830, -10))
    cam_c2 = camera('cam_c2_trap', 26, (-650, -890, 190), look_c)
    key(cam_c2, [(CUT_C2, {'location': (-650, -890, 190)}), (CUT_CK2 - 1, {'location': (-560, -885, 170)})])
    key(look_c, [(CUT_C2, {'location': (0, -830, -10)}), (CUT_CK2 - 1, {'location': (0, -810, -10)})])
    # the dodge: from near the gun looking back along the line; the hero jinks across the picture, the dots
    # stay on the place it left, the chasers stay on the line behind it
    # H4: from behind and a little above the hero, wide enough for the whole corkscrew; keyed after the time gaps
    look_dg = empty('look_dodge', (60, -780, 0))
    cam_dg = camera('cam_dodge', 28, (-260, -190, 260), look_dg)
    # the beam shot: the muzzle at the right edge, both chasers on the line at the left, the beam through them,
    # the hero clear beside it
    look_c3 = empty('look_c3', (40, -960, 0))
    cam_c3 = camera('cam_c3_beam', 24, (-760, -960, 330), look_c3)
    key(cam_c3, [(CUT_C3, {'location': (-760, -960, 330)}), (CUT_V3 - 1, {'location': (-720, -960, 310)})])
    # the breakout: from behind the wreckage looking after the hero, pieces passing between
    look_d = empty('look_d', (330, -920, 0))
    cam_d2 = camera('cam_d2_breakout', 30, (-120, -600, 110), look_d)
    pts_d, pts_ld = [], []
    for f in list(range(CUT_D, CUT_E - 1, 8)) + [CUT_E - 1]:
        t = ft(f)
        u = (t - ft(CUT_D)) / (ft(CUT_E) - ft(CUT_D))
        hx, hy, hz, _, _ = hero_at(t)
        # K2: pulled back and widened so the whole debris field of the struck escorts is in frame with the hero flying
        # out past it: aim halfway between the hero and the field's centre, stand 600-700 m off on the far side
        fc_ = Vector((0.0, -600.0 - 100.0 * u, -40.0))
        aim_ = Vector((hx, hy, hz)).lerp(fc_, 0.5)
        dl_ = Vector((fc_.x - hx, fc_.y - hy, 0.0)).normalized()
        cam_p = aim_ + Vector((-dl_.y, dl_.x, 0.0)) * (600.0 + 100.0 * u) + Vector((0, 0, 150.0 + 40.0 * u))
        pts_d.append((f, {'location': tuple(cam_p)}))
        pts_ld.append((f, {'location': tuple(aim_)}))
    key(cam_d2, pts_d)
    key(look_d, pts_ld)
    cam_d2.data.lens = 19
    # K2 side view: wider, so the struck escorts' whole break-up sits about a quarter in from the left edge
    cam_c3.data.lens = 17
    key(cam_c3, [(CUT_C3, {'location': (-760, -960, 330)}), (CUT_V3 - 1, {'location': (-700, -960, 300)})])
    # the turn: a fixed viewpoint behind the hero while it swings toward the flagship, then the camera
    # glides to the hero's port side and looks along the railgun spine as the charge builds
    look_e = empty('look_e', (0, -30, 6))
    cam_e = camera('cam_e_charge', 26, (480, -720, 115), look_e)
    pts_e, pts_le = [], []
    for f in list(range(CUT_E, CUT_F, 6)) + [CUT_F - 1]:
        t = ft(f)
        u = smooth((t - 22.6) / 3)
        w = (t - 22.5) / 3.1
        far = Vector((480 - 60 * w, -720 - 80 * w, 115 - 15 * w))
        near = hero_world((-48, -8, 36), t)
        hero_p = hero_world((0, 0, 0), t)
        aim_far = hero_p + Vector((-60, -220, 20))
        aim_near = hero_world((0, -70, 3), t)
        pts_e.append((f, {'location': tuple(far.lerp(near, u))}))
        pts_le.append((f, {'location': tuple(aim_far.lerp(aim_near, u))}))
    key(cam_e, pts_e)
    key(look_e, pts_le)
    # the gate: the camera rides on the hero while the lens slowly zooms and the aim pans toward the gate
    # camera behind and above the hero (so the hero and its gun stay in the lower frame, the gate ahead and to
    # the left), pushing in slowly; the aim sits between the hero and the gate
    # world-space, so the hero's heading does not swing it: 700 m behind the hero (+Y), looking 22 degrees toward the gate
    CAM_BACK, CAM_SIDE, CAM_H, AIM_SIDE, AIM_DROP = 1800.0, 0.0, 650.0, 0.0, 1100.0
    look_f = empty('look_f', (0, 0, 0))
    cam_f = camera('cam_f_aperture', 28, (0, 0, 0), look_f)
    pts_cf, pts_lf = [], []
    for f in sorted(set(list(range(CUT_F, LAST, 6)) + [682, 683, LAST])):
        w = (f - CUT_F) / (LAST - CUT_F)
        # G2: the camera stands out along the gate's axis beyond the hero and flagship (they sit in front of the
        # lens, between it and the ring) and to one side of the axis, about 29 degrees off n, so the ring is an ellipse
        # and the bow comes out of it toward them. The aim sits between the ring and the flagship.
        A_ = Vector(APERT)
        # G3a: over-the-shoulder. The camera stands just behind the hero and the flagship, a little above and to
        # one side, looking past them at the gate; they fill the lower frame, the ring and the bow beyond.
        wa = min((f - CUT_F) / 69.0, 1.0)
        hp_ = Vector(hero_at(ft(min(f, 683)))[:3])
        M_ = (hp_ + Vector(FLAG)) * 0.5
        # G7: the shot-1 camera stands behind and above the hero and flagship, close enough that they are clear
        # foreground low in the frame (hero lower left, flagship lower right), the gate small and high in the middle
        # with empty space between; it creeps in slowly
        cp = M_ + GATE_N * (CAM_BACK - 250 * wa) + GATE_P * CAM_SIDE + Vector((0, 0, CAM_H))
        ap_ = A_ + GATE_P * AIM_SIDE + Vector((0, 0, -AIM_DROP))
        if f >= 683:        # G3b: the end shot flies in from that view and pushes in low under the bow
            u_ = (f - 683) / (LAST - 683.0)
            u_ = u_ * u_ * (3 - 2 * u_)
            cp_end = A_ + GATE_N * 5500 + GATE_P * 900 + Vector((0, 0, -350))
            cp = cp.lerp(cp_end, u_)
            ap_ = ap_.lerp(A_ + GATE_N * 2900 + Vector((0, 0, 150)), u_)
        pts_cf.append((f, {'location': tuple(cp)}))
        pts_lf.append((f, {'location': tuple(ap_)}))
    key(cam_f, pts_cf)
    key(look_f, pts_lf)
    cam_f.data.lens = 24
    cam_f.data.keyframe_insert('lens', frame=CUT_F)
    cam_f.data.lens = 24
    cam_f.data.keyframe_insert('lens', frame=683)
    cam_f.data.lens = 26
    cam_f.data.keyframe_insert('lens', frame=fr(29.6))
    cut = fx('cut_to_black', 'box', m_black, (0, 0, -1.2), cam_f, scale=(3, 3, 0.02))
    key(cut, [(1, {'scale': TINY}), (fr(29.6), {'scale': TINY}),
              (fr(29.6) + 1, {'scale': (3, 3, 0.02)}), (LAST, {'scale': (3, 3, 0.02)})])
    # T4: ~1 s close shot of the gun charging (frames 313-336), cut back to the trap shot at 337
    look_g = empty('look_g', tuple(FOCAL))
    cam_gun = camera('cam_gun_charge', 50, tuple(MUZZLE + ldn * 150 + Vector((-45, 0, 22))), look_g)
    key(cam_gun, [(313, {'location': tuple(MUZZLE + ldn * 150 + Vector((-45, 0, 22)))}),
                  (336, {'location': tuple(MUZZLE + ldn * 105 + Vector((-30, 0, 14)))})])
    # ============================================================ round 8: a longer cut (N4, N5, N6)
    # Two time gaps are opened in the finished action: every animation holds still while the new interior shots
    # play, so no shot is squeezed and no existing shot loses frames. The gate shot (614-719 before the gaps) is
    # cut into two halves by the shadow bridge, the turn-and-charge is followed by cockpit 3, bridge 4 and the
    # lackey's snap.
    GAP_B_AT, GAP_B_N = 683, 56
    GAP_A_AT, GAP_A_N = CUT_F, 112

    def all_fcurves(act):
        return [fc for layer in act.layers for strip in layer.strips for cb in strip.channelbags for fc in cb.fcurves]

    def open_gap(at, n):
        # the approved film's gap opener, verbatim (STATUS 93: the approved re-times are whatever this did)
        for act in bpy.data.actions:
            for fc in all_fcurves(act):
                kps = fc.keyframe_points
                if not len(kps):
                    continue
                held = fc.evaluate(at)
                moved = False
                for kp in kps:
                    if kp.co.x >= at:
                        kp.co.x += n
                        kp.handle_left.x += n
                        kp.handle_right.x += n
                        moved = True
                if not moved:
                    continue
                first = kps.insert(at, held, options={'FAST'})
                first.interpolation = 'CONSTANT'
                if not any(abs(kp.co.x - (at + n)) < 1e-6 for kp in kps):
                    kps.insert(at + n, held, options={'FAST'})
                fc.update()

    def open_gap_exact(at, n):
        """Like open_gap, but each stretched Bezier segment is split at `at` (de Casteljau) so the motion after the hold
        carries on with the speed it had, and the frames before the hold are unchanged. (The approved film's, verbatim.)"""
        def lerp2(a, b, u):
            return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
        for act in bpy.data.actions:
            for fc in all_fcurves(act):
                kps = fc.keyframe_points
                if not len(kps):
                    continue
                idx = next((i_ for i_, kp_ in enumerate(kps) if kp_.co.x >= at), None)
                if idx is None:
                    continue
                if idx == 0:
                    for kp_ in kps:
                        kp_.co.x += n
                        kp_.handle_left.x += n
                        kp_.handle_right.x += n
                    fc.update()
                    continue
                k0, k1 = kps[idx - 1], kps[idx]
                interp = k0.interpolation
                p0, p1 = (k0.co.x, k0.co.y), (k0.handle_right.x, k0.handle_right.y)
                p2, p3 = (k1.handle_left.x, k1.handle_left.y), (k1.co.x, k1.co.y)
                at_end = abs(p3[0] - at) < 1e-6
                if interp == 'BEZIER':
                    lo, hi = 0.0, 1.0
                    for _ in range(48):
                        u_ = 0.5 * (lo + hi)
                        xu = ((1 - u_) ** 3 * p0[0] + 3 * (1 - u_) ** 2 * u_ * p1[0] + 3 * (1 - u_) * u_ ** 2 * p2[0]
                              + u_ ** 3 * p3[0])
                        if xu < at:
                            lo = u_
                        else:
                            hi = u_
                    u_ = 1.0 if at_end else 0.5 * (lo + hi)
                    q0, q1, q2 = lerp2(p0, p1, u_), lerp2(p1, p2, u_), lerp2(p2, p3, u_)
                    r0, r1 = lerp2(q0, q1, u_), lerp2(q1, q2, u_)
                    s_ = lerp2(r0, r1, u_)
                    y_s = p3[1] if at_end else s_[1]
                else:
                    y_s = fc.evaluate(at)
                for kp_ in list(kps)[idx:]:
                    kp_.co.x += n
                    kp_.handle_left.x += n
                    kp_.handle_right.x += n
                kps.insert(at, y_s, options={'FAST'})
                if not at_end:
                    kps.insert(at + n, y_s, options={'FAST'})

                def find_(x_):       # (inserting reallocates the array: look the keys up again)
                    return next(kp_ for kp_ in kps if abs(kp_.co.x - x_) < 1e-4)
                k0, k1, s1 = find_(p0[0]), find_(p3[0] + n), find_(at)
                s2 = None if at_end else find_(at + n)
                s1.interpolation = 'CONSTANT'
                if s2:
                    s2.interpolation = interp
                if interp == 'BEZIER':
                    for kp_ in (k0, s1, k1) + ((s2,) if s2 else ()):
                        kp_.handle_left_type = kp_.handle_right_type = 'FREE'
                    if at_end:
                        s1.handle_left = p2
                    else:
                        k0.handle_right = q0
                        s1.handle_left = r0
                        s2.handle_left = (at + n - min(1.0, n / 3.0), y_s)
                        s2.handle_right = (r1[0] + n, r1[1])
                        k1.handle_left = (q2[0] + n, q2[1])
                    s1.handle_right = (at + min(1.0, n / 3.0), y_s)
                fc.update()
    # H1: a third gap lengthens cockpit shot 2 from 36 to 72 frames so the pilot's hands move slowly and smoothly
    # (353-424); the villain's order (V2) then starts at CUT_V2 + NK, everything after it moves later by NK
    GAP_C_AT, NK = CUT_V2, 36
    # H4: a fourth gap lengthens the dodge shot (24 frames) by ND so the barrel roll takes 39 frames; it opens on the
    # last frame before the beam (everything holds still except the hero, which is re-keyed on every frame)
    # K1: the dodge-to-beam cut is eased by twenty more frames. The gap at the last frame before the beam grows from
    # 18 to 26 (8 frames: the gun insert, 491-498) and a new gap of 12 opens at pre-gap frame 445 (the cockpit shot,
    # 507-518); its curves are split exactly (open_gap_exact) so everything after it moves as it did before.
    ND_A = 18
    # K6: the gun insert (30), dodge B (36), the cockpit shot (36) and the side view (60) replace the old 53 frames
    # (491-543): the stretch below plays the old world over them, and every later cut moves by SH.
    GAP_D_AT, ND = F_BEAM - 1, ND_A
    NC = 129
    SH = ND - ND_A + NC                      # 129: every later cut moves by this

    # K6: the stretch. The world of the old frames 490-524 (the beam fires, the escorts break up) now plays over frames
    # 490-653 on a smooth speed ramp, and everything after it (the crew bridge shot on) is the old world NC frames later.
    # Nothing holds still: a curve with a moving Bezier segment in the stretch is sampled, a linear or constant one is
    # mapped (plus a key at each node), and the segment that crosses the stretch's end is split exactly, so every frame
    # from the crew shot on is the old frame, only later.
    P_A = float(F_BEAM - 1 + NK + ND_A)        # 490: the dodge's last frame
    P_B = float(CUT_V3 + NK + ND_A)            # 524: the old crew bridge shot's first frame
    NF_ = [P_A, P_A + 26, P_A + 31, P_A + 33, P_A + 66, P_A + 103, P_A + 163]   # final frames of the nodes
    NP_ = [P_A, P_A + 1, P_A + 2, P_A + 3, P_A + 5, P_A + 6, P_B]               # the old frames they show
    assert NF_[-1] - NP_[-1] == NC
    _hh = [NF_[i + 1] - NF_[i] for i in range(6)]
    _dd = [(NP_[i + 1] - NP_[i]) / _hh[i] for i in range(6)]
    _mm = [_dd[0]]
    for i_m in range(1, 6):
        w1_, w2_ = 2 * _hh[i_m] + _hh[i_m - 1], _hh[i_m] + 2 * _hh[i_m - 1]
        _mm.append((w1_ + w2_) / (w1_ / _dd[i_m - 1] + w2_ / _dd[i_m]))
    _mm.append(_dd[5])

    def to_p(n):
        """old frame shown at final frame n (a monotone cubic through the nodes)."""
        if n <= NF_[0]:
            return n
        if n >= NF_[-1]:
            return n - NC
        i_ = max(j_ for j_ in range(6) if NF_[j_] <= n)
        h_ = _hh[i_]
        t_ = (n - NF_[i_]) / h_
        return ((2 * t_ ** 3 - 3 * t_ ** 2 + 1) * NP_[i_] + (t_ ** 3 - 2 * t_ ** 2 + t_) * h_ * _mm[i_]
                + (-2 * t_ ** 3 + 3 * t_ ** 2) * NP_[i_ + 1] + (t_ ** 3 - t_ ** 2) * h_ * _mm[i_ + 1])

    def to_final(p):
        if p <= P_A:
            return p
        if p >= P_B:
            return p + NC
        lo_, hi_ = NF_[0], NF_[-1]
        for _ in range(50):
            mid_ = 0.5 * (lo_ + hi_)
            if to_p(mid_) < p:
                lo_ = mid_
            else:
                hi_ = mid_
        return 0.5 * (lo_ + hi_)

    def lerp2(a, b, u):
        return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)

    # The old film's frames: the approved film shows the pre-K1 frame q at q (q <= 490), q + 8 (q <= 499: the gun-insert
    # hold of K1) and q + 20 (after the cockpit-shot hold of K1). `w_old(f)` is the OLD-FILM frame the world shows at
    # final frame f inside the stretch; the curves are the old film's (the five old gaps ran first, STATUS 96).
    B_O = P_B + 20.0                          # 544: the old film's crew bridge shot, at final frame 653
    SHIFT = NC - 20                           # 109

    def w_old(f):
        q_ = to_p(float(f))
        if q_ <= P_A:
            return q_
        if q_ <= 499.0:
            return q_ + 8.0
        return q_ + 20.0

    def split_at(a_, b_, x_at):
        """de Casteljau split of the Bezier segment a_ -> b_ at x_at: (q0, r0, y, r1, q2)."""
        p0_, p1_, p2_, p3_ = (a_['x'], a_['y']), a_['hr'], b_['hl'], (b_['x'], b_['y'])
        lo_, hi_ = 0.0, 1.0
        for _ in range(52):
            u_ = 0.5 * (lo_ + hi_)
            xu_ = ((1 - u_) ** 3 * p0_[0] + 3 * (1 - u_) ** 2 * u_ * p1_[0] + 3 * (1 - u_) * u_ ** 2 * p2_[0]
                   + u_ ** 3 * p3_[0])
            if xu_ < x_at:
                lo_ = u_
            else:
                hi_ = u_
        u_ = 0.5 * (lo_ + hi_)
        q0_, q1_, q2_ = lerp2(p0_, p1_, u_), lerp2(p1_, p2_, u_), lerp2(p2_, p3_, u_)
        r0_, r1_ = lerp2(q0_, q1_, u_), lerp2(q1_, q2_, u_)
        s_ = lerp2(r0_, r1_, u_)
        return q0_, r0_, s_[1], r1_, q2_

    def retime_fc(fc):
        """STATUS 96, one pass over the curves of the approved film (all handles FREE): keys before 490 are untouched
        (the segment that crosses 490 is split exactly there), frames 491-652 are per-frame keys of the old curve at
        w_old(f) (one key when the curve does not move there), and every key from old 544 on is shifted by SHIFT."""
        kps = fc.keyframe_points
        if len(kps) == 0 or kps[len(kps) - 1].co.x <= P_A + 1e-6:
            return 0
        old = [dict(x=kp.co.x, y=kp.co.y, hl=tuple(kp.handle_left), hr=tuple(kp.handle_right), it=kp.interpolation)
               for kp in kps]
        ev = fc.evaluate

        def gov(p):
            return next((k_ for k_ in reversed(old) if k_['x'] <= p + 1e-9), None)
        n_stretch = int(NF_[-1]) - int(P_A) - 1
        y_a = ev(P_A)
        samples = [ev(w_old(P_A + 1 + i_)) for i_ in range(n_stretch)]
        flat = all(abs(s_ - y_a) <= 1e-9 * (1.0 + abs(y_a)) for s_ in samples)
        # the left part: keys before 490, the crossing segment split at 490
        i_head = max([i_ for i_, k_ in enumerate(old) if k_['x'] < P_A - 1e-6], default=None)
        nxt = old[i_head + 1] if i_head is not None and i_head + 1 < len(old) else (old[0] if i_head is None else None)
        a_hr_new, a_hl = None, (P_A - 1.0, y_a)
        if i_head is not None and nxt is not None:
            if abs(nxt['x'] - P_A) < 1e-6:
                a_hl = nxt['hl']
            elif old[i_head]['it'] == 'BEZIER':
                q0_, r0_, _y, _r1, _q2 = split_at(old[i_head], nxt, P_A)
                a_hr_new, a_hl = q0_, r0_
        g_a = gov(P_A)
        it_a = 'CONSTANT' if (flat or (g_a is not None and g_a['it'] == 'CONSTANT')) else 'LINEAR'
        # the right part: the anchor at old 544 (a key, or the curve's value there) and every later key
        tail = [dict(k_) for k_ in old if k_['x'] >= B_O - 1e-6]
        anchor = None
        if not tail or tail[0]['x'] > B_O + 1e-6:
            g_b = gov(B_O)
            y_b = ev(B_O)
            anchor = dict(x=B_O, y=y_b, hl=(B_O - 1.0, y_b), hr=(B_O + 1.0, y_b), it=g_b['it'] if g_b else 'CONSTANT')
            if g_b is not None and g_b['it'] == 'BEZIER' and tail:
                q0_, r0_, y_s, r1_, q2_ = split_at(g_b, tail[0], B_O)
                anchor.update(y=y_s, hl=r0_, hr=r1_)
                tail[0]['hl'] = q2_
        for i_ in range(len(kps) - 1, (i_head + 1 if i_head is not None else 0) - 1, -1):
            kps.remove(kps[i_], fast=True)
        if a_hr_new is not None:
            kh_ = kps[i_head]
            kh_.handle_left_type = kh_.handle_right_type = 'FREE'
            kh_.handle_right = a_hr_new

        def put(x_, y_, it_, hl_, hr_):
            kp_ = kps.insert(x_, y_, options={'FAST'})
            kp_.interpolation = it_
            kp_.handle_left_type = kp_.handle_right_type = 'FREE'
            kp_.handle_left, kp_.handle_right = hl_, hr_
        put(P_A, y_a, it_a, a_hl, (P_A + 1.0, y_a))
        n_new = 0
        if not flat:
            for i_ in range(n_stretch):
                f_ = P_A + 1 + i_
                g_ = gov(w_old(f_))
                put(f_, samples[i_], 'CONSTANT' if (g_ is not None and g_['it'] == 'CONSTANT') else 'LINEAR',
                    (f_ - 1.0, samples[i_]), (f_ + 1.0, samples[i_]))
                n_new += 1
        if anchor is not None:
            put(anchor['x'] + SHIFT, anchor['y'], anchor['it'], (anchor['hl'][0] + SHIFT, anchor['hl'][1]),
                (anchor['hr'][0] + SHIFT, anchor['hr'][1]))
        for k_ in tail:
            put(k_['x'] + SHIFT, k_['y'], k_['it'], (k_['hl'][0] + SHIFT, k_['hl'][1]), (k_['hr'][0] + SHIFT, k_['hr'][1]))
        fc.update()
        return n_new + 1

    def trim_after(idb, frame):
        """delete every key after `frame` on an object's, light's or material tree's action."""
        ad_ = getattr(idb, 'animation_data', None)
        if ad_ is None or ad_.action is None:
            return
        for fc_t in all_fcurves(ad_.action):
            kps_t = fc_t.keyframe_points
            for i_ in range(len(kps_t) - 1, -1, -1):
                if kps_t[i_].co.x > frame + 1e-6:
                    kps_t.remove(kps_t[i_], fast=True)
            fc_t.update()
    # K6 check: every curve sampled on the old timeline (every 7 frames), compared after the gaps and the re-time at the
    # mapped frames outside the stretch: the state at a new frame must be the old state at the mapped old frame
    # STATUS 96: first the approved film's own gaps, exactly as the approved script made them (the order matters: the
    # exact one sits at the pre-gap frame F_BEAM + 8, then the dodge's hold grows to 26, then the cockpit hold of 36);
    # this leaves the approved film's curves (1,057 frames, crew shot at 544)
    GAP_X_AT, NC_X, ND_G = F_BEAM + 8, 12, ND_A + 8
    open_gap(GAP_B_AT, GAP_B_N)
    open_gap(GAP_A_AT, GAP_A_N)
    open_gap_exact(GAP_X_AT, NC_X)
    open_gap(GAP_D_AT, ND_G)
    open_gap(GAP_C_AT, NK)
    # only then freeze every handle (type FREE, coordinates kept), so no neighbouring segment is ever recomputed when a
    # key is added, moved or removed in the one-pass re-time of the K6 stretch below
    n_frozen = 0
    for act_z in bpy.data.actions:
        for fc_z in all_fcurves(act_z):
            for kp_z in fc_z.keyframe_points:
                if kp_z.handle_left_type != 'FREE' or kp_z.handle_right_type != 'FREE':
                    hl_z, hr_z = tuple(kp_z.handle_left), tuple(kp_z.handle_right)
                    kp_z.handle_left_type = kp_z.handle_right_type = 'FREE'
                    kp_z.handle_left, kp_z.handle_right = hl_z, hr_z
                    n_frozen += 1
    n_ret_c = n_ret_k = 0
    for act_r in bpy.data.actions:
        for fc_r in all_fcurves(act_r):
            k_r = retime_fc(fc_r)
            if k_r:
                n_ret_c += 1
                n_ret_k += k_r
    REPORT.append('STATUS 96 handles frozen: %d keys' % n_frozen)
    REPORT.append('K6 retime: %d curves re-timed over %d region keys; nodes final %s show pre-K1 %s' % (
        n_ret_c, n_ret_k, [int(n_) for n_ in NF_], [int(p_) for p_ in NP_]))
    CK3, BR4, SNAP, GATE2 = [GAP_A_AT + NK + ND + NC + d_ for d_ in (0, 48, 96, GAP_A_N)]     # 688, 736, 784, 800
    SB0 = GAP_B_AT + GAP_A_N + NK + ND + NC                                                  # 869
    GATE3 = SB0 + GAP_B_N                                                                    # 925
    END = LAST + GAP_A_N + GAP_B_N + NK + ND + NC                                            # 962
    C_V2, C_DODGE = [c_ + NK for c_ in (CUT_V2, CUT_DODGE)]
    GUN0 = F_BEAM - 1 + NK + ND_A + 1                  # 491: the gun insert (30 frames), dodge B from 521 (36)
    GUN_N, DB_N, HT_N, SIDE_N = 30, 36, 36, 60
    DB0 = GUN0 + GUN_N                                  # 521: dodge B
    HT0 = DB0 + DB_N                                    # 557: the cockpit shot, to HT1 = 592
    HT1 = HT0 + HT_N - 1
    C_C3 = HT1 + 1                                      # 593: the side view, 60 frames
    C_V3, C_D, C_E = [c_ + NK + ND + NC for c_ in (CUT_V3, CUT_D, CUT_E)]
    assert C_C3 + SIDE_N == C_V3, (C_C3, C_V3)

    # ---- cockpit 2 (353-424), posed on every frame (H1). Hands stay near the controls, no move carries a hand more than
    # 0.35 m, big moves take 8-12 frames with ease in and out, every pose is held at least 4 frames.
    K0 = CUT_CK2
    hint_p = (0.6, 0.5, -0.5)
    p_calm = dict(pel=SIT, tor=(-0.08, 0, 0), head=(-0.4, 0, -0.05), hl=rest_l, hr=top0, cl=0.0, cr=0.0)
    p_flinch = dict(pel=(0.0, 0.19, -0.43), tor=(-0.3, 0, 0), head=(-0.2, 0, 0.75),
                    hl=(rest_l[0], rest_l[1] + 0.03, rest_l[2] + 0.12), hr=(top0[0], top0[1] + 0.03, top0[2] + 0.12),
                    cl=0.2, cr=0.2)
    SWA, SWB = (0.25, -0.55, 1.06), (0.10, -0.60, 1.06)
    p_reach = dict(pel=(0.0, 0.12, -0.43), tor=(-0.1, 0, 0), head=(0.1, 0, 0.15), hl=(0.38, -0.38, 1.0), hr=top0,
                   cl=0.3, cr=1.0)
    p_sw1 = dict(pel=SIT, tor=(0.12, 0, 0.0), head=(0.1, 0, 0.1), hl=SWA, hr=top0, cl=0.6, cr=1.0)
    p_sw2 = dict(pel=SIT, tor=(0.18, 0, 0.05), head=(0.1, 0, 0.12), hl=SWB, hr=top0, cl=0.6, cr=1.0)
    p_back = dict(pel=SIT, tor=(0.2, 0, 0.08), head=(0.05, 0, 0.15), hl=(0.22, -0.52, 1.02), hr=top0, cl=0.3, cr=1.0)
    p_slam = dict(pel=(0.0, -0.04, -0.43), tor=(0.34, 0, 0.3), head=(0.0, 0, 0.35), hl=(0.22, -0.52, 1.02),
                  hr=stick_wrist(0.8), cl=0.3, cr=1.0)

    def th_stick(f):
        return 0.8 * smooth((f - (K0 + 54)) / 12.0)
    pose_track(pilot, [(K0, p_calm), (K0 + 6, p_calm), (K0 + 16, p_flinch), (K0 + 22, p_flinch), (K0 + 32, p_reach),
                       (K0 + 36, p_reach), (K0 + 46, p_sw1), (K0 + 50, p_sw1), (K0 + 54, p_sw2), (K0 + 58, p_sw2),
                       (K0 + 64, p_back), (K0 + 71, p_slam)], K0, K0 + 71, hint=hint_p, sit=True,
               hand_fn=lambda f, side, h: stick_wrist(th_stick(f)) if (side == 'r' and f >= K0 + 54) else h)
    prev_slam = dict(pilot.prev)      # (the cockpit-hit poses of K6 continue from here, however late they are keyed)
    # (the body lean into the slam: the last segment eases tor/head/pel toward p_slam over K0+66..71; the slam itself
    # runs K0+54..66 on the hand and the stick)
    for f_ in range(K0, K0 + 72):
        key(stick, [(f_, {'rotation_euler': (0, th_stick(f_), 0)})])
    key(stick, [(K0 + 72, {'rotation_euler': (0, 0.8, 0)})])
    cam_k = []
    for f_ in range(K0, K0 + 72):
        jj = 0.012 * (1 if f_ > K0 + 4 else 0)
        cam_k.append((f_, {'location': (CK[0] + 0.3 + jj * math.sin(f_ * 2.3), CK[1] - 1.7 + jj * math.sin(f_ * 1.7 + 1),
                                        1.55 + jj * math.sin(f_ * 3.1 + 2))}))
    key(cam_ck2, cam_k)
    key(look_ck2, [(f_, {'location': (CK[0] - 0.05 * (f_ - K0) / 71.0, CK[1] - 0.05 * (f_ - K0) / 71.0,
                                      1.2 - 0.02 * (f_ - K0) / 71.0)}) for f_ in range(K0, K0 + 72)])
    # the red lock lamp and light keep flashing through the longer shot
    show(warn, [(CUT_V2, False)] + [s_ for f_ in range(CUT_V2 + 2, K0 + 72, 6) for s_ in ((f_, True), (f_ + 3, False))]
         + [(K0 + 72, False)], (0.12, 0.06, 0.05))
    light_keys(ck_red, 'ck_lock_light', [(CUT_V2, 70)] + [p_ for f_ in range(CUT_V2 + 2, K0 + 72, 6)
                                                          for p_ in ((f_, 170), (f_ + 3, 70))] + [(K0 + 72, 0)])

    # ---- H4: the dodge is a barrel roll (frames 451-490 of the finished timeline). The pilot's stick goes over to one
    # side (above) and the fleet through the canopy starts to turn in the last frames of cockpit 2
    key(ckb, [(1, {'rotation_euler': (0, 0, 0)}), (K0 + 62, {'rotation_euler': (0, 0, 0)}),
              (K0 + 71, {'rotation_euler': (0, -0.35, 0)}), (K0 + 72, {'rotation_euler': (0, 0, 0)}),
              (LAST + 400, {'rotation_euler': (0, 0, 0)})])
    ROLL_A, ROLL_E = F_JINK + NK, F_BEAM - 1 + NK + ND_A   # 451 .. 490: 39 frames; he then hangs there through the gun insert
    ROLL_R, ROLL_DX, ROLL_DY = 175.0, 190.0, -70.0

    def roll_pose(f):
        """Centre of the hero on a corkscrew round the old flight line (radius 175 m at its widest), leaving the line
        toward -x, going over the top, coming down on the +x side and ending level 190 m to the side; the hull turns
        once about its own long axis (+Y) the same way round. The bow stays on the flight line."""
        # J2: a quarter of a corkscrew, not a full roll. The hero banks 90 degrees at most (never inverted), climbs
        # and curves diagonally off the line of fire (about 180 m at its widest), then eases back so frame 490 is
        # the same place and attitude as before (190 m to the +x side, level).
        u = (f - ROLL_A) / float(ROLL_E - ROLL_A)
        phi = 0.5 * math.pi * math.sin(math.pi * u)
        x = ROLL_DX * smooth(u)
        z = 150.0 * math.sin(math.pi * u)
        y = LOCK.y + ROLL_DY * (0.5 * u + 0.5 * smooth(u))
        return (x, y, z), phi
    for f_ in range(ROLL_A, ROLL_E):
        (rx_, ry_, rz_), phi_ = roll_pose(f_)
        key(hero, [(f_, {'location': (rx_, ry_, rz_), 'rotation_euler': (0, phi_, 0)})])
    for f_ in (ROLL_E,):      # K6: from here he flies on with the (re-timed) old path
        key(hero, [(f_, {'location': (190.0, LOCK.y + ROLL_DY, 0.0), 'rotation_euler': (0, 0.0, 0)})])
    for fc_h in all_fcurves(hero.animation_data.action):
        for kp in fc_h.keyframe_points:
            if ROLL_A - 0.5 <= kp.co.x <= ROLL_E + 0.5:
                kp.interpolation = 'BEZIER'
                kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
        fc_h.update()
    hero.animation_data.action.name = 'hero_flight_action'
    for f_ in range(ROLL_A, ROLL_E + 1, 4):
        xs_ = [ev_(hero, 'location', k_, f_) for k_ in range(3)]
        xn_ = [ev_(hero, 'location', k_, f_ + 1) for k_ in range(3)]
        vel_ = Vector((xn_[0] - xs_[0], xn_[1] - xs_[1], xn_[2] - xs_[2]))
        REPORT.append('H4 f%d: roll %.0f deg, %.0f m from the old flight line (x %.0f, z %.0f), y %.0f, '
                      'path heading %.0f deg off the bow' % (
                          f_, math.degrees(ev_(hero, 'rotation_euler', 1, f_)), math.hypot(xs_[0], xs_[2]),
                          xs_[0], xs_[2], xs_[1], math.degrees(vel_.angle(Vector((0, -1, 0)))) if vel_.length > 1e-6 else 0.0))
    for f_ in (ROLL_E - 1, ROLL_E, ROLL_E + 1):
        REPORT.append('J2 f%d: loc %s rot %s' % (f_, tuple(round(ev_(hero, 'location', k_, f_), 3) for k_ in range(3)),
                                                 tuple(round(ev_(hero, 'rotation_euler', k_, f_), 4) for k_ in range(3))))
    pts_dg, pts_ldg = [], []
    trim_after(cam_dg, ROLL_E)
    trim_after(look_dg, ROLL_E)
    for f_ in list(range(C_DODGE, ROLL_E, 5)) + [ROLL_E, DB0, DB0 + DB_N - 1]:
        # K6: the same drift carries on into dodge B (521-556), with a slow push toward the beam
        u_ = (f_ - C_DODGE) / float(ROLL_E - C_DODGE) if f_ <= ROLL_E else 1.0 + (f_ - ROLL_E) / 90.0
        push_ = 0.10 * smooth((f_ - DB0) / float(DB_N - 1)) if f_ >= DB0 else 0.0
        cp_ = Vector((-250 + 30 * u_, -180 - 30 * u_, 340 - 20 * u_))
        lp_ = Vector((70 + 10 * u_, -830 - 10 * u_, 50))
        pts_dg.append((f_, {'location': tuple(cp_.lerp(lp_, push_))}))
        pts_ldg.append((f_, {'location': tuple(lp_)}))
    key(cam_dg, pts_dg)
    key(look_dg, pts_ldg)

    # ================= K1: easing the cut from the dodge to the beam =================
    # (a) the targeting line: once he has left it, it stays on the place he left and turns solid, one thin steady line
    # from the muzzle through that place and on to the escorts, steady by 470, held to the beam
    for nm_k, mat_k, rr_k in (('lock_line_glow', g_dash, DOT_R), ('lock_line_core', m_dash, DOT_CORE_R)):
        ln_k = fx(nm_k, 'beam', mat_k, tuple(MUZZLE), rot=lrot, top=1.0)
        pts_k1 = [(1, {'scale': TINY}), (461, {'scale': TINY})]
        for f_ in range(462, 471):
            s_ = smooth((f_ - 461) / 9.0)
            pts_k1.append((f_, {'scale': (rr_k, 60.0 + (BL - 60.0) * s_, rr_k)}))
        # K4a: in the gun insert (491-498) the line is seen from close by, so it is a hair there (a faint red thread)
        hair_k = 0.02 if nm_k == 'lock_line_glow' else 0.01
        pts_k1 += [(GUN0 - 1, {'scale': (rr_k, BL, rr_k)}), (GUN0, {'scale': (hair_k, BL, hair_k)}),
                   (DB0 - 1, {'scale': (hair_k, BL, hair_k)}), (DB0, {'scale': TINY}), (END, {'scale': TINY})]
        key(ln_k, pts_k1)
    # (b) the charge ball pulses faster over the last half second of the dodge, then the gun insert (491-498): the ball
    # collapses, the rays pull in, a dark beat, a white-hot point, the flash
    def ball_k(f):
        if f <= 477:
            return 9.0 * (1 + 0.10 * math.sin(math.tau * (f - 472) / 6.0))
        return 9.0 * (1 + 0.14 * math.sin(math.tau * (f - 478) / 4.0))
    # K6: the gun insert is 30 frames (491-520): the rays close in over 14 (491-504), the mouth goes dark and holds for 6
    # (505-510), a white-hot point at 511, then the ball flares and the beam leaves over the last 10 (511-520)
    def coll_k(f):
        if f <= 504:
            return 9.0 - 7.5 * smooth((f - 490) / 14.0)          # 9 m down to 1.5 m
        if f <= 510:
            return 0.3
        if f == 511:
            return 1.8
        return 1.8 + 5.4 * smooth((f - 511) / 8.0)                # the flare: 7 m by 519 (no white-out)
    trim_after(charge, 490)
    trim_after(charge_core, 490)
    pts_ball = [(f_, coll_k(f_)) for f_ in range(491, 520)] + [(520, 7.4), (524, 6.0), (528, 3.0), (534, 0.0)]
    grow(charge, [(f_, ball_k(f_)) for f_ in range(472, 491)] + pts_ball)
    grow(charge_core, [(f_, 0.4 * ball_k(f_)) for f_ in range(472, 491)] + [(f_, 0.4 * s_) for f_, s_ in pts_ball])
    for i_r in range(7):
        ang_r = i_r * math.tau / 7
        rim_r = Vector((17.0 * math.cos(ang_r), 0.0, 17.0 * math.sin(ang_r)))
        d_r = Vector((0.0, 40.0, 0.0)) - rim_r
        full_r = (0.9, d_r.length, 0.9)
        pts_r = [(472, {'location': tuple(rim_r), 'scale': full_r}), (490, {'location': tuple(rim_r), 'scale': full_r})]
        for f_ in range(491, 505):
            t_ = smooth((f_ - 490) / 14.0)
            pts_r.append((f_, {'location': tuple(rim_r + d_r * t_), 'scale': (0.9, max(d_r.length * (1 - t_), 0.05), 0.9)}))
        pts_r += [(f_, {'location': tuple(rim_r + d_r), 'scale': TINY}) for f_ in (505, DB0)]
        pts_r.append((DB0 + 1, {'location': tuple(rim_r)}))
        ray_o = bpy.data.objects['charge_ray_%d' % i_r]
        trim_after(ray_o, 490)
        key(ray_o, pts_r)
    trim_after(charge_light, 490)
    light_keys(charge_light, 'flagship_charge_light',
               [(f_, 1e6 * ball_k(f_) / 9.0) for f_ in range(472, 491)]
               + [(f_, 1e6 * coll_k(f_) / 9.0) for f_ in range(491, 505)]
               + [(505, 0), (510, 0), (511, 4e5), (515, 6e5), (519, 8e5), (521, 1.5e6), (525, 2e6), (531, 0)])
    # K4b: the dark beat (505-510): the muzzle light is off and the mouth (the red plug) falls to a dull dark red, about a
    # tenth of what the light gave it; 511 it surges back with the light
    bs_plug = bpy.data.materials['aperture_plug_red'].node_tree.nodes['Principled BSDF']
    bs_plug.inputs['Emission Color'].default_value = (1.0, 0.03, 0.015, 1)
    trim_after(bpy.data.materials['aperture_plug_red'].node_tree, 490)
    for f_, v_ in ((1, 0.03), (504, 0.03), (505, 0.004), (510, 0.004), (511, 0.03), (END, 0.03)):
        bs_plug.inputs['Emission Strength'].default_value = v_
        bs_plug.inputs['Emission Strength'].keyframe_insert('default_value', frame=f_)
    # T1: the lit gaps and the emitter lenses follow the same envelope: charged, dark through the hold (505-510), back at 511
    g_plug = bpy.data.materials['aperture_plug_red'].node_tree.nodes['mouth_gain'].outputs[0]
    m_len = bpy.data.materials['gun_emitter_lens'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f_, k_ in ((1, 1.0), (504, 1.0), (505, 0.08), (512, 0.08), (518, 0.9), (END, 1.0)):
        g_plug.default_value = k_
        g_plug.keyframe_insert('default_value', frame=f_)
        m_len.default_value = 8.0 * k_
        m_len.keyframe_insert('default_value', frame=f_)
    for f_, k_ in ((1, 1.0), (504, 1.0), (505, 0.1), (512, 0.1), (518, 1.0), (END, 1.0)):
        bs_plug.inputs['Base Color'].default_value = (0.05 * k_, 0.002 * k_, 0.001 * k_, 1)   # T1: darker metal under the light
        bs_plug.inputs['Base Color'].keyframe_insert('default_value', frame=f_)
    # the gun insert's camera: close on the aperture, a little off the axis, a slow push in
    look_gi = empty('look_gun_insert', tuple(MUZZLE + ldn * 32.0))
    cam_gi = camera('cam_gun_insert', 50, tuple(MUZZLE + ldn * 100.0 + Vector((-26, 0, 13))), look_gi)
    key(cam_gi, [(GUN0, {'location': tuple(MUZZLE + ldn * 100.0 + Vector((-26, 0, 13)))}),
                 (GUN0 + GUN_N - 1, {'location': tuple(MUZZLE + ldn * 82.0 + Vector((-21, 0, 10)))})])
    # a full-frame flash card for a camera: a soft white centre going to red at the edges, its opacity keyed per frame
    def flash_card(name, cam, lens, amts, last, warm=False):
        mat_f, nt_f, out_f = tree(name)
        mat_f.diffuse_color = (1.0, 0.3, 0.2, 1)
        co_f = nt_f.nodes.new('ShaderNodeTexCoord')
        sp_f = nt_f.nodes.new('ShaderNodeSeparateXYZ')
        cb_f = nt_f.nodes.new('ShaderNodeCombineXYZ')
        sb_f = nt_f.nodes.new('ShaderNodeVectorMath')
        sb_f.operation = 'SUBTRACT'
        sb_f.inputs[1].default_value = (0.5, 0.5, 0.0)
        ln_f = nt_f.nodes.new('ShaderNodeVectorMath')
        ln_f.operation = 'LENGTH'
        sc_f = nt_f.nodes.new('ShaderNodeMath')
        sc_f.operation, sc_f.use_clamp = 'MULTIPLY', True
        sc_f.inputs[1].default_value = 1.5
        rp_f = nt_f.nodes.new('ShaderNodeValToRGB')
        rp_f.color_ramp.elements[0].position, rp_f.color_ramp.elements[0].color = 0.0, (1.0, 0.97, 0.92, 1)
        rp_f.color_ramp.elements[1].position, rp_f.color_ramp.elements[1].color = 1.0, (0.45, 0.0, 0.0, 1)
        rp_f.color_ramp.elements.new(0.35).color = (1.0, 0.8, 0.55, 1)
        rp_f.color_ramp.elements.new(0.65).color = (1.0, 0.1, 0.03, 1)
        if warm:     # K4c: red-orange, the colour of the beam's light; K6e: a smooth falloff, no dark stop, so no rings
            rp_f.color_ramp.elements[0].color = (1.0, 0.55, 0.25, 1)
            rp_f.color_ramp.elements[1].color = (1.0, 0.42, 0.16, 1)
            rp_f.color_ramp.elements[2].color = (0.9, 0.28, 0.09, 1)
            rp_f.color_ramp.elements[3].color = (0.7, 0.14, 0.04, 1)
        em_f = nt_f.nodes.new('ShaderNodeEmission')
        em_f.inputs['Strength'].default_value = 6.0
        tr_f = nt_f.nodes.new('ShaderNodeBsdfTransparent')
        mx_f = nt_f.nodes.new('ShaderNodeMixShader')
        amt_f = nt_f.nodes.new('ShaderNodeValue')
        for a_f, b_f in ((co_f.outputs['Generated'], sp_f.inputs[0]), (sp_f.outputs['X'], cb_f.inputs['X']),
                         (sp_f.outputs['Y'], cb_f.inputs['Y']), (cb_f.outputs[0], sb_f.inputs[0]),
                         (sb_f.outputs[0], ln_f.inputs[0]), (ln_f.outputs['Value'], sc_f.inputs[0]),
                         (sc_f.outputs[0], rp_f.inputs['Fac']), (rp_f.outputs['Color'], em_f.inputs['Color']),
                         (tr_f.outputs[0], mx_f.inputs[1]), (em_f.outputs[0], mx_f.inputs[2]),
                         (amt_f.outputs[0], mx_f.inputs[0]), (mx_f.outputs[0], out_f.inputs['Surface'])):
            nt_f.links.new(a_f, b_f)
        d_f = 0.6
        w_f = 1.4 * d_f * 36.0 / lens
        fx(name, 'box', mat_f, (0, 0, -d_f), cam, scale=(w_f, w_f * 9.0 / 16.0, 0.004))
        first_f = min(amts)
        for f_f in [1] + list(range(first_f - 1, last + 2)) + [END]:
            amt_f.outputs[0].default_value = amts.get(f_f, 0.0)
            amt_f.outputs[0].keyframe_insert('default_value', frame=f_f)
    # (c) K6: the beam leaves the muzzle over the last ten frames of the gun insert (511-519: it grows along the line, one
    # width all the way), is full length when dodge B (521-556) opens, burns through the cockpit shot and the first
    # half of the side view, and retracts about 36 frames into the side view
    BEAM_OFF = C_C3 + 36
    for nm_b, r_b in (('flagship_beam_core', BEAM_CORE_R), ('flagship_beam', BEAM_R)):
        bo_ = bpy.data.objects[nm_b]
        bo_.animation_data_clear()
        pts_b = [(1, {'scale': TINY}), (GUN0 + 20, {'scale': TINY})]
        for f_ in range(GUN0 + 21, GUN0 + 29):
            pts_b.append((f_, {'scale': (r_b, max(BL * smooth((f_ - (GUN0 + 20)) / 8.0), 1.0), r_b)}))
        pts_b += [(BEAM_OFF, {'scale': (r_b, BL, r_b)}), (BEAM_OFF + 5, {'scale': (r_b, 80, r_b)}),
                  (BEAM_OFF + 6, {'scale': TINY}), (END, {'scale': TINY})]
        key(bo_, pts_b)
        # gun close-up only (frames GUN0+19 .. GUN0+30): the beam is seen from a few metres, so its emission is cut to
        # about a quarter, back to full at the cut to dodge B
        for mat_b in {s_.material for c_b in bo_.children for s_ in c_b.material_slots if s_.material}:
            nd_b = mat_b.node_tree.nodes.get('gain')
            if nd_b is None:
                continue
            sin_b = nd_b.outputs[0]
            for f_b, m_b in ((1, 1.0), (GUN0 + 19, 1.0), (GUN0 + 21, 0.12), (GUN0 + 29, 0.12), (GUN0 + 30, 1.0),
                             (END, 1.0)):
                sin_b.default_value = m_b
                sin_b.keyframe_insert('default_value', frame=f_b)
            sin_b.default_value = 1.0
    for k_ in range(3):
        bld_ = bpy.data.lights['beam_light_%d' % k_]
        bld_.animation_data_clear()
        light_keys(bld_, 'beam_light_%d' % k_, [(1, 0), (GUN0 + 20, 0), (GUN0 + 28, 1.5e6), (DB0 + 3, 4.5e7), (BEAM_OFF, 4.5e7),
                                                (BEAM_OFF + 5, 0), (END, 0)])
    mf_ = bpy.data.objects['flagship_muzzle_flash']
    mf_.animation_data_clear()
    grow(mf_, [(1, 0), (GUN0 + 21, 0), (GUN0 + 24, 0.5), (GUN0 + 27, 0.8), (GUN0 + 28, 1.0), (DB0 + 3, 14), (DB0 + 7, 8),
               (DB0 + 12, 3), (DB0 + 18, 0)])
    # (d) the cockpit shot (507-518): the red light sweeps over the pilot, front to back, and stays as a rim; he turns
    # his head toward it and pulls back a little, looks forward again by 516; it swells to a red-white flash
    p_hit_a = dict(pel=(0.0, -0.04, -0.43), tor=(0.34, 0, 0.3), head=(0.0, 0, 0.35), hl=(0.22, -0.44, 1.0),
                   hr=stick_wrist(0.8), cl=0.3, cr=1.0)
    # K3: smaller body moves spread over more frames, so the left arm (a fixed hand target) never steps over 0.2 rad
    p_hit_b = dict(pel=(0.0, 0.03, -0.43), tor=(0.28, 0, 0.26), head=(-0.08, 0, 0.8), hl=(0.22, -0.44, 1.0),
                   hr=stick_wrist(0.8), cl=0.3, cr=1.0)
    p_hit_c = dict(pel=(0.0, 0.01, -0.43), tor=(0.31, 0, 0.28), head=(-0.04, 0, 0.1), hl=(0.22, -0.44, 1.0),
                   hr=stick_wrist(0.8), cl=0.3, cr=1.0)
    # (the pilot's poses for this shot are keyed after cockpit 3 below: that block is laid in the approved film's frames
    # and re-timed with the pilot's other keys, and the hit poses are written over the result)
    hit_red = point_light('ck_hit_red', (1.0, 0.04, 0.02), (1.3, -2.6, 1.8), ck, 0.12)
    # K6d: the beam's red sweeps across him over the first 20 frames and stays as a rim; only the last frames carry the
    # flash of the escort's death
    key(bpy.data.objects['ck_hit_red'], [(HT0, {'location': (1.3, -2.6, 1.8)}), (HT0 + 20, {'location': (1.1, 1.0, 1.8)}),
                                         (HT1, {'location': (1.1, 1.0, 1.8)})])
    light_keys(hit_red, 'ck_hit_red', [(1, 0), (HT0 - 1, 0), (HT0, 400), (HT0 + 3, 1400)]
               + [(f_, 1400) for f_ in range(HT0 + 5, HT1 - 7, 4)]
               + [(HT1 - 7, 2000), (HT1 - 4, 3000), (HT1 - 2, 3500), (HT1, 20000), (HT1 + 1, 0), (END, 0)])
    look_hit = empty('look_ck_hit', (CK[0], CK[1] - 0.05, 1.3))
    cam_hit = camera('cam_ck_hit', 50, (CK[0] + 0.7, CK[1] - 1.55, 1.5), look_hit)
    key(cam_hit, [(f_, {'location': (CK[0] + 0.7 - 0.15 * (f_ - HT0) / float(HT_N - 1) + 0.012 * math.sin(f_ * 2.3),
                                     CK[1] - 1.55 + 0.22 * (f_ - HT0) / float(HT_N - 1) + 0.012 * math.sin(f_ * 1.7 + 1),
                                     1.5 - 0.06 * (f_ - HT0) / float(HT_N - 1) + 0.012 * math.sin(f_ * 3.1 + 2))})
                  for f_ in range(HT0, HT1 + 1)])
    # K6e: one peak frame at the cut (the cockpit's last frame) that decays over the first three frames of the explosion
    # shot, red-orange, no ring pattern
    flash_card('k1_flash_cockpit', cam_hit, 50, {HT1 - 2: 0.08, HT1 - 1: 0.25, HT1: 1.0}, HT1, warm=True)
    flash_card('k1_flash_side', cam_c3, 24, {C_C3: 0.5, C_C3 + 1: 0.04, C_C3 + 2: 0.012}, C_C3 + 2, warm=True)

    # ---- cockpit 3 (614-661): the pilot, angry and set on it, told by the body (the visor is closed)
    lever = joint('ck_charge_lever', ck, (0.45, -0.45, 0.78))
    part('ck_lever_shaft', 'rbox', m_stickm, lever, (0, 0, 0.12), (0.022, 0.022, 0.26), bev=0.3)
    part('ck_lever_grip', 'rbox', m_ck_blue, lever, (0, 0, 0.27), (0.045, 0.05, 0.12), bev=0.3)
    part('ck_lever_base', 'rbox', m_ck_dark, lever, (0, 0, 0.0), (0.1, 0.1, 0.04), bev=0.3)

    def lever_tip(th):
        return (0.45, -0.45 - 0.27 * math.sin(th), 0.78 + 0.27 * math.cos(th))
    key(lever, [(1, {'rotation_euler': (-0.5, 0, 0)}), (CK3 + 6, {'rotation_euler': (-0.5, 0, 0)})]
        + [(f_l, {'rotation_euler': (-0.5 + 1.1 * smooth((f_l - (CK3 + 6)) / 10.0), 0, 0)}) for f_l in range(CK3 + 7, CK3 + 17)]
        + [(END, {'rotation_euler': (0.6, 0, 0)})])
    r_stick = stick_wrist(0.8)
    # STATUS 96: the pilot's cockpit-3 poses are keyed in the approved film's frames (CK3o, BR4o: 109 earlier), then
    # re-timed with the rest of the world, so the long slow segments before and after K6's stretch are the approved ones
    CK3o, BR4o = CK3 - SHIFT, BR4 - SHIFT
    # (the approved film's own pilot poses in its cockpit shot, 507-518, which shape the slow segments either side)
    HT0o, HT1o = 507, 518
    pose_track(pilot, [(HT0o, p_hit_a), (HT0o + 5, p_hit_b), (HT0o + 7, p_hit_b), (HT0o + 10, p_hit_c), (HT1o, p_hit_c)],
               HT0o, HT1o, hint=hint_p, sit=True,
               hand_fn=lambda f, side, h: stick_wrist(0.8) if side == 'r' else h)
    P_(CK3o - 1, pel=SIT, tor=(0.34, 0, 0.3), head=(0.0, 0, 0.35), hand_r=r_stick, hand_l=(0.3, -0.45, 0.98), curl_r=1.0,
       sit=True)
    # item C + H1: lean from the hips about 15 degrees with hunched shoulders, the visor kept facing the camera; the
    # fist closes on the lever over 6 frames and shoves it forward over 10, posed on every frame
    th_lev = lambda f: -0.5 + 1.1 * smooth((f - (CK3o + 6)) / 10.0)
    c_k = lambda pel, tor, head, th, cl: dict(pel=pel, tor=tor, head=head, hl=lever_tip(th), hr=r_stick, cl=cl, cr=1.0)
    pose_track(pilot, [(CK3o, c_k(SIT, (0.12, 0, 0.0), (0.18, 0, 0.0), -0.5, 0.3)),
                       (CK3o + 6, c_k((0.0, 0.0, -0.43), (0.2, 0, 0.0), (0.0, 0, 0.0), -0.5, 1.0)),
                       (CK3o + 16, c_k((0.0, -0.05, -0.43), (0.27, 0, 0.05), (-0.08, 0, 0.0), 0.6, 1.0)),
                       (CK3o + 17, c_k((0.0, -0.05, -0.43), (0.27, 0, 0.05), (-0.08, 0, 0.0), 0.6, 1.0))],
               CK3o, CK3o + 17, hint=(0.6, 0.5, -0.5), sit=True,
               hand_fn=lambda f, side, h: lever_tip(th_lev(f)) if side == 'l' else h)
    for f_ in range(CK3o + 18, BR4o, 2):       # a small steady tremor, no flinch, no looking round
        u_ = (f_ - CK3o - 18) / 30.0
        P_(f_, pel=(0.0, -0.05 - 0.03 * u_, -0.43), tor=(0.27 + 0.02 * u_ + 0.012 * math.sin(f_ * 2.1), 0, 0.05),
           head=(-0.08 + 0.012 * math.sin(f_ * 2.7 + 1), 0, 0.015 * math.sin(f_ * 3.3)), hand_r=r_stick,
           hand_l=lever_tip(0.6), curl_r=1.0, curl_l=1.0, sit=True)
    seen_a = set()
    for jo_ in pilot.j.values():
        ad_j = jo_.animation_data
        if ad_j is None or ad_j.action is None or ad_j.action.name in seen_a:
            continue
        seen_a.add(ad_j.action.name)
        for fc_j in all_fcurves(ad_j.action):
            for kp_j in fc_j.keyframe_points:
                if kp_j.handle_left_type != 'FREE' or kp_j.handle_right_type != 'FREE':
                    hl_j, hr_j = tuple(kp_j.handle_left), tuple(kp_j.handle_right)
                    kp_j.handle_left_type = kp_j.handle_right_type = 'FREE'
                    kp_j.handle_left, kp_j.handle_right = hl_j, hr_j
            retime_fc(fc_j)
    # K6d: the cockpit shot's poses (557-592), written over the re-timed pilot
    pilot.prev = prev_slam
    pose_track(pilot, [(HT0, p_hit_a), (HT0 + 14, p_hit_b), (HT0 + 20, p_hit_b), (HT0 + 28, p_hit_c), (HT1, p_hit_c)],
               HT0, HT1, hint=hint_p, sit=True,
               hand_fn=lambda f, side, h: stick_wrist(0.8) if side == 'r' else h)
    puls = lambda f: 1.0 + 0.08 * math.sin(math.tau * (f - (CK3 - 1)) / 24.0)
    ramp_ = lambda f, a, b: smooth((f - a) / float(b - a))
    glow3 = point_light('ck3_gun_glow', (0.5, 0.75, 1.0), (0.0, -0.75, 1.5), ck, 0.2)       # the railgun charging
    # J5d: the held charge's blue light on the pilot and canopy frame, pulsing with the gun's slow pulse
    light_keys(glow3, 'ck3_gun_glow', [(1, 0), (CK3 - 1, 0)] + [(f_j, (90 + 160 * ramp_(f_j, CK3, CK3 + 24)) * puls(f_j))
                                                              for f_j in range(CK3, BR4 - 1, 6)] + [(BR4 - 1, 250), (BR4, 0), (END, 0)])
    red3 = point_light('ck3_fleet_red', (1.0, 0.1, 0.05), (0.35, -1.25, 1.6), ck, 0.3)       # the red fleet in the visor
    light_keys(red3, 'ck3_fleet_red', ((1, 0), (CK3 - 1, 0), (CK3, 55), (BR4 - 1, 55), (BR4, 0), (END, 0)))
    look_ck3 = empty('look_ck3', (CK[0], CK[1] + 0.05, 1.28))
    cam_ck3 = camera('cam_ck3_pilot_resolve', 50, (CK[0] + 0.8, CK[1] - 1.6, 1.34), look_ck3)
    key(cam_ck3, [(CK3, {'location': (CK[0] + 0.8, CK[1] - 1.6, 1.34)}),
                  (BR4 - 1, {'location': (CK[0] + 0.55, CK[1] - 1.2, 1.3)})])
    key(look_ck3, [(CK3, {'location': (CK[0], CK[1] - 0.05, 1.22)}),
                   (CK3 + 9, {'location': (CK[0] - 0.02, CK[1] - 0.2, 1.08)}),
                   (BR4 - 1, {'location': (CK[0] - 0.03, CK[1] - 0.28, 1.05)})])

    # ---- J5: the hero's charge, re-keyed in finished-timeline frames (the old keys rode the 30 s clock and were spread
    # over 596-920). Bar from 600 (full length by 640), muzzle ball from 612 (>= 9 m by 655, full by 667), light full by
    # 667; from 667 to the end everything holds at full size with a slow +-8 % pulse (period 24 frames). Never fires.
    for ob_j in (bar, barc, glow, glow_core):
        ob_j.animation_data_clear()
    rail_light.animation_data_clear()      # (point_light returns the light data block)
    C_FULL = CK3 - 1                       # 687
    JB = 600 + SH                          # K1: the whole charge sequence rides 20 frames later (620)
    # J6: the charge is light INSIDE the gun slot (between the rails, x +-1.0, rail tops at dk-0.7), not a rod over the
    # ship. The old straight tubes are parked at zero size; the slot is lit by short segments that follow dk(y) and
    # sit 1.4 m below the rail tops, plus point lights down the trench.
    DKP = [(-101, 3.5), (-60, 6.5), (-20, 9.0), (40, 10.0), (92, 10.5), (115, 10.5)]

    def dk_(y):
        if y <= DKP[0][0]:
            return DKP[0][1]
        for (y0_, v0_), (y1_, v1_) in zip(DKP, DKP[1:]):
            if y <= y1_:
                return v0_ + (v1_ - v0_) * (y - y0_) / (y1_ - y0_)
        return DKP[-1][1]
    SLOT_D = 2.6                           # axis of the slot glow below the deck line (top = 2.6 - r_ below dk, rails end at 0.7)
    for ob_j in (bar, barc):
        ob_j.scale = TINY
    m_slot_g = bar.children[0].data.materials[0]
    m_slot_c = barc.children[0].data.materials[0]
    Y_ST, Y_BW = 88.0, -100.0              # stern end and bow end of the charge in the slot
    segs_ = [(-100.0, -60.0), (-60.0, -20.0), (-20.0, 40.0), (40.0, 88.0)]
    slot_ = []
    for k_s, (ya_, yb_) in enumerate(segs_):          # ya_ bow end, yb_ stern end; grows from the stern toward the bow
        za_, zb_ = dk_(ya_) - SLOT_D, dk_(yb_) - SLOT_D
        ang_ = math.atan2(zb_ - za_, yb_ - ya_)
        len_ = math.hypot(yb_ - ya_, zb_ - za_)
        t_a = JB + 40.0 * (Y_ST - yb_) / (Y_ST - Y_BW)
        t_b = JB + 40.0 * (Y_ST - ya_) / (Y_ST - Y_BW)
        for nm_s, m_s, rr_s in (('slot_glow', m_slot_g, 0.42), ('slot_core', m_slot_c, 0.15)):
            sg = fx('charge_%s_%d' % (nm_s, k_s), 'beam', m_s, (0, yb_, zb_), hero, rot=(-ang_, 0, math.pi))   # J7: -ang_ (the half turn about z flips the tilt)
            pts_s = [(1, {'scale': TINY}), (C_E, {'scale': TINY}), (int(t_a), {'scale': TINY})]
            for f_s in range(int(t_a) + 1, int(t_b) + 4, 2):
                g_s = max(0.0, min(1.0, (f_s - t_a) / max(t_b - t_a, 1.0)))
                pts_s.append((f_s, {'scale': (rr_s * (0.5 + 0.5 * g_s), max(len_ * g_s, 0.02), rr_s * (0.5 + 0.5 * g_s))}))
            for f_s in list(range(max(C_FULL, int(t_b) + 6), END + 1, 6)) + [END]:
                pts_s.append((f_s, {'scale': (rr_s * puls(f_s), len_, rr_s * puls(f_s))}))
            key(sg, pts_s)
    # a row of small blue point lights in the gaps between the capacitor drums, stern to bow as it charges
    for k_l, yl_ in enumerate((58.0, 40.0, 22.0, 4.0, -14.0, -32.0, -50.0, -70.0, -90.0)):
        zl_ = dk_(yl_) - 2.0
        ld_ = point_light('slot_light_%d' % k_l, (0.45, 0.7, 1.0), (0.0, yl_, zl_), hero, 0.15)
        t_l = JB + 40.0 * (Y_ST - yl_) / (Y_ST - Y_BW)
        light_keys(ld_, 'slot_light_%d' % k_l, [(1, 0), (int(t_l), 0)]
                   + [(f_l, 1500.0 * ramp_(f_l, t_l, t_l + 12)) for f_l in range(int(t_l) + 2, C_FULL, 4)]
                   + [(f_l, 1500.0 * puls(f_l)) for f_l in list(range(C_FULL, END + 1, 6)) + [END]])
    glow_core.children[0].data.materials[0] = mk('charge_ball_core', (0.92, 0.97, 1.0, 1), emit=250)   # white-hot centre
    for ob_j, top_ in ((glow, 11.0), (glow_core, 4.6)):
        ob_j.location = (0.0, -105.5, dk_(-101.0) - 2.7)      # J6: on the gun's own axis, at the muzzle, between the rails
        pts_j = [(1, {'scale': (0.001,) * 3}), (JB + 11, {'scale': (0.001,) * 3})]
        for f_j in range(JB + 12, C_FULL, 4):
            s_ = ramp_(f_j, JB + 12, C_FULL)
            pts_j.append((f_j, {'scale': (max(top_ * (0.05 + 0.95 * s_ * s_ ** 0.0), 0.001) * (1.0 + 0.06 * math.sin((f_j - SHIFT) * 1.7)),) * 3}))
        for f_j in list(range(C_FULL, END + 1, 6)) + [END]:
            pts_j.append((f_j, {'scale': (top_ * puls(f_j),) * 3}))
        key(ob_j, pts_j)
    light_keys(rail_light, 'railgun_light', [(1, 0), (JB - 1, 0)] + [(f_j, 7e6 * ramp_(f_j, JB, C_FULL) ** 1.5) for f_j in range(JB + 4, C_FULL, 4)]
               + [(f_j, 7e6 * puls(f_j)) for f_j in list(range(C_FULL, END + 1, 6)) + [END]])
    # pulses of light run stern to bow along the bar, faster as the charge builds (the flagship's dashes, in blue)
    m_pulse = mk('charge_pulse', (0.75, 0.9, 1.0, 1), emit=120)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    f_p, per_p, n_p = JB + 2, 20.0, 0
    while f_p < C_FULL - 6:
        life_p = 12
        pu = fx('charge_pulse_%d' % n_p, 'beam', m_pulse, (0, Y_ST, dk_(Y_ST) - SLOT_D), hero, rot=(0, 0, math.pi))
        pts_u = [(1, {'scale': TINY, 'location': (0, Y_ST, dk_(Y_ST) - SLOT_D)}),
                 (f_p - 1, {'scale': TINY, 'location': (0, Y_ST, dk_(Y_ST) - SLOT_D)})]
        for k_u in range(life_p + 1):       # a short bright dash that rides down the slot, following the deck line
            y_u = Y_ST + (Y_BW + 12.0 - Y_ST) * k_u / float(life_p)
            pts_u.append((f_p + k_u, {'scale': (0.5, 10.0, 0.5), 'location': (0, y_u, dk_(y_u) - SLOT_D),
                                      'rotation_euler': (-math.atan2(dk_(y_u + 5.0) - dk_(y_u - 5.0), 10.0), 0, math.pi)}))
        pts_u.append((f_p + life_p + 1, {'scale': TINY, 'location': (0, Y_BW + 12.0, dk_(Y_BW + 12.0) - SLOT_D)}))
        pts_u.append((END, {'scale': TINY, 'location': (0, Y_BW + 12.0, dk_(Y_BW + 12.0) - SLOT_D)}))
        key(pu, pts_u)
        f_p += max(5, int(per_p))
        per_p *= 0.82
        n_p += 1
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'BEZIER'
    # camera E: the glide along the spine, then (from ~640) it settles near the bow looking past it, so the charged ball
    # is large in the frame with the flagship beyond it
    for ob_j in (cam_e, look_e):
        ob_j.animation_data_clear()
    pts_e2, pts_le2 = [], []
    for f in list(range(C_E, CK3, 4)) + [CK3 - 1]:
        t = ft(f - (NK + ND + NC))
        u = smooth((t - 22.6) / 3)
        w = (t - 22.5) / 3.1
        far = Vector((480 - 60 * w, -720 - 80 * w, 115 - 15 * w))
        near = hero_world((-48, -8, 36), t)
        hero_p = hero_world((0, 0, 0), t)
        cp_ = far.lerp(near, u)
        ap_e = (hero_p + Vector((-60, -220, 20))).lerp(hero_world((0, -70, 3), t), u)
        v_ = smooth((f - (JB + 36)) / 30.0)
        ball_w = hero_world((0, -90, 1.6), t)
        cp_ = cp_.lerp(hero_world((-34, -25, 14), t), v_)
        ap_e = ap_e.lerp(ball_w + (Vector(FLAG) - ball_w) * 0.2, v_)
        pts_e2.append((f, {'location': tuple(cp_)}))
        pts_le2.append((f, {'location': tuple(ap_e)}))
    key(cam_e, pts_e2)
    key(look_e, pts_le2)

    # ---- bridge 4 (662-709): the commander, overconfident: arms wide, then "come on then" with one glove
    m_hero_blue = mk('br_hero_blue', (0.1, 0.4, 1.0, 1), emit=40)
    part('br_hero_light', 'sphere', m_hero_blue, br, (-58.0, 160.0, 40.0), (1.5, 1.5, 1.5))   # the hero's blue glow
    # J4: the preview-3 gesture is back: arms wide (0.82 m), palm-up glove 0.62 m forward, fingers curl toward him twice
    VW = {'l': (0.82, -0.1, 1.62), 'r': (-0.82, -0.1, 1.62)}
    V_(BR4 - 1, head=(0.1, 0, 0.0), tor=(0.08, 0, 0), hand_l=VB['l'], hand_r=VB['r'], curl_r=0.8,
       hint=(0.5, 0.6, -0.6))
    hint_b = (0.0, 0.2, -1.0)
    # J8: the beckon needs the preview-3 ROLL of the right forearm (palm up, the finger hinge across his body, so the
    # fingers curl UP and back toward his face instead of swinging sideways); blended in while the arms are wide
    ROLL_B = -1.8
    b_k = lambda pel, tor, head, hl, hr, cr, rr=0.0: dict(pel=pel, tor=tor, head=head, hl=hl, hr=hr, cl=0.0, cr=cr, rr=rr)
    COME = (-0.3, -0.62, 1.38)
    VB4 = {'l': (0.25, -0.22, 1.3), 'r': (-0.25, -0.22, 1.3)}   # the commander leans back here, so the hands sit nearer
    cs_ = [(BR4, b_k((0, 0.04, 0), (-0.08, 0, 0), (-0.15, 0, 0), VB4['l'], VB4['r'], 0.0)),
           (BR4 + 14, b_k((0, 0.05, 0), (-0.1, 0, 0), (-0.2, 0, 0), VW['l'], VW['r'], 0.0)),
           (BR4 + 22, b_k((0, 0.05, 0), (-0.12, 0, 0), (-0.2, 0, 0), VW['l'], VW['r'], 0.0, ROLL_B))]
    # J8b: the beckon is the index finger alone: the finger block is a closed fist for the whole beckon (it closes while
    # the arms come in from wide), the wrist and hand hold still, and villain_index_r curls up and back toward his face
    # twice (about the same across-the-body hinge as the finger block, at the knuckle) and straightens.
    for k_ in range(5):
        cs_.append((BR4 + 28 + 4 * k_, b_k((0, 0.05, 0), (-0.06, 0, 0.1), (-0.18, 0, 0), VB4['l'], COME, 1.0, ROLL_B)))
    pose_track(vil, cs_, BR4, SNAP - 1, hint=hint_b)
    V_(GATE2 - 1, head=(-0.18, 0, 0.0), tor=(-0.06, 0, 0.1), pel=(0, 0.05, 0), hand_l=VB4['l'],
       hand_r=COME, curl_r=1.0, hint=hint_b, roll_r=ROLL_B)
    K_idx = Vector(vil.j['fingers_r'].location)          # the knuckle, in the hand's space
    P0_idx, P_HID = Vector((0.03, -0.015, -0.185)), Vector((0.03, -0.01, -0.06))
    IDX_FULL = (0.035, 0.17, 0.035)                      # thick enough and long enough to read at this distance
    IDX_BASE = Matrix.Rotation(-math.pi / 2, 3, 'X')
    idx_th_keys = [(BR4 + 28, 0.0), (BR4 + 32, -1.4), (BR4 + 36, 0.0), (BR4 + 40, -1.4), (BR4 + 44, 0.0)]

    def idx_theta(f):
        if f <= idx_th_keys[0][0]:
            return 0.0
        for (fa_, ta_), (fb_, tb_) in zip(idx_th_keys, idx_th_keys[1:]):
            if fa_ <= f <= fb_:
                return ta_ + (tb_ - ta_) * smooth((f - fa_) / float(fb_ - fa_))
        return 0.0
    prev_idx = None
    for f_ in range(BR4 + 22, GATE2):
        s_ = smooth((f_ - (BR4 + 22)) / 6.0)
        R_idx = Matrix.Rotation(idx_theta(f_), 3, 'Y')
        loc_full = K_idx + R_idx @ (P0_idx - K_idx)
        eul_ = (R_idx @ IDX_BASE).to_euler('XYZ', prev_idx) if prev_idx else (R_idx @ IDX_BASE).to_euler('XYZ')
        prev_idx = eul_
        key(idx_r, [(f_, {'scale': tuple(TINY[k] + (IDX_FULL[k] - TINY[k]) * s_ for k in range(3)),
                          'location': tuple(P_HID.lerp(loc_full, s_)), 'rotation_euler': tuple(eul_)})])
    key(idx_r, [(GATE2, {'scale': TINY, 'location': tuple(P_HID), 'rotation_euler': (-math.pi / 2, 0, 0)})])
    # the crew: heads back to their consoles for cockpit 3 and bridge 4; one glances at the commander; and, in the
    # snap shot, lackey 4's helmet whips round toward the rear window
    for i_, (lk, side_) in enumerate(lackey_figs):
        for f_ in list(range(BR4 - 1, GATE2, 6)) + [GATE2 - 1]:
            bob = 0.04 * math.sin((f_ - SHIFT) * 0.9 + i_ * 1.7)      # the typing runs in the approved film's timing
            turn = 0.0
            if i_ == 1 and BR4 + 22 <= f_ <= BR4 + 34:      # the glance, then back to the screen
                turn = side_ * 0.6
            if i_ == 4 and f_ >= SNAP + 6:
                turn = side_ * 1.5
            lk.pose(f_, tor=(0.2, 0, 0), head=(0.1, 0, turn), hand_l=(0.17, -0.42, 1.03 + bob),
                    hand_r=(-0.17, -0.42, 1.03 - bob), curl_l=0.5, curl_r=0.5)
        lk.pose(CK3, tor=(0.2, 0, 0), head=(0.1, 0, 0.0), hand_l=(0.17, -0.42, 1.03), hand_r=(-0.17, -0.42, 1.03),
                curl_l=0.5, curl_r=0.5)
        if i_ == 4:                                         # the snap: six frames (H1: no joint steps over 0.35 rad)
            lk.pose(SNAP + 5, tor=(0.2, 0, 0), head=(0.1, 0, 0.0), hand_l=(0.17, -0.42, 1.03),
                    hand_r=(-0.17, -0.42, 1.03), curl_l=0.5, curl_r=0.5)
            for f_s in range(SNAP + 6, SNAP + 12):
                lk.pose(f_s, tor=(0.2, 0, 0), head=(0.1 - 0.1 * smooth((f_s - SNAP - 5) / 6.0), 0,
                                                     side_ * 1.5 * smooth((f_s - SNAP - 5) / 6.0)),
                        hand_l=(0.17, -0.42, 1.03), hand_r=(-0.17, -0.42, 1.03), curl_l=0.5, curl_r=0.5)
    look_v4 = empty('look_v4', (BR[0], BR[1] + 2.85, 2.4))
    cam_v4 = camera('cam_v4_come_on', 28, (BR[0] + 0.5, BR[1] + 0.0, 1.85), look_v4)
    key(cam_v4, [(BR4, {'location': (BR[0] + 0.5, BR[1] + 0.0, 1.85)}),
                 (SNAP - 1, {'location': (BR[0] + 0.3, BR[1] + 0.7, 1.9)})])
    look_v3b = empty('look_v3b', (BR[0] + 2.5, BR[1] - 0.4, 1.45))
    cam_v3b = camera('cam_v3b_snap', 30, (BR[0] - 0.6, BR[1] - 3.4, 1.75), look_v3b)
    key(cam_v3b, [(SNAP, {'location': (BR[0] - 0.6, BR[1] - 3.4, 1.75)}),
                  (GATE2 - 1, {'location': (BR[0] - 0.2, BR[1] - 2.9, 1.72)})])

    # ---- shadow bridge (795-850): the third people, only outlines against the gate's glow
    sb = joint('stranger_bridge_set', None, SB)
    m_sb_dark = mk('sb_dark', (0.008, 0.008, 0.01, 1), rough=0.45, metal=0.5)
    m_sb_amber = mk('sb_console_amber', (1.0, 0.62, 0.12, 1), emit=2.0)
    m_sb_glow = mk('sb_gate_glow', (0.06, 0.2, 0.9, 1), emit=1.0)
    m_sb_hero = mk('sb_hero_spark', (0.3, 0.6, 1.0, 1), emit=60)
    part('sb_floor', 'rbox', m_sb_dark, sb, (0, 0.0, -0.1), (16, 16, 0.2), bev=0.02)
    part('sb_sill', 'rbox', m_sb_dark, sb, (0, -4.6, 0.3), (11, 0.4, 0.6), bev=0.05)
    part('sb_header', 'rbox', m_sb_dark, sb, (0, -4.6, 4.2), (11, 0.4, 0.9), bev=0.05)
    for sx in (-1, 1):
        part('sb_pier_%d' % sx, 'rbox', m_sb_dark, sb, (sx * 5.4, -4.6, 2.3), (0.6, 0.4, 4.6), bev=0.05)
        part('sb_mullion_%d' % sx, 'rbox', m_sb_dark, sb, (sx * 2.4, -4.6, 2.4), (0.12, 0.3, 3.6), bev=0.1)
    part('sb_console', 'rbox', m_sb_dark, sb, (-3.4, -2.8, 0.45), (1.8, 0.9, 0.9), bev=0.04)
    part('sb_console_glow', 'rbox', m_sb_amber, sb, (-3.4, -2.33, 0.72), (1.5, 0.02, 0.04), bev=0.1)
    sb_amber = point_light('sb_amber_light', (1.0, 0.6, 0.12), (-3.4, -2.2, 0.8), sb, 0.1)
    light_keys(sb_amber, 'sb_amber_light', ((1, 1.0), (END, 1.0)))
    sb_rim = point_light('sb_gate_rim', (0.3, 0.55, 1.0), (-4.0, -9.0, 4.5), sb, 0.3)    # a hair of the gate's blue
    light_keys(sb_rim, 'sb_gate_rim', ((1, 40.0), (END, 40.0)))
    part('sb_gate_glow', 'disc', m_sb_glow, sb, (40, -330, -60), (170, 170, 170), (math.pi / 2, 0, 0))
    part('sb_flagship', 'rbox', m_enemy_hull, sb, (-45, -300, -8), (70, 200, 9), bev=0.02)
    part('sb_flagship_red', 'sphere', m_fleet, sb, (-45, -195, -6), (1.6, 1.6, 1.6))
    part('sb_hero_spark', 'sphere', m_sb_hero, sb, (5, -310, -3), (0.8, 0.8, 0.8))
    sbs = fx('sb_sun_shield', 'box', m_black, tuple(Vector(SB) + sun_dir * 4.0), None, scale=(30, 0.3, 24), shadow=True)
    sbs.rotation_euler = sun_dir.to_track_quat('Y', 'Z').to_euler()
    sbs.children[0].visible_camera = False
    for i_, (sx_, sy_) in enumerate(((-2.9, -0.7), (0.7, 0.9), (-0.35, -0.6), (2.6, -0.8))):
        st = Fig('last_vector_stranger', 'stranger_%d' % i_, (SB[0] + sx_, SB[1] + sy_, SB[2]))
        st.pose(1, pel=(0, 0, 0))
        st.pose(SB0 - 1, pel=(0, 0, 0))
        if i_ == 1:       # the only movement: one head turns a few degrees, looking down
            st.pose(SB0 + 20, pel=(0, 0, 0))
            st.pose(SB0 + 40, pel=(0, 0, 0), head=(0.1, 0, 1.9))   # item J: the lead looks back over the shoulder: a three-quarter profile
        st.pose(GATE3 - 1, pel=(0, 0, 0), head=(0.1, 0, 2.0) if i_ == 1 else (0, 0, 0))
    # item J: a dim gate-blue glow behind the lead, so the figures read as black outlines for the jaw sliver
    # B2: a bright blue ripple ring on the ring plane where the hull crosses the portal (emissive torus, no opaque fill)
    # R6d: this was the smooth pale band round the disc (a 51 m tube of even glow); it now uses the turbulent,
    # crawling, gapped ring material and a thinner tube, so the rim is an uneven band of light
    m_cross = aperture_ring_mat('gate_crossing_glow')     # T3: soft, uneven, blue-white (see aperture_ring_mat)
    shape('jump_aperture_ripple', 'ring', m_cross, gate, minor=0.02)
    # S1a: no back panel; the figures stand against the window and the gate's disc beyond it.
    # S1b: the camera stands behind the group (the window is at -Y) and looks at it from about the waist up.
    look_sb = empty('look_sb', (SB[0] + 0.0, SB[1] + 0.0, SB[2] + 1.6))
    cam_sb = camera('cam_sb_shadow_bridge', 60, (SB[0] + 1.6, SB[1] + 6.2, SB[2] + 1.3), look_sb)
    key(cam_sb, [(SB0, {'location': (SB[0] + 1.6, SB[1] + 6.2, SB[2] + 1.3)}),
                 (GATE3 - 1, {'location': (SB[0] + 1.2, SB[1] + 5.0, SB[2] + 1.4)})])   # slow push-in toward the lead
    # item J: one narrow dim spot from below on the lead figure only, aimed at the jaw line (nothing above the mouth)
    jaw_data = bpy.data.lights.new('sb_jaw_light', 'AREA')       # S2: a narrow strip, so only a thin sliver of jaw catches it
    jaw_data.color, jaw_data.energy = (0.95, 0.95, 1.0), 0.0
    jaw_data.shape, jaw_data.size, jaw_data.size_y = 'RECTANGLE', 0.3, 0.03
    jaw_data.spread = math.radians(20)
    jaw_obj = bpy.data.objects.new('sb_jaw_light', jaw_data)
    bpy.context.collection.objects.link(jaw_obj)
    jaw_obj.location = (SB[0] + 0.8, SB[1] + 1.95, SB[2] + 1.8)    # in front of the face (the lead looks back over his shoulder), level with the chin, grazing upward
    jaw_obj.rotation_euler = (Vector((SB[0] + 0.72, SB[1] + 0.95, SB[2] + 1.92)) - Vector(jaw_obj.location)).to_track_quat('-Z', 'Y').to_euler()
    jaw_data.spread = math.radians(5)
    light_keys(jaw_data, 'sb_jaw_light', ((1, 0), (SB0 - 1, 0), (SB0, 1.2), (GATE3 - 1, 1.2), (GATE3, 0), (END, 0)))

    # ---- end card (E1): after the cut to black (880) hold black, fade TO BE CONTINUED in, hold, fade out, hold black.
    # A text object (converted to mesh) with an emissive material, parented to its own camera, on a black backdrop
    # so no stars or ships show.
    CARD_IN, CARD_FULL = END + 5, END + 5 + 12           # 893 fade-in starts, 905 full brightness
    CARD_OUT = CARD_FULL + 60                             # held 2.5 s, then 12 frames out
    END2 = CARD_OUT + 12 + 6                              # six black frames: 983
    EC = (0.0, 9000.0, 6000.0)
    look_end = empty('look_end_card', (EC[0], EC[1] + 10.0, EC[2]))
    cam_end = camera('cam_end_card', 50, EC, look_end)
    m_ec_black = make_mat('end_card_black', (0, 0, 0, 1), rough=1.0)
    fx('end_card_backdrop', 'box', m_ec_black, (0, 0, -7.0), cam_end, scale=(40, 22, 0.1))
    m_ec_text = make_mat('end_card_text', (1.0, 0.93, 0.8, 1), emit=3.0)
    m_ec_halo = make_mat('end_card_glow', (1.0, 0.85, 0.6, 1), emit=0.4)
    for nm_t, mat_t, off_t, ext_t, zz_t in (('end_card_text', m_ec_text, 0.0, 0.03, -4.0),
                                            ('end_card_glow_text', m_ec_halo, 0.006, 0.005, -4.07)):
        cu = bpy.data.curves.new(nm_t, 'FONT')
        cu.body = 'TO BE CONTINUED'
        cu.align_x, cu.align_y = 'CENTER', 'CENTER'
        cu.space_character = 1.9
        cu.size, cu.offset, cu.extrude = 1.0, off_t, 0.0
        cu.materials.append(mat_t)
        ob_t = bpy.data.objects.new(nm_t, cu)
        bpy.context.collection.objects.link(ob_t)
        bpy.context.view_layer.update()
        cu.size = 1.45 / ob_t.dimensions.x            # about half the picture wide at 4 m with a 50 mm lens
        bpy.context.view_layer.update()
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = ob_t
        ob_t.select_set(True)
        bpy.ops.object.convert(target='MESH')
        ob_t = bpy.context.view_layer.objects.active
        sol = ob_t.modifiers.new('slab', 'SOLIDIFY')        # a flat font mesh made solid: a closed shell
        sol.thickness, sol.offset = ext_t if ext_t > 0.01 else 0.01, 0.0
        bpy.ops.object.modifier_apply(modifier=sol.name)
        bm_t = bmesh.new()
        bm_t.from_mesh(ob_t.data)
        bmesh.ops.remove_doubles(bm_t, verts=bm_t.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm_t, faces=bm_t.faces)
        bm_t.to_mesh(ob_t.data)
        bm_t.free()
        ob_t.parent = cam_end
        ob_t.location = (0.0, 0.0, zz_t)
        ob_t.visible_shadow = False
        em_in = mat_t.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        top_v = em_in.default_value
        for f_c, v_c in ((1, 0.0), (CARD_IN, 0.0), (CARD_FULL, top_v), (CARD_OUT, top_v), (CARD_OUT + 12, 0.0), (END2, 0.0)):
            em_in.default_value = v_c
            em_in.keyframe_insert('default_value', frame=f_c)
        em_in.default_value = top_v
    scene.frame_end = END2

    shots = ((CUT_A, cam_a), (CUT_CK1, cam_ck1), (CUT_V1, cam_v1), (CUT_B, cam_b), (CUT_C1, cam_c1),
             (CUT_C2, cam_c2), (313, cam_gun), (337, cam_c2), (CUT_CK2, cam_ck2), (C_V2, cam_v2), (C_DODGE, cam_dg),
             (GUN0, cam_gi), (DB0, cam_dg), (HT0, cam_hit), (C_C3, cam_c3), (C_V3, cam_v3), (C_D, cam_d2), (C_E, cam_e), (CK3, cam_ck3), (BR4, cam_v4),
             (SNAP, cam_v3b), (GATE2, cam_f), (SB0, cam_sb), (GATE3, cam_f), (CARD_IN - 1, cam_end))
    for f, cam in shots:
        marker = scene.timeline_markers.new('cut_%d_%s' % (f, cam.name), frame=f)
        marker.camera = cam
    scene.camera = cam_a

    # H1 check: per figure and hand, the largest hand-target travel and the largest joint rotation step between
    # consecutive keyed frames (a pop across a cut shows up as an exception, listed with its frame)
    by_hand = {}
    for nm_a, f_a, h_a, e1_a, e2_a in ARM_LOG:
        by_hand.setdefault(nm_a, {})[f_a] = (h_a, e1_a, e2_a)
    for nm_a, d_a in sorted(by_hand.items()):
        worst_t, worst_r, over = 0.0, 0.0, []
        for f_a in sorted(d_a):
            if f_a + 1 in d_a:
                tr_a = (d_a[f_a + 1][0] - d_a[f_a][0]).length
                rt_a = max(max(abs(d_a[f_a + 1][k_][c_] - d_a[f_a][k_][c_]) for c_ in range(3)) for k_ in (1, 2))
                worst_t, worst_r = max(worst_t, tr_a), max(worst_r, rt_a)
                if tr_a > 0.15 or rt_a > 0.35:
                    over.append((f_a, round(tr_a, 3), round(rt_a, 2)))
        REPORT.append('H1 %s: max travel/frame %.3f m, max joint step %.2f rad, over limit at %s' % (nm_a, worst_t, worst_r, over[:6]))
    # H6 check: the commander's elbow bend (angle of the forearm's rotation against the upper arm) on every frame
    for nm_a in ('villain_r', 'villain_l'):
        bend_ = {f_a: math.degrees(Euler(tuple(d_[2]), 'XZY').to_quaternion().angle) for f_a, d_ in by_hand[nm_a].items()}
        worst_f = min(bend_, key=bend_.get)
        REPORT.append('H6 %s elbow bend: min %.0f deg at frame %d (all %d keyed frames); under 75 deg at %s' % (
            nm_a, bend_[worst_f], worst_f, len(bend_), [(f_a, round(b_)) for f_a, b_ in sorted(bend_.items()) if b_ < 75][:14]))
    REPORT.append('H6 order gesture (pre-gap frames %d-%d): elbow deg and hand (x,y,z m) per frame: ' % (CUT_V2, CUT_V2 + 23)
                  + ' '.join('%d:%.0f/%.2f,%.2f,%.2f' % ((f_a, math.degrees(Euler(tuple(by_hand['villain_r'][f_a][2]), 'XZY').to_quaternion().angle))
                                                       + tuple(by_hand['villain_r'][f_a][0])) for f_a in range(CUT_V2, CUT_V2 + 24)))
    # K1 check: the cut list with cameras, the hero at the anchor frames, the beam's length at the beam's first frames
    REPORT.append('K1 cuts: ' + ', '.join('%d %s' % (f_, c_.name) for f_, c_ in shots))
    REPORT.append('K1 hero: ' + ' | '.join('%d %s' % (f_, tuple(round(ev_(hero, 'location', k_, f_), 2) for k_ in range(3)))
                                           for f_ in (490, 491, 520, 521, 556, 557, 592, 593, 653, 677)))
    REPORT.append('K6 flagship_beam scale y: ' + ', '.join('%d %.0f' % (f_, ev_(bpy.data.objects['flagship_beam'], 'scale', 1, f_))
                                                          for f_ in (511, 512, 515, 519, 520, 521, BEAM_OFF, BEAM_OFF + 5, BEAM_OFF + 6)))
    REPORT.append('K6 cuts: gun insert %d-%d, dodge B %d-%d, cockpit %d-%d, side view %d-%d, crew %d; last frame %d' % (
        GUN0, DB0 - 1, DB0, HT0 - 1, HT0, HT1, C_C3, C_V3 - 1, C_V3, END2))
    for nm_e in ('escort_0', 'escort_1'):
        eo_ = bpy.data.objects.get(nm_e)
        if eo_ is not None:
            REPORT.append('K6 %s scale x at 519..525: %s' % (nm_e, [round(ev_(eo_, 'scale', 0, f_), 2) for f_ in range(519, 526)]))
    REPORT.append('K1 frame_end %d, END %d, END2 %d' % (scene.frame_end, END, END2))
    # R1y: effects whose keys jump from one frame to the next (rays, dashes, lamps, flashes) have no real motion to
    # blur: Cycles smears the previous frame's pose into this one (the fan of spokes at 493). Object motion blur off.
    NOBLUR = ('charge_ray_', 'target_dash_', 'lock_line_', 'ck_tac_red_', 'br_holo_red_', 'ck_warning_lamp',
              'k1_flash_', 'charge_rays_root')
    nb = 0
    for ob_ in bpy.data.objects:
        if ob_.type == 'MESH' and any((ob_.name.startswith(p_) or (ob_.parent is not None and ob_.parent.name.startswith(p_)))
                                      for p_ in NOBLUR):
            ob_.cycles.use_motion_blur = False
            nb += 1
    REPORT.append('R1y object motion blur off on %d effect meshes' % nb)
    # H5: Cycles builds a light tree over every emissive triangle (945,015 of them, nearly all decorative glow on the
    # million-face hulls, windows and the background fleet). Emission still renders, but only the glow that really
    # lights a shot is sampled as a light: bridge strips and screens, cockpit trim, screens and lamps, the targeting
    # line, the charge and the beam, the engine plumes, fire and sparks.
    # (flashes, sparks, bolts, the enemy plumes and the hologram rings are off: the point lights next to them already
    # light the shot, as does each explosion's own point light)
    KEEP_EMIT = {'flagship_glow', 'flagship_beam_glow', 'flagship_beam_core', 'hero_plasma_glow',
                 'hero_core', 'bridge_red_light', 'bridge_screen', 'holo_disc',
                 'tac_blue_mark', 'tac_red_mark', 'cockpit_blue_trim', 'cockpit_screen', 'cockpit_lamp_green',
                 'cockpit_lamp_amber', 'cockpit_lamp_warning', 'target_line_glow', 'target_line_core', 'hero_plume_glow',
                 'hero_plume_core', 'charge_tributary_glow', 'aperture_plug_red'}
    bg_mats = {}      # the far fleet's fires, flashes and plumes get their own copies, with sampling off
    for ob_e in bpy.data.objects:
        if ob_e.type == 'MESH' and ob_e.name.startswith(('fleet_', 'bg_')):
            for sl_e in ob_e.material_slots:
                if sl_e.material and sl_e.material.name.split('.')[0] in KEEP_EMIT:
                    base_n = sl_e.material.name.split('.')[0]
                    if base_n not in bg_mats:
                        bg_mats[base_n] = sl_e.material.copy()
                        bg_mats[base_n].name = base_n + '_far'
                    sl_e.material = bg_mats[base_n]
    n_keep = n_none = 0
    for mat_e in bpy.data.materials:
        if mat_e.name.split('.')[0] in KEEP_EMIT:
            mat_e.cycles.emission_sampling = 'AUTO'
            n_keep += 1
        else:
            mat_e.cycles.emission_sampling = 'NONE'
            n_none += 1
    emit_tris, by_mat_e = 0, {}
    for ob_e in bpy.data.objects:
        if ob_e.type == 'MESH':
            for sl_e in ob_e.material_slots:
                if sl_e.material and sl_e.material.name in KEEP_EMIT:
                    t_e = sum(len(p_.vertices) - 2 for p_ in ob_e.data.polygons)
                    emit_tris += t_e
                    by_mat_e[sl_e.material.name] = by_mat_e.get(sl_e.material.name, 0) + t_e
                    break
    REPORT.append('H5 emission sampling kept on %d materials, off on %d; emissive triangles still sampled: %d; by material %s' % (
        n_keep, n_none, emit_tris, sorted(by_mat_e.items(), key=lambda kv: -kv[1])[:8]))
    # R1b: depth of field on the close-ups only (settings on camera data and a focus object: no keyframes, no transforms)
    def find_joint(suffix):
        hits = [o_ for o_ in bpy.data.objects if o_.type == 'EMPTY' and o_.name.split('.')[0].endswith(suffix)
                and o_.matrix_world.translation.length > 100.0]    # the hidden template sits at the origin
        return sorted(hits, key=lambda o_: o_.name)

    pil_h = find_joint('pilot_head')
    vil_h = find_joint('villain_head')
    str_h = find_joint('stranger_head')
    sb_cam = bpy.data.objects.get('cam_sb_shadow_bridge')
    if str_h and sb_cam:
        str_h = sorted(str_h, key=lambda o_: (o_.matrix_world.translation - sb_cam.matrix_world.translation).length)
    gun_pt = bpy.data.objects.get('flagship_charge_light')
    dof_plan = (
        (('cam_ck1_pilot_calm', 'cam_ck2_pilot_shock', 'cam_ck3_pilot_resolve', 'cam_ck_hit'), pil_h[:1], 1.8),
        (('cam_v1_villain', 'cam_v2_order', 'cam_v3_crew', 'cam_v3b_snap', 'cam_v4_come_on'), vil_h[:1], 2.0),
        (('cam_gun_charge', 'cam_gun_insert'), [gun_pt] if gun_pt else [], 2.8),
        (('cam_sb_shadow_bridge',), str_h[:1], 2.0))
    for cams_d, subj_d, fstop_d in dof_plan:
        for cn_d in cams_d:
            cob_d = bpy.data.objects.get(cn_d)
            if cob_d is None or not subj_d:
                REPORT.append('R1b: no DOF on %s (camera %s, subject %s)' % (cn_d, cob_d is not None, bool(subj_d)))
                continue
            cob_d.data.dof.use_dof = True
            cob_d.data.dof.focus_object = subj_d[0]
            cob_d.data.dof.aperture_fstop = fstop_d
            REPORT.append('R1b: DOF on %s focus %s f/%.1f' % (cn_d, subj_d[0].name, fstop_d))

    # R1a: the stars live in the world shader, so a turning camera smears them. The shutter is keyed per shot (stepped,
    # a render setting, not an object key): 0.3 where the camera is slow, shorter where the measured camera turn is
    # fast, so no star is drawn longer than about 3 px at 960 wide. Measured worst turn per shot (deg/frame, sampled
    # every 4 frames): chase 1.58, gate 1.48, charge 1.06, cockpit 3 0.86, the rest 0.43 or less.
    # R1y: the gun close-up (GUN0..GUN0+7) takes 0.05, or the five collapsing rays smear into a double fan
    SHUTTER = {CUT_CK1: 0.3, CUT_B: 0.1, CUT_C1: 0.3, GUN0: 0.05, DB0: 0.3, C_E: 0.15, CK3: 0.2, BR4: 0.3, SB0: 0.3,
               GATE2: 0.1, GATE3: 0.1, CARD_IN - 1: 0.3}
    prev_s = 0.05            # the opening pull-back whips round at about 3 deg/frame: almost no camera blur there
    scene.render.motion_blur_shutter = prev_s
    scene.render.keyframe_insert('motion_blur_shutter', frame=1)
    for f_s, v_s in sorted(SHUTTER.items()):
        if v_s == prev_s:
            continue
        scene.render.motion_blur_shutter = prev_s          # a step: the old value on the last frame of the old shot
        scene.render.keyframe_insert('motion_blur_shutter', frame=f_s - 1)
        scene.render.motion_blur_shutter = v_s
        scene.render.keyframe_insert('motion_blur_shutter', frame=f_s)
        prev_s = v_s

    # R1c, R1d: compositor (Blender 5.3: a node group on scene.compositing_node_group). A soft glare on what is
    # brighter than any lit hull, plus a little film grain that changes every frame (noise W follows the frame).
    scene.render.use_compositing = True
    ng_c = bpy.data.node_groups.new('lv_grade', 'CompositorNodeTree')
    scene.compositing_node_group = ng_c
    ng_c.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    rl_c = ng_c.nodes.new('CompositorNodeRLayers')
    rl_c.scene = scene
    gl_c = ng_c.nodes.new('CompositorNodeGlare')
    for k_c, v_c in (('Type', 'Bloom'), ('Quality', 'Medium')):
        try:
            gl_c.inputs[k_c].default_value = v_c
        except Exception as e_c:
            REPORT.append('R1c: glare %s not set: %s' % (k_c, str(e_c)[:60]))
    gl_c.inputs['Threshold'].default_value = GLARE_THRESHOLD
    gl_c.inputs['Strength'].default_value = GLARE_STRENGTH
    gl_c.inputs['Size'].default_value = GLARE_SIZE
    # R1x: the railgun's blue light blew the bow out, and its glow sphere is the soft white disc round the ball: scale
    # the light's energy keys and give the sphere its own, dimmer copy of the glow material (strengths only)
    rl_ob = bpy.data.objects.get('railgun_light')
    if rl_ob is not None and rl_ob.data.animation_data and rl_ob.data.animation_data.action:
        for fc_l in all_fcurves(rl_ob.data.animation_data.action):
            if fc_l.data_path == 'energy':
                for kp_l in fc_l.keyframe_points:
                    kp_l.co.y *= RAIL_LIGHT_K
                    kp_l.handle_left.y *= RAIL_LIGHT_K
                    kp_l.handle_right.y *= RAIL_LIGHT_K
                fc_l.update()
    else:
        REPORT.append('R1x: railgun_light has no energy keys to scale')
    mg_ob = bpy.data.objects.get('railgun_muzzle_glow')
    if mg_ob is not None:
        for ch_m in mg_ob.children_recursive:
            for sl_m in getattr(ch_m, 'material_slots', []):
                if sl_m.material and sl_m.material.name.startswith('hero_plasma_glow'):
                    cp_m = sl_m.material.copy()
                    cp_m.name = 'hero_plasma_glow_ball'
                    for nd_m in cp_m.node_tree.nodes:
                        if nd_m.type == 'EMISSION':
                            nd_m.inputs['Strength'].default_value *= 0.2
                    sl_m.material = cp_m
    # R1x: cap what reaches the bloom, so a very bright emitter (the railgun charge ball) stays a halo
    for k_c, v_c in (('Clamp', True), ('Maximum', GLARE_MAX)):
        try:
            gl_c.inputs[k_c].default_value = v_c
        except Exception as e_c:
            REPORT.append('R1x: glare %s not set: %s' % (k_c, str(e_c)[:60]))
    ic_c = ng_c.nodes.new('CompositorNodeImageCoordinates')
    tm_c = ng_c.nodes.new('CompositorNodeTime')
    tm_c.inputs['Start Frame'].default_value = 1
    tm_c.inputs['End Frame'].default_value = LAST
    nz_c = ng_c.nodes.new('ShaderNodeTexNoise')
    nz_c.noise_dimensions = '4D'
    nz_c.inputs['Scale'].default_value = 0.8
    nz_c.inputs['Detail'].default_value = 0.0
    wm_c = ng_c.nodes.new('ShaderNodeMath')
    wm_c.operation = 'MULTIPLY'
    wm_c.inputs[1].default_value = 1000.0
    gm_c = ng_c.nodes.new('ShaderNodeMath')
    gm_c.operation = 'MULTIPLY_ADD'
    gm_c.inputs[1].default_value = GRAIN * 2.0
    gm_c.inputs[2].default_value = 1.0 - GRAIN
    mx_c = ng_c.nodes.new('ShaderNodeMix')
    mx_c.data_type, mx_c.blend_type = 'RGBA', 'MULTIPLY'
    mx_c.inputs[0].default_value = 1.0
    out_c = ng_c.nodes.new('NodeGroupOutput')
    lk_c = ng_c.links.new
    lk_c(rl_c.outputs['Image'], gl_c.inputs['Image'])
    lk_c(ic_c.outputs['Pixel'], nz_c.inputs['Vector'])
    lk_c(tm_c.outputs['Factor'], wm_c.inputs[0])
    lk_c(wm_c.outputs[0], nz_c.inputs['W'])
    lk_c(nz_c.outputs['Fac'], gm_c.inputs[0])
    lk_c(gl_c.outputs['Image'], mx_c.inputs[6])
    lk_c(gm_c.outputs[0], mx_c.inputs[7])
    lk_c(mx_c.outputs[2], out_c.inputs[0])
    REPORT.append('R1: motion blur on, shutter %.2f; glare Bloom threshold %.1f strength %.2f size %.2f; grain %.3f' % (
        scene.render.motion_blur_shutter, GLARE_THRESHOLD, GLARE_STRENGTH, GLARE_SIZE, GRAIN))
    if DEBUG_REPORT:
        best_t = []
        shots = []
        for (f0_t, cam_t), (f1_t, _c) in zip(shots, shots[1:]):
            worst_t = (0.0, f0_t)
            q_prev = None
            for f_t in range(f0_t, f1_t - 1, 4):
                scene.frame_set(f_t)
                q1 = cam_t.matrix_world.to_quaternion()
                if q_prev is not None:
                    a_t = math.degrees(q_prev.rotation_difference(q1).angle) / 4.0
                    if a_t > worst_t[0]:
                        worst_t = (a_t, f_t)
                q_prev = q1
            best_t.append((worst_t[0], worst_t[1], cam_t.name, cam_t.parent.name if cam_t.parent else '-', len(cam_t.constraints)))
        REPORT.append('camera turn deg/frame, worst: ' + ' | '.join('%.2f@%d %s par=%s con=%d' % t_ for t_ in sorted(best_t, reverse=True)[:8]))
        raise RuntimeError('\n'.join(r_[:3000] for r_ in REPORT if r_.startswith(DEBUG_KEYS)))

    # H2: Blender does not save materials without users, so the reopened .blend would not match: drop them here
    for mat_u in [m_ for m_ in bpy.data.materials if m_.users == 0]:
        bpy.data.materials.remove(mat_u)

    # STATUS 96: the truth test. The operator's reference holds the world matrix and hide_render of 180 objects on 45
    # frames of the approved 1,057-frame film (old 2-448 unchanged, old 544-1057 at +109); every one must match here.
    # Objects K6 re-keys on purpose at the first frames of the crew shot (the beam and its light) are named, not hidden.
    import importlib.util as _ilu
    import os
    try:
        root_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
    except NameError:
        root_ = os.getcwd()
    old_dir_ = os.path.join(root_, 'reports', 'blender', 'last_vector', 'old_film')
    if not os.path.isdir(old_dir_):
        old_dir_ = os.path.join(os.getcwd(), 'reports', 'blender', 'last_vector', 'old_film')
    chk_py_, ref_js_ = os.path.join(old_dir_, 'check_against_old_film.py'), os.path.join(old_dir_, 'old_film_reference.json')
    if os.path.isfile(chk_py_) and os.path.isfile(ref_js_):
        spec_ = _ilu.spec_from_file_location('check_against_old_film', chk_py_)
        mod_ = _ilu.module_from_spec(spec_)
        spec_.loader.exec_module(mod_)
        n_chk, bad_chk = mod_.check(bpy, ref_js_)
        ON_PURPOSE = set()
        bad_keep = [b_ for b_ in bad_chk if b_[1] not in ON_PURPOSE]
        by_obj_ = {}
        for d_, nm_, fo_, fn_ in bad_keep:
            if nm_ not in by_obj_:
                by_obj_[nm_] = [d_, fo_, fn_, 0]
            by_obj_[nm_][3] += 1
        worst3_ = [(round(b_[0], 3), b_[1], b_[2]) for b_ in bad_keep[:3]]
        REPORT.append('old film check: %d samples, %d differ; worst three %s; %d objects differ: %s' % (
            n_chk, len(bad_keep), worst3_, len(by_obj_),
            sorted(((round(v_[0], 2), k_, v_[1], v_[3]) for k_, v_ in by_obj_.items()), reverse=True)[:60]))
        if bad_keep:
            raise RuntimeError('old film check: %d samples, %d differ; worst three %s; %d objects differ: %s' % (
                n_chk, len(bad_keep), worst3_, len(by_obj_),
                sorted(((round(v_[0], 2), k_, v_[1], v_[3]) for k_, v_ in by_obj_.items()), reverse=True)[:60]))
    else:
        REPORT.append('old film check: SKIPPED (the folder reports/blender/last_vector/old_film is missing)')
