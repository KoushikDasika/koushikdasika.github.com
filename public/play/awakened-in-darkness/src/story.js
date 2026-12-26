// The story clock: where the song is, and what state the rebuild center is in at that moment.
// Every scene reads the center's reserves from here, so the board on the wall, the tanks and the
// lights always agree, and the decline over the song is set in one place.

import { KICK, SNARE, LEVEL, FPS } from '../data/bands.js';
import { clamp } from './engine.js';

export { FPS };
export const DURATION = 488.3;

// Section starts in seconds, from the loudness curve (tools/energy.py) and a speech recogniser run
// over the vocals (tools/asr.py). The recogniser is rough on screamed lines: trust these to ~1 s.
export const T = {
  intro: 0, band: 19.6, hitDip: 38.0, hit: 39.0,
  verse1: 42.0, faces1: 67.3, rebirth1: 77.7, expires: 88.2, expires2: 95.2, passage: 100.2, secured: 110.8,
  signal: 120.6, lost: 132.8, plummet: 138.8, fissure: 142.9, sysError: 148.5, cacheLost: 163.9, corrupted: 168.8,
  grind: 174.0, holdOn: 197.0, powerDown: 206.0, dark: 210.0,
  detected: 211.3, rebooted: 213.7, mainframe: 216.8, cacheBad: 219.8, salvaged: 226.6,
  rebirth2: 231.0, second: 234.8, senses: 242.3, reorient: 249.1, passage2: 253.2, digital2: 258.6, secured2: 263.2,
  verse2: 271.6, faces2: 298.6, drop: 307.6, terror: 311.0, castAway: 320.3, misplaced: 328.0, postSomatic: 339.1, cloud: 343.1,
  overrun: 350.0, cold: 370.8, faculties: 397.0, disbelief: 403.2,
  sights: 408.0, sights2: 427.2, newPlain: 435.2, shadow: 441.8, awaiting: 444.6, outro: 447.5, end: 484.5,
};

/** Named places in the film, for the player's chapter buttons and the README. */
export const CHAPTERS = [
  [0, 'The center at night'], [T.band, 'The front'], [T.verse1, 'Waking'], [T.rebirth1, 'Sent back'],
  [T.expires, 'Dying, again'], [T.passage, 'The transfer'], [T.plummet, 'The bomb'], [T.grind, 'The grind'],
  [T.holdOn, 'Power down'], [T.dark, 'Reboot'], [T.salvaged, 'Salvage'], [T.second, 'Second cycle'],
  [T.verse2, 'Waking again'], [T.terror, 'No body'], [T.postSomatic, 'Cloud'], [T.overrun, 'Overrun'],
  [T.cold, 'Cold'], [T.sights, 'Home'], [T.outro, 'Awaiting'],
];

const at = (s, t) => { const i = Math.floor(t * FPS); return i < 0 || i >= s.length ? 0 : (s.charCodeAt(i) - 48) / 9; };

/** A drum-hit envelope: jumps on a hit and decays over `hold` seconds. src is 'kick' or 'snare'. */
export function beat(t, src = 'kick', hold = 0.18) {
  const s = src === 'kick' ? KICK : SNARE;
  let v = 0;
  const n = Math.ceil(hold * FPS);
  for (let k = 0; k <= n; k++) v = Math.max(v, at(s, t - k / FPS) * (1 - k / (n + 1)));
  return v;
}
/** The time of the strongest drum hit within `win` seconds of t, or t itself if there is none. */
export function nearestHit(t, win = 0.25) {
  let best = t, bv = 0.34;
  for (let f = Math.ceil((t - win) * FPS); f <= (t + win) * FPS; f++) {
    const v = Math.max(at(KICK, (f + 0.5) / FPS), at(SNARE, (f + 0.5) / FPS));
    if (v > bv) { bv = v; best = f / FPS; }
  }
  return best;
}

/** True on the frame a strong hit lands. */
export const struck = (t, src = 'kick', th = 0.45) => at(src === 'kick' ? KICK : SNARE, t) >= th;
/** Loudness 0..1. */
export const level = (t) => at(LEVEL, t);

/** Piecewise-linear value through [[time, value], ...]. */
export function keys(t, pts) {
  if (t <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (t < pts[i][0]) { const [a, va] = pts[i - 1], [b, vb] = pts[i]; return va + (vb - va) * (t - a) / (b - a); }
  return pts[pts.length - 1][1];
}

/**
 * The rebuild center at song time t.
 *   cycle   how many times this soldier has been rebuilt
 *   pwr     power reserve 0..1          bio  biomass stock 0..1
 *   mem     memory cache integrity 0..1 damage  structural damage 0..1
 */
export function station(t) {
  return {
    cycle: Math.floor(keys(t, [[0, 411], [42, 412], [T.expires + 3, 412], [T.expires + 3.1, 413], [T.expires2 + 3, 413], [T.expires2 + 3.1, 414], [T.fissure, 414.2], [T.grind, 415], [T.holdOn, 431.9], [T.second, 431.9], [T.second + 0.1, 432], [999, 432]])),
    pwr: keys(t, [[0, 0.82], [T.plummet, 0.78], [T.fissure, 0.52], [T.grind, 0.46], [T.holdOn, 0.16], [T.dark, 0], [T.detected, 0], [T.rebooted, 0.09], [T.verse2, 0.05], [T.overrun, 0.03], [T.end, 0.01]]),
    bio: keys(t, [[0, 0.74], [T.rebirth1, 0.7], [T.passage, 0.6], [T.fissure, 0.57], [T.fissure + 6, 0.48], [T.grind, 0.42], [T.holdOn, 0.1], [T.second, 0.09], [T.verse2 - 4, 0.0], [999, 0]]),
    mem: keys(t, [[0, 0.99], [T.signal, 0.98], [T.plummet, 0.9], [T.fissure, 0.6], [T.cacheLost, 0.34], [T.grind, 0.3], [T.holdOn, 0.2], [T.cacheBad, 0.12], [T.verse2, 0.07], [999, 0.07]]),
    damage: keys(t, [[0, 0.06], [T.plummet, 0.08], [T.fissure, 0.5], [T.grind, 0.55], [T.holdOn, 0.68], [T.verse2, 0.72], [T.overrun, 0.75], [T.cold, 0.95], [999, 1]]),
  };
}

export const pad = (n, w = 4) => String(n).padStart(w, '0');
export { clamp };
