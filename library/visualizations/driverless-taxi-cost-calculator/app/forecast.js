// The forecast to 2035. It starts from the calculator's settings and changes them year by year. index.html, verify.mjs and the
// forecast analysis all use this file. Costs are in today's dollars.
// Learning curve (Wright's law): each time the fleet doubles, a cost falls by a fixed percent. Insurance follows total miles instead.
const NOW = { year: 2026, end: 2035, fleet: 8000, miles: 420e6, baseCar: 38000 };
const PATHS = {
  slow: { name: "Slow", fleet: 175000, car: 7, insurance: 0, remote: 0, depot: 0, rides: 16, empty: 49, years: 5 },
  middle: { name: "Middle", fleet: 350000, car: 15, insurance: 10, remote: 5, depot: 0, rides: 19, empty: 44, years: 5 },
  fast: { name: "Fast", fleet: 700000, car: 23, insurance: 15, remote: 10, depot: 5, rides: 24, empty: 41, years: 7 },
};
// What each calculator assumption mostly depends on. "main" and "also" are our judgment; "seen" is what the evidence shows.
const DRIVERS = [
  { ids: ["rides"], label: "Paid rides per car per day", main: "Scale", also: "Experience", seen: "No gain so far. About 24 in May 2025, about 19 in December 2026" },
  { ids: ["empty"], label: "Miles driven empty", main: "Scale", also: "Experience", seen: "No gain so far. 44% in July 2025, 49% in September 2026. A simulation says doubling trips cuts it" },
  { ids: ["price"], label: "Price of the car", main: "Scale", also: "Technology", seen: "Measured on other cars: 7% (hybrids) to 23% (electric cars) per doubling" },
  { ids: ["other"], label: "Parking, depot and everything else", main: "Scale", also: "Experience", seen: "No measurement found" },
  { ids: ["years"], label: "Years before replacement", main: "Technology", also: "Experience", seen: "No measurement found" },
  { ids: ["life"], label: "Miles before it wears out", main: "Technology", also: "", seen: "No measurement found. One study assumes 400,000 miles" },
  { ids: ["running"], label: "Charging, repairs and battery", main: "Technology", also: "Experience", seen: "No measurement found for taxis" },
  { ids: ["insurance"], label: "Insurance", main: "Experience", also: "Technology", seen: "Waymo's claims fell about 10% per doubling of miles, but on few claims" },
  { ids: ["cars"], label: "Cars per remote worker", main: "Experience", also: "Technology, scale", seen: "One count only: about 43 in February 2026" },
  { ids: ["cleanEvery"], label: "Rides between cleanings", main: "Experience", also: "", seen: "No measurement found" },
  { ids: ["cleaning"], label: "Price of one cleaning", main: "Experience", also: "Technology", seen: "No measurement found. Wages push the other way" },
  { ids: ["trip"], label: "Average ride", main: "None", also: "", seen: "Riders decide" },
  { ids: ["post"], label: "Cost of one remote post", main: "None", also: "", seen: "Wages, and where the work is done" },
  { ids: ["keep"], label: "Share of the fare kept as profit", main: "None", also: "", seen: "Competition" },
  { ids: ["feeMile", "feeRide"], label: "Government fees, per mile and per ride", main: "None", also: "", seen: "Lawmakers decide" },
];
const CHANGES = [["car", "Cheaper car"], ["insurance", "Cheaper insurance"], ["remote", "More cars per remote worker"], ["depot", "Cheaper depots, charging and cleaning"], ["rides", "Rides per day"], ["empty", "Empty miles"], ["years", "Longer-lasting cars"]];

// only: leave out for the whole forecast, or name one change to see it alone
function forecast(start, p, only) {
  const on = k => !only || only === k, out = [];
  let miles = NOW.miles, last = NOW.fleet, was = cost(start).driven;
  for (let year = NOW.year; year <= NOW.end; year++) {
    const t = (year - NOW.year) / (NOW.end - NOW.year);
    const fleet = NOW.fleet * (p.fleet / NOW.fleet) ** t; // the same percent growth every year
    if (year > NOW.year) miles += (last + fleet) / 2 * was;
    const fall = (percent, scale) => (1 - percent / 100) ** Math.log2(scale);
    const f = k => on(k) ? fall(p[k], fleet / NOW.fleet) : 1;
    const toward = k => on(k) ? start[k] + (p[k] - start[k]) * t : start[k];
    const base = Math.min(start.price, NOW.baseCar);
    const s = { ...start, price: base + (start.price - base) * f("car"), insurance: start.insurance * (on("insurance") ? fall(p.insurance, miles / NOW.miles) : 1),
      cars: start.cars / f("remote"), running: start.running * f("depot"), cleaning: start.cleaning * f("depot"), other: start.other * f("depot"),
      rides: toward("rides"), empty: toward("empty"), years: toward("years") };
    const c = cost(s);
    out.push({ year, fleet, miles, s, c });
    last = fleet; was = c.driven;
  }
  return out;
}

if (typeof module !== "undefined") { globalThis.cost ??= require("./model.js").cost; module.exports = { NOW, PATHS, DRIVERS, CHANGES, forecast }; }
