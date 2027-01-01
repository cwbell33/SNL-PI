// The library's connection to GitHub: which repository, and the key to it. The key is kept locked beside
// the member list, and what unlocks it (LOCK_KEY) is a Cloudflare secret that is never written down.
import { Stop } from './http.js';

const enc = new TextEncoder();
const MARK = enc.encode('github-key');
const toBytes = (text) => Uint8Array.from(atob(text), (c) => c.charCodeAt(0));
const toText = (bytes) => btoa(String.fromCharCode(...new Uint8Array(bytes)));
let held = null; // { value, until }

function locker(env) {
  if (!env.LOCK_KEY) throw new Error('LOCK_KEY is missing');
  return crypto.subtle.importKey('raw', toBytes(env.LOCK_KEY), 'AES-GCM', false, ['encrypt', 'decrypt']);
}

export async function lock(env, text) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  return `${toText(iv)}.${toText(await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData: MARK }, await locker(env), enc.encode(text)))}`;
}

export async function unlock(env, locked) {
  const [iv, text] = locked.split('.').map(toBytes);
  return new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv, additionalData: MARK }, await locker(env), text));
}

/** { repoId, app, installation, key }. Refuses, in words a member can use, until an admin has connected the library. */
export async function connection(env) {
  if (held && held.until > Date.now()) return held.value;
  const row = await env.DB.prepare('SELECT * FROM connection WHERE id = 1 AND connected_at IS NOT NULL').first();
  if (!row) throw Object.assign(new Stop(503, "Saving isn't connected yet, so nothing was changed."), { notConnected: true });
  held = { value: { repoId: row.repo_id, app: row.app_id, installation: row.installation_id, key: await unlock(env, row.locked_key) }, until: Date.now() + 5 * 60 * 1000 };
  return held.value;
}
