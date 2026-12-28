/* Runs the model away from the page, so the map stays smooth. Messages in: {run, id} and {pair, slot}. */
importScripts('model.js');
let model = null, wanted = 0, last = null, loaded = 0;

async function get(name) {
  const r = await fetch(name);
  if (!r.ok) throw new Error(`${name} did not load (${r.status})`);
  const parts = [], reader = r.body.getReader();
  for (;;) { const { done, value } = await reader.read(); if (done) break; parts.push(value); loaded += value.length; postMessage({ loaded }); }
  return JSON.parse(await new Blob(parts).text());
}
const plain = o => JSON.parse(JSON.stringify(o, (k, v) => ArrayBuffer.isView(v) ? Array.from(v) : v));

const ready = (async () => {
  const [a, b] = await Promise.all([get('model.json'), get('routes.json')]);
  model = new Model(await unpack({ ...a, ...b }));
  const zero = model.setup(model.zero);
  postMessage({ ready: { places: model.places, placeAt: model.placeAt, bus: model.bus, bg: model.bg, t0: model.t0, km: model.km, kind: model.kind, min: Float32Array.from(model.min0), cars: Float32Array.from(model.x0), full: model.fullness(model.x0, zero) } });
})().catch(e => postMessage({ failed: String(e.message || e) }));

onmessage = async e => {
  await ready;
  if (!model) return;
  if (e.data.run) {
    const id = wanted = e.data.id;
    await new Promise(r => setTimeout(r));
    if (id !== wanted) return;
    try {
      const r = await model.run(e.data.run, 24, async (round, moving) => { postMessage({ id, round, moving }); await new Promise(q => setTimeout(q)); return id !== wanted; });
      if (!r) return;
      last = r.c;
      postMessage({ id, done: { min: Float32Array.from(r.m), cars: Float32Array.from(r.x), full: model.fullness(r.x, r.c), fee: Float32Array.from(r.fee), other: r.c.bg, moving: r.miss, now: r.now, was: r.was, pairs: plain(r.pairs) } });
    } catch (err) { postMessage({ failed: String(err.message || err) }); }
  } else if (last) postMessage({ routes: model.routesOf(e.data.pair, e.data.slot, last), pair: e.data.pair, slot: e.data.slot });
};
