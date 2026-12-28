// What a mile costs by robotaxi and by owned car, how busy each is, and how fast owned cars could change over.
// Run from the repository folder (needs only Node): node library/analysis/driverless-fleet-vs-ownership/compare.mjs
// Writes yearly_cost.csv, break_even.csv and turnover.csv beside this file and prints the rest.
import { readFileSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
const require = createRequire(import.meta.url), lib = new URL("../../", import.meta.url), here = new URL("./", import.meta.url);
const app = "visualizations/driverless-taxi-cost-calculator/app/";
const { START, RIDESHARE, cost, rideshare } = require(new URL(app + "model.js", lib).pathname);
const { PATHS, forecast } = require(new URL(app + "forecast.js", lib).pathname);

const csv = path => {
  const lines = readFileSync(new URL(path, lib), "utf8").trim().split("\n").map(l => [...l.matchAll(/("(?:[^"]|"")*"|[^,]*)(?:,|$)/g)].map(m => m[1].replace(/^"|"$/g, "").replaceAll('""', '"')));
  return lines.slice(1).map(r => Object.fromEntries(lines[0].map((k, i) => [k, r[i]])));
};
const F = Object.fromEntries(csv("datasets/car-ownership-facts/facts.csv").map(r => [r.key, +r.value]));
const waymo = csv("datasets/waymo-california-monthly-miles/monthly.csv").map(r => Object.fromEntries(Object.entries(r).map(([k, v]) => [k, k === "month" ? v : +v])));
const figure = what => +csv("datasets/robotaxi-companies-and-city-rollouts/figures.csv").find(r => Object.values(r).includes("Waymo") && Object.values(r).includes(what)).value;
const speed = csv("datasets/nhts-2022-car-annual-miles/driving_speed.csv")[0], TRIP = +speed.average_miles, MPH = +speed.miles_per_hour;
const shares = csv("datasets/nhts-2022-car-annual-miles/share_by_annual_miles.csv");
const hourly = csv("datasets/psrc-household-travel-survey/car_trips_by_hour.csv").map(r => +r.weighted_share);
const TIME = +csv("datasets/usdot-value-of-travel-time/value_of_travel_time.csv").find(r => r.category === "General travel time" && r.subcategory === "Personal").dollars_per_person_hour_2023;
const usd = (x, d = 0) => "$" + x.toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d }), pct = (x, d = 0) => (100 * x).toFixed(d) + "%";
const save = (name, rows) => writeFileSync(new URL(name, here), [Object.keys(rows[0]).join(","), ...rows.map(r => Object.values(r).join(","))].join("\n") + "\n");

// --- owning: a yearly amount plus an amount per mile
const milesPerCar = F.us_miles / F.us_vehicles;
const pts = [[1e4, F.aaa_10k], [1.5e4, F.aaa_15k], [2e4, F.aaa_20k]].map(([m, c]) => [m, m * c]); // new car: straight line through AAA's three totals
const mx = pts.reduce((a, p) => a + p[0], 0) / 3, my = pts.reduce((a, p) => a + p[1], 0) / 3;
const newMile = pts.reduce((a, p) => a + (p[0] - mx) * (p[1] - my), 0) / pts.reduce((a, p) => a + (p[0] - mx) ** 2, 0);
const ownNew = { fixed: my - newMile * mx, mile: newMile };
const perVehicle = (F.bls_purchase + F.bls_gas + F.bls_other) / F.bls_vehicles; // average car people actually have, any age
const avgMile = F.bls_gas / F.bls_vehicles / milesPerCar + F.aaa_repairs;
const ownAverage = { fixed: perVehicle - avgMile * milesPerCar, mile: avgMile };
// self-driving car for sale: AAA's yearly rates applied to its price, plus the subscription; our calculator's charging and repairs
const ratio = F.cybercab_price / F.aaa_price, wear = (newMile - F.aaa_fuel - F.aaa_repairs) * ratio; // value lost per extra mile
const cyberAt15k = ratio * (F.aaa_depreciation + F.aaa_finance + F.aaa_taxes) + F.aaa_insurance + 12 * F.cybercab_monthly + 15000 * START.waymo.running;
const cyberMile = START.waymo.running + wear, ownCyber = { fixed: cyberAt15k - 15000 * cyberMile, mile: cyberMile };
const year = (o, m) => o.fixed + o.mile * m;

// --- riding: cost per mile aboard for a trip as long as the average car trip. Empty miles per ride stay as they are.
const rideCost = (s, trip) => { const c = cost(s), empty = s.trip * s.empty / (100 - s.empty); return c.perDriven * (trip + empty) / trip; };
const minutes = trip => trip === START.waymo.trip ? 3 * trip : 60 * trip / MPH; // short city trips at 20 miles an hour, as in the calculator
const comp = csv("datasets/robotaxi-cost-estimates/comparisons.csv"), rate = w => +comp.find(r => r.what === "Waymo published rate: " + w).value;
const fare = (trip, min = minutes(trip)) => (rate("starting charge") + rate("per mile") * trip + rate("per minute") * min) / trip;
const ride2035 = (p, trip) => rideCost(forecast(START.waymo, PATHS[p]).at(-1).s, trip); // the forecast's settings for 2035
const uber = trip => rideshare(trip, minutes(trip)).fare / trip;
// bus and train: one adult fare divided by the average local trip; a monthly pass caps what one rider pays in a year
const T = Object.fromEntries(csv("datasets/puget-sound-transit-fares-2025/facts.csv").map(r => [r.key, +r.value])), lengths = csv("datasets/psrc-household-travel-survey/transit_trip_length.csv");
const busTrip = +lengths.find(r => r.trips === "All bus and train trips" && r.survey_years === "2023-2025").average_miles, busMile = T.metro_adult / busTrip, passYear = 12 * T.month_pass;
const rides = [["Uber or Lyft in Seattle", uber(TRIP), uber(START.waymo.trip)], ["Waymo's published fare", fare(TRIP), fare(START.waymo.trip)], ["Cost today", rideCost(START.waymo, TRIP), rideCost(START.waymo, START.waymo.trip)],
  ...["slow", "middle", "fast"].map(p => [`Cost in 2035, ${p} path`, ride2035(p, TRIP), ride2035(p, START.waymo.trip)]), ["Bus or train fare", busMile, busMile]];

// --- miles a year at which owning and riding cost the same, and how many cars are driven less
const under = (group, col, m) => {
  const g = [{ under_miles: 0, share_of_cars: 0, share_of_miles: 0 }, ...shares.filter(r => r.group === group)], i = g.findIndex(r => +r.under_miles >= m);
  if (i < 0) return null; // above the table
  const a = g[Math.max(0, i - 1)], b = g[i]; return i === 0 ? 0 : +a[col] + (b[col] - a[col]) * (m - a.under_miles) / (b.under_miles - a.under_miles);
};
const even = [];
for (const [name, perMile] of rides) for (const [car, o] of [["average car", ownAverage], ["new car", ownNew]]) {
  const m = o.fixed / (perMile - o.mile), s = (g, c) => { const v = under(g, c, m); return v === null ? "over 20000 miles" : v.toFixed(3); };
  even.push({ riding: name.replaceAll(",", ""), dollars_per_mile: perMile.toFixed(2), instead_of: car, break_even_miles: Math.round(m),
    share_of_cars_driven_less: s("all cars", "share_of_cars"), share_of_miles_in_those_cars: s("all cars", "share_of_miles"), share_of_second_cars_driven_less: s("least-used car in homes with two or more", "share_of_cars") });
}
save("break_even.csv", even);
const yearly = [];
for (let m = 0; m <= 15000; m += 1000) yearly.push({ miles: m, own_average_car: Math.round(year(ownAverage, m)), own_new_car: Math.round(year(ownNew, m)), own_cybercab: Math.round(year(ownCyber, m)),
  ride_uber_lyft: Math.round(rides[0][1] * m), ride_fare_today: Math.round(rides[1][1] * m), ride_cost_today: Math.round(rides[2][1] * m), ride_cost_2035_slow: Math.round(rides[3][1] * m), ride_cost_2035_middle: Math.round(rides[4][1] * m), ride_cost_2035_fast: Math.round(rides[5][1] * m), ride_transit_fare: Math.round(busMile * m), ride_transit_pass: passYear });
save("yearly_cost.csv", yearly);

// --- Uber and Lyft in Seattle: estimates for common trips, and checks against fares other people report
const S = Object.fromEntries(csv("datasets/seattle-rideshare-fares/facts.csv").map(r => [r.key, +r.value])), local = csv("datasets/psrc-household-travel-survey/ride_hail_trips.csv");
const trips = [];
for (const [miles, min] of [[2, 8], [START.waymo.trip, 3 * START.waymo.trip], [5, 16], [10, 25], [TRIP, 60 * TRIP / MPH]]) {
  const e = rideshare(miles, min);
  trips.push({ miles, minutes: min.toFixed(0), driver_pay_floor: e.driver.toFixed(2), fare_if_company_keeps_20_percent: rideshare(miles, min, 0.2).fare.toFixed(2), estimated_fare: e.fare.toFixed(2), estimated_fare_per_mile: (e.fare / miles).toFixed(2),
    waymo_published_rate: (fare(miles, min) * miles).toFixed(2), website_uberx_low: S[`site_uberx_${miles}_low`] ?? "", website_uberx_high: S[`site_uberx_${miles}_high`] ?? "" });
}
save("seattle_rideshare.csv", trips);

// --- how fast owned cars could change over. Sales shares are what-ifs of ours: straight lines from zero in 2026 through 2035 to 2045
const CASES = { slow: [0.04, 0.25], middle: [0.2, 0.6], fast: [0.5, 1] }, turn = [];
const stock = { slow: 0, middle: 0, fast: 0 };
for (let y = 2027; y <= 2045; y++) for (const [c, [a, b]] of Object.entries(CASES)) {
  const sold = y <= 2035 ? a * (y - 2026) / 9 : a + (b - a) * (y - 2035) / 10;
  stock[c] += sold * F.us_new;
  turn.push({ year: y, path: c, share_of_new_cars: sold.toFixed(3), share_of_all_cars: (stock[c] / F.us_vehicles).toFixed(4) });
}
save("turnover.csv", turn);

// --- print
const w = START.waymo, c = cost(w), last = waymo.at(-1), q2 = waymo.filter(r => ["2026-04", "2026-05", "2026-06"].includes(r.month)), sum = k => q2.reduce((a, r) => a + r[k], 0);
const rideMin = 60 * F.waymo_hours_2025 / F.waymo_trips_2025, fleet = figure("Vehicles in fleet"), perDay = figure("Rides in one week") / 7 / fleet, perYear = figure("Miles driven each week") * 365 / 7 / fleet;
console.log("OWNING, a year plus a mile");
for (const [n, o] of [["average car", ownAverage], ["new car", ownNew], ["Cybercab", ownCyber]]) console.log(`  ${n}: ${usd(o.fixed)} + ${usd(o.mile, 3)}; per mile at 5,000 ${usd(year(o, 5e3) / 5e3, 2)}, 10,000 ${usd(year(o, 1e4) / 1e4, 2)}, 15,000 ${usd(year(o, 1.5e4) / 1.5e4, 2)} (${usd(year(o, 1.5e4))})`);
console.log(`  average car: ${usd(perVehicle)} a year, ${Math.round(milesPerCar)} miles`);
console.log("RIDING, per mile aboard: average car trip of", TRIP, "miles; Waymo's average of", w.trip);
for (const [n, a, b] of rides) console.log(`  ${n}: ${usd(a, 2)}; ${usd(b, 2)}`);
console.log(`  with a ${usd(F.cybercab_price)} car: ${usd(rideCost({ ...w, price: F.cybercab_price }, TRIP), 2)}; ${usd(rideCost({ ...w, price: F.cybercab_price }, w.trip), 2)}`);
console.table(even);
console.log("  if owning also means $100 a month for parking, the average car breaks even at", rides.map(([n, r]) => `${n} ${Math.round((ownAverage.fixed + 1200) / (r - ownAverage.mile))}`).join("; "));
console.log("UBER AND LYFT IN SEATTLE"); console.table(trips); console.table(local);
const pay = (y, m, t) => S[`pay_mile_seattle_${y}`] * m + S[`pay_minute_seattle_${y}`] * t, floorMin = ((S.uber_fare_2024 - S.uber_keeps_dollars_2024) - S.pay_mile_seattle_2024 * S.trip_miles_2024) / S.pay_minute_seattle_2024;
console.log(`  2024 average fare ${usd(S.uber_fare_2024, 2)} over ${S.trip_miles_2024} miles: ${usd(S.uber_fare_2024 / S.trip_miles_2024, 2)} a mile. Drivers got ${usd(S.uber_fare_2024 - S.uber_keeps_dollars_2024, 2)}, the floor for ${floorMin.toFixed(1)} minutes (${(60 * S.trip_miles_2024 / floorMin).toFixed(0)} mph)`);
console.log(`  same trip at 2027 rates: ${usd(rideshare(S.trip_miles_2024, floorMin).fare, 2)}; union's 10-mile example at 2025 rates ${usd(pay(2025, 10, 20) / (1 - S.uber_keeps_2024), 2)} against ${usd(S.union_10_mile, 2)}`);
const fees = S.fee_license + S.fee_access + S.fee_tax + S.fee_benefits + S.center_fee, t43 = rideshare(4.3, 12.9), out43 = (S.pay_mile_outside_2027 * 4.3 + S.pay_minute_outside_2027 * 12.9) / (1 - S.uber_keeps_2024);
console.log(`  4.3 miles: driver ${usd(t43.driver, 2)}, company ${usd(t43.fare - t43.driver, 2)} including ${usd(fees, 2)} of government fees; company share at 42%: ${usd(rideshare(4.3, 12.9, 0.42).fare, 2)}; outside Seattle ${usd(out43, 2)}; robotaxi cost ${usd(cost(START.waymo).perRide, 2)}; Waymo's rate ${usd(4.3 * fare(4.3), 2)}`);
console.log(`  5 miles, 15 minutes: driver floor ${usd(rideshare(5, 15).driver, 2)} against RideWise's ${usd(S.ridewise_5_mile)}; Uber's sample ${usd(S.uber_sample_total, 2)}; 5 miles, 20 minutes: ${usd(rideshare(5, 20).fare, 2)}; 30 minutes at 20 mph: ${usd(rideshare(10, 30).fare, 2)} against ${usd(S.lender_30_minutes)}`);
console.log("TRANSIT");
const ntd = csv("datasets/ntd-puget-sound-transit-fares-and-costs/fares_and_costs.csv").filter(r => ["MB", "CB", "RB", "TB", "LR", "SR", "CR"].includes(r.mode)), total = (y, k) => ntd.filter(r => r.year === y).reduce((n, r) => n + +r[k], 0);
console.log(`  ${usd(T.metro_adult, 2)} over ${busTrip} miles: ${usd(busMile, 3)} a mile; pass ${usd(passYear)} a year, cheaper above ${Math.round(passYear / busMile)} miles or ${passYear / T.metro_adult} rides; 11.45-mile trips ${usd(T.metro_adult / TRIP, 2)}`);
for (const r of lengths) console.log(`  ${r.trips}, ${r.survey_years}: ${r.average_miles} miles, ${usd(T.metro_adult / r.average_miles, 2)} a mile`);
for (const n of [1, 2, 3, 4]) console.log(`  ${n} rider(s): even with the average car at ${Math.round(ownAverage.fixed / (n * busMile - ownAverage.mile))} miles; with ${n} pass(es) at ${Math.round((n * passYear - ownAverage.fixed) / ownAverage.mile)}`);
for (const y of ["2024", "2025"]) console.log(`  ${y}: ${(total(y, "passenger_miles") / total(y, "unlinked_passenger_trips")).toFixed(1)} miles a boarding; per passenger mile ${usd(total(y, "fare_revenues_earned") / total(y, "passenger_miles"), 2)} in fares, ${usd(total(y, "total_operating_expenses") / total(y, "passenger_miles"), 2)} to run; ${usd(total(y, "fare_revenues_earned") / total(y, "unlinked_passenger_trips"), 2)} in fares a boarding; fares cover ${(100 * total(y, "fare_revenues_earned") / total(y, "total_operating_expenses")).toFixed(0)}%`);
console.log("HOW BUSY");
console.log(`  Waymo: ${perDay.toFixed(1)} rides a day x ${rideMin.toFixed(1)} min = ${(perDay * rideMin / 60).toFixed(1)} hours with a rider; California ${(sum("trips") / 91 / F.waymo_ca_fleet).toFixed(1)} rides, ${(sum("trips") / 91 / F.waymo_ca_fleet * rideMin / 60).toFixed(1)} hours`);
console.log(`  average car: ${(milesPerCar / 365 / MPH).toFixed(1)} hours a day`);
console.log(`  Waymo: ${Math.round(perYear)} miles a year, ${(perYear / milesPerCar).toFixed(1)} times the average car; with riders ${(perYear * (1 - last.empty_share) / milesPerCar).toFixed(1)} times`);
console.log(`  waiting between trips: ${(60 * last.waiting_hours / last.trips).toFixed(0)} min in ${last.month}; low ${Math.min(...waymo.map(r => 60 * r.waiting_hours / r.trips)).toFixed(0)}`);
console.log(`  a fleet sized for the busiest hour of Puget Sound car trips averages ${pct(1 / 24 / Math.max(...hourly))} of that load over 24 hours; over the 16 hours from 6 a.m. ${pct(hourly.slice(6, 22).reduce((a, x) => a + x, 0) / 16 / Math.max(...hourly))}`);
console.log(`COST OF A WAYMO YEAR ${usd(c.year)}: ` + Object.entries(c.parts).map(([k, v]) => `${k} ${pct(v / c.year)}`).join(", ") + `; car per mile driven ${usd(c.parts.car / c.driven, 2)}, new car ${usd((F.aaa_depreciation + F.aaa_finance) / 15000, 2)}`);
console.log(`NOT DRIVING: ${Math.round(15000 / MPH)} hours a year at 15,000 miles; at 30% of ${usd(TIME, 2)}: ${usd(15000 / MPH * TIME * 0.3)}; subscription ${usd(12 * F.cybercab_monthly)}`);
console.log(`TURNOVER: ${(F.us_vehicles / F.us_new).toFixed(0)} years to replace every car`);
for (const y of [2035, 2040, 2045]) console.log(" ", y, turn.filter(r => r.year === y).map(r => `${r.path} ${pct(+r.share_of_all_cars, 1)}`).join(", "));
console.log(`  3 million self-driving vehicles: ${pct(F.gs_avs_2035 / F.us_vehicles, 1)} of vehicles; at Waymo's miles ${pct(F.gs_avs_2035 * perYear / F.us_miles, 1)} of miles. Waymo today ${pct(figure("Miles driven each week") * 365 / 7 / F.us_miles, 3)}`);
let hh = 0, two = 0, none = 0;
for (const k of ["king", "pierce", "snohomish"]) { const t = F[k + "_households"]; hh += t; none += F[k + "_no_car"]; two += t - F[k + "_no_car"] - F[k + "_one_car"]; console.log(`  ${k}: two or more ${pct((t - F[k + "_no_car"] - F[k + "_one_car"]) / t)}, none ${pct(F[k + "_no_car"] / t)}`); }
console.log(`  three counties: ${two} of ${hh} homes have two or more (${pct(two / hh)}); none ${pct(none / hh)}`);
