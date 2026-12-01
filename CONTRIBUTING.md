# Contributing

## Propose a chapter

Follow one implementation path, one upstream test, and one question that the evidence leaves open. Explain enough of the inputs, state changes, and outputs for a reader to trace the mechanism.

- Give the Codex surface, release, and exact commit. Use commit-pinned links to the relevant files and line ranges.
- State whether you inspected the source, ran the upstream test, or reproduced a runtime trace. If you ran a check, record the command, environment, and outcome. Add the upstream test filter to the fixture index in the source map. Cite the specific assertion for the claim it supports.
- Cite papers for research context. Use the implementation and tests for claims about Codex.
- Add completed chapters to the [reading order](src/content/docs/book/index.md) and sidebar in `astro.config.mjs`. Update the [roadmap](src/content/docs/roadmap.md) and source map when the new chapter affects either one.

## Write a user guide

Give readers a task and a way to check the outcome. Cite the official guide for the relevant surface and record the CLI version when checking flags. State whether the outcome came from fixture data or a live run.

## Suggest a resource

Link to the original project, documentation, paper, or test. Explain what a reader can learn from it, mark its relevant Codex surface and whether it is official or community-maintained, and specify the version or date checked when compatibility matters.

## Verify your changes

Run `npm run build` followed by `npm run check:site`. Open the affected page in a local preview and check its navigation and citations.
