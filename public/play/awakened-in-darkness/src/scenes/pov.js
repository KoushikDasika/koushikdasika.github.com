// First person, from inside the rebuild tube: the two "awakened in darkness" verses.
// We look out through the glass at the hall. Eyelids, the draining fluid, his breath on the glass
// and his own hands are drawn over the view.

import { W, H, hash, noise, clamp, lerp, mix, ramp, step, smooth } from '../engine.js';
import { C, BARE, fire, smoke, sparks, snow } from '../art.js';

/**
 * The hall as seen from the tube, before any blur.
 *   pwr 0..1 lights    wrecked 0..1 (0 intact, 1 roof down and burning)    sky  colour through the roof
 */
function labFront(g, t, o) {
  const pwr = o.pwr ?? 1, wr = o.wrecked ?? 0;
  g.rect(0, 0, W, H, 0x18223c);
  g.rect(0, 0, W, 20, 0x0c1220);
  for (let x = 10; x < W; x += 50) g.rect(x, 20, 1, 108, 0x0e1528);
  g.rect(0, 52, W, 1, 0x0e1528);
  g.rect(0, 128, W, 52, 0x0d1324); g.rect(0, 128, W, 1, 0x2a3860);
  for (let i = -8; i <= 8; i++) g.line(160 + i * 22, 129, 160 + i * 70, H, 0x141c34);
  for (let i = 0; i < 4; i++) g.rect(0, 134 + i * i * 4, W, 1, 0x141c34);
  // the row of tubes on the far wall
  [40, 100, 160, 220, 280].forEach((x, i) => {
    const l = [0.6, 0, 0.45, 0, 0.3][i] * clamp(pwr * 1.4) * (wr > 0.5 ? 0.2 : 1);
    g.rect(x - 15, 122, 30, 6, C.steel); g.rect(x - 15, 56, 30, 6, C.steel);
    g.rect(x - 13, 62, 26, 60, mix(0x04090f, C.cyanD, l * 0.8));
    g.rect(x - 10, 64, 2, 54, C.white, 0.1 + l * 0.15);
    if (l > 0.05) g.glow(x, 92, 34, C.cyanD, 0.5 * l);
    if (wr > 0.5 && i !== 2) { g.line(x - 8, 70, x + 2, 90, C.white, 1, 0.4); g.line(x + 2, 90, x - 4, 108, C.white, 1, 0.4); }
  });
  // ceiling lamps
  [80, 240].forEach((x, i) => {
    const k = clamp(pwr * 1.6) * (wr > 0.3 && hash(Math.floor(t * 12), i) < 0.3 ? 0.2 : 1);
    g.rect(x - 22, 16, 44, 4, mix(0x1a2030, 0xeaf2ff, k)); if (k > 0.05) g.glow(x, 22, 60, 0xbfd0ff, 0.5 * k);
  });
  // console desk with its screen
  g.rect(52, 112, 46, 16, C.steel); g.rect(52, 112, 46, 1, C.slate); g.rect(60, 100, 26, 12, 0x0a1420);
  if (pwr > 0.1) { g.rect(62, 102, 22, 8, C.cyanD); for (let i = 0; i < 3; i++) g.rect(64, 103 + i * 2, 6 + hash(i, Math.floor(t * 4)) * 12, 1, C.cyan); }
  if (wr > 0.4) {
    const sky = o.sky ?? 0x3a1a1c;
    g.poly([196, 0, 204, 12, 216, 18, 226, 30, 240, 22, 256, 27, 266, 12, 276, 0], sky);
    const was = g.add; g.add = true; g.poly([204, 4, 268, 4, 300, 128, 170, 128], mix(sky, C.white, 0.25), 0.1); g.add = was;
    g.line(270, 16, 214, 128, 0x232b40, 6); g.line(272, 16, 216, 128, 0x44506e, 1);
    for (let i = 0; i < 22; i++) { const x = 190 + hash(i, 61) * 90, hgt = 4 + hash(i, 62) * 12; g.rect(x, 130 - hgt, 6 + hash(i, 63) * 10, hgt + 2, [0x262d42, 0x1a2032, 0x333b55][i % 3]); }
    const fs = (o.fireSize ?? 1);
    fire(g, 250, 126, 18, fs, t, 5); if (fs > 0.1) smoke(g, 250, 112, t, { h: 110, wind: -0.1, a: 0.5, seed: 6 });
    sparks(g, 226, 30, t, 4, 1);
    // a technician who did not get out
    g.rect(108, 124, 26, 5, 0xcdd3df); g.circ(138, 125, 3, C.skin); g.rect(112, 128, 20, 1, 0x8d96a8);
    const pts = [[150, 20], [146, 44], [153, 70], [147, 98], [152, 128], [144, 150], [150, H]];
    for (let i = 0; i + 1 < pts.length; i++) g.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], 0x04050a, i > 3 ? 4 : 2);
    if ((o.snowfall ?? 0) > 0) snow(g, t, { x: 180, y: 0, w: 120, h: 128, n: 40 * o.snowfall, c: 0xc8d2e6 });
  }
}

/**
 * A technician close to the glass, facing us. (x, y) is the chin; s is size (1: head about 20 wide).
 * The face is never drawn: it is blocks that will not settle, the way he cannot place anyone.
 */
function techFront(g, x, y, s, t, o = {}) {
  const coat = o.coat ?? 0xd5dae6, sh = 0x9aa3b8;
  g.poly([x - 30 * s, y + 14 * s, x - 12 * s, y + 5 * s, x + 12 * s, y + 5 * s, x + 30 * s, y + 14 * s, x + 34 * s, H + 10, x - 34 * s, H + 10], coat);
  g.poly([x - 6 * s, y + 5 * s, x, y + 16 * s, x + 6 * s, y + 5 * s], 0x2b3240);
  g.rect(x - 1, y + 16 * s, 2, H, sh); g.rect(x - 22 * s, y + 26 * s, 9 * s, 6 * s, sh);
  g.rect(x - 4 * s, y - 2 * s, 8 * s, 8 * s, 0xc09070);
  g.ellipse(x, y - 11 * s, 9 * s, 11.5 * s, C.skin);
  g.ellipse(x, y - 19 * s, 9.5 * s, 5 * s, o.hair ?? C.hair); g.rect(x - 9.5 * s, y - 19 * s, 19 * s, 3 * s, o.hair ?? C.hair);
  // the face that will not resolve
  const n = Math.max(2, Math.round(3 * s)), tick = Math.floor(t * 5);
  for (let by = y - 17 * s; by < y - 2 * s; by += n) for (let bx = x - 8 * s; bx < x + 8 * s; bx += n) {
    const dx = (bx + n / 2 - x) / (8.5 * s), dy = (by + n / 2 - (y - 10 * s)) / (9.5 * s);
    if (dx * dx + dy * dy > 1) continue;
    const v = hash(Math.round(bx / n), Math.round(by / n), tick + (o.seed ?? 0));
    g.rect(bx, by, n, n, mix(mix(C.skin, 0x8a5a48, v), 0x5a6070, v > 0.8 ? 0.6 : 0));
  }
  if (o.tablet) { g.rect(x + 16 * s, y + 20 * s, 18 * s, 13 * s, 0x1a2030); g.rect(x + 17 * s, y + 21 * s, 16 * s, 11 * s, C.cyanD); g.glow(x + 25 * s, y + 26 * s, 22 * s, C.cyan, 0.4); }
  if (o.tap !== undefined) {                                  // knuckles on the glass, and the ring it makes
    const kx = x - 30 * s, ky = y + 2 * s, k = (o.tap % 1);
    g.rect(kx - 4, ky - 3, 9, 8, C.skin); g.rect(kx - 4, ky + 5, 9, 30, coat);
    if (k < 0.5) g.ring(kx, ky, 4 + k * 30, C.white, 0.5 * (1 - k * 2));
  }
}

/** One of his hands flat on the inside of the glass. side -1 left, 1 right; ghost 0..1 turns it to an outline of light. */
function hand(g, cx, cy, side, t, ghost = 0) {
  const c = BARE.light, d = BARE.mid, e = BARE.dark;
  const parts = [];
  parts.push([cx - 10, cy, 20, 18]);                                       // palm
  for (let i = 0; i < 4; i++) parts.push([cx - 10 + i * 5 + (i > 1 ? 1 : 0), cy - [13, 16, 15, 11][side > 0 ? i : 3 - i], 4, [14, 17, 16, 12][side > 0 ? i : 3 - i]]);
  parts.push(side > 0 ? [cx - 16, cy + 4, 7, 5] : [cx + 9, cy + 4, 7, 5]); // thumb
  parts.push([cx - 9 + side * 4, cy + 18, 18, H]);                         // forearm
  if (ghost <= 0) {
    for (const [x, y, w, h] of parts) { g.rect(x, y, w, h, d); g.rect(x, y, 1, h, c); g.rect(x + w - 1, y, 1, h, e); }
    g.rect(cx - 10, cy + 6, 20, 1, e); g.rect(cx - 7, cy + 18, 16, 2, e);
    return;
  }
  const tick = Math.floor(t * 12);
  for (const [x, y, w, h] of parts) {
    for (let yy = y; yy < Math.min(H, y + h); yy++) for (let xx = x; xx < x + w; xx++) {
      const edge = xx === x || xx === x + w - 1 || yy === y;
      const keep = hash(xx, yy, tick) > ghost * (edge ? 0.55 : 1.05);
      if (keep) g.px(xx, yy, edge ? C.cyan : mix(d, C.cyanD, ghost), edge ? 1 : 0.8 * (1 - ghost));
    }
  }
}

/**
 * The view from inside the tube.
 *   eye 0..1       eyelids (0 shut)                  blur        radius of unfocused vision, pixels
 *   fluid 0..1     level of fluid on the glass       pwr wrecked sky fireSize snowfall  (the hall outside)
 *   techs [{x, y, s, tablet, tap, hair, seed}]       faces 0..1  remembered faces swimming on the glass
 *   hands 0..1     raise his hands to the glass      ghost 0..1  the hands are not there
 *   red 0..1       emergency light                   crack 0..1  the glass
 *   breath 0..1    fog from breathing (0 when there is no body to breathe)
 */
export function pov(g, t, o = {}) {
  const eye = o.eye ?? 1, red = o.red ?? 0;
  labFront(g, t, o);
  for (const k of o.techs || []) techFront(g, k.x, k.y, k.s ?? 1, t, k);
  g.light(mix(mix(0x56607e, 0xb8c0d0, clamp((o.pwr ?? 1) * 1.5)), 0x6a2a30, red * 0.6), [
    { x: 160, y: 60, r: 220, c: 0xff2030, i: red * (0.35 + 0.3 * Math.sin(t * 6)) },
    (o.wrecked ?? 0) > 0.4 ? { x: 250, y: 120, r: 190, c: 0xff8a30, i: (o.fireSize ?? 1) * 1.0 } : null,
    (o.wrecked ?? 0) > 0.4 ? { x: 236, y: 10, r: 240, c: mix(o.sky ?? 0x3a1a1c, C.white, 0.5), i: 0.9 } : null,
  ]);
  if ((o.blur ?? 0) >= 1) g.blur(0, 0, W, H, o.blur);

  // remembered faces, reflected where no one stands
  if ((o.faces ?? 0) > 0) {
    for (let i = 0; i < 5; i++) {
      const life = (t * 0.16 + i * 0.2) % 1, a = Math.sin(life * Math.PI) * o.faces;
      const x = 50 + hash(i, Math.floor(t * 0.16 + i * 0.2), 3) * 220, y = 50 + hash(i, Math.floor(t * 0.16 + i * 0.2), 4) * 50, tick = Math.floor(t * 6);
      const was = g.add; g.add = true;
      for (let by = -20; by < 20; by += 5) for (let bx = -15; bx < 15; bx += 5) {
        if ((bx + 2.5) ** 2 / 225 + (by + 2.5) ** 2 / 400 > 1) continue;
        g.rect(x + bx, y + by, 5, 5, mix(0x405068, 0xc8b0a0, hash(bx, by, tick + i * 7)), 0.5 * a);
      }
      g.add = was;
    }
  }

  // fluid on the glass
  const fl = o.fluid ?? 0;
  if (fl > 0.005) {
    const wl = H * (1 - fl);
    for (let x = 0; x < W; x++) { const y = wl + Math.sin(x * 0.09 + t * 3) * 1.5 + Math.sin(x * 0.23 - t * 2) * 0.8; g.rect(x, y, 1, H - y, 0x1fa898, 0.42); g.px(x, y, 0xbfffee, 0.8); }
    for (let i = 0; i < 16; i++) {
      const sp = 16 + hash(i, 5) * 30, y = H - ((t * sp + hash(i, 6) * H) % H), x = 30 + hash(i, 7) * 260 + Math.sin(t * 2 + i) * 3, r = 1 + hash(i, 8) * 3.5;
      if (y > wl + 3) { g.ring(x, y, r, 0xbfffee, 0.55); g.px(x - r * 0.5, y - r * 0.5, C.white, 0.8); }
    }
  }

  // the glass: streaks, beads of water, cracks
  g.rect(58, 0, 12, H, C.white, 0.05); g.rect(66, 0, 3, H, C.white, 0.05); g.rect(246, 0, 6, H, C.white, 0.04);
  for (let i = 0; i < 26; i++) {
    const x = 28 + hash(i, 21) * 264, y = (hash(i, 22) * H + t * (0.6 + hash(i, 23) * 3)) % H;
    g.px(x, y, C.white, 0.35); g.px(x, y + 1, 0x8fb8d0, 0.35); if (hash(i, 24) < 0.3) g.rect(x, y - 3, 1, 3, C.white, 0.1);
  }
  const cr = o.crack ?? 0;
  if (cr > 0) {
    const hx = 214, hy = 58;
    for (let i = 0; i < 9; i++) {
      let x = hx, y = hy; const a0 = i / 9 * Math.PI * 2 + hash(i, 31);
      for (let k = 0; k < 3 + cr * 7; k++) {
        const a = a0 + (hash(i, k, 32) - 0.5) * 0.9, L = 6 + hash(i, k, 33) * 16, nx = x + Math.cos(a) * L, ny = y + Math.sin(a) * L;
        g.line(x, y, nx, ny, C.white, 1, 0.5); if (hash(i, k, 34) < 0.3) g.line(x, y, x + Math.cos(a + 1.3) * 7, y + Math.sin(a + 1.3) * 7, C.white, 1, 0.3);
        x = nx; y = ny;
      }
    }
    g.circ(hx, hy, 2, C.white, 0.6);
  }

  // breath
  const br = (o.breath ?? 1) * (0.5 + 0.5 * Math.sin(t * 1.6));
  if (br > 0.02) for (let y = -16; y <= 16; y += 1) for (let x = -40; x <= 40; x += 1) {
    const d = (x * x) / 1600 + (y * y) / 256; if (d < 1 && noise((x + 160) * 0.12, (y + 124) * 0.12, 3) > 0.25 + d * 0.3) g.px(160 + x, 124 + y, 0xdfe8f0, 0.16 * br * (1 - d));
  }

  // his hands
  const hd = o.hands ?? 0;
  if (hd > 0) { const y = lerp(H + 24, 96, smooth(hd, 0, 1)); hand(g, 96, y, -1, t, o.ghost ?? 0); hand(g, 224, y + 3, 1, t, o.ghost ?? 0); }

  // the tube around the glass
  const rim = 0x070a12, edge = 0x1c2742;
  for (let y = 0; y < H; y++) {
    const c = Math.round(18 + 9 * Math.pow(Math.abs(y - H / 2) / (H / 2), 2));
    g.rect(0, y, c, 1, rim); g.rect(c, y, 2, 1, edge); g.rect(W - c, y, c, 1, rim); g.rect(W - c - 2, y, 2, 1, edge);
  }
  g.poly([0, 0, W, 0, W, 6, W - 30, 14, 30, 14, 0, 6], rim); g.rect(30, 14, W - 60, 1, edge);
  g.poly([0, H, W, H, W, H - 8, W - 30, H - 15, 30, H - 15, 0, H - 8], rim); g.rect(30, H - 16, W - 60, 1, edge);
  for (let i = 0; i < 5; i++) g.rect(40 + i * 6, H - 9, 4, 2, (o.pwr ?? 1) > 0.03 ? (hash(i, Math.floor(t * 3)) < 0.7 ? (red > 0.5 ? C.alarm : C.cyan) : C.cyanDD) : 0x101420);
  if (o.readout) g.text(o.readout, 76, H - 10, red > 0.5 ? C.alarm : C.cyanD);
  if (red > 0) g.grade(1, 1 - red * 0.25, 1 - red * 0.25);

  // eyelids
  if (eye < 1) {
    const gap = eye * (H / 2 + 26);
    for (let x = 0; x < W; x++) {
      const u = (x - W / 2) / (W / 2), open = gap * (1 - u * u * 0.55) ;
      g.rect(x, 0, 1, Math.max(0, H / 2 - open), 0x000000); g.rect(x, H / 2 + open, 1, H, 0x000000);
      g.rect(x, H / 2 - open, 1, 4, 0x000000, 0.5); g.rect(x, H / 2 + open - 4, 1, 4, 0x000000, 0.5);
    }
  }
}
