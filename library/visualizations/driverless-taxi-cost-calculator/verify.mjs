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
// the own-or-ride tab: starting values against the datasets, results against the fleet-vs-ownership analysis, which works them out separately
globalThis.RIDESHARE = RIDESHARE; globalThis.rideshare = rideshare;
const { OWN, SEATTLE, ownOrRide, total, cheaper } = createRequire(import.meta.url)("./app/own.js");
const transit = table("puget-sound-transit-fares-2025/facts.csv"), tf = key => +transit.find(x => x.key === key).value, study = "../analysis/driverless-fleet-vs-ownership/";
near("transit fare", OWN.fare, tf("metro_adult")); near("monthly pass", OWN.pass, tf("month_pass"));
near("average transit trip", OWN.ride, +table("psrc-household-travel-survey/transit_trip_length.csv")[0].average_miles);
const drive = table("nhts-2022-car-annual-miles/driving_speed.csv")[0];
near("average car trip", OWN.trip, +drive.average_miles); near("average speed", OWN.mph, +drive.miles_per_hour);
near("Waymo's starting charge", OWN.start, c("Waymo published rate: starting charge")); near("Waymo's rate per mile", OWN.perMile, c("Waymo published rate: per mile")); near("Waymo's rate per minute", OWN.perMinute, c("Waymo published rate: per minute"));
const res = ownOrRide(OWN, waymo, forecast(waymo, PATHS.middle).at(-1).s), by = id => res.list.find(x => x.id === id);
const COLS = { avg: "own_average_car", new: "own_new_car", cyber: "own_cybercab", uber: "ride_uber_lyft", waymo: "ride_fare_today", now: "ride_cost_today", then: "ride_cost_2035_middle", bus: "ride_transit_fare", pass: "ride_transit_pass" };
const yearly = table(study + "yearly_cost.csv");
for (const [id, col] of Object.entries(COLS)) for (const m of [0, 5000, 15000]) { const want = +yearly.find(x => +x.miles === m)[col]; near(`${by(id).name}, ${m} miles`, total(by(id), m), want, 1 + want * .002); }
const evens = table(study + "break_even.csv");
for (const [id, riding] of Object.entries({ uber: "Uber or Lyft in Seattle", waymo: "Waymo's published fare", now: "Cost today", then: "Cost in 2035 middle path", bus: "Bus or train fare" })) {
  const want = +evens.find(x => x.riding === riding && x.instead_of === "average car").break_even_miles; near(`${by(id).name}, even with the average car`, cheaper(by(id), by("avg")).miles, want, want * .005);
}
near("a pass always beats the average car", cheaper(by("pass"), by("avg")).when === "always" ? 1 : 0, 1);
// the private-car tab: every line of every case against the private-car analysis, which works them out separately from the datasets
const { DRIVE, CARS, compareCars } = createRequire(import.meta.url)("./app/private.js"), cars = table("../analysis/private-self-driving-car-cost/line_by_line.csv"), byMiles = table("../analysis/private-self-driving-car-cost/by_miles.csv");
const says = (car, k, line) => +cars.find(r => r.car === car && r.case === k && r.line === line).dollars_a_year;
for (const x of compareCars({ ...DRIVE, ...CARS.cybercab.cases.middle }).lines) near(`Standard new car: ${x.name}`, x.standard, says("Standard new car", "AAA", x.name), 2);
for (const { name, cases } of Object.values(CARS)) for (const [k, v] of Object.entries(cases)) {
  const r = compareCars({ ...DRIVE, ...v });
  for (const x of r.lines) near(`${name}, ${k}: ${x.name}`, x.robot, says(name, k, x.name), 2);
  near(`${name}, ${k}: total`, r.robot, says(name, k, "Total"), 4);
  for (const m of [5000, 20000]) near(`${name}, ${k}, ${m} miles`, compareCars({ ...DRIVE, ...v, miles: m }).robot, +byMiles.find(q => +q.miles === m && q.car === name && q.case === k).dollars_a_year, 5);
}
near("value of an hour", DRIVE.hour, +table("usdot-value-of-travel-time/value_of_travel_time.csv").find(r => r.subcategory === "Personal" && r.category === "General travel time").dollars_per_person_hour_2023);
// the what-it-means tab: its fixed numbers against the household analysis
const home = "../analysis/seattle-household-car-choices/", whole = readFileSync(new URL("./app/index.html", import.meta.url), "utf8"), means = whole.slice(whole.indexOf('<div id="means"'), whole.indexOf('<div class="app" id="now"'));
const written = (what, text) => near(`written in the tab: ${what}, "${text}"`, means.includes(text) ? 1 : 0, 1), hundred = v => (100 * Math.round(v / 100)).toLocaleString("en-US");
for (const r of table(home + "households.csv")) written(r.household, `${r.household}<br>${Math.round(100 * r.share)}%`);
for (const r of table(home + "tipping_points.csv")) written(r.change, `${hundred(+r.at_cost_2035_middle)} miles</span>`);
written("one-car homes' miles", `${hundred(+table(home + "households.csv")[1].miles_a_year_per_car)} miles a year`);
written("Waymo's tipping point", `below ${hundred(+table(home + "tipping_points.csv")[0].at_waymo_fare)} miles`);
for (const r of table(home + "transit_plus_rides.csv").filter(r => r.parking_a_month === "0" && /published|middle/.test(r.riding))) written(r.riding, `${Math.round(100 * r.share_of_miles)}%`);
const local = Object.fromEntries(table("../datasets/seattle-car-costs/costs.csv").map(r => [r.key, +r.value])), park = table("../datasets/seattle-apartment-parking-prices/summary.csv"), usd = v => "$" + Math.round(+v);
near("button: the middle apartment building", 220, +park.at(-1).middle);
for (const r of park) written(`parking, ${r.area}`, `<td>${r.area}</td><td>${usd(r.middle)}</td><td>${usd(r.lowest)} to ${usd(r.highest)}</td><td>${r.price_posted} of ${r.ordinary_apartments}</td>`);
const byHome = table(home + "by_home_type.csv"), of = (h, c) => byHome.find(r => r.home.startsWith(h) && r.cars.startsWith(c)), pair = f => ["House", "Apartment"].map(f);
for (const c of ["Two", "One"]) { const [a, b] = pair(h => Math.round(100 * of(h, c).share_of_homes_with_these_cars)); written(`${c}: houses and apartments`, `<td data-l="Houses">${a}%</td><td data-l="Apartments">${b}%</td>`); }
{ const [a, b] = pair(h => hundred(+of(h, "One").miles_a_year_per_car)); written("one-car miles by home", `<td data-l="Houses">${a}</td><td data-l="Apartments">${b}</td>`); }
{ const [a, b] = pair(h => hundred(+of(h, "One").rides_win_below_2035)); written("tipping points by home", `<td data-l="Houses">${a} miles</td><td data-l="Apartments">${b} miles`); }
const garage = table(home + "garage_option.csv"), signed = v => (v < 0 ? "-$" : "$") + Math.round(Math.abs(v) / 10) * 10;
for (const rent of ["1250", "1650", "2000"]) written(`garage at $${rent}`, `<td>$${(+rent).toLocaleString("en-US")}</td>` + garage.filter(r => r.rent_a_month === rent).map(r => `<td>${signed(+r.left_a_month)}</td>`).join(""));
const kept = Object.fromEntries(table("../datasets/seattle-homes-and-cars/garages.csv").filter(r => r.home === "House").map(r => [r.garage, 100 * r.share])), whole_ = v => Math.round(v);
written("garages on record", `${whole_(kept["Detached garage"])}% with a detached garage, ${whole_(kept["Garage in the basement"] + kept["Attached garage"])}% with an attached or basement one, ${whole_(kept["Carport only"])}% with a carport and ${whole_(kept["No garage on record"])}% with none`);
const curb = table("../datasets/seattle-curb-spaces-by-home/by_home.csv"), owned = table("../datasets/seattle-homes-and-cars/cars_per_home.csv"), curbLots = table("../datasets/seattle-curb-spaces-by-home/driveways.csv").filter(r => r.home === "House");
for (const [k, c, d] of [["House", "House", 1], ["Townhouse", "Townhouse", 1], ["Duplex, triplex or fourplex", "Building with 2 to 4 homes", 2]]) written(`curb, ${k}`, `<td>${k}</td><td>${(+curb.find(r => r.home === k).spaces_per_home).toFixed(d)}</td><td>${(+owned.find(r => r.home === c).cars_per_home).toFixed(1)}</td>`);
written("curb at mid-block houses", `${(+curbLots[0].spaces_per_home).toFixed(1)} without one and ${(+curbLots[1].spaces_per_home).toFixed(1)} with one`);
written("houses with no space", `${Math.round(100 * table("../datasets/seattle-curb-spaces-by-home/by_lot.csv")[0].about_0)}% of houses have little or no legal space`);
const ratio = ["iq", "nw", "ins", "mg"].map(k => local[k + "_seattle"] / local[k + "_wa"]).sort((a, b) => a - b);
written("quotes above the state's", `${Math.round(100 * ratio[0] - 100)}% to ${Math.round(100 * ratio[3] - 100)}%`);
for (const [r, k] of [["Average car", "avg"], ["Standard new car", "new"], ["Tesla Cybercab", "cyber"]].map(([n, k]) => [table(home + "seattle_extra.csv").find(r => r.car === n), k])) {
  near(`Seattle button: ${r.car}, a year`, SEATTLE[k + "Year"], OWN[k + "Year"] + +r.extra_a_year, 6); near(`Seattle button: ${r.car}, a mile`, SEATTLE[k + "Mile"], OWN[k + "Mile"] + +r.extra_a_mile, 0.002);
}
const here = table(home + "local_car_costs.csv"), totalOf = c => here.find(r => r.car === c && r.line === "Total"), ten = v => (10 * Math.round(v / 10)).toLocaleString("en-US"), pump = table("../datasets/seattle-car-costs/gas_prices.csv").find(r => r.year === "2026");
written("average car in Seattle", `$${ten(totalOf("Average car at 7500 miles").seattle)} a year`); written("average car at US prices", `$${ten(totalOf("Average car at 7500 miles").national)}`);
written("Cybercab over a new car", `$${50 * Math.round((totalOf("Tesla Cybercab").seattle - totalOf("Standard new car").seattle) / 50)} more a year`);
written("gas", `$${(+pump.seattle).toFixed(2)} a gallon in 2026, against $${(+pump.us).toFixed(2)}`); written("sales tax on a car", `${(100 * (local.sales_tax + local.sales_tax_car)).toFixed(2)}% on a car`);
written("tabs on a new car", `$${Math.round(local.tab_license + local.tab_filing + local.tab_service + local.tab_weight + local.tab_seattle + local.rta * table("../datasets/car-ownership-facts/facts.csv").find(r => r.key === "aaa_price").value)} for a new one`);
near("button: central Seattle garages", 271, +table("../datasets/seattle-car-costs/garage_prices.csv").find(r => r.area === "Central Seattle" && r.year === "2022").average_dollars_a_month);
// the charge-and-buses tab: its model results, its inputs, and its totals against the revenue analysis
const { SIZES, NO_CHARGE, CHARGES, REGION_MILES, METRO_HOURS, RIDERS_AN_HOUR, ROUTE, FEES, raise, project } = createRequire(import.meta.url)("./app/charge.js"), ramp = "../analysis/robotaxi-charge-ramp-up/", revenue = "../analysis/robotaxi-charge-revenue/";
const PRICE = { flat: "flat 0.10", live25: "0.25", live50: "0.5", live100: "1", floor25: "0.10 to 0.25", floor50: "0.10 to 0.50", floor100: "0.10 to 1.00" }, tops = table(ramp + "top_price.csv"), averages = table(ramp + "average_price.csv");
SIZES.forEach((n, i) => {
  const pick = (t, price) => t.find(r => Math.abs(100 * r.robotaxi_share_of_car_trips - n) < 1e-9 && r.top_price_per_mile === price);
  near(`no charge at ${n}%: delay`, NO_CHARGE.delay[i], +pick(tops, "none").delay_pct);
  for (const [k, price] of Object.entries(PRICE)) {
    const c = CHARGES[k], t = pick(tops, price), v = pick(averages, price);
    near(`${c.name} at ${n}%: delay`, c.delay[i], +t.delay_pct); near(`${c.name} at ${n}%: commutes lost`, c.lost[i], -t.robotaxi_commutes_vs_no_charge_pct);
    near(`${c.name} at ${n}%: rush-hour price`, c.rush[i], +v.leaving_6_to_9); near(`${c.name} at ${n}%: midday price`, c.day[i], +v.leaving_9_to_10);
  }
});
const three = table("puget-sound-vehicle-miles/county_miles.csv").filter(r => ["King", "Pierce", "Snohomish"].includes(r.county)), added = (rows, k) => rows.reduce((t, r) => t + +r[k], 0);
near("miles driven in three counties", REGION_MILES, added(three, "vehicle_miles_per_year"), 2);
const metro = table("ntd-puget-sound-transit-fares-and-costs/fares_and_costs.csv").filter(r => r.agency === "King County Metro" && r.year === "2025" && ["MB", "TB"].includes(r.mode)), ran = added(metro, "vehicle_revenue_hours");
near("Metro's bus hours", METRO_HOURS, ran, 1); near("cost of a bus hour", FEES.hour, added(metro, "total_operating_expenses") / ran, .5); near("riders an hour", RIDERS_AN_HOUR, added(metro, "unlinked_passenger_trips") / ran, .05);
near("Route 8's hours", ROUTE.hours, +table("king-county-metro-route-ridership/metro_route_ridership.csv").find(r => r.route === "8").platform_hours_fall_2024);
near("price of a bus", FEES.busPrice, 111e6 / 89, 5000); near("budgeted bus hour, button", 196, 33e6 / 168500, .5);
const metros = table("us-metro-populations-2025/metros.csv").filter(r => +r.population_2025 >= 1e6); near("share of people in big metros", FEES.share, 100 * metros.find(r => r.metro.startsWith("Seattle")).population_2025 / added(metros, "population_2025"), .05);
const chicago = table("chicago-pooled-rides/by_hour.csv"), week = r => !/^S/.test(r.day), h = r => +r.hour, busy = r => week(r) && (h(r) >= 6 && h(r) < 9 || h(r) >= 15 && h(r) < 19), mid = r => week(r) && !busy(r) && h(r) >= 5 && h(r) < 20, allMiles = added(chicago, "miles_with_a_rider");
near("miles in rush hours", FEES.rush, 100 * added(chicago.filter(busy), "miles_with_a_rider") / allMiles, .5); near("miles in the middle of weekdays", FEES.day, 100 * added(chicago.filter(mid), "miles_with_a_rider") / allMiles, .5);
for (const r of table(revenue + "by_size.csv")) near(`raised at ${100 * r.share_of_all_driving}%, ${r.price}`, raise(r.share_of_all_driving * REGION_MILES, Object.keys(CHARGES).find(k => CHARGES[k].name === r.price), FEES).net, +r.dollars_a_year, 1);
for (const r of table(revenue + "by_year.csv").filter(r => ["2030", "2035"].includes(r.year))) near(`raised in ${r.year}, ${r.path}, ${r.price}`, project(forecast(waymo, PATHS[r.path]), { ...FEES, design: r.price }).find(x => x.year === +r.year).net, +r.dollars_a_year, 1);
// the safety-or-time tab against its analysis: traffic, crashes and costs, then every result under every test
{
const S = createRequire(import.meta.url)("./app/safety.js"), weighed = "../analysis/robotaxi-safety-vs-delay/", NAMES = { none: "none", flat: "flat 0.10", live25: "0 to 0.25", live100: "0 to 1.00", floor20: "0.10 to 0.20", floor25: "0.10 to 0.25", floor35: "0.10 to 0.35", floor50: "0.10 to 0.50", floor100: "0.10 to 1.00" };
const usual = r => r.riders_lost_go === "as the model has it", cell = (t, size, id) => t.find(r => +r.robotaxi_share_of_car_trips === size / 100 && r.price === NAMES[id] && (!("riders_lost_go" in r) || usual(r)));
const roads = table(weighed + "traffic.csv"), sums = table(weighed + "weighed.csv"), against = table(weighed + "against_today.csv"), FROM = ["robotaxi_miles", "robotaxi_highway_miles", "other_miles", "robotaxi_delay", "other_delay", "not_commuting_delay", "traveler_gain", "charges_paid"];
for (const size of [5, 30]) for (const x of S.trade(S.SAFE.size === size ? S.SAFE : { ...S.SAFE, size })) {
  const r = cell(roads, size, x.id), w = cell(sums, size, x.id), t = cell(against, size, x.id), name = `${S.TRADE[x.id]} at ${size}%`;
  FROM.forEach((k, i) => near(`${name}: ${k}`, S.TRAFFIC[size][x.id][i], +r[k]));
  near(`${name}: fatal crashes avoided`, x.today.fatal, +t.fatal_crashes_avoided, .051); near(`${name}: serious crashes avoided`, x.today.serious, +t.serious_injury_crashes_avoided, .051); near(`${name}: hours saved`, x.today.hours, +t.hours_of_delay_saved, 1);
  near(`${name}: crash costs avoided`, x.today.crash / 1e6, +t.crash_costs_avoided_million, .051); near(`${name}: delay against today`, x.today.delay / 1e6, +t.delay_saved_million, .051);
  if (w) { near(`${name}: delay saved`, x.delay / 1e6, +w.delay_saved_million, .051); near(`${name}: crash costs added`, x.crash / 1e6, +w.crash_costs_added_million, .051); near(`${name}: travelers' gain`, x.travel / 1e6, +w.travelers_net_gain_million, .051); near(`${name}: net`, x.net / 1e6, +w.travelers_less_crashes_million, .051); }
}
const TESTS = { "Our middle case": {}, "Robotaxis no safer than people on highways": { highways: 0 }, "Crash rates at the study's less favorable end": { injury: 68, damage: 51 }, "Crash rates at the study's more favorable end": { injury: 89, damage: 73 }, "Leave out deaths": { fatal: 0 }, "Each car removed prevents every crash it would be in": { prevents: 2797 / 1700 }, "One person per car": { people: 1 }, "An hour is worth twice as much": { hour: 38.8 } };
for (const r of table(weighed + "tests.csv")) {
  const x = S.trade({ ...S.SAFE, size: 100 * r.robotaxi_share_of_car_trips, ...TESTS[r.test] }).find(q => NAMES[q.id] === r.price), name = `${r.price} at ${100 * r.robotaxi_share_of_car_trips}%, ${r.test}`;
  near(`${name}: delay less crashes`, (x.delay - x.crash) / 1e6, +r.delay_less_crashes_million, .051); near(`${name}: net`, x.net / 1e6, +r.travelers_less_crashes_million, .051);
}
const local = table("puget-sound-crashes-by-severity/crashes.csv").filter(r => r.year === "2023" && r.roads === "all"), dollars = Object.fromEntries(table("crash-costs-and-waymo-crash-rates/crash_costs.csv").map(r => [r.worst_injury, +r.dollars_per_crash_2024]));
for (const [k, col] of Object.entries({ fatal: "fatal", serious: "serious_injury", minor: "minor_injury", possible: "possible_injury", none: "no_injury" })) { near(`${col} crashes`, S.CRASHES[k], added(local, col)); near(`cost of ${col} crash`, k === "fatal" ? S.SAFE.fatal : S.CRASH_COST[k], dollars[col]); }
near("miles for crash rates", S.ALL_MILES, REGION_MILES, 2);
const vehicles = table("puget-sound-crashes-by-severity/serious_crash_vehicles.csv").filter(r => r.year === "2023"); near("vehicles in a serious crash, button", 1.65, added(vehicles, "vehicles_in_them") / (added(vehicles, "fatal_crashes") + added(vehicles, "serious_injury_crashes")), .01);
const study = table("crash-costs-and-waymo-crash-rates/waymo_rates.csv").filter(r => r.place === "all"), rate = k => study.find(r => r.source === "IIHS" && r.worst_injury === k);
for (const [k, field, low, high] of [["nonfatal injury", "injury", 68, 89], ["none", "damage", 51, 73]]) { near(`${field}: study`, S.SAFE[field], 100 * (1 - rate(k).ratio), 1e-6); near(`${field}: low end`, low, 100 * (1 - rate(k).ratio_high), 1e-6); near(`${field}: high end`, high, 100 * (1 - rate(k).ratio_low), 1e-6); }
const own = study.find(r => r.source === "Waymo" && r.worst_injury === "any injury"); near("Waymo's own figure, button", 84, 100 * (1 - own.waymo_per_million_miles / own.human_per_million_miles), .5);
}
console.log(bad ? `${bad} FAILED` : "PASS");
process.exit(bad ? 1 : 0);
