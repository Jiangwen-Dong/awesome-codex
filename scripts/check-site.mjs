import assert from 'node:assert/strict';
import { existsSync, globSync, readFileSync } from 'node:fs';

const base = new URL('https://jiangwen-dong.github.io/awesome-codex/');
const expectedPages = new Map([
  ['', 'Codex Internals'],
  ['start/', 'Start Here'],
  ['start/first-session/', 'Your First Session'],
  ['guides/project-instructions/', 'Project Instructions'],
  ['guides/tools-and-approvals/', 'Tools and Approvals'],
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
  ['research/', 'Research Lab'],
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

for (const [route, title] of expectedPages) {
  const html = documents.get(`${route}index.html`);
  const heading = html?.match(/<h1\b[^>]*>([^<]*)<\/h1>/)?.[1];
  assert.equal(heading, title, `Unexpected heading at ${route || '/'}`);
}

const anchors = new Map();
for (const [file, html] of documents) {
  anchors.set(file, new Set(Array.from(html.matchAll(/\sid="([^"]+)"/g), (match) => match[1])));
}

for (const [file, html] of documents) {
  const route = file.slice(0, -'index.html'.length);
  const pageUrl = new URL(route, base);
  const canonical = html.match(/<link rel="canonical" href="([^"]+)"/)?.[1];
  assert.equal(canonical, pageUrl.href, `Unexpected canonical URL at ${pageUrl.pathname}`);

  for (const match of html.matchAll(/\s(?:href|src)="([^"]+)"/g)) {
    const value = match[1].replaceAll('&amp;', '&');
    const target = new URL(value, pageUrl);
    if (target.origin !== base.origin) continue;
    assert.ok(target.pathname.startsWith(base.pathname), `Link outside project base from ${route}: ${value}`);
    const relative = decodeURIComponent(target.pathname.slice(base.pathname.length));
    const targetFile = relative.endsWith('/') || !relative ? `${relative}index.html` : relative;
    assert.ok(existsSync(`dist/${targetFile}`), `Broken local target from ${route}: ${value}`);
    if (target.hash && anchors.has(targetFile)) {
      const id = decodeURIComponent(target.hash.slice(1));
      assert.ok(anchors.get(targetFile).has(id), `Missing anchor from ${route}: ${value}`);
    }
  }
}

const homepage = documents.get('index.html');
for (const route of ['book/', 'start/first-session/', 'research/']) {
  assert.ok(homepage.includes('href="/awesome-codex/' + route + '"') || homepage.includes('href="./' + route + '"'),
    'Missing homepage entry point for ' + route);
}

// The overview's checkpoint order and the actual pagination must agree.
const courseRoutes = [...expectedPages.keys()].filter(route => route === 'architecture/' || route.startsWith('book/'));
const course = documents.get('book/index.html');
const checkpointRoutes = Array.from(course.matchAll(/<a\b[^>]*\bhref="([^"]+#(?:check-your-understanding|choose-the-right-check))"/g), match => {
  const url = new URL(match[1], new URL('book/', base));
  return url.pathname.slice(base.pathname.length);
});
assert.deepEqual(checkpointRoutes, courseRoutes.slice(2), 'Unexpected course checkpoint sequence');

for (const [index, route] of courseRoutes.entries()) {
  const html = documents.get(route + 'index.html');
  const links = Array.from(html.matchAll(/<a\b[^>]*>/g), match => match[0]);
  for (const [direction, neighbor] of [['prev', courseRoutes[index - 1]], ['next', courseRoutes[index + 1]]]) {
    const actual = links.filter(link => link.includes(`rel="${direction}"`))
      .map(link => new URL(link.match(/\bhref="([^"]+)"/)[1], new URL(route, base)).href);
    assert.deepEqual(actual, neighbor ? [new URL(neighbor, base).href] : [], `Unexpected ${direction} link at ${route}`);
  }
}

const notFound = readFileSync('dist/404.html', 'utf8');
assert.ok(notFound.includes('Page not found'), 'Missing custom 404');
assert.ok(notFound.includes('href="/awesome-codex/book/"'), 'Missing 404 recovery link');
assert.ok(!/<figure\b[^>]*\bturn-trace\b/.test(notFound), 'Unexpected homepage trace on the 404 page');

const toolChapter = documents.get('book/one-turn-one-tool-call/index.html');
assert.ok(toolChapter.includes('3d86e43b075adeba2193ec5c22ac92f55afd82e6'), 'Missing pinned source revision');
assert.ok(toolChapter.includes('function_call_output'), 'Missing tool-result trace');
assert.ok(existsSync('dist/pagefind/pagefind.js'), 'Missing search index');
console.log(`Verified ${documents.size} pages, internal links and anchors, project URLs, and search assets.`);
