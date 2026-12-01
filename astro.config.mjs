import starlight from '@astrojs/starlight';
import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://jiangwen-dong.github.io',
  base: '/awesome-codex',
  trailingSlash: 'always',
  integrations: [
    starlight({
      title: 'Codex Internals',
      description: 'An independent handbook for the public Codex agent harness.',
      favicon: '/favicon.png',
      social: [
        { icon: 'github', label: 'GitHub', href: 'https://github.com/Jiangwen-Dong/awesome-codex' },
      ],
      editLink: { baseUrl: 'https://github.com/Jiangwen-Dong/awesome-codex/edit/main/' },
      customCss: ['./src/styles/handbook.css'],
      sidebar: [
        { label: 'Architecture', slug: 'architecture' },
        {
          label: 'The book',
          items: [
            { label: 'Reading Order', slug: 'book' },
            { label: 'One Turn, One Tool Call', slug: 'book/one-turn-one-tool-call' },
            { label: 'Context Compaction and Resume', slug: 'book/context-compaction-and-resume' },
          ],
        },
        { label: 'Source Map', slug: 'source-map' },
        { label: 'Resources', slug: 'resources' },
        { label: 'Roadmap', slug: 'roadmap' },
      ],
    }),
  ],
});
