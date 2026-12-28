/* Tests how high a live robotaxi charge should start, and how many robotaxis it takes to measure traffic. About a minute and a half on four processors.

    node library/analysis/robotaxi-charge-ramp-up/run.mjs

Uses the small traffic model behind the driverless-car scenario app. Writes top_price.csv, average_price.csv and readings.csv.
*/
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const here = new URL('.', import.meta.url), app = new URL('../../visualizations/driverless-car-scenario-app/app/', here), require = createRequire(import.meta.url);
const { Model, unpack, T, HOURS, BG, KM } = require(fileURLToPath(new URL('model.js', app)));
const taxi = { empty: .45, ease: .65, capacity: 1, comfort: .125, who: 'av', where: 'all', price: 'lost', cap: 1, points: 100 };
const SHARES = [.02, .05, .1, .3], TOPS = ['none', 'flat 0.10', '0.25', '0.5', '1', '0.10 to 0.25', '0.10 to 0.50', '0.10 to 1.00'];

class Ramp extends Model {  // the price table by seconds lost per mile, but never above `top` or below `floor` dollars a mile
  wanted(x, m, c) {
    const fee = super.wanted(x, m, c);
    if (c.top) for (let i = 0; i < this.L; i++) for (let t = 0; t < T; t++) fee[i * T + t] = Math.max(Math.min(fee[i * T + t], c.top * this.km[i] / KM), (c.floor || 0) * this.km[i] / KM);
    return fee;
  }
  demand(c, from, to, each) {  // also counts commutes by robotaxi
    if (!each) return super.demand(c, from, to);
    this.rides = 0;
    return super.demand(c, from, to, (s, g, cars, moved, usual) => { if (g === 1 && s < this.R) this.rides += this.region[s] * cars; each(s, g, cars, moved, usual); });
  }
}
// dollars per mile driven by robotaxis, empty miles included, for commutes leaving in slots `from` to `to`
function average(m, r, from, to) {
  const size = new Float64Array(m.G); let miles = 0, paid = 0;
  for (let g = 0; g < m.G; g++) for (let j = m.superPtr[g]; j < m.superPtr[g + 1]; j++) size[g] += m.km[j];
  for (let s = 0; s < m.R; s++) for (let p = m.samplePtr[s]; p < m.samplePtr[s + 1]; p++) {
    let km = m.restKm[p * 3] + m.restKm[p * 3 + 1] + m.restKm[p * 3 + 2];
    for (let j = m.pathPtr[p]; j < m.pathPtr[p + 1]; j++) km += size[m.step[j]];
    for (let t = from; t < to; t++) miles += m.region[s] * m.N[1][s * T + t] * m.split[1][p * T + t] * km / KM * r.c.trip;
  }
  for (let s = 0; s < m.R; s++) for (let t = from; t < to; t++) paid += m.region[s] * m.N[1][s * T + t] * m.Q[1][s * T + t];
  return +(paid / miles).toFixed(4);
}
const load = async () => { const f = n => JSON.parse(readFileSync(new URL(n, app), 'utf8')); return new Ramp(await unpack({ ...f('model.json'), ...f('routes.json') })); };
const table = (file, rows) => writeFileSync(new URL(file, here), [Object.keys(rows[0]).join(','), ...rows.map(r => Object.values(r).join(','))].join('\n') + '\n');

if (process.argv[2] === 'part') {
  const m = await load();
  for (const top of process.argv[4].split(',')) {
    const share = +process.argv[3], p = { ...taxi, share };
    if (top === 'none') p.where = 'none'; else if (top === 'flat 0.10') { p.price = 'flat'; p.cap = .1; } else if (top.includes(' to ')) [p.floor, p.top] = top.split(' to ').map(Number); else p.top = +top;
    const r = await m.run(p), pct = k => +(100 * (r.now[k] / r.was[k] - 1)).toFixed(1);
    console.log(JSON.stringify({ robotaxi_share_of_car_trips: share, top_price_per_mile: top, delay_pct: pct('delay'), highway_delay_pct: pct('highway'), street_delay_pct: pct('street'),
      robotaxi_commutes: Math.round(m.rides), transit_commuters_change: Math.round(r.now.transit), paid_per_morning: Math.round(r.now.paid), prices: top === 'none' ? null : [average(m, r, 0, 1), average(m, r, 1, 7), average(m, r, 7, 8)], traffic_still_moving_pct: +(100 * r.miss).toFixed(2) }));
  }
} else {
  const out = await Promise.all(SHARES.map(share => new Promise((ok, no) => {
    const p = spawn(process.execPath, [fileURLToPath(import.meta.url), 'part', share, TOPS.join(',')], { stdio: ['ignore', 'pipe', 'inherit'] });
    let text = ''; p.stdout.on('data', d => { text += d; });
    p.on('close', code => code ? no(new Error('a part failed')) : ok(text.trim().split('\n').map(JSON.parse)));
  })));
  for (const rows of out) for (const r of rows) r.robotaxi_commutes_vs_no_charge_pct = +(100 * (r.robotaxi_commutes / rows[0].robotaxi_commutes - 1)).toFixed(1);
  const all = out.flat();
  table('average_price.csv', all.filter(r => r.prices).map(r => ({ robotaxi_share_of_car_trips: r.robotaxi_share_of_car_trips, top_price_per_mile: r.top_price_per_mile, leaving_5_to_6: r.prices[0], leaving_6_to_9: r.prices[1], leaving_9_to_10: r.prices[2] })));
  for (const r of all) delete r.prices;
  table('top_price.csv', all);

  // share of 7 to 9 a.m. delay that is on roads where at least `need` robotaxis pass every 15 minutes, if they are spread like other traffic
  const m = await load(), rows = [];
  for (const share of [.0025, .005, .01, .02, .05]) for (const need of [1, 3]) {
    const seen = [0, 0], all = [0, 0];
    for (let i = 0; i < m.L; i++) for (let t = 2; t < 6; t++) {
      const cars = m.x0[i * T + t] / HOURS[t] + m.bg[i] * BG[t], lost = cars * (m.min0[i * T + t] - m.t0[i]), k = m.kind[i] ? 1 : 0;
      all[k] += lost; if (cars * share / 4 >= need) seen[k] += lost;
    }
    rows.push({ robotaxi_share_of_traffic: share, passes_per_15_minutes: need, highway_delay_covered_pct: Math.round(100 * seen[0] / all[0]), street_delay_covered_pct: Math.round(100 * seen[1] / all[1]) });
  }
  table('readings.csv', rows);
}
