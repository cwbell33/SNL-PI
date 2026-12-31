// The library is kept on GitHub. This file is the only one that talks to it, with a key that works on
// this one library and nothing else.
import { importPKCS8, SignJWT } from 'jose';
import { Stop } from './http.js';

const enc = new TextEncoder();
let pass = null; // { key, value, until }: the short-lived pass GitHub gives us for an hour
let listing = null; // { at, repo, files }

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

async function passFor(env) {
  if (pass && pass.key === env.GITHUB_INSTALLATION_ID && pass.until > Date.now()) return pass.value;
  const key = await importPKCS8(modernKey(env.GITHUB_PRIVATE_KEY || ''), 'RS256');
  const now = Math.floor(Date.now() / 1000);
  const proof = await new SignJWT({}).setProtectedHeader({ alg: 'RS256' }).setIssuer(String(env.GITHUB_APP_ID))
    .setIssuedAt(now - 30).setExpirationTime(now + 300).sign(key);
  const response = await send(env, `/app/installations/${env.GITHUB_INSTALLATION_ID}/access_tokens`, {
    method: 'POST', pass: proof,
    body: { repositories: [env.GITHUB_REPO.split('/')[1]], permissions: { contents: 'write' } },
  });
  if (!response.ok) throw new Error(`GitHub refused our key: ${response.status}`);
  const made = await response.json();
  pass = { key: env.GITHUB_INSTALLATION_ID, value: made.token, until: Date.parse(made.expires_at) - 5 * 60 * 1000 };
  return pass.value;
}

function send(env, path, { method = 'GET', pass: bearer, body, accept = 'application/vnd.github+json' } = {}) {
  return fetch((env.GITHUB_API || 'https://api.github.com') + path, {
    method,
    headers: {
      Accept: accept, Authorization: `Bearer ${bearer}`, 'User-Agent': 'member-library-service', 'X-GitHub-Api-Version': '2022-11-28',
      ...(body ? { 'Content-Type': 'application/json' } : {}),
    },
    body: body ? JSON.stringify(body) : undefined,
  });
}

async function repo(env, path, options = {}) {
  const response = await send(env, `/repos/${env.GITHUB_REPO}${path}`, { ...options, pass: await passFor(env) });
  if (response.ok || (options.missingIsFine && (response.status === 404 || response.status === 422))) return response;
  if (response.status === 403 || response.status === 429) throw new Stop(503, 'The library is busy. Try again in a few minutes.');
  throw new Error(`GitHub ${options.method || 'GET'} ${path.split('?')[0]}: ${response.status}`);
}

/** Every file in the library now: Map of path -> { id, size }. Remembered for a few seconds. */
export async function files(env, fresh = false) {
  if (!fresh && listing && listing.repo === env.GITHUB_REPO && Date.now() - listing.at < 15000) return listing.files;
  const found = await (await repo(env, '/git/trees/main?recursive=1')).json();
  if (found.truncated) throw new Error('the library has outgrown one file listing');
  listing = {
    at: Date.now(), repo: env.GITHUB_REPO,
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

/** For tests: forget what is remembered between requests. */
export function forget() {
  pass = null;
  listing = null;
}
