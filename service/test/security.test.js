// Break-in attempts: a stranger, a removed member, an ordinary member, another website, and an assistant.
import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { question, start, WEBSITE } from './helpers.js';

let s;
before(async () => { s = await start(); });
after(() => s.stop());

const refused = (response, status, words) => {
  assert.equal(response.status, status, JSON.stringify(response.data));
  if (words) assert.match(response.data.error, words);
};

test('nobody gets in without a valid sign-in, on any page or request', async () => {
  const bad = {
    none: {},
    nonsense: { 'Cf-Access-Jwt-Assertion': 'x.y.z' },
    'signed by someone else': { 'Cf-Access-Jwt-Assertion': await s.note('max@example.org', { key: s.stranger.privateKey }) },
    expired: { 'Cf-Access-Jwt-Assertion': await s.note('max@example.org', { expires: '-1m' }) },
    'made for something else': { 'Cf-Access-Jwt-Assertion': await s.note('max@example.org', { audience: 'other' }) },
    'made for the assistant connection': { 'Cf-Access-Jwt-Assertion': await s.note('max@example.org', { audience: 'assistant' }) },
    'from another sign-in service': { 'Cf-Access-Jwt-Assertion': await s.note('max@example.org', { issuer: 'https://evil.example' }) },
    'without a person': { 'Cf-Access-Jwt-Assertion': await s.note(null, { claims: { common_name: 'robot' } }) },
    'only a plain email header': { 'Cf-Access-Authenticated-User-Email': 'max@example.org' },
    unsigned: { 'Cf-Access-Jwt-Assertion': `${btoa('{"alg":"none"}')}.${btoa(JSON.stringify({ email: 'max@example.org', aud: 'website', iss: s.team.url, exp: 9999999999 }))}.` },
  };
  for (const [name, headers] of Object.entries(bad)) {
    for (const path of ['/', '/index.html', '/files/x/app/index.html', '/api/me', '/api/changes', '/api/members', '/api/file?path=library/questions/old/README.md', '/nothing']) {
      const response = await s.ask(WEBSITE + path, { headers });
      assert.equal(response.status, 401, `${name}: ${path}`);
      assert.doesNotMatch(JSON.stringify(response.data), /Library<|steal|ann|example/);
    }
    const mcp = await s.ask('https://assistant.test/mcp', { method: 'POST', headers: { ...headers, 'Content-Type': 'application/json' }, body: '{}' });
    assert.equal(mcp.status, name === 'made for the assistant connection' ? 400 : 401, `${name}: assistant`);
  }
});

test('a sign-in alone is not enough: the person must be on our list', async () => {
  for (const who of ['nobody', 'gone', 'later']) {
    for (const path of ['/', '/api/me', '/api/changes', '/api/members']) refused(await s.web(who, path), 403, /isn't on the member list/);
  }
});

test('someone invited but not joined can only join', async () => {
  assert.equal((await s.web('newbie', '/api/me')).data.status, 'invited');
  for (const path of ['/api/changes', '/api/members', '/api/file?path=library/questions/old/README.md']) refused(await s.web('newbie', path), 403, /Finish joining/);
  refused(await s.web('newbie', '/api/changes', { title: 'x', files: [{ path: 'library/questions/n/README.md', text: 'x' }] }), 403);
  const headers = { 'Content-Type': 'application/json', 'Cf-Access-Jwt-Assertion': await s.note('newbie@example.org', { audience: 'assistant' }) };
  refused(await s.ask('https://assistant.test/mcp', { method: 'POST', headers, body: '{}' }), 403, /Finish joining/);
});

test('the admin panel opens for admins, and looks like a missing page to everyone else', async () => {
  const addresses = ['/admin.html', '/admin', '/Admin.HTML', '/%61dmin.html', '/admin%2Ehtml', '//admin.html', '/x/../admin.html', '/admin.html/', '/admin.html?x=1'];
  assert.match((await s.web('max', '/admin.html')).data, /asked for \/admin\.html/);
  for (const who of ['ann', 'newbie']) {
    for (const address of addresses) {
      const page = (await s.web(who, address)).data;
      assert.match(page, /asked for \/no-such-page/, `${who}: ${address}`);
    }
  }
  assert.match((await s.web('ann', '/administration.html')).data, /asked for \/administration\.html/, 'only the panel');
});

test('an ordinary member cannot use anything meant for admins', async () => {
  for (const path of ['/api/members', '/api/admin']) refused(await s.web('ann', path), 403, /Only an admin/);
  assert.equal((await s.web('ann', '/api/me')).data.waiting, undefined);
  for (const [path, input] of [
    ['/api/members', { email: 'friend@example.org', met: 'in person' }], ['/api/members/vouch', { id: 'id-later' }],
    ['/api/members/remove', { id: 'id-max' }], ['/api/members/level', { id: 'id-ann', level: 'admin' }], ['/api/admin/sign-in', {}],
  ]) refused(await s.web('ann', path, input), 403, /Only an admin/);
  assert.equal((await s.db.prepare("SELECT level FROM members WHERE id = 'id-ann'").first()).level, 'contributor');
});

test('another website cannot act as someone who is signed in', async () => {
  const input = { title: 'x', files: [{ path: 'library/questions/n/README.md', text: 'x' }] };
  for (const extra of [
    { Origin: 'https://evil.example', 'Sec-Fetch-Site': 'cross-site' }, { Origin: 'https://assistant.test', 'Sec-Fetch-Site': 'same-site' },
    { Origin: 'null' }, { Origin: '' }, { Origin: WEBSITE, 'Sec-Fetch-Site': 'cross-site' },
  ]) refused(await s.web('ann', '/api/changes', input, extra), 403, /only be made from the library website/);
  refused(await s.web('ann', '/api/changes', input, { 'Content-Type': 'text/plain' }), 415);
  const response = await s.web('ann', '/api/me', undefined, { Origin: 'https://evil.example' });
  assert.equal(response.headers.get('Access-Control-Allow-Origin'), null);
});

test('nothing but project files can be changed', async () => {
  for (const path of ['tools/snl.py', 'AGENTS.md', 'governance/contributors.json', '.github/workflows/x.yml', 'approved/q/README.md', 'publications/q/README.md',
    'library/questions/../../tools/x.py', 'library/questions/a/../../../tools/x.py', '/library/questions/a/b.md', 'library/questions/a/.git/config', 'library//questions/a/b.md',
    'library/questions/a/b\u0000.md', 'library\\questions\\a\\b.md', 'library/questions/README.md', '', null, 7, {}]) {
    for (const who of ['ann', 'max']) refused(await s.web(who, '/api/changes', { title: 'x', files: [{ path, text: 'x' }] }), 400);
  }
});

test('only files inside projects can be opened for editing', async () => {
  for (const path of ['tools/secret-plan.py', 'governance/contributors.json', '../x', '']) refused(await s.web('ann', `/api/file?path=${encodeURIComponent(path)}`), 400);
});

test('nobody can overwrite a version they have not seen, or claim a file is new', async () => {
  for (const base of ['0'.repeat(40), null, undefined, 'x']) {
    refused(await s.web('bo', '/api/changes', { title: 'x', files: [{ path: 'library/questions/old/README.md', base, text: 'x' }] }), 409);
  }
});

test("a member's own page cannot run code where people are signed in", async () => {
  // Interactive pages open somewhere else, and that address can't save or read anything but library files
  const moved = await s.web('ann', '/files/x/app/index.html');
  assert.deepEqual([moved.status, moved.headers.get('Location')], [302, 'https://pages.test/files/x/app/index.html']);
  const there = async (path, init = {}, audience = 'pages', who = 'ann') => s.ask(`https://pages.test${path}`, { ...init, headers: { 'Cf-Access-Jwt-Assertion': await s.note(`${who}@example.org`, { audience }) } });
  const shown = await there('/files/x/app/index.html');
  assert.equal(shown.status, 200);
  assert.match(shown.headers.get('Content-Security-Policy'), /connect-src 'self';.*form-action 'none'/);
  for (const path of ['/', '/index.html', '/api/me', '/api/members', '/files/../api/me']) refused(await there(path), 404);
  refused(await there('/files/x/app/index.html', { method: 'POST', body: 'x' }), 405);
  refused(await there('/files/x/app/index.html', {}, 'website'), 401);
  refused(await there('/files/x/app/index.html', {}, 'pages', 'gone'), 403);
  refused(await s.ask(`${WEBSITE}/api/me`, { headers: { 'Cf-Access-Jwt-Assertion': await s.note('ann@example.org', { audience: 'pages' }) } }), 401);
  const file = await s.web('ann', '/files/x/drawing.svg');
  assert.match(file.headers.get('Content-Security-Policy'), /^sandbox; default-src 'none'/);
  assert.doesNotMatch(file.headers.get('Content-Security-Policy'), /script|allow-/);
  const page = await s.web('ann', '/index.html');
  assert.match(page.headers.get('Content-Security-Policy'), /script-src 'self';/);
  for (const header of ['X-Content-Type-Options', 'X-Frame-Options', 'Referrer-Policy']) assert.ok(page.headers.get(header), header);
  assert.match(page.headers.get('Cache-Control'), /private/);
});

test('sign-offs are always in the name of the person signed in, and never from an assistant', async () => {
  refused(await s.web('ann', '/api/opened-source', { project: 'library/questions/old', source: 's' }), 400, /confirm that you opened/);
  const { data } = await s.web('bo', '/api/opened-source', { project: 'library/questions/old', source: 's', opened: true, member: 'ann', handle: 'ann' });
  const sent = JSON.parse(await (await import('node:child_process')).execFileSync('git', ['show', `change/${data.change}:change.json`], { cwd: `${s.folder}/origin.git` }).toString());
  assert.deepEqual([sent.member, sent.via, sent.action], ['bo', 'website', 'opened_source']);
  const names = await tools('ann');
  for (const name of names) assert.doesNotMatch(name, /sign|review|check_claim|claim|member|publish|approve/);
});

async function tools(who) {
  const response = await s.ask('https://assistant.test/mcp', {
    method: 'POST', body: JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/list', params: {} }),
    headers: { 'Content-Type': 'application/json', Accept: 'application/json, text/event-stream', 'Cf-Access-Jwt-Assertion': await s.note(`${who}@example.org`, { audience: 'assistant' }) },
  });
  const text = typeof response.data === 'string' ? JSON.parse(response.data.split('data: ')[1]) : response.data;
  return text.result.tools.map((t) => t.name);
}

test('web pages cannot reach the assistant connection', async () => {
  const headers = { 'Content-Type': 'application/json', 'Cf-Access-Jwt-Assertion': await s.note('ann@example.org', { audience: 'assistant' }), Origin: 'https://evil.example' };
  refused(await s.ask('https://assistant.test/mcp', { method: 'POST', headers, body: '{}' }), 403, /not web pages/);
});

test('file links cannot be guessed, reused or used the wrong way round', async () => {
  for (const path of ['/', '/up/', `/up/${'a'.repeat(43)}`, `/down/${'a'.repeat(43)}`, '/up/../down/x', '/mcp', '/api/me']) {
    for (const method of ['GET', 'PUT', 'POST', 'DELETE']) {
      const response = await s.ask(`https://transfer.test${path}`, { method, body: method === 'PUT' || method === 'POST' ? 'x' : undefined });
      assert.equal(response.status, 404, `${method} ${path}`);
    }
  }
});

test('a daily limit stops a runaway assistant', async () => {
  const when = new Date().toISOString();
  for (let i = 0; i < 60; i += 1) {
    await s.db.prepare("INSERT INTO changes (id, member, via, tool, action, title, status, created_at) VALUES (?1, 'id-ann', 'assistant', 'Codex', 'files', 't', 'refused', ?2)").bind(`filler${String(i).padStart(14, '0')}`, when).run();
  }
  refused(await s.web('ann', '/api/changes', { title: 'x', files: [{ path: 'library/questions/n/README.md', text: question() }] }), 429, /today's limit/);
});

test('faults never show their details', async () => {
  await s.db.prepare('ALTER TABLE log RENAME TO log_away').run();
  const response = await s.web('max', '/api/members', { email: 'fault@example.org', met: 'in person' });
  await s.db.prepare('ALTER TABLE log_away RENAME TO log').run();
  assert.equal(response.status, 500);
  assert.deepEqual(response.data, { error: 'Something went wrong on our side. Nothing was changed.' });
  assert.equal(await s.db.prepare("SELECT id FROM members WHERE email = 'fault@example.org'").first(), null, 'and nothing was');
});

test('email addresses never leave the member list', async () => {
  for (const path of ['/api/me', '/api/changes']) assert.doesNotMatch(JSON.stringify((await s.web('bo', path)).data), /@/);
  assert.match(JSON.stringify((await s.web('max', '/api/members')).data), /ann@example.org/);
  assert.doesNotMatch(JSON.stringify(s.seen), /example\.org/);
});
