# Contributing to Awesome Codex

A useful contribution helps someone do a task or check a claim about a coding agent. Small corrections, failing examples and carefully documented negative results are welcome. Use the [roadmap](src/content/docs/roadmap.md) for open questions.

## Choose the right evidence

| Claim | Evidence a reader can inspect |
|---|---|
| The CLI accepts an option. | The client version, relevant help output and official reference for that surface. |
| The runtime sent a tool result. | A captured request with the result item and its call ID, or the exact assertion that checks that request. |
| A turn finished. | A terminal turn event plus the process status. Check individual command outcomes separately. |
| The answer is correct. | A reference calculation, unchanged tests or another independent check of the task result. |
| One agent workflow works more often. | Comparable tasks and settings, a prespecified scoring rule, per-task outcomes and the number of runs. |

State which observations came from **reading code**, **running a check** and **illustrating an idea**. A mock provider chooses its replies in advance. A script that supplies a repaired tool call cannot measure whether an unscripted model would repair the call.

## Propose a chapter

1. Start with one reader question. Give a short example before introducing the Rust types.
2. Follow the input, the state change and the observable result. Keep client events, provider requests and persisted records distinct.
3. Cite the implementation and the assertion near the claims they support. Use a complete commit hash and the smallest useful line range. Include the setup if a platform guard, feature flag or mock changes the interpretation.
4. Give a counterexample that would still pass the assertion. Finish with a question, a worked answer inside `<details>` and an open problem.
5. Add the fixture command to the [Source Map](src/content/docs/source-map.md) and check the [reading order](src/content/docs/book/index.md). Update the [chapter data](src/data/course.mjs), [sidebar groups](astro.config.mjs), neighboring links, [route checks](scripts/check-site.mjs) and [README](README.md) together.

The course currently uses [Codex CLI 0.172.0](https://github.com/openai/codex/tree/3d86e43b075adeba2193ec5c22ac92f55afd82e6/codex-rs). Keep updates to the snapshot explicit. Compare old and new assertions using the [revision checklist](src/content/docs/roadmap.md#updating-the-source-snapshot) and update the expected commit in [the checker](scripts/check-sources.mjs).

## Write a user guide

Give the reader a task, the prerequisites and a result they can verify. State which commands are offline, which start local services and which require a signed-in client. For an example that changes files or settings, use a disposable repository or temporary home. Explain how to inspect the change and clean up any registration.

- Keep small public inputs in [public/labs](public/labs/). Use synthetic data. Do not commit private prompts, transcripts, rollout files, credentials, account identifiers or local configuration.
- Supply a passing case and a deliberate failure. Name the expected error so a broken setup cannot masquerade as the intended failure.
- Put independent checks in [scripts/tests](scripts/tests/). The default suite runs without model credentials, a native Codex binary or a Rust checkout.
- Use relative links between articles and `/awesome-codex/labs/…` for public downloads. Keep existing heading anchors when practical. Add a route and title to [the site check](scripts/check-site.mjs) for each new page.

For a worked example, compare [the patch lesson](src/content/docs/guides/prompt-to-patch.md), [its starter](public/labs/scores/score_mean.py) and [its regression test](scripts/tests/test_labs.py). The published starter contains intentional bugs. Apply the proposed repair in a scratch copy.

## Suggest a resource

Link the original manual, project, paper or test. Explain what question it helps answer and how to apply it to a specific lesson. Identify the relevant surface and version when compatibility matters. Use papers for research context and versioned implementation evidence for claims about Codex. The [Resources page](src/content/docs/resources.md) shows the format.

## Verify your changes

Use Node.js 24, npm, Python 3.9 or later and Git. From the handbook root, install the locked dependencies and run the same checks as CI.

```sh
npm ci
npm test
npm run preview
```

Append `/awesome-codex/` to the printed preview address. Open the edited page from its parent, follow its citations and next-page link, try the example, then search for its title. Check narrow screens and both color themes. For changed interactions, try a keyboard, verify reset behavior and check the static fallback.

| Focus | Command |
|---|---|
| Browser exercise logic, Python checkers, documented repair and MCP example | `npm run check:labs` |
| Pinned source URLs and filter extraction | `npm run check:sources` |
| Actual source ranges and function names in a separate checkout | `npm run check:sources -- /path/to/codex-0.172.0` |
| Rendered pages, links, anchors, navigation and search files | `npm run build && npm run check:site` |

The source checker verifies the revision when the supplied directory is a Git checkout. With an archive, verify its origin separately. The script checks locations and names. Read the assertions yourself. A Cargo command that matched zero tests or printed a skip message is inconclusive.

For changes to a native CLI example, follow the [guide checks and scripted probes](src/content/docs/research.md). Keep the native binary outside the repository. These local checks are separate from CI and can require loopback networking or support for the CLI’s sandbox.

## Describe the result

Include the following information in a pull request or issue. A short account of an unexpected failure is useful when it identifies a reproducible difference.

```text
Reader question and affected page
Steps, fixtures and expected observation
Version, platform and relevant settings
Observed result and checks run
Cases skipped or still unverified
```

Review the diff for incidental changes and private data before sharing it. For a visual change, include a narrow and a wide preview when helpful.
