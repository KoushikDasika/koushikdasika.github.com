import type { APIRoute } from 'astro';
import { gameManifest, games, type Game } from '@/lib/games';

// One per game that has an icon set: /games/<slug>/manifest.webmanifest.
export function getStaticPaths() {
  return games.filter((game) => game.icon).map((game) => ({ params: { slug: game.slug }, props: { game } }));
}

export const GET: APIRoute = ({ props }) =>
  new Response(JSON.stringify(gameManifest(props.game as Game), null, 2), {
    headers: { 'Content-Type': 'application/manifest+json' },
  });
