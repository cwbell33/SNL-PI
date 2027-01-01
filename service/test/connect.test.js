// Connecting the library to GitHub from the Admin page, and ways someone might try to misuse it.
import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { start, WEBSITE } from './helpers.js';

let s;
before(async () => { s = await start({ connected: false }); });
after(() => s.stop());

const good = (r) => { assert.equal(r.status, 200, JSON.stringify(r.data)); return r.data; };
const refused = (r, status, words) => { assert.equal(r.status, status, JSON.stringify(r.data)); assert.match(r.data.error, words); };
const begin = async (who = 'max', organization = 'org') => {
  const { action, manifest } = good(await s.web(who, '/api/admin/connect/start', { organization }));
  return { action: new URL(action), manifest: JSON.parse(manifest), state: new URL(action).searchParams.get('state') };
};
const key = (who, state, code = 'a-one-time-code') => s.web(who, '/api/admin/connect/key', { code, state });
const finish = (who = 'max') => s.web(who, '/api/admin/connect/finish', {});
const row = () => s.db.prepare('SELECT * FROM connection').first();
const change = { title: 'Add a note', files: [{ path: 'library/questions/old/note.md', text: 'A note.\n' }] };

test('until it is connected, saving is refused in plain words and nothing is written down', async () => {
  refused(await s.web('ann', '/api/changes', change), 503, /isn't connected yet, so nothing was changed/);
  refused(await s.web('ann', '/api/claim-check', { project: 'library/questions/old', claim: '1', claim_text: 'x', result: 'yes', found: 'y', opened: true }), 503, /isn't connected/);
  refused(await s.web('newbie', '/api/join', { handle: 'newbie', agree: true }), 503, /isn't connected/);
  assert.equal((await s.db.prepare('SELECT COUNT(*) AS n FROM changes').first()).n, 0);
  const { saving, connect } = good(await s.web('max', '/api/admin'));
  assert.deepEqual([saving, connect], [{ state: 'not connected' }, { step: 'start' }]);
});

test('only an admin can connect it, from our own page, and only the admin page may send a form to GitHub', async () => {
  for (const step of ['start', 'key', 'finish']) {
    refused(await s.web('ann', `/api/admin/connect/${step}`, { organization: 'org' }), 403, /Only an admin/);
    refused(await s.web('newbie', `/api/admin/connect/${step}`, { organization: 'org' }), 403, /Finish joining/);
    refused(await s.web('max', `/api/admin/connect/${step}`, { organization: 'org' }, { Origin: 'https://evil.example' }), 403, /library website/);
  }
  const rule = async (who, path) => /form-action [^;]+/.exec((await s.web(who, path)).headers.get('Content-Security-Policy'))[0];
  assert.equal(await rule('max', '/admin.html'), 'form-action https://github.com');
  for (const [who, path] of [['max', '/index.html'], ['ann', '/admin.html'], ['max', '/']]) assert.equal(await rule(who, path), "form-action 'none'", `${who} ${path}`);
  assert.equal((await s.web('max', '/files/x/admin.html')).status, 302, "a member's own page with that name opens elsewhere");
});

test('it asks GitHub for the least it needs, in the right place', async () => {
  const { action, manifest } = await begin('max', ' https://github.com/org/ ');
  assert.equal(action.origin + action.pathname, 'https://github.com/organizations/org/settings/apps/new');
  assert.deepEqual([manifest.default_permissions, manifest.default_events, manifest.public, manifest.hook_attributes.active], [{ contents: 'write' }, [], false, false]);
  assert.ok(manifest.redirect_url.startsWith(WEBSITE) && manifest.setup_url.startsWith(WEBSITE) && manifest.name.length <= 34);
  for (const organization of ['', 'a/b', '../settings', 'a--b', '-a', 'a b', 'x?y', 'org#', 'evil.example', 'a'.repeat(50)]) {
    refused(await s.web('max', '/api/admin/connect/start', { organization }), 400, /organization/);
  }
});

test('an answer from GitHub counts once, for the admin who asked, and only if it is in time', async () => {
  const { state } = await begin();
  refused(await key('max', 'f'.repeat(48)), 409, /expired/);
  refused(await key('mia', state), 409, /expired/); // another admin tricked into opening someone's link
  refused(await key('max', state, 'x/../../app'), 400, /expired/);
  assert.ok(!s.seen.some((call) => call.includes('app-manifests')), 'GitHub is not asked until the answer is known to be ours');
  await s.db.prepare("UPDATE connection SET asked_at = '2026-01-01T00:00:00Z'").run();
  refused(await key('max', state), 409, /expired/);
  refused(await finish(), 409, /Start connecting first/);
  const second = await begin();
  refused(await key('max', state), 409, /expired/); // the earlier one no longer works
  refused(await key('max', second.state, 'not-the-right-code'), 502, /didn't hand over/);
  refused(await key('max', second.state), 409, /expired/); // and this one is used up
  const third = await begin('max', 'another-org');
  refused(await key('max', third.state), 409, /made for Org, not another-org/);
  assert.equal((await row()).locked_key, null);
});

test('the key is locked away, and what it opens is checked with GitHub before anything is saved', async () => {
  s.hub.code = 'a-one-time-code';
  const connected = good(await key('max', (await begin()).state));
  assert.deepEqual(connected, { step: 'install', install: 'https://github.com/apps/org-library/installations/new' });
  const kept = JSON.stringify(await row());
  assert.doesNotMatch(kept, /PRIVATE|MII/);
  assert.doesNotMatch(JSON.stringify(good(await s.web('max', '/api/admin'))), /PRIVATE|MII|locked/);

  const attempt = async (now, words) => {
    const was = { ...s.hub };
    Object.assign(s.hub, now);
    refused(await finish(), 409, words);
    Object.assign(s.hub, was);
  };
  await attempt({ installed: false }, /no repository has been chosen/);
  await attempt({ permissions: { contents: 'write', metadata: 'read', administration: 'write' } }, /more than it needs/);
  await attempt({ repositories: [{ id: 9, full_name: 'org/library', private: true }, { full_name: 'org/other', private: true }] }, /can open 2 repositories/);
  await attempt({ repositories: [] }, /can open 0/);
  await attempt({ repositories: [{ full_name: 'org/library', private: false }] }, /is public/);
  await attempt({ repositories: [{ id: 3, full_name: 'org/recipes', private: true }], holdsLibrary: false }, /doesn't hold the library/);
  refused(await s.web('ann', '/api/changes', change), 503, /isn't connected/);

  assert.deepEqual(good(await finish('mia')), { step: 'done', repo: 'org/library' });
  const now = good(await s.web('max', '/api/admin'));
  assert.deepEqual([now.saving, now.connect.step, now.record[0].by, now.record[0].action, now.record[0].more], [{ state: 'working' }, 'done', 'mia', 'connect', 'org/library']);
});

test('once connected, members can save, and nobody can point the library somewhere else', async () => {
  const sent = good(await s.web('ann', '/api/changes', change)).change;
  await s.checks();
  assert.equal(good(await s.web('ann', `/api/changes/${sent}`)).status, 'live');
  assert.equal(s.now('library/questions/old/note.md'), 'A note.\n');
  const before = JSON.stringify(await row());
  for (const [step, input] of [['start', { organization: 'evil' }], ['key', { code: 'a-one-time-code', state: 'f'.repeat(48) }], ['finish', {}]]) {
    refused(await s.web('max', `/api/admin/connect/${step}`, input), 409, /already connected/);
  }
  assert.equal(JSON.stringify(await row()), before);
});

test('renaming the repository afterwards breaks nothing', async () => {
  const other = await start();
  try {
    other.hub.repositories[0].full_name = 'org/members-library';
    const sent = good(await other.web('ann', '/api/changes', change)).change;
    await other.checks();
    assert.equal(good(await other.web('ann', `/api/changes/${sent}`)).status, 'live');
    assert.ok(!other.seen.some((call) => call.includes('/repos/org/library')));
  } finally { await other.stop(); }
});
