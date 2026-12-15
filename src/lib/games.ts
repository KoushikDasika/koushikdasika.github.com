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
    tagline: 'Nine tracks. One team.',
    description:
      'A low-poly 3D kart racer: pick one of six racers, each with its own speed, acceleration, handling and weight, then race five AI karts over two laps of about three minutes. Roads widen into passing stretches and squeeze into narrow gaps, and office-themed items come in rows of five gold boxes. Nine circuits, among them the volcanic switchbacks of Mount Compile; Elevator Pitch, a spiral up a glass skyscraper that ends in a hang-glide off the roof; Inbox Zero Falls, a canyon road that launches you over a waterfall of envelopes; Quarterly Peaks, bar-chart mountains split by Budget Cut crevasses; Data Lake Archipelago, floating islands where you glide the gap or take the long cable bridge past creeping slime; and Moonshot Base, a low-gravity lunar loop where Hotfix Meteors ring the road before they land.',
    goal: 'Race two laps against five AI karts. Drive through the numbered gates in order, then cross the start line to finish a lap. You can leave the road where there is level ground beside it, but you slow right down off-road and cannot pass the dashed course boundary; where the road has a drop beside it, driving off is a fall and you are put back at your last gate. A WRONG WAY sign and arrow appear if you turn against the course. On Cloud Region us-east the road floats above the clouds: drive off and you are put back at your last gate, held for 3 seconds. On Elevator Pitch, Inbox Zero Falls, Quarterly Peaks, Data Lake Archipelago and Moonshot Base, hit the ramp fast to launch a hang-glider, then follow the yellow rings to the LAND road between the pink beacons, where white arrows point the way while you glide; hold brake to dive. On Moonshot Base the low gravity makes every glide floatier. Watch for the new traps: violet Spam Slick puddles on Inbox Zero Falls cut your grip for a moment; Budget Cut crevasses on Quarterly Peaks flash red, then open, so keep to the solid lane beside them; Scope Creep slime blobs on Data Lake Archipelago slow you to half speed and grow every lap; and on Moonshot Base, Hotfix Meteors hunt you through the crater field: a red ring follows you briefly, then locks, so swerve or change speed before it hits or you spin. On Data Lake Archipelago you can skip the glide by turning off onto the longer cable bridge.',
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
      'A low-poly 3D motorbike rail shooter: choose one of five bikers and any of four weapons, then fight wheeled road drones, elevated aircraft and roadside turrets across three highways, each ending in a multi-phase boss. Steer with transparent phone controls or a keyboard, collect random run upgrades, and spend earned credits on permanent garage ranks. Silent for now.',
    goal: 'Ride three highways in order: Cinder Pass, Lumen Viaduct and Tempest Span. Each is a three-minute ride ending in its own boss, whose attacks change as its hull drops. Dodge each road\'s hazards and the bullets of the turrets beside the road, or shoot the turrets down. Collect green repair and blue shield pickups. Your bike travels forward automatically and fast; twice on each highway it surges into OVERDRIVE, half again faster, after an OVERDRIVE APPROACHING warning. You steer and shoot. The strip at the top shows H hull, +S shield, G gun, DOK when dodge is ready, and $ credits.',
    touch: [
      'Tap a biker and starting gun in the garage; all five bikers and four guns are free',
      'Swipe the menu up to reach Launch Run or garage purchases',
      'Hold the steering pad at the bottom left with your left thumb: its left half steers left, its right half steers right, with no dead spot between the arrows; forward travel is automatic',
      'Hold FIRE at the bottom right with your right thumb while you steer',
      'Tap AUTO, above DODGE, to fire automatically whenever a target is locked, so your right thumb is free to dodge; tap again to turn it off',
      'Tap DODGE, just above FIRE, when its cooldown is ready',
      'Tap NEXT GUN, just above the steering pad, to cycle Pulse, Scatter, Rail and Missile',
      'PAUSE sits at the top right, out of your thumbs\' way; tap Resume to carry on',
      'Tap salvage cards between waves; tap Garage after results to upgrade or retry',
      'Use a recent WebGL 2 browser; physical-phone comfort and performance are not yet verified',
    ],
    keyboard: [
      'Q / E or the garage dropdown to choose a biker; all five are free',
      '1–4 or the weapon dropdown to choose your starting gun; all four are free',
      'Enter to launch, or return to the garage after results',
      'A / D or Left / Right to steer; forward travel is automatic',
      'Hold Space to fire; 1–4 switches weapons during the ride',
      'F turns auto-fire on or off',
      'Shift to dodge in your steering direction (last direction when neutral)',
      'Escape to pause or resume; leaving the tab or window pauses the run',
      '1–3 or click to choose salvage upgrades between waves',
    ],
    image: '/assets/images/games/overdrive.png',
    imageAlt: 'An Overdrive bike on the canyon highway with the phone controls: steering pad and Next Gun at the lower left, Auto, Dodge and Fire stacked at the lower right, Pause at the top right',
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
];

/** Where a game's web build is served from (public/play/<dir>/). */
export const playUrl = (game: Game) => `/play/${game.slug}/`;
