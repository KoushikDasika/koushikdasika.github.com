export interface Game {
  slug: string;
  name: string;
  tagline: string;
  description: string;
  /** What a round asks of the player, in one sentence. A game that teaches itself leaves
   * out `goal`, `touch` and `keyboard`, and its page then shows no instructions at all. */
  goal?: string;
  /** Controls on a phone or tablet. */
  touch?: string[];
  /** Controls with a keyboard and mouse. */
  keyboard?: string[];
  /** Optional diagram of the phone controls; games with one show it, and
   * `keys` on a computer, in place of the control lists. */
  controlsDiagram?: { src: string; alt: string };
  /** Keycaps shown on a computer next to a controls diagram. */
  keys?: { keys: string[]; label: string }[];
  image: string;
  imageAlt: string;
  /** Portrait games play in a phone-shaped frame on wide screens. */
  orientation: 'landscape' | 'portrait';
  /** Background behind the cover image and the player frame. */
  background: string;
  stack: string[];
  /** The post about this game; games without one link to the general
   * HoorayHarness article. `null` is for a game HoorayHarness did not build and that
   * has no post of its own: its page then shows no such link. */
  post?: { href: string; label: string } | null;
  /** Folder under public/ holding the game's own icon set: icon-512.png, icon-192.png,
   * icon-maskable-512.png, apple-touch-icon.png and favicon-32.png (the browser tab). A game with one shows it beside its
   * name, and a phone uses it once the game is added to the home screen. */
  icon?: string;
  iconAlt?: string;
  /** True when the game itself keeps its controls clear of a phone's camera cutout and
   * home bar. Its page may then draw it right to the edges of the screen. */
  edgeToEdge?: boolean;
}

/** What a phone needs to install a game's page: its name, icons and how it opens.
 * Only games with an icon set have one. */
export function gameManifest(game: Game) {
  const icon = (file: string, sizes: string, purpose: 'any' | 'maskable') => ({
    src: `${game.icon}/${file}`,
    sizes,
    type: 'image/png',
    purpose,
  });
  return {
    id: `/games/${game.slug}/`,
    name: game.name,
    short_name: game.name.replace(/^Hooray /, ''),
    description: game.tagline,
    start_url: `/games/${game.slug}/`,
    scope: '/',
    // Android opens it with no bars at all; an iPhone has no such mode and opens it
    // as a home screen app, which hides the browser's bars just the same.
    display: 'fullscreen',
    orientation: game.orientation,
    background_color: game.background,
    theme_color: game.background,
    icons: [
      icon('icon-192.png', '192x192', 'any'),
      icon('icon-512.png', '512x512', 'any'),
      icon('icon-maskable-512.png', '512x512', 'maskable'),
    ],
  };
}

export const games: Game[] = [
  {
    slug: 'hooray-racing',
    name: 'Hooray Racing',
    tagline: 'Nine tracks. One team.',
    description:
      'Six racers. Nine circuits. Two laps. No mercy. Drift Mount Compile, hang-glide off Elevator Pitch, launch over Inbox Zero Falls, jump the Budget Cuts of Quarterly Peaks, outrun the slime of Data Lake Archipelago and dodge the meteors on Moonshot Base. Grab the gold boxes, leave the pack in your dust and bring it home first.',
    goal: 'Two laps. Five rival karts. Drift the corners, glide the gaps, cross the line first.',
    touch: [
      'Tap a racer, then a track',
      'Hold LEFT or RIGHT with your left thumb to steer',
      'Hold GAS with your right thumb; BRAKE slows you, then reverses',
      'At speed, let go of GAS and hold BRAKE while steering to drift; let go of BRAKE for a Ship It boost',
      'Tap ITEM, above the pedals, to use the power-up you picked up',
      'Turn the phone sideways for a wider view: the buttons move into one row along the bottom',
    ],
    keyboard: [
      'W or Up to accelerate',
      'S or Down to brake, and to reverse when stopped',
      'A / D or Left / Right to steer',
      'At speed, hold S while steering to drift; let go of S for a Ship It boost',
      'Space to use your item',
      'R after the finish to race again',
    ],
    keys: [
      { keys: ['W'], label: 'gas' },
      { keys: ['S'], label: 'brake' },
      { keys: ['A', 'D'], label: 'steer' },
      { keys: ['S', 'A/D'], label: 'drift' },
      { keys: ['Space'], label: 'item' },
    ],
    controlsDiagram: {
      src: '/assets/images/games/hooray-racing-controls.svg',
      alt: 'Phone controls, held sideways: one row along the bottom with LEFT and RIGHT to steer, ITEM to use a power-up, BRAKE to slow and reverse, and GAS to go; at speed, let go of GAS and hold BRAKE while steering to drift',
    },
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
    tagline: 'Pay no toll. Take back the city.',
    description:
      'The Tollmaster wired Arclight City\'s roads into his Gridlock gang. Five bikers. Four weapons. Eight roads and a boss at the end of every one: break it, take its gun. Bring a partner, smash wheeled road drones, aircraft and Raiders, paint the pack for a lock-on salvo, pick your fight where the road forks. The Grand Toll holds the best gun. Silent for now.',
    goal: 'Eight roads. Eight bosses. One tower. Your bike never brakes.',
    touch: [
      'The garage is a wizard, one step per screen: tap a choice, then NEXT; BACK steps back, and nothing scrolls',
      'Tap STORY MODE or ARCADE MODE on the first garage step; Arcade\'s launch button reads START ARCADE',
      'Tap a biker, a starting gun and a partner, one step each; all five bikers and four guns are free, or ride Solo',
      'On the GARAGE step, tap a price to buy an upgrade rank; on READY, tap CHANGE beside any choice or LAUNCH RUN. Next time the garage opens on READY, so one tap rides',
      'After a reload, or when you come back later, tap RESUME RUN on the first garage step to pick up the saved Story ride, then RESUME to go on; while a run is saved, the launch button reads NEW RUN and discards it',
      'Once you beat Round 8, the ROUND step becomes STAGE SELECT: tap any round you have unlocked',
      'Hold the steering pad at the bottom left with your left thumb: its left half steers left, its right half steers right, with no dead spot between the arrows; forward travel is automatic',
      'Hold FIRE at the bottom right with your right thumb while you steer; holding also paints lock-on marks (FIRE reads LOCK and the count), and lifting after a hold of at least 0.4 s launches a seeker at each mark',
      'Tap AUTO, above DODGE, to fire automatically whenever a target is locked, so your right thumb is free to dodge; tap again to turn it off',
      'Tap DODGE, just above FIRE, when its cooldown is ready; hold the steering arrow toward a Raider beside you and tap DODGE to shoulder-check it',
      'While DODGE recharges it reads BACKUP in gold: tap it then to call a backup strike that clears the road',
      'Tap NEXT GUN, just above the steering pad, to cycle Pulse, Scatter, Rail and Missile, plus ARC while a gun pod has shots',
      'PAUSE sits at the top right, out of your thumbs\' way; tap Resume to carry on',
      'Tap salvage cards between waves; tap BACK TO GARAGE after results to upgrade, then launch again to retry or ride on',
      'Use a recent WebGL 2 browser; physical-phone comfort and performance are not yet verified',
    ],
    keyboard: [
      'Enter for NEXT and Backspace for BACK through the garage steps',
      'M switches between Story and Arcade mode in the garage',
      'Q / E to choose a biker; all five are free',
      '1–4 to choose your starting gun; all four are free',
      'P to choose your partner rider, or Solo; each key jumps to its garage step',
      'Enter on READY to launch (NEW RUN while a Story ride is saved, which discards it), or return to the garage after results',
      'R in the garage resumes a saved Story ride',
      'T steps through STAGE SELECT once you have beaten Round 8',
      'A / D or Left / Right to steer; forward travel is automatic',
      'Hold Space to fire and paint lock-on marks; release after at least 0.4 s to launch the salvo',
      '1–4 switches weapons during the ride; 5 selects ARC while a gun pod has shots',
      'F turns auto-fire on or off',
      'Shift to dodge in your steering direction (last direction when neutral); dodge into a Raider to shoulder-check it; Shift again while the dodge recharges calls BACKUP',
      'Escape to pause or resume; leaving the tab or window pauses the run',
      '1–3 or click to choose salvage upgrades between waves',
    ],
    keys: [
      { keys: ['A', 'D'], label: 'steer' },
      { keys: ['Space'], label: 'fire, hold to lock on' },
      { keys: ['Shift'], label: 'dodge, ×2 backup' },
      { keys: ['F'], label: 'auto' },
      { keys: ['1–4'], label: 'guns' },
      { keys: ['Esc'], label: 'pause' },
    ],
    controlsDiagram: {
      src: '/assets/images/games/overdrive-controls.svg',
      alt: 'Phone controls, held sideways: the left thumb holds the steering pad at the bottom left and taps NEXT GUN above it; the right thumb holds FIRE to shoot and lock on, lets go for a salvo, taps DODGE (again for BACKUP) and AUTO; PAUSE is top right',
    },
    image: '/assets/images/games/overdrive.png',
    imageAlt: 'An Overdrive bike and its partner rider on Toll Crown at dawn, beside the Tollmaster\'s tower and under a row of great stone arches, with an orange barrier in the left lane, orange lock rings on two enemies ahead and red HP and blue SHIELD bars in the strip at the top',
    orientation: 'landscape',
    background: '#172c46',
    stack: ['Godot 4.7', 'GDScript', 'WebAssembly'],
  },
  {
    slug: 'pixel-fill',
    name: 'Hooray! Pixel Fill',
    tagline: 'Slide a container. Catch falling sand.',
    description:
      'A colorful sand-and-sliding-block puzzle: move horizontal, vertical and large square containers through empty spaces to catch matching grains as the picture falls and settles. Choose from fourteen detailed pictures and four difficulties, from Easy to Expert, or let random mode choose a picture and generate its board.',
    goal: 'Empty the picture. Drag differently shaped containers into contact with it to automatically collect matching sand. Wrong colors block the mouth. Each container shows its fill percentage and pops at 100%, freeing its whole footprint.',
    touch: [
      'Tap < or > to choose a picture, then choose Easy, Medium, Hard or Expert',
      'Tap Play picture for the selected picture, or Play random for a randomly chosen picture and board',
      'Drag a colored container through adjacent empty spaces until its mouth touches the picture; the whole shape must fit without overlapping other containers',
      'Matching sand falls and settles into the container automatically; wrong colors block the mouth, and full containers pop at 100%',
      'In portrait, collect at the top edge of the board; in landscape, gravity points right and containers collect at the left edge',
      'Tap Restart to reset the same puzzle, or Menu to change picture or difficulty',
    ],
    keyboard: [
      'Use the mouse to click < or > and choose a difficulty, then click Play picture or Play random',
      'Click and drag a colored container through adjacent empty spaces until its mouth touches the picture; the whole shape must fit',
      'Matching sand falls and settles into the container automatically; wrong colors block the mouth, and full containers pop at 100%',
      'In portrait, collect at the top edge of the board; in landscape, gravity points right and containers collect at the left edge',
      'Click Restart to reset the same puzzle; click Menu or press Escape to return to the menu',
      'Pieces move with the mouse, not the keyboard',
    ],
    image: '/assets/images/games/pixel-fill.svg',
    imageAlt: 'Pixel Fill cover illustration: a pink pixel heart beside colored maze pieces and an exit arrow',
    orientation: 'portrait',
    background: '#101012',
    stack: ['Godot 4.7', 'GDScript', 'WebAssembly'],
  },
  {
    slug: 'pocket-hole',
    name: 'Pocket Hole',
    tagline: 'Start small. Swallow the garden.',
    description:
      'YOU ARE THE HOLE. Eight hundred and ten goodies crowd the field and every one of them is going down. Gulp berries, bust through a blinding SIZE UP, then swallow apples, burgers, cakes and toy cars whole. Six levels. Four sizes. One bottomless appetite. No timer. No mercy for the fruit bowl.',
    goal: 'Swallow all 810 objects in a level. Small things fit first; each size-up lets you take bigger ones. If nothing fits on screen, follow the edge arrow.',
    touch: [
      'Touch anywhere and drag: the hole follows your thumb like a trackpad; lift to stop',
      'Things that fit tip over the rim and drop in; bigger ones just wobble until you grow',
      'Tap Pause at the top to resume, replay or choose a level',
      'Clear a level to unlock the next one',
    ],
    keyboard: [
      'Hold the mouse button and the hole follows the cursor',
      'Or use arrow keys or WASD',
      'Escape to pause; resume, replay and level select are in the pause menu',
      'Clear a level to unlock the next one',
    ],
    image: '/assets/images/games/pocket-hole.png',
    imageAlt: 'A white-rimmed hole flashing Size 2 in a bright burst of rays on an angled 3D field of berries, apples and melons, 181 of 810 collected in Berry Meadow',
    orientation: 'portrait',
    background: '#faf5e8',
    stack: ['Godot 4.7', 'GDScript', 'WebAssembly'],
  },
  {
    slug: 'ringfall',
    name: 'Hooray Ringfall',
    tagline: 'Early build. Fly the rings of a gas giant.',
    description:
      'Pirates prowl 675 kilometers of rock and storm. Four ships. Nine contracts. Break the flagship. Hunt the lightning dragon.',
    // No goal, touch or keyboard lists: the owner asked for the how-to-play instructions to be
    // left out of this page (2026-12-30). The game has its own HOW TO PLAY pages.
    image: '/assets/images/games/ringfall.jpg',
    imageAlt: 'A navy and gold twin-engine fighter flying past a giant shard of ice, with thousands of smaller ice blocks and a banded gas giant ahead',
    orientation: 'landscape',
    background: '#05070d',
    stack: ['Godot 4.7', 'Blender', 'GDScript', 'WebAssembly'],
    post: { href: '/blog/hooray-ringfall/', label: 'Read about Ringfall' },
    icon: '/assets/images/games/icons/ringfall',
    iconAlt: 'A white and orange fighter with a blue engine flame, flying over a cracked black moon that glows orange from inside',
    edgeToEdge: true,
  },
  {
    slug: 'night-heron',
    name: 'Night Heron',
    tagline: 'Early build of a 3D ninja game. Fight down a night road, over a red bridge, to the boss.',
    description:
      // A cheesy 90s game hook, as the owner asked (2026-12-30).
      "HIT THE DECK, DUMMY! HEAD FIRST! You're a NINJA with FIRE, WIND, EARTH, WATER and NO MANNERS!",
    goal: 'Follow the road and win all five fights; a captain bars the gate, and the boss waits in his castle. Enemies glow red just before they strike, and beaten ones sometimes drop orbs of health or ninja magic.',
    // Four lines each; the full move list is in the game (pause, then CONTROLS; H on a keyboard).
    // Block is a held button and the ninja rolls out of it (owner, 2026-12-30).
    // The stick is always drawn, and the weapon and the ninpo are chosen on the pause screen
    // (owner, 2026-12-31).
    touch: [
      'The stick sits bottom-left; the rings are Quick, Heavy, Jump, Block, Star and Ninpo',
      'Hold Block to guard, and push the stick while you hold it to roll',
      "Quick, Quick, Heavy launches an enemy; hold Heavy for 2 seconds to unleash your weapon's ultimate",
      'Pause to pick your weapon and ninpo, or to train on the sparring deck; CONTROLS lists every move',
    ],
    keyboard: [
      'W A S D to move, mouse to look, Space to jump',
      "Left click is quick, right click is heavy; hold right click for 2 seconds to unleash your weapon's ultimate",
      'Hold E to block, add a direction to roll; F throws a star',
      'Q casts a ninpo, C changes it; 1, 2 and 3 change weapon; Esc pauses, H lists every move',
    ],
    image: '/assets/images/games/night-heron.jpg',
    imageAlt: 'A ninja in dark armour and a white headband on a lantern-lit path through tall bamboo at night, under a full moon and a cherry tree in blossom',
    orientation: 'landscape',
    background: '#05070d',
    stack: ['Godot 4.7', 'Blender', 'GDScript', 'WebAssembly'],
    // No post about this one yet: no "how it was built" link.
    post: null,
    icon: '/assets/images/games/icons/night-heron',
    iconAlt: 'A ninja in a black horned samurai helmet, with a white headband and a glowing red visor, in front of a full moon',
    edgeToEdge: true,
  },
];

/** Where a game's web build is served from (public/play/<dir>/). */
export const playUrl = (game: Game) => `/play/${game.slug}/`;
