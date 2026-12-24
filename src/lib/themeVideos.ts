// The HoorayHarness theme animations, recorded in a new chat of its test app.
export const themeVideos = {
  christmas: { name: 'Christmas', shows: "Santa's sleigh and nine reindeer cross a snowy village and drop a present down every chimney." },
  gta6: { name: 'GTA VI', shows: 'Two police cars and a helicopter chase a neon coupe while a wanted level climbs to five stars.' },
  dune3: { name: 'Dune: Part Three', shows: 'Two riders cross the dunes on the back of a sandworm.' },
} as const;

export type ThemeName = keyof typeof themeVideos;
