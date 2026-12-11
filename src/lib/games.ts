export interface Game {
  slug: string;
  name: string;
  tagline: string;
  description: string;
  /** What a round asks of the player, in one sentence. */
  goal: string;
  /** Controls on a phone or tablet. */
  touch: string[];
  /** Controls with a keyboard and mouse. */
  keyboard: string[];
  image: string;
  imageAlt: string;
  /** Portrait games play in a phone-shaped frame on wide screens. */
  orientation: 'landscape' | 'portrait';
  /** Background behind the cover image and the player frame. */
  background: string;
  stack: string[];
}

export const games: Game[] = [
  {
    slug: 'hooray-racing',
    name: 'Hooray Racing',
    tagline: 'Four tracks. One team.',
    description:
      'A low-poly 3D kart racer: pick one of six racers, choose a circuit and race five AI karts over three laps, about a minute and a half per race, with office-themed items and obstacles along the way. The fourth circuit, Mount Compile, is a volcanic switchback climb: obsidian rocks stop you, lava pools spin you out, and ash vents slow you down.',
    goal: 'Race three laps against five AI karts. Drive through the numbered gates 1, 2, 3 in order, then cross the start line to finish a lap. Hitting the edge of the road slows you a little. On Cloud Region us-east the road floats above the clouds: drive off and you are put back at your last gate, held for 3 seconds.',
    touch: [
      'Tap a racer, then a track',
      'Hold LEFT or RIGHT with your left thumb to steer',
      'Hold GAS with your right thumb; BRAKE slows you, then reverses',
      'Tap ITEM, above the pedals, to use the power-up you picked up',
      'Turn the phone sideways for a wider view: the buttons move into one row along the bottom',
    ],
    keyboard: [
      'W or Up to accelerate',
      'S or Down to brake, and to reverse when stopped',
      'A / D or Left / Right to steer',
      'Space to use your item',
      'R after the finish to race again',
    ],
    image: '/assets/images/games/hooray-racing.png',
    imageAlt: 'A teal kart racing around a curve, with lap time and standings beside it',
    orientation: 'landscape',
    background: '#111a2e',
    stack: ['Godot 4.7', 'GDScript', 'WebAssembly'],
  },
  {
    slug: 'sunbreak',
    name: 'Hooray! Sunbreak',
    tagline: 'Little sun. Big possibilities.',
    description:
      'A one-thumb roguelite: you are a smiling sun in the middle of a garden, with automatic weapons holding back waves of colorful clouds. Fifteen stages across three worlds.',
    goal: 'You are the sun. Your weapons fire on their own; keep the clouds away for twelve waves to clear a stage.',
    touch: [
      'Weapons aim themselves; drag on the garden to aim by hand',
      'Tap Sunburst to push nearby clouds back',
      'Tap 1× to speed up to 2× or 3×',
      'Pick one of three gifts between waves',
    ],
    keyboard: [
      'Weapons aim themselves; drag with the mouse to aim by hand',
      'Click Sunburst to push nearby clouds back',
      'Click 1× to speed up to 2× or 3×',
      'Click one of three gifts between waves',
      'Escape to pause',
    ],
    image: '/assets/images/games/sunbreak.png',
    imageAlt: 'Two Sunbreak screens: the title screen and the first wave, a smiling sun ringed by its garden',
    orientation: 'portrait',
    background: '#faf6ec',
    stack: ['Godot 4.7', 'GDScript', 'WebAssembly'],
  },
  {
    slug: 'catch-the-coin',
    name: 'Catch the Coin',
    tagline: 'A tiny game built by a local model.',
    description:
      'The smallest possible game: step right and catch the coin. HoorayHarness built it end to end with Qwen running on my own machine, as a proof that the Godot persona works without a frontier model.',
    goal: 'Step right until you reach the gold coin. Each catch scores a point and sends the coin three steps further on.',
    touch: ['Tap anywhere to take one step'],
    keyboard: ['Space or Enter to take one step', 'Or click anywhere'],
    image: '/assets/images/games/catch-the-coin.png',
    imageAlt: 'A blue square and a gold coin on a gray lane, with the score in the corner',
    orientation: 'landscape',
    background: '#4d4d4d',
    stack: ['Godot 4.7', 'GDScript', 'WebAssembly'],
  },
  {
    slug: 'overdrive',
    name: 'Hooray Overdrive',
    tagline: 'One highway. Four guns. Build your ride.',
    description:
      'A low-poly 3D motorbike rail shooter: choose one of five bikers with different stats and any of four weapons, then shoot and dodge down Cinder Pass through bursts of overdrive to the Warden boss. Pick random upgrades during each run and spend earned credits on permanent garage ranks. One level, keyboard-first, and silent for this MVP.',
    goal: 'Survive a three-minute canyon highway, dodge orange barriers, collect repair and shield pickups, and destroy the Warden. Your bike travels forward automatically; you steer and shoot.',
    touch: ['Keyboard required for this MVP. There are no touch riding controls yet.'],
    keyboard: [
      'Q / E or the garage dropdown to choose a biker; all five are free',
      '1–4 or the weapon dropdown to choose your starting gun; all four are free',
      'Enter to launch, or return to the garage after results',
      'A / D or Left / Right to steer; forward travel is automatic',
      'Hold Space to fire; 1–4 switches weapons during the ride',
      'Shift to dodge in your steering direction (last direction when neutral)',
      'Escape to pause or resume; leaving the tab or window pauses the run',
      '1–3 or click to choose salvage upgrades between waves',
    ],
    image: '/assets/images/games/overdrive.png',
    imageAlt: 'The Hooray Overdrive garage, with biker and starting weapon selectors over the low-poly canyon highway',
    orientation: 'landscape',
    background: '#172c46',
    stack: ['Godot 4.7', 'GDScript', 'WebAssembly'],
  },
];

/** Where a game's web build is served from (public/play/<dir>/). */
export const playUrl = (game: Game) => `/play/${game.slug}/`;
