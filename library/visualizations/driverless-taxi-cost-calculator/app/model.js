// The cost arithmetic and the starting points. index.html and verify.mjs both use this file.
const START = {
  waymo: { name: "Waymo today, roughly", rides: 19, trip: 4.3, empty: 48, price: 125000, years: 5, life: 400000, insurance: 14900, cars: 43, post: 211662,
    running: 0.15, cleanEvery: 40, cleaning: 19, other: 9700, keep: 0, feeMile: 0, feeRide: 0 },
  ms2025: { name: "Morgan Stanley, 2025", rides: 8, trip: 4.3, empty: 48, price: 120000, years: 5, life: 400000, insurance: 14900, cars: 26, post: 211662,
    running: 0.15, cleanEvery: 40, cleaning: 19, other: 15150, keep: 0, feeMile: 0, feeRide: 0 },
  ms2035: { name: "Morgan Stanley, 2035", rides: 16, trip: 4.3, empty: 48, price: 72000, years: 5, life: 400000, insurance: 4700, cars: 38, post: 211662,
    running: 0.15, cleanEvery: 40, cleaning: 19, other: 21600, keep: 40, feeMile: 0, feeRide: 0 },
  cheap: { name: "Cheap car, very busy", rides: 30, trip: 4.3, empty: 30, price: 30000, years: 5, life: 400000, insurance: 4700, cars: 38, post: 211662,
    running: 0.15, cleanEvery: 40, cleaning: 19, other: 9700, keep: 10, feeMile: 0, feeRide: 0 },
};

function cost(s) {
  const rides = s.rides * 365;
  const ridden = rides * s.trip;
  const driven = ridden / (1 - s.empty / 100);
  const lasts = Math.min(s.years, s.life / driven); // years until it is worn out or replaced, whichever comes first
  const parts = {
    car: s.price / lasts,
    insurance: s.insurance,
    remote: s.post / s.cars,
    running: s.running * driven,
    cleaning: (rides / s.cleanEvery) * s.cleaning,
    other: s.other,
    fees: s.feeMile * driven + s.feeRide * rides,
  };
  const year = Object.values(parts).reduce((a, b) => a + b, 0);
  const perRide = year / rides;
  return { rides, ridden, driven, lasts, parts, year, perRide, perDriven: year / driven, perRidden: year / ridden, fare: perRide / (1 - s.keep / 100) };
}

// Uber or Lyft with a driver, for a trip starting in Seattle: the least the driver can be paid in 2027, plus the share Uber kept in 2024. Before tips.
const RIDESHARE = { minute: 0.72, mile: 1.69, least: 6.34, keeps: 0.35 };

function rideshare(miles, minutes, keeps = RIDESHARE.keeps) {
  const driver = Math.max(RIDESHARE.least, RIDESHARE.mile * miles + RIDESHARE.minute * minutes);
  return { driver, fare: driver / (1 - keeps) };
}

if (typeof module !== "undefined") module.exports = { START, RIDESHARE, cost, rideshare };
