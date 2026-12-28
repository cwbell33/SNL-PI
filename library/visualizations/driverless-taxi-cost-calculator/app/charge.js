// What a per-mile charge on robotaxis would raise in King, Pierce and Snohomish counties, and the bus service it would pay for.
// index.html, verify.mjs and the revenue analysis all use this file. Dollars are today's.
// Traffic results come from library/analysis/robotaxi-charge-ramp-up, for robotaxis at 2, 5, 10 and 30% of car trips. verify.mjs checks them.
// rush: average dollars a mile for commutes leaving from 6 to 9 a.m.; day: from 9 to 10 a.m.; lost: robotaxi commutes lost, percent; delay: change from today, percent
const SIZES = [2, 5, 10, 30];
const NO_CHARGE = { delay: [3.2, 7.6, 15.3, 46.9] };
const CHARGES = {
  flat: { name: "Flat 10¢", night: 0.1, rush: [0.1, 0.1, 0.1, 0.1], day: [0.1, 0.1, 0.1, 0.1], delay: [2.2, 5.0, 9.7, 28.2], lost: [13.7, 13.7, 13.6, 12.6] },
  live25: { name: "Live, free to 25¢", night: 0, rush: [0.1117, 0.1132, 0.1158, 0.1259], day: [0.0522, 0.0541, 0.0566, 0.067], delay: [1.3, 2.8, 5.3, 15.3], lost: [16.0, 16.0, 15.8, 14.6] },
  live50: { name: "Live, free to 50¢", night: 0, rush: [0.1347, 0.1376, 0.1419, 0.16], day: [0.0548, 0.0569, 0.06, 0.0738], delay: [0.4, 0.6, 1.0, 2.3], lost: [23.3, 23.1, 22.8, 20.9] },
  live100: { name: "Live, free to $1", night: 0, rush: [0.1376, 0.1406, 0.1455, 0.1667], day: [0.0558, 0.0578, 0.061, 0.076], delay: [0.0, -0.6, -1.5, -5.4], lost: [28.2, 28.0, 27.6, 25.3] },
  floor25: { name: "Live, 10¢ to 25¢", night: 0.1, rush: [0.1475, 0.148, 0.1489, 0.1525], day: [0.111, 0.1118, 0.1129, 0.1162], delay: [1.2, 2.4, 4.6, 13.5], lost: [20.9, 20.6, 20.3, 18.3] },
  floor50: { name: "Live, 10¢ to 50¢", night: 0.1, rush: [0.1785, 0.1801, 0.1824, 0.1923], day: [0.1167, 0.1177, 0.1189, 0.1252], delay: [0.3, 0.3, 0.3, 0.6], lost: [28.3, 28.0, 27.4, 24.6] },
  floor100: { name: "Live, 10¢ to $1", night: 0.1, rush: [0.1851, 0.1867, 0.1896, 0.2019], day: [0.1177, 0.1184, 0.1199, 0.1271], delay: [-0.2, -1, -2.1, -6.9], lost: [33.3, 32.9, 32.2, 29] },
};
const REGION_MILES = 28338858494; // driven on all public roads in the three counties, 2023
const METRO_HOURS = 3486352, RIDERS_AN_HOUR = 25.6; // Metro's buses, 2025
const ROUTE = { name: "Route 8", hours: 155 }; // weekday bus hours, fall 2024
const FEES = {
  design: "plan", start: 2028, ramp: 3, share: 2.1, rush: 24, day: 28, admin: 10,
  hour: 268, busPrice: 1250000, busYears: 12, spare: 20, busDay: 16, buy: 1, year: 2035,
};
const LIVE = "floor100", TRIGGER = 0.02; // the proposal: flat 10 cents, then this price for good once robotaxis are 2% of miles

// Robotaxis' share of car trips when they are `part` of all miles, if each trip takes 1 / (1 - 45%) times the miles of a car trip
const tripShare = part => { const k = 1 / 0.55; return 100 * part / (k - (k - 1) * part); };
function between(list, size, zero) { // straight lines between the sizes we ran; below 2%, down to `zero` if given
  if (size <= SIZES[0]) return zero === undefined ? list[0] : zero + (list[0] - zero) * size / SIZES[0];
  for (let i = 1; i < SIZES.length; i++) if (size <= SIZES[i]) return list[i - 1] + (list[i] - list[i - 1]) * (size - SIZES[i - 1]) / (SIZES[i] - SIZES[i - 1]);
  return list.at(-1);
}

// One year of one charge, on `miles` robotaxis would drive if there were no charge
function raise(miles, id, c) {
  const d = CHARGES[id], part = miles / REGION_MILES, size = tripShare(part);
  const lost = between(d.lost, size), rush = miles * c.rush / 100 * (1 - lost / 100), day = miles * c.day / 100, night = Math.max(miles * (100 - c.rush - c.day) / 100, 0);
  const gross = rush * between(d.rush, size) + day * between(d.day, size) + night * d.night, net = gross * (1 - c.admin / 100);
  return { id, miles, part, size, lost, driven: rush + day + night, gross, net, average: miles ? gross / (rush + day + night) : 0, without: between(NO_CHARGE.delay, size, 0), delay: between(d.delay, size, 0), ...service(net, c) };
}
// Bus service for `money` a year. Buying buses spreads their price over their life and over the hours each one runs.
function service(money, c) {
  const buses = c.buy ? c.busPrice * (1 + c.spare / 100) / c.busYears / (c.busDay * 365) : 0, each = c.hour + buses, hours = money / each;
  return { each, buses, hours, more: 100 * hours / METRO_HOURS, allDay: hours / (c.busDay * 365), routes: hours / (ROUTE.hours * 365), riders: hours * RIDERS_AN_HOUR };
}
// f: rows from forecast(). Every year from the first paid ride.
function project(f, c) {
  let live = false;
  return f.map(x => {
    const cars = x.fleet * c.share / 100 * Math.max(0, Math.min(1, (x.year - c.start + 1) / c.ramp)), miles = cars * x.c.driven;
    live ||= miles / REGION_MILES >= TRIGGER;
    const id = c.design === "plan" ? (live ? LIVE : "flat") : c.design;
    return { year: x.year, cars, ...raise(miles, id, c) };
  });
}

if (typeof module !== "undefined") module.exports = { SIZES, NO_CHARGE, CHARGES, REGION_MILES, METRO_HOURS, RIDERS_AN_HOUR, ROUTE, FEES, TRIGGER, tripShare, raise, service, project };
