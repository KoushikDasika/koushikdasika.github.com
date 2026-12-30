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
   * HoorayHarness article. */
  post?: { href: string; label: string };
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
      'Four ships. Two rings, one of rock and one of ice. 675 kilometers end to end. The Crossing races all but the first 30 of them in ten timed stages of gates, with no enemies. The first boss is about five minutes from the carrier. This is an early build. Launch from the carrier and work through nine campaign contracts. Fight drones, raiders, aces, a gunboat and gun platforms. Then take apart two bosses: the Smelter, a warship 1.2 kilometers long, and the Dynamo, a machine built like a dragon that throws lightning over the Storm Deck. Get your salvage home and spend it on ships, weapons and upgrades. Or fly with no enemies at all. It has sound, and a settings screen for the volume, the controls and the size of the text. New in this build: the Dynamo, the campaign\'s ninth and last mission. The platform\'s beam no longer destroys a full-health ship in one shot, and on a phone the warning that an enemy is locking on sits at the top of the screen. The last build put a storm sky over the Storm Deck: cloud over the whole sky, thin enough that the rings show through, and lightning that strikes the cloud floor where a white ring marks the spot. It also gave the Trench a pale floor from high up. An earlier build stopped giant rocks appearing out of nowhere, gave lit relays two rows of lights to fly between with nothing to hold, and made the brake bring the ship to a complete stop. The one before it made the canyon you see within 3 km of Kesh Trench the one you fly into. The build before that was the first that let you drop in from above, anywhere along the Trench\'s 40 km. The build before that gave the storm towers on the Storm Deck a second round of work. On the Crossing, it moved the line at each gate off the next gate and gave the card after a stage flown alone NEXT STAGE and TRY AGAIN. The build before that cut the Crossing into ten short stages, each a timed run through a bending line of gates, and started each campaign mission near its work. The one before that simplified the menus. The campaign lists its missions, and NEXT MISSION takes you from one to the next. The moon Kesh has a new surface, with craters and boulders up close, and a readout that says how high you are over it. Kesh Trench has its own start on the Atlas, lined up with the way in, and a marker that points you there. There is also a flight recorder: if the browser closes the page in the middle of a flight, the title screen says so next time, and a report shows where you were. Every place on the map is in the game now.',
    goal: 'Launch, dodge the rocks, and dock with the carrier to bank your salvage. Skim close to a rock at speed to refill your turbo.',
    touch: [
      'Tap CAMPAIGN to fly with enemies, FREE FLIGHT to fly without them, or THE CROSSING to race ten timed stages of gates with no enemies; THE CROSSING opens after mission 1',
      'In THE CROSSING, tap THE RUN to fly all ten stages in a row, or tap one stage to fly it alone, then tap FLY; fly through each gate, and a missed gate adds 5 seconds; after a stage flown alone, NEXT STAGE flies the next one, TRY AGAIN flies it again and STAGES goes back to the list; dock at a relay partway through the run and the stages you have flown are kept',
      'HOW TO PLAY, at the top right of the title screen, has nine short pages',
      'SETTINGS is on the title screen and the pause menu; it has a left-handed layout and bigger text',
      'Tap CUSTOMIZE SHIP to spend salvage on ships, weapons and upgrades (fit a new weapon in the LOADOUT tab), or to change your ship, its paint or its FLIGHT mode: Assisted (goes where the nose points) or Realistic (keeps sliding)',
      'In the campaign, tap a mission in the list (each is marked DONE, NEXT or LOCKED), then tap FLY; when its goal is done, dock and bank, and NEXT MISSION flies the next one; mission 1 is the Shakedown: three gates, then three drones to shoot',
      'On the campaign screen, SIDE JOBS then OPEN BOARD has extra work for pay, and FREE ROAM lets you fly anywhere; with FREE ROAM selected, START AT opens the Atlas, a look around all 11 regions and inside Kesh Trench: step to a place and tap START HERE and your free roam flights begin there (a mission starts at the lit relay nearest its work); in the campaign a place opens after you finish the mission the Atlas names and dock, and in FREE FLIGHT every place is open',
      'Steer with your left thumb: drag the stick, or press a side of its ring; the ship rolls into turns by itself',
      'Hold FIRE, TURBO or BRAKE with your right thumb; turbo builds to 2,000 m/s, and the tank only drains when pirates are near; Realistic flight adds THRUST, and BRAKE becomes STOP',
      'To dock at the carrier, fly in between its two rows of lights and the autopilot takes over; brake if the screen tells you to',
      'To dock at a lit relay, fly between its two rows of lights: the autopilot docks you, and there is nothing to hold',
      'Once docked, tap BANK AND STOP to keep your salvage, or PRESS ON to leave it at risk and earn 1.5 times as much on later pickups',
      'Fly within 15 m of a rock at speed to refill the turbo tank',
      'To fly Kesh Trench, open START AT, step the Atlas to Kesh Trench, choose START HERE, then FLY: the flight begins 4 km before the blue marks, lined up with the way in (always open in FREE FLIGHT; in the campaign once mission 4 lights the relay at Kesh); or head for the moon, about 170 km from the carrier and 32 km to the left, where in free flight and free roam, while you carry no salvage, a cyan TRENCH marker points to the nearest part of the Trench; come down over it anywhere along its 40 km, within 350 m of its middle and lower than 1,200 m above the ground, and you are inside; leave by the far end, by climbing 2 km above the rim or by flying 2 km out to the side',
      'To reach the Storm Deck, fly 615 km out from the carrier and through the funnel of cyan beacons; in the campaign the beacons stay red, and the way stays shut, until the Smelter is destroyed',
      'Mission 9 is the Dynamo, on the Storm Deck: hold your fire while its coils glow blue and hit them while they burn orange; when white rings appear on the cloud, turn off your line before the lightning lands; once every coil is broken, hit the pearl under its jaw from in front, and break away when the head glows white',
      'For nonstop turbo, turn it on in SETTINGS under FLIGHT, then tap TURBO; on the Crossing it is always on',
      'Tap GUN to switch to the next gun you own',
      'On the radar, a triangle pointing up is an enemy above you, a triangle pointing down is one below, and a round dot is one near your height',
      'Tap AUTO to fire by itself when a target is in your sights; shots bend toward a target near the crosshair, and its cross turns red when one would',
      'Keep a target near your nose until the lock reaches 100%, then tap SEEKER to fire a missile (with swarm rockets or torpedoes the button says SWARM or TORPEDO, and you don\'t need a lock); NEXT TARGET picks another target',
      'Tap the pause button at the top right for the pause menu: RESUME, SETTINGS and HOW TO PLAY',
      'If the browser closes the page in the middle of a flight, the title screen says so next time; tap REPORT before you launch a new flight, then COPY to put the report on the clipboard',
      'On the pause menu, ABANDON FLIGHT keeps a quarter of the salvage you are carrying, and QUIT TO TITLE keeps the flight so you can resume it',
      'The volumes for master, music, effects and warnings, and MUTE, are in SETTINGS under SOUND',
      'Nothing plays until your first tap',
      'Only tried on one phone so far, so expect rough edges',
    ],
    keyboard: [
      'Enter starts the highlighted choice; arrow keys move between choices and ships',
      'CAMPAIGN has enemies; FREE FLIGHT and THE CROSSING have none, and THE CROSSING opens after mission 1',
      'THE CROSSING is ten timed stages of gates: pick THE RUN for all ten in a row, or one stage, and press FLY; fly through each gate, and a missed gate adds 5 seconds; after a stage flown alone, NEXT STAGE flies the next one, TRY AGAIN flies it again and STAGES goes back to the list; dock at a relay partway through the run and the stages you have flown are kept',
      'In the campaign, pick a mission from the list (each is marked DONE, NEXT or LOCKED) and press FLY; when its goal is done, dock and bank, and NEXT MISSION flies the next one; SIDE JOBS then OPEN BOARD has side jobs, and FREE ROAM lets you fly anywhere; with FREE ROAM selected, START AT opens the Atlas, where START HERE picks where your free roam flights begin: the carrier, or a place the campaign has opened (in FREE FLIGHT every place is open); a mission starts at the lit relay nearest its work; CUSTOMIZE SHIP is where you change ships, spend salvage and fit weapons',
      'P changes the paint on the SHIPS tab of CUSTOMIZE SHIP',
      'Steer with the mouse or the arrow keys; click to capture the mouse, Escape to let it go',
      'A nudge of the mouse turns the ship, and when your hand stops it flies straight again; C makes the ship keep turning until you move the mouse back; [ and ] make the mouse less or more sensitive',
      'Hold F or the mouse button to fire; shots bend toward a target near the crosshair, and its cross turns red when one would',
      'Keep a target near your nose until the lock reaches 100%, then press E or right-click to fire a missile (swarm rockets and torpedoes need no lock); Tab picks the next target',
      'Q switches to the next gun you own; the panel at the bottom right shows your gun, how many missiles are left, the keys for both and whether you have a lock',
      'On the radar, a triangle pointing up is an enemy above you, a triangle pointing down is one below, and a round dot is one near your height',
      'A / D to roll, W / S for throttle, Space to brake',
      'M switches between Assisted and Realistic flight; Realistic has no drag, so you keep sliding: W thrusts, S fires the reverse thrusters, Space brings you to a stop',
      'To dock at the carrier, fly in between its two rows of lights and the autopilot takes over; brake if the screen tells you to',
      'To dock at a lit relay, fly between its two rows of lights: the autopilot docks you, and there is nothing to hold',
      'Once docked, press Enter to bank your salvage and stop, or O to press on: your salvage stays at risk, but later pickups earn 1.5 times as much',
      'Hold Shift for turbo: it builds to 2,000 m/s, and the tank only drains when pirates are near; N turns nonstop turbo on or off, and then each tap of Shift starts or stops it; on the Crossing it is always on',
      'Fly within 15 m of a rock at speed to refill the turbo tank',
      'To fly Kesh Trench, open START AT, step the Atlas to Kesh Trench, choose START HERE, then FLY: the flight begins 4 km before the blue marks, lined up with the way in (always open in FREE FLIGHT; in the campaign once mission 4 lights the relay at Kesh); or head for the moon, about 170 km from the carrier and 32 km to the left, where in free flight and free roam, while you carry no salvage, a cyan TRENCH marker points to the nearest part of the Trench; come down over it anywhere along its 40 km, within 350 m of its middle and lower than 1,200 m above the ground, and you are inside; leave by the far end, by climbing 2 km above the rim or by flying 2 km out to the side',
      'To reach the Storm Deck, fly 615 km out from the carrier and through the funnel of cyan beacons; in the campaign the beacons stay red, and the way stays shut, until the Smelter is destroyed',
      'Mission 9 is the Dynamo, on the Storm Deck: hold your fire while its coils glow blue and hit them while they burn orange; when white rings appear on the cloud, turn off your line before the lightning lands; once every coil is broken, hit the pearl under its jaw from in front, and break away when the head glows white',
      'H shows or hides the list of keys on the screen',
      'V turns the sound off or back on, and nothing plays until your first key press or click',
      'The volumes for master, music, effects and warnings are in SETTINGS under SOUND',
      'Escape opens the pause menu: RESUME, SETTINGS, HOW TO PLAY and FULL SCREEN',
      'If the browser closes the page in the middle of a flight, the title screen says so next time; press REPORT before you launch a new flight, then COPY to put the report on the clipboard',
      'On the pause menu, ABANDON FLIGHT keeps a quarter of the salvage you are carrying, and QUIT TO TITLE keeps the flight so you can resume it',
      'SETTINGS is on the title screen and the pause menu; it changes any key or gamepad button, the mouse and stick sensitivity, the picture quality and the size of the HUD text',
      'After a flight, Enter presses the first button on the card (NEXT MISSION, NEXT STAGE, TRY AGAIN, STAGES or CONTINUE), and R or Escape goes back to the screen you flew from',
      'A gamepad works too',
    ],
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
];

/** Where a game's web build is served from (public/play/<dir>/). */
export const playUrl = (game: Game) => `/play/${game.slug}/`;
