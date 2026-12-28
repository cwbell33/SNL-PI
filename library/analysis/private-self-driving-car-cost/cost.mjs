// What a private self-driving car costs a year, line by line, against a standard new car.
// Run from the repository folder (needs only Node): node library/analysis/private-self-driving-car-cost/cost.mjs
// Writes line_by_line.csv, by_miles.csv and what_matters.csv beside this file and prints the rest.
import { readFileSync, writeFileSync } from "node:fs";
const lib = new URL("../../", import.meta.url), here = new URL("./", import.meta.url);
const csv = path => {
  const lines = readFileSync(new URL(path, lib), "utf8").trim().split("\n").map(l => [...l.matchAll(/("(?:[^"]|"")*"|[^,]*)(?:,|$)/g)].map(m => m[1].replace(/^"|"$/g, "").replaceAll('""', '"')));
  return lines.slice(1).map(r => Object.fromEntries(lines[0].map((k, i) => [k, r[i]])));
};
const F = Object.fromEntries(csv("datasets/car-ownership-facts/facts.csv").map(r => [r.key, +r.value]));
const MPH = +csv("datasets/nhts-2022-car-annual-miles/driving_speed.csv")[0].miles_per_hour;
const HOUR = +csv("datasets/usdot-value-of-travel-time/value_of_travel_time.csv").find(r => r.category === "General travel time" && r.subcategory === "Personal").dollars_per_person_hour_2023;
const usd = (x, d = 0) => (x < 0 ? "-$" : "$") + Math.abs(x).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const save = (name, rows) => writeFileSync(new URL(name, here), [Object.keys(rows[0]).join(","), ...rows.map(r => Object.values(r).join(","))].join("\n") + "\n");
const MILES = 15000, YEARS = 5; // AAA's own basis

// --- the standard new car, straight from AAA
const lostShare = F.aaa_depreciation * YEARS / F.aaa_price; // share of the list price gone after five years, at trade-in
const pts = [[1e4, F.aaa_10k], [1.5e4, F.aaa_15k], [2e4, F.aaa_20k]].map(([m, c]) => [m, m * c]), mx = 15000, my = pts.reduce((a, p) => a + p[1], 0) / 3;
const wear = pts.reduce((a, p) => a + (p[0] - mx) * (p[1] - my), 0) / pts.reduce((a, p) => a + (p[0] - mx) ** 2, 0) - F.aaa_fuel - F.aaa_repairs; // value lost per extra mile
const standard = { value: [F.aaa_price, lostShare], interest: F.aaa_finance, taxes: F.aaa_taxes, insurance: F.aaa_insurance, energy: F.aaa_fuel, repairs: F.aaa_repairs, fee: 0 };

// a year's cost by line. value: [price, share lost in five years], one pair per part of the car. energy and repairs are per mile, fee is per month
const lines = (c, miles = MILES) => {
  const lost = c.value.flat().reduce((t, x, i, a) => i % 2 ? t + a[i - 1] * x : t, 0) / YEARS;
  return { "Value lost": lost * (1 + wear * (miles - MILES) / F.aaa_depreciation), "Loan interest": c.interest, "Taxes and registration": c.taxes, Insurance: c.insurance,
    "Fuel or charging": c.energy * miles, "Repairs and tires": c.repairs * miles, "Self-driving subscription": 12 * c.fee };
};
const total = (c, miles) => Object.values(lines(c, miles)).reduce((a, x) => a + x, 0);
// Wadud (2017): 30% of a premium is for the car and rises with its price; self-driving takes a cut off the whole premium
const insure = (price, cut) => F.aaa_insurance * (1 - F.wadud_insurance_car + F.wadud_insurance_car * price / F.aaa_price) * (1 - cut);
const scaled = price => ({ interest: F.aaa_finance * price / F.aaa_price, taxes: F.aaa_taxes * price / F.aaa_price });

// --- car 1: the Cybercab, the only one on sale. [low, middle, high cost]
const P = F.cybercab_price, evLoss = lostShare * F.resale_ev / F.resale_all, waFee = F.wa_ev_fee + F.wa_ev_fee_2;
const CYBER = {
  value: [[P, lostShare], [P, evLoss], [P, 1]], // keeps value like an average new car; like an electric car; worth nothing after five years
  insurance: [insure(P, F.lemonade_discount), insure(P, F.wadud_insurance), insure(P, 0) + F.aaa_ev_insurance],
  energy: [F.aaa_electricity * F.cybercab_energy, F.supercharger_price * F.cybercab_energy, F.supercharger_price / F.cybercab_efficiency_press], // home charging; fast charging; fast charging, thirstier car
  repairs: [F.aaa_ev_repairs_low, F.aaa_ev_repairs, F.aaa_ev_repairs_high].map(x => x / 15000),
  fee: [F.cybercab_monthly_goal, F.cybercab_monthly, F.cybercab_monthly],
};
// --- car 2: a standard new car with self-driving added. Nobody sells one. Prices from Wadud (2017), in pounds where he gives no dollars
const perPound = F.wadud_premium / 11400, EXTRA = [F.wadud_premium_low_gbp * perPound, F.wadud_premium, F.wadud_premium_high_gbp * perPound];
const ADDED = {
  value: EXTRA.map((x, i) => [F.aaa_price, lostShare, x, i === 2 ? 1 : lostShare]), // high: the equipment is worth nothing after five years
  insurance: EXTRA.map((x, i) => insure(F.aaa_price + x, [F.lemonade_discount, F.wadud_insurance, 0][i])),
  energy: [0.1, F.wadud_energy, 0].map(x => F.aaa_fuel * (1 - x)),
  repairs: [1, 1, 1].map(() => F.aaa_repairs),
  fee: [0, 0, F.cybercab_monthly_goal],
};
const cyber = (i, over = {}) => { const s = scaled(P), at = k => CYBER[k][over[k] ?? i]; return { ...s, taxes: s.taxes + waFee, value: at("value"), insurance: at("insurance"), energy: at("energy"), repairs: at("repairs"), fee: at("fee") }; };
const added = i => { const s = scaled(F.aaa_price + EXTRA[i]); return { ...s, value: ADDED.value[i], insurance: ADDED.insurance[i], energy: ADDED.energy[i], repairs: ADDED.repairs[i], fee: ADDED.fee[i] }; };
const CASES = ["low", "middle", "high"], cars = [["Standard new car", "AAA", standard], ...CASES.map((c, i) => ["Tesla Cybercab", c, cyber(i)]), ...CASES.map((c, i) => ["Standard car with self-driving added", c, added(i)])];

save("line_by_line.csv", cars.flatMap(([car, scenario, c]) => [...Object.entries(lines(c)), ["Total", total(c)]].map(([line, x]) => ({ car, case: scenario, miles: MILES, line, dollars_a_year: Math.round(x), difference_from_standard: Math.round(x - (line === "Total" ? total(standard) : lines(standard)[line])) }))));
const by = [];
for (const m of [5000, 7500, 10000, 11300, 15000, 20000]) for (const [car, scenario, c] of cars) by.push({ miles: m, car, case: scenario, dollars_a_year: Math.round(total(c, m)), dollars_a_mile: (total(c, m) / m).toFixed(3) });
save("by_miles.csv", by);
const NAMES = { fee: "Subscription", value: "Value lost in five years", insurance: "Insurance", energy: "Charging", repairs: "Repairs and tires" }, mid = total(cyber(1));
const matters = Object.entries(NAMES).map(([k, what]) => ({ assumption: what, low_changes_total_by: Math.round(total(cyber(1, { [k]: 0 })) - mid), high_changes_total_by: Math.round(total(cyber(1, { [k]: 2 })) - mid) }));
save("what_matters.csv", matters);

// --- print
const base = total(standard);
console.table(Object.fromEntries(cars.map(([n, c, x]) => [`${n}, ${c}`, Object.fromEntries([...Object.entries(lines(x)), ["Total", total(x)], ["cents a mile", 100 * total(x) / MILES]].map(([k, v]) => [k, Math.round(v)]))])));
console.log(`AAA's own total $12,863; value lost: ${(100 * lostShare).toFixed(1)}% average, ${(100 * evLoss).toFixed(1)}% if like an electric car; wear ${(100 * wear).toFixed(1)} cents a mile; charging ${CYBER.energy.map(x => (100 * x).toFixed(1)).join(", ")} cents; at Seattle's home rate ${(100 * F.seattle_electricity * F.cybercab_energy).toFixed(1)}`);
console.log("added equipment:", EXTRA.map(x => usd(x)).join(", "));
console.table(matters);
const equal = (base - mid) / 12 + F.cybercab_monthly;
console.log(`Cybercab matches the standard car at a subscription of ${usd(equal)} a month, or a price of ${usd(P + (base - mid) / ((mid - (lines(cyber(1))["Fuel or charging"] + lines(cyber(1))["Repairs and tires"] + 12 * F.cybercab_monthly + waFee + F.aaa_insurance * (1 - F.wadud_insurance) * (1 - F.wadud_insurance_car))) / P))}`);
console.log(`subscription at the goal of $115: ${usd(mid - 12 * (F.cybercab_monthly - F.cybercab_monthly_goal))}; home charging too: ${usd(mid - 12 * (F.cybercab_monthly - F.cybercab_monthly_goal) - 15000 * (CYBER.energy[1] - CYBER.energy[0]))}`);
console.log("other standard cars at 15,000 miles:", ["aaa_small_sedan", "aaa_sedan_gas", "aaa_15k", "aaa_sedan_electric"].map(k => `${k} ${usd(15000 * F[k])}`).join(", "));
const hours = MILES / MPH; console.log(`${Math.round(hours)} hours a year behind the wheel, worth ${usd(hours * HOUR)} at ${usd(HOUR, 2)}`);
for (const [n, c, x] of cars.slice(1)) console.log(`  ${n}, ${c}: ${usd(total(x) - base)} a year more; pays back if riding is ${(100 * (total(x) - base) / hours / HOUR).toFixed(0)}% less of a burden than driving`);
for (const s of [0.25, 0.3, 0.4, 0.6]) console.log(`  time freed at ${100 * s}%: ${usd(hours * HOUR * s)}`);
const far = 24000; console.log(`60% more miles (${far}): Cybercab ${usd(total(cyber(1), far))}, ${usd(total(cyber(1), far) - mid)} more; ${(100 * (total(cyber(1), far) - mid) / 9000).toFixed(0)} cents a mile`);
for (const m of [5000, 7500, 10000, 11300, 15000, 20000]) console.log(`  ${m} miles: standard ${usd(total(standard, m))}, Cybercab ${usd(total(cyber(1), m))}, added ${usd(total(added(1), m))}`);
