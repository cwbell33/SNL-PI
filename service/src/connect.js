// Connecting the library to GitHub, once, from the Admin page. GitHub makes a key for this service alone
// and hands it straight over, so nobody has to see it, copy it or store it. Admins only.
//   1. start:  we describe the connection, and the admin approves it on GitHub
//   2. key:    GitHub sends the admin back with a one-time code, which we trade for the key
//   3. finish: the admin picks the repository on GitHub, and we check what the key really opens
import { mustBeAdmin } from './access.js';
import { newApp, whatItOpens } from './github.js';
import { Stop } from './http.js';
import { lock, unlock } from './vault.js';

const NAME = /^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$/;
const HOUR = 60 * 60 * 1000; // how long GitHub's code lasts
const now = () => new Date().toISOString();
const same = (a, b) => String(a).toLowerCase() === String(b).toLowerCase();
const row = (env) => env.DB.prepare('SELECT * FROM connection WHERE id = 1').first();
const install = (slug) => `https://github.com/apps/${slug}/installations/new`;

/** Where the admin is up to. */
export async function connectStep(env) {
  const found = await row(env);
  if (found?.connected_at) return { step: 'done', repo: found.repo };
  return found?.app_id ? { step: 'install', install: install(found.app_slug) } : { step: 'start' };
}

async function notYet(env) {
  const found = await row(env);
  // Pointing the library somewhere else would send everyone's work there, so no admin can do it from the website.
  if (found?.connected_at) throw new Stop(409, 'The library is already connected.');
  return found;
}

export async function startConnecting(env, admin, { organization }, origin) {
  mustBeAdmin(admin);
  await notYet(env);
  organization = String(organization || '').trim().replace(/^(https?:\/\/)?(www\.)?github\.com\//i, '').replace(/\/+$/, '');
  if (!NAME.test(organization)) throw new Stop(400, "That doesn't look like an organization's name on GitHub. It has only letters, numbers and single hyphens.");
  const state = Array.from(crypto.getRandomValues(new Uint8Array(24)), (n) => n.toString(16).padStart(2, '0')).join('');
  await env.DB.prepare(`INSERT INTO connection (id, organization, state, asked_by, asked_at) VALUES (1, ?1, ?2, ?3, ?4)
      ON CONFLICT (id) DO UPDATE SET organization = ?1, state = ?2, asked_by = ?3, asked_at = ?4, app_id = NULL, app_slug = NULL, locked_key = NULL
      WHERE connected_at IS NULL`).bind(organization, state, admin.id, now()).run();
  return {
    action: `https://github.com/organizations/${organization}/settings/apps/new?state=${state}`,
    manifest: JSON.stringify({
      name: `${organization} library`.slice(0, 34), url: origin, public: false,
      description: 'Saves what members of the library send from its website or their assistant.',
      redirect_url: `${origin}/admin.html`, setup_url: `${origin}/admin.html?installed=1`,
      hook_attributes: { url: `${origin}/unused`, active: false }, // GitHub never needs to call us
      default_permissions: { contents: 'write' }, default_events: [],
    }),
  };
}

export async function takeKey(env, admin, { code, state }) {
  mustBeAdmin(admin);
  await notYet(env);
  const again = 'That link has expired or was already used. Start connecting again.';
  if (!/^[A-Za-z0-9_-]{10,200}$/.test(code || '') || !/^[0-9a-f]{48}$/.test(state || '')) throw new Stop(400, again);
  // Used up as it is checked, so an answer from GitHub counts once, and only for the admin who asked.
  const asked = await env.DB.prepare(`UPDATE connection SET state = NULL
      WHERE id = 1 AND state = ?1 AND asked_by = ?2 AND asked_at > ?3 AND connected_at IS NULL RETURNING organization`)
    .bind(state, admin.id, new Date(Date.now() - HOUR).toISOString()).first();
  if (!asked) throw new Stop(409, again);
  const made = await newApp(env, code);
  if (!made) throw new Stop(502, "GitHub didn't hand over the key. Start connecting again.");
  if (!same(made.owner, asked.organization)) throw new Stop(409, `That was made for ${made.owner}, not ${asked.organization}. Start connecting again.`);
  await env.DB.prepare('UPDATE connection SET app_id = ?1, app_slug = ?2, locked_key = ?3 WHERE id = 1 AND connected_at IS NULL')
    .bind(made.id, made.slug, await lock(env, made.key)).run();
  return connectStep(env);
}

export async function finishConnecting(env, admin) {
  mustBeAdmin(admin);
  const found = await notYet(env);
  if (!found?.app_id) throw new Stop(409, 'Start connecting first.');
  // Ask GitHub itself. The address it sends people back to can be forged, so nothing in it is used.
  const opens = await whatItOpens(env, { app: found.app_id, key: await unlock(env, found.locked_key), organization: found.organization });
  if (!opens) throw new Stop(409, 'GitHub says no repository has been chosen yet. Choose the library, then come back.');
  if (Object.entries(opens.permissions).some(([name, level]) => !(name === 'contents' && level === 'write') && !(name === 'metadata' && level === 'read'))) {
    throw new Stop(409, 'The connection was given more than it needs. Start connecting again.');
  }
  if (opens.count !== 1) throw new Stop(409, `The connection can open ${opens.count} repositories. On GitHub, choose "Only select repositories" and pick just the library.`);
  if (!opens.private) throw new Stop(409, `${opens.repo} is public. Make it private first, or choose the private one.`);
  if (!opens.isLibrary) throw new Stop(409, `${opens.repo} doesn't hold the library.`);
  await env.DB.batch([
    env.DB.prepare('UPDATE connection SET installation_id = ?1, repo = ?2, repo_id = ?3, connected_at = ?4 WHERE id = 1 AND connected_at IS NULL')
      .bind(opens.installation, opens.repo, opens.repoId, now()),
    env.DB.prepare("INSERT INTO log (at, member, action, detail) VALUES (?1, ?2, 'connect', ?3)").bind(now(), admin.id, opens.repo),
  ]);
  return connectStep(env);
}
