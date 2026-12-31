// Who is asking? Cloudflare Access checks the sign-in before this code runs, and signs a note saying who
// it is. The note is checked again here, so a mistake in Access's settings can't open the library.
import { createRemoteJWKSet, jwtVerify } from 'jose';
import { Stop } from './http.js';

const keys = new Map();

function keysOf(team) {
  if (!keys.has(team)) keys.set(team, createRemoteJWKSet(new URL(`${team}/cdn-cgi/access/certs`)));
  return keys.get(team);
}

/** The signed-in person's email address, in lower case. */
export async function signedInEmail(request, env) {
  if (!env.ACCESS_TEAM || !env.ACCESS_AUD) throw new Stop(503, "Sign-in isn't set up yet.");
  const note = request.headers.get('Cf-Access-Jwt-Assertion');
  if (!note) throw new Stop(401, 'Please sign in.');
  let claims;
  try {
    // The audience differs between the website and the assistant connection, so a sign-in made for one
    // can't be used on the other. That is what keeps an assistant from signing off work as a person.
    ({ payload: claims } = await jwtVerify(note, keysOf(env.ACCESS_TEAM), {
      issuer: env.ACCESS_TEAM, audience: env.ACCESS_AUD, algorithms: ['RS256'], requiredClaims: ['exp', 'email'],
    }));
  } catch (error) {
    if (error && /^ERR_J(WT|WS|WKS|OSE)/.test(error.code || '')) throw new Stop(401, 'Please sign in again.');
    throw error;
  }
  if (typeof claims.email !== 'string' || !claims.email.includes('@')) throw new Stop(401, 'Please sign in again.');
  return claims.email.toLowerCase();
}

/** The member behind a request. Being signed in isn't enough: they must be on our own list too. */
export async function person(request, env) {
  const email = await signedInEmail(request, env);
  const member = await env.DB.prepare('SELECT * FROM members WHERE email = ?1').bind(email).first();
  if (!member || member.status === 'removed' || member.status === 'waiting') {
    throw new Stop(403, "This email address isn't on the member list. Ask an admin to add you.");
  }
  return member;
}

export function mustBeActive(member) {
  if (member.status !== 'active') throw new Stop(403, 'Finish joining on the library website first.');
}

export function mustBeAdmin(member) {
  mustBeActive(member);
  if (member.level !== 'admin') throw new Stop(403, 'Only an admin can do this.');
}
