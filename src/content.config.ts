import { defineCollection, z } from 'astro:content';
import { glob } from 'astro/loaders';

const blog = defineCollection({
  // One entry per file in src/content/blog; its id is the file name without the extension.
  loader: glob({ pattern: '**/*.{md,mdx}', base: './src/content/blog' }),
  schema: z.object({
    title: z.string(),
    date: z.date(),
    categories: z.array(z.string()).optional(),
    description: z.string().optional(),
    // Picture for link previews: a path under public/, ideally 1200x630.
    image: z.string().startsWith('/').optional(),
    imageAlt: z.string().optional(),
  }),
});

export const collections = { blog };
