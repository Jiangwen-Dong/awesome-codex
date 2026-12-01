import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';

const base = new URL('https://jiangwen-dong.github.io/awesome-codex/');
const pages = new Map([
  ['', 'Codex Internals'],
  ['architecture/', 'Architecture'],
  ['book/one-turn-one-tool-call/', 'One Turn, One Tool Call'],
  ['source-map/', 'Source Map'],
  ['resources/', 'Resources'],
]);

for (const [route, title] of pages) {
  const pageUrl = new URL(route, base);
  const html = readFileSync(`dist/${route}index.html`, 'utf8');
  assert.ok(html.includes(title), `Expected page title at ${pageUrl.pathname}`);
  assert.ok(html.includes(`href="${pageUrl.href}"`), `Expected canonical URL at ${pageUrl.pathname}`);

  for (const match of html.matchAll(/\b(?:href|src)="([^"]+)"/g)) {
    const value = match[1].replaceAll('&amp;', '&');
    const target = new URL(value, pageUrl);
    if (target.origin !== base.origin || value.startsWith('#')) continue;
    assert.ok(target.pathname.startsWith(base.pathname), `Link outside project base from ${route}: ${value}`);
    const relative = decodeURIComponent(target.pathname.slice(base.pathname.length));
    const file = relative.endsWith('/') || !relative ? `${relative}index.html` : relative;
    assert.ok(existsSync(`dist/${file}`), `Broken local target from ${route}: ${value}`);
  }
}

const chapter = readFileSync('dist/book/one-turn-one-tool-call/index.html', 'utf8');
assert.ok(chapter.includes('3d86e43b075adeba2193ec5c22ac92f55afd82e6'), 'Missing pinned source revision');
assert.ok(chapter.includes('function_call_output'), 'Missing tool-result trace');
assert.ok(existsSync('dist/pagefind/pagefind.js'), 'Missing search index');
console.log(`Verified ${pages.size} pages, internal links, project URLs, and search assets.`);
