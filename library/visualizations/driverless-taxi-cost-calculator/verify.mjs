// Checks the calculator: its starting values and buttons against the datasets, and its totals against Morgan Stanley's.
//   node library/visualizations/driverless-taxi-cost-calculator/verify.mjs
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
const { START, cost } = createRequire(import.meta.url)("./app/model.js");
const root = new URL("../../datasets/", import.meta.url);
const table = path => {
  const [head, ...rows] = readFileSync(new URL(path, root), "utf8").trim().split("\n").map(line => [...line.matchAll(/("(?:[^"]|"")*"|[^,]*)(?:,|$)/g)].map(m => m[1].replace(/^"|"$/g, "")));
  return rows.map(r => Object.fromEntries(head.map((h, i) => [h, r[i]])));
};
const assumptions = table("robotaxi-cost-estimates/assumptions.csv"), compare = table("robotaxi-cost-estimates/comparisons.csv");
const figures = table("robotaxi-companies-and-city-rollouts/figures.csv"), miles = table("waymo-california-monthly-miles/monthly.csv");
const a = (what, who, when = "now") => +assumptions.find(r => r.assumption === what && r.who.startsWith(who))["value_" + when];
const f = item => +figures.find(r => r.company === "Waymo" && r.item === item).value;
const c = what => +compare.find(r => r.what === what).value;
const page = readFileSync(new URL("./app/index.html", import.meta.url), "utf8");
let bad = 0;
const near = (what, got, want, slack = 1e-9) => { const ok = Math.abs(got - want) <= slack; // a missing value fails too
  if (!ok) bad++; console.log(ok ? "ok  " : "FAIL", what, +got.toFixed(4), "source", +want.toFixed(4)); };
const { waymo, ms2025, ms2035, cheap } = START, MS = "Morgan Stanley", BE = "Becker";

for (const [s, when] of [[ms2025, "now"], [ms2035, "later"]]) {
  near(s.name + ": rides a day", s.rides, a("Rides per car per day", MS, when));
  near(s.name + ": car price", s.price, a("Price of the finished car", MS, when));
  near(s.name + ": insurance", s.insurance, a("Yearly insurance per car", MS, when));
  near(s.name + ": cars per remote worker", s.cars, a("Cars watched by one remote worker", MS, when));
  near(s.name + ": yearly total", cost(s).year, a("Yearly cost per car", MS, when), 60);
}
near("yearly wear, Morgan Stanley 2025", cost(ms2025).parts.car, a("Yearly wear on the car (depreciation)", MS));
near("Waymo rides a day", waymo.rides, f("Rides in one week") / f("Vehicles in fleet") / 7, 0.5);
near("Waymo cars per remote helper", waymo.cars, f("Fleet size when the remote-helper count was given") / f("Remote helpers on duty at any time"), 0.5);
near("Waymo Ojai price", waymo.price, f("Finished Ojai"));
const q = miles.filter(r => ["2026-07", "2026-08", "2026-09"].includes(r.month)), sum = k => q.reduce((t, r) => t + +r[k], 0);
near("average ride", waymo.trip, sum("miles_with_passenger") / sum("trips"), 0.06);
near("empty share, percent", waymo.empty, 100 * (1 - sum("miles_with_passenger") / sum("miles_total")), 0.6);
near("remote post", waymo.post, a("Remote safety oversight per year", "Nunes"));
near("miles a car lasts", waymo.life, a("Miles a car lasts", "Compostella", "later"));
const km = 1.609344, charge = a("Charging, before savings", BE) * .9 * .6 * .95, repair = a("Repairs, before savings", BE) * .65 * .75;
near("charging, repairs and battery per mile", waymo.running, km * (charge + repair + a("Battery", BE)), 0.005);
near("price of a cleaning", waymo.cleaning, a("Price of one cleaning", BE));
near("rides between cleanings", waymo.cleanEvery, a("Rides between cleanings", BE, "later"));
// 24 Swiss francs a day, at 0.985 francs a dollar, scaled by hourly pay of $35.70 in the US and $57.80 in Switzerland (the study's table A.10)
near("parking and overhead", waymo.other, a("Parking per car per year", BE) + 365 * a("Overhead and fleet management per car per day", BE) / 0.985 * 35.7 / 57.8, 50);
near("sum of parts equals the total", Object.values(cost(cheap).parts).reduce((x, y) => x + y), cost(cheap).year);
for (const [what, text] of [["Waymo published rate: starting charge", "9.49 +"], ["Waymo published rate: per mile", "1.23 * mi"], ["Waymo published rate: per minute", ".45 * min"], ["Human-driven app ride, price per mile", "2.8 * mi"], ["Owning and driving a new car, per year", "12863 / 15000"]]) {
  const n = +text.match(/\d*\.?\d+/)[0];
  near(what, page.includes(text) ? n : NaN, c(what));
}
// Uber and Lyft in Seattle
const { RIDESHARE, rideshare } = createRequire(import.meta.url)("./app/model.js");
const seattle = table("seattle-rideshare-fares/facts.csv"), r = key => +seattle.find(x => x.key === key).value;
near("least driver pay per minute", RIDESHARE.minute, r("pay_minute_seattle_2027"));
near("least driver pay per mile", RIDESHARE.mile, r("pay_mile_seattle_2027"));
near("least driver pay per trip", RIDESHARE.least, r("pay_least_seattle_2027"));
near("the company's share", RIDESHARE.keeps, r("uber_keeps_2024"));
near("a very short trip pays the least", rideshare(0.5, 2).driver, r("pay_least_seattle_2027"));
near("the comparison uses it", page.includes("rideshare(mi, min).fare") && page.includes("rideshare(mi, min).driver") ? 1 : 0, 1);
const ids = [...page.matchAll(/\bid="([\w-]+)"/g)].map(m => m[1]).concat(Object.keys(START.waymo));
near("no two parts of the page share an id", ids.length - new Set(ids).size, 0);
// the forecast tab
const { NOW, PATHS, DRIVERS, forecast } = createRequire(import.meta.url)("./app/forecast.js");
const better = table("robotaxi-cost-estimates/improvement.csv"), g = item => +better.find(r => r.item.startsWith(item)).value;
near("fleet in 2035, middle path", PATHS.middle.fleet, g("US robotaxis"));
near("car learning, slow path", PATHS.slow.car, g("Price drop per doubling of cars made: hybrid"));
near("car learning, fast path", PATHS.fast.car, g("Price drop per doubling of cars made: electric"));
near("base car", NOW.baseCar, g("Waymo Ojai before driving hardware"));
near("miles so far", NOW.miles, 1e6 * g("Driverless miles since service began"));
near("rides a day, slow path", PATHS.slow.rides, a("Rides per car per day", MS, "later"));
near("rides a day, fast path", PATHS.fast.rides, better.find(r => r.item === "Rides per week").value / better.find(r => r.item === "Vehicles").value / 7, 0.5);
const share = k => 100 * (1 - +k.miles_with_passenger / +k.miles_total), all = miles.map(share);
near("empty share, slow path", PATHS.slow.empty, Math.max(...all), 0.6);
near("empty share, fast path", PATHS.fast.empty, Math.min(...all), 0.6);
near("empty share, middle path", PATHS.middle.empty, 100 * (1 - miles.reduce((t, r) => t + +r.miles_with_passenger, 0) / miles.reduce((t, r) => t + +r.miles_total, 0)), 0.6);
near("every assumption is sorted once", new Set(DRIVERS.flatMap(d => d.ids)).size, Object.keys(START.waymo).length - 1);
near("forecast starts at today's cost", forecast(waymo, PATHS.middle)[0].c.perRide, cost(waymo).perRide);
near("no improvement means no change", forecast(waymo, { fleet: 350000, car: 0, insurance: 0, remote: 0, depot: 0, rides: 19, empty: 48, years: 5 }).at(-1).c.perRide, cost(waymo).perRide);
console.log(bad ? `${bad} FAILED` : "PASS");
process.exit(bad ? 1 : 0);
