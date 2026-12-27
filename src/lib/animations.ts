export interface Animation {
  slug: string;
  name: string;
  tagline: string;
  description: string;
  /** Running time, as shown on the card. */
  length: string;
  image: string;
  imageAlt: string;
  /** Background behind the cover image and the player frame. */
  background: string;
  stack: string[];
  /** Where the film is watched. A film drawn live in the browser has a player
   * page under /play, which this site frames at /animations/<slug>. A rendered
   * film is a video in its blog post. */
  watch:
    | { kind: 'player'; sound: string; video?: { src: string; width: number; height: number; note: string } }
    | { kind: 'post'; href: string };
}

export const animations: Animation[] = [
  {
    slug: 'awakened-in-darkness',
    name: 'Awakened in darkness',
    tagline: 'Rebuilt every time he dies. Until there is nothing left to build with.',
    description:
      'A pixel-art film for the song Awakened In Darkness by Ascend The Helix. A soldier is rebuilt in a tube each time he dies at the front, while the war wears the rebuild center down: less power, less biomass, less of his memory. Each time he comes back he sees home for a moment. Your browser draws every frame as it plays.',
    length: '8:08',
    image: '/assets/images/animations/awakened-in-darkness.png',
    imageAlt:
      'Pixel art of a glowing glass tube in a dark hall, with two machine arms building a body inside it and a readout that says cycle 0414, synaptic map 27 percent',
    background: '#05070d',
    stack: ['JavaScript', 'Canvas'],
    watch: {
      kind: 'player',
      sound:
        'The page does not carry the song. Choose your own copy under Sound and the film follows it; without one it plays silent.',
      // The same film as a file, for a browser that would rather play a video than draw it.
      video: {
        src: '/assets/videos/awakened-in-darkness-540p.mp4',
        width: 960,
        height: 540,
        note: 'The same film as a video file. It has no sound: the song is not included.',
      },
    },
  },
  {
    slug: 'the-last-vector',
    name: 'The Last Vector',
    tagline: 'One gunship against a flagship.',
    description:
      'A 48-second space battle, made in Blender by AI agents and my notes. Every model and every shot is a Python script; there is no hand-made scene file.',
    length: '0:48',
    image: '/assets/images/blog/the-last-vector/poster-realism-1080p.jpg',
    imageAlt: "The enemy ship's round cannon glows red and fires a bright beam across space.",
    background: '#05060a',
    stack: ['Blender', 'Python', 'HoorayHarness'],
    watch: { kind: 'post', href: '/blog/the-last-vector' },
  },
];

/** The standalone player page of a film that is drawn in the browser. */
export const playerUrl = (animation: Animation) => `/play/${animation.slug}/`;

/** Where a card on the Animations page leads. */
export const watchUrl = (animation: Animation) =>
  animation.watch.kind === 'player' ? `/animations/${animation.slug}` : animation.watch.href;
