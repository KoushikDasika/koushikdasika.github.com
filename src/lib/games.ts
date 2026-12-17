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
      'Six racers. Nine circuits. Two laps. No mercy. Drift Mount Compile, hang-glide off Elevator Pitch, launch over Inbox Zero Falls, jump the Budget Cuts of Quarterly Peaks, outrun the slime of Data Lake Archipelago and dodge the meteors on Moonshot Base. Grab the gold boxes, leave the pack in your dust and bring it home first.',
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
    tagline: 'Pay no toll. Take back the city.',
    description:
      'Arclight City rode free until the Tollmaster wired its roads into his Gridlock gang. Now nobody rides without paying. Five bikers. Four weapons. Eight roads and a boss at the end of every one. Bring a partner, smash wheeled road drones, aircraft and Raiders, paint the pack for a lock-on salvo, and when the road forks, pick your fight. Silent for now.',
    goal: 'Ride eight rounds in a fixed order, Round 1 to Round 8, each a three-minute highway that ends in its own boss. Pick STORY MODE or ARCADE MODE at the top of the garage. Story rides one round at a time, with the garage between rounds and your progress saved after each clear. Arcade rides all eight rounds back to back from Round 1 with three continues: your hull, shield and run upgrades carry from round to round, and the run\'s hits go on the arcade\'s own top-five table. Round 1 is Cinder Pass. When its boss falls, the road forks for five seconds with nothing on it: be left of centre (or dead centre) when the clock runs out to take Lumen Viaduct, right of centre to take Keelshadow Run, where crates drop from a carrier onto the shadows on the road. Destroy every shoulder gun on Cinder Pass and a secret centre lane opens at the fork. Every road leads on to Tempest Span, then Neon Row, Drydock Mile, Slagworks, Spire Ramp\'s gauntlet of three gatekeepers and, last, Toll Crown, where the Tollmaster rides the Grand Toll in two forms; when the first form falls in Story, he makes you an offer, and where you steer decides the ending. There is no level menu until you beat Round 8: then STAGE SELECT opens in the garage, so you can ride any round you have unlocked, the road you skipped at the fork included. A reload no longer throws a Story ride away: while the tab stays open, RESUME RUN in the garage brings it back, paused, from its last checkpoint (launch, each salvage choice or the boss). Every boss is a fight of about two minutes whose attacks change as its hull drops; armour limits how fast even a strong build can bring it down; read the banner that names each attack, shoot the gold core for extra damage, and shoot off one cannon per phase for thinner volleys. Your bike travels forward automatically and fast; twice on each highway it surges into OVERDRIVE, half again faster, after an OVERDRIVE APPROACHING warning. You steer and shoot. Dodge each road\'s hazards (barriers, weaving shuttles, live surge plates, crossing cars, mine pairs, press rows and blast doors) and the gold-marked volleys of the shoulder guns, or shoot the guns down. Drones and aircraft take a few seconds of focused fire to destroy. An orange ring closing on one means it is about to fire: kill it first for a cut-off bonus, which usually takes a salvo or a strong build. Elites, with a white stripe, have double hull, and any elite you destroy drops a gun pod with twelve ARC shots. When a Raider comes up beside you, steer clear of its swerve or dodge into it for a shoulder check. In a pinch, press DODGE again while it recharges to call BACKUP: every enemy shot vanishes, every enemy on the road takes a hit and a boss loses a slice of its hull. You get one BACKUP a ride, and rescuing your partner adds one, up to two. Once per highway, ride through all three green repair gates for +10 max hull. When your partner calls for help, shoot the magenta Hunter off it before its lock ends. Ride over red health, blue shield and gold cash pickups on the road, and shoot open the drums standing between waves for more. Each of your kills adds to your hit count, more for several kills with one shot or salvo, and beating the boss earns a medal for it; gold needs multi-kills or salvos, not single kills alone. The strip at the top shows a red HP bar and a blue SHIELD bar, HITS, your $ credits, your BACKUP count and your partner\'s name with OK, SOS! or DOWN; on a computer it also names your gun and shows DODGE READY or the seconds until it is.',
    touch: [
      'Tap STORY MODE or ARCADE MODE at the top of the garage menu; Arcade\'s launch button reads START ARCADE',
      'Tap a biker, starting gun and partner in the garage; all five bikers and four guns are free, or ride Solo',
      'Swipe the menu up to reach Launch Run or garage purchases',
      'After a reload, tap RESUME RUN in the garage to pick up the saved Story ride, then RESUME to go on; while a run is saved, the launch button reads NEW RUN and discards it',
      'Once you beat Round 8, tap the STAGE SELECT picker in the garage to choose any round you have unlocked',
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
      'M switches between Story and Arcade mode in the garage',
      'Q / E or the garage dropdown to choose a biker; all five are free',
      '1–4 or the weapon dropdown to choose your starting gun; all four are free',
      'P or the partner dropdown in the garage to choose your partner rider, or Solo',
      'Enter to launch (NEW RUN while a Story ride is saved, which discards it), or return to the garage after results',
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
];

/** Where a game's web build is served from (public/play/<dir>/). */
export const playUrl = (game: Game) => `/play/${game.slug}/`;
