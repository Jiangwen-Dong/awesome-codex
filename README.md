# Awesome Codex

**Codex Internals** is an independent handbook for readers who want to understand how the public Codex agent harness works. It follows real code paths, shows what the upstream tests check, and links to the exact source revision.

- [Get started](https://jiangwen-dong.github.io/awesome-codex/start/) · Run a small CLI task and verify the result.
- [Read the concepts course](https://jiangwen-dong.github.io/awesome-codex/book/) · Follow model input, tool calls and failures, context compaction, and subagent handoffs through the runtime.
- [Use the CLI guides](https://jiangwen-dong.github.io/awesome-codex/guides/configuration-and-skills/) · Try project configuration, skills, and a local MCP tool.
- [Explore the architecture](https://jiangwen-dong.github.io/awesome-codex/architecture/) · See how the main runtime components fit together.
- [Find the source](https://jiangwen-dong.github.io/awesome-codex/source-map/) · Go directly to a file or function.
- [Browse resources](src/content/docs/resources.md) · Read an annotated list of official references, tests, and papers.
- [Roadmap](https://jiangwen-dong.github.io/awesome-codex/roadmap/) · See the documentation plan, upcoming pages, and how to verify them.

The first source snapshot is [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). The Markdown in `src/content/docs/` is the source for the GitHub Pages site.

## Local development

With Node.js 24 and npm installed:

```sh
npm ci
npm run dev
```

To verify a production build:

```sh
npm run build
npm run check:site
```

See [the contribution guide](CONTRIBUTING.md) for chapter structure, evidence, and resource submissions.
