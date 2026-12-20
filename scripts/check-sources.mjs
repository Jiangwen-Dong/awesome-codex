import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { existsSync, globSync, readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';

const revision = '3d86e43b075adeba2193ec5c22ac92f55afd82e6';
const release = '0.172.0';
const files = [...globSync('src/content/docs/**/*.{md,mdx}'), 'README.md', 'CONTRIBUTING.md', 'public/labs/README.md'];
const pointers = new Map();
const read = (file) => readFileSync(file, 'utf8');
for (const file of files) {
  const urls = read(file).matchAll(/https:\/\/github\.com\/openai\/codex\/(blob|tree)\/([^\s)"]+)/g);
  for (const [, kind, target] of urls) {
    if (kind === 'tree') {
      assert.equal(target.split('/')[0], revision, `Unexpected source revision in ${file}: ${target}`);
      continue;
    }
    const ref = target.match(/^([a-f0-9]{40})\/(codex-rs\/[^#]+)(?:#L(\d+)(?:-L(\d+))?)?$/);
    assert.ok(ref, `Unpinned or malformed link in ${file}: ${target}`);
    const [, hash, path, start, end = start] = ref;
    assert.equal(hash, revision, `Mixed source revision in ${file}`);
    assert.ok(!path.split('/').includes('..'), `Unexpected source path in ${file}: ${path}`);
    if (start) assert.ok(+start > 0 && +end >= +start, `Bad range: ${target}`);
    pointers.set(target, { path, end, file });
  }
}
assert.ok(pointers.size, 'No source citations found');

const sourceMap = read('src/content/docs/source-map.md');
assert.ok(sourceMap.includes(`--branch rust-v${release} `), 'Check the documented checkout command');
assert.ok(sourceMap.includes(`Expect \`${revision}\``), 'Check the documented checkout commit');
const folders = {
  'codex-core': 'core',
  'codex-exec': 'exec',
  'codex-app-server': 'app-server',
  'codex-memories-extension': 'ext/memories',
};
const filters = new Map();
function addFilter(crate, target, name) {
  assert.ok(folders[crate], `Unknown crate ${crate}`);
  const folder = folders[crate] + (target === '--lib' ? '/src' : '/tests');
  if (filters.has(name)) assert.equal(filters.get(name), folder, `Conflicting test target for ${name}`);
  filters.set(name, folder);
}
for (const [command] of sourceMap.matchAll(/^cargo test .+$/gm)) {
  const match = command.match(/^cargo test --locked -p ([\w-]+) (--test all|--lib) (\w+) -- --nocapture$/);
  assert.ok(match, `Unrecognized command in the Source Map: ${command}`);
  const [, crate, target, name] = match;
  addFilter(crate, target, name);
}
// The first table lists core integration tests. The second lists App Server tests.
const coreTable = sourceMap.split('## Run the upstream fixtures')[1].split('### Run other crates')[0];
const appTable = sourceMap.split('## Run the App Server steering fixture')[1].split('## What the evidence')[0];
for (const [, name] of coreTable.matchAll(/^\| \[.+?\]\([^|]*\) \| \x60(\w+)\x60 \|/gm)) {
  addFilter('codex-core', '--test all', name);
}
for (const [, name] of appTable.matchAll(/^\| \x60(\w+)\x60 \|/gm)) {
  addFilter('codex-app-server', '--test all', name);
}
assert.ok(filters.has('multi_agent_v2_peer_followup_completion_notifies_initiating_turn'));
assert.ok(filters.has('turn_steer_requires_active_turn'));

if (!process.argv[2]) {
  console.log(`Checked ${pointers.size} pinned source URLs. Supply a Codex checkout to check the files and ${filters.size} filters.`);
} else {
  const root = resolve(process.argv[2]);
  const manifest = join(root, 'codex-rs', 'Cargo.toml');
  assert.ok(existsSync(manifest), 'Pass the root of an openai/codex checkout');
  const version = read(manifest).match(/^\[workspace\.package\]\s+version\s*=\s*"([^"]+)"/m)?.[1];
  assert.equal(version, release, 'Unexpected upstream workspace version');
  if (existsSync(join(root, '.git'))) {
    const actual = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8' }).trim();
    assert.equal(actual, revision, 'Wrong upstream revision');
  } else {
    console.warn('No .git directory. Checking files only, verify the archive revision separately.');
  }
  const lengths = new Map();
  for (const { path, end, file } of pointers.values()) {
    if (!lengths.has(path)) {
      const contents = read(join(root, path));
      lengths.set(path, contents.replace(/\n$/, '').split('\n').length);
    }
    if (end) assert.ok(+end <= lengths.get(path), `Out-of-range link from ${file}: ${path}#L${end}`);
  }
  for (const folder of new Set(filters.values())) {
    const cwd = join(root, 'codex-rs', folder);
    const names = new Set();
    for (const path of globSync('**/*.rs', { cwd })) {
      for (const [, name] of read(join(cwd, path)).matchAll(/\bfn\s+(\w+)\s*\(/g)) names.add(name);
    }
    for (const [name, target] of filters) {
      if (target === folder) assert.ok(names.has(name), `No function named ${name} in ${folder}`);
    }
  }
  console.log(`Checked ${pointers.size} citations in ${lengths.size} files and ${filters.size} test names. No Rust tests executed.`);
}
