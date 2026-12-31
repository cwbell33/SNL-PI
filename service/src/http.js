// Answers and errors, in one place so every one carries the same protections.

/** A refusal whose message is safe and useful to show the person. */
export class Stop extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

const ALWAYS = {
  'Cache-Control': 'private, no-store',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'same-origin',
  'X-Frame-Options': 'DENY',
};

export function json(data, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { ...ALWAYS, 'Content-Type': 'application/json; charset=utf-8', 'Content-Security-Policy': "default-src 'none'" },
  });
}

/** Run a handler. A Stop becomes its message; anything else is logged and becomes a plain apology. */
export async function answer(work) {
  try {
    return await work();
  } catch (error) {
    if (error instanceof Stop) return json({ error: error.message }, error.status);
    console.error('fault', error && error.name, error && error.message);
    return json({ error: 'Something went wrong on our side. Nothing was changed.' }, 500);
  }
}

export async function body(request, limit) {
  const type = (request.headers.get('Content-Type') || '').split(';')[0].trim().toLowerCase();
  if (type !== 'application/json') throw new Stop(415, 'This needs to be sent as JSON.');
  if (Number(request.headers.get('Content-Length') || 0) > limit) throw new Stop(413, 'That is too large to send this way.');
  const text = await request.text();
  if (text.length > limit) throw new Stop(413, 'That is too large to send this way.');
  try {
    const data = JSON.parse(text);
    if (data && typeof data === 'object' && !Array.isArray(data)) return data;
  } catch { /* fall through */ }
  throw new Stop(400, "That couldn't be read.");
}

/** Only our own pages may make changes, so another website can't act as someone who is signed in. */
export function fromOurPage(request) {
  const site = request.headers.get('Sec-Fetch-Site');
  if (request.headers.get('Origin') !== new URL(request.url).origin || (site && site !== 'same-origin')) {
    throw new Stop(403, 'Changes can only be made from the library website.');
  }
}
