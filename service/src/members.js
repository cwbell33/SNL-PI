// The member list: inviting, joining, changing levels and removing. Admins only, except joining.
import { mustBeAdmin } from './access.js';
import { newId, oneLine, send } from './changes.js';
import { contents, files } from './github.js';
import { Stop } from './http.js';

const HANDLE = /^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){1,38}$/;
const EMAIL = /^[^\s@"'<>,;]{1,64}@[a-z0-9-]+(\.[a-z0-9-]+)+$/;
const now = () => new Date().toISOString();

/** Change the member list and record who did it. Both happen or neither does. */
async function change(env, statements, admin, action, detail) {
  await env.DB.batch([...[statements].flat(), env.DB.prepare('INSERT INTO log (at, member, action, detail) VALUES (?1, ?2, ?3, ?4)').bind(now(), admin.id, action, detail)]);
}

/** How someone looks to other members. */
export function face(member) {
  return { handle: member.handle, name: member.name, level: member.level, status: member.status };
}

const connected = (env) => Boolean(env.ACCESS_API_TOKEN && env.ACCESS_GROUP_ID && env.CF_ACCOUNT_ID);

async function access(env, method, path, body) {
  const response = await fetch(`${env.CF_API || 'https://api.cloudflare.com/client/v4'}/accounts/${env.CF_ACCOUNT_ID}/access${path}`, {
    method, headers: { Authorization: `Bearer ${env.ACCESS_API_TOKEN}`, 'Content-Type': 'application/json' }, body: body && JSON.stringify(body),
  });
  if (!response.ok) throw new Error(`Cloudflare Access ${method} ${path.split('/')[1]}: ${response.status}`);
  return method === 'GET' ? response.json() : null;
}

/** The addresses Cloudflare sends sign-in codes to, or null if it isn't connected. */
export async function signInList(env) {
  if (!connected(env)) return null;
  const { result } = await access(env, 'GET', `/groups/${env.ACCESS_GROUP_ID}`);
  return result.include.map((rule) => String(rule.email?.email ?? 'a rule that is not one address').toLowerCase());
}

/** Cloudflare's own list of who may ask for a sign-in code, rebuilt from ours. Returns false if it isn't connected. */
export async function tellAccess(env, removedEmail = null) {
  if (!connected(env)) return false;
  const { results } = await env.DB.prepare("SELECT email FROM members WHERE status IN ('invited', 'active') ORDER BY email").all();
  await access(env, 'PUT', `/groups/${env.ACCESS_GROUP_ID}`, { name: 'Library members', include: results.map((m) => ({ email: { email: m.email } })) });
  if (removedEmail) await access(env, 'POST', '/organizations/revoke_user', { email: removedEmail });
  return true;
}

/** Our own list has already changed when this runs, so a failure here never leaves someone with access. */
async function told(env, removedEmail) {
  try {
    return (await tellAccess(env, removedEmail)) ? null : "Also update the list in Cloudflare: it isn't connected yet.";
  } catch (error) {
    console.error('access list', error.message);
    return "Saved here, but Cloudflare's sign-in list couldn't be updated. Use Fix it on the Admin overview.";
  }
}

export async function listMembers(env, admin) {
  mustBeAdmin(admin);
  const { results } = await env.DB.prepare('SELECT * FROM members ORDER BY created_at').all();
  const names = new Map(results.map((m) => [m.id, m.handle]));
  return results.map((m) => ({
    id: m.id, email: m.email, ...face(m), met: m.met, vouched: JSON.parse(m.vouched).map((id) => names.get(id) || 'an earlier admin'),
    invited: m.created_at, joined: m.agreed_at,
  }));
}

/** The tags the library's own list already holds, by their lower-case spelling. */
async function tagsInLibrary(env) {
  const people = (await files(env, true)).get('governance/contributors.json');
  const { contributors } = JSON.parse(new TextDecoder().decode(await contents(env, people.id)));
  return new Map(contributors.map((p) => [String(p.handle).toLowerCase(), String(p.handle)]));
}

/**
 * Someone who was in the library before this website keeps the tag they have there. An admin has to say so,
 * because nobody may claim an existing tag for themselves. Returns the tag as the library spells it.
 */
async function keptTag(env, asked, already) {
  if (already?.joined_at && already.handle.toLowerCase() !== asked.toLowerCase()) throw new Stop(409, `They already have a tag here: ${already.handle}.`);
  const tag = (await tagsInLibrary(env)).get(asked.toLowerCase());
  if (!tag) throw new Stop(404, `Nobody in the library has the tag ${asked.slice(0, 40)}. Check the spelling, or leave it empty so they can choose one.`);
  const other = await env.DB.prepare(`SELECT id FROM members WHERE handle = ?1 AND id != ?2
      AND (status != 'removed' OR agreed_at IS NOT NULL OR EXISTS (SELECT 1 FROM changes WHERE member = members.id))`).bind(tag, already?.id ?? '').first();
  if (other) throw new Stop(409, `Someone on the member list already has the tag ${tag}.`);
  return tag;
}

/** One admin is enough for someone they have met. Someone known only online needs a second. */
export async function invite(env, admin, { email, name, met, tag }) {
  mustBeAdmin(admin);
  email = String(email || '').trim().toLowerCase();
  if (!EMAIL.test(email)) throw new Stop(400, "That doesn't look like an email address.");
  if (met !== 'in person' && met !== 'online') throw new Stop(400, 'Say whether you have met them in person or only online.');
  name = oneLine(name, 60, 'name') || null;
  const already = await env.DB.prepare('SELECT * FROM members WHERE email = ?1').bind(email).first();
  if (already && already.status !== 'removed') throw new Stop(409, 'That person is already on the list.');
  tag = String(tag ?? '').trim();
  if (tag) tag = await keptTag(env, tag, already);
  const status = met === 'online' ? 'waiting' : 'invited';
  // Someone coming back starts again as a contributor, whatever they were before.
  const id = already ? already.id : newId();
  const steps = [already
    ? env.DB.prepare("UPDATE members SET status = ?2, met = ?3, vouched = ?4, level = 'contributor', agreed_at = NULL WHERE id = ?1")
      .bind(id, status, met, JSON.stringify([admin.id]))
    : env.DB.prepare('INSERT INTO members (id, email, name, status, met, vouched, created_at) VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7)')
      .bind(id, email, name, status, met, JSON.stringify([admin.id]), now())];
  if (tag) {
    // Free it first from an invitation that came to nothing, such as one sent to a mistyped address.
    steps.push(env.DB.prepare("UPDATE members SET handle = NULL, joined_at = NULL WHERE handle = ?1 AND id != ?2 AND status = 'removed'").bind(tag, id),
      env.DB.prepare('UPDATE members SET handle = ?2, joined_at = COALESCE(joined_at, ?3) WHERE id = ?1').bind(id, tag, now()));
  }
  await change(env, steps, admin, 'invite', tag ? `${id} keeps-tag` : id);
  return { status, todo: status === 'waiting' ? 'A second admin needs to vouch for them.' : await told(env) };
}

async function find(env, id) {
  const member = await env.DB.prepare('SELECT * FROM members WHERE id = ?1').bind(String(id || '')).first();
  if (!member) throw new Stop(404, "That person isn't on the list.");
  return member;
}

export async function vouch(env, admin, id) {
  mustBeAdmin(admin);
  const member = await find(env, id);
  const vouched = JSON.parse(member.vouched);
  if (member.status !== 'waiting') throw new Stop(409, "They don't need a second admin.");
  if (vouched.includes(admin.id)) throw new Stop(409, 'A different admin needs to vouch for them.');
  await change(env, env.DB.prepare("UPDATE members SET status = 'invited', vouched = ?2 WHERE id = ?1 AND status = 'waiting'")
    .bind(member.id, JSON.stringify([...vouched, admin.id])), admin, 'vouch', member.id);
  return { status: 'invited', todo: await told(env) };
}

export async function remove(env, admin, id) {
  mustBeAdmin(admin);
  const member = await find(env, id);
  if (member.id === admin.id) throw new Stop(400, 'Ask another admin to remove you.');
  // Our list first: from this moment their sign-in stops working on both the website and the assistant connection.
  await change(env, env.DB.prepare("UPDATE members SET status = 'removed', level = 'contributor' WHERE id = ?1").bind(member.id), admin, 'remove', member.id);
  const todo = await told(env, member.email);
  // The library keeps its own note of who is an admin or reviewer. Lower that too, in case they ever return.
  if (member.level !== 'contributor' && member.handle) {
    try {
      await send(env, admin, {
        via: 'website', tool: '', action: 'set_member', title: `Remove ${member.handle}'s ${member.level} role`,
        data: { handle: member.handle, level: 'member', reviews: [] },
      });
    } catch (error) {
      // They are already locked out, so don't let this look as if nothing happened.
      console.error('remove role', error.message);
      return { status: 'removed', todo: [`${member.handle} is removed and locked out, but the library still lists their ${member.level} role.`, todo].filter(Boolean).join(' ') };
    }
  }
  return { status: 'removed', todo };
}

/** Lower levels take effect at once here. Higher ones wait until the library's own list agrees. */
export async function setLevel(env, admin, person, { level, reviews }) {
  mustBeAdmin(admin);
  const member = await find(env, person);
  if (!['contributor', 'reviewer', 'admin'].includes(level)) throw new Stop(400, 'Choose contributor, reviewer or admin.');
  if (member.status !== 'active') throw new Stop(409, "They haven't joined yet.");
  if (member.id === admin.id) throw new Stop(400, 'Ask another admin to change your level.');
  const kinds = level === 'contributor' ? [] : ['data', 'claims'].filter((k) => (Array.isArray(reviews) ? reviews : ['data', 'claims']).includes(k));
  if (level === 'reviewer' && !kinds.length) throw new Stop(400, 'Choose which reviews they may do.');
  const rank = { contributor: 0, reviewer: 1, admin: 2 };
  await change(env, env.DB.prepare('UPDATE members SET level = ?2 WHERE id = ?1').bind(member.id, rank[level] < rank[member.level] ? level : member.level),
    admin, 'level', `${member.id} ${level}`);
  const id = await send(env, admin, {
    via: 'website', tool: '', action: 'set_member', title: `Make ${member.handle} ${level === 'admin' ? 'an admin' : `a ${level}`}`,
    data: { handle: member.handle, level: { contributor: 'member', reviewer: 'trusted', admin: 'maintainer' }[level], reviews: kinds },
    effect: { member: member.id, level },
  });
  return { change: id };
}

/** A new member chooses their tag and agrees to the rules. They become active once the library has them. */
export async function join(env, member, { handle, name, agree }) {
  if (member.status !== 'invited') throw new Stop(409, "You've already joined.");
  if (agree !== true) throw new Stop(400, 'Please agree to the three rules first.');
  handle = String(handle || '').trim();
  if (!HANDLE.test(handle)) throw new Stop(400, 'A tag is 2 to 39 letters and numbers, with single hyphens between them.');
  name = oneLine(name, 60, 'name') || handle;
  if (/@|https?:|\d{3}[-. ]?\d{4}/.test(name)) throw new Stop(400, 'Leave contact details out of your name. Other members can see it.');
  const pending = await env.DB.prepare("SELECT id FROM changes WHERE member = ?1 AND action = 'join' AND status IN ('sending', 'checking')").bind(member.id).first();
  if (pending) return { change: pending.id };
  // A tag already in the library belongs to whoever has it there, even someone who isn't on our list,
  // because the library decides what a change may do from the tag on it.
  const taken = await tagsInLibrary(env);
  const other = await env.DB.prepare('SELECT id FROM members WHERE handle = ?1 AND id != ?2').bind(handle, member.id).first();
  const returning = Boolean(member.joined_at) && member.handle.toLowerCase() === handle.toLowerCase();
  if (other || (taken.has(handle.toLowerCase()) && !returning)) throw new Stop(409, 'Someone already uses that tag. Choose another.');
  if (member.joined_at && !returning) throw new Stop(409, `Use the tag you already have: ${member.handle}.`);
  await env.DB.prepare("UPDATE members SET handle = ?2, name = ?3, agreed_at = ?4 WHERE id = ?1 AND status = 'invited'").bind(member.id, returning ? member.handle : handle, name, now()).run();
  if (returning) {
    await env.DB.prepare("UPDATE members SET status = 'active' WHERE id = ?1 AND status = 'invited'").bind(member.id).run();
    return { joined: true };
  }
  const id = await send(env, { ...member, handle }, {
    via: 'website', tool: '', action: 'join', title: `Welcome ${handle}`, data: { name }, effect: { member: member.id, status: 'active' },
  });
  return { change: id };
}
