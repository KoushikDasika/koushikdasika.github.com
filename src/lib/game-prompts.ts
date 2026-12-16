/**
 * The prompts behind each game, oldest first, with the model each ran on.
 * `first` marks the prompt that started the game. `session` marks the first
 * prompt of a new round of iteration; the prompts after it belong to that
 * round until the next `session`.
 */
export interface PromptSession {
  title: string;
  /** Who ran the round, and when. */
  detail: string;
}

export interface GamePrompt {
  text: string;
  /** The model the prompt ran on, and its reasoning effort when known. */
  model: string;
  first?: boolean;
  session?: PromptSession;
}

/** Replaces the default "HoorayHarness built this game" line for games that left it. */
export const promptIntros: Record<string, string> = {
  overdrive:
    "HoorayHarness built the first two rounds with its Godot persona. Claude Code planned and built rounds 3 and 4, one pull request per ticket, each tested end to end on a headless machine.",
};

export const blogPost = "/blog/hooray-harness-godot/";

export const gamePrompts: Record<string, GamePrompt[]> = {
  "hooray-racing": [
    {
      model: "GPT-6.1 Sol, default effort",
      text: "Prototype a mario kart inspired racing game in Godot. Only 1 map is fine. Lets only have 4 characters. No AI racers in the MVP. Racers start, then do 3 laps around the course. Put obstacles and powerups on the course, like 3 of each. No music or sound effects. Build it as headlessly as you can, and only mark it done when e2e tests pass in the browser. After that, add AI racers to race against, then two more maps.",
      first: true,
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "Make it a programmer humor themed racing game",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "Make the game cartoon styled like mario kart",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "Inspired by mario kart, but take nothing from mario kart or nintendo. We dont wanna get in trouble",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "It should work in mobile web as well as desktop. Dimensions should shift. Mobile needs controls on screen. Desktop can use the keyboard",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "I played the game. Its good, but I was expecting it to be 3d. Make it 3d",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "Replace all the player names with generic names so they dont have real people in them.",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "Driving is very hard because the controls aren't polished. Polish them so the karts are easy to drive, on a phone and on a keyboard",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "Make the maps far larger, so it takes 1-2 minutes to finish a map. Unless the course is a space course, hitting the border should just slow you down a little rather than stop you. If it's a course in space and you fall off, you get a small time penalty: you're put back on course and paused for 3 seconds. Add more obstacles to make up for the larger size",
    },
    {
      model: "Qwen4 35B-A3B, run locally",
      text: "Lets make a new race course level in hooray racing. Pick a fun interesting theme. Lets make obstacles that reflect that theme.",
    },
    {
      model: "Qwen4 35B-A3B, run locally",
      text: "Also make the other Racers slightly faster. I can usually finish a lap in 22-25 seconds and the course in a bit over 1 minute",
    },
    {
      model: "Claude Opus 5.5, high effort",
      text: "Lets add 5 more levels to HoorayRacing. Lets add 5 more types of powerup and traps. Make the race courses far more imaginative. We can have large jumps you hangglide over. The powerups show up 5pack blocks on the map. Have the racers have different attributes like soeed, acceleration, turning speed etc. make the game slightly higher poly count",
    },
    {
      model: "Claude Opus 5.5, high effort",
      text: "Don't change the controls. They're perfect. We dont need drift",
    },
    {
      model: "Claude Opus 5.5, high effort",
      text: "I change my mind brake to drift is ok",
    },
    {
      model: "Claude Opus 5.5, high effort",
      text: "Make the courses wider sometimes. Make the courses 3-5x bigger too",
    },
  ],
  sunbreak: [
    {
      model: "GPT-6.1 Sol, default effort",
      text: "Make me a fun roguelite game in godot that I can play on my iphone 18 pro max. I want a tight game loop. It should be chill and lowkey. I should have level progression and many options and skills to level up. I should be able to unlock new weapons as i level up. I shoild be able to play with one hand. So it could be a one llayer in the center with randomly generated enemies that show up in waves.  We will use the godot persona to execute once i approve the plan. Make it super bright and colorful and cheerful. Maybe inspired the smily sun icon of hoorayharness",
      first: true,
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "We can use tower defense games as inspiration in terms of options but my character can be in the middle and enemies come to me",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "We want defenses and offenses",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "And while the game loop needs to be tight, lets have a solid multilevel progression. I need to have a speedup buttons so it moves faster",
    },
    {
      model: "GPT-6.1 Sol, high effort",
      text: "Ok build it. Make pragmatic staff engineer level decisions. I'm leaving so you should build on your own. [...] I want the finished product. You wont be able to Test an ios app so it's the web build that is imperative",
    },
    {
      model: "GPT-6.1 Sol, high effort",
      text: "Sunbreak doesn't look good full screen in a wide window. Fix it so every screen looks right on a desktop too, without changing the phone layout",
    },
  ],
  "catch-the-coin": [
    {
      model: "Qwen4 35B-A3B, run locally",
      text: "Build a tiny Godot 4 game in the folder game/ and prove it works end to end. A catch the coin toy: a coin sits at a position, each press of ui_accept moves the player one step to the right, and when the player reaches the coin the score goes up by one and the coin moves further right. Keep it tiny.",
      first: true,
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "Make Catch the Coin playable on a website, including on a phone. Tapping or clicking anywhere should take a step, and the player and coin should stay on screen at every window size",
    },
  ],
  overdrive: [
    {
      session: { title: "Round 1: the MVP", detail: "HoorayHarness, Godot persona" },
      model: "GPT-6.1 Sol, extra-high effort",
      text: "Lets make a 3d motorbike game. Unlike the hooray racing game, this one is more inspired by starfox or panzer dragon. You're riding a bike and shooting a gun at enemies and bosses approaching. You have dodge obstacles, collect power ups, have intermittent speedups. Should have a roguelite element where you get random powerups per run and you can buy permanent level ups. Let's have 3-5 different weapons. Let's only make 1 level now for the mvp",
      first: true,
    },
    {
      model: "GPT-6.1 Sol, extra-high effort",
      text: "User should be able to Choose their weapon at start of run. And pick between 5 bikers with different stats",
    },
    {
      model: "GPT-6.1 Sol, extra-high effort",
      text: "Lets add controls to play on the phone. Lets put a transparent dpad and buttons on screen",
    },
    {
      model: "GPT-6.1 Sol, extra-high effort",
      text: "Some enemies should be on the ground, some should be flying",
    },
    {
      session: { title: "Round 2: phone controls, HUD and bullet hell", detail: "HoorayHarness, Godot persona · 11 Dec 2026" },
      model: "GPT-6.1 Sol, default effort",
      text: "Make the controls more ergonomic for the phone. My fingers and hands are big. I'm using the iphone 18 pro max. Make sure they're actually ergonomic",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "The HUD text covers a large part of the screen so it's hard to see. Fix the HUD. The mountains pop up every few frames, which is jarring; make them scroll past smoothly. Add 2 more levels. Make enemies more frequent. Add stationary guns on the sides of the road that force you to dodge. The boss is too easy. Lean into bullet hell and contra style themes",
    },
    {
      model: "GPT-6.1 Sol, default effort",
      text: "The overdrive should be the normal speed and overdrive should be even faster",
    },
    {
      session: { title: "Rounds 3 and 4: planning", detail: "Claude Code wrote 27 tickets for a partner rider, a 90s arcade pack and an eight-stage story campaign · 14–15 Dec 2026" },
      model: "Claude Fable 5.2",
      text: "Think of some really fun mechanics and levels we can add to the hooray override game in the hooraygaming repo",
    },
    {
      model: "Claude Fable 5.2",
      text: "Ok what are other fun things we can add? Lets draw inspiration from star fox or panzer dragoon or other 90s games",
    },
    {
      model: "Claude Fable 5.2",
      text: "I love those ideas. Lets only add one partner rider.  Make sure it's mobile friendly. Write verbose pragmatic staff engineer level tickets so that an agent with no context can execute this end to end",
    },
    {
      model: "Claude Fable 5.2",
      text: "Lets also think about 5 additional stages to add so it's an 8 stage game like classic games with a storyline and a big boss. I also love streets of rage so we should use that for inspiration\nWe should increase the poly count a bit\nBut still be mobile friendly\nWhen you're done making tickets, give me the prompt i can pass claude code session to build this\nGame should save game in checkpoints in sessionstore with new games or restarts clearing old ones\nSo you have option to pick up where you were",
    },
    {
      session: { title: "Rounds 3 and 4: building", detail: "Claude Code worked the tickets one pull request at a time; these are the changes I asked for after playing builds · 15–16 Dec 2026" },
      model: "Claude Opus 5.5",
      text: "Games state shouldnt be tied to rendering state/fps, it should be tied to the games tick",
    },
    {
      model: "Claude Opus 5.5",
      text: "The game can be about 50% faster. Make the track correspondingly longer. I want it to feel fast and it doesn't",
    },
    {
      model: "Claude Opus 5.5",
      text: "Keep steering speed same. Keep enemy size as is",
    },
    {
      model: "Claude Opus 5.5",
      text: "Enemies need way more hp. They die too quickly before they pose a threat. I can beat a boss in under 10 seconds. We need to increase hp a lot. Boss fights should take like 2 minutes",
    },
    {
      model: "Claude Opus 5.5",
      text: "Health and shields should be separate bars. Red and blue. We should have health and shield picks on the ground like money pickups every so often. The boss foghts shouldnt show the mint safe lane",
    },
    {
      model: "Claude Opus 5.5",
      text: "There needs to be more powerups in the garage. They're all purchasable after 1 level",
    },
    {
      model: "Claude Opus 5.5",
      text: "What do the g3 rail, k1, dok, and p ok mean in the HUD? Is confusing. Fix it to be human understandable",
    },
    {
      model: "Claude Opus 5.5",
      text: "Yeah dont explain to me. Make the UX better",
    },
  ],
};
