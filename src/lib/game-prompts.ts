/**
 * The prompts that made each game, oldest first: the first one started it and
 * the rest changed it. Quoted as typed, typos and all; `[...]` marks a cut.
 *
 * - `harness`: typed into HoorayHarness's own chat.
 * - `claude-code`: typed to a Claude Code session that drove HoorayHarness.
 * - `brief`: written by that Claude Code session for HoorayHarness, from my request.
 */
export type PromptSource = 'harness' | 'claude-code' | 'brief';

export interface GamePrompt {
  via: PromptSource;
  text: string;
}

export const promptSources: Record<PromptSource, string> = {
  harness: 'In HoorayHarness',
  'claude-code': 'To Claude Code, driving HoorayHarness',
  brief: "Claude Code's brief to HoorayHarness",
};

export const blogPost = '/blog/hooray-harness-godot/';

export const gamePrompts: Record<string, GamePrompt[]> = {
  'hooray-racing': [
    {
      via: 'claude-code',
      text: "Then drive HoorayHarness to prototype a mario kart inspired racing game. Only 1 map is fine. Lets only have 4 characters. You dont have to have AI controlled characters in the initial mvp. Have a racer startz then they do 3 laps around the course. And there's obstacles and powerups on the course. Only do like 3 of each to demonstrate the prototype. No music or sound effects necessary. [...] See if we can build it as headlessly as possible for as long as we can. You want e2e tests in the browser to mark it done. [...] If you're done with that, then add AI powered racers to race with you in the race. Add two more maps after that if that works.",
    },
    { via: 'claude-code', text: 'Make it be a programmer humor themed racing game' },
    { via: 'claude-code', text: 'Ok make the game cartoon styled like mario kart' },
    { via: 'claude-code', text: 'Yes inspired but nothing taken from mario kart or nintendo. We dont wanna get in trouble' },
    {
      via: 'claude-code',
      text: 'Part 3 of the racing game is that it should work in mobile web as well as desktop. Dimensions should shift. Mobile will need controls on screen. Desktop can use keyboard',
    },
    { via: 'claude-code', text: 'I played the game. Its good. I was expecting it to be 3d.' },
    { via: 'harness', text: 'Replace all the player names with generic names so they dont have real people in them.' },
    {
      via: 'claude-code',
      text: "Have hooray harness improve the driving in the racing game. They're very hard. Also the webpage should have instructions",
    },
    {
      via: 'claude-code',
      text: "Ok after the sunbreak fix is done, lets make the hooray racing maps far larger. Make it so that it takes 1-2 minutes to finish a map. Additionally, unless the course is a space course, hitting the border should just slow you down a little rather than stop you. If it's a course in space and you fall off, you get a small time penalty where you're bright back on course and paused for 3 seconds",
    },
    { via: 'claude-code', text: 'Lets more obstacles on the course to compensate for the larger size' },
    { via: 'claude-code', text: "Driving is hard cuz the controls aren't polished" },
    {
      via: 'harness',
      text: 'Lets make a new race course level in hooray racing. Pick a fun interesting theme. Lets make obstacles that reflect that theme.',
    },
    {
      via: 'harness',
      text: 'Also make the other Racers slightly faster. I can usually finish a lap in 22-25 seconds and the course in a bit over 1 minute',
    },
  ],
  sunbreak: [
    {
      via: 'harness',
      text: 'Make me a fun roguelite game in godot that I can play on my iphone 18 pro max. I want a tight game loop. It should be chill and lowkey. I should have level progression and many options and skills to level up. I should be able to unlock new weapons as i level up. I shoild be able to play with one hand. So it could be a one llayer in the center with randomly generated enemies that show up in waves.  We will use the godot persona to execute once i approve the plan. Make it super bright and colorful and cheerful. Maybe inspired the smily sun icon of hoorayharness',
    },
    {
      via: 'harness',
      text: 'We can use tower defense games as inspiration in terms of options but my character can be in the middle and enemies come to me',
    },
    { via: 'harness', text: 'We want defenses and offenses' },
    {
      via: 'harness',
      text: 'And while the game loop needs to be tight, lets have a solid multilevel progression. I need to have a speedup buttons so it moves faster',
    },
    {
      via: 'harness',
      text: "Ok build it. Make pragmatic staff engineer level decisions. I'm leaving so you should build on your own. [...] I want the finished product. You wont be able to Test an ios app so it's the web build that is imperative",
    },
    { via: 'claude-code', text: 'Sunbreak doesnt look good on a fullscreen. Have hooray harness fix that' },
  ],
  'catch-the-coin': [
    {
      via: 'claude-code',
      text: 'Lets add Godot functionality to HoorayHarness. The idea is that I can down the line have HoorayHarness running with Qwen to build games for me in a headless state. [...]',
    },
    {
      via: 'brief',
      text: 'Build a tiny Godot 4 game in the folder `game/` of this workspace, end to end, and prove it works. The game: a "catch the coin" toy. A coin sits at a position; each press of the `ui_accept` action moves the player one step to the right; when the player reaches the coin the score goes up by one and the coin moves further right. Keep it tiny. [...]',
    },
    { via: 'claude-code', text: 'The cointoss game is not there' },
    {
      via: 'brief',
      text: 'Make Catch the Coin playable on a website, including on a phone. [...] No tap or click input, so a phone cannot play it. Add a tap/click anywhere (mouse button and screen touch) that does the same step [...] No camera: after about 4 coins the player and coin walk off the right edge. Keep both on screen at every window size, portrait phone and wide desktop [...]',
    },
  ],
  overdrive: [
    {
      via: 'harness',
      text: "Lets make a 3d motorbike game. Unlike the hooray racing game, this one is more inspired by starfox or panzer dragon. You're riding a bike and shooting a gun at enemies and bosses approaching. You have dodge obstacles, collect power ups, have intermittent speedups. Should have a roguelite element where you get random powerups per run and you can buy permanent level ups. Let's have 3-5 different weapons. Let's only make 1 level now for the mvp",
    },
    {
      via: 'harness',
      text: 'User should be able to Choose their weapon at start of run. And pick between 5 bikers with different stats',
    },
    { via: 'harness', text: 'Lets add controls to play on the phone. Lets put a transparent dpad and buttons on screen' },
    { via: 'harness', text: 'Some enemies should be on the ground, some should be flying' },
    {
      via: 'claude-code',
      text: "I added hooray overdrive game. Make the controls more ergonomic for the phone. My fingers and hands are big. I'm using the iphone 18 pro max",
    },
    { via: 'claude-code', text: 'Make sure the controls are ergonomic' },
    {
      via: 'claude-code',
      text: "The text is covering a large part of the screen so it's hard to see. Lets fix the HUD. Also, the mountains in the env need a longer animation to look like were going past them. They are popping up every few frames so is jarring. [...]",
    },
  ],
};
