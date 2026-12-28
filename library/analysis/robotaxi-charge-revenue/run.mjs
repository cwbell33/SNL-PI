/* What a charge on robotaxis would raise and the bus service it would buy. Seconds.

    node library/analysis/robotaxi-charge-revenue/run.mjs

Uses the calculator's own code, so the app and these tables always agree. Writes by_year.csv, by_size.csv and what_matters.csv.
*/
import { writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const app = '../../visualizations/driverless-taxi-cost-calculator/app/', require = createRequire(import.meta.url);
const { START } = require(app + 'model.js'), { PATHS, forecast } = require(app + 'forecast.js'), { CHARGES, FEES, REGION_MILES, raise, project } = require(app + 'charge.js');
const save = (name, rows) => writeFileSync(new URL(name, import.meta.url), [Object.keys(rows[0]).join(','), ...rows.map(r => Object.values(r).map(v => /,/.test(v) ? `"${v}"` : v).join(','))].join('\n') + '\n');
const run = (path, more = {}, plan = {}) => project(forecast(START.waymo, { ...PATHS[path], ...plan }), { ...FEES, ...more });
const out = x => ({ dollars_a_year: Math.round(x.net), bus_hours: Math.round(x.hours), more_metro_service_pct: x.more.toFixed(2) });

save('by_year.csv', Object.keys(PATHS).flatMap(p => ['plan', ...Object.keys(CHARGES)].flatMap(design => run(p, { design }).filter(x => x.year >= 2028).map(x =>
  ({ path: p, price: design, year: x.year, robotaxis_here: Math.round(x.cars), share_of_all_driving: x.part.toFixed(5), price_in_force: CHARGES[x.id].name, ...out(x) })))));
save('by_size.csv', [.02, .05, .1, .2].flatMap(part => Object.keys(CHARGES).map(id => { const x = raise(part * REGION_MILES, id, FEES);
  return { share_of_all_driving: part, price: CHARGES[id].name, ...out(x), delay_without_charge_pct: x.without.toFixed(1), delay_with_charge_pct: x.delay.toFixed(1), robotaxi_commutes_lost_pct: x.lost.toFixed(1) }; })));
const at = (name, ...a) => ({ change: name, ...out(run(...a).at(-1)) });
save('what_matters.csv', [at('Middle path, our proposal', 'middle'), at('Slow path', 'slow'), at('Fast path', 'fast'), at('Fast path, live price free to 25 cents', 'fast', { design: 'live25' }), at('Fast path, never below 10 cents, up to 25', 'fast', { design: 'floor25' }), at('Twice our share of US robotaxis', 'middle', { share: 2 * FEES.share }),
  at('Service starts two years later', 'middle', { start: FEES.start + 2 }), at('Live price from the start, free to 25 cents', 'middle', { design: 'live25' }), at('Live from the start, 10 cents to $1', 'middle', { design: 'floor100' }), at('Live from the start, 10 to 25 cents', 'middle', { design: 'floor25' }),
  at('Collecting it costs 25% instead of 10%', 'middle', { admin: 25 }), at('Bus hours at $196, what Metro budgeted for added service in 2025', 'middle', { hour: 196 })]);
