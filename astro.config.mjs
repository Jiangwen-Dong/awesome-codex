import { chapters } from './src/data/course.mjs';
import starlight from '@astrojs/starlight';
import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://jiangwen-dong.github.io',
  base: '/awesome-codex',
  trailingSlash: 'always',
  integrations: [
    starlight({
      title: 'Awesome Codex',
      description: 'An independent handbook for the public Codex agent harness.',
      favicon: '/mark.svg',
      disable404Route: true,
      expressiveCode: { defaultProps: { wrap: true } },
      social: [
        { icon: 'github', label: 'GitHub', href: 'https://github.com/Jiangwen-Dong/awesome-codex' },
      ],
      editLink: { baseUrl: 'https://github.com/Jiangwen-Dong/awesome-codex/edit/main/' },
      customCss: ['./src/styles/handbook.css'],
      components: {
        Header: './src/components/HandbookHeader.astro',
        Hero: './src/components/HomeHero.astro',
        PageTitle: './src/components/ArticleTitle.astro',
      },
      sidebar: [
        {
          label: 'Getting Started',
          items: [
            { label: 'Start Here', slug: 'start' },
            { label: 'Your First Session', slug: 'start/first-session' },
          ],
        },
        {
          label: 'User Guide',
          items: [
            { label: 'From Prompt to Patch', slug: 'guides/prompt-to-patch' },
            { label: 'Review a Change', slug: 'guides/code-review' },
            { label: 'Project Instructions', slug: 'guides/project-instructions' },
            { label: 'Tools and Approvals', slug: 'guides/tools-and-approvals' },
            { label: 'Structured Output', slug: 'guides/structured-output' },
            { label: 'Configuration and Skills', slug: 'guides/configuration-and-skills' },
            { label: 'MCP Integration', slug: 'guides/mcp-integration' },
          ],
        },
        {
          label: 'Concepts Course',
          items: [
            { label: 'Course Overview', slug: 'book' },
            { label: 'Architecture', slug: 'architecture' },
            { label: 'Inside a turn', items: chapters.slice(0, 5).map(({ label, slug }) => ({ label, slug })) },
            { label: 'State and delegation', items: chapters.slice(5).map(({ label, slug }) => ({ label, slug })) },
          ],
        },
        {
          label: 'Practice',
          items: [
            { label: 'Tool Call Lab', slug: 'trace-lab' },
            { label: 'Research Lab', slug: 'research' },
          ],
        },
        {
          label: 'Reference',
          items: [
            { label: 'Glossary', slug: 'glossary' },
            { label: 'Source Map', slug: 'source-map' },
            { label: 'Resources', slug: 'resources' },
            { label: 'Roadmap', slug: 'roadmap' },
          ],
        },
      ],
    }),
  ],
});
