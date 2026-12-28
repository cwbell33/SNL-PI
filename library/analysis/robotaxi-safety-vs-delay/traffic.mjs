/* Miles and delay by robotaxis and by everyone else, under each price. About 75 seconds on four processors.

    node library/analysis/robotaxi-safety-vs-delay/traffic.mjs

Uses the small traffic model behind the driverless-car scenario app. Writes traffic.csv, which weigh.py turns into dollars.
*/
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const here = new URL('.', import.meta.url), app = new URL('../../visualizations/driverless-car-scenario-app/app/', here), require = createRequire(import.meta.url);
const { Model, unpack, T, HOURS, BG, KM } = require(fileURLToPath(new URL('model.js', app)));
const taxi = { empty: .45, ease: .65, capacity: 1, comfort: .125, who: 'av', where: 'all', price: 'lost', cap: 1, points: 100 };
const SHARES = [.05, .3], PRICES = ['none', 'flat 0.10', '0 to 0.25', '0 to 1.00', '0.10 to 0.20', '0.10 to 0.25', '0.10 to 0.35', '0.10 to 0.50', '0.10 to 1.00'];

class Split extends Model {  // the ramp-up analysis's price limits, plus who drove each mile
  setup(p) { const c = super.setup(p); if (p.back) c.groups[0].share += p.back; return c; }
  wanted(x, m, c) {
    const fee = super.wanted(x, m, c);
    if (c.top) for (let i = 0; i < this.L; i++) for (let t = 0; t < T; t++) fee[i * T + t] = Math.max(Math.min(fee[i * T + t], c.top * this.km[i] / KM), c.floor * this.km[i] / KM);
    return fee;
  }
  demand(c, from, to, each) {
    if (!each) return super.demand(c, from, to);
    this.rides = this.usual = 0;
    return super.demand(c, from, to, (s, g, cars, moved, usual) => { if (g === 1 && s < this.R) { this.rides += this.region[s] * cars; this.usual += this.region[s] * usual; } each(s, g, cars, moved, usual); });
  }
}
// Miles and hours of delay for robotaxis and for everyone else. Traffic that isn't commuting follows the app's own rule for what robotaxis take over.
function split(m, r, share) {
  const { L, R, t0, km, bg, kind } = m, c = r.c, robot = c.groups[1], both = m.load(c);
  const other = m.load({ ...c, groups: [c.groups[0], { ...robot, trip: 0 }] });
  const swap = share * robot.trip * (1 + .15 * (1 - taxi.ease) / .35), some = swap / (1 - share + swap);
  const out = { robotaxi_miles: 0, robotaxi_highway_miles: 0, robotaxi_delay: 0, other_delay: 0, not_commuting_delay: 0 };
  // commutes by robotaxi: every mile of every route
  const size = new Float64Array(m.G), fast = new Float64Array(m.G);
  for (let g = 0; g < m.G; g++) for (let j = m.superPtr[g]; j < m.superPtr[g + 1]; j++) { size[g] += km[j] / KM; if (!kind[j]) fast[g] += km[j] / KM; }
  for (let s = 0; s < R; s++) for (let p = m.samplePtr[s]; p < m.samplePtr[s + 1]; p++) {
    let far = (m.restKm[p * 3] + m.restKm[p * 3 + 1] + m.restKm[p * 3 + 2]) / KM, quick = 0, cars = 0;
    for (let j = m.pathPtr[p]; j < m.pathPtr[p + 1]; j++) { far += size[m.step[j]]; quick += fast[m.step[j]]; }
    for (let t = 0; t < T; t++) cars += m.N[1][s * T + t] * m.split[1][p * T + t] * robot.trip;
    out.robotaxi_miles += cars * far; out.robotaxi_highway_miles += cars * quick;
  }
  let rest = m.restMiles[1] * c.bg;
  for (let i = 0; i < L; i++) for (let t = 0; t < T; t++) {
    const j = i * T + t, part = both[j] ? 1 - other[j] / both[j] : 0, else_ = bg[i] * BG[t] * c.bg * HOURS[t], late = (r.m[j] - t0[i]) / 60;
    out.robotaxi_delay += (r.x[j] * part + else_ * some) * late; out.other_delay += (r.x[j] * (1 - part) + else_ * (1 - some)) * late;
    out.not_commuting_delay += else_ * (1 - some * taxi.empty) * late;  // the part of other_delay and robotaxi_delay that isn't commuters, without empty robotaxis
    rest += else_ * km[i] / KM; if (!kind[i]) out.robotaxi_highway_miles += else_ * some * km[i] / KM;
  }
  out.robotaxi_miles += rest * some; out.other_miles = r.now.miles - out.robotaxi_miles;
  // delay on roads outside the sample is only a total, so it is shared out in the same proportions
  const up = r.now.delay / (out.robotaxi_delay + out.other_delay);
  out.robotaxi_delay *= up; out.other_delay *= up; out.not_commuting_delay *= up;
  return out;
}

if (process.argv[2] === 'part') {
  const f = n => JSON.parse(readFileSync(new URL(n, app), 'utf8')), m = new Split(await unpack({ ...f('model.json'), ...f('routes.json') })), share = +process.argv[3];
  for (const price of process.argv[4].split(',')) {
    const p = { ...taxi, share };
    if (price === 'none') p.where = 'none'; else if (price === 'flat 0.10') { p.price = 'flat'; p.cap = .1; } else [p.floor, p.top] = price.split(' to ').map(Number);
    let r = await m.run(p);
    const line = lost => console.log(JSON.stringify({ robotaxi_share_of_car_trips: share, price, riders_lost_go: lost, robotaxi_commutes: Math.round(m.rides), drove_before: Math.round(m.usual),
      delay_pct: +(100 * (r.now.delay / r.was.delay - 1)).toFixed(1), miles_before: Math.round(r.was.miles), delay_before: Math.round(r.was.delay), ...Object.fromEntries(Object.entries(split(m, r, share)).map(([k, v]) => [k, Math.round(v)])), traveler_gain: Math.round(r.now.gain), charges_paid: Math.round(r.now.paid) }));
    line('as the model has it');
    if (price !== '0.10 to 0.25' && price !== '0.10 to 1.00') continue;  // a harder test for the proposal and its old ceiling: everyone who drove before robotaxis goes back to driving
    p.back = share * Math.max(0, 1 - m.rides / m.usual);
    r = await m.run(p); line('back to driving');
  }
} else {
  const jobs = SHARES.flatMap(s => [[s, PRICES.slice(0, 5)], [s, PRICES.slice(5)]]);
  const out = await Promise.all(jobs.map(([share, prices]) => new Promise((ok, no) => {
    const p = spawn(process.execPath, [fileURLToPath(import.meta.url), 'part', share, prices.join(',')], { stdio: ['ignore', 'pipe', 'inherit'] });
    let text = ''; p.stdout.on('data', d => { text += d; });
    p.on('close', code => code ? no(new Error('a part failed')) : ok(text.trim().split('\n').map(JSON.parse)));
  })));
  const rows = out.flat();
  writeFileSync(new URL('traffic.csv', here), [Object.keys(rows[0]).join(','), ...rows.map(r => Object.values(r).join(','))].join('\n') + '\n');
}
