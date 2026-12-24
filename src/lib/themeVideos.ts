// The HoorayHarness theme animations, recorded in a new chat of its test app.
export const themeVideos = {
  christmas: { name: 'Christmas', shows: "Santa's sleigh and nine reindeer cross a snowy village and drop a present down every chimney." },
  gta6: { name: 'GTA VI', shows: 'Two police cars and a helicopter chase a neon coupe while a wanted level climbs to five stars.' },
  factorio: { name: 'Factorio', shows: 'Metal plates ride a conveyor belt into a machine and come out as gears and circuits.' },
  doom: { name: 'DOOM', shows: 'The Slayer chases four imps across the page and hits each one with a green blast.' },
  dune3: { name: 'Dune: Part Three', shows: 'Two riders cross the dunes on the back of a sandworm.' },
  doomsday: { name: 'Avengers: Doomsday', shows: 'Iron Man, Thor, Captain America and Hulk fly at Doctor Doom.' },
  horizon: { name: 'Horizon Zero Dawn', shows: 'A red-haired hunter chases three robot dinosaurs and fires arrows past them.' },
  cyberpunk: { name: 'Cyberpunk 2077', shows: 'A flying car crosses the page while neon glitches flicker around it.' },
  'death-note': { name: 'Death Note', shows: 'Black feathers drift down the page and red apples tumble after them.' },
  halloween: { name: 'Halloween', shows: 'A swarm of bats flies across the page.' },
  thanksgiving: { name: 'Thanksgiving', shows: 'Autumn leaves blow across the page.' },
  'new-year': { name: 'New Year', shows: 'Fireworks shoot up from the bottom of the page and burst.' },
} as const;

export type ThemeName = keyof typeof themeVideos;
