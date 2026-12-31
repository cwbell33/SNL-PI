// A side door for files too big to pass through a conversation. It has no sign-in, because the command
// an assistant runs can't sign in, so it does almost nothing: a link works for one file, for ten
// minutes, and is far too long to guess. This service can't see the member list or the library.
import { answer, json, Stop } from './http.js';
import { fingerprint, KEEP_SECONDS, MAX_FILE } from './links.js';

const SECRET = /^\/(up|down)\/([A-Za-z0-9_-]{43})$/;

// A service's main file may only export the service itself, so everything shared lives in links.js.
export default {
  fetch(request, env) {
    return answer(async () => {
      const found = SECRET.exec(new URL(request.url).pathname);
      const link = found && { up: 'PUT', down: 'GET' }[found[1]] === request.method && `${found[1]}:${await fingerprint(found[2])}`;
      const details = link && await env.TRANSFERS.get(link, 'json');
      if (!details) throw new Stop(404, 'This link has expired or was already used. Ask for a new one.');
      if (found[1] === 'down') {
        const file = await env.TRANSFERS.get(details.file, 'stream');
        if (!file) throw new Stop(404, 'This link has expired. Ask for a new one.');
        return new Response(file, {
          headers: {
            'Content-Type': 'application/octet-stream', 'Content-Disposition': 'attachment', 'Cache-Control': 'no-store',
            'X-Content-Type-Options': 'nosniff', 'Content-Security-Policy': "sandbox; default-src 'none'",
          },
        });
      }
      const size = Number(request.headers.get('Content-Length'));
      if (!request.body || !Number.isInteger(size) || size <= 0) throw new Stop(411, 'Send the file with its size.');
      if (size > MAX_FILE) throw new Stop(413, 'That is over 20 MB. Send a script that downloads the data instead.');
      await env.TRANSFERS.delete(link);
      await env.TRANSFERS.put(`file:${details.id}`, request.body, { expirationTtl: KEEP_SECONDS, metadata: { member: details.member, size } });
      return json({ uploaded: details.id, size });
    });
  },
};
