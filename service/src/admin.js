// The admin control panel: is everything working, what needs an admin, and who changed the member list.
// The people and changes it also shows come from members.js and changes.js.
import { mustBeAdmin } from './access.js';
import { connectStep } from './connect.js';
import { files } from './github.js';
import { Stop } from './http.js';
import { signInList, tellAccess } from './members.js';

/** Only admins are shown the panel. For everyone else its address looks like any page that doesn't exist. */
export function isPanel(pathname) {
  let path = pathname;
  try { path = decodeURIComponent(pathname); } catch { /* compared as it is */ }
  return /(^|\/)admin(\.html?)?\/*$/i.test(path) && !path.startsWith('/files/');
}

/** How many people are waiting for this admin to vouch for them. Shown on the Admin button. */
export async function needsYou(env, admin) {
  const { n } = await env.DB.prepare("SELECT COUNT(*) AS n FROM members WHERE status = 'waiting' AND instr(vouched, ?1) = 0").bind(JSON.stringify(admin.id)).first();
  return n;
}

/** "working" only after really asking, so the panel never says so on the strength of a setting. */
async function saving(env) {
  try {
    await files(env, true);
    return { state: 'working' };
  } catch (error) {
    if (error.notConnected) return { state: 'not connected' };
    console.error('panel: library', error.message);
    return { state: 'not answering' };
  }
}

async function signIn(env) {
  try {
    const [theirs, { results }] = await Promise.all([signInList(env), env.DB.prepare("SELECT email FROM members WHERE status IN ('invited', 'active')").all()]);
    if (!theirs) return { state: 'not connected' };
    const ours = new Set(results.map((m) => m.email.toLowerCase())), there = new Set(theirs);
    const missing = [...ours].filter((e) => !there.has(e)).length, extra = [...there].filter((e) => !ours.has(e)).length;
    return missing || extra ? { state: 'out of step', missing, extra } : { state: 'working' };
  } catch (error) {
    console.error('panel: sign-in list', error.message);
    return { state: 'not answering' };
  }
}

/** The record of who did what, with people's ids turned back into names. */
async function record(env) {
  const [{ results: lines }, { results: people }] = await Promise.all([
    env.DB.prepare('SELECT * FROM log ORDER BY at DESC, rowid DESC LIMIT 50').all(),
    env.DB.prepare('SELECT id, handle, name, email FROM members').all(),
  ]);
  const names = new Map(people.map((m) => [m.id, m.handle || m.name || m.email]));
  return lines.map(({ at, member, action, detail }) => {
    const [id, more = ''] = detail.split(' ');
    return { at, by: names.get(member) || 'someone', action, ...(names.has(id) ? { who: names.get(id), more } : { more: detail }) };
  });
}

export async function overview(env, admin) {
  mustBeAdmin(admin);
  const [library, list, lines, connect] = await Promise.all([saving(env), signIn(env), record(env), connectStep(env)]);
  return { saving: library, connect, signIn: list, places: 50, record: lines };
}

/** Put Cloudflare's sign-in list right, from ours. */
export async function fixSignIn(env, admin) {
  mustBeAdmin(admin);
  let done = false;
  try {
    done = await tellAccess(env);
  } catch (error) {
    console.error('access list', error.message);
    throw new Stop(502, "Cloudflare's list couldn't be updated. Try again in a minute.");
  }
  if (!done) throw new Stop(409, "The sign-in list isn't connected yet.");
  await env.DB.prepare("INSERT INTO log (at, member, action, detail) VALUES (?1, ?2, 'sign-in list', '')").bind(new Date().toISOString(), admin.id).run();
  return { done };
}
