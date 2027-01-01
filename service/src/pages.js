// Interactive pages that members made, such as maps and models. They run their own code, so they have an
// address of their own: nothing here can save a change or see the member list, whatever a page tries.
import { mustBeActive, person } from './access.js';
import { answer, Stop } from './http.js';

const RULES = "default-src 'none'; script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdnjs.cloudflare.com; "
  + "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com data:; "
  + "img-src 'self' data: blob:; connect-src 'self'; worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'";

export default {
  fetch(request, env) {
    return answer(async () => {
      mustBeActive(await person(request, env));
      const { pathname } = new URL(request.url);
      if (request.method !== 'GET' && request.method !== 'HEAD') throw new Stop(405, "That isn't something this address does.");
      if (!pathname.startsWith('/files/')) throw new Stop(404, "There's nothing here. Interactive pages open from the library.");
      const found = await env.ASSETS.fetch(request);
      const shown = new Response(found.body, found);
      shown.headers.set('Content-Security-Policy', RULES);
      shown.headers.set('X-Content-Type-Options', 'nosniff');
      shown.headers.set('Referrer-Policy', 'no-referrer');
      shown.headers.set('Cross-Origin-Opener-Policy', 'same-origin');
      shown.headers.set('Cross-Origin-Resource-Policy', 'same-origin');
      shown.headers.set('Cache-Control', 'private, no-cache');
      return shown;
    });
  },
};
