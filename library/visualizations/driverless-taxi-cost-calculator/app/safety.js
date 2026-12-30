// Safety against delay: what each price on robotaxis saves in time and adds in crashes, on weekday mornings in King, Pierce and Snohomish counties.
// index.html and verify.mjs use this file. It does the same sums as library/analysis/robotaxi-safety-vs-delay/weigh.py, with every assumption open to change.
const TRADE = { none: "No charge", flat: "Flat 10¢", live25: "Live, free to 25¢", live100: "Live, free to $1", floor20: "Live, 10¢ to 20¢", floor25: "Live, 10¢ to 25¢", floor35: "Live, 10¢ to 35¢", floor50: "Live, 10¢ to 50¢", floor100: "Live, 10¢ to $1" };
// From the traffic model, one morning, with robotaxis at 5% or 30% of car trips. Miles by robotaxis, their highway miles, and miles by everyone else; hours of delay for
// robotaxis, for everyone else, and for people who aren't commuting; commuters' gain against today and charges paid, in dollars
const TRAFFIC = {
  5: {
    none: [2851333, 920025, 26065326, 10685, 92399, 19272, 25611, 0],
    flat: [2402918, 693070, 26320154, 8491, 92049, 18937, -2166, 119520],
    live25: [2361532, 639503, 26389285, 6206, 92213, 18639, 30813, 110518],
    live100: [2066984, 492922, 26581825, 3285, 91879, 18210, 50238, 92710],
    floor20: [2274696, 605694, 26404546, 6836, 92073, 18708, 10688, 132786],
    floor25: [2195726, 563271, 26456023, 6085, 92027, 18601, 14900, 137366],
    floor35: [2107567, 513863, 26517312, 5089, 92027, 18466, 21932, 136787],
    floor50: [2011648, 466623, 26580455, 4120, 91937, 18325, 28983, 129763],
    floor100: [1910134, 425843, 26639360, 3165, 91690, 18170, 34757, 114620],
  },
  30: {
    none: [16076775, 4996815, 17477894, 70401, 70286, 25813, 279900, 0],
    flat: [13753725, 3859485, 18592130, 52897, 69937, 23433, 97470, 650743],
    live25: [13572222, 3669518, 18937318, 39354, 71066, 21728, 204983, 679876],
    live100: [12139445, 2926381, 19808500, 20677, 69976, 18970, 272437, 640194],
    floor20: [13196981, 3492992, 18959286, 42860, 70568, 22155, 125396, 753792],
    floor25: [12833931, 3304909, 19160598, 38264, 70441, 21504, 131064, 799409],
    floor35: [12424775, 3073210, 19426636, 32304, 70552, 20683, 149523, 823375],
    floor50: [11963556, 2834190, 19705166, 26187, 70168, 19772, 175335, 810225],
    floor100: [11458396, 2606467, 19994921, 19824, 69314, 18758, 198303, 741577],
  },
};
const BEFORE = { miles: 27924601, delay: 95783 }; // the same morning today, without robotaxis
const CRASHES = { fatal: 286, serious: 1414, minor: 6144, possible: 9074, none: 39258 }; // three counties, 2023
const CRASH_COST = { serious: 760000, minor: 255000, possible: 149000, none: 15100 }; // dollars each; deaths are in SAFE
const ALL_MILES = 28338858494; // driven in the three counties, 2023
const SAFE = { size: 5, price: "floor25", count: "all", highways: 1, hour: 19.4, people: 1.3, fatal: 12894000, injury: 81, damage: 63, prevents: 1 };
const EMPTY_MILES = 0.45, MORNINGS = 250;

// Crash cost of a mile driven by a person and by a robotaxi, in dollars
function perMile(a) {
  const hurt = (CRASHES.fatal * a.fatal + ["serious", "minor", "possible"].reduce((t, k) => t + CRASHES[k] * CRASH_COST[k], 0)) / ALL_MILES * a.prevents, plain = CRASHES.none * CRASH_COST.none / ALL_MILES * a.prevents;
  return { person: hurt + plain, robot: hurt * (1 - a.injury / 100) + plain * (1 - a.damage / 100) };
}
// A year of weekday mornings: crash costs, dollars of delay, and hours of delay for people
function morning(row, a) {
  const [robot, fast, other, robotDelay, otherDelay] = row, c = perMile(a), asPeople = a.highways ? 0 : fast, hours = MORNINGS * a.people * (otherDelay + (1 - EMPTY_MILES) * robotDelay);
  const risk = MORNINGS * a.prevents * (other + asPeople + (robot - asPeople) * (1 - a.injury / 100)) / ALL_MILES;
  return { crash: MORNINGS * (c.person * (other + asPeople) + c.robot * (robot - asPeople)), delay: a.hour * hours, hours, fatal: CRASHES.fatal * risk, serious: CRASHES.serious * risk };
}
// Every price at one size, against no charge and against today
function trade(a) {
  const rows = TRAFFIC[a.size], none = morning(rows.none, a), today = morning([0, 0, BEFORE.miles, 0, BEFORE.delay], a);
  return Object.keys(rows).map(id => {
    const r = rows[id], m = morning(r, a), delay = none.delay - m.delay, crash = m.crash - none.crash;
    const travel = MORNINGS * (r[6] + r[7] - rows.none[6] + a.hour * a.people * (rows.none[5] - r[5]));
    const gain = a.count === "all" ? travel : delay;
    return { id, delay, crash, travel, gain, net: gain - crash, hours: none.hours - m.hours, fatal: m.fatal - none.fatal, serious: m.serious - none.serious,
      today: { crash: today.crash - m.crash, delay: today.delay - m.delay, hours: today.hours - m.hours, fatal: today.fatal - m.fatal, serious: today.serious - m.serious } };
  });
}

if (typeof module !== "undefined") module.exports = { TRADE, TRAFFIC, BEFORE, CRASHES, CRASH_COST, ALL_MILES, SAFE, perMile, trade };
