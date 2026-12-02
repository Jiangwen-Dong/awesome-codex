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
      components: { Hero: './src/components/HomeHero.astro' },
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
            { label: 'Project Instructions', slug: 'guides/project-instructions' },
            { label: 'Tools and Approvals', slug: 'guides/tools-and-approvals' },
            { label: 'Configuration and Skills', slug: 'guides/configuration-and-skills' },
            { label: 'MCP Integration', slug: 'guides/mcp-integration' },
          ],
        },
        {
          label: 'Concepts Course',
          items: [
            { label: 'Course Overview', slug: 'book' },
            { label: 'Architecture', slug: 'architecture' },
            {
              label: 'Inside a turn',
              items: [
                { label: 'One Turn, One Tool Call', slug: 'book/one-turn-one-tool-call' },
                { label: 'Prompt Construction', slug: 'book/prompt-construction-and-tool-declarations' },
                { label: 'Model Requests and Streaming', slug: 'book/model-requests-and-streaming' },
                { label: 'Tool Failures and Continuation', slug: 'book/tool-failures-and-continuation' },
                { label: 'Steering an Active Turn', slug: 'book/steering-an-active-turn' },
              ],
            },
            {
              label: 'State and delegation',
              items: [
                { label: 'Context Compaction and Resume', slug: 'book/context-compaction-and-resume' },
                { label: 'Session History and Memory', slug: 'book/session-history-and-memory' },
                { label: 'Subagent Handoffs', slug: 'book/subagent-handoffs' },
              ],
            },
          ],
        },
        {
          label: 'Reference',
          items: [
            { label: 'Source Map', slug: 'source-map' },
            { label: 'Research Lab', slug: 'research' },
            { label: 'Resources', slug: 'resources' },
            { label: 'Roadmap', slug: 'roadmap' },
          ],
        },
      ],
    }),
  ],
});
