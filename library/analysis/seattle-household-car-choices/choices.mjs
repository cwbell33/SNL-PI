// What Seattle households would find cheapest as driverless cars spread, and what would shift the choice.
// Run from the repository folder (needs only Node): node library/analysis/seattle-household-car-choices/choices.mjs
// Run the fleet-vs-ownership compare.mjs first. Writes households.csv, transit_plus_rides.csv, tipping_points.csv, by_home_type.csv, garage_option.csv, local_car_costs.csv and seattle_extra.csv beside this file and prints the rest.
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
const C = Object.fromEntries(csv("datasets/seattle-car-costs/costs.csv").map(r => [r.key, +r.value]));
const median = l => { const a = [...l].sort((x, y) => x - y), n = a.length >> 1; return a.length % 2 ? a[n] : (a[n - 1] + a[n]) / 2; };
const over = ["iq", "nw", "ins", "mg"].map(k => C[k + "_seattle"] / C[k + "_wa"]), insurance = C.wa_spend_2024 * median(over), extra = insurance - C.us_spend_2024;
const PARK = +csv("datasets/seattle-apartment-parking-prices/summary.csv").find(r => r.area === "All of Seattle").middle, LOW_PARK = 150; // dollars a month: the middle, and a quarter of the way up, in our survey of apartment buildings
// Local taxes and gas. LIST is our assumption: what the average Seattle car listed for when new.
const LIST = 30000, perCar = C.us_license_taxes / F.us_vehicles, flat = C.tab_license + C.tab_filing + C.tab_service + C.tab_weight + C.tab_seattle, salesTax = C.sales_tax + C.sales_tax_car;
const ages = csv("datasets/seattle-car-costs/car_ages.csv").find(r => r.place === "Seattle" && r.year === "2023"), schedule = csv("datasets/seattle-car-costs/car_tab_schedule.csv").map(r => +r.share_of_list_price);
const gas = y => csv("datasets/seattle-car-costs/gas_prices.csv").find(r => r.year === y), usMiles = F.us_miles / F.us_vehicles, usGas = F.bls_gas / F.bls_vehicles / usMiles;
const tabs = flat + C.rta * LIST * ages.average_share_of_list_price_taxed, spend = F.bls_purchase / F.bls_vehicles / (1 + C.us_sales_tax); // buying, before tax
const add = { insurance: extra, "car tabs": tabs - perCar, "sales tax": spend * (salesTax - C.us_sales_tax) }, addGas = usGas * (gas("2024").seattle_over_us - 1);
const us = { fixed: at(0), mile: (at(15000) - at(0)) / 15000 }, car = { fixed: us.fixed + Object.values(add).reduce((a, x) => a + x), mile: us.mile + addGas }, pass = +year[0].ride_transit_pass;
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
for (const [what, parking, onRides, onCars] of [["Nothing changes", 0, 0, 0], [`Parking costs $${LOW_PARK} a month`, LOW_PARK, 0, 0], [`Parking costs $${PARK} a month`, PARK, 0, 0], ["20-cent fee on robotaxis only", 0, FEE, 0], ["20-cent fee on all driving", 0, FEE, FEE], ["Parking charge and fee on all driving", PARK, FEE, FEE]])
  tip.push({ change: what, ...Object.fromEntries([["at_waymo_fare", "Waymo's published fare", START.waymo], ["at_cost_2035_middle", "At cost in 2035 middle path", later]].map(([k, n, s]) => [k, Math.round((car.fixed + 12 * parking) / (price[n] + onRides * empties(s) - car.mile - onCars))])) });
save("tipping_points.csv", tip);

// --- houses against apartments: what giving up a car saves on parking differs. Counts from the Census sample, miles from the regional survey
const living = csv("datasets/seattle-homes-and-cars/homes_and_cars.csv"), driven = csv("datasets/psrc-household-travel-survey/car_miles_by_home_type.csv"), RIDE35 = price["At cost in 2035 middle path"], byHome = [];
const evenAt = (parking, p) => (car.fixed + 12 * parking) / (p - car.mile);
for (const [home, isHere, parking] of [["House or townhouse", h => /ouse$/.test(h), 0], ["Apartment or condo", h => h.startsWith("Building"), PARK]]) for (const [cars, label] of [["One car", "1 car"], ["Two or more cars", "2 or more cars"]]) {
  const group = living.filter(r => r.cars === cars), n = group.filter(r => isHere(r.home)).reduce((a, r) => a + +r.homes, 0), m = driven.find(r => r.home === home && r.household === label), miles = +m.miles_a_year_per_car;
  byHome.push({ home, cars, homes: n, share_of_homes_with_these_cars: (n / +group.find(r => r.home === "All homes").homes).toFixed(3), miles_a_year_per_car: miles, low: m.low, high: m.high, parking_a_month: parking,
    rides_win_below_waymo_fare: Math.round(evenAt(parking, price["Waymo's published fare"])), rides_win_below_2035: Math.round(evenAt(parking, RIDE35)), parking_price_that_breaks_even_2035: Math.round((miles * (RIDE35 - car.mile) - car.fixed) / 12) });
}
save("by_home_type.csv", byHome);

// --- what a garage could earn as a small home: rent less running costs and the yearly cost of the conversion, in today's dollars
const adu = Object.fromEntries(csv("datasets/seattle-adu-costs-and-rents/facts.csv").map(r => [r.key, r])), RUNNING = 0.3, REAL = 0.05, YEARS = 30; // our assumptions: share of rent lost to taxes, upkeep, insurance and empty months; interest above inflation; years
const payment = (cost, rate = REAL) => cost * rate / 12 / (1 - (1 + rate / 12) ** (-12 * YEARS)), garage = [];
for (const rent of [+adu.rent_range.low, +adu.rent_middle.low, +adu.rent_range.high]) for (const cost of [100000, 200000, 300000]) garage.push({ rent_a_month: rent, conversion_cost: cost, after_running_costs: Math.round(rent * (1 - RUNNING)), conversion_a_month: Math.round(payment(cost)), left_a_month: Math.round(rent * (1 - RUNNING) - payment(cost)) });
save("garage_option.csv", garage);

// --- a new car and a Cybercab in Seattle: the private-car analysis's middle case with local insurance, taxes and gas. AAA's basis: five years, 15,000 miles a year
const lines = csv("analysis/private-self-driving-car-cost/line_by_line.csv"), kept = schedule.slice(0, 5).reduce((a, x) => a + x) / 5, gasUp = gas("2026").seattle / 4.152; // AAA priced gas at $4.152 a gallon
const insureUp = insurance / C.us_spend_2024, taxes = (price, more = 0) => salesTax * price / 5 + C.rta * price * kept + flat + more, evFees = F.wa_ev_fee + F.wa_ev_fee_2, here_ = [];
for (const [name, scenario, price, more] of [["Standard new car", "AAA", F.aaa_price, 0], ["Tesla Cybercab", "middle", F.cybercab_price, evFees]]) {
  let a = 0, b = 0;
  for (const l of lines.filter(l => l.car === name && l.case === scenario && l.line !== "Total")) {
    const n = +l.dollars_a_year, x = l.line === "Insurance" ? n * insureUp : l.line === "Taxes and registration" ? taxes(price, more) : l.line === "Fuel or charging" && !more ? n * gasUp : n;
    a += n; b += x; here_.push({ car: name, line: l.line, national: n, seattle: Math.round(x) });
  }
  here_.push({ car: name, line: "Total", national: a, seattle: Math.round(b) });
}
const avgRow = (line, n, x) => here_.push({ car: "Average car at 7500 miles", line, national: Math.round(n), seattle: Math.round(x) });
avgRow("Total", us.fixed + us.mile * 7500, car.fixed + car.mile * 7500);
save("local_car_costs.csv", here_);
// what Seattle adds to each car on the calculator's "Own or ride" tab: dollars a year, and dollars a mile for gas
const gap = (name, test) => here_.filter(r => r.car === name && test(r.line)).reduce((a, r) => a + r.seattle - r.national, 0), byMile = l => l === "Fuel or charging";
save("seattle_extra.csv", [{ car: "Average car", extra_a_year: Math.round(car.fixed - us.fixed), extra_a_mile: addGas.toFixed(3) },
  ...["Standard new car", "Tesla Cybercab"].map(n => ({ car: n, extra_a_year: Math.round(gap(n, l => !byMile(l) && l !== "Total")), extra_a_mile: (gap(n, byMile) / 15000).toFixed(3) }))]);

console.log(`Seattle: ${all} households; none ${(100 * F.seattle_no_car / all).toFixed(0)}%, one ${(100 * F.seattle_one_car / all).toFixed(0)}%, two or more ${(100 * two / all).toFixed(0)}% (${two})`);
console.log(`insurance: Seattle over Washington ${over.map(x => x.toFixed(2)).join(", ")}, middle ${median(over).toFixed(3)}; $${Math.round(insurance)} a car (${over.map(x => Math.round(C.wa_spend_2024 * x)).sort().join(", ")}), $${Math.round(extra)} over the US figure; parking $${PARK} a month`);
console.log(`added to the average car a year: ${Object.entries(add).map(([k, x]) => `${k} $${Math.round(x)}`).join(", ")}; gas $${addGas.toFixed(3)} a mile (at 2026 prices $${(usGas * (gas("2026").seattle / gas("2024").us - 1)).toFixed(3)}); tabs $${Math.round(tabs)} against $${Math.round(perCar)}; $${LIST - 1e4} to $${LIST + 1e4} list price: $${[-1e4, 1e4].map(d => Math.round(tabs + C.rta * d * ages.average_share_of_list_price_taxed)).join(" to $")}`);
console.log(`first-year tabs on a new car $${Math.round(flat + C.rta * F.aaa_price)}, sales tax $${Math.round(salesTax * F.aaa_price)} at ${(100 * salesTax).toFixed(2)}%`); console.table(here_);
console.log(`average car: US $${us.fixed} + $${us.mile.toFixed(3)}, Seattle $${Math.round(car.fixed)} + $${car.mile.toFixed(3)} a mile; at Seattle's ${miles("Any car")} miles $${Math.round(car.fixed + car.mile * miles("Any car"))}`);
console.table(local); console.table(mix); console.table(tip);
for (const [n, p] of Object.entries(price)) { const m = car.fixed / (p - car.mile); console.log(`  ${n}: $${p.toFixed(2)}; even at ${Math.round(m)} miles; ${(100 * share(m, "share_of_cars")).toFixed(0)}% of least-used second cars go less (national), with ${(100 * share(m, "share_of_miles")).toFixed(0)}% of those cars' miles; ${Math.round(two * share(m, "share_of_cars"))} Seattle homes if they match`); }
console.log(`miles on the road per mile aboard: ${empties(START.waymo).toFixed(2)} for ${TRIP}-mile trips, ${(100 / (100 - START.waymo.empty)).toFixed(2)} for ${START.waymo.trip}-mile trips; 2035 middle ${empties(later).toFixed(2)}, ${(100 / (100 - later.empty)).toFixed(2)}`);
console.table(byHome); console.table(garage);
console.log(`middle garage case ($${adu.rent_middle.low} rent, $200,000): at 3% above inflation $${Math.round(adu.rent_middle.low * (1 - RUNNING) - payment(2e5, 0.03))} a month, at 7% $${Math.round(adu.rent_middle.low * (1 - RUNNING) - payment(2e5, 0.07))}`);
