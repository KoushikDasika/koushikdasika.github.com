// Shared drawings: the people, the rebuild tube, machines, fire and smoke.
// Everything is drawn from code (no image files), so a pose or a damage level is just a number.

import { hash, noise, clamp, lerp, mix, ramp, step } from './engine.js';

// ---------- colours ----------

export const C = {
  black: 0x05060a, night: 0x0b1020, navy: 0x131a33, steel: 0x2a3550, slate: 0x44506e, fog: 0x7f8fb0,
  white: 0xf2f4f8, bone: 0xd9d4bf,
  cyan: 0x39e6d6, cyanD: 0x137a83, cyanDD: 0x0a3d4a, fluid: 0x1fb8a8,
  amber: 0xffb433, amberD: 0xa8651a, orange: 0xff7a1a, fire: 0xffd04a, ember: 0xd9361c,
  red: 0xe0263c, redD: 0x7a1226, redDD: 0x3a0a16, alarm: 0xff2030,
  flesh: 0xb04058, fleshD: 0x6e2238, skin: 0xe0b090, hair: 0x3a2a22,
  green: 0x58d05a, gold: 0xffd98a, warm: 0xffa860, grass: 0x5fae5a,
};

/** Blue faction: the side that owns the rebuild center. */
export const BLUE = { dark: 0x1b2f52, mid: 0x2f5c96, light: 0x69a8dc, visor: C.amber, gun: 0x20242e, under: 0x1a1f2b };
/** Red faction: the attackers. */
export const RED = { dark: 0x47101c, mid: 0x9c1f2e, light: 0xe2584a, visor: C.white, gun: 0x1a1a1e, under: 0x1d1416, crest: true };
/** A freshly printed body with no armour yet. */
export const BARE = { dark: 0x20262f, mid: 0x333c4a, light: 0x4b5668, visor: 0x333c4a, gun: 0, under: 0x20262f, bare: true };
/** Technicians of the center. */
export const TECH = { dark: 0x8d96a8, mid: 0xcdd3df, light: 0xf2f4f8, visor: 0, gun: 0, under: 0x2b3240, tech: true };

// ---------- side-view people ----------

/**
 * A person seen from the side, built from a small skeleton.
 * (x, y) is the ground point under the hips. Angles are radians from straight down, positive toward the
 * way the figure faces. Pose fields (all optional):
 *   dir  1 faces right, -1 left      rot   whole-body rotation about the hips (falling, lying)
 *   lift pixels to raise the hips    lean  torso lean forward
 *   thF shF thB shB  thigh and shin of the front and back leg
 *   uaF laF uaB laB  upper and lower arm, front and back
 *   gun  true to carry the rifle     head  extra head tilt
 */
export function figure(g, x, y, pose, pal) {
  const p = { dir: 1, rot: 0, lift: 0, lean: 0, thF: 0, shF: 0, thB: 0, shB: 0, uaF: 0.2, laF: 0.4, uaB: -0.2, laB: 0.1, gun: false, ...pose };
  const d = p.dir, cr = Math.cos(p.rot), sr = Math.sin(p.rot);
  const hx = x, hy = y - 11 - p.lift;
  // local (forward, down) offset from the hips -> screen
  const P = (fx, fy) => [hx + (fx * cr - fy * sr) * d, hy + fx * sr + fy * cr];
  const limb = (o, a, L) => [o[0] + Math.sin(a) * L, o[1] + Math.cos(a) * L];
  const seg = (a, b, c, w) => { const A = P(a[0], a[1]), B = P(b[0], b[1]); g.line(A[0], A[1], B[0], B[1], c, w); };

  const hip = [0, 0];
  const sh = [Math.sin(p.lean) * 8, -Math.cos(p.lean) * 8];           // shoulder
  const hd = [sh[0] + Math.sin(p.lean + (p.head || 0)) * 4, sh[1] - Math.cos(p.lean + (p.head || 0)) * 4];
  const kB = limb(hip, p.thB, 6), fB = limb(kB, p.shB, 5);
  const kF = limb(hip, p.thF, 6), fF = limb(kF, p.shF, 5);
  const eB = limb(sh, p.uaB, 4), hB = limb(eB, p.laB, 4);
  const eF = limb(sh, p.uaF, 4), hF = limb(eF, p.laF, 4);

  // back arm and leg
  seg(sh, eB, pal.dark, 2); seg(eB, hB, pal.dark, 2);
  seg(hip, kB, pal.dark, 3); seg(kB, fB, pal.dark, 2);
  seg(fB, [fB[0] + 2, fB[1]], pal.dark, 2);
  // pack
  if (!pal.tech && !pal.bare) seg([sh[0] - 3, sh[1] + 1], [-3, -3], pal.dark, 3);
  // torso
  if (pal.tech) { seg(hip, sh, pal.mid, 5); seg([0, 0], [0, 5], pal.mid, 5); seg([1, -6], [1, 3], pal.light, 2); }
  else { seg(hip, sh, pal.mid, 5); seg([sh[0] * 0.6 + 1, sh[1] * 0.6], [sh[0] + 1, sh[1] + 1], pal.light, 3); seg([0, 0], [1, 0], pal.dark, 4); }
  // front leg
  seg(hip, kF, pal.mid, 3); seg(kF, fF, pal.mid, 2);
  seg(fF, [fF[0] + 2, fF[1]], pal.dark, 2);
  if (!pal.tech && !pal.bare) seg(kF, kF, pal.light, 2);
  // head
  const H = P(hd[0], hd[1]);
  if (pal.tech) {
    g.circ(H[0], H[1], 2.6, C.skin); const t = P(hd[0] - 1, hd[1] - 2); g.rect(Math.round(t[0]) - 2, Math.round(t[1]) - 1, 5, 2, C.hair);
  } else {
    g.circ(H[0], H[1], 3, pal.mid);
    if (pal.face) {
      // No helmet to catch the light, so the one bright mark on the head is the face, on the side he looks toward.
      // Without it the helmet highlight below, which sits at the back, is the only mark and reads as a face on backwards.
      const f0 = P(hd[0] + 1, hd[1] - 1), f1 = P(hd[0] + 3, hd[1] - 1); g.line(f0[0], f0[1], f1[0], f1[1], pal.face, 2);
    } else { const hl = P(hd[0] - 1, hd[1] - 2); g.rect(Math.round(hl[0]) - 1, Math.round(hl[1]), 3, 1, pal.light); }
    if (pal.crest) { const c0 = P(hd[0] - 1, hd[1] - 3), c1 = P(hd[0] - 2, hd[1] - 6); g.line(c0[0], c0[1], c1[0], c1[1], pal.light, 2); }
    if (!pal.bare) {
      const v0 = P(hd[0] + 1, hd[1] - (pal.crest ? 2 : 1)), v1 = P(hd[0] + 3, hd[1] + (pal.crest ? 1 : 0));
      g.line(v0[0], v0[1], pal.crest ? v1[0] - d : v1[0], pal.crest ? v1[1] : v0[1], pal.visor, pal.crest ? 1 : 2);
    }
  }
  // front arm, and the rifle in its hand
  seg(sh, eF, pal.light, 2); seg(eF, hF, pal.light, 2);
  if (p.gun) {
    const ga = p.gunA ?? Math.PI / 2;      // pointing forward by default
    const m = limb(hF, ga, 8), s = limb(hF, ga + Math.PI, 4);
    seg(s, m, pal.gun, 2); seg(hF, [hF[0], hF[1] + 2], pal.gun, 2);
    return { muzzle: P(m[0], m[1]), head: H, hip: P(0, 0) };
  }
  return { head: H, hip: P(0, 0), hand: P(hF[0], hF[1]) };
}

/** Running legs and arms for a phase in turns (1 turn = two steps). */
export function runPose(ph, gun = true) {
  const a = ph * Math.PI * 2, s = Math.sin(a), c = Math.cos(a);
  return {
    thF: s * 0.85, shF: s * 0.85 - (0.25 + 1.0 * Math.max(0, -c)),
    thB: -s * 0.85, shB: -s * 0.85 - (0.25 + 1.0 * Math.max(0, c)),
    lift: Math.abs(c) * 1.2 - 0.6, lean: 0.22,
    uaF: gun ? 0.5 : -s * 0.8, laF: gun ? 1.5 : -s * 0.8 + 0.9,
    uaB: gun ? 0.9 : s * 0.8, laB: gun ? 1.5 : s * 0.8 + 0.9, gun,
  };
}

/** Walking, slower and more upright than runPose. */
export function walkPose(ph) {
  const a = ph * Math.PI * 2, s = Math.sin(a), c = Math.cos(a);
  return { thF: s * 0.45, shF: s * 0.45 - 0.5 * Math.max(0, -c), thB: -s * 0.45, shB: -s * 0.45 - 0.5 * Math.max(0, c), lean: 0.05, uaF: -s * 0.4, laF: -s * 0.4 + 0.3, uaB: s * 0.4, laB: s * 0.4 + 0.3 };
}

/** Standing and firing from the shoulder; `kick` 0..1 is recoil. */
export function aimPose(kick = 0, kneel = false) {
  return kneel
    ? { thF: 1.3, shF: -0.1, thB: 0.2, shB: -1.5, lift: -5, lean: 0.15 - kick * 0.08, uaF: 0.9, laF: 1.55, uaB: 1.1, laB: 1.6, gun: true }
    : { thF: 0.35, shF: 0.0, thB: -0.3, shB: -0.45, lift: -0.5, lean: 0.1 - kick * 0.1, uaF: 0.9, laF: 1.55, uaB: 1.1, laB: 1.6, gun: true };
}

/**
 * Being thrown back and landing. k runs 0 (the hit) to 1 (lying still).
 * Returns the pose and the hip offset to add to x and y.
 */
export function fallPose(k) {
  const e = clamp(k), up = Math.sin(Math.min(1, e * 1.4) * Math.PI) * 8;
  const rot = -lerp(0, Math.PI / 2, ramp(e, 0, 0.75));
  return {
    pose: { rot, thF: 0.5 * (1 - e) + 0.15, shF: -0.4 * (1 - e), thB: -0.2, shB: -0.5 * (1 - e) - 0.1, uaF: lerp(-1.6, -0.5, e), laF: lerp(-2.2, -0.3, e), uaB: lerp(-2.4, -1.0, e), laB: -1.2, lift: up + lerp(0, -8, ramp(e, 0.35, 0.8)) },
    dx: -lerp(0, 14, ramp(e, 0, 0.8)),
  };
}

// ---------- the body seen from the front (in the tube) ----------

/** One solid layer of the front-view body, 45 pixels tall, centred on cx. */
function silhouette(g, cx, y, c, grow = 0) {
  const G = grow;
  g.ellipse(cx, y + 4, 3.4 + G, 4.2 + G, c);                         // head
  g.rect(cx - 1, y + 8, 3, 2, c);                                    // neck
  for (let i = 0; i < 14; i++) {                                     // chest narrowing to the waist
    const hw = Math.round(lerp(7, 4.2, i / 13)) + G;
    g.rect(cx - hw, y + 10 + i, hw * 2 + 1, 1, c);
  }
  g.rect(cx - 5 - G, y + 24, 11 + 2 * G, 4, c);                      // hips
  for (const s of [-1, 1]) {
    g.line(cx + s * 8, y + 11, cx + s * 9, y + 19, c, 3 + G);        // upper arm
    g.line(cx + s * 9, y + 19, cx + s * 9, y + 27, c, 2 + G);        // forearm
    g.rect(cx + s * 9 - 1, y + 27, 3, 3, c);                         // hand
    g.rect(cx + s * 3 - 2 - (s < 0 ? G : 0), y + 28, 4 + G, 9, c);   // thigh
    g.rect(cx + s * 3 - 1 - (s < 0 ? G : 0), y + 37, 3 + G, 7, c);   // shin
    g.rect(cx + s * 3 - 2, y + 43, 4, 2, c);                         // foot
  }
}

const HEADROOM = 8;    // pixels above the body's top that a helmet or hair may reach

/**
 * The body in the tube, facing us. `layer` is how far the build has got:
 *   0 nothing, 1 skeleton, 2 muscle, 3 skin and undersuit, 4 armour.
 * A fractional layer prints the next one from the head down, so a body that is only partly built
 * always has its head: that is where his mind is written. Returns the y of the print line (or null).
 */
export function bodyFront(g, cx, y, layer, opt = {}) {
  if (opt.small) return bodySmall(g, cx, y, layer, opt);
  const stages = [null, drawBones, drawMuscle, drawSkin, drawArmour];
  const whole = Math.floor(layer), part = layer - whole;
  const save = [g.cx0, g.cy0, g.cx1, g.cy1];
  if (whole >= 1) stages[Math.min(4, whole)](g, cx, y, opt);
  let lineY = null;
  if (part > 0 && whole < 4) {
    lineY = y - 1 + part * 46;
    g.clip(cx - 14, y - HEADROOM, 30, lineY - (y - HEADROOM));
    g.cy1 = Math.min(g.cy1, save[3]); g.cy0 = Math.max(g.cy0, save[1]);
    stages[whole + 1](g, cx, y, opt);
  }
  [g.cx0, g.cy0, g.cx1, g.cy1] = save;
  return lineY;
}

/** The same four layers at the size of the people in the hall (27 pixels tall). */
function bodySmall(g, cx, y, layer, opt) {
  const miss = opt.missing || 0;
  const sil = (c) => {
    g.circ(cx, y + 2.5, 2.5, c); g.rect(cx - 3, y + 6, 7, 5, c); g.rect(cx - 2, y + 11, 5, 5, c);
    for (const d of [-1, 1]) { g.rect(cx + d * 5 - (d > 0 ? 1 : 0), y + 6, 2, 10, c); g.rect(cx + d * 2 - (d > 0 ? 0 : 1), y + 16, 2, 11, c); }
  };
  const st = [null,
    () => { g.circ(cx, y + 2.5, 2, C.bone); g.px(cx - 1, y + 2, C.black); g.px(cx + 1, y + 2, C.black); g.rect(cx, y + 5, 1, 11, C.bone);
      for (let i = 0; i < 3; i++) g.rect(cx - 2, y + 7 + i * 2, 5, 1, C.bone); g.rect(cx - 2, y + 15, 5, 1, C.bone);
      for (const d of [-1, 1]) { g.rect(cx + d * 4, y + 7, 1, 9, C.bone); g.rect(cx + d * 2, y + 16, 1, 11, C.bone); } },
    () => { sil(C.flesh); g.rect(cx, y + 6, 1, 10, C.fleshD); g.rect(cx - 3, y + 9, 7, 1, C.fleshD); g.px(cx - 1, y + 2, C.white); g.px(cx + 1, y + 2, C.white); },
    () => { sil(BARE.mid); g.rect(cx - 3, y + 6, 1, 5, BARE.light); g.rect(cx, y + 7, 1, 8, BARE.dark); },
    () => { sil(BARE.mid);
      const pl = (i, f) => { if (hash(i, 77) >= miss) f(); };
      pl(0, () => { g.circ(cx, y + 2.5, 2.6, BLUE.mid); g.rect(cx - 2, y + 2, 5, 1, BLUE.visor); g.px(cx - 1, y, BLUE.light); });
      pl(1, () => { g.rect(cx - 3, y + 6, 7, 5, BLUE.mid); g.rect(cx - 3, y + 6, 2, 3, BLUE.light); g.px(cx + 1, y + 8, C.cyan); });
      pl(2, () => g.rect(cx - 2, y + 12, 5, 3, BLUE.dark));
      for (const d of [-1, 1]) { pl(3 + (d > 0), () => g.rect(cx + d * 5 - 1, y + 5, 3, 4, BLUE.light)); pl(5 + (d > 0), () => g.rect(cx + d * 5 - (d > 0 ? 1 : 0), y + 12, 2, 4, BLUE.mid));
        pl(7 + (d > 0), () => g.rect(cx + d * 2 - 1, y + 16, 3, 5, BLUE.mid)); pl(9 + (d > 0), () => { g.rect(cx + d * 2 - 1, y + 22, 3, 5, BLUE.mid); g.rect(cx + d * 2 - 1, y + 25, 3, 2, BLUE.dark); }); } },
  ];
  const whole = Math.floor(layer), part = layer - whole, save = [g.cx0, g.cy0, g.cx1, g.cy1];
  if (whole >= 1) st[Math.min(4, whole)]();
  let lineY = null;
  if (part > 0 && whole < 4) {
    lineY = y - 1 + part * 28;
    g.clip(cx - 8, y - HEADROOM, 17, lineY - (y - HEADROOM)); g.cy1 = Math.min(g.cy1, save[3]); g.cy0 = Math.max(g.cy0, save[1]);
    st[whole + 1]();
  }
  [g.cx0, g.cy0, g.cx1, g.cy1] = save;
  return lineY;
}

function drawBones(g, cx, y) {
  const b = C.bone, s = 0x8f8a78;
  g.circ(cx, y + 4, 3, b); g.px(cx - 1, y + 4, C.black); g.px(cx + 1, y + 4, C.black); g.rect(cx - 1, y + 7, 3, 1, s);
  for (let i = 8; i < 26; i += 2) g.px(cx, y + i, b);
  for (let i = 0; i < 4; i++) { const w = i < 2 ? 5 : 4; g.rect(cx - w, y + 12 + i * 2, w * 2 + 1, 1, b); g.px(cx, y + 12 + i * 2, s); }
  g.rect(cx - 5, y + 10, 11, 1, b);
  g.rect(cx - 4, y + 25, 9, 3, b); g.px(cx, y + 26, C.black); g.px(cx - 2, y + 26, s); g.px(cx + 2, y + 26, s);
  for (const d of [-1, 1]) {
    g.line(cx + d * 6, y + 11, cx + d * 8, y + 19, b); g.line(cx + d * 8, y + 19, cx + d * 9, y + 27, b); g.px(cx + d * 9, y + 28, s);
    g.line(cx + d * 3, y + 28, cx + d * 3, y + 43, b); g.rect(cx + d * 3 - 1, y + 36, 3, 1, s); g.rect(cx + d * 3 - 1, y + 44, 3, 1, b);
  }
}

function drawMuscle(g, cx, y) {
  silhouette(g, cx, y, C.flesh);
  for (let i = 0; i < 5; i++) g.rect(cx - 5 + (i % 2), y + 12 + i * 3, 11 - (i % 2) * 2, 1, C.fleshD);
  g.rect(cx, y + 10, 1, 17, C.fleshD);
  for (const d of [-1, 1]) { g.rect(cx + d * 3, y + 30, 1, 6, C.fleshD); g.rect(cx + d * 3, y + 38, 1, 5, C.fleshD); g.px(cx + d * 9, y + 15, C.fleshD); g.px(cx + d * 9, y + 23, C.fleshD); }
  g.px(cx - 1, y + 4, C.white); g.px(cx + 1, y + 4, C.white);
  g.rect(cx - 1, y + 6, 3, 1, C.bone);
}

function drawSkin(g, cx, y) {
  silhouette(g, cx, y, BARE.mid);
  g.rect(cx - 6, y + 11, 2, 12, BARE.light); g.rect(cx - 3, y + 1, 2, 3, BARE.light);
  g.rect(cx, y + 12, 1, 13, BARE.dark); g.rect(cx - 4, y + 23, 9, 1, BARE.dark);
  for (const d of [-1, 1]) g.rect(cx + d * 3 + (d > 0 ? 1 : -2), y + 29, 1, 14, BARE.dark);
}

function drawArmour(g, cx, y, opt) {
  const P = BLUE, miss = opt.missing || 0;     // missing 0..1: plates left off when stocks run low
  silhouette(g, cx, y, BARE.mid);
  const plate = (i, f) => { if (hash(i, 77) >= miss) f(); };
  plate(0, () => { g.ellipse(cx, y + 4, 4, 4.6, P.mid); g.rect(cx - 3, y + 1, 3, 1, P.light); g.rect(cx - 3, y + 3, 7, 2, P.visor); g.px(cx - 2, y + 3, C.white); g.rect(cx - 2, y + 7, 5, 2, P.dark); });
  plate(1, () => { for (let i = 0; i < 9; i++) { const hw = Math.round(lerp(7, 5, i / 8)); g.rect(cx - hw, y + 10 + i, hw * 2 + 1, 1, P.mid); } g.rect(cx - 6, y + 11, 3, 5, P.light); g.rect(cx, y + 11, 1, 8, P.dark); g.rect(cx + 2, y + 13, 3, 1, C.cyan); });
  plate(2, () => { g.rect(cx - 5, y + 19, 11, 2, P.dark); g.rect(cx - 5, y + 24, 11, 3, P.mid); g.rect(cx - 1, y + 24, 3, 3, P.dark); });
  for (const d of [-1, 1]) {
    plate(3 + (d > 0), () => { g.rect(cx + d * 9 - 2, y + 9, 5, 5, P.mid); g.rect(cx + d * 9 - 2, y + 9, 5, 1, P.light); });
    plate(5 + (d > 0), () => { g.rect(cx + d * 9 - 1, y + 20, 3, 7, P.mid); g.rect(cx + d * 9 - 1, y + 20, 1, 7, P.light); });
    plate(7 + (d > 0), () => { g.rect(cx + d * 3 - 2, y + 29, 5, 6, P.mid); g.rect(cx + d * 3 - 2, y + 29, 1, 6, P.light); });
    plate(9 + (d > 0), () => { g.rect(cx + d * 3 - 2, y + 38, 5, 7, P.mid); g.rect(cx + d * 3 - 2, y + 38, 5, 1, P.light); g.rect(cx + d * 3 - 2, y + 43, 5, 2, P.dark); });
  }
}

// ---------- the rebuild tube ----------

/**
 * A glass rebuild tube standing on the floor at (cx, floorY).
 *   w, h     size of the glass            fluid  0..1 fill level
 *   lit      0..1 how bright it is        crack  0..1 damage to the glass
 *   body     layer number for bodyFront, or 0 for empty
 *   back     true for the dimmer tubes in the background row
 * Draws the inside; call tubeGlass after anything that should sit behind the glass.
 */
export function tube(g, cx, floorY, t, o = {}) {
  const w = o.w ?? 34, h = o.h ?? 74, lit = o.lit ?? 1, fluid = o.fluid ?? 1;
  const x = Math.round(cx - w / 2), top = floorY - h - 8;
  // pedestal and cap
  g.rect(x - 3, floorY - 8, w + 6, 8, C.steel); g.rect(x - 3, floorY - 8, w + 6, 1, C.slate); g.rect(x - 1, floorY - 3, w + 2, 1, C.navy);
  g.rect(x - 3, top - 7, w + 6, 7, C.steel); g.rect(x - 3, top - 1, w + 6, 1, C.navy); g.rect(x - 3, top - 7, w + 6, 1, C.slate);
  for (let i = 0; i < 3; i++) g.rect(x + 4 + i * 5, floorY - 6, 3, 2, lit > 0.15 ? (hash(i, Math.floor(t * 3)) < 0.8 * lit ? C.cyan : C.cyanD) : C.navy);
  // inside
  g.rect(x, top, w, h, mix(0x04090f, C.cyanDD, 0.55 * lit));
  const fy = top + Math.round(h * (1 - fluid));
  if (fluid > 0.01) {
    g.rect(x, fy, w, h - (fy - top), mix(C.cyanDD, C.cyanD, 0.25 + 0.75 * lit), 0.9);
    g.rect(x, fy, w, 1, mix(C.cyanD, C.cyan, lit));
    for (let i = 0; i < 7; i++) {                       // bubbles
      const sp = 9 + hash(i, 5) * 14, ph = (t * sp + hash(i, 6) * h) % h;
      const by = floorY - 8 - ph, bx = x + 3 + hash(i, 7) * (w - 6) + Math.sin(t * 2 + i) * 1.2;
      if (by > fy + 1) g.px(bx, by, mix(C.cyanD, C.white, 0.6 * lit + 0.1));
    }
  }
  return { x, top, w, h, fy };
}

/** The glass in front of whatever is in the tube: reflections, cracks, and light spilling out. */
export function tubeGlass(g, cx, floorY, t, o = {}) {
  const w = o.w ?? 34, h = o.h ?? 74, lit = o.lit ?? 1, crack = o.crack ?? 0;
  const x = Math.round(cx - w / 2), top = floorY - h - 8;
  g.rect(x, top, 2, h, C.navy, 0.7); g.rect(x + w - 2, top, 2, h, C.navy, 0.7);
  g.rect(x + 4, top + 3, 2, h - 6, C.white, 0.16 + 0.12 * lit); g.rect(x + 7, top + 6, 1, h - 16, C.white, 0.1);
  g.rect(x + w - 5, top + 10, 1, h - 24, C.white, 0.08);
  if (crack > 0) {
    const n = Math.round(crack * 7);
    for (let i = 0; i < n; i++) {
      let px = x + 4 + hash(i, 31) * (w - 8), py = top + 6 + hash(i, 32) * (h - 12);
      for (let k = 0; k < 4 + crack * 6; k++) {
        const nx = px + (hash(i, k, 33) - 0.5) * 9, ny = py + (hash(i, k, 34) - 0.3) * 8;
        if (nx > x + 1 && nx < x + w - 2 && ny > top + 1 && ny < top + h - 1) { g.line(px, py, nx, ny, C.white, 1, 0.55); px = nx; py = ny; }
      }
    }
  }
  if (lit > 0.05) g.glow(cx, top + h * 0.55, w * 1.5, C.cyanD, 0.32 * lit);
}

// ---------- the memory core's emblem ----------

// The hippocampus is named for the seahorse, so the center's memory store carries one.
export const SEAHORSE = [
  '....###....',
  '...#####...',
  '..##.####..',
  '.########..',
  '###..####..',
  '.....####..',
  '....#####..',
  '...######..',
  '..#######..',
  '..######...',
  '..#####....',
  '...####....',
  '....###....',
  '....###.##.',
  '....##...##',
  '....##.#.##',
  '.....####..',
];

// ---------- fire, smoke, blasts ----------

/** A burst: flash, fireball, then rising smoke. k is 0..1 through its life, r its size. */
export function explosion(g, x, y, k, r, seed = 0) {
  if (k <= 0 || k >= 1) return;
  if (k < 0.12) { g.glow(x, y, r * 3.2, C.white, 1 - k / 0.12); g.circ(x, y, r * (0.5 + k * 4), C.white); return; }
  const kk = (k - 0.12) / 0.88;
  g.glow(x, y - kk * r, r * 2.4, C.orange, 0.7 * (1 - kk));
  for (let i = 0; i < 9; i++) {
    const a = hash(i, seed, 1) * Math.PI * 2, d = r * (0.2 + hash(i, seed, 2) * 0.9) * (0.4 + kk * 0.8);
    const px = x + Math.cos(a) * d, py = y + Math.sin(a) * d * 0.7 - kk * r * 1.3;
    const rr = r * (0.55 - kk * 0.2) * (0.5 + hash(i, seed, 3) * 0.6);
    const heat = 1 - kk * 1.6 - hash(i, seed, 4) * 0.3;
    g.circ(px, py, rr, heat > 0.55 ? C.fire : heat > 0.25 ? C.orange : heat > 0 ? C.ember : 0x2a2530, heat > 0 ? 1 : 0.8 * (1 - kk));
  }
  for (let i = 0; i < 8; i++) {                       // thrown debris
    const a = -Math.PI * (0.1 + hash(i, seed, 5) * 0.8), v = r * (1.5 + hash(i, seed, 6) * 2.5);
    const px = x + Math.cos(a) * v * kk, py = y + Math.sin(a) * v * kk + kk * kk * r * 3;
    g.px(px, py, kk < 0.5 ? C.fire : 0x2a2530);
  }
}

/** A standing fire of width w at ground point (x, y). size 0..1. */
export function fire(g, x, y, w, size, t, seed = 0) {
  if (size <= 0) return;
  const ts = step(t, 10);
  for (let i = 0; i < w; i++) {
    const n = noise(i * 0.35 + seed, ts * 3.1, seed), hgt = (3 + n * 12) * size * (1 - Math.abs(i - w / 2) / (w / 2 + 1) * 0.6);
    for (let j = 0; j < hgt; j++) g.px(x - w / 2 + i, y - j, j < hgt * 0.3 ? C.fire : j < hgt * 0.65 ? C.orange : C.ember);
  }
  g.glow(x, y - 4, 10 + w * size, C.orange, 0.35 * size * (0.8 + 0.2 * hash(Math.floor(t * 12), seed)));
}

/** A column of smoke rising from (x, y), drifting with `wind` (pixels per unit height). */
export function smoke(g, x, y, t, o = {}) {
  const hgt = o.h ?? 60, wind = o.wind ?? 0.25, a = o.a ?? 0.5, c = o.c ?? 0x1a1a22, n = o.n ?? 14, seed = o.seed ?? 0;
  for (let i = 0; i < n; i++) {
    const k = ((t * (0.08 + hash(i, seed, 1) * 0.05) + hash(i, seed, 2)) % 1);
    const px = x + k * hgt * wind + Math.sin(k * 6 + i) * 3, py = y - k * hgt;
    g.circ(px, py, 2 + k * (o.spread ?? 7), c, a * (1 - k));
  }
}

/** Sparks spraying from a broken cable at (x, y). `on` gates the bursts. */
export function sparks(g, x, y, t, seed = 0, on = 1) {
  const burst = Math.floor(t * 3 + hash(seed, 9) * 10), k = (t * 3 + hash(seed, 9) * 10) % 1;
  if (hash(burst, seed, 1) > 0.45 * on) return;
  g.glow(x, y, 9, C.white, 0.6 * (1 - k));
  for (let i = 0; i < 7; i++) {
    const a = hash(burst, i, seed) * Math.PI * 2, v = 6 + hash(burst, i, seed + 1) * 16;
    g.px(x + Math.cos(a) * v * k, y + Math.sin(a) * v * k + k * k * 18, k < 0.5 ? C.white : C.amber);
  }
}

/** Falling snow or ash over the region; drift is sideways speed. */
export function snow(g, t, o = {}) {
  const n = o.n ?? 60, x0 = o.x ?? 0, y0 = o.y ?? 0, w = o.w ?? 320, h = o.h ?? 180, c = o.c ?? C.fog, a = o.a ?? 0.8;
  for (let i = 0; i < n; i++) {
    const sp = 6 + hash(i, 41) * 10;
    const y = (hash(i, 42) * h + t * sp) % h, x = (hash(i, 43) * w + t * (o.drift ?? 3) + Math.sin(t * 0.7 + i) * 3) % w;
    g.px(x0 + (x + w) % w, y0 + y, c, a * (0.4 + 0.6 * hash(i, 44)));
  }
}
