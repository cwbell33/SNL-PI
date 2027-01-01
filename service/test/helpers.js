// A small, complete copy of the system for tests: the three services running in Cloudflare's own local
// runtime, a sign-in that works like Access's, a stand-in for GitHub backed by a real Git repository, and
// the library's real checks (tools/intake.py).
import { execFile, execFileSync } from 'node:child_process';
import { createServer } from 'node:http';
import { generateKeyPairSync } from 'node:crypto';
import { cpSync, mkdtempSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';
import { createRequire } from 'node:module';
import { exportJWK, generateKeyPair, jwtVerify, SignJWT } from 'jose';
import { modernKey } from '../src/github.js';
import { lock } from '../src/vault.js';

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = join(here, '..', '..');
const fromWrangler = createRequire(createRequire(import.meta.url).resolve('wrangler'));
const { Miniflare, convertV4MiniflareOptions } = fromWrangler('miniflare');
const { build } = fromWrangler('esbuild');
const run = promisify(execFile);

export const WEBSITE = 'https://library.test';
const UNSIGNED = '| c | s | p1 | TODO | TODO |';

export function question({ owner = 'ann', title = 'Parking', cleaned = 'TODO', source = UNSIGNED } = {}) {
  const sections = ['Scope', 'Local relevance', 'Existing work', 'Evidence that would answer it'].map((n) => `## ${n}\n\ntext\n\n`).join('');
  return `---\ntitle: ${title}\ntype: question\nstatus: internal\nowner: ${owner}\nhuman_cleaned_by: ${cleaned}\npriority: housing\nqueue: foundational\n---\n${sections}`
    + `## Sources\n\n| Claim | Source | Locator | Retrieved | Opened by |\n| --- | --- | --- | --- | --- |\n${source}\n`;
}

function listen(handler) {
  return new Promise((resolve) => {
    const server = createServer(async (request, response) => {
      const chunks = [];
      for await (const chunk of request) chunks.push(chunk);
      try {
        const { status = 200, body = '', type = 'application/json' } = await handler(request, Buffer.concat(chunks));
        response.writeHead(status, { 'Content-Type': type });
        response.end(Buffer.isBuffer(body) || typeof body === 'string' ? body : JSON.stringify(body));
      } catch (error) {
        response.writeHead(500);
        response.end(String(error.stack));
      }
    });
    server.unref(); // a failed test must not leave the run hanging
    server.listen(0, '127.0.0.1', () => resolve({ server, url: `http://127.0.0.1:${server.address().port}` }));
  });
}

/** The parts of GitHub the service uses, answered from a real repository. */
function fakeGitHub(origin, appKey, seen, broken, hub) {
  const git = (args, input) => execFileSync('git', args, { cwd: origin, input, maxBuffer: 1 << 28, stdio: ['pipe', 'pipe', 'ignore'] });
  const name = (args, input) => git(args, input).toString().trim();
  return async (request, raw) => {
    const url = new URL(request.url, 'http://x');
    const bearer = (request.headers.authorization || '').replace('Bearer ', '');
    seen.push(`${request.method} ${url.pathname}`);
    if (url.pathname === `/app-manifests/${hub.code}/conversions` && request.method === 'POST' && !bearer) {
      hub.code = null; // works once
      return { status: 201, body: { id: 42, slug: 'org-library', owner: { login: hub.owner }, pem: hub.pem, client_secret: 'unused', webhook_secret: null } };
    }
    if (url.pathname === '/app/installations') {
      await jwtVerify(bearer, appKey, { issuer: '42', algorithms: ['RS256'] });
      const other = { id: 5, account: { login: 'someone-else' }, permissions: {} };
      return { body: hub.installed ? [other, { id: 77, account: { login: 'org' }, permissions: hub.permissions }] : [other] };
    }
    if (url.pathname === '/installation/repositories' && bearer === 'example-pass') return { body: { total_count: hub.repositories.length, repositories: hub.repositories.slice(0, 1) } };
    if (url.pathname === '/app/installations/77/access_tokens') {
      const { payload } = await jwtVerify(bearer, appKey, { issuer: '42', algorithms: ['RS256'] });
      if (payload.exp - payload.iat > 600) return { status: 401 };
      const asked = raw.length ? JSON.parse(raw) : null; // only the first look asks for everything it may open
      if (asked && JSON.stringify(asked) !== JSON.stringify({ repository_ids: [9], permissions: { contents: 'write' } })) return { status: 422 };
      return { status: 201, body: { token: 'example-pass', expires_at: new Date(Date.now() + 3600e3).toISOString(), ...(asked ? { repositories: hub.repositories } : {}) } };
    }
    if (bearer !== 'example-pass') return { status: 401 };
    const path = url.pathname.replace(`/repos/${hub.repositories[0]?.full_name}`, '');
    const input = raw.length ? JSON.parse(raw) : null;
    if (request.method === 'GET' && path === '/git/trees/main') {
      if (broken.has('listing')) return { status: 500, body: {} };
      const tree = name(['ls-tree', '-r', '-l', 'main']).split('\n').map((line) => {
        const [info, file] = line.split('\t');
        const [mode, type, sha, size] = info.split(/\s+/);
        return { path: file, mode, type, sha, size: Number(size) };
      });
      return { body: { tree, truncated: false } };
    }
    let match = /^\/git\/blobs\/([0-9a-f]{40})$/.exec(path);
    if (request.method === 'GET' && match) return { body: git(['cat-file', 'blob', match[1]]), type: 'application/octet-stream' };
    if (request.method === 'POST' && path === '/git/blobs') {
      return { status: 201, body: { sha: name(['hash-object', '-w', '--stdin'], Buffer.from(input.content, 'base64')) } };
    }
    if (request.method === 'POST' && path === '/git/trees') {
      const inside = [], top = [];
      for (const item of input.tree) {
        const sha = item.sha || name(['hash-object', '-w', '--stdin'], Buffer.from(item.content));
        (item.path.startsWith('files/') ? inside : top).push(`100644 blob ${sha}\t${item.path.replace('files/', '')}\n`);
      }
      if (inside.length) top.push(`040000 tree ${name(['mktree'], inside.join(''))}\tfiles\n`);
      return { status: 201, body: { sha: name(['mktree'], top.join('')) } };
    }
    if (request.method === 'POST' && path === '/git/commits') {
      return { status: 201, body: { sha: name(['-c', 'user.name=t', '-c', 'user.email=t@example.org', 'commit-tree', input.tree, '-m', input.message]) } };
    }
    if (request.method === 'POST' && path === '/git/refs') {
      git(['update-ref', input.ref, input.sha]);
      if (broken.has('answer')) return { status: 500, body: {} }; // it arrived, but the answer got lost
      return { status: 201, body: {} };
    }
    if (request.method === 'GET' && path === '/contents/governance/contributors.json') return hub.holdsLibrary ? { body: {} } : { status: 404, body: {} };
    if (request.method === 'GET' && path === '/contents/result.json') {
      try {
        return { body: git(['show', `${url.searchParams.get('ref')}:result.json`], undefined), type: 'application/json' };
      } catch { return { status: 404, body: {} }; }
    }
    if (request.method === 'POST' && path === '/dispatches') return { status: broken.has('dispatches') || input.event_type !== 'change' ? 500 : 204 };
    match = /^\/git\/refs\/(heads\/(?:result|change)\/[a-z0-9]+)$/.exec(path);
    if (request.method === 'DELETE' && match) {
      if (!name(['for-each-ref', `refs/${match[1]}`])) return { status: 422, body: {} };
      git(['update-ref', '-d', `refs/${match[1]}`]);
      return { status: 204 };
    }
    return { status: 404, body: { message: `not part of the test: ${request.method} ${path}` } };
  };
}

/** 'site' serves a built website, and 'library' starts from a copy of a real library instead of a tiny one. */
export async function start({ access = true, connected = true, site = null, library: real = null } = {}) {
  const folder = mkdtempSync(join(tmpdir(), 'snl-service-'));
  const origin = join(folder, 'origin.git'), copy = join(folder, 'copy');
  const git = (cwd, ...args) => execFileSync('git', ['-c', 'user.name=t', '-c', 'user.email=t@example.org', ...args], { cwd, stdio: ['ignore', 'pipe', 'ignore'] }).toString();
  let door;
  const python = (code) => run('python3', ['-c', `import sys; sys.path.insert(0, ${JSON.stringify(join(repoRoot, 'tools'))})\n${code}`], { cwd: copy, maxBuffer: 1 << 26, env: { ...process.env, TRANSFER_URL: door?.url ?? '', no_proxy: '127.0.0.1' } });

  // The library, as it is on GitHub
  git(folder, 'init', '-q', '--bare', '-b', 'main', origin);
  git(folder, 'clone', '-q', origin, copy);
  git(copy, 'checkout', '-q', '-b', 'main');
  const put = (name, content) => {
    mkdirSync(dirname(join(copy, name)), { recursive: true });
    writeFileSync(join(copy, name), content);
  };
  put('governance/contributors.json', JSON.stringify({
    _levels: 'member | trusted | maintainer',
    contributors: [
      { handle: 'ann', name: 'Ann', level: 'member', topics: [], reviews: [] },
      { handle: 'bo', name: 'Bo', level: 'member', topics: [], reviews: [] },
      { handle: 'max', name: 'Max', level: 'maintainer', topics: [], reviews: ['data', 'claims'] },
      { handle: 'mia', name: 'Mia', level: 'maintainer', topics: [], reviews: ['data', 'claims'] },
      { handle: 'olduser', name: 'Not on the list', level: 'maintainer', topics: [], reviews: [] },
    ],
  }));
  for (const name of ['AGENTS.md', 'CONTRIBUTING.md', 'governance/data-policy.md', 'glossary.md']) put(name, `# ${name}\n`);
  put('tools/secret-plan.py', 'print(1)\n');
  if (real) {
    for (const name of ['library', 'templates', 'approved', 'publications', 'glossary.md', 'GET-INVOLVED.md']) cpSync(join(real, name), join(copy, name), { recursive: true });
  }
  put('library/questions/old/README.md', question({ title: 'Old', cleaned: 'ann', source: '| c | s | p1 | 2026-12-04 | ann |' }));
  await python('import snl, pathlib; r = pathlib.Path("."); snl.write(r / "INDEX.md", snl.index_text(r.resolve()))');
  git(copy, 'add', '-A');
  git(copy, 'commit', '-q', '-m', 'Start');
  git(copy, 'push', '-q', 'origin', 'main');

  // GitHub's key, in the older wrapping GitHub really uses
  const app = generateKeyPairSync('rsa', { modulusLength: 2048 });
  const seen = [], accessCalls = [], broken = new Set();
  // What GitHub knows about the connection. Tests change this to see what is refused.
  const hub = {
    code: 'a-one-time-code', pem: app.privateKey.export({ type: 'pkcs1', format: 'pem' }), owner: 'Org', permissions: { contents: 'write', metadata: 'read' },
    repositories: [{ id: 9, full_name: 'org/library', private: true }], installed: true, holdsLibrary: true,
  };
  const github = await listen(fakeGitHub(origin, app.publicKey, seen, broken, hub));
  const signInList = { include: [] };
  const cloudflare = await listen(async (request, raw) => {
    if (broken.has('access')) return { status: 500, body: { success: false } };
    if (request.method === 'GET') return { body: { success: true, result: signInList } };
    if (request.method === 'PUT') signInList.include = JSON.parse(raw).include;
    accessCalls.push({ call: `${request.method} ${request.url}`, body: JSON.parse(raw) });
    return { body: { success: true } };
  });

  // Access: signs the notes that say who someone is
  const signer = await generateKeyPair('RS256'), stranger = await generateKeyPair('RS256');
  const jwk = { ...(await exportJWK(signer.publicKey)), kid: 'k1', alg: 'RS256', use: 'sig' };
  const team = await listen(async () => ({ body: { keys: [jwk] } }));
  const note = (email, { audience = 'website', issuer = team.url, key = signer.privateKey, expires = '10m', claims = {} } = {}) => new SignJWT({ ...(email ? { email } : {}), ...claims })
    .setProtectedHeader({ alg: 'RS256', kid: 'k1' }).setIssuer(issuer).setAudience(audience).setIssuedAt().setExpirationTime(expires).sign(key);

  const bundle = async (name) => (await build({
    entryPoints: [join(here, '..', 'src', `${name}.js`)], bundle: true, format: 'esm', write: false, platform: 'browser',
    conditions: ['workerd', 'worker', 'browser'], target: 'es2024', logLevel: 'error',
  })).outputFiles[0].text;
  const shared = {
    modules: true, compatibilityDate: '2026-12-01', d1Databases: { DB: 'members' },
  };
  const settings = {
    ACCESS_TEAM: team.url, GITHUB_API: github.url, LOCK_KEY: Buffer.alloc(32, 7).toString('base64'),
    ...(access ? { CF_API: cloudflare.url, CF_ACCOUNT_ID: 'acct', ACCESS_GROUP_ID: 'grp', ACCESS_API_TOKEN: 'example' } : {}),
  };
  const pages = { '/index.html': ['<h1>Library</h1>', 'text/html'], '/files/x/drawing.svg': ['<svg xmlns="http://www.w3.org/2000/svg"><script>steal()</script></svg>', 'image/svg+xml'], '/files/x/app/index.html': ['<script>steal()</script>', 'text/html'] };
  const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript', css: 'text/css', png: 'image/png', svg: 'image/svg+xml', json: 'application/json', webmanifest: 'application/manifest+json' };
  const assets = (request) => {
    const { pathname } = new URL(request.url);
    if (site) {
      try {
        return new Response(readFileSync(join(site, decodeURIComponent(pathname))), { headers: { 'Content-Type': TYPES[pathname.split('.').pop()] || 'text/plain' } });
      } catch { return new Response('not here', { status: 404 }); }
    }
    return pages[pathname] ? new Response(pages[pathname][0], { headers: { 'Content-Type': pages[pathname][1] } }) : new Response(`asked for ${pathname}`, { status: 404 });
  };
  const [library, assistant, transfer, interactive] = await Promise.all(['library', 'assistant', 'transfer', 'pages'].map(bundle));
  const flare = new Miniflare(convertV4MiniflareOptions({
    host: '127.0.0.1', port: 0,
    workers: [
      {
        ...shared, name: 'library', script: library, bindings: { ...settings, ACCESS_AUD: 'website', ASSISTANT_URL: 'https://assistant.test/mcp', PAGES_URL: 'https://pages.test' }, routes: ['library.test/*'],
        serviceBindings: {
          ASSETS: assets,
        },
      },
      { ...shared, name: 'pages', script: interactive, bindings: { ...settings, ACCESS_AUD: 'pages' }, routes: ['pages.test/*'], serviceBindings: { ASSETS: assets } },
      {
        ...shared, name: 'assistant', script: assistant, bindings: { ...settings, ACCESS_AUD: 'assistant', TRANSFER_URL: 'https://transfer.test' },
        routes: ['assistant.test/*'], kvNamespaces: { TRANSFERS: 'transfers' },
        serviceBindings: {
          CATALOG: () => Response.json([
            { path: 'library/questions/old', title: 'Old', kind: 'question', topic: 'housing', owner: 'ann', summary: 'About parking minimums', words: 'garage' },
          ]),
        },
      },
      { modules: true, compatibilityDate: '2026-12-01', name: 'transfer', script: transfer, routes: ['transfer.test/*'], kvNamespaces: { TRANSFERS: 'transfers' } },
    ],
  }));
  door = await listen(async (request) => {
    const response = await flare.dispatchFetch(`https://transfer.test${request.url}`);
    return { status: response.status, body: Buffer.from(await response.arrayBuffer()), type: 'application/octet-stream' };
  });
  const db = await flare.getD1Database('DB', 'library');
  for (const layout of readdirSync(join(here, '..', 'migrations')).sort()) {
    for (const statement of readFileSync(join(here, '..', 'migrations', layout), 'utf8').replace(/--.*$/gm, '').split(';')) {
      if (statement.trim()) await db.prepare(statement).run();
    }
  }
  if (connected) {
    await db.prepare(`INSERT INTO connection (id, organization, asked_by, asked_at, app_id, app_slug, locked_key, installation_id, repo, repo_id, connected_at)
      VALUES (1, 'org', 'id-max', '2026-01-01', '42', 'org-library', ?1, '77', 'org/library', 9, '2026-01-01')`).bind(await lock(settings, modernKey(hub.pem))).run();
  }
  const member = (id, level, status = 'active', handle = id) => db.prepare(
    "INSERT INTO members (id, email, handle, name, level, status, met, created_at, joined_at) VALUES (?1, ?2, ?3, ?3, ?4, ?5, 'in person', '2026-01-01T00:00:00Z', ?6)")
    .bind(`id-${id}`, `${id}@example.org`, handle, level, status, status === 'invited' ? null : '2026-01-01T00:00:00Z').run();
  await member('ann', 'contributor');
  await member('bo', 'contributor');
  await member('max', 'admin');
  await member('mia', 'admin');
  await member('gone', 'contributor', 'removed');
  await member('later', 'contributor', 'waiting', null);
  await member('newbie', 'contributor', 'invited', null);

  const ask = async (url, init = {}) => {
    const response = await flare.dispatchFetch(url, { redirect: 'manual', ...init });
    const text = await response.text();
    let data = text;
    try { data = JSON.parse(text); } catch { /* a page */ }
    return { status: response.status, data, headers: response.headers };
  };
  return {
    ask, note, db, seen, broken, accessCalls, signInList, hub, flare, stranger, team, folder,
    /** A request from the website, as this person's browser would send it. */
    async web(who, path, input, extra = {}) {
      return ask(`${WEBSITE}${path}`, {
        method: input ? 'POST' : 'GET', body: input ? JSON.stringify(input) : undefined,
        headers: {
          ...(who ? { 'Cf-Access-Jwt-Assertion': await note(`${who}@example.org`) } : {}),
          ...(input ? { 'Content-Type': 'application/json', Origin: WEBSITE, 'Sec-Fetch-Site': 'same-origin' } : {}), ...extra,
        },
      });
    },
    /** Let the library's real checks take whatever is waiting. */
    async checks() {
      return (await python('import intake; intake.process(".")')).stdout;
    },
    now(path) {
      try { return execFileSync('git', ['show', `main:${path}`], { cwd: origin, stdio: ['ignore', 'pipe', 'ignore'] }).toString(); } catch { return null; }
    },
    branches: () => execFileSync('git', ['for-each-ref', '--format=%(refname:strip=2)'], { cwd: origin }).toString().trim().split('\n'),
    async stop() {
      await flare.dispose();
      for (const { server } of [github, team, cloudflare, door]) server.close();
      rmSync(folder, { recursive: true, force: true });
    },
  };
}
