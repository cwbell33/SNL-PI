// The library is kept on GitHub. This file is the only one that talks to it, with a key that works on
// this one library and nothing else.
import { importPKCS8, SignJWT } from 'jose';
import { Stop } from './http.js';
import { connection } from './vault.js';

const enc = new TextEncoder();
let pass = null; // { key, value, repo, until }: the short-lived pass GitHub gives us for an hour, and the library's name now
let listing = null; // { at, files }

const fromBase64 = (text) => Uint8Array.from(atob(text), (c) => c.charCodeAt(0));

/** GitHub hands out its key in an older wrapping than browsers and Workers read. Put it in the newer one. */
export function modernKey(pem) {
  if (!pem.includes('BEGIN RSA PRIVATE KEY')) return pem;
  const inner = fromBase64(pem.replace(/-----[^-]+-----/g, '').replace(/\s+/g, ''));
  const size = (n) => (n < 128 ? [n] : n < 256 ? [0x81, n] : [0x82, n >> 8, n & 255]);
  const start = [0x02, 0x01, 0x00, 0x30, 0x0d, 0x06, 0x09, 0x2a, 0x86, 0x48, 0x86, 0xf7, 0x0d, 0x01, 0x01, 0x01, 0x05, 0x00];
  const octets = [0x04, ...size(inner.length)];
  const length = start.length + octets.length + inner.length;
  const all = new Uint8Array([0x30, ...size(length), ...start, ...octets, ...inner]);
  const label = 'PRIVATE KEY';
  return `-----BEGIN ${label}-----\n${btoa(String.fromCharCode(...all)).replace(/.{64}/g, '$&\n')}\n-----END ${label}-----`;
}

/** Shows GitHub that a request comes from this service. Good for five minutes. */
async function proof(app, key) {
  const now = Math.floor(Date.now() / 1000);
  return new SignJWT({}).setProtectedHeader({ alg: 'RS256' }).setIssuer(String(app)).setIssuedAt(now - 30).setExpirationTime(now + 300)
    .sign(await importPKCS8(key, 'RS256'));
}

async function passFor(env, { app, installation, key, repoId }) {
  const mine = `${app}/${installation}/${repoId}`;
  if (pass && pass.key === mine && pass.until > Date.now()) return pass;
  const response = await send(env, `/app/installations/${installation}/access_tokens`, {
    method: 'POST', pass: await proof(app, key),
    body: { repository_ids: [repoId], permissions: { contents: 'write' } },
  });
  if (!response.ok) throw new Error(`GitHub refused our key: ${response.status}`);
  const made = await response.json();
  // The name comes from GitHub each time, so renaming the repository doesn't break anything.
  pass = { key: mine, value: made.token, repo: made.repositories[0].full_name, until: Date.parse(made.expires_at) - 5 * 60 * 1000 };
  return pass;
}

function send(env, path, { method = 'GET', pass: bearer, body, accept = 'application/vnd.github+json' } = {}) {
  return fetch((env.GITHUB_API || 'https://api.github.com') + path, {
    method,
    headers: {
      Accept: accept, 'User-Agent': 'member-library-service', 'X-GitHub-Api-Version': '2022-11-28',
      ...(bearer ? { Authorization: `Bearer ${bearer}` } : {}), ...(body ? { 'Content-Type': 'application/json' } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
}

async function repo(env, path, options = {}) {
  const now = await passFor(env, await connection(env));
  const response = await send(env, `/repos/${now.repo}${path}`, { ...options, pass: now.value });
  if (response.ok || (options.missingIsFine && (response.status === 404 || response.status === 422))) return response;
  if (response.status === 403 || response.status === 429) throw new Stop(503, 'The library is busy. Try again in a few minutes.');
  throw new Error(`GitHub ${options.method || 'GET'} ${path.split('?')[0]}: ${response.status}`);
}

/** Trade GitHub's one-time code for a key made for this service (see connect.js). */
export async function newApp(env, code) {
  const response = await send(env, `/app-manifests/${code}/conversions`, { method: 'POST' });
  if (!response.ok) return null;
  const made = await response.json();
  return { id: String(made.id), slug: made.slug, owner: made.owner.login, key: modernKey(made.pem) };
}

/** What a new key really opens in this organization, or null if nothing has been chosen yet. */
export async function whatItOpens(env, { app, key, organization }) {
  const asking = async (path, options) => {
    const response = await send(env, path, options);
    if (!response.ok) throw new Error(`GitHub ${path.split('?')[0]}: ${response.status}`);
    return response.json();
  };
  const ours = await proof(app, key);
  const place = (await asking('/app/installations?per_page=100', { pass: ours })).find((p) => p.account.login.toLowerCase() === organization.toLowerCase());
  if (!place) return null;
  const { token } = await asking(`/app/installations/${place.id}/access_tokens`, { method: 'POST', pass: ours });
  const { total_count: count, repositories: [first] } = await asking('/installation/repositories?per_page=1', { pass: token });
  const opens = { installation: String(place.id), permissions: place.permissions, count, repo: first?.full_name, repoId: first?.id, private: first?.private === true };
  if (count !== 1) return opens;
  return { ...opens, isLibrary: (await send(env, `/repos/${first.full_name}/contents/governance/contributors.json`, { pass: token })).ok };
}

/** Every file in the library now: Map of path -> { id, size }. Remembered for a few seconds. */
export async function files(env, fresh = false) {
  if (!fresh && listing && Date.now() - listing.at < 15000) return listing.files;
  const found = await (await repo(env, '/git/trees/main?recursive=1')).json();
  if (found.truncated) throw new Error('the library has outgrown one file listing');
  listing = {
    at: Date.now(),
    files: new Map(found.tree.filter((f) => f.type === 'blob').map((f) => [f.path, { id: f.sha, size: f.size }])),
  };
  return listing.files;
}

export async function contents(env, id) {
  const response = await repo(env, `/git/blobs/${id}`, { accept: 'application/vnd.github.raw+json' });
  return new Uint8Array(await response.arrayBuffer());
}

/** Leave a change for the library's own checks, as a branch holding only the change (see tools/intake.py). */
export async function leave(env, id, change, parts) {
  const tree = [['change.json', JSON.stringify(change)], ...Object.entries(parts)]
    .map(([path, content]) => ({ path, mode: '100644', type: 'blob', content }));
  const made = await (await repo(env, '/git/trees', { method: 'POST', body: { tree } })).json();
  const commit = await (await repo(env, '/git/commits', { method: 'POST', body: { message: `Change ${id}`, tree: made.sha, parents: [] } })).json();
  await repo(env, '/git/refs', { method: 'POST', body: { ref: `refs/heads/change/${id}`, sha: commit.sha } });
  await startChecks(env);
}

/**
 * Ask GitHub to run the library's checks (.github/workflows/intake.yml). They take everything that is
 * waiting, so if one signal is lost the next one makes up for it.
 */
export async function startChecks(env) {
  try {
    await repo(env, '/dispatches', { method: 'POST', body: { event_type: 'change' } });
  } catch (error) {
    console.error('checks not started', error.message);
  }
}

/** Take back a change that may or may not have arrived. */
export async function takeBack(env, id) {
  await repo(env, `/git/refs/heads/change/${id}`, { method: 'DELETE', missingIsFine: true });
}

/** What the checks said about a change, or null while they are still running. */
export async function outcome(env, id) {
  const response = await repo(env, `/contents/result.json?ref=${encodeURIComponent(`result/${id}`)}`,
    { accept: 'application/vnd.github.raw+json', missingIsFine: true });
  return response.ok ? response.json() : null;
}

export async function clear(env, id) {
  await repo(env, `/git/refs/heads/result/${id}`, { method: 'DELETE', missingIsFine: true });
}

export const byteLength = (text) => enc.encode(text).length;
