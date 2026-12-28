// What Seattle households would find cheapest as driverless cars spread, and what would shift the choice.
// Run from the repository folder (needs only Node): node library/analysis/seattle-household-car-choices/choices.mjs
// Run the fleet-vs-ownership compare.mjs first. Writes households.csv, transit_plus_rides.csv and tipping_points.csv beside this file and prints the rest.
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
const lib = new URL("../../", import.meta.url), here = new URL("./", import.meta.url), require = createRequire(import.meta.url), app = "visualizations/driverless-taxi-cost-calculator/app/";
const { START } = require(new URL(app + "model.js", lib).pathname);
const { PATHS, forecast } = require(new URL(app + "forecast.js", lib).pathname);
const csv = path => {
  const lines = readFileSync(new URL(path, lib), "utf8").trim().split("\n").map(l => [...l.matchAll(/("(?:[^"]|"")*"|[^,]*)(?:,|$)/g)].map(m => m[1].replace(/^"|"$/g, "").replaceAll('""', '"')));
  return lines.slice(1).map(r => Object.fromEntries(lines[0].map((k, i) => [k, r[i]])));
};
const save = (name, rows) => writeFileSync(new URL(name, here), [Object.keys(rows[0]).join(","), ...rows.map(r => Object.values(r).join(","))].join("\n") + "\n");
const F = Object.fromEntries(csv("datasets/car-ownership-facts/facts.csv").map(r => [r.key, +r.value]));
const local = csv("datasets/psrc-household-travel-survey/car_miles_by_household.csv").filter(r => r.place === "Seattle"), miles = k => +local.find(r => r.household === k).miles_a_year_per_car;
const TRIP = +csv("datasets/nhts-2022-car-annual-miles/driving_speed.csv")[0].average_miles, second = csv("datasets/nhts-2022-car-annual-miles/share_by_annual_miles.csv").filter(r => r.group.startsWith("least-used"));

// the average car and each ride, from the fleet-vs-ownership analysis (run its compare.mjs first)
const year = csv("analysis/driverless-fleet-vs-ownership/yearly_cost.csv"), at = m => +year.find(r => +r.miles === m).own_average_car;
// Local insurance: what Washington drivers spend, times how much more Seattle is quoted than the state, less the national spending already in the average car's cost.
const C = Object.fromEntries(csv("datasets/seattle-car-insurance-and-parking-costs/costs.csv").map(r => [r.key, +r.value]));
const median = l => { const a = [...l].sort((x, y) => x - y), n = a.length >> 1; return a.length % 2 ? a[n] : (a[n - 1] + a[n]) / 2; };
const over = ["iq", "nw", "ins", "mg"].map(k => C[k + "_seattle"] / C[k + "_wa"]), insurance = C.wa_spend_2024 * median(over), extra = insurance - C.us_spend_2024;
const PARK = median(["cityline", "lightbox", "kennedy", "fifteen", "jack"].map(k => C[k])); // dollars a month at five apartment buildings
const car = { fixed: at(0) + extra, mile: (at(15000) - at(0)) / 15000 }, pass = +year[0].ride_transit_pass;
const RIDES = { "Waymo's published fare": "ride_fare_today", "At cost today": "ride_cost_today", "At cost in 2035 middle path": "ride_cost_2035_middle", "At cost in 2035 fast path": "ride_cost_2035_fast" };
const price = Object.fromEntries(Object.entries(RIDES).map(([n, c]) => [n, +year.at(-1)[c] / 15000]));

// --- who lives here, and how many would find it cheaper to replace the least-used car with rides
const share = (m, col) => { const g = [{ under_miles: 0, share_of_cars: 0, share_of_miles: 0 }, ...second], i = g.findIndex(r => +r.under_miles >= m), a = g[i - 1], b = g[i]; return +a[col] + (b[col] - a[col]) * (m - a.under_miles) / (b.under_miles - a.under_miles); };
const all = F.seattle_households, two = all - F.seattle_no_car - F.seattle_one_car;
save("households.csv", [["No car", F.seattle_no_car, ""], ["One car", F.seattle_one_car, miles("1 car")], ["Two or more cars", two, miles("2 or more cars")]].map(([household, n, m]) => ({ household, households: n, share: (n / all).toFixed(3), miles_a_year_per_car: m })));

// --- one car: give it up, buy a transit pass, and spend what is left on rides
const mix = [];
for (const parking of [0, PARK]) for (const [ride, p] of Object.entries(price)) {
  const m = miles("1 car"), left = car.fixed + 12 * parking + car.mile * m - pass;
  mix.push({ miles_a_year: m, parking_a_month: parking, riding: ride, car_costs: Math.round(left + pass), left_after_pass: Math.round(left), miles_by_robotaxi: Math.round(left / p), share_of_miles: Math.min(1, left / p / m).toFixed(3) });
}
save("transit_plus_rides.csv", mix);

// --- what would shift the choice: miles a year below which rides beat owning the average car. Fee: a what-if of 20 cents a mile, empty miles included
const FEE = 0.2, tip = [];
const later = forecast(START.waymo, PATHS.middle).at(-1).s, empties = s => 1 + s.trip * s.empty / (100 - s.empty) / TRIP; // miles driven for each mile aboard
for (const [what, parking, onRides, onCars] of [["Nothing changes", 0, 0, 0], [`Parking costs $${PARK} a month`, PARK, 0, 0], ["20-cent fee on robotaxis only", 0, FEE, 0], ["20-cent fee on all driving", 0, FEE, FEE], ["Parking charge and fee on all driving", PARK, FEE, FEE]])
  tip.push({ change: what, ...Object.fromEntries([["at_waymo_fare", "Waymo's published fare", START.waymo], ["at_cost_2035_middle", "At cost in 2035 middle path", later]].map(([k, n, s]) => [k, Math.round((car.fixed + 12 * parking) / (price[n] + onRides * empties(s) - car.mile - onCars))])) });
save("tipping_points.csv", tip);

console.log(`Seattle: ${all} households; none ${(100 * F.seattle_no_car / all).toFixed(0)}%, one ${(100 * F.seattle_one_car / all).toFixed(0)}%, two or more ${(100 * two / all).toFixed(0)}% (${two})`);
console.log(`insurance: Seattle over Washington ${over.map(x => x.toFixed(2)).join(", ")}, middle ${median(over).toFixed(3)}; $${Math.round(insurance)} a car (${over.map(x => Math.round(C.wa_spend_2024 * x)).sort().join(", ")}), $${Math.round(extra)} over the US figure; parking $${PARK} a month`);
console.log(`average car $${car.fixed} + $${car.mile.toFixed(3)} a mile; at Seattle's ${miles("Any car")} miles $${Math.round(car.fixed + car.mile * miles("Any car"))}`);
console.table(local); console.table(mix); console.table(tip);
for (const [n, p] of Object.entries(price)) { const m = car.fixed / (p - car.mile); console.log(`  ${n}: $${p.toFixed(2)}; even at ${Math.round(m)} miles; ${(100 * share(m, "share_of_cars")).toFixed(0)}% of least-used second cars go less (national), with ${(100 * share(m, "share_of_miles")).toFixed(0)}% of those cars' miles; ${Math.round(two * share(m, "share_of_cars"))} Seattle homes if they match`); }
console.log(`miles on the road per mile aboard: ${empties(START.waymo).toFixed(2)} for ${TRIP}-mile trips, ${(100 / (100 - START.waymo.empty)).toFixed(2)} for ${START.waymo.trip}-mile trips; 2035 middle ${empties(later).toFixed(2)}, ${(100 / (100 - later.empty)).toFixed(2)}`);
