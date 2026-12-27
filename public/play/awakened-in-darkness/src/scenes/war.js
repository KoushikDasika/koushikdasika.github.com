// The war outside: the battlefield where he keeps dying, the rebuild center seen from the ridge,
// and the center's own map of the relay chain that carries his mind home.

import { W, H, hash, noise, clamp, lerp, mix, ramp, step, smooth } from '../engine.js';
import { C, BLUE, RED, figure, runPose, aimPose, explosion, fire, smoke, snow, SEAHORSE } from '../art.js';
import { beat } from '../story.js';

export const GROUND = 150;

// ---------- battlefield ----------

/**
 * Sky, ruins, the far fight and the ground. The caller draws the hero on top, then calls battleFront.
 *   T     song time (drives flashes on the drums)     scroll  camera travel in pixels
 *   heat  0..1 how fierce the fighting is             walker  0..1 the red walker's march across the back
 *   tower {x, alive} the blue relay mast in the middle distance (x in world pixels)
 */
export function battleBack(g, t, T, o = {}) {
  const sc = o.scroll ?? 0, heat = o.heat ?? 1, k = beat(T, 'kick', 0.25);
  g.vgrad(0, 0, W, 112, 0x160d2a, 0xb8431c);
  g.vgrad(0, 112, W, 40, 0xb8431c, 0x5a1a14);
  // smoke bands
  for (let y = 10; y < 110; y += 2) for (let x = 0; x < W; x += 2) {
    const n = noise((x + sc * 0.1 + t * 3) * 0.02, y * 0.06, 5);
    if (n > 0.55) g.rect(x, y, 2, 2, 0x140a18, (n - 0.55) * 1.6);
  }
  // gun flashes along the horizon, on the kick drum
  const slot = Math.floor(T * 6);
  for (let i = 0; i < 3; i++) if (hash(slot, i, 1) < 0.5 * heat) g.glow(hash(slot, i, 2) * W, 104 + hash(slot, i, 3) * 10, 20 + 40 * k, C.fire, 0.3 + 0.7 * k);
  // far skyline
  for (let i = 0; i < 40; i++) {
    const x = ((i * 23 - sc * 0.15) % (W + 60) + W + 60) % (W + 60) - 30, hgt = 10 + hash(i, 21) * 34, w = 8 + hash(i, 22) * 14;
    g.rect(x, 118 - hgt, w, hgt + 6, 0x3a1622);
    if (hash(i, 23) < 0.5) g.rect(x + w * 0.3, 118 - hgt - 4, w * 0.3, 4, 0x3a1622);
    if (hash(i, 24) < 0.4) g.poly([x, 118 - hgt, x + w, 118 - hgt, x + w, 118 - hgt + 6], 0x7a2c20);
  }
  // the red walker, marching in the middle distance
  if (o.walker !== undefined) walker(g, lerp(W + 40, -60, o.walker) - sc * 0.1, 132, t, 1);
  // the blue relay mast
  if (o.tower) relayMast(g, o.tower.x - sc * 0.4, 134, t, o.tower.alive, 0.8);
  // middle ruins
  for (let i = 0; i < 26; i++) {
    const x = ((i * 37 - sc * 0.4) % (W + 80) + W + 80) % (W + 80) - 40, hgt = 14 + hash(i, 31) * 30, w = 12 + hash(i, 32) * 18;
    g.rect(x, 138 - hgt, w, hgt + 4, 0x1e0e18);
    for (let j = 0; j < 3; j++) if (hash(i, j, 33) < 0.5) g.rect(x + 2 + j * 4, 138 - hgt + 4 + hash(i, j, 34) * (hgt - 10), 2, 3, hash(i, j, 35) < 0.25 ? C.orange : 0x0c060c);
    if (hash(i, 36) < 0.5) g.poly([x, 138 - hgt, x + w * 0.6, 138 - hgt - 7, x + w * 0.4, 138 - hgt], 0x1e0e18);
  }
  // fighters in the middle distance: small, dark, both sides
  for (let i = 0; i < 7; i++) {
    const blue = i % 3 !== 0, speed = blue ? 26 : -14;
    const x = (((hash(i, 41) * 500 + t * speed - sc * 0.7) % 420) + 420) % 420 - 50, y = 141 + (i % 2);
    const pal = blue ? { ...BLUE, dark: 0x160e20, mid: 0x1e142c, light: 0x281c3a, visor: 0x9a6420, gun: 0x100a16 } : { ...RED, dark: 0x1c0810, mid: 0x2a0c16, light: 0x3a101c, visor: 0x9a8a8a, gun: 0x100a16 };
    const f = figure(g, x, y, { dir: blue ? 1 : -1, ...(blue ? runPose(step(t, 12) * 2 + i * 0.3) : aimPose(0, i % 2 === 0)) }, pal);
    if (!blue && f.muzzle && hash(Math.floor(T * 9), i) < 0.3 * heat) { g.glow(f.muzzle[0], f.muzzle[1], 5, C.orange, 1); g.line(f.muzzle[0], f.muzzle[1], f.muzzle[0] - 30, f.muzzle[1] + 1, C.red, 1, 0.8); }
  }
  g.rect(0, 96, W, 54, 0x7a2418, 0.28);                      // haze between the far fight and the near ground
  // ground
  g.rect(0, GROUND - 6, W, 6, 0x180a12);
  g.rect(0, GROUND, W, H - GROUND, 0x0e060c);
  for (let i = 0; i < 60; i++) {
    const x = ((i * 31 - sc) % (W + 40) + W + 40) % (W + 40) - 20;
    g.rect(x, GROUND + hash(i, 51) * 26, 3 + hash(i, 52) * 10, 1, 0x241018);
    if (i % 5 === 0) g.rect(x, GROUND - 2 - hash(i, 53) * 3, 5 + hash(i, 54) * 8, 3 + hash(i, 53) * 3, 0x180a12);
  }
  // tracers
  for (let i = 0; i < 6; i++) {
    const s = Math.floor(T * 5 + i * 0.37), kk = (T * 5 + i * 0.37) % 1;
    if (hash(s, i, 61) > 0.55 * heat) continue;
    const y = 96 + hash(s, i, 62) * 44, right = hash(s, i, 63) < 0.5;
    const x = right ? kk * (W + 60) - 30 : W + 30 - kk * (W + 60);
    g.line(x, y, x + (right ? -14 : 14), y + (hash(s, i, 64) - 0.5) * 3, right ? C.cyan : C.red, 1, 0.9);
  }
}

/** Shell bursts on the drums, the foreground wire, haze and firelight. Call after the hero is drawn. */
export function battleFront(g, t, T, o = {}) {
  const sc = o.scroll ?? 0, heat = o.heat ?? 1;
  for (let i = 0; i < 4; i++) {                              // shell bursts, each lasting 0.7 s
    const s = Math.floor(T * 1.6 + i * 0.25), kk = ((T * 1.6 + i * 0.25) % 1);
    if (hash(s, i, 71) > 0.6 * heat) continue;
    explosion(g, 30 + hash(s, i, 72) * (W - 60), GROUND - 2 - hash(s, i, 73) * 6, kk, 7 + hash(s, i, 74) * 7, s + i);
  }
  for (let i = 0; i < 9; i++) {                              // wire and stakes close to the camera
    const x = ((i * 67 - sc * 1.5) % (W + 100) + W + 100) % (W + 100) - 50;
    g.line(x, H, x + 3, H - 16 - hash(i, 81) * 6, 0x050307, 2); g.line(x + 3, H - 14, x + 67, H - 10 - hash(i + 1, 81) * 6, 0x050307);
  }
  g.light(0x8a7a86, [{ x: W / 2, y: 112, r: 240, c: 0xffa060, i: 0.5 + 0.5 * beat(T, 'kick', 0.3) * heat }]);
}

/** A two-legged red war machine. s is scale-ish: 1 for the distant one. */
export function walker(g, x, y, t, s = 1, dead = false, cover = 0) {
  const ph = dead ? 0.3 : step(t, 8) * 0.55, c = dead ? mix(0x2a0e18, 0x1a1c28, cover) : 0x4a1320, d = dead ? 0x160810 : 0x2a0a14;
  const lift = (o) => (dead ? 0 : Math.max(0, Math.sin((ph + o) * Math.PI * 2)) * 5);
  const sw = (o) => (dead ? 4 : Math.cos((ph + o) * Math.PI * 2) * 7);
  const hy = y - 26 * s - (dead ? -8 : Math.abs(Math.sin(ph * Math.PI * 2)) * 1.5);
  for (const o of [0, 0.5]) {
    const fx = x + sw(o) * s, fy = y - lift(o) * s;
    g.line(x, hy, x + (o ? 5 : -5) * s + sw(o) * 0.3, hy + 13 * s, d, 3); g.line(x + (o ? 5 : -5) * s + sw(o) * 0.3, hy + 13 * s, fx, fy, o ? c : d, 3);
    g.rect(fx - 4, fy - 1, 9, 3, d);
  }
  g.rect(x - 12 * s, hy - 12 * s, 24 * s, 13 * s, c); g.rect(x - 12 * s, hy - 12 * s, 24 * s, 2, dead ? mix(0x3a1420, 0xc4cee2, cover) : 0x7a2030);
  g.rect(x - 16 * s, hy - 6 * s, 6 * s, 4 * s, d); g.rect(x - 24 * s, hy - 5 * s, 9 * s, 2, 0x16080c);
  if (!dead) { g.rect(x - 9 * s, hy - 8 * s, 6 * s, 2 * s, C.white); g.glow(x - 6 * s, hy - 7 * s, 8, C.red, 0.9); }
  return { gun: [x - 24 * s, hy - 4 * s] };
}

/** A blue relay mast with its dish and marker light. */
export function relayMast(g, x, y, t, alive = true, s = 1, burning = true) {
  const hgt = 46 * s, c = 0x16223a;
  if (!alive) {
    g.line(x - 2, y, x, y - hgt * 0.4, c, 2); g.line(x + 2, y, x, y - hgt * 0.4, c, 2);
    g.line(x, y - hgt * 0.4, x + hgt * 0.5, y - hgt * 0.25, c, 2);
    if (burning) { fire(g, x, y - hgt * 0.4, 5, 0.6, t, x | 0); smoke(g, x, y - hgt * 0.4, t, { h: 50, a: 0.4, seed: x | 0, n: 8 }); }
    return;
  }
  g.line(x - 4 * s, y, x, y - hgt, c, 1); g.line(x + 4 * s, y, x, y - hgt, c, 1); g.rect(x, y - hgt, 1, hgt, c);
  for (let i = 1; i < 5; i++) g.rect(x - 3 * s * (1 - i / 5) - 1, y - hgt * i / 5, 6 * s * (1 - i / 5) + 2, 1, c);
  g.ellipse(x - 3, y - hgt + 6, 3, 4, 0x2a3a5c); g.px(x - 4, y - hgt + 6, C.cyan);
  if (Math.floor(t * 2) % 2 === 0) { g.px(x, y - hgt - 1, C.cyan); g.glow(x, y - hgt - 1, 6, C.cyan, 0.8); }
}

/**
 * The mind leaving a fallen body: a thin beam climbing from the helmet, with packets riding it.
 * k 0..1 is how far the beam has climbed; `to` is where it bends toward (the relay mast).
 */
export function uplink(g, x, y, k, t, to, bad = 0) {
  if (k <= 0) return;
  const top = lerp(y, to ? to[1] : -10, clamp(k * 1.6));
  g.glow(x, y, 10 + 6 * Math.sin(t * 20), C.cyan, 0.9);
  for (let yy = y; yy > top; yy--) {
    const jx = bad > 0 && hash(yy, Math.floor(t * 14)) < bad ? (hash(yy, 7) - 0.5) * 8 * bad : 0;
    const xx = to ? lerp(x, to[0], Math.pow((y - yy) / Math.max(1, y - to[1]), 2)) : x;
    g.px(xx + jx, yy, hash(yy, Math.floor(t * 20)) < 0.75 - bad * 0.4 ? C.white : C.cyan);
    if ((yy + Math.floor(t * 60)) % 9 === 0) g.rect(xx + jx - 1, yy - 1, 3, 2, C.cyan);
  }
  g.glow(to ? lerp(x, to[0], Math.pow(clamp(k * 1.6), 2)) : x, top, 6, C.white, 0.8);
}

// ---------- the rebuild center from outside ----------

/**
 * The center on its ridge.
 *   damage pwr       as in the hall                 heat  0..1 the war on the horizon
 *   mood   'war' | 'ash' | 'snow'                   cover 0..1 snow lying on the ground and roof
 *   mastsDead  how many of the four relay masts on the ridge are down
 *   beam 0..1  the incoming signal reaching the dish (0 none)
 *   strike {k, x}  a red bomb falling on the roof: k 0..1, impact at k = 0.5
 *   walkers 0..1   red machines advancing from the left     flak  blue guns answering
 */
export function exterior(g, t, T, o = {}) {
  const dmg = o.damage ?? 0, pwr = o.pwr ?? 1, heat = o.heat ?? 1, mood = o.mood ?? 'war', cover = o.cover ?? 0;
  const k = beat(T, 'kick', 0.25) * heat;
  const skyTop = { war: 0x0c0a22, ash: 0x15141c, snow: 0x1a2030 }[mood], skyLow = { war: 0x8a2a18, ash: 0x4a2a22, snow: 0x4a566e }[mood];
  g.vgrad(0, 0, W, 118, skyTop, skyLow);
  for (let i = 0; i < 70; i++) { const y = hash(i, 2) * 80; if (hash(i, 3) > y / 90) g.px(hash(i, 1) * W, y, C.white, 0.3 + 0.5 * hash(i, 4) * (mood === 'ash' ? 0.3 : 1)); }
  for (let y = 30; y < 116; y += 2) for (let x = 0; x < W; x += 2) {
    const n = noise((x + t * 2) * 0.018, y * 0.05, 9);
    if (n > 0.6) g.rect(x, y, 2, 2, mood === 'snow' ? 0x2a3348 : 0x1a0c14, (n - 0.6) * 1.5);
  }
  const slot = Math.floor(T * 6);
  for (let i = 0; i < 3; i++) if (hash(slot, i, 1) < 0.6 * heat) g.glow(hash(slot, i, 2) * 150, 112 + hash(slot, i, 3) * 6, 16 + 40 * k, C.fire, 0.25 + 0.7 * k);
  // far mountains
  for (let x = 0; x < W; x++) { const hgt = 14 + noise(x * 0.03, 0, 3) * 26 + noise(x * 0.11, 0, 4) * 6; g.rect(x, 120 - hgt, 1, hgt + 2, mix(0x1a1428, skyLow, 0.25)); if (cover > 0 && noise(x * 0.11, 0, 4) > 0.45) g.rect(x, 120 - hgt, 1, 2, 0x8a94ac, cover); }
  // red craft crossing
  if (o.craft !== undefined) for (let i = 0; i < 3; i++) { const x = lerp(-40, W + 60, o.craft) - i * 34, y = 26 + i * 9; g.poly([x, y, x + 14, y - 2, x + 22, y + 1, x + 12, y + 3], 0x3a0e18); g.px(x + 1, y, C.red); }
  // ridge with the relay masts receding toward the front
  for (let x = 0; x < W; x++) { const y = 126 - smooth(x, 60, 240) * 14 + noise(x * 0.05, 1, 6) * 5; g.rect(x, y, 1, H - y, mix(0x120d1a, 0x5a6684, cover * 0.75)); if (cover > 0) g.rect(x, y, 1, 1 + cover * 2, 0xb4c0d8, cover); }
  [[18, 126, 0.45], [50, 126, 0.55], [86, 124, 0.7], [124, 119, 0.85]].forEach(([x, y, s], i) => relayMast(g, x, y, t + i * 0.3, i >= (o.mastsDead ?? 0), s, (o.fireSize ?? 1) > 0.3));

  // --- the center ---
  const bx = 150, by = 142, conc = 0x252d44, concD = 0x181e30, concL = 0x36405c;
  g.poly([bx - 10, by, bx + 2, 96, bx + 122, 96, bx + 134, by], conc);
  g.rect(bx + 2, 96, 120, 2, concL);
  g.rect(bx + 28, 74, 72, 22, conc); g.rect(bx + 28, 74, 72, 2, concL); g.rect(bx + 28, 76, 3, 20, concD);
  g.rect(bx + 54, 52, 22, 22, conc); g.rect(bx + 54, 52, 22, 2, concL); g.ellipse(bx + 65, 52, 11, 5, conc); g.rect(bx + 55, 48, 20, 1, concL);
  for (let i = 0; i < 5; i++) g.poly([bx + 6 + i * 26, by, bx + 12 + i * 26, 100, bx + 16 + i * 26, 100, bx + 16 + i * 26, by], concD);
  g.text('RC-7', bx + 96, 80, 0x8a94ac);
  // windows and the door
  const wl = clamp(pwr * 1.4);
  for (let i = 0; i < 9; i++) { const on = hash(i, 91) < wl + 0.02 && !(dmg > 0.4 && i > 4 && i < 8); g.rect(bx + 20 + i * 11, 106, 7, 3, on ? (pwr < 0.12 ? C.amber : C.cyan) : 0x0a0e18); if (on) g.glow(bx + 23 + i * 11, 107, 7, pwr < 0.12 ? C.amberD : C.cyanD, 0.6); }
  for (let i = 0; i < 4; i++) { const on = hash(i, 92) < wl; g.rect(bx + 36 + i * 15, 82, 8, 3, on ? C.cyan : 0x0a0e18); }
  const pulse = pwr > 0.005 ? (pwr < 0.1 ? (Math.floor(t * 1.2) % 2 === 0 ? 1 : 0.1) : 1) : 0;
  g.rect(bx + 58, 58, 14, 4, mix(0x0a0e18, pwr < 0.1 ? C.amber : C.cyan, pulse)); if (pulse > 0.5) g.glow(bx + 65, 60, 16, pwr < 0.1 ? C.amber : C.cyan, 0.6);
  g.rect(bx + 54, 118, 24, 24, concD); g.rect(bx + 56, 120, 20, 22, 0x0c1018); g.rect(bx + 65, 120, 1, 22, concD);
  for (let i = 0; i < 5; i++) g.rect(bx + 56 + i * 4, 120, 2, 2, 0x5a4a16);
  // the dish
  const dishOk = dmg < 0.9;
  g.rect(bx + 14, 70, 2, 26, concD);
  if (dishOk) { g.poly([bx + 4, 58, bx + 9, 54, bx + 22, 72, bx + 17, 76], 0x4a5674); g.line(bx + 6, 56, bx + 20, 74, 0x8a94ac); g.line(bx + 13, 65, bx + 6, 68, 0x8a94ac); if (pwr > 0.02) g.px(bx + 6, 68, C.cyan); }
  else { g.line(bx + 15, 72, bx + 4, 88, 0x4a5674, 2); g.poly([bx - 2, 84, bx + 8, 86, bx + 6, 94, bx - 4, 92], 0x4a5674); }
  if ((o.beam ?? 0) > 0) {                                  // the signal arriving from the nearest mast
    const a = [124, 78], b = [bx + 6, 68], n = 30;
    for (let i = 0; i <= n * o.beam; i++) { const kk = i / n; g.px(lerp(a[0], b[0], kk), lerp(a[1], b[1], kk) - Math.sin(kk * Math.PI) * 6 + (hash(i, Math.floor(t * 20)) - 0.5) * (o.beamBad ?? 0) * 8, (i + Math.floor(t * 30)) % 4 < 2 ? C.white : C.cyan); }
    if (o.beam >= 1) g.glow(b[0], b[1], 9, C.cyan, 0.9);
  }
  // searchlights and flak while the center can still fight
  if (o.flak && pwr > 0.2) for (let i = 0; i < 2; i++) {
    const a = -Math.PI / 2 + Math.sin(t * 0.5 + i * 2) * 0.7, x0 = bx + 34 + i * 62, was = g.add; g.add = true;
    g.poly([x0, 74, x0 + Math.cos(a - 0.05) * 160, 74 + Math.sin(a - 0.05) * 160, x0 + Math.cos(a + 0.05) * 160, 74 + Math.sin(a + 0.05) * 160], 0x9ab0e0, 0.12); g.add = was;
    const s = Math.floor(T * 8 + i * 0.5), kk = (T * 8 + i * 0.5) % 1;
    if (hash(s, i, 5) < 0.6) g.line(x0 + Math.cos(a) * kk * 120, 74 + Math.sin(a) * kk * 120, x0 + Math.cos(a) * (kk * 120 + 8), 74 + Math.sin(a) * (kk * 120 + 8), C.cyan);
  }
  // damage
  if (dmg > 0.4) {
    g.poly([bx + 74, 96, bx + 80, 104, bx + 88, 100, bx + 94, 110, bx + 102, 101, bx + 108, 96], 0x05060a);
    g.poly([bx + 78, 74, bx + 84, 82, bx + 92, 78, bx + 100, 74], 0x05060a);
    const fs = (o.fireSize ?? 1) * clamp((dmg - 0.4) * 4);
    fire(g, bx + 90, 100, 14, fs, t, 11); if (fs > 0.05) smoke(g, bx + 90, 92, t, { h: 90, wind: 0.5, a: 0.55, n: 18, spread: 10, seed: 4 });
    g.line(bx + 40, 100, bx + 46, 118, 0x0c1018); g.line(bx + 46, 118, bx + 42, 136, 0x0c1018); g.line(bx + 112, 104, bx + 118, 130, 0x0c1018);
  }
  if (dmg > 0.7) { fire(g, bx + 30, 96, 8, (o.fireSize ?? 1) * 0.6, t, 12); g.poly([bx + 30, 74, bx + 38, 80, bx + 44, 74], 0x05060a); }
  if (cover > 0) { g.rect(bx + 2, 95, 72, 2, 0xb8c2d8, cover); g.rect(bx + 28, 73, 50, 2, 0xb8c2d8, cover); g.ellipse(bx + 65, 49, 10, 2, 0xb8c2d8, cover); }

  // --- foreground: trench, wrecks, dead trees; the red advance ---
  for (let x = 0; x < W; x++) { const y = 152 + noise(x * 0.04, 2, 8) * 10 - smooth(x, 200, 320) * 6; g.rect(x, y, 1, H - y, mix(0x0a0710, 0x7884a2, cover * 0.8)); if (cover > 0) g.rect(x, y, 1, 1 + cover * 2, 0xc4cee2, cover * 0.9); }
  [[26, 150], [96, 156], [292, 148]].forEach(([x, y], i) => { g.line(x, y + 8, x + (i - 1) * 2, y - 16, 0x0a0710, 2); g.line(x + (i - 1), y - 8, x + 7, y - 15, 0x0a0710); g.line(x + (i - 1), y - 11, x - 6, y - 19, 0x0a0710); });
  if ((o.walkers ?? 0) > 0) {
    const w = o.walkers, halted = o.walkersDead;
    walker(g, lerp(-40, 96, clamp(w * 1.2)), 150, t, 1.2, halted, cover); walker(g, lerp(-90, 40, clamp(w * 1.1)), 154, t + 0.4, 1.4, halted, cover);
    for (let i = 0; i < 6; i++) { const x = lerp(-30 - i * 22, 110 - i * 16, clamp(w * 1.15)), y = 156 + (i % 3) * 3; if (!halted) figure(g, x, y, { dir: 1, ...runPose(step(t, 12) * 2 + i * 0.37) }, { ...RED, mid: 0x47101c, light: 0x9c1f2e }); }
  }
  if (o.strike) {
    const s = o.strike, tx = s.x ?? bx + 90, ty = 98;
    if (s.k < 0.5) { const kk = s.k / 0.5, x = lerp(tx - 90, tx, kk), y = lerp(-20, ty, kk * kk); g.line(x, y, x - 10, y - 14, 0xffe0a0); g.line(x - 10, y - 14, x - 30, y - 44, C.orange, 1, 0.6); g.glow(x, y, 7, C.fire, 1); }
    else explosion(g, tx, ty, (s.k - 0.5) / 0.5, 22, 5);
  }
  if (mood === 'snow' || cover > 0) snow(g, t, { n: 90, drift: 6, c: 0xc8d2e6, a: Math.max(cover, 0.3) });
  const amb = { war: 0x9a8a96, ash: 0x80808c, snow: 0x8a94ac }[mood];
  const L = [{ x: 80, y: 116, r: 200, c: 0xffa060, i: 0.5 * k }];
  if (dmg > 0.4) L.push({ x: bx + 90, y: 96, r: 90, c: 0xff8a30, i: (o.fireSize ?? 1) * 0.8 });
  if (o.strike && o.strike.k >= 0.5) L.push({ x: bx + 90, y: 98, r: 320, c: 0xffffff, i: 2.5 * (1 - (o.strike.k - 0.5) / 0.5) });
  g.light(amb, L);
}

// ---------- the center's map of the relay chain ----------

const NODES = [[30, 118], [74, 96], [118, 110], [160, 78], [204, 98], [248, 70], [290, 84]];
const STOP_SHORT = 0.2;    // how far before a lost relay the signal halts, as a share of one hop
const CACHE_Y = 34;        // top of the memory-store icon, which sits above RC-7 on the map

/**
 * The transfer as the center sees it: his signal hopping mast to mast from the front to RC-7.
 *   go 0..1     how far along the chain the packet would have got. It cannot pass a lost relay:
 *               it stops just short of the first one, and nothing reaches RC-7.
 *   dead        array of node indices that have been bombed out
 *   fid 0..1    signal fidelity (the wave under the map turns to noise as it drops)
 *   cache 0..1  when given, the center is reading him from its memory store instead, this far along
 *   label       line of text at the top
 */
export function netmap(g, t, o = {}) {
  const fid = o.fid ?? 1, dead = o.dead ?? [], go = o.go ?? 0, col = fid > 0.6 ? C.cyan : fid > 0.3 ? C.amber : C.alarm;
  // The signal cannot pass a lost relay: it runs as far as the first one and stops just short of it.
  const lastHop = NODES.length - 1, firstLost = dead.length ? Math.min(...dead) : Infinity;
  const reach = Math.min(go * lastHop, firstLost - STOP_SHORT), stopped = dead.length > 0 && go * lastHop >= firstLost - STOP_SHORT;
  const blink = Math.floor(t * 4) % 2 === 0;
  g.rect(0, 0, W, H, 0x040a10);
  for (let x = 0; x < W; x += 16) g.rect(x, 0, 1, 136, 0x0a1a22);
  for (let y = 0; y < 136; y += 16) g.rect(0, y, W, 1, 0x0a1a22);
  for (let k = 0; k < 4; k++) for (let x = 0; x < W; x += 2) { const y = 30 + k * 26 + noise(x * 0.02, k, 12) * 30; g.px(x, y, 0x0e2a34); }
  // the front line, creeping toward the center
  const front = o.front ?? 60;
  for (let y = 12; y < 136; y += 3) g.rect(front + noise(y * 0.08, t * 0.2, 14) * 16, y, 2, 2, C.redD);
  g.text('FRONT', front - 6, 14, C.redD);
  // the links: lit up to the break, a broken stub into a lost relay, and nothing carried beyond it
  for (let i = 0; i + 1 < NODES.length; i++) {
    const [ax, ay] = NODES[i], [bx, by] = NODES[i + 1], cut = dead.includes(i) || dead.includes(i + 1), idle = i >= firstLost;
    const n = 24; for (let k = 0; k <= n; k++) if (cut || idle ? k % 3 === 0 : true) g.px(lerp(ax, bx, k / n), lerp(ay, by, k / n), cut ? C.redD : idle ? C.cyanDD : mix(C.cyanDD, col, 0.5));
  }
  NODES.forEach(([x, y], i) => {
    const last = i === NODES.length - 1, first = i === 0, idle = i > firstLost;
    if (dead.includes(i)) { g.line(x - 4, y - 4, x + 4, y + 4, C.alarm); g.line(x - 4, y + 4, x + 4, y - 4, C.alarm); g.text('LOST', x - 7, y + 7, C.redD); return; }
    const c = last ? (idle && !o.cache ? C.fog : C.white) : idle ? C.cyanD : col;
    g.box(x - 4, y - 4, 9, 9, c); g.rect(x - 1, y - 1, 3, 3, c);
    g.text(first ? 'V-417' : last ? 'RC-7' : 'R' + i, x - (first ? 9 : last ? 7 : 3), y + 7, idle && !last ? C.cyanD : C.fog);
  });
  // the packet: white while it travels, red and held at the break once it has nowhere to go
  const i = Math.min(NODES.length - 2, Math.floor(reach)), f = reach - i;
  const px = lerp(NODES[i][0], NODES[i + 1][0], f), py = lerp(NODES[i][1], NODES[i + 1][1], f);
  if (stopped) {
    g.glow(px, py, 10, C.alarm, blink ? 0.9 : 0.35); g.rect(px - 1, py - 1, 3, 3, blink ? C.white : C.alarm);
    g.text('NO ROUTE', px - 22, py - 14, blink ? C.alarm : C.redD);
  } else if (go > 0 && go < 1.001) {
    g.glow(px, py, 12, C.white, 0.9); g.rect(px - 1, py - 1, 3, 3, C.white);
    for (let k = 1; k < 5; k++) g.px(px - k * 3 * (NODES[i + 1][0] > NODES[i][0] ? 1 : -1), py - k * (NODES[i + 1][1] - NODES[i][1]) / 12, col, 1 - k / 5);
  }
  if (o.cache !== undefined) cacheFeed(g, t, o.cache);
  signalPanel(g, t, { fid, col, stopped, blink, label: o.label, bits: o.bits, fromCache: o.cache !== undefined });
  g.scanlines(0.18);
}

/**
 * The center's memory store on the relay map, feeding RC-7: drawn once no signal can arrive, so
 * he is read out of the cache instead. progress: 0 to 1, how much of him has been read.
 */
function cacheFeed(g, t, progress) {
  const [rx, ry] = NODES[NODES.length - 1], a = ramp(progress, 0, 0.08);
  g.box(rx - 12, CACHE_Y - 2, 25, 23, C.amberD, a); g.sprite(SEAHORSE, rx - 5, CACHE_Y + 2, { '#': C.amber }, { a });
  g.text('CACHE', rx - 36, CACHE_Y + 2, C.amber, 1, a);
  g.text(String(Math.round(progress * 100)).padStart(3, '0') + '%', rx - 36, CACHE_Y + 10, C.amber, 1, a);
  for (let y = CACHE_Y + 22; y < ry - 5; y += 2) g.px(rx, y, C.amberD, a);
  for (let k = 0; k < 3; k++) { const y = lerp(CACHE_Y + 22, ry - 6, (t * 1.4 + k / 3) % 1); g.rect(rx - 1, y - 1, 3, 3, C.fire, a); }
}

/**
 * The strip under the relay map: the signal as sent, and under it what arrives. Once the signal
 * has stopped at a lost relay, what arrives is a flat line.
 * s: { fid 0..1, col, stopped, blink, label, bits (show the bit stream), fromCache }.
 */
function signalPanel(g, t, s) {
  g.rect(0, 136, W, 44, 0x02060a); g.rect(0, 136, W, 1, C.cyanDD);
  const ts = step(t, 12), receivedCol = s.stopped ? C.redD : s.col;
  for (let x = 0; x < W; x++) {
    const clean = Math.sin(x * 0.11 + t * 6) * 9 * Math.sin(x * 0.021 + t) + Math.sin(x * 0.31 + t * 9) * 3;
    const jitter = hash(x, Math.floor(ts * 12)) - 0.5;
    g.px(x, 158 + clean, C.cyanDD);
    g.px(x, s.stopped ? 158 + jitter * 3 : 158 + clean * s.fid + jitter * 34 * (1 - s.fid), receivedCol);
  }
  if (s.stopped) g.text('SIGNAL LOST', 4, 140, s.blink ? C.alarm : C.redD);
  else g.text('FIDELITY ' + String(Math.round(s.fid * 100)).padStart(3, ' ') + '%', 4, 140, s.col);
  if (s.label) g.text(s.label, 4, 4, C.fog);
  if (s.fromCache) g.text('LOADING V-417 FROM CACHE', 140, 140, C.amber);
  else if (s.bits && s.stopped) g.text('NOTHING RECEIVED', 140, 140, C.redD);
  else if (s.bits) {                                        // the stream itself, with the flipped bits showing
    for (let k = 0; k < 44; k++) { const bad = hash(k, Math.floor(t * 8)) > s.fid + 0.12; g.text(hash(k, Math.floor(t * 10 + k * 0.1)) < 0.5 ? '0' : '1', 140 + k * 4, 140, bad ? C.alarm : C.cyanD); }
  }
}
