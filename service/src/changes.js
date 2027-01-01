// Sending a change, following it, and undoing it. The library's full rules are applied by
// tools/intake.py after the change arrives; the checks here catch the obvious things straight away.
import { mustBeActive } from './access.js';
import { byteLength, clear, files, leave, outcome, startChecks, takeBack } from './github.js';
import { Stop } from './http.js';
import { connection } from './vault.js';
import { KEEP_SECONDS, makeSecret } from './links.js';

const PLACE = /^library\/(questions|datasets|analysis|visualizations|maps)\/[a-z0-9][a-z0-9-]*\/[^\\\0]+$/;
const ID = /^[a-z0-9]{16,40}$/;
const DAY = 24 * 60 * 60 * 1000;
export const LIMITS = {
  filesPerChange: 100,
  uploadsPerChange: 25,
  bytesPerChange: 20 * 1024 * 1024,
  changesPerDay: 60,
  bytesPerDay: 60 * 1024 * 1024,
};

export function newId() {
  const letters = 'abcdefghijkmnpqrstuvwxyz23456789';
  return Array.from(crypto.getRandomValues(new Uint8Array(20)), (n) => letters[n % 32]).join('');
}

const now = () => new Date().toISOString();

export function oneLine(value, limit, what) {
  const text = String(value ?? '').replace(/\s+/g, ' ').trim();
  if (text.length > limit) throw new Stop(400, `Keep the ${what} under ${limit} characters.`);
  return text;
}

export function goodPath(path) {
  const parts = typeof path === 'string' ? path.split('/') : [];
  if (!PLACE.test(path || '') || parts.some((p) => !p || p.startsWith('.')) || path.length > 300) {
    throw new Stop(400, `${String(path).slice(0, 120)}: changes go in a project's own folder, such as library/datasets/my-data/README.md.`);
  }
  return path;
}

async function withinToday(env, member, bytes) {
  const since = new Date(Date.now() - DAY).toISOString();
  const used = await env.DB.prepare('SELECT COUNT(*) AS n, COALESCE(SUM(bytes), 0) AS b FROM changes WHERE member = ?1 AND created_at > ?2')
    .bind(member.id, since).first();
  if (used.n >= LIMITS.changesPerDay || used.b + bytes > LIMITS.bytesPerDay) {
    throw new Stop(429, "You've reached today's limit. It protects the library from mistakes. Ask an admin if you need more.");
  }
}

/** Record a change, hand it to the library's checks, and return its id. */
export async function send(env, member, { via, tool, action, title, note = '', data = {}, parts = {}, bytes = 0, projects = [], effect = null }) {
  const id = newId();
  await connection(env); // before anything is written down
  await withinToday(env, member, bytes);
  title = oneLine(title, 100, 'title');
  if (!title) throw new Stop(400, 'Give the change a short title.');
  note = oneLine(note, 600, 'note');
  await env.DB.prepare(`INSERT INTO changes (id, member, via, tool, action, title, projects, bytes, status, effect, created_at)
      VALUES (?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, 'sending', ?9, ?10)`)
    .bind(id, member.id, via, tool, action, title, JSON.stringify(projects), bytes, effect ? JSON.stringify(effect) : null, now()).run();
  try {
    await leave(env, id, { version: 1, id, member: member.handle, via, tool, action, title, note, data }, parts);
  } catch (error) {
    // If it can't be taken back either, it stays "checking", because it may have arrived after all.
    await takeBack(env, id);
    await finish(env, id, 'refused', ["it couldn't be sent, and nothing was changed. Try again"]);
    throw error;
  }
  await env.DB.prepare("UPDATE changes SET status = 'checking' WHERE id = ?1 AND status = 'sending'").bind(id).run();
  return id;
}

/** Add, replace or remove files. Each says which version it started from, so nobody overwrites work they haven't seen. */
export async function sendFiles(env, member, { via, tool, title, note, items }) {
  mustBeActive(member);
  if (!Array.isArray(items) || !items.length) throw new Stop(400, 'Nothing was changed.');
  if (items.length > LIMITS.filesPerChange) throw new Stop(400, `Send at most ${LIMITS.filesPerChange} files at a time.`);
  const have = await files(env, true);
  const listed = [], parts = {}, seen = new Set();
  let bytes = 0, uploads = 0;
  for (const [number, item] of items.entries()) {
    const path = goodPath(item.path);
    if (seen.has(path)) throw new Stop(400, `${path}: listed twice.`);
    seen.add(path);
    const current = have.get(path)?.id ?? null;
    const base = item.base ?? null;
    if (base !== current) {
      throw new Stop(409, current && !base ? `${path} already exists. Read it first, then send your version.`
        : `${path} changed after you opened it. Read the newest version, then send yours again.`);
    }
    if (item.content === null) {
      if (!current) throw new Stop(400, `${path} isn't in the library.`);
      if (path.split('/').length === 4 && path.endsWith('/README.md')) throw new Stop(403, "A whole project can't be deleted here. Ask an admin.");
      listed.push({ path, base, blob: null });
      continue;
    }
    const isText = typeof item.content === 'string';
    if (!isText && !item.content?.upload) throw new Stop(400, `${path}: has no content.`);
    if (!isText && ++uploads > LIMITS.uploadsPerChange) throw new Stop(400, `Send at most ${LIMITS.uploadsPerChange} uploaded files at a time.`);
    bytes += isText ? byteLength(item.content) : item.content.size;
    if (bytes > LIMITS.bytesPerChange) throw new Stop(413, 'That is over 20 MB altogether. Send a script that downloads the data instead.');
    if (isText) {
      parts[`files/${number}`] = item.content;
      listed.push({ path, base, blob: `files/${number}` });
    } else {
      // The library's checks collect it from the side door themselves. Passing it on from here would
      // take more processing time than the free plan allows.
      listed.push({ path, base, from: await makeSecret(env, 'down', { file: `file:${item.content.upload}` }, KEEP_SECONDS) });
    }
  }
  const projects = [...new Set(listed.map((f) => f.path.split('/').slice(0, 3).join('/')))];
  return send(env, member, { via, tool, action: 'files', title, note, data: { files: listed }, parts, bytes, projects });
}

async function finish(env, id, status, problems) {
  await env.DB.prepare("UPDATE changes SET status = ?2, problems = ?3, finished_at = ?4 WHERE id = ?1 AND status IN ('sending', 'checking')")
    .bind(id, status, JSON.stringify(problems), now()).run();
}

/** What a finished change also updates here, such as a new member becoming active. */
async function carryOut(env, effect) {
  if (!effect) return;
  const { member, level, status } = JSON.parse(effect);
  // Someone removed while the change was being checked stays removed.
  if (status === 'active') await env.DB.prepare("UPDATE members SET status = 'active', joined_at = ?2 WHERE id = ?1 AND status = 'invited'").bind(member, now()).run();
  if (level) await env.DB.prepare("UPDATE members SET level = ?2 WHERE id = ?1 AND status = 'active'").bind(member, level).run();
}

const STUCK = 15 * 60 * 1000;
const isStuck = (change) => !change.finished_at && Date.now() - Date.parse(change.created_at) > STUCK;
let lastNudge = 0;

/** Look up whether the checks have finished, and start them again if they seem to have been missed. */
export async function refresh(env, change) {
  if (change.status !== 'checking' && change.status !== 'sending') return change;
  const said = await outcome(env, change.id);
  if (!said) {
    if (isStuck(change) && Date.now() - lastNudge > STUCK) {
      lastNudge = Date.now();
      await startChecks(env);
    }
    return change;
  }
  const status = said.ok === true ? 'live' : 'refused';
  const problems = Array.isArray(said.problems) ? said.problems.map(String).slice(0, 50) : [];
  if (said.ok === true) await carryOut(env, change.effect);
  await finish(env, change.id, status, problems);
  await clear(env, change.id);
  return { ...change, status, problems: JSON.stringify(problems), finished_at: now() };
}

const COLUMNS = 'c.*, m.handle AS handle';

/** How a change looks from outside: no ids of people, no email addresses. */
export function shown(change) {
  return {
    id: change.id, title: change.title, by: change.handle, with: change.via === 'website' ? 'the website' : change.tool,
    kind: change.action, projects: JSON.parse(change.projects), status: change.status === 'sending' ? 'checking' : change.status,
    problems: JSON.parse(change.problems), sent: change.created_at, finished: change.finished_at,
    ...(isStuck(change) ? { stuck: true } : {}),
  };
}

export async function getChange(env, member, id) {
  mustBeActive(member);
  const change = ID.test(id || '') && await env.DB.prepare(`SELECT ${COLUMNS} FROM changes c JOIN members m ON m.id = c.member WHERE c.id = ?1`).bind(id).first();
  // What was wrong with a refused change is between the sender and the admins.
  if (!change || (change.member !== member.id && member.level !== 'admin' && change.status !== 'live')) throw new Stop(404, "There's no such change.");
  return shown(await refresh(env, change));
}

export async function listChanges(env, member, { mine = false, limit = 30 } = {}) {
  mustBeActive(member);
  const own = mine ? 'WHERE c.member = ?1' : member.level === 'admin' ? 'WHERE ?1 = ?1' : "WHERE (c.status = 'live' OR c.member = ?1)";
  const { results } = await env.DB.prepare(`SELECT ${COLUMNS} FROM changes c JOIN members m ON m.id = c.member ${own} ORDER BY c.created_at DESC LIMIT ?2`)
    .bind(member.id, Math.min(Math.max(1, Number(limit) || 30), 100)).all();
  let looked = 0;
  const out = [];
  for (const change of results) out.push(shown(!change.finished_at && ++looked <= 8 ? await refresh(env, change) : change));
  return out;
}

export async function undo(env, member, { via, tool, id }) {
  mustBeActive(member);
  const change = ID.test(id || '') && await env.DB.prepare('SELECT * FROM changes WHERE id = ?1').bind(id).first();
  if (!change || change.status !== 'live') throw new Stop(404, "That change isn't in the library.");
  // Only a person can undo someone else's work, so an assistant misled by something it read can't.
  if (change.member !== member.id && !(member.level === 'admin' && via === 'website')) {
    throw new Stop(403, "You can undo your own changes. An admin can undo someone else's, on the website.");
  }
  if (!['files', 'claim_check', 'opened_source', 'cleaned', 'undo'].includes(change.action)) throw new Stop(400, "That kind of change can't be undone here.");
  return send(env, member, { via, tool, action: 'undo', title: `Undo: ${change.title}`.slice(0, 100), data: { change: id }, projects: JSON.parse(change.projects) });
}
