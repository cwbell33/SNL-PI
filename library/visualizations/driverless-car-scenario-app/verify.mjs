/* Compares the app's small model with the full one, case by case. About two minutes, after export.py; three parts run side by side.

    node library/visualizations/driverless-car-scenario-app/verify.mjs

Writes accuracy.csv (region totals, 24 cases) and trip_accuracy.csv (minutes by pair of areas, where the full model's road speeds were saved).
*/
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const here = new URL('.', import.meta.url), require = createRequire(import.meta.url);
const { Model, unpack } = require('./app/model.js');
const csv = p => { const [h, ...r] = readFileSync(new URL('../../analysis/autonomous-vehicle-congestion/' + p, here), 'utf8').trim().split('\n').map(x => [...x.matchAll(/(?:"([^"]*)"|([^,]*))(?:,|$)/g)].map(q => q[1] ?? q[2])); return r.map(x => Object.fromEntries(h.map((k, i) => [k, x[i]]))); };
const taxi = { share: .3, empty: .45, ease: .65, capacity: 1, comfort: .125, who: 'av', where: 'none', price: 'delay', cap: 1, points: 100 }, own = { ...taxi, share: 1, empty: 1 - 1 / 1.22 };
const CASES = {
  taxi5: { ...taxi, share: .05 }, taxi30: taxi, taxi30_low_empty: { ...taxi, empty: .2 }, taxi5_fee: { ...taxi, share: .05, where: 'all' }, taxi5_100_points: { ...taxi, share: .05, where: 'points' },
  taxi30_av_fee: { ...taxi, where: 'all' }, taxi30_main_roads: { ...taxi, where: 'main' }, taxi30_100_points: { ...taxi, where: 'points' }, taxi30_300_points: { ...taxi, where: 'points', points: 300 },
  taxi30_percent_full: { ...taxi, where: 'all', price: 'full' }, taxi30_seconds_lost: { ...taxi, where: 'all', price: 'lost' }, taxi30_highway_fee: { ...taxi, where: 'highways', who: 'all' },
  owned: own, owned_cap30: { ...own, capacity: 1.3 }, owned_cap50: { ...own, capacity: 1.5 }, owned_no_empty: { ...own, empty: 0 }, owned_cap30_no_empty: { ...own, empty: 0, capacity: 1.3 },
  owned_not_easier: { ...own, ease: 1 }, owned_no_new_trips: { ...own, comfort: 0 }, owned_more_new_trips: { ...own, comfort: .25 }, owned_highway_fee: { ...own, where: 'highways', who: 'all' },
  owned_fee: { ...own, where: 'all' }, owned_cap30_fee: { ...own, where: 'all', capacity: 1.3 }, capacity_only: { ...taxi, share: 0, capacity: 1.3 },
};
const learned = ['taxi5_fee', 'taxi30', 'taxi30_100_points', 'taxi30_av_fee', 'taxi30_main_roads', 'taxi30_highway_fee', 'taxi30_percent_full', 'owned', 'owned_cap50', 'owned_fee', 'owned_highway_fee'];
const KEYS = ['delay', 'highway', 'street', 'miles', 'car_commutes', 'transit', 'charge'], pct = (a, b) => 100 * (a / b - 1);

async function part(names) {
  const file = n => JSON.parse(readFileSync(new URL('app/' + n, here), 'utf8'));
  const m = new Model(await unpack({ ...file('model.json'), ...file('routes.json') }));
  const full = Object.fromEntries(csv('results.csv').map(r => [r.case, r])), fees = Object.fromEntries(csv('fees.csv').map(r => [r.case, r]));
  for (const n of names) {
    const t0 = Date.now(), r = await m.run(CASES[n]), a = r.now, b = r.was, f = full[n], ms = Date.now() - t0;
    const row = { case: n, used_to_find_routes: learned.includes(n) ? 'yes' : 'no', delay_app: pct(a.delay, b.delay), delay_full: +f.delay_pct, highway_app: pct(a.highway, b.highway), highway_full: +f.highway_delay_pct, street_app: pct(a.street, b.street), street_full: +f.street_delay_pct,
      miles_app: pct(a.miles, b.miles), miles_full: +f.vehicle_miles_pct, car_commutes_app: pct(a.cars, b.cars), car_commutes_full: +f.car_commutes_pct, transit_app: a.transit, transit_full: +f.transit_commuters_change, charge_app: a.paid, charge_full: fees[n] ? +fees[n].revenue_from_commuters : 0 };
    let trips = null;
    const saved = new URL(`raw/minutes_${n}.f4`, here);
    if (existsSync(saved)) {  // the same trips, timed on the full model's road speeds
      const q = readFileSync(saved), speeds = Float64Array.from(new Float32Array(q.buffer.slice(q.byteOffset, q.byteOffset + q.length))), c = m.setup(CASES[n]);
      m.costs(speeds, null, c);
      const want = m.pairs.map(() => [0, 0]), t = 4;
      for (let s = 0; s < m.S; s++) if (m.pairOf[s] !== 65535) c.groups.forEach((g, k) => { const w = m.cars[s] * g.share; want[m.pairOf[s]][0] += w * m.D[k][s * 8 + t]; want[m.pairOf[s]][1] += w; });
      let miss = 0, size = 0, worst = 0;
      r.pairs.forEach((p, i) => { const e = Math.abs(p.then[t] - want[i][0] / want[i][1]); miss += e; worst = Math.max(worst, e); size += Math.abs(want[i][0] / want[i][1] - p.now[t]); });
      trips = { case: n, pairs: r.pairs.length, average_change_minutes: size / r.pairs.length, average_miss_minutes: miss / r.pairs.length, worst_miss_minutes: worst };
    }
    console.log(JSON.stringify({ row, trips, note: `${r.rounds} rounds, ${(100 * r.miss).toFixed(1)}% still moving, ${ms} ms` }));
  }
  let riders = 0, drivers = 0;  // the table counts today's commutes the same way as the totals
  m.costs(m.min0, null, m.setup(m.zero)); m.demand(m.setup(m.zero), 0, m.R, (s, g, cars, moved, usual) => { drivers += usual; riders += usual * m.transit[s]; });
  if (Math.abs(drivers / m.measure0.cars - 1) > .001 || Math.abs(riders / m.bus.today - 1) > .05) throw new Error(`today's commutes don't add up: ${drivers} drivers, ${riders} riders`);
  const still = await m.run(m.zero, 2), most = Math.max(...still.pairs.map(p => Math.max(...p.then.map((v, t) => Math.abs(v - p.now[t])))));
  if (Math.abs(still.now.delay / still.was.delay - 1) > 1e-6 || most > 1e-6) throw new Error('changing nothing changed something');
}

if (process.argv[2] === 'part') await part(process.argv[3].split(','));
else {
  const names = Object.keys(CASES), got = [];
  await Promise.all([0, 1, 2].map(k => new Promise((ok, no) => {
    const p = spawn(process.execPath, [fileURLToPath(import.meta.url), 'part', names.filter((_, i) => i % 3 === k).join(',')], { stdio: ['ignore', 'pipe', 'inherit'] });
    let text = ''; p.stdout.on('data', x => { text += x; });
    p.on('close', code => { got.push(...text.trim().split('\n').map(x => JSON.parse(x))); code ? no(new Error('a part failed')) : ok(); });
  })));
  got.sort((a, b) => names.indexOf(a.row.case) - names.indexOf(b.row.case));
  const rows = got.map(g => g.row), trips = got.map(g => g.trips).filter(Boolean), save = (n, r) => writeFileSync(new URL(n, here), [Object.keys(r[0]).join(','), ...r.map(x => Object.values(x).map(v => typeof v === 'number' ? +v.toFixed(2) : v).join(','))].join('\n') + '\n');
  for (const { row: x, note } of got) console.log(x.case.padEnd(21), KEYS.map(k => `${k} ${x[k + '_app'].toFixed(k === 'transit' || k === 'charge' ? 0 : 1)}|${x[k + '_full'].toFixed(k === 'transit' || k === 'charge' ? 0 : 1)}`).join('  '), note);
  const off = (k, r) => { const e = r.map(x => Math.abs(x[k + '_app'] - x[k + '_full'])); return `average miss ${(e.reduce((a, b) => a + b) / e.length).toFixed(1)}, worst ${Math.max(...e).toFixed(1)}`; };
  const unseen = rows.filter(r => r.used_to_find_routes === 'no'), points = r => r.case.includes('points');
  for (const k of KEYS.slice(0, 6)) console.log(`${k}: ${off(k, rows)}; cases not used to find routes: ${off(k, unseen)}`);
  console.log('charge: app divided by full:', rows.filter(r => r.charge_full).map(r => `${r.case} ${(r.charge_app / r.charge_full).toFixed(2)}`).join(', '));
  console.log(trips.map(t => `trip minutes, ${t.case}: change averages ${t.average_change_minutes.toFixed(2)}, miss ${t.average_miss_minutes.toFixed(2)}, worst ${t.worst_miss_minutes.toFixed(1)}`).join('\n'));
  const e = rows.map(r => Math.abs(r.delay_app - r.delay_full)), fail = [];
  if (e.reduce((a, b) => a + b) / e.length > 2) fail.push('delay misses by more than 2 points on average');
  if (rows.some(r => Math.abs(r.car_commutes_app - r.car_commutes_full) > 1.5)) fail.push('car commutes miss by more than 1.5 points');
  if (rows.some(r => r.charge_full && !points(r) && Math.abs(r.charge_app / r.charge_full - 1) > .25)) fail.push('charge misses by more than a quarter');
  if (trips.some(t => t.average_miss_minutes > 1)) fail.push('trip minutes miss by more than a minute on average');
  console.log(fail.length ? 'FAIL: ' + fail.join('; ') : 'PASS: all four limits, and changing nothing changes nothing');
  save('accuracy.csv', rows); save('trip_accuracy.csv', trips);
  process.exitCode = fail.length ? 1 : 0;
}
