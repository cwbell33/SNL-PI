/* The driverless-car traffic model, small enough to run in a browser. Used by index.html (in a worker) and by verify.mjs (in Node).

It follows ../../../analysis/autonomous-vehicle-congestion/scenarios.py and Assign.java, on a sample of commutes:
1. each sampled commute has a handful of realistic routes; in each half hour, drivers pick among them by minutes, tolls and taste;
2. compared with today, drivers move between half hours, and between driving, transit and not driving;
3. their cars change the traffic on each road from what the full model has today, and speeds respond;
4. repeat until traffic settles.
SPREAD is the one number the full model doesn't have: it always sends a driver down the single best route, while here drivers
split between routes that are within a fraction of a minute of each other, which keeps a sample from jumping about.
*/
const T = 8, HOURS = [1, .5, .5, .5, .5, .5, .5, 1], BG = [.3, .6, .6, 1, 1, 1, 1, 1], KM = 1.609344;
const BY_FULL = [[0, 0], [50, .05], [70, .15], [90, .30], [100, .55], [120, 1]], BY_LOST = [[0, 0], [2, .10], [6, .25], [15, .55], [30, 1]];

async function unpack(d) {  // gzipped base64 text to lists of numbers
  const kinds = { f4: Float32Array, u4: Uint32Array, u2: Uint16Array, i2: Int16Array, u1: Uint8Array }, out = {};
  for (const [k, v] of Object.entries(d)) {
    if (!v || !v.t) { out[k] = v; continue; }
    const s = atob(v.b), a = new Uint8Array(s.length);
    for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
    const x = new kinds[v.t](await new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    out[k] = v.scale ? Float32Array.from(x, q => q * v.scale) : x;
  }
  return out;
}

class Model {
  constructor(d) {
    Object.assign(this, d);
    const L = this.L = d.t0.length, G = this.G = d.superPtr.length - 1, P = this.P = d.pathPtr.length - 1, S = this.S = d.samplePtr.length - 1;
    this.enough = .01;
    this.R = d.region.lastIndexOf(1) + 1;  // the first R commutes make the traffic; the rest are only for the table
    this.x0 = new Float64Array(T * L);
    for (let i = 0; i < T * L; i++) this.x0[i] = d.flow0[i];
    this.pathOf = new Uint32Array(P);
    for (let s = 0; s < S; s++) for (let p = d.samplePtr[s]; p < d.samplePtr[s + 1]; p++) this.pathOf[p] = s;
    // chance of each ideal departure time for each home tract, and of leaving in each slot given it
    const A = this.A = d.A, U = T + 2, H = d.mix.length / A;
    this.who = new Float64Array(H * A); this.P0 = new Float64Array(H * A * U); this.slot = new Float64Array(H * U);
    for (let h = 0; h < H; h++) for (let a = 0; a < A; a++) {
      let w = 0;
      for (let t = 0; t < U; t++) { const j = d.mix[h * A + a] * d.like[a * U + t] * d.fix[h * U + t]; this.P0[(h * A + a) * U + t] = j; w += j; this.slot[h * U + t] += j; }
      this.who[h * A + a] = w;
      for (let t = 0; t < U; t++) this.P0[(h * A + a) * U + t] /= Math.max(w, 1e-12);
    }
    this.zero = { share: 0, empty: 0, ease: 1, capacity: 1, comfort: 0, who: 'av', where: 'none', price: 'delay', cap: 1, points: 100 };
    const c = this.setup(this.zero), m = this.minutes(this.x0, c);
    this.min0 = m;
    this.costs(m, null, c);
    this.base = { C: this.C.map(x => Float64Array.from(x)), D: this.D.map(x => Float64Array.from(x)) };
    const r = this.demand(c, 0, S);
    this.y0 = this.load(c);
    // one sampled commute stands for about 80 cars, too lumpy for a side street, so a road's change is scaled to its real traffic
    this.scale = this.x0.map((x, i) => Math.min((x + this.even) / (this.y0[i] + this.even), 3));
    this.measure0 = this.measure(this.x0, m, c, r);
  }

  setup(p) {
    const growth = .15 * (1 - p.ease) / (1 - .65), trip = 1 / (1 - p.empty);
    const c = { ...p, trip, cars: 1 + p.share * (trip - 1), bg: 1 + p.share * (trip * (1 + growth) - 1) };
    c.vot = 60 * this.bTime / this.bPrice * (1 - p.share * (1 - p.ease)) / c.cars;
    c.groups = [];
    if (p.share < 1) c.groups.push({ share: 1 - p.share, ease: 1, trip: 1, pays: p.who === 'all' ? 1 : 0 });
    if (p.share > 0) c.groups.push({ share: p.share, ease: p.ease, trip, pays: trip });
    return c;
  }

  minutes(x, c) {  // minutes on each road for drivers leaving in each slot
    const { L, t0, k, bg } = this, m = new Float64Array(T * L), q = 1 / c.capacity ** 4;
    for (let i = 0; i < L; i++) {
      let before = 0;
      for (let t = 0; t < T; t++) {
        const r = x[i * T + t] / HOURS[t], v = (t ? (r + before) / 2 : r) + bg[i] * BG[t] * c.bg;
        m[i * T + t] = t0[i] + k[i] * q * v * v * v * v;
        before = r;
      }
    }
    return m;
  }

  wanted(x, m, c) {  // the charge on each road, in dollars
    const { L, t0, km, kind } = this, fee = new Float64Array(T * L);
    if (c.where === 'none') return fee;
    const allowed = i => c.where === 'all' || c.where === 'points' || (c.where === 'highways' ? kind[i] === 0 : kind[i] <= 1);
    for (let i = 0; i < L; i++) {
      if (!allowed(i)) continue;
      const miles = km[i] / KM;
      let before = 0;
      for (let t = 0; t < T; t++) {
        const late = m[i * T + t] - t0[i], r = x[i * T + t] / HOURS[t], v = (t ? (r + before) / 2 : r) + this.bg[i] * BG[t] * c.bg;
        before = r;
        let f;
        if (c.price === 'delay') f = Math.min(4 * late * c.vot / 60, c.cap * miles);
        else if (c.price === 'flat') f = c.cap * miles;
        else {
          const level = c.price === 'full' ? 100 * v / (this.road[i] * c.capacity) : 60 * late / miles;
          let s = 0;
          for (const [from, rate] of c.price === 'full' ? BY_FULL : BY_LOST) if (level >= from) s = rate;
          f = s * c.cap * miles;
        }
        fee[i * T + t] = f;
      }
    }
    if (c.where !== 'points') return fee;
    const at = new Float64Array(T * L);
    for (let n = 0; n < Math.min(c.points, this.site.length); n++) for (let t = 0; t < T; t++) {
      let s = 0;
      for (let j = this.nearPtr[n]; j < this.nearPtr[n + 1]; j++) s += fee[this.near[j] * T + t];
      at[this.site[n] * T + t] += s;
    }
    return at;
  }

  bySuper(v) {
    const { G, L, superPtr } = this, out = new Float64Array(G * T);
    for (let g = 0; g < G; g++) for (let j = superPtr[g]; j < superPtr[g + 1]; j++) for (let t = 0; t < T; t++) out[g * T + t] += v[j * T + t];
    return out;
  }

  costs(m, fee, c, from = 0, to = this.S) {  // what every sampled commute costs each group in each slot, and how it splits over routes
    const { samplePtr, pathPtr, step, fixedMin, odd, toll, restKm } = this, M = this.bySuper(m), F = fee && this.bySuper(fee), K = c.groups.length, mu = 1 / this.spread;
    const any = c.where !== 'none', flat = any && c.price === 'flat' ? c.cap / KM : 0;
    this.C = c.groups.map(() => new Float64Array(this.S * T)); this.D = c.groups.map(() => new Float64Array(this.S * T)); this.Q = c.groups.map(() => new Float64Array(this.S * T));
    this.split = c.groups.map(() => new Float32Array(this.P * T));
    const pm = new Float64Array(64 * T), pf = new Float64Array(64 * T), e = new Float64Array(64);
    for (let s = from; s < to; s++) {
      const a = samplePtr[s], n = samplePtr[s + 1] - a;
      for (let i = 0; i < n; i++) {
        const p = a + i;
        for (let t = 0; t < T; t++) { pm[i * T + t] = fixedMin[p]; pf[i * T + t] = 0; }
        for (let j = pathPtr[p]; j < pathPtr[p + 1]; j++) {
          const g = step[j] * T, o = i * T;
          for (let t = 0; t < T; t++) pm[o + t] += M[g + t];
          if (F) for (let t = 0; t < T; t++) pf[o + t] += F[g + t];
        }
        if (flat) { const k = p * 3, more = flat * (restKm[k] + (c.where === 'highways' ? 0 : restKm[k + 1]) + (c.where === 'all' ? restKm[k + 2] : 0)); if (c.where !== 'points') for (let t = 0; t < T; t++) pf[i * T + t] += more; }
      }
      for (let g = 0; g < K; g++) {
        const { ease, pays } = c.groups[g], per = this.weight * this.bPrice / (this.bTime * this.income[s] * ease);
        for (let t = 0; t < T; t++) {
          let best = Infinity;
          for (let i = 0; i < n; i++) {
            const p = a + i;
            e[i] = pm[i * T + t] + odd[p] + (toll[p * 2] * this.sr520[t] + toll[p * 2 + 1] * this.sr99[t] + pays * pf[i * T + t]) * per;
            if (e[i] < best) best = e[i];
          }
          let z = 0, d = 0, q = 0;
          for (let i = 0; i < n; i++) { const w = Math.exp((best - e[i]) * mu); e[i] = w; z += w; }
          for (let i = 0; i < n; i++) {
            const w = e[i] / z, p = a + i;
            this.split[g][p * T + t] = w; d += w * pm[i * T + t]; q += w * pays * pf[i * T + t];
          }
          const o = s * T + t;
          this.C[g][o] = best - Math.log(z) / mu; this.D[g][o] = d; this.Q[g][o] = q;  // Q: the new charge only
        }
      }
    }
  }

  demand(c, from = 0, to = this.S, each = null) {  // cars by commute, group and slot; and who switches
    const { A, bTime, bPrice, bEarly, bLate, late, who, P0 } = this, U = T + 2, V = new Float64Array(U), v0 = new Float64Array(U), v1 = new Float64Array(U), b1 = new Float64Array(U), e0 = new Float64Array(U), e1 = new Float64Array(U), ev = new Float64Array(U), eL = new Float64Array(U);
    this.N = c.groups.map(() => new Float64Array(this.S * T));
    const sum = { cars: 0, outside: 0, transit: 0, other: 0, gain: 0, paid: 0 };
    for (let g = 0; g < c.groups.length; g++) {
      const { share, ease, pays } = c.groups[g], C = this.C[g], D = this.D[g], Q = this.Q[g], N = this.N[g];
      for (let s = from; s < to; s++) {
        const h = this.homeRow[s] * A, vot = this.income[s], per = this.weight * bPrice / (bTime * vot * ease), o = s * T, n = this.cars[s] * share, tr = this.transit[s], ot = this.other[s];
        let today = 0;
        for (let t = 0; t < T; t++) today += this.base.D[0][o + t] * HOURS[t];
        today = Math.max(today / 5, 5);
        for (let t = 0; t < U; t++) {
          const u = o + Math.max(Math.min(t, T) - 1, 0), money = per * (Q[u] + this.oldToll(s, g, u - o));
          v1[t] = bTime * vot * (1 - ease) * (C[u] - money);
          if (t) { v0[t] = -bTime * vot * (C[u] - (1 - ease) * money - this.base.C[0][u]); b1[t] = D[u] - this.base.D[0][u]; } else v0[t] = b1[t] = 0;
        }
        for (let t = 0; t < U; t++) { e0[t] = Math.exp(v0[t] + bEarly * b1[t]); e1[t] = (bEarly + bLate) * b1[t]; ev[t] = Math.exp(v1[t]); eL[t] = Math.exp(-e1[t]); }
        let cars = 0, moved = 0, usual = 0;
        for (let a = 0; a < A; a++) {
          const w = who[h + a];
          if (w < 1e-7) continue;
          let all = 0, plain = 0;
          const r = (h + a) * U;
          for (let t = 0; t < U; t++) {
            const l = late[a * U + t], p = P0[r + t] * e0[t] * (l === 0 ? 1 : l === 1 ? eL[t] : Math.exp(-l * e1[t]));
            plain += p; all += V[t] = p * ev[t];
          }
          const loss = -Math.log(Math.max(all, 1e-25)), easier = -Math.log(Math.max(plain, 1e-25)) - loss;
          const fT = Math.max(1 + loss / (bTime * vot) / today, .3) ** this.transitPower, fO = Math.exp(this.lam * (loss + easier) - c.comfort * easier);
          const k = (1 + tr) / Math.max(1 + tr * fT, 1e-12), c2 = k * (k + ot) / Math.max(k + ot * fO, 1e-12), q1 = n * w * c2;
          for (let t = 0; t < U; t++) { const q = q1 * V[t] / all; if (t && t <= T) { N[o + t - 1] += q; sum.paid += this.region[s] * q * Q[o + t - 1]; } else sum.outside += this.region[s] * q; }
          cars += q1; usual += n * w; moved += n * w * tr * (fT * k - 1);
          sum.gain -= this.region[s] * (n * w + q1) / 2 * loss / bPrice;
          sum.other += this.region[s] * n * w * (k - c2);
        }
        sum.cars += this.region[s] * cars; sum.transit += this.region[s] * moved;
        if (each) each(s, g, cars, moved, usual);  // usual: today's cars in this window; some people commute at other times or not that day
      }
    }
    return sum;
  }

  oldToll(s, g, t) {  // tolls that exist today, averaged over the routes used
    let q = 0;
    for (let p = this.samplePtr[s]; p < this.samplePtr[s + 1]; p++) {
      const a = this.toll[p * 2], b = this.toll[p * 2 + 1];
      if (a || b) q += this.split[g][p * T + t] * (a * this.sr520[t] + b * this.sr99[t]);
    }
    return q;
  }

  load(c) {  // cars those choices put on each group of roads, then on each road
    const { R: S, G, L, samplePtr, pathPtr, step, superPtr } = this, y = new Float64Array(G * T), out = new Float64Array(T * L), q = new Float64Array(T);
    this.slotCars = new Float64Array(T);
    for (let s = 0; s < S; s++) {
      for (let t = 0; t < T; t++) for (let g = 0; g < c.groups.length; g++) this.slotCars[t] += this.N[g][s * T + t] * c.groups[g].trip;
      for (let p = samplePtr[s]; p < samplePtr[s + 1]; p++) {
        let some = 0;
        for (let t = 0; t < T; t++) { q[t] = 0; for (let g = 0; g < c.groups.length; g++) q[t] += this.N[g][s * T + t] * this.split[g][p * T + t] * c.groups[g].trip; some += q[t]; }
        if (some < 1e-4) continue;
        for (let j = pathPtr[p]; j < pathPtr[p + 1]; j++) { const o = step[j] * T; for (let t = 0; t < T; t++) y[o + t] += q[t]; }
      }
    }
    for (let g = 0; g < G; g++) for (let j = superPtr[g]; j < superPtr[g + 1]; j++) for (let t = 0; t < T; t++) out[j * T + t] += y[g * T + t];
    return out;
  }

  measure(x, m, c, sums) {
    const { L, t0, km, kind, bg } = this, hours = [0, 0], lost = [0, 0];
    let miles = 0;
    for (let i = 0; i < L; i++) for (let t = 0; t < T; t++) {
      const v = x[i * T + t] + bg[i] * BG[t] * c.bg * HOURS[t], d = v * (m[i * T + t] - t0[i]) / 60;
      lost[kind[i] ? 1 : 0] += d; miles += v * km[i] / KM; hours[0] += v * m[i * T + t] / 60;
    }
    // roads no sampled route uses: their traffic grows in step with all commuting cars, and with other traffic
    const r = this.sumsCars ? this.slotCars.reduce((a, b) => a + b, 0) / this.sumsCars : 1;
    if (!this.sumsCars) this.sumsCars = this.slotCars ? this.slotCars.reduce((a, b) => a + b, 0) : 0;
    for (let g = 0; g < 2; g++) for (let i = 0; i < 5; i++) for (let j = 0; j < 2; j++) lost[g] += this.rest[g][i][j] * (r ** (4 - i + (j ? 0 : 1))) * (c.bg ** (i + j)) / c.capacity ** 4;
    miles += this.restMiles[0] * r + this.restMiles[1] * c.bg;
    return { delay: lost[0] + lost[1], highway: lost[0], street: lost[1], miles, hours: hours[0], ...sums };
  }

  fullness(x, c) {  // cars an hour as a share of what each road can carry
    const { L, bg, road } = this, out = new Float32Array(T * L);
    for (let i = 0; i < L; i++) { let before = 0; for (let t = 0; t < T; t++) { const r = x[i * T + t] / HOURS[t]; out[i * T + t] = ((t ? (r + before) / 2 : r) + bg[i] * BG[t] * c.bg) / (road[i] * c.capacity); before = r; } }
    return out;
  }

  routesOf(q, t, c) {  // share of a pair's cars on each road, from the last run
    const { S, superPtr, pathPtr, samplePtr, step } = this, got = new Map();
    let all = 0;
    for (let s = this.R; s < S; s++) {
      if (this.pairOf[s] !== q) continue;
      c.groups.forEach((g, k) => { const n = this.cars[s] * g.share; all += n;
        for (let p = samplePtr[s]; p < samplePtr[s + 1]; p++) { const w = n * this.split[k][p * T + t]; if (w > 1e-3 * n) for (let j = pathPtr[p]; j < pathPtr[p + 1]; j++) got.set(step[j], (got.get(step[j]) || 0) + w); } });
    }
    const out = [];
    for (const [g, w] of got) for (let j = superPtr[g]; j < superPtr[g + 1]; j++) out.push([j, w / all]);
    return out;
  }

  async run(p, rounds = 24, tick = null) {  // tick(round, share of traffic still moving) is waited for; if it says true, the run stops
    const c = this.setup(p), { L, S } = this;
    // Solve for the change in traffic that reproduces itself, by Anderson's method: each guess mixes the last few so their misses cancel.
    const N = T * L, d = new Float64Array(N), x = new Float64Array(N), KEEP = 5, past = [];
    let fee = null, m, miss = 1, sums, n = 0, best = null, step = .25;
    for (let i = 0; i < N; i++) d[i] = this.scale[i] * this.y0[i] * (c.cars - 1);
    const put = () => { for (let i = 0; i < N; i++) x[i] = Math.max(this.x0[i] + d[i], 0); };
    for (n = 1; n <= rounds; n++) {
      put();
      m = this.minutes(x, c);
      const want = this.wanted(x, m, c);
      if (!fee) fee = want; else for (let i = 0; i < N; i++) fee[i] += .5 * (want[i] - fee[i]);
      this.costs(m, fee, c, 0, this.R); sums = this.demand(c, 0, this.R);
      const y = this.load(c), f = new Float32Array(N);
      let off = 0, all = 0;
      for (let i = 0; i < N; i++) { f[i] = this.scale[i] * (y[i] - this.y0[i]) - d[i]; const w = this.t0[(i / T) | 0]; off += Math.abs(f[i]) * w; all += x[i] * w; }
      miss = off / all;
      if (!best || miss < best.miss) best = { miss, d: Float32Array.from(d), fee: Float32Array.from(fee) };
      if (tick && await tick(n, miss)) return null;
      if (miss < this.enough && n >= 4) break;
      if (n === rounds) break;
      past.push({ d: Float32Array.from(d), f }); if (past.length > KEEP + 1) past.shift();
      const k = past.length - 1, g = new Float64Array(k);
      if (k) {  // least squares on the differences between misses, weighted to minutes
        const Q = Array.from({ length: k }, () => new Float64Array(k + 1)), last = past[k].f;
        for (let i = 0; i < N; i++) {
          const w = this.t0[(i / T) | 0] / (this.x0[i] + 50);
          for (let a = 0; a < k; a++) { const u = (last[i] - past[a].f[i]) * w; Q[a][k] += u * last[i]; for (let b = a; b < k; b++) Q[a][b] += u * (last[i] - past[b].f[i]); }
        }
        for (let a = 0; a < k; a++) { Q[a][a] *= 1.01; for (let b = 0; b < a; b++) Q[a][b] = Q[b][a]; }
        for (let a = 0; a < k; a++) for (let b = a + 1; b < k; b++) { const r = Q[b][a] / Q[a][a]; for (let j = a; j <= k; j++) Q[b][j] -= r * Q[a][j]; }
        for (let a = k - 1; a >= 0; a--) { let v = Q[a][k]; for (let b = a + 1; b < k; b++) v -= Q[a][b] * g[b]; g[a] = v / Q[a][a]; }
      }
      for (let i = 0; i < N; i++) {
        let u = past[k].d[i], v = past[k].f[i];
        for (let a = 0; a < k; a++) { u -= g[a] * (past[k].d[i] - past[a].d[i]); v -= g[a] * (past[k].f[i] - past[a].f[i]); }
        d[i] = u + step * v;
      }
    }
    d.set(best.d); fee = Float64Array.from(best.fee); miss = best.miss; put();
    m = this.minutes(x, c);
    this.costs(m, fee, c, 0, S);
    const pairs = this.pairs.map(q => ({ ...q, now: new Float64Array(T), then: new Float64Array(T), paid: new Float64Array(T), wt: 0, cars0: 0, cars1: 0, transit0: 0, moved: 0 }));
    sums = this.demand(c, 0, S, (s, g, cars, moved, n0) => {
      const q = this.pairOf[s];
      if (q === 65535) return;
      const o = pairs[q], w = n0;
      for (let t = 0; t < T; t++) { o.now[t] += w * this.base.D[0][s * T + t]; o.then[t] += w * this.D[g][s * T + t]; o.paid[t] += w * this.Q[g][s * T + t]; }
      o.wt += w; o.cars0 += n0; o.cars1 += cars; o.transit0 += n0 * this.transit[s]; o.moved += moved;
    });
    for (const o of pairs) { for (let t = 0; t < T; t++) { o.now[t] /= o.wt; o.then[t] /= o.wt; o.paid[t] /= o.wt; } }
    this.load(c);
    return { c, x, m, fee, d, miss, rounds: Math.min(n, rounds), now: this.measure(x, m, c, sums), was: this.measure0, pairs };
  }
}
if (typeof module !== 'undefined') module.exports = { Model, unpack, T, HOURS, BG, KM };
