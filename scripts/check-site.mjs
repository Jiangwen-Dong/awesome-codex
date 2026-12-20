import assert from 'node:assert/strict';
import { existsSync, globSync, readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { chapters } from '../src/data/course.mjs';

const base = new URL('https://jiangwen-dong.github.io/awesome-codex/');
const expectedPages = new Map([
  ['', 'Codex Internals'],
  ['start/', 'Start Here'],
  ['start/first-session/', 'Your First Session'],
  ['guides/prompt-to-patch/', 'From Prompt to Patch'],
  ['guides/code-review/', 'Review a Change'],
  ['guides/project-instructions/', 'Project Instructions'],
  ['guides/tools-and-approvals/', 'Tools and Approvals'],
  ['guides/structured-output/', 'Structured Output'],
  ['guides/configuration-and-skills/', 'Configuration and Skills'],
  ['guides/mcp-integration/', 'MCP Integration'],
  ['book/', 'Concepts Course'],
  ['architecture/', 'Architecture'],
  ['book/one-turn-one-tool-call/', 'One Turn, One Tool Call'],
  ['book/prompt-construction-and-tool-declarations/', 'Prompt Construction and Tool Declarations'],
  ['book/model-requests-and-streaming/', 'Model Requests and Streaming'],
  ['book/tool-failures-and-continuation/', 'Tool Failures and Continuation'],
  ['book/steering-an-active-turn/', 'Steering an Active Turn'],
  ['book/context-compaction-and-resume/', 'Context Compaction and Resume'],
  ['book/session-history-and-memory/', 'Session History and Memory'],
  ['book/subagent-handoffs/', 'Subagent Handoffs'],
  ['trace-lab/', 'Tool Call Lab'],
  ['research/', 'Research Lab'],
  ['glossary/', 'Glossary'],
  ['source-map/', 'Source Map'],
  ['resources/', 'Resources'],
  ['roadmap/', 'Roadmap'],
]);

const documents = new Map(
  globSync('**/index.html', { cwd: 'dist' }).map((file) => [
    file,
    readFileSync(`dist/${file}`, 'utf8'),
  ]),
);

assert.equal(documents.size, expectedPages.size, 'Update the route list when adding a page');
for (const [route, title] of expectedPages) {
  const html = documents.get(`${route}index.html`);
  assert.ok(html, `Missing route: ${route}`);
  const headings = Array.from(html.matchAll(/<h1\b[^>]*>(.*?)<\/h1>/gs), m => m[1].replace(/<[^>]+>/g, '').trim());
  assert.deepEqual(headings, [title], `Unexpected heading at ${route || '/'}`);
  assert.ok(html.includes(`<title>${title} | Awesome Codex</title>`), `Unexpected browser title at ${route}`);
  assert.match(html, /<meta name="description" content="[^"]+"/, `Missing description at ${route}`);
}

const anchors = new Map();
const notFound = readFileSync('dist/404.html', 'utf8');
const rendered = new Map([...documents, ['404.html', notFound]]);
for (const [file, html] of rendered) {
  const ids = Array.from(html.matchAll(/\sid="([^"]+)"/g), (match) => match[1]);
  assert.equal(ids.length, new Set(ids).size, `Duplicate id in ${file}`);
  anchors.set(file, new Set(ids));
}

function checkTarget(target, from) {
  if (target.origin === 'https://github.com') {
    const file = target.pathname.match(/^\/Jiangwen-Dong\/awesome-codex\/(?:edit|blob)\/main\/(.+)$/)?.[1];
    if (file) assert.ok(existsSync(decodeURIComponent(file)), `Missing repository file from ${from}: ${file}`);
    return;
  }
  if (target.origin !== base.origin) return;
  assert.ok(target.pathname.startsWith(base.pathname), `Link outside project base from ${from}: ${target}`);
  const relative = decodeURIComponent(target.pathname.slice(base.pathname.length));
  const targetFile = relative.endsWith('/') || !relative ? `${relative}index.html` : relative;
  assert.ok(existsSync(`dist/${targetFile}`), `Broken local target from ${from}: ${target}`);
  if (target.hash && anchors.has(targetFile)) {
    const id = decodeURIComponent(target.hash.slice(1));
    assert.ok(anchors.get(targetFile).has(id), `Missing anchor from ${from}: ${target}`);
  }
}

for (const [file, html] of rendered) {
  const route = file.replace(/index\.html$/, '');
  const pageUrl = new URL(route, base);
  const canonical = html.match(/<link rel="canonical" href="([^"]+)"/)?.[1];
  assert.equal(canonical, pageUrl.href, `Unexpected canonical URL at ${pageUrl.pathname}`);

  for (const match of html.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
    const value = match[1].replaceAll('&amp;', '&');
    checkTarget(new URL(value, pageUrl), file);
  }
}

// GitHub readers use both published URLs and paths relative to the repository.
for (const file of ['README.md', 'CONTRIBUTING.md', 'public/labs/README.md']) {
  const markdown = readFileSync(file, 'utf8');
  for (const [, link, image] of markdown.matchAll(/\]\(([^)\s]+)\)|<img\b[^>]*\bsrc="([^"]+)"/g)) {
    const value = link ?? image;
    if (value.startsWith('https://')) {
      checkTarget(new URL(value), file);
      continue;
    }
    const [relative, hash] = value.split('#');
    const path = join(dirname(file), relative).replaceAll('\\', '/');
    assert.ok(existsSync(path), `Missing file from ${file}: ${value}`);
    if (hash && path.startsWith('src/content/docs/')) {
      const slug = path.slice('src/content/docs/'.length).replace(/(?:^|\/)index\.mdx?$/, '').replace(/\.mdx?$/, '');
      checkTarget(new URL((slug ? slug + '/' : '') + '#' + hash, base), file);
    }
  }
}

const homepage = documents.get('index.html');
for (const route of ['book/', 'start/first-session/', 'research/', 'glossary/', 'trace-lab/', ...chapters.map(({ slug }) => slug + '/')]) {
  assert.ok(homepage.includes('href="/awesome-codex/' + route + '"') || homepage.includes('href="./' + route + '"'),
    'Missing homepage entry point for ' + route);
}

// The overview's checkpoint order and the actual pagination must agree.
const courseRoutes = [...expectedPages.keys()].filter(route => route === 'architecture/' || route.startsWith('book/'));
assert.deepEqual(courseRoutes.slice(2), chapters.map(({ slug }) => slug + '/'), 'Course navigation is out of order');
const course = documents.get('book/index.html');
const checkpointRoutes = Array.from(course.matchAll(/<a\b[^>]*\bhref="([^"]+#(?:check-your-understanding|choose-the-right-check))"/g), match => {
  const url = new URL(match[1], new URL('book/', base));
  return url.pathname.slice(base.pathname.length);
});
assert.deepEqual(checkpointRoutes, courseRoutes.slice(2), 'Unexpected course checkpoint sequence');

for (const [index, route] of courseRoutes.entries()) {
  const html = documents.get(route + 'index.html');
  const links = Array.from(html.matchAll(/<a\b[^>]*>/g), match => match[0]);
  if (index >= 2) {
    const current = links.filter(link => link.includes('aria-label="Chapter ') && link.includes('aria-current="page"'));
    assert.equal(current.length, 1, `Expected one current chapter in ${route}`);
    assert.ok(current[0].includes(`href="${base.pathname}${route}"`), `Incorrect chapter marked at ${route}`);
    assert.match(html, /id="check-your-understanding"[\s\S]*?<details>\s*<summary>Compare your answer/, `Missing checkpoint in ${route}`);
  }
  for (const [direction, neighbor] of [['prev', courseRoutes[index - 1]], ['next', courseRoutes[index + 1]]]) {
    const actual = links.filter(link => link.includes(`rel="${direction}"`))
      .map(link => new URL(link.match(/\bhref="([^"]+)"/)[1], new URL(route, base)).href);
    assert.deepEqual(actual, neighbor ? [new URL(neighbor, base).href] : [], `Unexpected ${direction} link at ${route}`);
  }
}

assert.ok(notFound.includes('Page not found'), 'Missing custom 404');
assert.ok(notFound.includes('name="robots" content="noindex"'), '404 page should not be indexed');
assert.ok(notFound.includes('href="/awesome-codex/book/"'), 'Missing 404 recovery link');
assert.ok(!notFound.includes('id="stack-title"'), 'Unexpected homepage graphic on the 404 page');
assert.ok(homepage.includes('id="stack-title"'), 'Missing homepage illustration');
assert.ok(documents.get('trace-lab/index.html').includes('One matching result'), 'Missing static lab example');

const toolChapter = documents.get('book/one-turn-one-tool-call/index.html');
assert.ok(toolChapter.includes('3d86e43b075adeba2193ec5c22ac92f55afd82e6'), 'Missing pinned source revision');
assert.ok(toolChapter.includes('function_call_output'), 'Missing tool-result trace');
assert.ok(existsSync('dist/pagefind/pagefind.js'), 'Missing search index');
const search = JSON.parse(readFileSync('dist/pagefind/pagefind-entry.json', 'utf8'));
assert.equal(search.languages.en.page_count, documents.size, 'Unexpected number of pages in search');
console.log(`Verified ${documents.size} pages, 404, README and contribution links, anchors, course order and search index.`);
