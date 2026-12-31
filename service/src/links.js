// The one-time links behind the side door in transfer.js.
export const LINK_SECONDS = 600;
export const KEEP_SECONDS = 24 * 3600; // long enough for the library's checks to collect it, even on a bad day
export const MAX_FILE = 20 * 1024 * 1024;

export async function fingerprint(secret) {
  const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(secret));
  return Array.from(new Uint8Array(hash), (b) => b.toString(16).padStart(2, '0')).join('');
}

/** Make a link. Only a fingerprint of it is kept, so reading the store doesn't reveal working links. */
export async function makeSecret(env, way, details, seconds = LINK_SECONDS) {
  const secret = btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(32)))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, '');
  await env.TRANSFERS.put(`${way}:${await fingerprint(secret)}`, JSON.stringify(details), { expirationTtl: seconds });
  return secret;
}

export const makeLink = async (env, way, details) => `${env.TRANSFER_URL}/${way}/${await makeSecret(env, way, details)}`;
