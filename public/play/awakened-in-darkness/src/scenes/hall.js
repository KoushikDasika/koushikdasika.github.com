// The rebuild hall, seen from the side: the main tube in the middle, a row of spent tubes behind it,
// the status board and the memory cache on the wall, the biomass tank on the left, power cells on the right.
// One function draws it in every state from working to dead; the options say how bad things are.

import { W, H, hash, clamp, lerp, mix, ramp, step } from '../engine.js';
import { C, TECH, figure, walkPose, runPose, bodyFront, tube, tubeGlass, SEAHORSE, fire, smoke, sparks, snow } from '../art.js';
import { pad } from '../story.js';

export const FL = 152;          // floor line
export const TUBE_X = 160;      // the main tube
const BG_TUBES = [58, 100, 220, 262];

const WALL = 0x141c33, SEAM = 0x0c1222, TRIM = 0x1e2a48;

/**
 * Options (all optional):
 *   damage 0..1   pwr bio mem 0..1 (what the board shows)   cycle
 *   lamp 0..1 ceiling lights (default follows pwr)   emergency 0..1 amber beacons   alarm 0..1 red pulse
 *   body  build layer in the main tube (see bodyFront)   missing 0..1 armour plates left off
 *   fluid 0..1   tubeLit 0..1   crack 0..1
 *   printing  arms at work, with lineY from the body   armBroken  right arm dead
 *   link  false once the cache cable is cut   boardMsg  text that replaces the gauges
 *   techs [{x, dir, mode: 'work'|'walk'|'run'|'dead', ph}]   people [{x, pose, pal, y}]
 *   snowfall 0..1   sky  colour seen through the roof   blast 0..1 white light through the roof
 */
export function hall(g, t, o = {}) {
  const dmg = o.damage ?? 0, pwr = o.pwr ?? 1, bio = o.bio ?? 1, mem = o.mem ?? 1;
  const lamp = o.lamp ?? clamp(pwr * 1.6), emer = o.emergency ?? 0, alarm = o.alarm ?? 0;
  const holed = dmg > 0.4, sky = o.sky ?? 0x3a1a1c, link = o.link ?? !holed;
  const ts = step(t, 12);
  const flick = (i) => (dmg > 0.3 && hash(Math.floor(t * 12), i, 3) < 0.1 + dmg * 0.25 ? 0.25 : 1);

  // --- walls, ceiling, floor ---
  g.rect(0, 0, W, H, WALL);
  g.rect(0, 0, W, 14, 0x0a0e1a);
  for (let x = 16; x < W; x += 32) g.rect(x, 14, 1, FL - 14, SEAM);
  g.rect(0, 62, W, 1, SEAM); g.rect(0, 120, W, 1, SEAM); g.rect(0, 121, W, 1, TRIM, 0.5);
  g.rect(0, 144, W, 8, SEAM);
  for (let x = 0; x < W; x += 8) g.rect(x, 141, 4, 2, 0x5a4a16);
  g.rect(0, 8, W, 2, TRIM); g.rect(0, 5, W, 1, 0x101830);
  g.rect(0, FL, W, H - FL, 0x0b1020); g.rect(0, FL, W, 1, 0x26335a);
  for (let i = 0; i < 6; i++) g.rect(0, FL + 3 + i * i * 0.9, W, 1, 0x101830);
  for (let x = -40; x < W + 40; x += 36) g.line(x + (x - 160) * 0.0, FL + 1, 160 + (x - 160) * 1.7, H, 0x101830);

  // --- the cable from the cache to the tube, along the ceiling ---
  g.rect(176, 16, 80, 2, 0x24406a); g.rect(254, 16, 2, 6, 0x24406a); g.rect(TUBE_X - 1, 14, 3, 46, 0x1c2742);
  g.rect(176, 16, 2, 44, 0x24406a);
  if (link && pwr > 0.05) for (let i = 0; i < 5; i++) { const k = (t * 0.9 + i / 5) % 1; g.px(254 - k * 78, 16, C.cyan); }

  // --- hole in the roof ---
  if (holed) {
    const hole = [184, 0, 190, 9, 199, 13, 206, 22, 215, 16, 226, 21, 233, 10, 240, 0];
    g.poly(hole, sky);
    g.poly([184, 0, 190, 9, 199, 13, 206, 22, 215, 16, 226, 21, 233, 10, 240, 0, 236, 0, 230, 8, 225, 17, 215, 12, 207, 18, 201, 10, 193, 6, 189, 0], mix(sky, 0, 0.45));
    g.line(199, 13, 203, 26, 0x0a0e1a); g.line(226, 21, 224, 31, 0x0a0e1a); g.line(215, 16, 216, 24, 0x2a3040);
    const was = g.add; g.add = true;
    g.poly([190, 4, 236, 4, 262, FL, 176, FL], mix(sky, C.white, 0.2), 0.07 + (o.blast ?? 0) * 0.5);
    g.add = was;
    // severed cable ends
    g.rect(184, 16, 56, 2, mix(sky, 0, 0.45));
    g.line(240, 17, 236, 30 + Math.sin(t * 2.1) * 1.5, 0x24406a); g.line(184, 17, 187, 27 + Math.sin(t * 1.7) * 1.5, 0x24406a);
  }

  // --- the fissure ---
  if (holed) {
    const pts = [[123, 14], [126, 30], [121, 47], [127, 66], [122, 88], [128, 109], [123, 131], [127, FL], [120, 164], [112, H]];
    for (let i = 0; i + 1 < pts.length; i++) {
      g.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0x04050a, i > 6 ? 4 : 2);
      g.line(pts[i][0] + 1, pts[i][1], pts[i + 1][0] + 1, pts[i + 1][1], C.redD, 1, 0.5 + 0.3 * Math.sin(t * 3 + i));
    }
    g.line(121, 47, 112, 52, 0x04050a); g.line(128, 109, 137, 114, 0x04050a); g.line(122, 88, 115, 96, 0x04050a);
  }

  // --- biomass tank ---
  const tk = { x: 9, top: FL - 74, w: 20, h: 66 };
  g.rect(tk.x - 2, FL - 8, tk.w + 4, 8, C.steel); g.rect(tk.x - 2, tk.top - 5, tk.w + 4, 5, C.steel); g.rect(tk.x - 2, tk.top - 5, tk.w + 4, 1, C.slate);
  g.rect(tk.x, tk.top, tk.w, tk.h, 0x14090f);
  const by = tk.top + Math.round(tk.h * (1 - bio));
  if (bio > 0.005) { g.rect(tk.x, by, tk.w, tk.h - (by - tk.top), 0xa83858); g.rect(tk.x, by, tk.w, 1, 0xe87090); for (let i = 0; i < 4; i++) g.px(tk.x + 3 + hash(i, 11) * 14, by + 3 + ((t * 5 + hash(i, 12) * 30) % Math.max(1, tk.h - (by - tk.top) - 3)), 0xe87090); }
  for (let i = 1; i < 4; i++) g.rect(tk.x + tk.w - 4, tk.top + tk.h * i / 4, 4, 1, C.slate);
  g.rect(tk.x + 2, tk.top + 2, 1, tk.h - 4, C.white, 0.15);
  g.text('BIO', tk.x + 4, FL - 6, C.fog);
  g.rect(tk.x + tk.w + 2, FL - 4, TUBE_X - 20 - tk.x - tk.w, 2, 0x24304a);
  if (o.printing && bio > 0.01) for (let i = 0; i < 8; i++) { const k = (t * 0.6 + i / 8) % 1; g.rect(tk.x + tk.w + 2 + k * 108, FL - 4, 3, 2, 0xa83858); }
  if (holed && bio > 0.02) {
    const ly = Math.max(by + 2, tk.top + 40);
    g.line(tk.x + tk.w - 6, ly - 6, tk.x + tk.w - 2, ly, C.white, 1, 0.5); g.line(tk.x + tk.w - 2, ly, tk.x + tk.w - 7, ly + 7, C.white, 1, 0.5);
    for (let y = ly; y < FL; y++) if (hash(y, Math.floor(t * 14)) < 0.8) g.px(tk.x + tk.w + (y - ly) * 0.06, y, 0xc04a6a);
  }
  if (holed) g.ellipse(tk.x + tk.w + 8, FL + 5, 6 + 16 * ramp(dmg, 0.4, 0.75), 2.5, 0x7a2440);

  // --- power cells ---
  const lit = pwr * 5;
  for (let i = 0; i < 5; i++) {
    const y = FL - 2 - (i + 1) * 12;
    g.rect(287, y, 26, 10, C.steel); g.rect(287, y, 26, 1, C.slate);
    const on = i < Math.floor(lit) || (i < lit && Math.floor(t * 3) % 2 === 0);
    g.rect(290, y + 3, 20, 4, on ? C.amber : 0x1a1410);
    if (on) g.glow(300, y + 5, 14, C.amberD, 0.4);
  }
  g.text('PWR', 294, FL - 70, C.fog);

  // --- the row of spent tubes behind ---
  BG_TUBES.forEach((x, i) => {
    if (holed && i === 2) {                                           // crushed under the fallen roof
      g.rect(x - 14, FL - 14, 28, 8, C.steel);
      for (let k = 0; k < 6; k++) g.line(x - 10 + k * 4, FL - 14, x - 12 + k * 4 + hash(k, 3) * 4, FL - 20 - hash(k, 4) * 14, C.cyanDD);
      return;
    }
    const l = [0.5, 0, 0.35, 0][i] * clamp(pwr * 1.5) * (holed ? 0.3 : 1) * flick(i + 20);
    g.oy -= 6;
    tube(g, x, FL, t + i * 3, { w: 22, h: 50, lit: l, fluid: l > 0.05 ? 0.9 : 0.12 });
    tubeGlass(g, x, FL, t, { w: 22, h: 50, lit: l * 0.6, crack: dmg > 0.3 ? dmg * (0.4 + hash(i, 9) * 0.6) : 0 });
    g.oy += 6;
  });

  // --- gantry and the two build arms ---
  g.rect(118, 44, 86, 3, C.steel); g.rect(118, 44, 86, 1, C.slate);
  g.rect(120, 14, 2, 30, C.steel); g.rect(200, 14, 2, 30, C.steel);
  const feet = FL - 16;
  const bob = Math.round(Math.sin(t * 1.3) * 1.2);
  const bodyY = feet - 27 + bob;

  // --- the main tube ---
  const tb = tube(g, TUBE_X, FL, t, { w: 36, h: 76, lit: (o.tubeLit ?? 1) * flick(40), fluid: o.fluid ?? 1 });
  let lineY = null;
  if ((o.body ?? 0) > 0) lineY = bodyFront(g, TUBE_X, bodyY, o.body, { small: true, missing: o.missing });
  if (o.ghost) o.ghost(g, TUBE_X, bodyY);
  if (o.printing && lineY !== null) { g.rect(tb.x + 2, lineY, tb.w - 4, 1, C.white, 0.9); g.glow(TUBE_X, lineY, 14, C.cyan, 0.6); }
  tubeGlass(g, TUBE_X, FL, t, { w: 36, h: 76, lit: (o.tubeLit ?? 1), crack: o.crack ?? 0 });

  for (const s of [-1, 1]) {
    const bx = TUBE_X + s * 30;
    const broken = o.armBroken && s === 1;
    const ty = broken ? 74 + Math.sin(t * 1.9) * 2 : (o.printing && lineY !== null ? lineY : 58 + Math.sin(t * 0.8 + s) * 1.5);
    const tx = broken ? bx + 5 + Math.sin(t * 1.9) * 2 : TUBE_X + s * 21;
    const ex = broken ? bx + 4 : bx + s * 9, ey = broken ? 60 : (46 + ty) / 2 + 2;
    g.rect(bx - 2, 46, 5, 3, C.slate);
    g.line(bx, 48, ex, ey, C.slate, 2); g.line(ex, ey, tx, ty, C.steel, 2); g.rect(ex - 1, ey - 1, 3, 3, C.fog);
    g.rect(tx - 1, ty - 1, 3, 3, o.printing && !broken ? C.amber : 0x30384c);
    if (o.printing && !broken && lineY !== null) g.glow(tx, ty, 7, C.amber, 0.8);
  }

  // --- console ---
  g.rect(186, FL - 13, 20, 13, C.steel); g.rect(186, FL - 13, 20, 1, C.slate); g.rect(188, FL - 17, 16, 5, 0x0a1420);
  if (pwr > 0.05) g.rect(189, FL - 16, 14, 3, hash(Math.floor(t * 6), 5) < 0.5 ? C.cyanD : C.cyan);

  // --- technicians and anyone else on the floor ---
  for (const k of o.techs || []) {
    if (k.mode === 'dead') figure(g, k.x, FL - 1, { dir: k.dir ?? 1, rot: -Math.PI / 2, lift: -8, thF: 0.3, shF: -0.2, uaF: -0.6, laF: -1.2, uaB: -1.9, laB: -0.8 }, TECH);
    else if (k.mode === 'walk') figure(g, k.x, FL, { dir: k.dir ?? 1, ...walkPose(step(t, 8) * 1.1 + (k.ph ?? 0)) }, TECH);
    else if (k.mode === 'run') figure(g, k.x, FL, { dir: k.dir ?? 1, ...runPose(step(t, 12) * 2.2 + (k.ph ?? 0), false) }, TECH);
    else figure(g, k.x, FL, { dir: k.dir ?? 1, uaF: 0.9 + Math.sin(ts * 5 + (k.ph ?? 0)) * 0.2, laF: 1.5, uaB: 0.5, laB: 1.3 }, TECH);
  }
  for (const k of o.people || []) figure(g, k.x, k.y ?? FL, k.pose, k.pal);

  // --- wreckage in front ---
  if (holed) {
    for (let i = 0; i < 26; i++) {
      const x = 192 + hash(i, 61) * 60, hgt = 3 + hash(i, 62) * 9 * (1 - Math.abs(x - 222) / 34), w = 4 + hash(i, 63) * 8;
      g.rect(x, FL + 2 - hgt, w, hgt + 2, [0x262d42, 0x1a2032, 0x333b55][i % 3]);
    }
    g.line(238, 14, 199, FL, 0x2a3348, 4); g.line(239, 14, 200, FL, 0x44506e, 1);
    fire(g, 228, FL - 6, 12, clamp((dmg - 0.4) * 3) * (o.fireSize ?? 1), t, 3);
    fire(g, 206, FL - 3, 7, clamp((dmg - 0.45) * 3) * (o.fireSize ?? 1) * 0.7, t, 4);
    if ((o.fireSize ?? 1) > 0.1) smoke(g, 228, FL - 16, t, { h: 110, wind: -0.08, a: 0.45, seed: 2 });
  }
  if (dmg > 0.6) fire(g, 70, FL - 1, 9, (dmg - 0.6) * 2 * (o.fireSize ?? 1), t, 7);

  // --- light the room ---
  const amb = mix(mix(0x3c4560, 0xaeb6c8, lamp), 0x5a2228, alarm * 0.5);
  const L = [
    { x: TUBE_X, y: 106, r: 78, c: 0x60fff0, i: 0.75 * (o.tubeLit ?? 1) * flick(40) },
    { x: 56, y: 40, r: 60, c: 0x60d0ff, i: pwr > 0.02 || emer > 0.2 ? 0.45 : 0 },
    { x: 272, y: 40, r: 50, c: mem > 0.5 ? 0x60d0ff : mem > 0.2 ? 0xffb040 : 0xff3040, i: pwr > 0.02 || emer > 0.2 ? 0.4 : 0 },
    { x: 300, y: 120, r: 46, c: 0xffb040, i: clamp(pwr * 2) * 0.6 },
    { x: 196, y: FL - 14, r: 26, c: 0x60fff0, i: pwr > 0.05 ? 0.35 : 0 },
  ];
  [60, 160, 260].forEach((x, i) => L.push({ x, y: 18, r: 120, c: 0xdfe8ff, i: lamp * 0.55 * flick(i) }));
  BG_TUBES.forEach((x, i) => L.push({ x, y: 112, r: 34, c: 0x60fff0, i: [0.5, 0, 0.35, 0][i] * clamp(pwr * 1.5) * (holed ? 0.3 : 1) * 0.6 }));
  if (emer > 0) for (const x of [112, 248]) L.push({ x: x + Math.cos(t * 3.5 + x) * 24, y: 26, r: 150, c: 0xff9a20, i: emer * (0.5 + 0.4 * Math.sin(t * 3.5 + x)) });
  if (alarm > 0) L.push({ x: 160, y: 60, r: 260, c: 0xff2030, i: alarm * (0.45 + 0.45 * Math.sin(t * 7)) });
  if (holed) {
    L.push({ x: 228, y: FL - 10, r: 130, c: 0xff8a30, i: clamp((dmg - 0.4) * 3) * (o.fireSize ?? 1) * (0.7 + 0.2 * hash(Math.floor(t * 12), 1)) });
    L.push({ x: 214, y: 10, r: 240, c: mix(sky, C.white, 0.45), i: 0.9 + (o.blast ?? 0) * 2.5 });
  }
  if (o.lights) L.push(...o.lights);
  g.light(amb, L);

  // --- things that shine by themselves ---
  [60, 160, 260].forEach((x, i) => { const k = lamp * flick(i); g.rect(x - 8, 12, 16, 3, mix(0x1a2030, 0xeaf2ff, k)); if (k > 0.1) g.glow(x, 15, 26, 0xbfd0ff, 0.35 * k); });
  if (emer > 0) for (const x of [112, 248]) { g.rect(x - 2, 14, 5, 4, C.amber); g.glow(x, 16, 12, C.amber, emer * (0.5 + 0.5 * Math.sin(t * 3.5 + x))); }
  board(g, t, o);
  cache(g, t, mem, pwr > 0.02 || emer > 0.2, link);
  if (holed) { sparks(g, 236, 30, t, 1, 1); sparks(g, 187, 27, t, 2, 0.6); }
  if (o.armBroken) sparks(g, TUBE_X + 34, 60, t, 3, 0.8);
  if ((o.snowfall ?? 0) > 0) {
    snow(g, t, { x: 176, y: 0, w: 90, h: FL, n: Math.round(46 * o.snowfall), drift: 2, c: 0xc8d2e6 });
    g.ellipse(222, FL - 2, 30 * o.snowfall, 3.5 * o.snowfall, 0xaab6cf, 0.9);
  }
}

/** The status board on the left wall. */
function board(g, t, o) {
  const x = 14, y = 22, w = 84, h = 38;
  const pwr = o.pwr ?? 1, on = pwr > 0.02 || (o.emergency ?? 0) > 0.2 || o.boardMsg;
  g.rect(x - 2, y - 2, w + 4, h + 4, C.steel); g.rect(x - 2, y - 2, w + 4, 1, C.slate);
  g.rect(x, y, w, h, on ? 0x061018 : 0x05070c);
  if (!on) return;
  const dmg = o.damage ?? 0, jit = dmg > 0.4 && hash(Math.floor(t * 9), 77) < dmg * 0.4 ? Math.round((hash(Math.floor(t * 9), 78) - 0.5) * 6) : 0;
  const col = (v) => (v > 0.4 ? C.cyan : v > 0.15 ? C.amber : C.alarm);
  g.clip(x, y, w, h);
  g.text('RC-7 REBUILD', x + 4 + jit, y + 3, C.cyanD);
  g.text('CYCLE ' + pad(o.cycle ?? 0), x + 4, y + 10, C.white);
  if (o.boardMsg) {
    const blink = Math.floor(t * 2.5) % 2 === 0;
    g.rect(x + 3, y + 18, w - 6, 15, o.boardCol ?? C.alarm, blink ? 0.9 : 0.35);
    g.textC(o.boardMsg, x + w / 2, y + 23, blink ? 0x05070c : C.white);
  } else {
    [['PWR', pwr], ['BIO', o.bio ?? 1], ['MEM', o.mem ?? 1]].forEach(([n, v], i) => {
      const yy = y + 18 + i * 6, c = col(v), low = v <= 0.15 && Math.floor(t * 4) % 2 === 0;
      g.text(n, x + 4, yy, low ? C.white : c);
      g.rect(x + 18, yy, 62, 5, 0x0c1c28);
      for (let k = 0; k < 15; k++) if (k < Math.ceil(v * 15 - 0.001) && v > 0.004) g.rect(x + 19 + k * 4, yy + 1, 3, 3, c);
    });
  }
  g.unclip();
  g.glow(x + w / 2, y + h / 2, 46, C.cyanD, 0.22);
}

/** The memory cache on the right wall, with its seahorse. */
function cache(g, t, mem, on, link) {
  const x = 242, y = 20, w = 62, h = 40;
  g.rect(x - 2, y - 2, w + 4, h + 4, C.steel); g.rect(x - 2, y - 2, w + 4, 1, C.slate);
  g.rect(x, y, w, h, on ? 0x061018 : 0x05070c);
  if (!on) return;
  const c = mem > 0.5 ? C.cyan : mem > 0.2 ? C.amber : C.alarm;
  const rows = SEAHORSE.map((r, j) => (mem < 0.5 && hash(j, Math.floor(t * 6)) < (0.5 - mem) * 1.2 ? (hash(j, 5) < 0.5 ? '...........' : r.slice(3) + '...') : r));
  g.sprite(rows, x + 6, y + 12, { '#': c });
  g.text('CACHE', x + 24, y + 4, C.fog);
  g.text(Math.round(mem * 100) + '%', x + 24, y + 12, c, 2);
  for (let i = 0; i < 18; i++) {
    const good = i < mem * 18;
    g.rect(x + 24 + (i % 9) * 4, y + 26 + Math.floor(i / 9) * 4, 3, 3, good ? (hash(i, Math.floor(t * 5)) < 0.75 ? c : mix(c, 0, 0.6)) : 0x1a0c12);
  }
  if (!link && Math.floor(t * 2.5) % 2 === 0) { g.rect(x + 2, y + 34, w - 4, 6, C.alarm); g.textC('NO LINK', x + w / 2, y + 35, 0x05070c); }
  g.glow(x + w / 2, y + h / 2, 40, mix(c, 0, 0.5), 0.25);
}

/**
 * The main tube close up, at double size: the body takes the whole height of the frame.
 * Options: body, missing, fluid, lit, crack, printing, alarm, dark 0..1, label (text beside the tube),
 *          stall (print line jitters in place), ghost(g, cx, y) to draw something in place of a body.
 */
export function tubeClose(g, t, o = {}) {
  const lit = o.lit ?? 1, dark = o.dark ?? 0;
  g.rect(0, 0, W, H, 0x0c1222);
  // soft lights of the hall behind, out of focus
  for (let i = 0; i < 9; i++) {
    const x = hash(i, 81) * W, y = 20 + hash(i, 82) * 120, r = 8 + hash(i, 83) * 16;
    g.glow(x, y, r, [C.cyanD, 0x304a80, C.amberD][i % 3], (0.35 + 0.2 * Math.sin(t * 0.7 + i)) * (1 - dark) * (o.alarm ? 0.4 : 1));
  }
  for (let x = 40; x < W; x += 80) g.rect(x, 0, 2, H, 0x080c18, 0.7);
  g.z = 2;
  const cx = 80, fl = 89;
  const tb = tube(g, cx, fl, t, { w: 42, h: 72, lit, fluid: o.fluid ?? 1 });
  const y = fl - 8 - 16 - 45 + 10 + Math.round(Math.sin(t * 1.3));
  let lineY = null;
  if ((o.body ?? 0) > 0) lineY = bodyFront(g, cx, y, o.body, { missing: o.missing });
  if (o.ghost) o.ghost(g, cx, y);
  if (o.stall && lineY === null) lineY = o.stall;
  if (o.printing && lineY !== null) {
    const ly = Math.round(lineY);
    g.rect(tb.x + 1, ly, tb.w - 2, 1, C.white, 0.95);
    g.z = 1; g.glow(cx * 2, ly * 2, 46, C.cyan, 0.5);
    for (let i = 0; i < 6; i++) g.px(cx * 2 + (hash(i, Math.floor(t * 12)) - 0.5) * 60, ly * 2 - hash(i + 9, Math.floor(t * 12)) * 9, C.white);
    g.z = 2;
    for (const s of [-1, 1]) {                                        // emitter heads on the arms
      g.rect(cx + s * 24 - 2, ly - 2, 5, 5, C.steel); g.rect(cx + s * 22 - (s > 0 ? 0 : 1), ly, 2, 1, C.amber);
      g.line(cx + s * 26, ly, cx + s * 44, ly - 22, C.slate, 2);
    }
  }
  tubeGlass(g, cx, fl, t, { w: 42, h: 72, lit, crack: o.crack ?? 0 });
  g.z = 1;
  const A = mix(0x4a5068, 0x1c2030, dark);
  const L = [{ x: 160, y: 96, r: 130, c: 0x70fff0, i: 0.9 * lit }];
  if (o.alarm) L.push({ x: 160, y: 40, r: 300, c: 0xff2030, i: o.alarm * (0.5 + 0.4 * Math.sin(t * 7)) });
  if (o.printing && lineY !== null) L.push({ x: 160, y: lineY * 2, r: 70, c: 0xffffff, i: 0.6 });
  g.light(mix(A, 0x4a1418, (o.alarm ?? 0) * 0.5), L);
  return { lineY: lineY === null ? null : lineY * 2 };
}
