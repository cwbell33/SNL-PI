// Runs the calculator's forecast, writes forecast.csv, and prints the evidence and the "what if" cases quoted in the README.
//   node library/analysis/driverless-taxi-cost-forecast/forecast.mjs
import { createRequire } from "node:module";
import { readFileSync, writeFileSync } from "node:fs";
const need = createRequire(import.meta.url), app = "../../visualizations/driverless-taxi-cost-calculator/app/";
const { START, cost } = need(app + "model.js"), { PATHS, CHANGES, forecast } = need(app + "forecast.js");
const now = START.waymo, r2 = x => x.toFixed(2);

const rows = [["path", "year", "us_fleet", "car_price", "insurance_per_car", "cars_per_remote_worker", "rides_per_day", "empty_percent", "dollars_per_mile_driven", "dollars_per_mile_with_rider", "dollars_per_ride"]];
for (const [k, p] of Object.entries(PATHS)) for (const x of forecast(now, p))
  rows.push([k, x.year, Math.round(x.fleet), Math.round(x.s.price), Math.round(x.s.insurance), x.s.cars.toFixed(1), x.s.rides.toFixed(1), x.s.empty.toFixed(1), r2(x.c.perDriven), r2(x.c.perRidden), r2(x.c.perRide)]);
writeFileSync(new URL("./forecast.csv", import.meta.url), rows.map(r => r.join(",")).join("\n") + "\n");
for (const r of rows.filter(r => [2026, 2030, 2035].includes(r[1]))) console.log(r.join("  "));

console.log("\nEach change alone, dollars per ride in 2035");
for (const [k, label] of CHANGES) console.log(label.padEnd(38), Object.values(PATHS).map(p => r2(forecast(now, p, k).at(-1).c.perRide - cost(now).perRide).padStart(6)).join("  "));

const show = (what, p) => { const c = forecast(now, { ...PATHS.middle, ...p }).at(-1).c; console.log(what.padEnd(52), r2(c.perDriven), r2(c.perRidden), r2(c.perRide)); };
console.log("\nMiddle path with one thing changed: per mile driven, per mile with a rider, per ride");
show("as is", {}); show("24 rides a day", { rides: 24 }); show("16 rides a day", { rides: 16 }); show("a fifth of the fleet growth (70,000 cars)", { fleet: 70000 });
show("insurance never falls", { insurance: 0 }); show("30% empty", { empty: 30 });

const lines = readFileSync(new URL("../../datasets/robotaxi-cost-estimates/improvement.csv", import.meta.url), "utf8").split("\n");
const v = (item, when = "") => +lines.find(l => l.includes("," + item + ",") || l.includes(`,"${item}",`) && l.includes(when)).match(/,(\d+(?:\.\d+)?),/)[1];
const m1 = v("Miles in the first period"), m2 = v("Miles in the second period"), doublings = Math.log2((m1 + m2) / m1);
console.log("\nWaymo insurance claims, drop per doubling of miles, and the chance of a gap this big if nothing had changed");
for (const [what, a, b] of [["property damage", v("Property damage claims, first period"), v("Property damage claims, second period")], ["injury", v("Injury claims, first period"), v("Injury claims, second period")]]) {
  const n = a + b, share = m1 / (m1 + m2);
  let chance = 0, choose = 1;
  for (let k = 0; k <= n; k++) { if (k >= a) chance += choose * share ** k * (1 - share) ** (n - k); choose = choose * (n - k) / (k + 1); }
  console.log(what.padEnd(18), (100 * (1 - (n / (m1 + m2) / (a / m1)) ** (1 / doublings))).toFixed(1) + "%", "chance", chance.toFixed(2));
}
const row = (item, when) => +lines.find(l => l.includes("," + item + ",") && l.includes(when)).split(",")[2];
console.log("\nWaymo rides per car per day");
for (const [rides, cars] of [["2025-05", "2025-05"], ["2026-02", "2025-12"], ["2026-03", "2025-12"], ["2026-03", "2026-04"], ["2026-12", "2026-12"]]) console.log("rides", rides, "cars", cars, (row("Rides per week", rides) / row("Vehicles", cars) / 7).toFixed(1));
