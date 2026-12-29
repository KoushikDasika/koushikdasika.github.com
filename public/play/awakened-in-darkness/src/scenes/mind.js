// What is left when the body is gone: the center's console, the memories it salvages,
// and the place his mind ends up, built out of those memories.

import { W, H, hash, noise, clamp, lerp, mix, ramp, step, smooth, textWidth } from '../engine.js';
import { C, BLUE, figure, walkPose, SEAHORSE } from '../art.js';

// ---------- the console ----------

/**
 * A full-screen system console. lines: [{at, s, c}] appear at local time `at` and type out.
 *   title  heading     bar {label, v, c}  a progress bar at the bottom     big {s, c}  a boxed message
 *   icon   0..1 show the cache's seahorse on the right at this integrity
 */
export function terminal(g, t, lines, o = {}) {
  const tint = o.tint ?? C.cyan;
  g.rect(0, 0, W, H, o.bg ?? 0x03080c);
  if (o.title) { g.rect(0, 0, W, 11, mix(tint, 0, 0.75)); g.text(o.title, 6, 3, tint); g.text('RC-7', W - 22, 3, tint); }
  const shown = lines.filter((l) => t >= l.at), first = Math.max(0, shown.length - 19);
  shown.slice(first).forEach((l, i) => {
    const n = Math.floor((t - l.at) * 46), s = l.s.slice(0, n), y = 17 + i * 8;
    g.text(s, 8, y, l.c ?? tint);
    if (n < l.s.length || (i === shown.length - first - 1 && Math.floor(t * 3) % 2 === 0)) g.rect(8 + s.length * 4, y, 3, 5, l.c ?? tint);
  });
  if (o.icon !== undefined) {
    const c = o.icon > 0.5 ? C.cyan : o.icon > 0.2 ? C.amber : C.alarm;
    const rows = SEAHORSE.map((r, j) => (hash(j, Math.floor(t * 7)) < (0.6 - o.icon) ? (hash(j, 3, Math.floor(t * 7)) < 0.5 ? '...........' : r.slice(2) + '..') : r));
    g.sprite(rows, 236, 44, { '#': c }, { scale: 4 });
    g.textC('SEAHORSE CACHE', 258, 118, c); g.textC(Math.round(o.icon * 100) + '% READABLE', 258, 126, c);
  }
  if (o.bar) {
    const c = o.bar.c ?? tint, y = 160;
    g.text(o.bar.label, 8, y - 8, c); g.box(8, y, 200, 9, c);
    g.rect(10, y + 2, Math.round(196 * clamp(o.bar.v)), 5, c);
  }
  if (o.big) {
    const c = o.big.c ?? C.alarm, w = textWidth(o.big.s, 2) + 16, blink = Math.floor(t * 2.5) % 2 === 0;
    g.rect(W / 2 - w / 2, 76, w, 24, blink ? c : mix(c, 0, 0.7)); g.box(W / 2 - w / 2, 76, w, 24, c);
    g.textC(o.big.s, W / 2, 83, blink ? 0x05070c : c, 2);
  }
  g.scanlines(0.14); g.vignette(0.35);
}

// ---------- memories ----------

/** A small person facing us or away, h pixels tall. The face, when there is one, is blocks. */
function person(g, x, y, h, body, legs, t, o = {}) {
  const r = h * 0.13, lg = o.run ? Math.sin(t * 10 + (o.seed ?? 0)) * h * 0.1 : 0;
  g.rect(x - h * 0.1, y - h * 0.45, h * 0.09, h * 0.45 - Math.max(0, lg), legs); g.rect(x + h * 0.02, y - h * 0.45, h * 0.09, h * 0.45 - Math.max(0, -lg), legs);
  if (o.dress) { g.poly([x - h * 0.3, y - h * 0.2, x - h * 0.1, y - h * 0.5, x + h * 0.1, y - h * 0.5, x + h * 0.3, y - h * 0.2], body); g.rect(x - h * 0.3, y - h * 0.22, h * 0.6, Math.max(1, h * 0.04), o.hem ?? body); }
  g.rect(x - h * 0.15, y - h * 0.74, h * 0.3, h * 0.34, body);
  const up = o.wave || o.armsUp, aw = Math.max(1, Math.round(h * 0.07));
  g.rect(x - h * 0.22, y - h * 0.72, h * 0.07, h * (o.armsUp ? 0.1 : 0.3), body); g.rect(x + h * 0.15, y - h * 0.72, h * 0.07, h * (up ? 0.1 : 0.3), body);
  if (up) g.line(x + h * 0.18, y - h * 0.7, x + h * 0.3 + Math.sin(t * 5) * h * 0.05, y - h * 0.95, body, aw);
  if (o.armsUp) g.line(x - h * 0.19, y - h * 0.7, x - h * 0.31 - Math.sin(t * 5 + 1) * h * 0.05, y - h * 0.95, body, aw);
  g.circ(x, y - h * 0.86, r, C.skin);
  g.ellipse(x, y - h * 0.95, r * 1.05, r * 0.6, o.hair ?? C.hair);
  if (o.longHair) {
    const n = Math.round(h * 0.42);
    for (let i = 0; i < n; i++) { const k = i / n, blow = Math.round(k * k * h * (0.14 + Math.sin(t * 2.2 + k * 3) * 0.05)); g.rect(x - r - 1 - blow, y - h * 0.97 + i, r * 2 + 2 - k * r * 0.6, 1, o.hair ?? C.hair); }
  }
  if (!o.away) {
    const n = r > 8 ? Math.round(r * 0.4) : Math.max(1, Math.round(r * 0.7)), tick = Math.floor(t * 5);
    for (let by = -r; by < r; by += n) for (let bx = -r; bx < r; bx += n) if (bx * bx + by * by < r * r * 0.9)
      g.rect(x + bx, y - h * 0.84 + by * 0.8, n, n, mix(C.skin, 0x7a5040, hash(Math.round(bx), Math.round(by), tick + (o.seed ?? 0))));
  }
}

/**
 * Home, the one memory that survives whole enough to build on: the house on the hill at sunset,
 * the tree with the swing, and his wife and two children at the door. Full frame.
 *   wait 0..1  0 hides the three; above 0 they stand at the door; above 0.6 his wife waves
 */
export function memHome(g, t, o = {}) {
  g.vgrad(0, 0, W, 70, 0x3a2a6a, 0xf08a50); g.vgrad(0, 70, W, 50, 0xf08a50, 0xffd27a);
  g.circ(86, 104, 20, 0xfff0b0); g.glow(86, 104, 70, 0xffc070, 0.6);
  for (let i = 0; i < 6; i++) { const x = (hash(i, 1) * 400 + t * (2 + i)) % 400 - 40, y = 22 + hash(i, 2) * 50; g.ellipse(x, y, 18 + hash(i, 3) * 16, 3 + hash(i, 4) * 2, 0xffb890, 0.5); g.ellipse(x + 8, y + 2, 12, 2, 0xc86a70, 0.4); }
  for (let x = 0; x < W; x++) { const y = 112 - noise(x * 0.02, 0, 21) * 16; g.rect(x, y, 1, H - y, 0x8a5a7a); }
  for (let i = 0; i < 4; i++) { const k = (t * 0.05 + i * 0.25) % 1, x = k * W, y = 40 + Math.sin(i * 3) * 12; g.line(x - 3, y - 1 - Math.sin(t * 6 + i), x, y, 0x3a2040); g.line(x, y, x + 3, y - 1 - Math.sin(t * 6 + i), 0x3a2040); }
  // the hill
  const hill = (x) => 132 - Math.sin(clamp((x - 60) / 300) * Math.PI) * 26 + noise(x * 0.05, 3, 22) * 3;
  for (let x = 0; x < W; x++) { const y = hill(x); g.rect(x, y, 1, H - y, 0x3f7a48); g.rect(x, y, 1, 2, 0x6fba5a); }
  for (let i = 0; i < 240; i++) { const x = hash(i, 31) * W, y = hill(x) + 2 + hash(i, 32) * 40, s = Math.sin(t * 1.6 + x * 0.05) * 1.5; g.line(x, y, x + s, y - 2 - hash(i, 33) * 2, hash(i, 34) < 0.5 ? 0x6fba5a : 0x2f6038); }
  // the tree and the swing
  const tx = 132, ty = hill(132);
  g.line(tx, ty, tx - 2, ty - 26, 0x3a2418, 4); g.line(tx - 2, ty - 22, tx + 14, ty - 34, 0x3a2418, 2); g.line(tx - 2, ty - 24, tx - 12, ty - 36, 0x3a2418, 2);
  for (let i = 0; i < 9; i++) g.circ(tx - 2 + (hash(i, 41) - 0.5) * 36, ty - 38 + (hash(i, 42) - 0.5) * 18, 8 + hash(i, 43) * 5, i % 3 === 0 ? 0x2f6038 : i % 3 === 1 ? 0x3f7a48 : 0xd08a3a);
  const sw = Math.sin(t * 1.4) * 5; g.line(tx + 10, ty - 31, tx + 10 + sw, ty - 10, 0x2a1a14); g.line(tx + 16, ty - 34, tx + 16 + sw, ty - 10, 0x2a1a14); g.rect(tx + 9 + sw, ty - 10, 9, 2, 0x6a4a2a);
  // the house
  const hx = 204, hy = hill(230);
  g.rect(hx, hy - 30, 58, 32, 0xf2e6d0); g.rect(hx, hy - 30, 58, 2, 0xc8b8a0); g.rect(hx + 48, hy - 30, 10, 32, 0xd8c8b0);
  g.poly([hx - 6, hy - 30, hx + 29, hy - 52, hx + 64, hy - 30], 0xa83a30); g.poly([hx - 6, hy - 30, hx + 29, hy - 52, hx + 29, hy - 49, hx - 1, hy - 30], 0xd05a40);
  g.rect(hx + 44, hy - 54, 7, 14, 0x8a3028);
  for (let i = 0; i < 5; i++) { const k = (t * 0.12 + i * 0.2) % 1; g.circ(hx + 47 + k * 14, hy - 56 - k * 28, 2 + k * 5, 0xfff0e0, 0.4 * (1 - k)); }
  g.rect(hx + 22, hy - 18, 12, 20, 0x6a3a22); g.px(hx + 31, hy - 8, 0xffd04a);
  for (const wx of [hx + 6, hx + 40]) { g.rect(wx, hy - 22, 11, 10, 0xffe08a); g.rect(wx + 5, hy - 22, 1, 10, 0xc8b8a0); g.rect(wx, hy - 17, 11, 1, 0xc8b8a0); g.glow(wx + 5, hy - 17, 14, 0xffc060, 0.7); }
  for (let i = 0; i < 9; i++) { const x = 160 + i * 9, y = hill(x); g.rect(x, y - 6, 2, 7, 0xf2e6d0); g.rect(x, y - 4, 9, 1, 0xf2e6d0); }
  // the two who wait
  const w = o.wait ?? 1;
  if (w > 0) {
    person(g, hx + 12, hy + 5, 27, 0xe0465a, C.skin, t, { dress: true, hem: 0xffa890, longHair: true, hair: 0x4a2416, seed: 3, wave: w > 0.6 });
    person(g, hx - 2, hy + 6, 16, 0xe0c040, 0x3a4a6a, t, { seed: 9, hair: 0x5a3020 });
    person(g, hx - 13, hy + 7, 12, 0x7ac0e8, C.skin, t, { seed: 14, hair: 0x2a1a14, dress: true, longHair: true });
  }
  // the dog
  const dx = 176 + Math.sin(t * 0.8) * 10, dy = hill(dx) + 1, hop = Math.abs(Math.sin(t * 6)) * 2;
  g.rect(dx - 5, dy - 5 - hop, 10, 4, 0x9a6a3a); g.rect(dx + 4, dy - 8 - hop, 4, 4, 0x9a6a3a); g.rect(dx - 5, dy - 1 - hop, 2, 2, 0x7a4a2a); g.rect(dx + 3, dy - 1 - hop, 2, 2, 0x7a4a2a); g.line(dx - 5, dy - 5 - hop, dx - 8, dy - 9 - hop + Math.sin(t * 12) * 1.5, 0x9a6a3a);
}

/** His wife, close, waving him in. (x, y) is the ground between her feet; she is about 112 pixels tall. */
function wife(g, x, y, t) {
  const dress = 0xe0465a, dressD = 0xa82c48, rim = 0xffa890, hair = 0x4a2416, hairL = 0x7a4426, skin = C.skin, skinD = 0xc09070;
  const sway = Math.round(Math.sin(t * 1.6) * 2), wv = Math.sin(t * 5) * 4;
  // long hair, to the waist, lifted to her right by the wind
  g.ellipse(x, y - 99, 14, 15, hair);
  for (let i = 0; i < 46; i++) {
    const k = i / 45, blow = Math.round(k * k * (10 + Math.sin(t * 2.2 + k * 3) * 5));
    g.rect(x - 14 - blow, y - 100 + i, 29 - Math.round(k * 5), 1, hair);
    if (i % 5 === 2) g.rect(x - 14 - blow + 2, y - 100 + i, 5 + (i % 3), 1, hairL);
  }
  for (let i = 0; i < 5; i++) { const sx = x - 22 - i * 4 - Math.round(Math.sin(t * 2.2 + i) * 3), sy = y - 62 + i * 3; g.line(x - 16, sy - 6, sx, sy, hair, 2); }
  g.rect(x - 8, y - 22, 5, 19, skin); g.rect(x + 3, y - 22, 5, 19, skin); g.rect(x - 9, y - 4, 7, 4, 0x2a2a3a); g.rect(x + 2, y - 4, 7, 4, 0x2a2a3a);
  g.poly([x - 10, y - 56, x + 10, y - 56, x + 27 + sway, y - 21, x - 27 + sway, y - 21], dress);
  for (const fx of [-14, -4, 7, 16]) g.line(x + fx * 0.4, y - 52, x + fx + sway, y - 22, dressD);
  g.line(x + 10, y - 56, x + 27 + sway, y - 21, rim, 2); g.rect(x - 27 + sway, y - 22, 55, 2, rim);
  g.poly([x - 15, y - 82, x + 15, y - 82, x + 10, y - 56, x - 10, y - 56], dress); g.line(x + 15, y - 82, x + 10, y - 57, rim, 2);
  g.rect(x - 10, y - 59, 21, 3, dressD);
  g.rect(x - 3, y - 87, 7, 6, skinD);
  g.line(x - 16, y - 79, x - 20, y - 54, skin, 5); g.rect(x - 19, y - 82, 7, 9, dress); g.circ(x - 18, y - 51, 3, skin);
  g.line(x + 15, y - 79, x + 27, y - 92, skin, 5); g.line(x + 27, y - 92, x + 31 + wv, y - 112, skin, 5); g.rect(x + 12, y - 83, 8, 8, dress); g.circ(x + 33 + wv, y - 115, 4, skin);
  g.ellipse(x, y - 97, 10, 12, skin); g.ellipse(x, y - 108, 11, 5, hair); g.rect(x - 11, y - 108, 4, 20, hair); g.rect(x + 8, y - 108, 4, 26, hair); g.rect(x - 6, y - 111, 8, 1, hairL);
  const tick = Math.floor(t * 5);
  for (let by = -9; by < 11; by += 5) for (let bx = -9; bx < 9; bx += 5) {
    if (((bx + 2.5) / 10) ** 2 + ((by + 1.5) / 11) ** 2 > 1) continue;
    g.rect(x + bx, y - 98 + by, 5, 5, mix(skin, 0x8a5a48, hash(bx, by, tick + 3)));
  }
}

/**
 * His wife and the two children, close, in the field below the house: the memory he keeps reaching for
 * while he is rebuilt. Full frame. The faces are blocks here too; he never gets them back.
 */
export function memFamily(g, t) {
  g.vgrad(0, 0, W, 80, 0x4a3070, 0xf08a50); g.vgrad(0, 80, W, 44, 0xf08a50, 0xffd890);
  g.circ(240, 102, 26, 0xfff4c0); g.glow(240, 102, 110, 0xffc878, 0.7);
  for (let i = 0; i < 5; i++) { const x = (hash(i, 1) * 400 + t * (2 + i)) % 400 - 40, y = 18 + hash(i, 2) * 46; g.ellipse(x, y, 20 + hash(i, 3) * 16, 3 + hash(i, 4) * 2, 0xffb890, 0.5); g.ellipse(x + 8, y + 2, 12, 2, 0xc86a70, 0.4); }
  for (let x = 0; x < W; x++) { const y = 110 - noise(x * 0.02, 0, 21) * 16; g.rect(x, y, 1, H - y, 0x8a5a7a); }
  // the house, small, up on the hill behind them
  const hx = 36, hy = 104;
  g.rect(hx, hy - 16, 30, 18, 0xf2e6d0); g.poly([hx - 4, hy - 16, hx + 15, hy - 28, hx + 34, hy - 16], 0xa83a30); g.rect(hx + 22, hy - 30, 4, 8, 0x8a3028);
  g.rect(hx + 4, hy - 11, 6, 5, 0xffe08a); g.rect(hx + 19, hy - 11, 6, 5, 0xffe08a); g.rect(hx + 12, hy - 8, 5, 10, 0x6a3a22); g.glow(hx + 15, hy - 8, 22, 0xffc060, 0.6);
  g.line(92, 108, 91, 88, 0x3a2418, 3); for (let i = 0; i < 7; i++) g.circ(91 + (hash(i, 41) - 0.5) * 26, 80 + (hash(i, 42) - 0.5) * 14, 6 + hash(i, 43) * 4, i % 3 === 0 ? 0x2f6038 : i % 3 === 1 ? 0x3f7a48 : 0xd08a3a);
  for (let x = 0; x < W; x++) { const y = 116 + Math.sin(x * 0.012 + 0.6) * 5; g.rect(x, y, 1, H - y, 0x3f7a48); g.rect(x, y, 1, 2, 0x6fba5a); }
  for (let i = 0; i < 280; i++) { const x = hash(i, 31) * W, y = 122 + hash(i, 32) * 58, s = Math.sin(t * 1.6 + x * 0.05) * 2; g.line(x, y, x + s, y - 3 - hash(i, 33) * 3, hash(i, 34) < 0.5 ? 0x6fba5a : 0x2f6038); if (i % 17 === 0) g.px(x, y - 5, [0xffe060, 0xff8ab0, C.white][i % 3]); }
  // the children, running to him with their arms up; then her
  const hop = (p) => Math.round(Math.abs(Math.sin(t * 9 + p)) * 3);
  person(g, 250, 174 - hop(1.3), 46, 0x7ac0e8, C.skin, t, { seed: 14, hair: 0x2a1a14, dress: true, hem: 0xc8e8ff, longHair: true, run: true, armsUp: true });
  wife(g, 168, 184, t);
  person(g, 92, 178 - hop(0), 62, 0xe0c040, 0x3a4a6a, t, { seed: 9, hair: 0x5a3020, run: true, armsUp: true });
  g.glow(240, 102, 170, 0xffb060, 0.22);
}

/**
 * Damage a full-frame memory the way the cache has damaged it: blocks that could not be read are
 * blank or noise, and some rows come out shifted. lost 0..1; seed picks which blocks; tick animates.
 */
export function corrupt(g, lost, seed, tick) {
  if (lost <= 0) return;
  const ox = g.ox, oy = g.oy; g.ox = g.oy = 0;
  for (let by = 0; by < H; by += 18) for (let bx = 0; bx < W; bx += 20) {
    const h0 = hash(bx, by, seed);
    if (h0 >= lost) continue;
    g.rect(bx, by, 20, 18, hash(bx, by, tick) < 0.15 ? 0x10202a : 0x05080c);
    if (h0 < lost * 0.45) g.dither(bx, by, 20, 18, hash(bx, by, 5) < 0.5 ? 0x8a1a4a : 0x0a5a4a, 0.5);
  }
  const src = g.buf.slice();
  for (let y = 0; y < H; y += 3) if (hash(y, tick, 9) < lost * 0.4) g.stamp(src, Math.round((hash(y, tick, 10) - 0.5) * 70 * lost), y, 1, 1, 0, y, W, 3);
  g.ox = ox; g.oy = oy;
}

/** The squad before the war took them, helmets off. Full frame. */
export function memSquad(g, t) {
  g.vgrad(0, 0, W, 120, 0x7ab0d8, 0xd8e8f0);
  for (let i = 0; i < 5; i++) g.ellipse((hash(i, 51) * 380 + t * 3) % 380 - 30, 20 + hash(i, 52) * 40, 26, 6, C.white, 0.8);
  for (let x = 0; x < W; x++) { const y = 112 - noise(x * 0.015, 0, 55) * 22; g.rect(x, y, 1, 40, 0x7a9a8a); }
  g.rect(0, 128, W, 52, 0x8a7a5a); g.rect(0, 128, W, 2, 0xb0a07a);
  g.rect(232, 60, 2, 70, 0x4a4a52); for (let y = 0; y < 22; y++) g.rect(234, 62 + y, 30 + Math.sin(t * 4 + y * 0.3) * 3, 1, y < 11 ? BLUE.mid : BLUE.light);
  [70, 110, 150, 190].forEach((x, i) => {
    const y = 150 + (i % 2) * 4;
    g.rect(x - 7, y - 24, 6, 24, BLUE.dark); g.rect(x + 1, y - 24, 6, 24, BLUE.dark); g.rect(x - 8, y - 4, 7, 4, 0x20242e); g.rect(x + 1, y - 4, 7, 4, 0x20242e);
    g.rect(x - 10, y - 48, 20, 26, BLUE.mid); g.rect(x - 10, y - 48, 20, 3, BLUE.light); g.rect(x - 15, y - 48, 6, 8, BLUE.light); g.rect(x + 9, y - 48, 6, 8, BLUE.light);
    g.rect(x - 14, y - 40, 4, 18, BLUE.mid); g.rect(x + 10, y - 40, 4, 18, BLUE.mid);
    g.circ(x, y - 56, 6, C.skin); g.ellipse(x, y - 61, 6, 3, [C.hair, 0x8a6a3a, 0x1a1a1a, 0x5a3020][i]);
    const tick = Math.floor(t * 5);
    for (let by = -5; by < 5; by += 3) for (let bx = -5; bx < 5; bx += 3) g.rect(x + bx, y - 57 + by, 3, 3, mix(C.skin, 0x7a5040, hash(bx, by, tick + i * 11)));
    g.rect(x + 12, y - 30, 3, 9, BLUE.visor, i === 1 ? 1 : 0); if (i === 1) g.circ(x + 13, y - 28, 5, BLUE.mid);
  });
  g.text('7TH RECLAMATION', 78, 164, 0x4a4032);
}

/** A child running with a kite. Full frame. */
export function memChild(g, t) {
  g.vgrad(0, 0, W, 130, 0x58a0e0, 0xbfe0f0);
  g.circ(260, 34, 13, 0xfff8d0); g.glow(260, 34, 40, 0xfff0a0, 0.5);
  for (let i = 0; i < 4; i++) g.ellipse((hash(i, 71) * 380 + t * 4) % 380 - 30, 30 + hash(i, 72) * 40, 30, 7, C.white, 0.85);
  for (let x = 0; x < W; x++) { const y = 124 + Math.sin(x * 0.012 + 1) * 8; g.rect(x, y, 1, H - y, 0x4f9a50); g.rect(x, y, 1, 2, 0x8fd06a); }
  for (let i = 0; i < 200; i++) { const x = hash(i, 73) * W, y = 128 + hash(i, 74) * 50; g.line(x, y, x + Math.sin(t * 2 + x * 0.04) * 2, y - 3, hash(i, 75) < 0.5 ? 0x8fd06a : 0x2f7038); if (i % 14 === 0) g.px(x, y - 4, [0xffe060, 0xff8ab0, C.white][i % 3]); }
  const cx = 120 + Math.sin(t * 0.5) * 18, cy = 150, ph = step(t, 10) * 2.4;
  g.line(cx - 2, cy - 12, cx - 2 + Math.sin(ph * 6.28) * 4, cy, 0x3a4a6a, 2); g.line(cx + 2, cy - 12, cx + 2 - Math.sin(ph * 6.28) * 4, cy, 0x3a4a6a, 2);
  g.rect(cx - 4, cy - 24, 8, 13, 0xe0c040); g.circ(cx, cy - 29, 4.5, C.skin); g.ellipse(cx, cy - 33, 5, 2.5, 0x5a3020);
  const tick = Math.floor(t * 5); for (let by = -3; by < 4; by += 2) for (let bx = -3; bx < 4; bx += 2) g.rect(cx + bx, cy - 30 + by, 2, 2, mix(C.skin, 0x7a5040, hash(bx, by, tick)));
  const kx = cx + 70 + Math.sin(t * 1.3) * 8, ky = 46 + Math.cos(t * 1.7) * 6;
  g.line(cx + 4, cy - 22, cx + 9, cy - 28, 0xe0c040, 2); g.line(cx + 9, cy - 28, kx, ky + 8, 0x3a3a3a);
  g.poly([kx, ky - 10, kx + 8, ky, kx, ky + 10, kx - 8, ky], 0xe0263c); g.line(kx, ky - 10, kx, ky + 10, 0x8a1020); g.line(kx - 8, ky, kx + 8, ky, 0x8a1020);
  for (let i = 1; i < 5; i++) g.px(kx + Math.sin(t * 3 + i) * 2, ky + 10 + i * 4, 0xffe060);
}

/**
 * The center showing what it could save. Draw a memory full frame, grab it, then call this with the
 * grab: it is shown small in a viewer, with the blocks that could not be read left blank.
 *   img  a grabbed frame     lost 0..1  share of blocks unreadable     n  fragment number    tear  0..1 row damage
 */
export function salvage(g, t, img, o = {}) {
  const lost = o.lost ?? 0.3, vx = 56, vy = 26, vw = 208, vh = 117, sc = 0.65;
  g.rect(0, 0, W, H, 0x03080c);
  g.text('SEAHORSE CACHE > SALVAGE', 6, 5, C.amber); g.text('FRAGMENT ' + String(o.n ?? 1).padStart(2, '0') + '/??', 6, 13, C.amberD);
  g.stamp(img, vx, vy, sc);
  const tick = Math.floor(t * 4);
  for (let by = 0; by < vh; by += 13) for (let bx = 0; bx < vw; bx += 13) {
    const h0 = hash(bx, by, o.n ?? 1);
    if (h0 < lost) {
      const flick = hash(bx, by, tick) < 0.12;
      g.rect(vx + bx, vy + by, 13, 13, flick ? 0x10202a : 0x05080c);
      if (h0 < lost * 0.4) g.dither(vx + bx, vy + by, 13, 13, hash(bx, by, 5) < 0.5 ? 0x8a1a4a : 0x0a5a4a, 0.5);
    }
  }
  const tear = o.tear ?? 0;                                   // rows that came out shifted
  if (tear > 0) for (let y = 0; y < vh; y += 3) if (hash(y, tick, 9) < tear * 0.35) { const sh = Math.round((hash(y, tick, 10) - 0.5) * 40 * tear); g.stamp(g.buf.slice(), vx + sh, vy + y, 1, 1, vx, vy + y, vw, 3); }
  g.rect(vx + vw, vy, W, vh, 0x03080c); g.rect(0, vy, vx, vh, 0x03080c);
  g.box(vx - 2, vy - 2, vw + 4, vh + 4, C.amberD);
  g.text('RECOVERED ' + String(Math.round((1 - lost) * 100)).padStart(2, ' ') + '%', vx, vy + vh + 6, C.amber);
  if (o.caption) g.text(o.caption, vx, vy + vh + 14, C.amberD);
  g.text('SUBJECT: UNKNOWN', 190, vy + vh + 6, C.amberD); g.text('FACES: NO MATCH', 190, vy + vh + 14, C.alarm, 1, Math.floor(t * 2) % 2 ? 1 : 0.5);
  g.scanlines(0.14); g.vignette(0.35);
}

// ---------- where he ends up ----------

/** His digital self: no kit (`bare`), and a lit `face` where the visor was so the way he looks is readable. */
const GHOST = { dark: C.cyanDD, mid: C.cyanD, light: C.cyan, visor: C.white, face: C.white, gun: 0, under: C.cyanDD, bare: true };

/**
 * The empty place a mind lands in when there is no body to put it in: a dark plane of grid lines.
 *   solid 0..1     how well his figure holds together     fx       where he stands     big  draw him double size
 *   pose           figure pose (default standing)          cold 0..1 fog and stillness
 *   world {img, r} a grabbed memory frame breaking through around the house, r 0..1 how far it has spread
 */
export function cloud(g, t, o = {}) {
  const hz = 112, cold = o.cold ?? 1;
  g.vgrad(0, 0, W, hz, 0x02030a, mix(0x0a1030, 0x1a2a50, o.dawn ?? 0));
  g.rect(0, hz, W, H - hz, 0x03050e);
  // far columns of data, falling
  for (let i = 0; i < 46; i++) {
    const x = hash(i, 1) * W, sp = 8 + hash(i, 2) * 20, len = 6 + hash(i, 3) * 10;
    for (let k = 0; k < len; k++) { const y = (hash(i, 4) * hz + t * sp - k * 6) % (hz + 20) - 10; if (y > 0 && y < hz - 4) g.text(hash(i, k, Math.floor(t * 3)) < 0.5 ? '0' : '1', x, y, C.cyanD, 1, 0.3 * (1 - k / len) * (0.4 + 0.6 * (o.rain ?? 1))); }
  }
  // the plane
  for (let i = 1; i < 14; i++) { const k = ((i + (t * 0.25) % 1) / 14), y = hz + k * k * (H - hz); g.rect(0, y, W, 1, C.cyanD, 0.5 * k + 0.08); }
  for (let i = -12; i <= 12; i++) g.line(160 + i * 14, hz, 160 + i * 90, H, C.cyanD, 1, 0.22);
  g.rect(0, hz, W, 1, C.cyan, 0.5);
  if (cold > 0) for (let y = 70; y < H; y += 2) for (let x = 0; x < W; x += 2) { const n = noise((x + t * 5) * 0.012, y * 0.05, 31); if (n > 0.5) g.rect(x, y, 2, 2, 0x8fa8d0, (n - 0.5) * 0.35 * cold); }

  // a memory breaking through
  if (o.world && o.world.r > 0) {
    const b = g.buf, img = o.world.img, cx = o.world.x ?? 232, cy = o.world.y ?? 112, R = o.world.r * 330;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const d = Math.hypot(x - cx, (y - cy) * 1.5) + (noise(x * 0.06, y * 0.06, 41) - 0.5) * 70 + ((hash(x, y, 3) - 0.5) * 14);
      if (d < R) {
        const i = (y * W + x) * 4, front = d > R - 5;
        if (front) { b[i] = 220; b[i + 1] = 255; b[i + 2] = 250; } else { b[i] = img[i]; b[i + 1] = img[i + 1]; b[i + 2] = img[i + 2]; }
      }
    }
  }

  // him
  const solid = o.solid ?? 0.5;
  if (solid > 0) {
    const z = o.big ? 2 : 1, fx = o.fx ?? 110, fy = Math.round(o.fy ?? 156), before = g.grab();
    g.glow(fx, fy - 14 * z, 30 * z, C.cyanD, 0.6 * solid);
    g.ellipse(fx, fy + 2, 9 * z, 2 * z, C.cyanD, 0.3 * solid);
    g.z = z; figure(g, fx / z, fy / z, o.pose ?? { uaF: 0.15, laF: 0.25, uaB: -0.15, laB: 0.05 }, o.pal ?? GHOST); g.z = 1;
    const tick = Math.floor(t * 10), b = g.buf;
    for (let y = Math.max(0, fy - 34 * z); y < Math.min(H, fy + 4); y++) for (let x = Math.max(0, fx - 22 * z); x < Math.min(W, fx + 22 * z); x++) {
      if (hash(Math.floor(x / z), Math.floor(y / z), tick) > solid) { const i = (y * W + x) * 4; b[i] = before[i]; b[i + 1] = before[i + 1]; b[i + 2] = before[i + 2]; }
    }
    for (let i = 0; i < 14 * z; i++) { const k = (t * 0.5 + hash(i, 61)) % 1; g.px(fx + ((hash(i, 62) - 0.5) * 16 + Math.sin(k * 6 + i) * 3) * z, fy - 4 - k * 40 * z, C.cyan, (1 - k) * (1.1 - solid)); }
  }
}

export { GHOST, walkPose };
