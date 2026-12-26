// The pixel canvas: a 320x180 RGBA buffer and everything that draws into it.
// No DOM and no dependencies, so the same code runs in the browser page and in the node renderer.

export const W = 320, H = 180;

const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];

// ---------- deterministic randomness ----------

/** Hash of up to three numbers to a float in [0,1). Same input, same output, on every machine. */
export function hash(a, b = 0, c = 0) {
  let h = (Math.imul(a | 0, 374761393) + Math.imul(b | 0, 668265263) + Math.imul(c | 0, 2147483647)) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  h ^= h >>> 16;
  return (h >>> 0) / 4294967296;
}

/** A seeded generator for laying out things that must not change between frames. */
export function rng(seed) {
  let s = seed | 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Smooth 2D value noise in [0,1). */
export function noise(x, y, seed = 0) {
  const xi = Math.floor(x), yi = Math.floor(y);
  const fx = x - xi, fy = y - yi;
  const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = hash(xi, yi, seed), b = hash(xi + 1, yi, seed);
  const c = hash(xi, yi + 1, seed), d = hash(xi + 1, yi + 1, seed);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

// ---------- small maths ----------

export const clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, k) => a + (b - a) * k;
/** 0 before a, 1 after b, straight in between. */
export const ramp = (t, a, b) => clamp((t - a) / (b - a));
/** Like ramp but eased at both ends. */
export const smooth = (t, a, b) => { const k = ramp(t, a, b); return k * k * (3 - 2 * k); };
/** Rises over [a,b], holds, falls over [c,d]. */
export const pulse = (t, a, b, c, d) => Math.min(ramp(t, a, b), 1 - ramp(t, c, d));
/** Snap a time to the animation rate, so motion holds for whole frames ("on twos" at 12). */
export const step = (t, fps = 12) => Math.floor(t * fps) / fps;

/** Blend two 0xRRGGBB colours. */
export function mix(c0, c1, k) {
  k = clamp(k);
  const r = (c0 >> 16 & 255) + ((c1 >> 16 & 255) - (c0 >> 16 & 255)) * k;
  const g = (c0 >> 8 & 255) + ((c1 >> 8 & 255) - (c0 >> 8 & 255)) * k;
  const b = (c0 & 255) + ((c1 & 255) - (c0 & 255)) * k;
  return (r << 16) | (g << 8) | (b | 0);
}

// ---------- 3x5 font ----------

const FONT_SRC = {
  A: '010101111101101', B: '110101110101110', C: '011100100100011', D: '110101101101110',
  E: '111100110100111', F: '111100110100100', G: '011100101101011', H: '101101111101101',
  I: '111010010010111', J: '001001001101010', K: '101101110101101', L: '100100100100111',
  M: '101111111101101', N: '110101101101101', O: '111101101101111', P: '110101110100100',
  Q: '010101101111011', R: '110101110101101', S: '011100010001110', T: '111010010010010',
  U: '101101101101111', V: '101101101101010', W: '101101111111101', X: '101101010101101',
  Y: '101101010010010', Z: '111001010100111',
  0: '011101101101110', 1: '010110010010111', 2: '110001010100111', 3: '110001010001110',
  4: '101101111001001', 5: '111100110001110', 6: '011100111101111', 7: '111001010010010',
  8: '111101111101111', 9: '111101111001110',
  '.': '000000000000010', ',': '000000000010100', ':': '000010000010000', '!': '010010010000010',
  '?': '110001010000010', '-': '000000111000000', _: '000000000000111', '/': '001001010100100',
  '%': '101001010100101', '#': '101111101111101', '>': '100010001010100', '<': '001010100010001',
  '[': '110100100100110', ']': '011001001001011', '(': '010100100100010', ')': '010001001001010',
  '+': '000010111010000', '=': '000111000111000', "'": '010010000000000', '*': '000101010101000',
  '|': '010010010010010', '~': '111111111111111', '^': '000000111111111',
};
const FONT = {};
for (const k in FONT_SRC) FONT[k] = [...FONT_SRC[k]].map(Number);

export function textWidth(s, scale = 1) { return s.length * 4 * scale - scale; }

// ---------- the canvas ----------

export class Canvas {
  constructor() {
    this.buf = new Uint8ClampedArray(W * H * 4);
    this.tmp = new Uint8ClampedArray(W * H * 4);
    this.ox = 0; this.oy = 0;          // camera offset added to every draw
    this.z = 1;                        // whole-number zoom: one drawn pixel covers z x z screen pixels
    this.add = false;                  // additive drawing (light) when true
    this.cx0 = 0; this.cy0 = 0; this.cx1 = W; this.cy1 = H;  // clip rectangle
  }

  clip(x, y, w, h) {
    const z = this.z;
    this.cx0 = Math.max(0, Math.round(x * z + this.ox)); this.cy0 = Math.max(0, Math.round(y * z + this.oy));
    this.cx1 = Math.min(W, Math.round((x + w) * z + this.ox)); this.cy1 = Math.min(H, Math.round((y + h) * z + this.oy));
  }
  unclip() { this.cx0 = 0; this.cy0 = 0; this.cx1 = W; this.cy1 = H; }

  /** Put one pixel at integer screen coordinates (offset already applied). */
  _p(x, y, c, a) {
    if (x < this.cx0 || y < this.cy0 || x >= this.cx1 || y >= this.cy1) return;
    const i = (y * W + x) * 4, b = this.buf;
    const r = c >> 16 & 255, g = c >> 8 & 255, bl = c & 255;
    if (this.add) { b[i] += r * a; b[i + 1] += g * a; b[i + 2] += bl * a; }
    else if (a >= 1) { b[i] = r; b[i + 1] = g; b[i + 2] = bl; }
    else { b[i] += (r - b[i]) * a; b[i + 1] += (g - b[i + 1]) * a; b[i + 2] += (bl - b[i + 2]) * a; }
  }

  px(x, y, c, a = 1) {
    if (this.z === 1) this._p(Math.round(x + this.ox), Math.round(y + this.oy), c, a);
    else this.rect(Math.round(x), Math.round(y), 1, 1, c, a);
  }

  clear(c = 0) {
    const b = this.buf, r = c >> 16 & 255, g = c >> 8 & 255, bl = c & 255;
    for (let i = 0; i < b.length; i += 4) { b[i] = r; b[i + 1] = g; b[i + 2] = bl; b[i + 3] = 255; }
  }

  rect(x, y, w, h, c, a = 1) {
    const z = this.z;
    let x0, y0, x1, y1;
    if (z === 1) { x0 = Math.round(x + this.ox); y0 = Math.round(y + this.oy); x1 = Math.round(x + this.ox + w); y1 = Math.round(y + this.oy + h); }
    else { x0 = Math.round(Math.round(x) * z + this.ox); y0 = Math.round(Math.round(y) * z + this.oy); x1 = Math.round(Math.round(x + w) * z + this.ox); y1 = Math.round(Math.round(y + h) * z + this.oy); }
    if (x0 < this.cx0) x0 = this.cx0; if (y0 < this.cy0) y0 = this.cy0;
    if (x1 > this.cx1) x1 = this.cx1; if (y1 > this.cy1) y1 = this.cy1;
    for (let yy = y0; yy < y1; yy++) for (let xx = x0; xx < x1; xx++) this._p(xx, yy, c, a);
  }

  /** Outline of a rectangle, one pixel wide. */
  box(x, y, w, h, c, a = 1) {
    this.rect(x, y, w, 1, c, a); this.rect(x, y + h - 1, w, 1, c, a);
    this.rect(x, y + 1, 1, h - 2, c, a); this.rect(x + w - 1, y + 1, 1, h - 2, c, a);
  }

  /** A rectangle filled to a coverage of 0..1 with the ordered dither pattern. */
  dither(x, y, w, h, c, level, a = 1) {
    const z = this.z, x0 = Math.round(x * z + this.ox), y0 = Math.round(y * z + this.oy);
    const lv = level * 16;
    for (let yy = y0; yy < y0 + Math.round(h * z); yy++)
      for (let xx = x0; xx < x0 + Math.round(w * z); xx++)
        if (BAYER[(yy & 3) * 4 + (xx & 3)] < lv) this._p(xx, yy, c, a);
  }

  /** Vertical gradient between two colours. */
  vgrad(x, y, w, h, c0, c1, a = 1) {
    for (let i = 0; i < h; i++) this.rect(x, y + i, w, 1, mix(c0, c1, h > 1 ? i / (h - 1) : 0), a);
  }

  /** A line drawn with a square brush of the given width. */
  line(x0, y0, x1, y1, c, wd = 1, a = 1) {
    const dx = x1 - x0, dy = y1 - y0;
    const n = Math.max(1, Math.ceil(Math.max(Math.abs(dx), Math.abs(dy))));
    const o = (wd - 1) / 2;
    if (wd <= 1) { for (let i = 0; i <= n; i++) this.px(x0 + dx * i / n, y0 + dy * i / n, c, a); return; }
    // Thick lines are meant to be opaque: with alpha below 1 the brush stamps overlap and stack.
    let lx = NaN, ly = NaN;
    for (let i = 0; i <= n; i++) {
      const xx = Math.round(x0 + dx * i / n - o), yy = Math.round(y0 + dy * i / n - o);
      if (xx === lx && yy === ly) continue;
      this.rect(xx, yy, wd, wd, c, a);
      lx = xx; ly = yy;
    }
  }

  circ(cx, cy, r, c, a = 1) {
    const r2 = r * r;
    for (let y = -Math.ceil(r); y <= Math.ceil(r); y++)
      for (let x = -Math.ceil(r); x <= Math.ceil(r); x++)
        if (x * x + y * y <= r2 + r * 0.5) this.px(cx + x, cy + y, c, a);
  }

  ring(cx, cy, r, c, a = 1, th = 1) {
    const ro = (r + th / 2) ** 2, ri = Math.max(0, r - th / 2) ** 2;
    for (let y = -Math.ceil(r + th); y <= Math.ceil(r + th); y++)
      for (let x = -Math.ceil(r + th); x <= Math.ceil(r + th); x++) {
        const d = x * x + y * y;
        if (d <= ro && d >= ri) this.px(cx + x, cy + y, c, a);
      }
  }

  ellipse(cx, cy, rx, ry, c, a = 1) {
    for (let y = -Math.ceil(ry); y <= Math.ceil(ry); y++)
      for (let x = -Math.ceil(rx); x <= Math.ceil(rx); x++)
        if ((x * x) / (rx * rx) + (y * y) / (ry * ry) <= 1.05) this.px(cx + x, cy + y, c, a);
  }

  /** Filled polygon from a flat list [x0,y0,x1,y1,...]. */
  poly(pts, c, a = 1) {
    let ymin = Infinity, ymax = -Infinity;
    for (let i = 1; i < pts.length; i += 2) { ymin = Math.min(ymin, pts[i]); ymax = Math.max(ymax, pts[i]); }
    const n = pts.length / 2;
    for (let y = Math.floor(ymin); y <= Math.ceil(ymax); y++) {
      const xs = [];
      const sy = y + 0.5;
      for (let i = 0; i < n; i++) {
        const xa = pts[i * 2], ya = pts[i * 2 + 1];
        const xb = pts[((i + 1) % n) * 2], yb = pts[((i + 1) % n) * 2 + 1];
        if ((ya <= sy && yb > sy) || (yb <= sy && ya > sy)) xs.push(xa + (sy - ya) / (yb - ya) * (xb - xa));
      }
      xs.sort((p, q) => p - q);
      for (let i = 0; i + 1 < xs.length; i += 2) this.rect(Math.round(xs[i]), y, Math.max(1, Math.round(xs[i + 1]) - Math.round(xs[i])), 1, c, a);
    }
  }

  /** Soft round light, added to what is there. */
  glow(cx, cy, r, c, a = 1) {
    const was = this.add; this.add = true;
    r *= this.z;
    const x0 = Math.round(cx * this.z + this.ox), y0 = Math.round(cy * this.z + this.oy), R = Math.ceil(r);
    for (let y = -R; y <= R; y++)
      for (let x = -R; x <= R; x++) {
        const d = Math.sqrt(x * x + y * y) / r;
        if (d < 1) this._p(x0 + x, y0 + y, c, a * (1 - d) * (1 - d));
      }
    this.add = was;
  }

  /** Text in the 3x5 font. Unknown characters are blanks. */
  text(s, x, y, c, scale = 1, a = 1) {
    s = String(s).toUpperCase();
    for (let k = 0; k < s.length; k++) {
      const gl = FONT[s[k]];
      if (gl) for (let i = 0; i < 15; i++) if (gl[i]) this.rect(x + (k * 4 + i % 3) * scale, y + ((i / 3) | 0) * scale, scale, scale, c, a);
    }
  }
  textC(s, cx, y, c, scale = 1, a = 1) { this.text(s, Math.round(cx - textWidth(String(s), scale) / 2), y, c, scale, a); }

  /**
   * A sprite from rows of characters. `pal` maps a character to a colour; '.' and ' ' are clear.
   * opt: flip (mirror), scale, a (alpha), tint (colour that replaces every opaque pixel).
   */
  sprite(rows, x, y, pal, opt = {}) {
    const sc = opt.scale || 1, a = opt.a ?? 1, w = rows[0].length;
    for (let j = 0; j < rows.length; j++) {
      const row = rows[j];
      for (let i = 0; i < w; i++) {
        const ch = row[opt.flip ? w - 1 - i : i];
        if (ch === '.' || ch === ' ' || ch === undefined) continue;
        const c = opt.tint ?? pal[ch];
        if (c === undefined) continue;
        if (sc === 1) this.px(x + i, y + j, c, a); else this.rect(x + i * sc, y + j * sc, sc, sc, c, a);
      }
    }
  }

  // ---------- light ----------

  /**
   * Light the picture: every pixel is multiplied by the ambient light plus the lights that reach it.
   * ambient is a colour (0x000000 is pitch dark, 0xffffff leaves the picture as drawn).
   * lights: [{x, y, r, c, i}] in screen pixels; r is the reach, c the colour, i the strength.
   * Draw the set at full brightness, call this, then draw anything that must stay bright on top.
   */
  light(ambient, lights) {
    const b = this.buf;
    const ar = (ambient >> 16 & 255) / 255, ag = (ambient >> 8 & 255) / 255, ab = (ambient & 255) / 255;
    const L = lights.filter((l) => l && l.i > 0.001 && l.r > 0).map((l) => ({
      x: l.x + this.ox, y: l.y + this.oy, r2: l.r * l.r, r: l.r,
      cr: (l.c >> 16 & 255) / 255 * l.i, cg: (l.c >> 8 & 255) / 255 * l.i, cb: (l.c & 255) / 255 * l.i,
    }));
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      let r = ar, g = ag, bl = ab;
      for (let k = 0; k < L.length; k++) {
        const l = L[k], dx = x - l.x, dy = y - l.y, d2 = dx * dx + dy * dy;
        if (d2 < l.r2) { const f = 1 - Math.sqrt(d2) / l.r, f2 = f * f; r += l.cr * f2; g += l.cg * f2; bl += l.cb * f2; }
      }
      const i = (y * W + x) * 4;
      b[i] *= r > 1.6 ? 1.6 : r; b[i + 1] *= g > 1.6 ? 1.6 : g; b[i + 2] *= bl > 1.6 ? 1.6 : bl;
    }
  }

  // ---------- copying ----------

  /** Copy the whole picture, to paste back later with stamp. */
  grab() { return this.buf.slice(); }

  /**
   * Paste a grabbed picture, scaled by `sc` (0.5 halves it), with its top-left at (dx, dy).
   * Used for screens that show another view, and for shrinking a view into a camera feed.
   */
  stamp(img, dx, dy, sc = 1, a = 1, sx = 0, sy = 0, sw = W, sh = H) {
    const dw = Math.round(sw * sc), dh = Math.round(sh * sc), b = this.buf;
    for (let y = 0; y < dh; y++) {
      const yy = dy + y; if (yy < this.cy0 || yy >= this.cy1) continue;
      const py = Math.min(H - 1, sy + Math.floor(y / sc));
      for (let x = 0; x < dw; x++) {
        const xx = dx + x; if (xx < this.cx0 || xx >= this.cx1) continue;
        const px = Math.min(W - 1, sx + Math.floor(x / sc));
        const s = (py * W + px) * 4, o = (yy * W + xx) * 4;
        if (a >= 1) { b[o] = img[s]; b[o + 1] = img[s + 1]; b[o + 2] = img[s + 2]; }
        else { b[o] += (img[s] - b[o]) * a; b[o + 1] += (img[s + 1] - b[o + 1]) * a; b[o + 2] += (img[s + 2] - b[o + 2]) * a; }
      }
    }
  }

  // ---------- whole-screen effects ----------

  /** Multiply the picture by k (0 is black). */
  fade(k) {
    if (k >= 1) return;
    const b = this.buf; k = Math.max(0, k);
    for (let i = 0; i < b.length; i += 4) { b[i] *= k; b[i + 1] *= k; b[i + 2] *= k; }
  }

  /** Multiply each channel by its own factor: a coloured light over the whole frame. */
  grade(r, g, bl) {
    const b = this.buf;
    for (let i = 0; i < b.length; i += 4) { b[i] *= r; b[i + 1] *= g; b[i + 2] *= bl; }
  }

  /** Blend the whole picture toward one colour. */
  tint(c, a) { const ox = this.ox, oy = this.oy; this.ox = this.oy = 0; this.rect(0, 0, W, H, c, a); this.ox = ox; this.oy = oy; }

  /** Add light to the whole picture. */
  flash(c, a) {
    if (a <= 0) return;
    const was = this.add; this.add = true; this.tint(c, a); this.add = was;
  }

  /** Darken toward the corners. */
  vignette(a = 0.5) {
    const b = this.buf;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const dx = (x - W / 2) / (W / 2), dy = (y - H / 2) / (H / 2);
      const k = 1 - a * clamp((dx * dx + dy * dy - 0.35) / 1.2);
      const i = (y * W + x) * 4; b[i] *= k; b[i + 1] *= k; b[i + 2] *= k;
    }
  }

  /** Darken every other row, like a monitor. */
  scanlines(a = 0.25) {
    const b = this.buf;
    for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4; b[i] *= 1 - a; b[i + 1] *= 1 - a; b[i + 2] *= 1 - a; }
  }

  /** Box blur of a region, radius in pixels. */
  blur(x, y, w, h, r) {
    if (r < 1) return;
    x = Math.max(0, x | 0); y = Math.max(0, y | 0); w = Math.min(W - x, w | 0); h = Math.min(H - y, h | 0);
    const b = this.buf, t = this.tmp; r = r | 0;
    for (let pass = 0; pass < 2; pass++) {
      // horizontal into tmp
      for (let yy = y; yy < y + h; yy++) for (let xx = x; xx < x + w; xx++) {
        let sr = 0, sg = 0, sb = 0, n = 0;
        for (let k = -r; k <= r; k++) { const q = xx + k; if (q < x || q >= x + w) continue; const i = (yy * W + q) * 4; sr += b[i]; sg += b[i + 1]; sb += b[i + 2]; n++; }
        const o = (yy * W + xx) * 4; t[o] = sr / n; t[o + 1] = sg / n; t[o + 2] = sb / n;
      }
      // vertical back into buf
      for (let yy = y; yy < y + h; yy++) for (let xx = x; xx < x + w; xx++) {
        let sr = 0, sg = 0, sb = 0, n = 0;
        for (let k = -r; k <= r; k++) { const q = yy + k; if (q < y || q >= y + h) continue; const i = (q * W + xx) * 4; sr += t[i]; sg += t[i + 1]; sb += t[i + 2]; n++; }
        const o = (yy * W + xx) * 4; b[o] = sr / n; b[o + 1] = sg / n; b[o + 2] = sb / n;
      }
    }
  }

  /** Replace a region with blocks of n x n pixels (the censored-face look). */
  mosaic(x, y, w, h, n) {
    if (n < 2) return;
    x = Math.max(0, x | 0); y = Math.max(0, y | 0); w = Math.min(W - x, w | 0); h = Math.min(H - y, h | 0);
    const b = this.buf;
    for (let by = y; by < y + h; by += n) for (let bx = x; bx < x + w; bx += n) {
      let sr = 0, sg = 0, sb = 0, c = 0;
      for (let yy = by; yy < Math.min(by + n, y + h); yy++) for (let xx = bx; xx < Math.min(bx + n, x + w); xx++) { const i = (yy * W + xx) * 4; sr += b[i]; sg += b[i + 1]; sb += b[i + 2]; c++; }
      sr /= c; sg /= c; sb /= c;
      for (let yy = by; yy < Math.min(by + n, y + h); yy++) for (let xx = bx; xx < Math.min(bx + n, x + w); xx++) { const i = (yy * W + xx) * 4; b[i] = sr; b[i + 1] = sg; b[i + 2] = sb; }
    }
  }

  /**
   * Digital damage: bands of rows slide sideways, some blocks repeat, red and blue split apart.
   * amount 0..1; seed changes the pattern (pass a stepped time so it holds for a frame or two).
   */
  glitch(amount, seed) {
    if (amount <= 0) return;
    const b = this.buf, t = this.tmp; t.set(b);
    let y = 0, k = 0;
    while (y < H) {
      const bh = 1 + Math.floor(hash(seed, k, 1) * 14); k++;
      if (hash(seed, k, 2) < amount * 0.7) {
        const sh = Math.round((hash(seed, k, 3) - 0.5) * 2 * (4 + amount * 60));
        const split = Math.round(amount * 4 * hash(seed, k, 4));
        for (let yy = y; yy < Math.min(H, y + bh); yy++) for (let x = 0; x < W; x++) {
          const o = (yy * W + x) * 4;
          const sx = ((x - sh) % W + W) % W;
          b[o] = t[(yy * W + ((sx + split) % W)) * 4];
          b[o + 1] = t[(yy * W + sx) * 4 + 1];
          b[o + 2] = t[(yy * W + ((sx - split + W) % W)) * 4 + 2];
        }
      }
      y += bh;
    }
    // a few stuck blocks
    const nb = Math.floor(amount * 6 * hash(seed, 99));
    for (let i = 0; i < nb; i++) {
      const bw = 8 + Math.floor(hash(seed, i, 5) * 40), bh = 2 + Math.floor(hash(seed, i, 6) * 10);
      const bx = Math.floor(hash(seed, i, 7) * (W - bw)), by = Math.floor(hash(seed, i, 8) * (H - bh));
      const c = [0x00ffc8, 0xff2a6d, 0xffffff, 0x000000][Math.floor(hash(seed, i, 9) * 4)];
      const ox = this.ox, oy = this.oy; this.ox = this.oy = 0;
      this.dither(bx, by, bw, bh, c, 0.5, 0.7); this.ox = ox; this.oy = oy;
    }
  }

  /** Random specks: film grain when light, static when heavy. */
  grain(a, seed) {
    const b = this.buf;
    for (let i = 0, n = 0; i < b.length; i += 4, n++) {
      const d = (hash(n, seed) - 0.5) * 255 * a;
      b[i] += d; b[i + 1] += d; b[i + 2] += d;
    }
  }

  /**
   * Last step of every frame: reduce to `levels` steps per channel with ordered dither.
   * This is what makes gradients and glows read as pixel art instead of smooth video.
   */
  quantize(levels = 12) {
    const b = this.buf, q = 255 / (levels - 1);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = (y * W + x) * 4, d = (BAYER[(y & 3) * 4 + (x & 3)] + 0.5) / 16 - 0.5;
      b[i] = Math.round(b[i] / q + d) * q; b[i + 1] = Math.round(b[i + 1] / q + d) * q; b[i + 2] = Math.round(b[i + 2] / q + d) * q;
    }
  }
}
