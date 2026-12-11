/**
 * The prompts typed into HoorayHarness's own chat that made each game, oldest
 * first. Quoted as typed, typos and all; `[...]` marks a cut. `first` marks the
 * prompt that started the game; `claudeCode` marks one typed to Claude Code,
 * which then drove HoorayHarness.
 */
export interface GamePrompt {
  text: string;
  first?: boolean;
  claudeCode?: boolean;
}

export const blogPost = "/blog/hooray-harness-godot/";

export const gamePrompts: Record<string, GamePrompt[]> = {
  "hooray-racing": [
    {
      text: "Replace all the player names with generic names so they dont have real people in them.",
    },
    {
      text: "Lets make a new race course level in hooray racing. Pick a fun interesting theme. Lets make obstacles that reflect that theme.",
    },
    {
      text: "Also make the other Racers slightly faster. I can usually finish a lap in 22-25 seconds and the course in a bit over 1 minute",
    },
  ],
  sunbreak: [
    {
      first: true,
      text: "Make me a fun roguelite game in godot that I can play on my iphone 18 pro max. I want a tight game loop. It should be chill and lowkey. I should have level progression and many options and skills to level up. I should be able to unlock new weapons as i level up. I shoild be able to play with one hand. So it could be a one llayer in the center with randomly generated enemies that show up in waves.  We will use the godot persona to execute once i approve the plan. Make it super bright and colorful and cheerful. Maybe inspired the smily sun icon of hoorayharness",
    },
    {
      text: "We can use tower defense games as inspiration in terms of options but my character can be in the middle and enemies come to me",
    },
    { text: "We want defenses and offenses" },
    {
      text: "And while the game loop needs to be tight, lets have a solid multilevel progression. I need to have a speedup buttons so it moves faster",
    },
    {
      text: "Ok build it. Make pragmatic staff engineer level decisions. I'm leaving so you should build on your own. [...] I want the finished product. You wont be able to Test an ios app so it's the web build that is imperative",
    },
  ],
  overdrive: [
    {
      first: true,
      text: "Lets make a 3d motorbike game. Unlike the hooray racing game, this one is more inspired by starfox or panzer dragon. You're riding a bike and shooting a gun at enemies and bosses approaching. You have dodge obstacles, collect power ups, have intermittent speedups. Should have a roguelite element where you get random powerups per run and you can buy permanent level ups. Let's have 3-5 different weapons. Let's only make 1 level now for the mvp",
    },
    {
      text: "User should be able to Choose their weapon at start of run. And pick between 5 bikers with different stats",
    },
    {
      text: "Lets add controls to play on the phone. Lets put a transparent dpad and buttons on screen",
    },
    { text: "Some enemies should be on the ground, some should be flying" },
    {
      claudeCode: true,
      text: "I added hooray overdrive game. Make the controls more ergonomic for the phone. My fingers and hands are big. I'm using the iphone 18 pro max",
    },
    { claudeCode: true, text: "Make sure the controls are ergonomic" },
    {
      claudeCode: true,
      text: "The text is covering a large part of the screen so it's hard to see. Lets fix the HUD. Also, the mountains in the env need a longer animation to look like were going past them. They are popping up every few frames so is jarring. Additionally, lets add 2 more levels. Make enemies more frequent. Lets have stationary guns on the sides forcing you to dodge. Boss is too easy. We should copy bullethell/contra themes",
    },
  ],
};
