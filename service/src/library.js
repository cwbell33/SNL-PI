// The members' website: the library's pages, and the small set of requests behind its buttons.
import { fixSignIn, isPanel, needsYou, overview } from './admin.js';
import { mustBeActive, person } from './access.js';
import { finishConnecting, startConnecting, takeKey } from './connect.js';
import { getChange, goodPath, listChanges, send, sendFiles, undo } from './changes.js';
import { contents, files } from './github.js';
import { answer, body, fromOurPage, json, Stop } from './http.js';
import { face, invite, join, listMembers, remove, setLevel, vouch } from './members.js';

const EDITABLE = /\.(md|csv|tsv|txt|json|geojson|py|r|sql|yml|yaml)$/i;
const MAX_EDIT = 512 * 1024;

const PAGE_RULES = "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
  + "connect-src 'self'; manifest-src 'self'; worker-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'";
// Members' own files are shown or downloaded, but nothing inside them may run on this address, where
// people are signed in. Interactive pages have an address of their own (pages.js).
const FILE_RULES = "sandbox; default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'";

const text = (value, limit) => String(value ?? '').slice(0, limit);
const project = (value) => {
  goodPath(`${value}/README.md`);
  return value;
};

/** Sign-offs: only from this website, always in the name of whoever is signed in. */
async function signOff(env, member, action, input) {
  mustBeActive(member);
  const where = project(input.project);
  const name = where.split('/')[2];
  const data = { project: where };
  let title;
  if (action === 'claim_check') {
    if (input.opened !== true) throw new Stop(400, 'Please confirm that you opened the source yourself.');
    Object.assign(data, { claim: text(input.claim, 8), claim_text: text(input.claim_text, 4000), result: text(input.result, 20), found: text(input.found, 600) });
    title = `Check claim ${data.claim} in ${name}`;
  } else if (action === 'opened_source') {
    if (input.opened !== true) throw new Stop(400, 'Please confirm that you opened the source yourself.');
    data.source = text(input.source, 4000);
    title = `Open a source for ${name}`;
  } else {
    if (input.read !== true) throw new Stop(400, 'Please confirm that you have read all of it.');
    title = `Confirm ${name} has been read and cleaned`;
  }
  return { change: await send(env, member, { via: 'website', tool: '', action, title, data, projects: [where] }) };
}

async function readForEdit(env, member, path) {
  mustBeActive(member);
  goodPath(path);
  const found = (await files(env, true)).get(path);
  if (!found) throw new Stop(404, "That file isn't in the library.");
  if (!EDITABLE.test(path) || found.size > MAX_EDIT) throw new Stop(415, "This file can't be edited on the website. Download it, or ask your assistant.");
  return { path, base: found.id, text: new TextDecoder('utf-8', { ignoreBOM: true }).decode(await contents(env, found.id)) };
}

/** Text files the website sends. Pictures and larger files go through an assistant for now. */
const fromPage = (list) => (Array.isArray(list) ? list : []).map((f) => ({
  path: f?.path, base: f?.base ?? null, content: f?.remove === true ? null : typeof f?.text === 'string' ? f.text : undefined,
}));

async function api(request, env, path) {
  const url = new URL(request.url);
  if (request.method !== 'GET' && request.method !== 'POST') throw new Stop(405, "That isn't something this address does.");
  if (request.method === 'POST') fromOurPage(request);
  const member = await person(request, env);
  const site = { via: 'website', tool: '' };
  if (request.method === 'GET') {
    if (path === 'me') {
      // Joining finishes once the library's checks have run, so look before answering.
      if (member.status === 'invited' && member.joined_at) return json({ ...face(member), keepsTag: true, assistant: env.ASSISTANT_URL || '' });
      if (member.status === 'invited' && member.handle) {
        await listChanges(env, { ...member, status: 'active', level: 'contributor' }, { mine: true, limit: 3 });
        return json({ ...face(await person(request, env)), assistant: env.ASSISTANT_URL || '' });
      }
      const waiting = member.level === 'admin' && member.status === 'active' ? { waiting: await needsYou(env, member) } : {};
      return json({ ...face(member), assistant: env.ASSISTANT_URL || '', ...waiting });
    }
    if (path === 'file') return json(await readForEdit(env, member, url.searchParams.get('path')));
    if (path === 'changes') return json(await listChanges(env, member, { mine: url.searchParams.get('mine') === '1', limit: url.searchParams.get('limit') }));
    if (path.startsWith('changes/')) return json(await getChange(env, member, path.slice(8)));
    if (path === 'members') return json(await listMembers(env, member));
    if (path === 'admin') return json(await overview(env, member));
    throw new Stop(404, "There's nothing here.");
  }
  const input = await body(request, 1024 * 1024);
  if (path === 'join') return json(await join(env, member, input));
  if (path === 'changes') return json({ change: await sendFiles(env, member, { ...site, title: input.title, note: input.note, items: fromPage(input.files) }) });
  if (path === 'undo') return json({ change: await undo(env, member, { ...site, id: input.change }) });
  if (path === 'claim-check') return json(await signOff(env, member, 'claim_check', input));
  if (path === 'opened-source') return json(await signOff(env, member, 'opened_source', input));
  if (path === 'cleaned') return json(await signOff(env, member, 'cleaned', input));
  if (path === 'members') return json(await invite(env, member, input));
  if (path === 'members/vouch') return json(await vouch(env, member, input.id));
  if (path === 'members/remove') return json(await remove(env, member, input.id));
  if (path === 'admin/connect/start') return json(await startConnecting(env, member, input, url.origin));
  if (path === 'admin/connect/key') return json(await takeKey(env, member, input));
  if (path === 'admin/connect/finish') return json(await finishConnecting(env, member));
  if (path === 'admin/sign-in') return json(await fixSignIn(env, member));
  if (path === 'members/level') return json(await setLevel(env, member, input.id, input));
  throw new Stop(404, "There's nothing here.");
}

async function page(request, env) {
  const member = await person(request, env);
  if (request.method !== 'GET' && request.method !== 'HEAD') throw new Stop(405, "That isn't something this address does.");
  const { pathname } = new URL(request.url);
  // Interactive pages run code that members wrote, so they open on an address where nobody is signed in to save.
  if (/^\/files\/.+\.html?$/i.test(pathname) && env.PAGES_URL) return Response.redirect(env.PAGES_URL + pathname, 302);
  const may = member.status === 'active' && member.level === 'admin';
  const instead = pathname === '/' ? '/index.html' : isPanel(pathname) && !may ? '/no-such-page' : null;
  const found = await env.ASSETS.fetch(instead ? new Request(new URL(instead, request.url), request) : request);
  const shown = new Response(found.body, found);
  // The admin page alone may send a form, and only to GitHub, to connect the library (see connect.js).
  const rules = may && isPanel(pathname) ? PAGE_RULES.replace("form-action 'none'", 'form-action https://github.com') : PAGE_RULES;
  shown.headers.set('Content-Security-Policy', pathname.startsWith('/files/') ? FILE_RULES : rules);
  shown.headers.set('X-Content-Type-Options', 'nosniff');
  shown.headers.set('Referrer-Policy', 'same-origin');
  shown.headers.set('X-Frame-Options', 'DENY');
  shown.headers.set('Cross-Origin-Opener-Policy', 'same-origin');
  shown.headers.set('Cross-Origin-Resource-Policy', 'same-origin');
  shown.headers.set('Cache-Control', 'private, no-cache');
  return shown;
}

export default {
  fetch(request, env) {
    const { pathname } = new URL(request.url);
    return answer(() => (pathname.startsWith('/api/') ? api(request, env, pathname.slice(5)) : page(request, env)));
  },
};
