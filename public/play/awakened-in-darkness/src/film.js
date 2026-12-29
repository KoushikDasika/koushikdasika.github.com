// The film: which shot is on screen at each second of the song, and what happens in it.
// Read SHOTS from the top; each entry is [start time, shot function]. A shot gets the canvas, its own
// local time, and the song time. Section times come from story.js (T).

import { W, H, hash, clamp, lerp, mix, ramp, smooth, step, pulse } from './engine.js';
import { C, BLUE, BARE, RED, TECH, figure, runPose, walkPose, aimPose, fallPose, explosion } from './art.js';
import { T, DURATION, FPS, station, beat, struck, keys, pad, nearestHit } from './story.js';
import { hall, tubeClose, FL, TUBE_X } from './scenes/hall.js';
import { battleBack, battleFront, exterior, netmap, uplink, walker, GROUND } from './scenes/war.js';
import { pov } from './scenes/pov.js';
import { terminal, memHome, memFamily, memSquad, memChild, salvage, corrupt, cloud } from './scenes/mind.js';

export { DURATION, FPS };

// ---------- helpers shared by shots ----------

/** The center's state at song time t, in the shape the hall wants. */
const st = (t, extra = {}) => ({ ...station(t), ...extra });

/** Lines in the center's voice, typed along the bottom of third-person shots. lines: [[at, text, colour]]. */
function log(g, lt, lines) {
  const shown = lines.filter((l) => lt >= l[0]).slice(-2);
  const ox = g.ox, oy = g.oy; g.ox = g.oy = 0;
  shown.forEach((l, i) => {
    const s = l[1].slice(0, Math.floor((lt - l[0]) * 40)), y = H - 8 - (shown.length - 1 - i) * 8;
    g.rect(3, y - 1, s.length * 4 + 5, 7, 0x000000, 0.75);
    g.text(s, 5, y, l[2] ?? C.cyan);
    if (i === shown.length - 1 && Math.floor(lt * 3) % 2 === 0) g.rect(5 + s.length * 4, y, 3, 5, l[2] ?? C.cyan);
  });
  g.ox = ox; g.oy = oy;
}

// ---------- the last of the power ----------

const POWER_FAILING = T.end - 0.5;     // seconds: the picture starts its fade to black here, and the last cell starts to fail
const POWER_OUT = T.end + 2.7;         // seconds: the last cell goes dark for good, after the picture has reached black
const DISPLAY_OUT = T.end + 2.95;      // seconds: with no power the read-out itself dies a moment later
const LAST_BLIP = 0.2;                 // seconds the cell holds steady just before POWER_OUT, so that going out is seen
const FLICKER_TICKS_PER_SECOND = 12;   // how often the failing cell can change between lit and dark

/** Whether the center's last power cell is lit at song time t: nearly steady, then dark more and more often until POWER_OUT. */
function lastCellLit(t) {
  if (t >= POWER_OUT) return false;
  if (t >= POWER_OUT - LAST_BLIP) return true;
  const chanceLit = lerp(0.94, 0.3, ramp(t, POWER_FAILING, POWER_OUT - LAST_BLIP));
  return hash(Math.floor(t * FLICKER_TICKS_PER_SECOND), 71) < chanceLit;
}

/**
 * The center's power read-out, bottom right, in the style of the status board: the label and a row of
 * fifteen cells. Only the first cell has anything left in it; `lit` says whether it is on in this frame.
 */
function powerGauge(g, lit) {
  const ox = g.ox, oy = g.oy; g.ox = g.oy = 0;
  const x = W - 84, y = H - 8;                         // same baseline as the log line on the left
  g.rect(x - 2, y - 1, 81, 7, 0x000000, 0.75);
  g.text('PWR', x, y, lit ? C.amber : C.amberD);
  g.rect(x + 14, y, 62, 5, 0x0c1c28);                  // the empty track of the fifteen cells
  if (lit) g.rect(x + 15, y + 1, 3, 3, C.amber);
  g.ox = ox; g.oy = oy;
}

/** Camera shake of the given strength, new every frame. */
function shake(g, t, amt) { g.ox = Math.round((hash(Math.floor(t * 24), 1) - 0.5) * 2 * amt); g.oy = Math.round((hash(Math.floor(t * 24), 2) - 0.5) * 2 * amt); }

/** Armour that thins out as the stocks do: 0 is full blue kit, 1 is a bare printed body. */
const worn = (m) => ({ ...BLUE, dark: mix(BLUE.dark, BARE.dark, m), mid: mix(BLUE.mid, BARE.mid, m), light: mix(BLUE.light, BARE.light, m), bare: m > 0.85 });

/**
 * One death on the battlefield. He runs, is killed at local time `die`, falls, and his mind goes up the beam.
 *   kind 'shell' | 'shot'   mast  screen x of the relay mast (omit for none)   mastAlive   wear 0..1
 *   walk 0..1 the red walker's progress   mastHit  local time the walker destroys the mast
 */
function battle(g, lt, t, o = {}) {
  const die = o.die ?? 1e9, hx = o.hx ?? 124, run = Math.min(lt, die), dead = lt >= die;
  const scroll = (o.scroll0 ?? 0) + run * 46, sDie = (o.scroll0 ?? 0) + Math.min(die, 1e6) * 46;
  shake(g, t, 2.2 * beat(t, 'kick', 0.14) + (dead ? 5 * (1 - ramp(lt, die, die + 0.5)) : 0));
  const mastDead = o.mastHit !== undefined && lt >= o.mastHit;
  battleBack(g, lt, t, { scroll, heat: o.heat ?? 1, walker: o.walk, tower: o.mast !== undefined ? { x: o.mast + (die < 1e6 ? sDie : scroll) * 0.4, alive: (o.mastAlive ?? true) && !mastDead } : undefined });
  // red soldiers ahead, in the world: kneeling and firing until he reaches them
  for (let i = 0; i < 3; i++) {
    const sx = (((i * 230 + 200 - scroll) % 690) + 690) % 690;
    if (sx > W + 20) continue;
    if (sx > hx + 54) {
      const f = figure(g, sx, GROUND, { dir: -1, ...aimPose(beat(t, 'kick', 0.1), i % 2 === 0) }, RED);
      if (struck(t, 'kick', 0.3) && hash(Math.floor(t * 24), i) < 0.6) { g.glow(f.muzzle[0], f.muzzle[1], 6, C.orange, 1); g.line(f.muzzle[0], f.muzzle[1], f.muzzle[0] - 60, f.muzzle[1] + (hash(i, Math.floor(t * 24)) - 0.5) * 8, C.red); }
    } else figure(g, sx, GROUND - 1, { dir: -1, rot: -Math.PI / 2, lift: -8, uaF: -0.5, laF: -1 }, RED);
  }
  // two of his own, running with him
  for (let i = 0; i < 2; i++) { const x = hx - 46 - i * 38 + (dead ? (lt - die) * 46 : 0); figure(g, x, GROUND + 1, runPose(step(lt, 12) * 2.2 + 0.3 + i * 0.4), BLUE); }
  // him
  const pal = worn(o.wear ?? 0);
  let head;
  if (!dead) {
    const f = figure(g, hx, GROUND, runPose(step(lt, 12) * 2.2), pal);
    head = f.head;
    if (struck(t, 'snare', 0.3)) { g.glow(f.muzzle[0], f.muzzle[1], 7, C.cyan, 1); g.line(f.muzzle[0], f.muzzle[1], f.muzzle[0] + 70, f.muzzle[1] - 2, C.cyan); }
    if (o.tag) g.text('V-417', f.head[0] - 9, f.head[1] - 18, C.white);
    g.rect(f.head[0] - 2, f.head[1] - 10, 5, 1, C.white); g.rect(f.head[0] - 1, f.head[1] - 9, 3, 1, C.white); g.px(f.head[0], f.head[1] - 8, C.white);
    if (o.kind === 'shot' && lt > die - 0.12) g.line(hx + 6, GROUND - 16, hx + 6 + (die - lt) * 1400, GROUND - 17, C.red, 2);
  } else {
    const fp = fallPose((lt - die) / 0.9), f = figure(g, hx + fp.dx, GROUND, fp.pose, pal);
    head = f.head;
    if (o.kind === 'shot') { if (lt - die < 0.15) g.glow(hx + 3, GROUND - 16, 12, C.red, 1); }
    else explosion(g, hx + 8, GROUND - 3, (lt - die) / 0.9, 15, 3);
    if (lt > die + 0.9 && Math.floor(lt * 6) % 2 === 0) g.glow(head[0], head[1], 5, C.amber, 0.9);
  }
  if (o.mastHit !== undefined && o.mast !== undefined) {                 // the walker takes out the relay
    const k = (lt - o.mastHit + 0.35) / 0.35;
    if (k > 0 && k < 1) g.line(lerp(W + 10, o.mast, k), lerp(96, 100, k), lerp(W + 10, o.mast, k) + 16, 96, C.fire, 2);
    explosion(g, o.mast, 106, (lt - o.mastHit) / 0.9, 16, 9);
  }
  if (dead && o.mast !== undefined) uplink(g, head[0], head[1], (lt - die - 0.9) / (o.upTime ?? 1.3), lt, mastDead ? null : [o.mast - 3, 103], mastDead ? 0.8 : 0);
  battleFront(g, lt, t, { scroll, heat: o.heat ?? 1 });
  if (dead && lt - die < 0.14) g.flash(C.white, 1 - (lt - die) / 0.14);
}

/** Signal traces through the body while the mind is written in: drawn inside the close tube, at its zoom. */
function synapses(k) {
  return (g, cx, y) => {
    const pts = [[0, 4], [0, 10], [0, 18], [0, 26], [-7, 12], [-9, 20], [-9, 28], [7, 12], [9, 20], [9, 28], [-3, 34], [-3, 43], [3, 34], [3, 43]];
    const links = [[0, 1], [1, 2], [2, 3], [1, 4], [4, 5], [5, 6], [1, 7], [7, 8], [8, 9], [3, 10], [10, 11], [3, 12], [12, 13]];
    const tt = k * links.length;
    links.forEach(([a, b], i) => { if (i < tt) g.line(cx + pts[a][0], y + pts[a][1], cx + pts[b][0], y + pts[b][1], C.white, 1, i > tt - 2 ? 1 : 0.55); });
    pts.forEach((p, i) => { if (i <= tt + 1) g.px(cx + p[0], y + p[1], C.white); });
    for (let i = 0; i < 12; i++) { const a = hash(i, Math.floor(k * 60)) * 6.28, r = hash(i, 5, Math.floor(k * 60)) * 4; if (k > 0.02) g.px(cx + Math.cos(a) * r, y + 4 + Math.sin(a) * r, C.cyan); }
  };
}

/** Dress a full-frame picture as a security camera feed. */
function camFeed(g, t, n, name) {
  g.grade(0.8, 1, 0.92); g.scanlines(0.2);
  g.text('CAM ' + pad(n, 2) + '  ' + name, 6, 5, C.white);
  if (Math.floor(t * 2) % 2 === 0) { g.circ(W - 28, 7, 2, C.alarm); } g.text('REC', W - 22, 5, C.white);
  g.box(2, 2, W - 4, H - 4, C.white, 0.25);
}

const SKY_WAR = 0x3a1a1c, SKY_SNOW = 0x39435c;

// ---------- what he sees while he is rebuilt ----------

const MEM = { home: memHome, family: memFamily, kite: memChild };

/**
 * A memory cuts in over whatever is on screen: a warm burst, the picture, then back to the cold.
 * k is 0..1 through the flash; lost 0..1 is how much of it the cache can no longer read.
 */
function remember(g, t, kind, k, lost) {
  const view = g.grab();
  g.ox = g.oy = 0; g.z = 1; g.add = false; g.unclip();
  MEM[kind](g, 3 + t * 0.6);
  corrupt(g, lost, kind.length + Math.floor(lost * 20), Math.floor(t * 8));
  g.flash(0xfff0d8, 0.8 * (1 - ramp(k, 0, 0.3)));
  if (k > 0.6) g.stamp(view, 0, 0, 1, (k - 0.6) / 0.4);
}

// Home, his wife and the children flash past each time he is brought back. [song time, seconds, memory, lost].
// The times snap to the nearest drum hit. Early ones are whole; each rebuild after the bomb loses more,
// so the first time the memory is whole again is the last section of the film.
const FLASHES = [
  [41.5, 0.4, 'home', 0], [42.6, 0.55, 'family', 0], [44.1, 0.4, 'kite', 0],             // dying, then waking: verse 1
  [T.faces1 + 1.0, 0.7, 'family', 0.03], [T.faces1 + 6.3, 0.45, 'home', 0.03],           // a face at the glass, and hers
  [T.expires + 5.5, 0.3, 'family', 0.06], [T.expires2 + 3.7, 0.3, 'kite', 0.08],         // rebuilds 0413, 0414
  [T.secured + 2.0, 0.45, 'home', 0.08], [T.secured + 4.7, 0.5, 'family', 0.1], [T.secured + 7.4, 0.4, 'kite', 0.1],
  [T.sysError + 6.0, 0.4, 'family', 0.3], [T.sysError + 8.2, 0.35, 'home', 0.36],        // rebuild 0415, under the broken roof
  [T.corrupted + 1.2, 0.45, 'family', 0.42], [T.corrupted + 3.5, 0.4, 'home', 0.48],      // after the bomb
  [T.second + 4.6, 0.4, 'family', 0.6], [T.senses + 2.6, 0.45, 'home', 0.66],            // the last rebuild
  [T.passage2 + 2.2, 0.4, 'family', 0.72], [T.passage2 + 6.6, 0.35, 'kite', 0.78],
  [T.verse2 + 0.5, 0.45, 'home', 0.7], [T.verse2 + 2.3, 0.45, 'family', 0.72],           // verse 2
  [T.faces2 + 1.0, 0.6, 'family', 0.62], [T.verse2 + 32.6, 0.35, 'home', 0.82],
].map(([s, d, kind, lost]) => [nearestHit(s), d, kind, lost]);

// ---------- the shots ----------

const SHOTS = [
  // ---- 0:00 quiet opening: the center at night, the war far off ----
  [0, (g, lt, t) => {
    exterior(g, lt, t, { damage: 0.06, pwr: 0.82, heat: 0.5, flak: lt > 6, beam: 0 });
    for (let i = 0; i < 3; i++) if (hash(Math.floor(lt * 3), i) < 0.3) g.glow(20 + hash(Math.floor(lt * 3), i, 2) * 120, 114, 22, C.fire, 0.35);
    const a = pulse(lt, 2.5, 4.5, 9, 10.5);
    if (a > 0) g.textC('AWAKENED IN DARKNESS', W / 2, 24, C.white, 2, a);
    g.fade(ramp(lt, 0.3, 3.5));
  }],
  [11.5, (g, lt, t) => {
    hall(g, lt, st(t, { body: 0, fluid: 0.92, tubeLit: 0.55, boardMsg: lt > 4.5 ? 'V-417 DEPLOYED' : null, boardCol: C.cyanD, techs: [{ x: 196, dir: -1 }, { x: lerp(70, 128, ramp(lt, 0, 6)), mode: lt < 6 ? 'walk' : 'work', dir: 1 }] }));
    log(g, lt, [[0.5, 'RECLAMATION CENTER 7'], [2.6, 'REBUILD TUBE 01: STANDING BY']]);
  }],

  // ---- 0:19 the band comes in: the front ----
  [T.band, (g, lt, t) => {
    battle(g, lt, t, { die: T.hit - T.band, tag: lt < 5, walk: keys(lt, [[0, 0], [8, 0.2], [19, 0.52]]), mast: 232, kind: 'shell', upTime: 1.6 });
    if (lt > T.hitDip - T.band && lt < T.hit - T.band) { const k = (lt - (T.hitDip - T.band)); g.line(lerp(W + 20, 132, k * k), lerp(60, GROUND - 6, k * k), lerp(W + 20, 132, k * k) + 18, lerp(60, GROUND - 6, k * k) - 5, C.fire, 2); }
    g.fade(1 - ramp(t, 41.2, 42));
  }],

  // ---- 0:42 verse 1, first person: waking in the tube ----
  [T.verse1, (g, lt, t) => {
    const tap = lt > 16 && lt < 21 ? lt * 1.6 : undefined;
    const lean = smooth(lt, 24.8, 28);
    pov(g, lt, {
      eye: keys(lt, [[0, 0], [1.2, 0.22], [2.1, 0.06], [3.4, 0.4], [4.3, 0.3], [7, 1]]) * (1 - pulse(lt, 13, 13.12, 13.2, 13.35)),
      blur: Math.round(keys(lt, [[0, 7], [8, 5], [18, 2], [24, 2], [30, 1], [33, 0]])),
      fluid: keys(lt, [[0, 1], [8, 1], [23, 0]]),
      techs: [
        { x: keys(lt, [[6.5, -60], [9.5, 108]]), y: 78 + lean * 14, s: 1.3 + lean * 0.75, tap, seed: 1 },
        ...(lt > 12 ? [{ x: keys(lt, [[12, 380], [15, 238]]), y: 70 + lean * 5, s: 1.0 + lean * 0.25, tablet: true, hair: 0x6a4a2a, seed: 5 }] : []),
      ],
      hands: ramp(lt, 19.5, 22.5),
      readout: 'CYCLE 0412  ' + (lt < 8 ? 'SUBJECT WAKING' : lt < 23 ? 'DRAINING' : lt < 31 ? 'VITALS OK' : 'RELEASE'),
    });
    g.flash(C.white, ramp(lt, 32.6, 35.6));
  }],

  // ---- 1:17 "rebirth of consciousness": third person, he is kitted and sent back ----
  [T.rebirth1, (g, lt, t) => {
    const armoured = lt > 3.2;
    const x = keys(lt, [[0, TUBE_X], [4.2, TUBE_X], [10.4, 348]]);
    const pose = lt < 4.2 ? { uaF: 0.1 + ramp(lt, 2.4, 3.2) * 1.2, laF: 0.3 + ramp(lt, 2.4, 3.2) * 1.2, uaB: -0.1, laB: 0.1 } : runPose(step(lt, 12) * 1.9, true);
    hall(g, lt, st(t, {
      body: 0, fluid: 0.05, tubeLit: 0.5,
      techs: [{ x: 196, dir: -1 }, { x: 134, dir: 1, ph: 2 }],
      people: [{ x, pose: { dir: 1, ...pose, gun: armoured }, pal: armoured ? BLUE : BARE }],
    }));
    if (lt > 3.2 && lt < 3.5) g.flash(C.cyan, 0.7 * (1 - (lt - 3.2) / 0.3));
    g.flash(C.white, 1 - ramp(lt, 0, 0.6));
    log(g, lt, [[0.4, 'CYCLE 0412: CONSCIOUSNESS RESTORED'], [3.4, 'NEURAL NET ON-LINE. RETURN TO FRONT.']]);
  }],

  // ---- 1:28 "as physical vessel expires": he dies, he dies again ----
  [T.expires, (g, lt, t) => { battle(g, lt, t, { die: 3.0, kind: 'shot', mast: 236, scroll0: 900, upTime: 1.0 }); log(g, lt, [[3.2, 'VESSEL 0412 EXPIRED', C.alarm]]); }],
  [T.expires + 5.0, (g, lt, t) => {
    hall(g, lt, st(t, { body: lt * 2.2, printing: lt < 1.85, tubeLit: 1, techs: [{ x: 196, dir: -1 }] }));
    log(g, lt, [[0, 'REBUILD 0413']]);
  }],
  [T.expires2, (g, lt, t) => { battle(g, lt, t, { die: 1.3, kind: 'shell', mast: 220, scroll0: 2100, upTime: 0.9, wear: 0.1 }); log(g, lt, [[1.5, 'VESSEL 0413 EXPIRED', C.alarm]]); }],
  [T.expires2 + 3.1, (g, lt, t) => {
    hall(g, lt, st(t, { body: lt * 2.4, printing: lt < 1.7, tubeLit: 1, techs: [{ x: 196, dir: -1 }] }));
    log(g, lt, [[0, 'REBUILD 0414']]);
  }],

  // ---- 1:40 "commence the passage": the mind travels the relay chain ----
  [T.passage, (g, lt, t) => netmap(g, lt, { go: smooth(lt, 0.4, 7.6), fid: 0.99, label: 'CEREBRAL TRANSFER   V-417 > RC-7' })],
  [T.passage + 7.8, (g, lt, t) => {
    exterior(g, lt, t, { damage: 0.06, pwr: 0.8, flak: true, beam: ramp(lt, 0, 1.4), craft: lt / 5 });
    log(g, lt, [[0.3, 'SIGNAL RECEIVED. ALL CONNECTIONS SECURE.']]);
  }],

  // ---- 1:51 "secured all connections, synaptic": the mind is written into the new body ----
  [T.secured, (g, lt, t) => {
    const k = ramp(lt, 0.3, 9.3);
    tubeClose(g, lt, { body: 2 + k * 2, printing: true, ghost: synapses(k) });
    g.text('SYNAPTIC MAP ' + pad(Math.round(k * 100), 3) + '%', 208, 60, C.cyan); g.text('CYCLE 0414', 208, 52, C.fog);
    g.rect(208, 68, 80, 3, C.cyanDD); g.rect(208, 68, 80 * k, 3, C.cyan);
    g.text('LIVE', 208, 76, Math.floor(lt * 3) % 2 ? C.alarm : C.redD);
  }],

  // ---- 2:00 "signal transmission": the reds find the relay chain ----
  [T.signal, (g, lt, t) => { battle(g, lt, t, { die: 0.9, kind: 'shot', mast: 226, scroll0: 3300, upTime: 1.2, wear: 0.15, walk: 0.3 + lt * 0.03, mastHit: 4.4 }); log(g, lt, [[1.1, 'VESSEL 0414 EXPIRED', C.alarm], [4.9, 'RELAY 3 LOST', C.alarm]]); }],
  // Relay 3 is gone, so the signal gets as far as the break and stops there: it never reaches the center.
  [T.signal + 6.6, (g, lt, t) => netmap(g, lt, { go: smooth(lt, 0, 3.8) * 0.5, fid: keys(lt, [[0, 0.95], [2, 0.8], [3.6, 0.66]]), dead: lt > 0.5 ? [3] : [], front: 60 + lt * 5, label: lt < 3.5 ? 'CEREBRAL TRANSFER   REROUTING' : 'CEREBRAL TRANSFER   NO ROUTE PAST R3', bits: true })],
  // With nothing arriving, the center starts reading him out of its memory cache instead.
  [T.lost, (g, lt, t) => netmap(g, lt, { go: 0.5, fid: 0.66, dead: lt > 2.4 ? [3, 5] : [3], front: 88 + lt * 9, cache: lt > 0.9 ? ramp(lt, 0.9, 6) * 0.74 : undefined, label: lt > 0.9 ? 'CEREBRAL TRANSFER   FAILED. SOURCE: CACHE' : 'CEREBRAL TRANSFER   NO ROUTE PAST R3', bits: true })],

  // ---- 2:19 "plummeting down": the bomb ----
  [T.plummet, (g, lt, t) => {
    const k = lt / (T.fissure - T.plummet) * 0.5;
    exterior(g, lt, t, { damage: 0.08, pwr: 0.78, flak: true, mastsDead: 2, craft: 0.3 + lt * 0.12, strike: { k } });
  }],

  // ---- 2:23 "binary fissure": the hall splits ----
  [T.fissure, (g, lt, t) => {
    shake(g, t, 7 * (1 - ramp(lt, 0, 1.6)) + 1.5 * beat(t, 'kick', 0.12));
    hall(g, lt, st(t, {
      body: 2.4, printing: lt > 2 && Math.floor(lt * 5) % 3 > 0, crack: 0.5, alarm: ramp(lt, 0.4, 1.2), emergency: ramp(lt, 1, 2), blast: 1 - ramp(lt, 0, 1.2), sky: SKY_WAR,
      boardMsg: lt > 1.2 ? 'SYSTEM ERROR' : null, armBroken: true, lamp: 0.25,
      techs: [{ x: 150 - ramp(lt, 0, 0.5) * 22, mode: 'dead', dir: -1 }, { x: 196 - lt * 34, mode: 'run', dir: -1 }],
    }));
    g.flash(C.white, 1 - ramp(lt, 0, 0.7));
  }],
  [T.sysError, (g, lt, t) => {
    const errs = ['SYSTEM ERROR', 'DOMAIN UNKNOWN', 'STRUCTURAL BREACH: ROOF, BAY 4', 'BIOMASS LINE: PRESSURE LOSS', 'BUILD ARM 2: NO RESPONSE', 'CACHE LINK: SEVERED', 'RELAY 3: LOST', 'RELAY 5: LOST', 'POWER BUS B: FAULT', 'TRANSFER IN PROGRESS: DO NOT INTERRUPT', 'STAFF: 1 OF 6 RESPONDING', 'TUBES 02-05: OFFLINE', 'DOMAIN UNKNOWN', 'DOMAIN UNKNOWN'];
    terminal(g, lt, errs.map((s, i) => ({ at: i * 0.3, s: '! ' + s, c: i % 4 === 1 ? C.amber : C.alarm })), { title: 'FAULT LOG', tint: C.alarm, bg: 0x0c0306 });
  }],
  [T.sysError + 4.6, (g, lt, t) => {
    shake(g, t, 1.5 * beat(t, 'kick', 0.12));
    hall(g, lt, st(t, { body: 2.6 + lt * 0.08, printing: true, crack: 0.55, alarm: 0.8, emergency: 1, armBroken: true, lamp: 0.2, sky: SKY_WAR, techs: [{ x: 128, mode: 'dead', dir: -1 }, { x: 110 - lt * 30, mode: 'run', dir: -1, ph: 1 }] }));
    log(g, lt, [[0.3, 'BIOMASS LOSS. CONTINUING REBUILD 0415.', C.amber]]);
  }],
  [T.sysError + 9.4, (g, lt, t) => {
    shake(g, t, 2 * beat(t, 'kick', 0.12));
    exterior(g, lt, t, { damage: 0.55, pwr: 0.5, mastsDead: 3, walkers: 0.05 + lt * 0.02, craft: lt / 6, sky: SKY_WAR });
    log(g, lt, [[0.3, 'RELAYS LOST: 3 OF 4', C.alarm]]);
  }],

  // ---- 2:44 "seahorse cache unreachable" ----
  [T.cacheLost, (g, lt, t) => terminal(g, lt, [{ at: 0, s: '> READ USER V-417 FROM CACHE' }, { at: 0.9, s: '! SYSTEM MALFUNCTION', c: C.alarm }, { at: 1.7, s: '! SEAHORSE CACHE: NO LINK', c: C.alarm }, { at: 2.8, s: '> RETRY ...' }, { at: 3.6, s: '! NO LINK', c: C.alarm }], { title: 'MEMORY', icon: station(t).mem, big: lt > 2.2 ? { s: 'UNREACHABLE' } : null, tint: C.amber })],
  [T.corrupted, (g, lt, t) => {
    tubeClose(g, lt, { body: 3 + ramp(lt, 0, 5) * 0.99, printing: true, missing: 0.35, crack: 0.5, alarm: 0.7, dark: 0.3 });
    g.text('TRANSFER', 208, 52, C.alarm); g.text('CORRUPTED', 208, 60, Math.floor(lt * 4) % 2 ? C.alarm : C.white);
    g.text('IDENTITY ' + pad(Math.round(34 - lt * 2), 3) + '%', 208, 72, C.amber);
  }],

  // ---- 2:54 the grind: rebuild, die, rebuild, faster, with less each time ----
  [T.grind, (g, lt, t) => {
    // loops shrink from 4.2 s to under a second; n counts them
    let a = 0, len = 4.2, n = 0;
    while (a + len < lt) { a += len; len = Math.max(0.7, len * 0.84); n++; }
    const u = lt - a, s = station(t), wear = clamp(n / 14);
    if (u < len * 0.45) battle(g, u + 0.4, t, { die: len * 0.45 - 0.35 + 0.4, kind: n % 2 ? 'shell' : 'shot', scroll0: 4000 + n * 700, wear, walk: 0.2 + n * 0.04, heat: 1 });
    else {
      const k = (u - len * 0.45) / (len * 0.55);
      shake(g, t, 1.5 * beat(t, 'kick', 0.12));
      hall(g, lt, { ...s, body: k * 4.2, printing: k < 0.95, missing: wear * 0.8, crack: 0.5 + wear * 0.3, alarm: 0.5, emergency: 1, armBroken: true, lamp: 0.22 - wear * 0.15, sky: SKY_WAR, techs: [{ x: 128, mode: 'dead', dir: -1 }] });
      const fl = Math.min(0.4, 0.3 / (len * 0.55));            // what he sees as he comes back: less of it each time
      if (k > 0.12 && k < 0.12 + fl) remember(g, t, ['family', 'home', 'kite'][n % 3], (k - 0.12) / fl, 0.2 + wear * 0.62);
    }
    g.ox = g.oy = 0;
    g.rect(W / 2 - 46, 4, 92, 13, 0x000000, 0.7);
    g.textC('REBUILD ' + pad(s.cycle), W / 2, 6, wear > 0.6 ? C.alarm : C.white, 2);
    if (u < 0.1) g.flash(C.white, 0.6 * (1 - u / 0.1));
  }],

  // ---- 3:17 "hold on... system powering down" ----
  [T.holdOn, (g, lt, t) => {
    hall(g, lt, st(t, { body: 1.5, printing: Math.floor(lt * 6) % 4 === 0, missing: 0.8, crack: 0.8, alarm: 0.3 * (1 - ramp(lt, 0, 2)), emergency: 1, armBroken: true, lamp: 0.08, sky: SKY_WAR, boardMsg: 'HOLD', boardCol: C.amber, techs: [{ x: 128, mode: 'dead', dir: -1 }] }));
    log(g, lt, [[0.2, 'RESERVES CRITICAL. HOLD.', C.amber]]);
  }],
  [T.holdOn + 2.5, (g, lt, t) => terminal(g, lt, [{ at: 0, s: '> INITIATE PRIMARY USER REBOOT' }, { at: 1.2, s: '  SAVING USER V-417 TO CACHE ... PARTIAL', c: C.amberD }, { at: 2.2, s: '  REBUILD 0431 ... SUSPENDED', c: C.amberD }, { at: 3.0, s: '  BUILD ARMS ... PARKED', c: C.amberD }, { at: 3.7, s: '  TUBE 01 ... HOLD', c: C.amberD }, { at: 4.6, s: '> PLEASE HOLD' }, { at: 5.4, s: '> SYSTEM POWERING DOWN' }], { title: 'POWER', tint: C.amber, bar: { label: 'RESERVE', v: station(t).pwr, c: C.alarm } })],
  [T.powerDown + 0.5, (g, lt, t) => {
    const k = ramp(lt, 0, 3.2);
    hall(g, lt, st(t, { pwr: 0.16 * (1 - k), body: 1.5, missing: 0.8, crack: 0.8, emergency: 1 - ramp(lt, 1.6, 2.2), armBroken: true, lamp: 0, tubeLit: 1 - ramp(lt, 0.6, 1.4), sky: SKY_WAR, fireSize: 1 - k * 0.6, boardMsg: lt < 2.6 ? 'PLEASE HOLD' : null, boardCol: C.amber, techs: [{ x: 128, mode: 'dead', dir: -1 }] }));
    g.fade(1 - ramp(lt, 2.2, 3.4));
  }],

  // ---- 3:31 "signal detected... reboot has been completed" ----
  [T.dark, (g, lt, t) => {
    g.clear(0x010204);
    const s = lt - (T.detected - T.dark);
    if (s > 0) { const k = (s * 1.4) % 1; g.rect(W / 2 - 1, H / 2 - 1, 3, 3, C.cyan); g.ring(W / 2, H / 2, 3 + k * 40, C.cyan, 0.8 * (1 - k)); g.glow(W / 2, H / 2, 20, C.cyan, 0.6); g.textC('SIGNAL DETECTED', W / 2, H / 2 + 52, C.cyanD); }
  }],
  [T.rebooted, (g, lt, t) => terminal(g, lt, [{ at: 0, s: '> REBOOT COMPLETE' }, { at: 0.8, s: '  EMERGENCY POWER 9%', c: C.amber }, { at: 1.6, s: '  STAFF ............. 0', c: C.amber }, { at: 2.2, s: '  BIOMASS ........... 9%', c: C.alarm }, { at: 3.1, s: '> ACCESSING CEREBRAL MAINFRAME' }, { at: 4.3, s: '  USER V-417 ........ FOUND' }, { at: 5.2, s: '  VESSEL ............ NONE', c: C.alarm }], { title: 'RECOVERY' })],
  [T.cacheBad, (g, lt, t) => terminal(g, lt, [{ at: 0, s: '! SYSTEM MALFUNCTION', c: C.alarm }, { at: 1.2, s: '! SEAHORSE CACHE CORRUPTED', c: C.alarm }, { at: 2.6, s: '> SALVAGE WHAT CAN BE READ' }, { at: 4.2, s: '  NAMES ............. 0' }, { at: 4.9, s: '  FACES ............. 0', c: C.alarm }, { at: 5.6, s: '  PLACES ............ 3' }], { title: 'RECOVERY', icon: station(t).mem, bar: { label: 'READING CACHE', v: lt / 6.8 } })],

  // ---- 3:46 "displaying salvaged imagery" ----
  [T.salvaged, (g, lt, t) => {
    const n = lt < 1.9 ? 1 : lt < 3.8 ? 2 : lt < 6 ? 3 : 4;
    [memSquad, memChild, memFamily, memHome][n - 1](g, lt + 3);
    salvage(g, lt, g.grab(), { n, lost: [0.38, 0.5, 0.45, 0.42][n - 1], tear: 0.5, caption: ['FOUR PERSONS. UNIFORM.', 'ONE CHILD. OPEN GROUND.', 'ONE ADULT. TWO CHILDREN.', 'HOUSE. HILL. THREE PERSONS.'][n - 1] });
  }],

  // ---- 3:55 "attempting second cycle": one more rebuild on what is left ----
  [T.second, (g, lt, t) => {
    hall(g, lt, st(t, { body: 0.2 + lt * 0.12, printing: true, crack: 0.8, emergency: 1, armBroken: true, lamp: 0, tubeLit: 0.7, fluid: 0.7, sky: SKY_WAR, fireSize: 0.6, techs: [{ x: 128, mode: 'dead', dir: -1 }] }));
    log(g, lt, [[0.3, 'ATTEMPTING SECOND CYCLE', C.amber], [3.6, 'REBUILD 0432. NO STAFF.', C.amber]]);
  }],
  [T.senses, (g, lt, t) => {
    const stall = Math.floor(lt * 7) % 5 === 0;
    tubeClose(g, lt, { body: 1.1 + lt * 0.035, printing: !stall, lit: 0.6, crack: 0.8, dark: 0.45, fluid: 0.7 });
    g.text('REBUILD 0432', 208, 52, C.amber); g.text('BIOMASS ' + pad(Math.max(0, Math.round(station(t).bio * 100)), 2) + '%', 208, 60, C.alarm);
    g.text('SENSES: PENDING', 208, 72, C.amberD);
  }],
  [T.reorient, (g, lt, t) => {
    shake(g, t, 1.5 * beat(t, 'kick', 0.12));
    exterior(g, lt, t, { damage: 0.72, pwr: 0.06, mastsDead: 4, walkers: 0.3 + lt * 0.05, craft: 0.2 + lt / 5 });
    log(g, lt, [[0.3, 'PERIMETER: NO RESPONSE', C.alarm]]);
  }],
  [T.passage2, (g, lt, t) => {
    const k = ramp(lt, 0.4, 9.4);
    tubeClose(g, lt, { body: 1.25 + Math.min(lt, 4) * 0.045, printing: lt < 4.4 && Math.floor(lt * 7) % 4 !== 0, stall: lt >= 4.4 ? null : undefined, lit: 0.5 - ramp(lt, 5, 9) * 0.2, crack: 0.8, dark: 0.5, fluid: 0.7 });
    g.text('CEREBRAL TRANSFER', 208, 44, C.cyan); g.rect(208, 52, 90, 4, C.cyanDD); g.rect(208, 52, 90 * k, 4, C.cyan); g.text(pad(Math.round(k * 100), 3) + '%', 208, 59, C.cyan);
    g.text('VESSEL', 208, 74, C.alarm); g.rect(208, 82, 90, 4, C.redDD); g.rect(208, 82, 90 * 0.31, 4, C.alarm); g.text('031%', 208, 89, C.alarm);
    if (lt > 4.4) g.text('BIOMASS 00%', 208, 102, Math.floor(lt * 3) % 2 ? C.alarm : C.white);
  }],
  [T.secured2, (g, lt, t) => {
    hall(g, lt, st(t, { body: 1.43, printing: false, crack: 0.8, emergency: 1 - ramp(lt, 4, 7), armBroken: true, lamp: 0, tubeLit: 0.5 - ramp(lt, 2, 7) * 0.4, fluid: 0.5, sky: SKY_WAR, fireSize: 0.5, boardMsg: lt < 6 ? 'TRANSFER COMPLETE' : null, boardCol: C.cyanD, techs: [{ x: 128, mode: 'dead', dir: -1 }] }));
    log(g, lt, [[0.3, 'ALL CONNECTIONS SECURE'], [2.6, 'USER V-417: ACTIVE'], [4.4, 'VESSEL: INCOMPLETE', C.alarm]]);
    g.fade(1 - ramp(lt, 5.6, 8.2));
  }],

  // ---- 4:31 verse 2, first person: waking again, and nothing is right ----
  [T.verse2, (g, lt, t) => {
    pov(g, lt, {
      eye: keys(lt, [[0, 0], [1.5, 0.2], [2.4, 0.08], [4.2, 0.5], [7.5, 1]]),
      blur: Math.round(keys(lt, [[0, 6], [9, 3], [16, 1], [36, 1]])),
      fluid: 0.1, pwr: 0.05, wrecked: 1, sky: SKY_WAR, fireSize: 0.7, red: 0.7, crack: 0.75, breath: 0,
      faces: keys(lt, [[0, 0], [11, 0], [14, 0.6], [26, 0.7], [28, 1.2], [36, 1.2]]),
      hands: ramp(lt, 28.5, 31.5), ghost: keys(lt, [[28, 0.3], [32, 0.45], [36, 0.95]]),
      readout: 'CYCLE 0432  VESSEL ---',
    });
  }],

  // ---- 5:07 the song drops out: what is actually in the tube ----
  [T.drop, (g, lt, t) => {
    tubeClose(g, lt, { body: 1.43, lit: 0.3, crack: 0.8, dark: 0.6, fluid: 0.5 });
    camFeed(g, lt, 3, 'TUBE 01');
    g.text('USER V-417: ACTIVE', 196, 60, C.white); g.text('VESSEL: NONE', 196, 70, Math.floor(lt * 3) % 2 ? C.alarm : C.white);
  }],

  // ---- 5:11 "terror stricken": he is the cameras now ----
  [T.terror, (g, lt, t) => {
    const s = station(t), feeds = [];
    hall(g, lt, { ...s, body: 1.43, crack: 0.8, emergency: 1, armBroken: true, lamp: 0, tubeLit: 0.2, fluid: 0.5, sky: SKY_WAR, fireSize: 0.5, techs: [{ x: 128, mode: 'dead', dir: -1 }] }); feeds.push(g.grab());
    exterior(g, lt, t, { damage: 0.75, pwr: 0.05, mastsDead: 4, walkers: 0.75 + lt * 0.02 }); feeds.push(g.grab());
    tubeClose(g, lt, { body: 1.43, lit: 0.3, crack: 0.8, dark: 0.6, fluid: 0.5 }); feeds.push(g.grab());
    pov(g, lt, { blur: 2, fluid: 0.1, pwr: 0.05, wrecked: 1, sky: SKY_WAR, fireSize: 0.7, red: 0.7, crack: 0.75, breath: 0 }); feeds.push(g.grab());
    const active = Math.floor(hash(Math.floor(lt * 2.6), 7) * 4), full = lt > 4.2 && hash(Math.floor(lt * 2.6), 8) < 0.5;
    g.ox = g.oy = 0; g.clear(0x020406);
    const names = ['HALL', 'RIDGE', 'TUBE 01', 'TUBE 01 INT'];
    if (full) { g.stamp(feeds[active], 0, 0, 1); camFeed(g, lt, active + 1, names[active]); }
    else feeds.forEach((f, i) => {
      const x = (i % 2) * 160, y = Math.floor(i / 2) * 90;
      g.stamp(f, x + 2, y + 2, 0.4875);
      g.text('CAM ' + pad(i + 1, 2) + ' ' + names[i], x + 5, y + 5, C.white);
      g.box(x + 1, y + 1, 158, 88, i === active ? C.cyan : 0x1a2a33); if (i === active) g.box(x + 2, y + 2, 156, 86, C.cyan);
    });
    if (!full) { g.grade(0.8, 1, 0.92); g.scanlines(0.2); }
  }],

  // ---- 5:20 "cast away... this is not where I was meant to be" ----
  [T.castAway, (g, lt, t) => {
    const s = station(t);
    if (lt < 3.4) {
      hall(g, lt, { ...s, body: 1.43, crack: 0.8, emergency: 0.6, armBroken: true, lamp: 0, tubeLit: 0.2, fluid: 0.5, sky: SKY_WAR, fireSize: 0.5, printing: Math.floor(lt * 4) % 3 === 0, techs: [{ x: 128, mode: 'dead', dir: -1 }] });
      camFeed(g, lt, 1, 'HALL');
    } else {
      shake(g, t, 1.5 * beat(t, 'kick', 0.12));
      exterior(g, lt, t, { damage: 0.78, pwr: 0.05, mastsDead: 4, walkers: 0.8 + (lt - 3.4) * 0.03 });
      g.ox = g.oy = 0; camFeed(g, lt, 2, 'RIDGE');
    }
  }],
  [T.misplaced, (g, lt, t) => terminal(g, lt, [{ at: 0, s: '> LOCATE USER V-417' }, { at: 1.3, s: '  VESSEL ............ NONE', c: C.alarm }, { at: 2.4, s: '  PROCESS ........... RUNNING' }, { at: 3.5, s: '  HOST .............. RC-7 / CORE', c: C.amber }, { at: 4.8, s: '> USER IS NOT WHERE USER WAS MEANT TO BE', c: C.amber }, { at: 6.6, s: '> STATUS: MISPLACED', c: C.alarm }, { at: 8.2, s: '> BUILD VESSEL ... NO BIOMASS', c: C.alarm }, { at: 9.4, s: '> RETRY' }], { title: 'USER', big: lt > 6.9 && lt < 9.2 ? { s: 'MISPLACED' } : null })],

  // ---- 5:39 "post-somatic, cloud existence" ----
  [T.postSomatic, (g, lt, t) => cloud(g, lt, { big: true, solid: keys(lt, [[0, 0], [1.5, 0.15], [11, 0.5]]), cold: 1, fx: 160, pose: { lift: -5, thF: 1.3, shF: -0.1, thB: 0.2, shB: -1.5, lean: 0.5, head: 0.4, uaF: 0.4, laF: 0.9, uaB: 0.3, laB: 0.8 } })],

  // ---- 5:50 the war arrives, passes over, and ends ----
  [T.overrun, (g, lt, t) => {
    shake(g, t, 2.5 * beat(t, 'kick', 0.12) * (1 - ramp(lt, 5, 8)));
    const k = ramp(lt, 5.5, 12);
    exterior(g, lt, t, { damage: keys(lt, [[0, 0.78], [6, 0.95]]), pwr: 0.04, mastsDead: 4, walkers: 0.86 + lt * 0.03, walkersDead: lt > 6.2, heat: 1 - k, mood: lt < 6.2 ? 'war' : lt < 9.5 ? 'ash' : 'snow', cover: ramp(lt, 9.5, 12.5) * 0.6, fireSize: 1 - ramp(lt, 7, 12), strike: lt > 2.6 && lt < 6.2 ? { k: (lt - 2.6) / 3.6, x: 180 } : null });
    if (lt > 6.2 && lt < 6.5) g.flash(C.white, 1 - (lt - 6.2) / 0.3);
  }],
  [T.overrun + 12.5, (g, lt, t) => {
    hall(g, lt, st(t, { damage: 0.95, pwr: 0.03, body: 1.43, printing: Math.floor(lt * 2.5) % 3 === 0, crack: 0.9, armBroken: true, lamp: 0, tubeLit: 0.18, fluid: 0.3, sky: SKY_SNOW, fireSize: 0.15, snowfall: ramp(lt, 0, 4), boardMsg: 'NO BIOMASS', techs: [{ x: 128, mode: 'dead', dir: -1 }] }));
    log(g, lt, [[0.4, 'REBUILD 0432: RETRY 0214', C.amber], [3.6, 'REBUILD 0432: RETRY 0215', C.amber], [6.4, 'REBUILD 0432: RETRY 0216', C.amber]]);
  }],

  // ---- 6:10 "this place, cold and bleak" ----
  [T.cold, (g, lt, t) => exterior(g, lt, t, { damage: 1, pwr: 0.012, heat: 0, mood: 'snow', cover: 0.6 + ramp(lt, 0, 9) * 0.4, fireSize: 0, mastsDead: 4, walkers: 1, walkersDead: true })],
  [T.cold + 9.6, (g, lt, t) => cloud(g, lt, { big: true, solid: 0.5, cold: 1, fx: 160, rain: 0.5, pose: { lift: -5, thF: 1.3, shF: -0.1, thB: 0.2, shB: -1.5, lean: 0.5, head: 0.4 + Math.sin(lt * 0.7) * 0.2, uaF: 0.4, laF: 0.9, uaB: 0.3, laB: 0.8 } })],
  [T.faculties - 6, (g, lt, t) => {
    hall(g, lt, st(t, { damage: 1, pwr: 0.02, body: 1.43, printing: Math.floor(lt * 2.5) % 3 === 0, crack: 0.9, armBroken: true, lamp: 0, tubeLit: 0.14, fluid: 0.2, sky: SKY_SNOW, fireSize: 0, snowfall: 1, boardMsg: 'NO BIOMASS', techs: [{ x: 128, mode: 'dead', dir: -1 }] }));
    log(g, lt, [[0.4, 'REBUILD 0432: RETRY 0971', C.amber], [3.2, 'REBUILD 0432: RETRY 0972', C.amber]]);
  }],
  [T.faculties, (g, lt, t) => {
    const up = smooth(lt, 0.5, 5.5), look = smooth(lt, 6.4, 8.2);
    cloud(g, lt, { big: true, solid: lerp(0.5, 0.92, ramp(lt, 0, 7)), cold: 1 - ramp(lt, 4, 11) * 0.5, fx: 160, rain: 0.5,
      pose: { lift: -5 * (1 - up), thF: 1.3 * (1 - up), shF: -0.1 * (1 - up), thB: 0.2 * (1 - up), shB: -1.5 * (1 - up), lean: 0.5 * (1 - up), head: 0.4 * (1 - up) + look * 0.5, uaF: lerp(0.4, 0.15, up) + look * 1.0, laF: lerp(0.9, 0.25, up) + look * 1.7, uaB: lerp(0.3, -0.15, up) + look * 0.9, laB: lerp(0.8, 0.05, up) + look * 1.7 } });
  }],

  // ---- 6:48 "sounds and sights I know": the memory builds a world around him ----
  [T.sights, (g, lt, t) => {
    // The three are at the door for the whole scene; his wife starts to wave as he walks up.
    memHome(g, lt + 20, { wait: lerp(0.5, 1, ramp(lt, 30, 33)) });
    const img = g.grab(), r = keys(lt, [[0, 0], [1, 0.04], [19, 0.36], [27, 1.15]]);
    const fx = keys(lt, [[0, 160], [4, 160], [19, 150], [27, 150], [39.5, 180]]);
    const hillY = (x) => 132 - Math.sin(clamp((x - 60) / 300) * Math.PI) * 26 + 4;
    const fy = lerp(156, hillY(fx), ramp(lt, 24, 29));
    const walking = (lt > 4 && lt < 19) || (lt > 27 && lt < 39.5);
    cloud(g, lt, { solid: 0.92, cold: 0.5 * (1 - ramp(lt, 0, 19)), rain: 0.5 * (1 - ramp(lt, 19, 27)), fx, fy, world: { img, r },
      pose: walking ? { dir: lt > 27 ? 1 : -1, ...walkPose(step(lt, 8) * 0.9) } : { dir: 1, uaF: 0.15, laF: 0.25, uaB: -0.15, laB: 0.05, head: lt < 4 ? 0 : -0.15 } });
  }],

  // ---- 7:27 outro: the picture on the wall of a dead room ----
  [T.outro, (g, lt, t) => {
    memHome(g, lt + 59.5, { wait: 1 }); const img = g.grab();
    cloud(g, lt, { solid: 0.92, cold: 0, rain: 0, fx: 180, fy: 132 - Math.sin(clamp(120 / 300) * Math.PI) * 26 + 4, world: { img, r: 1.2 }, pose: { dir: 1, uaF: 0.15, laF: 0.25, uaB: -0.15, laB: 0.05 } });
    const home = g.grab();
    const retry = Math.floor(lt * 2.5) % 3 === 0;
    hall(g, lt, st(t, { damage: 1, pwr: 0.02, body: 1.43, printing: retry, crack: 0.9, armBroken: true, lamp: 0, tubeLit: 0.12, fluid: 0.15, sky: SKY_SNOW, fireSize: 0, snowfall: 1, boardMsg: ' ', boardCol: 0, techs: [{ x: 128, mode: 'dead', dir: -1 }], lights: [{ x: 56, y: 40, r: 110, c: 0xffc080, i: 0.8 }] }));
    // the status board is the only thing still lit, and it shows where he is
    g.clip(14, 22, 84, 38); g.stamp(home, 14, 16, 0.2625); g.unclip();
    g.glow(56, 41, 60, C.warm, 0.3);
    if (lt < 0.25) { g.stamp(home, 0, 0, 1); g.flash(C.white, 0.5); }
    log(g, lt, [[1.2, 'REBUILD 0432: RETRY ' + pad(4096 + Math.floor(lt / 2.4)), C.amber], [7.5, 'USER V-417: ACTIVE'], [13, 'NO BIOMASS', C.alarm]]);
  }],
  [T.outro + 19, (g, lt, t) => {
    exterior(g, lt, t, { damage: 1, pwr: 0.012, heat: 0, mood: 'snow', cover: 1, fireSize: 0, mastsDead: 4, walkers: 1, walkersDead: true });
    log(g, lt, [[2, 'USER V-417: ACTIVE'], [6.5, 'AWAITING VESSEL', C.amber]]);
    g.fade(1 - ramp(t, T.end - 0.5, T.end + 2.4));
    // The read-outs are drawn after the fade, so they outlast the picture: the power cell flickers out on black,
    // and then the display has nothing left to run on and goes dark too.
    if (t < DISPLAY_OUT) {
      if (t > T.end + 1.4) { g.ox = g.oy = 0; g.text('AWAITING VESSEL', 5, H - 8, C.amber); if (Math.floor(lt * 3) % 2 === 0) g.rect(5 + 15 * 4, H - 8, 3, 5, C.amber); }
      powerGauge(g, lastCellLit(t));
    }
  }],
];

// ---------- damage to the picture itself ----------

/** How broken the image is at song time t: the center's faults show up in what we are shown. */
function glitchAt(t) {
  return Math.max(
    pulse(t, T.fissure, T.fissure + 0.1, T.fissure + 1, T.fissure + 2.2) * 0.9,
    pulse(t, T.sysError, T.sysError + 0.2, T.sysError + 4, T.sysError + 4.6) * 0.35,
    pulse(t, T.cacheLost + 2, T.cacheLost + 2.3, T.corrupted - 0.3, T.corrupted) * 0.3,
    pulse(t, T.corrupted, T.corrupted + 0.3, T.grind - 0.2, T.grind) * (0.25 + 0.3 * beat(t, 'snare', 0.1)),
    pulse(t, T.holdOn, T.holdOn + 0.2, T.holdOn + 2.2, T.holdOn + 2.5) * 0.4,
    pulse(t, T.cacheBad, T.cacheBad + 0.3, T.salvaged + 8, T.second) * 0.14,
    pulse(t, T.verse2 + 26, T.verse2 + 34, T.drop, T.drop + 0.2) * 0.55,
    pulse(t, T.terror, T.terror + 0.1, T.castAway + 7, T.misplaced) * (0.12 + 0.5 * beat(t, 'snare', 0.12)),
    pulse(t, T.misplaced + 6.6, T.misplaced + 10.5, T.postSomatic, T.postSomatic + 0.8) * 0.9,
  );
}

/** Draw the frame for song time t (seconds) into the canvas. */
export function frame(g, t) {
  g.ox = g.oy = 0; g.z = 1; g.add = false; g.unclip(); g.clear(0);
  let i = SHOTS.length - 1;
  while (i > 0 && SHOTS[i][0] > t) i--;
  SHOTS[i][1](g, t - SHOTS[i][0], t);
  g.ox = g.oy = 0; g.z = 1; g.add = false; g.unclip();
  for (const [s, d, kind, lost] of FLASHES) if (t >= s && t < s + d) remember(g, t, kind, (t - s) / d, lost);
  const gl = glitchAt(t);
  if (gl > 0.01) g.glitch(gl, Math.floor(t * 12));
  g.quantize(12);
}

/** Shot start times, for the page's chapter marks. */
export const CUTS = SHOTS.map((s) => s[0]);
