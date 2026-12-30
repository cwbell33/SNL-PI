// A private self-driving car against a standard new car: a year's cost, line by line. index.html and verify.mjs use this file.
// Starting values are rounded from the private-car analysis; verify.mjs checks them and the totals against its tables.
const DRIVE = { miles: 15000, mph: 29.2, hour: 19.4, easier: 30, interest: 3.007, taxes: 2.037, price: 39376, lost: 56.15, insurance: 2098, energy: 17.3, repairs: 11.7 };
// lost: % of the price gone after five years. energy and repairs: cents a mile. fee: dollars a month. extra: electric-car fees a year
const CARS = {
  cybercab: { name: "Tesla Cybercab", cases: {
    low: { aPrice: 29990, aLost: 56.15, aInsurance: 974, aEnergy: 2.97, aRepairs: 9.35, aFee: 115, aExtra: 225 },
    middle: { aPrice: 29990, aLost: 76.84, aInsurance: 1558, aEnergy: 7.43, aRepairs: 10.68, aFee: 299, aExtra: 225 },
    high: { aPrice: 29990, aLost: 100, aInsurance: 2314, aEnergy: 9, aRepairs: 11.89, aFee: 299, aExtra: 225 },
  } },
  added: { name: "Standard car with self-driving added", cases: {
    low: { aPrice: 45201, aLost: 56.15, aInsurance: 1096, aEnergy: 15.57, aRepairs: 11.7, aFee: 0, aExtra: 0 },
    middle: { aPrice: 55976, aLost: 56.15, aInsurance: 1891, aEnergy: 16.44, aRepairs: 11.7, aFee: 0, aExtra: 0 },
    high: { aPrice: 61218, aLost: 71.79, aInsurance: 2447, aEnergy: 17.3, aRepairs: 11.7, aFee: 115, aExtra: 0 },
  } },
};
const WEAR = 0.09 / 4422; // AAA's cars lose about 9 cents of value for each extra mile, against $4,422 a year at 15,000 miles

function compareCars(d) {
  const value = (price, lost) => price * lost / 100 / 5 * Math.max(0, 1 + WEAR * (d.miles - 15000));
  const lines = [
    ["Value lost", value(d.price, d.lost), value(d.aPrice, d.aLost)],
    ["Loan interest", d.price * d.interest / 100, d.aPrice * d.interest / 100],
    ["Taxes and registration", d.price * d.taxes / 100, d.aPrice * d.taxes / 100 + d.aExtra],
    ["Insurance", d.insurance, d.aInsurance],
    ["Fuel or charging", d.miles * d.energy / 100, d.miles * d.aEnergy / 100],
    ["Repairs and tires", d.miles * d.repairs / 100, d.miles * d.aRepairs / 100],
    ["Self-driving subscription", 0, 12 * d.aFee],
  ].map(([name, standard, robot]) => ({ name, standard, robot }));
  const sum = k => lines.reduce((t, x) => t + x[k], 0), standard = sum("standard"), robot = sum("robot"), hours = d.miles / d.mph, worth = hours * d.hour;
  return { lines, standard, robot, more: robot - standard, hours, worth, freed: worth * d.easier / 100,
    evenFee: d.aFee - (robot - standard) / 12, evenEasier: worth ? 100 * (robot - standard) / worth : Infinity };
}

if (typeof module !== "undefined") module.exports = { DRIVE, CARS, compareCars };
