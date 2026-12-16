import { defineCollection, z } from 'astro:content';

const blog = defineCollection({
  type: 'content',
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
