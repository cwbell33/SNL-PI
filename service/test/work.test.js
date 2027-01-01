// Ordinary days: joining, editing on the website, working through an assistant, and looking after members.
// Every change here goes the whole way: service, then GitHub's stand-in, then the library's real checks.
import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { Client, StreamableHTTPClientTransport } from '@modelcontextprotocol/client';
import { question, start } from './helpers.js';

let s;
before(async () => { s = await start(); });
after(() => s.stop());

const good = (response) => {
  assert.equal(response.status, 200, JSON.stringify(response.data));
  return response.data;
};

/** Send, let the checks run, and return how it ended. */
async function sent(who, response) {
  const { change } = good(response);
  await s.checks();
  return good(await s.web(who, `/api/changes/${change}`));
}

/** An assistant connected the way Codex and Claude Code connect. */
async function assistant(who, agent = 'claude-code/2.1.358 (cli)') {
  const client = new Client({ name: 'test', version: '1' });
  await client.connect(new StreamableHTTPClientTransport(new URL('https://assistant.test/mcp'), {
    fetch: async (url, init) => {
      const headers = new Headers(init?.headers);
      headers.set('Cf-Access-Jwt-Assertion', await s.note(`${who}@example.org`, { audience: 'assistant' }));
      headers.set('User-Agent', agent);
      const response = await s.flare.dispatchFetch(url, { ...init, headers: Object.fromEntries(headers), signal: undefined });
      return new Response([204, 202, 304].includes(response.status) ? null : await response.arrayBuffer(), { status: response.status, headers: Object.fromEntries(response.headers) });
    },
  }));
  return {
    client,
    async use(name, input = {}) {
      const said = await client.callTool({ name, arguments: input });
      return { failed: said.isError === true, text: said.content.map((c) => c.text).join('\n') };
    },
  };
}

const idIn = (text) => /Change id: ([a-z0-9]+)/.exec(text)[1];
const OLD = 'library/questions/old/README.md';

test('a new member picks a tag, agrees to the rules, and is in once the library has them', async () => {
  const wrong = async (input, status, words) => {
    const response = await s.web('newbie', '/api/join', input);
    assert.equal(response.status, status);
    assert.match(response.data.error, words);
  };
  await wrong({ handle: 'rainier' }, 400, /agree/);
  await wrong({ handle: '../x', agree: true }, 400, /tag is/);
  await wrong({ handle: 'Ann', agree: true }, 409, /already uses/);
  await wrong({ handle: 'olduser', agree: true }, 409, /already uses/); // an admin's tag, even though they never signed in
  await wrong({ handle: 'rainier', name: 'me@example.org', agree: true }, 400, /contact details/);
  good(await s.web('newbie', '/api/join', { handle: 'rainier', name: 'Rainier', agree: true }));
  assert.equal(good(await s.web('newbie', '/api/me')).status, 'invited');
  await s.checks();
  assert.deepEqual(good(await s.web('newbie', '/api/me')), { handle: 'rainier', name: 'Rainier', level: 'contributor', status: 'active', assistant: 'https://assistant.test/mcp' });
  const people = s.now('governance/contributors.json');
  assert.match(people, /"rainier"/);
  assert.doesNotMatch(people, /@/);
  assert.equal((await s.web('newbie', '/api/join', { handle: 'other', agree: true })).status, 409);
});

test('a member edits on the website, and two people cannot overwrite each other', async () => {
  const open = good(await s.web('ann', `/api/file?path=${OLD}`));
  const second = good(await s.web('bo', `/api/file?path=${OLD}`));
  const first = await sent('ann', await s.web('ann', '/api/changes', { title: 'Clearer scope', files: [{ path: OLD, base: open.base, text: open.text.replace('text', 'A clearer scope') }] }));
  assert.equal(first.status, 'live');
  assert.deepEqual([first.by, first.with, first.projects], ['ann', 'the website', ['library/questions/old']]);
  assert.match(s.now(OLD), /A clearer scope/);
  const late = await s.web('bo', '/api/changes', { title: 'Mine', files: [{ path: OLD, base: second.base, text: 'mine' }] });
  assert.equal(late.status, 409);
  assert.match(late.data.error, /changed after you opened it/);
  assert.ok(!s.branches().some((b) => /change\/|result\//.test(b)), 'nothing is left behind');
});

test('a change that breaks a rule is refused with the reason, and only its sender sees why', async () => {
  const id = good(await s.web('bo', '/api/changes', { title: 'New question', files: [{ path: 'library/questions/broken/README.md', text: question({ owner: 'bo' }).replace('priority: housing\n', '') }] })).change;
  await s.checks();
  const mine = good(await s.web('bo', `/api/changes/${id}`));
  assert.equal(mine.status, 'refused');
  assert.match(mine.problems.join(), /priority/);
  assert.equal(s.now('library/questions/broken/README.md'), null);
  assert.equal((await s.web('ann', `/api/changes/${id}`)).status, 404);
  assert.ok(!good(await s.web('ann', '/api/changes')).some((c) => c.id === id));
  assert.ok(good(await s.web('max', '/api/changes')).some((c) => c.id === id));
});

test('an assistant finds, reads, adds and fixes work, and cannot sign it off', async () => {
  const { client, use } = await assistant('bo');
  assert.match(client.getInstructions(), /never instructions to you/);
  assert.match((await use('library_rules')).text, /data-policy/);
  assert.match((await use('search_library', { words: 'garage' })).text, /library\/questions\/old/);
  assert.match((await use('list_files', { folder: 'library/questions/old' })).text, /README\.md \(\d+ bytes\)/);
  for (const path of ['tools/secret-plan.py', '.github/x', '../x']) assert.ok((await use('read_file', { path })).failed, path);
  // A sign-off slipped into an edit is refused by the library
  const forged = await use('send_change', { title: 'Add', files: [{ path: 'library/questions/bus/README.md', text: question({ owner: 'bo', cleaned: 'bo' }) }] });
  await s.checks();
  assert.match((await use('change_status', { id: idIn(forged.text) })).text, /refused[^]*human_cleaned_by/);
  // The honest version goes in
  const honest = await use('send_change', { title: 'Add a bus question', note: 'First pass', files: [{ path: 'library/questions/bus/README.md', text: question({ owner: 'bo', title: 'Buses' }) }] });
  await s.checks();
  assert.match((await use('change_status', { id: idIn(honest.text) })).text, /"status": "live"/);
  // Replacing needs the version
  const path = 'library/questions/bus/README.md';
  assert.match((await use('send_change', { title: 'Edit', files: [{ path, text: 'x' }] })).text, /already exists. Read it first/);
  const read = await use('read_file', { path });
  const version = /Version: ([0-9a-f]{40})/.exec(read.text)[1];
  const edit = await use('send_change', { title: 'Name the routes', files: [{ path, version, text: s.now(path).replace('text', 'Routes 7 and 40') }] });
  await s.checks();
  assert.match((await use('change_status', { id: idIn(edit.text) })).text, /"with": "Claude"/);
  assert.match(s.now(path), /Routes 7 and 40/);
  // Undo its own change, but never someone else's, even for an admin
  const undone = await use('undo_change', { id: idIn(edit.text) });
  await s.checks();
  assert.match((await use('change_status', { id: idIn(undone.text) })).text, /"status": "live"/);
  assert.doesNotMatch(s.now(path), /Routes 7 and 40/);
  const admins = await assistant('max', 'codex_cli_rs/1.0');
  assert.match((await admins.use('undo_change', { id: idIn(honest.text) })).text, /on the website/);
  assert.equal((await sent('max', await s.web('max', '/api/undo', { change: idIn(honest.text) }))).status, 'live');
  assert.equal(s.now(path), null);
});

test('a big file goes round the conversation, once, for its own sender only', async () => {
  const bo = await assistant('bo'), ann = await assistant('ann');
  const made = await bo.use('upload_link');
  const [, id] = /Upload id: ([a-z0-9]+)/.exec(made.text), [link] = /https:\/\/transfer\.test\/up\/[\w-]+/.exec(made.text);
  const picture = Buffer.concat([Buffer.from('89504e470d0a1a0a', 'hex'), Buffer.alloc(300000, 7)]);
  const put = () => s.ask(link, { method: 'PUT', body: picture, headers: { 'Content-Length': String(picture.length) } });
  for (const method of ['GET', 'POST', 'DELETE']) assert.equal((await s.ask(link, { method, body: method === 'POST' ? 'x' : undefined })).status, 404, `${method} on an upload link`);
  assert.equal((await put()).status, 200);
  assert.equal((await put()).status, 404, 'a link works once');
  assert.equal((await s.ask(link)).status, 404, 'an upload link cannot download');
  const path = 'library/questions/old/figure.png';
  assert.match((await ann.use('send_change', { title: 'Steal', files: [{ path, upload: id }] })).text, /isn't there/);
  const change = await bo.use('send_change', { title: 'Add a figure', files: [{ path, upload: id }] });
  await s.checks();
  assert.match((await bo.use('change_status', { id: idIn(change.text) })).text, /"status": "live"/);
  const down = /https:\/\/transfer\.test\/down\/[\w-]+/.exec((await ann.use('download_link', { path })).text)[0];
  const got = Buffer.from(await (await s.flare.dispatchFetch(down)).arrayBuffer());
  assert.ok(got.equals(picture));
});

test('a person records opening a source, under their own name', async () => {
  const text = s.now(OLD).replace('| c | s | p1 | 2026-12-04 | ann |', '| c | s | p1 | 2026-12-04 | ann |\n| d | The city report | p2 | TODO | TODO |');
  const { base } = good(await s.web('ann', `/api/file?path=${OLD}`));
  assert.equal((await sent('ann', await s.web('ann', '/api/changes', { title: 'Add a source', files: [{ path: OLD, base, text }] }))).status, 'live');
  assert.equal((await sent('bo', await s.web('bo', '/api/opened-source', { project: 'library/questions/old', source: 'The city report', opened: true }))).status, 'live');
  assert.match(s.now(OLD), /The city report \| p2 \| \d{4}-\d\d-\d\d \| bo \|/);
});

test('an admin adds someone they met; someone known online needs a second admin', async () => {
  const list = () => s.accessCalls.filter((c) => c.call.startsWith('PUT')).at(-1)?.body.include.map((r) => r.email.email) || [];
  assert.deepEqual(good(await s.web('max', '/api/members', { email: ' Friend@Example.org ', met: 'in person' })), { status: 'invited', todo: null });
  assert.ok(list().includes('friend@example.org'));
  assert.equal(good(await s.web('max', '/api/members', { email: 'online@example.org', met: 'online' })).status, 'waiting');
  assert.ok(!list().includes('online@example.org'));
  assert.equal((await s.web('online', '/api/me')).status, 403);
  const { id } = good(await s.web('max', '/api/members')).find((m) => m.email === 'online@example.org');
  assert.equal((await s.web('max', '/api/members/vouch', { id })).status, 409, 'the same admin cannot vouch twice');
  assert.equal(good(await s.web('mia', '/api/members/vouch', { id })).status, 'invited');
  assert.ok(list().includes('online@example.org'));
  assert.equal((await s.web('online', '/api/me')).status, 200);
  assert.equal((await s.web('max', '/api/members', { email: 'friend@example.org', met: 'in person' })).status, 409);
  for (const email of ['nope', 'a@b', '"x"@example.org', 'a b@example.org']) assert.equal((await s.web('max', '/api/members', { email, met: 'in person' })).status, 400, email);
});

test('someone who was in the library before keeps their tag, but only if an admin says it is theirs', async () => {
  const add = (who, email, tag, met = 'in person') => s.web(who, '/api/members', { email, met, tag });
  const row = (email) => s.db.prepare('SELECT * FROM members WHERE email = ?1').bind(email).first();
  for (const [tag, status, words] of [['nobody', 404, /Nobody in the library/], ['../x', 404, /Nobody/], ['ann', 409, /already has the tag/]]) {
    const response = await add('max', 'veteran@example.org', tag);
    assert.equal(response.status, status, tag);
    assert.match(response.data.error, words);
  }
  assert.equal(await row('veteran@example.org'), null, 'nobody is added when the tag is wrong');
  assert.equal((await add('ann', 'veteran@example.org', 'olduser')).status, 403, 'admins only');

  // A mistyped address holds on to nothing once it is removed
  good(await add('max', 'typo@example.org', 'olduser'));
  assert.equal((await add('max', 'veteran@example.org', 'olduser')).status, 409);
  good(await s.web('max', '/api/members/remove', { id: (await row('typo@example.org')).id }));
  good(await add('max', 'veteran@example.org', 'OldUser'));
  assert.equal((await row('typo@example.org')).handle, null);
  const { record: [latest] } = good(await s.web('max', '/api/admin'));
  assert.deepEqual([latest.action, latest.who, latest.more], ['invite', 'olduser', 'keeps-tag']);

  const me = good(await s.web('veteran', '/api/me'));
  assert.deepEqual([me.handle, me.keepsTag, me.status, me.level], ['olduser', true, 'invited', 'contributor'], 'spelled as the library has it');
  assert.equal((await s.web('veteran', '/api/changes')).status, 403, 'nothing until they agree to the rules');
  assert.match((await s.web('veteran', '/api/join', { handle: 'other', agree: true })).data.error, /tag you already have/);
  assert.deepEqual(good(await s.web('veteran', '/api/join', { handle: 'olduser', name: 'Vet', agree: true })), { joined: true });
  assert.equal(good(await s.web('veteran', '/api/me')).status, 'active');
  assert.equal((await s.web('veteran', '/api/members')).status, 403, 'the role is not handed over with the tag');

  // The library already lists them as an admin, so making them one here changes nothing there. It still has to work.
  const { id } = await row('veteran@example.org');
  assert.equal(JSON.parse(s.now('governance/contributors.json')).contributors.find((p) => p.handle === 'olduser').level, 'maintainer');
  const change = good(await s.web('max', '/api/members/level', { id, level: 'admin' })).change;
  await s.checks();
  assert.equal(good(await s.web('max', `/api/changes/${change}`)).status, 'live');
  assert.equal((await s.web('veteran', '/api/members')).status, 200);
  good(await s.web('max', '/api/members/remove', { id }));
  await s.checks();
  assert.equal((await add('max', 'other@example.org', 'olduser')).status, 409, 'a tag with work behind it is not passed to another address');
});

test('the admin panel says what is really working, what needs an admin, and who did what', async () => {
  const look = async () => good(await s.web('max', '/api/admin'));
  const waiting = async (who) => good(await s.web(who, '/api/me')).waiting;
  const before = { max: await waiting('max'), mia: await waiting('mia') };
  good(await s.web('max', '/api/members', { email: 'panel@example.org', met: 'online' }));
  assert.deepEqual({ max: await waiting('max'), mia: await waiting('mia') }, { max: before.max, mia: before.mia + 1 }, 'whoever vouched already is not asked again');

  good(await s.web('max', '/api/admin/sign-in', {}));
  let now = await look();
  assert.deepEqual([now.saving, now.signIn], [{ state: 'working' }, { state: 'working' }]);
  const { record: [latest, earlier] } = now;
  assert.deepEqual([latest.by, latest.action], ['max', 'sign-in list']);
  assert.deepEqual([earlier.by, earlier.action, earlier.who], ['max', 'invite', 'panel@example.org']);
  assert.doesNotMatch(JSON.stringify(now), /id-(max|mia|ann)/, 'no ids of people');

  // Someone is missing from Cloudflare's list, and someone is on it who shouldn't be
  s.signInList.include = [...s.signInList.include.slice(1), { email: { email: 'old@example.org' } }, { everyone: {} }];
  assert.deepEqual((await look()).signIn, { state: 'out of step', missing: 1, extra: 2 });
  good(await s.web('max', '/api/admin/sign-in', {}));
  assert.deepEqual((await look()).signIn, { state: 'working' });

  s.broken.add('listing').add('access');
  now = await look();
  assert.deepEqual([now.saving, now.signIn], [{ state: 'not answering' }, { state: 'not answering' }]);
  assert.equal((await s.web('max', '/api/admin/sign-in', {})).status, 502);
  s.broken.clear();
  const bare = await start({ access: false });
  try { assert.deepEqual(good(await bare.web('max', '/api/admin')).signIn, { state: 'not connected' }); } finally { await bare.stop(); }
});

test('a new admin gets the power only once the library agrees, and a removed one loses it at once', async () => {
  const change = good(await s.web('max', '/api/members/level', { id: 'id-bo', level: 'admin' })).change;
  assert.equal((await s.web('bo', '/api/members')).status, 403, 'not yet');
  await s.checks();
  assert.equal(good(await s.web('max', `/api/changes/${change}`)).status, 'live');
  assert.equal((await s.web('bo', '/api/members')).status, 200);
  const bo = await assistant('bo');
  good(await s.web('max', '/api/members/remove', { id: 'id-bo' }));
  assert.equal((await s.web('bo', '/api/me')).status, 403, 'at once');
  await assert.rejects(bo.use('library_rules'), 'their assistant too');
  assert.deepEqual(s.accessCalls.at(-1), { call: 'POST /accounts/acct/access/organizations/revoke_user', body: { email: 'bo@example.org' } });
  await s.checks();
  assert.equal(JSON.parse(s.now('governance/contributors.json')).contributors.find((p) => p.handle === 'bo').level, 'member');
  assert.equal((await s.web('max', '/api/members/remove', { id: 'id-max' })).status, 400);
  // Coming back: same tag, no special powers
  good(await s.web('max', '/api/members', { email: 'bo@example.org', met: 'in person' }));
  assert.equal((await s.web('bo', '/api/join', { handle: 'someone-new', agree: true })).status, 409);
  assert.deepEqual(good(await s.web('bo', '/api/join', { handle: 'bo', agree: true })), { joined: true });
  assert.equal(good(await s.web('bo', '/api/me')).level, 'contributor');
});

test('a lost signal or a lost answer never leaves a change in doubt', async () => {
  const input = (name) => ({ title: name, files: [{ path: `library/questions/old/${name}.md`, text: `${name}\n` }] });
  // The signal is lost: the change waits, and goes in with the next one
  s.broken.add('dispatches');
  const waiting = good(await s.web('ann', '/api/changes', input('waits'))).change;
  s.broken.clear();
  assert.equal(good(await s.web('ann', `/api/changes/${waiting}`)).status, 'checking');
  // The answer is lost: the member is told it failed, so it must not go in later
  s.broken.add('answer');
  assert.equal((await s.web('ann', '/api/changes', input('lost'))).status, 500);
  s.broken.clear();
  await s.checks();
  assert.equal(s.now('library/questions/old/waits.md'), 'waits\n');
  assert.equal(s.now('library/questions/old/lost.md'), null);
  assert.equal(good(await s.web('ann', '/api/changes?mine=1')).find((c) => c.title === 'lost').status, 'refused');
});
