// Own a car or pay by the ride: yearly cost of each way to travel, by miles a year. index.html and verify.mjs use this file.
// Starting values are rounded from the fleet-vs-ownership analysis; verify.mjs checks them and the results against its tables.
// the same car costs with Seattle insurance, gas, car tabs and sales tax
const SEATTLE = { avgYear: 4210, avgMile: 0.276, newYear: 8190, newMile: 0.419, cyberYear: 10870, cyberMile: 0.275 };
const OWN = {
  miles: 11300, people: 1, trip: 11.45, mph: 29.2,
  avgYear: 3695, avgMile: 0.24, newYear: 7200, newMile: 0.38, cyberYear: 10085, cyberMile: 0.275, parking: 0,
  payMile: RIDESHARE.mile, payMinute: RIDESHARE.minute, keeps: 100 * RIDESHARE.keeps, tip: 0,
  start: 9.49, perMile: 1.23, perMinute: 0.45,
  fare: 3, ride: 7.3, pass: 108,
};

// Each option is a yearly amount plus an amount per mile. s: settings for a robotaxi today; later: the same for 2035.
function ownOrRide(o, s, later) {
  const minutes = 60 * o.trip / o.mph;
  const pay = Math.max(RIDESHARE.least, o.payMile * o.trip + o.payMinute * minutes), uber = pay / (1 - o.keeps / 100) * (1 + o.tip / 100);
  const waymo = o.start + o.perMile * o.trip + o.perMinute * minutes;
  // a longer trip spreads the same empty miles over more miles with a rider
  const robot = s => { const empty = s.trip * s.empty / (100 - s.empty), driven = cost(s).perDriven; return { empty, driven, mile: driven * (o.trip + empty) / o.trip }; };
  const now = robot(s), then = robot(later);
  const list = [
    { id: "avg", name: "Own the average car", year: o.avgYear + 12 * o.parking, mile: o.avgMile },
    { id: "new", name: "Own a new car", year: o.newYear + 12 * o.parking, mile: o.newMile },
    { id: "cyber", name: "Own a Tesla Cybercab", year: o.cyberYear + 12 * o.parking, mile: o.cyberMile },
    { id: "uber", name: "Uber or Lyft in Seattle", year: 0, mile: uber / o.trip },
    { id: "waymo", name: "Robotaxi, Waymo's fare", year: 0, mile: waymo / o.trip },
    { id: "now", name: "Robotaxi at cost, today", year: 0, mile: now.mile },
    { id: "then", name: "Robotaxi at cost, 2035", year: 0, mile: then.mile },
    { id: "bus", name: "Bus or train, single fares", year: 0, mile: o.people * o.fare / o.ride },
    { id: "pass", name: "Bus or train, monthly pass", year: 12 * o.people * o.pass, mile: 0 },
  ];
  return { minutes, pay, uber, waymo, now, then, list };
}
const total = (x, miles) => x.year + x.mile * miles;

// When is x cheaper than y? always, never, or below or above some miles a year
function cheaper(x, y) {
  const a = y.year - x.year, b = x.mile - y.mile;
  if (a >= 0 && b <= 0) return { when: "always" };
  if (a <= 0 && b >= 0) return { when: "never" };
  return { when: a > 0 ? "below" : "above", miles: a / b };
}

if (typeof module !== "undefined") module.exports = { OWN, SEATTLE, ownOrRide, total, cheaper };
