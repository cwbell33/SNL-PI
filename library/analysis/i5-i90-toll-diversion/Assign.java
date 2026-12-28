/* The inner loop of diversion.py, in Java for speed: started by diversion.py with `java Assign.java`, never by hand.

For each home point: the fastest route to every workplace in each departure slot, the change in when and how people travel
compared with today, and the cars those choices put on each road. What the numbers mean is explained in diversion.py.
Reads raw/static.bin once, then one line per round: mode, input file, output file, base file ("-" if none), and optionally a
file that splits drivers into groups (used by ../autonomous-vehicle-congestion). Without it there is one group and nothing changes.
*/
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.IntStream;

public class Assign {
    static ByteBuffer load(String p) throws IOException {
        return ByteBuffer.wrap(Files.readAllBytes(Path.of(p))).order(ByteOrder.LITTLE_ENDIAN);
    }
    static int[] ints(ByteBuffer b, int n) { int[] a = new int[n]; b.asIntBuffer().get(a); b.position(b.position() + 4 * n); return a; }
    static double[] doubles(ByteBuffer b, int n) { double[] a = new double[n]; b.asDoubleBuffer().get(a); b.position(b.position() + 8 * n); return a; }

    // network and people, fixed for the whole run
    static int n, m, T, A, homes, pairs, nGroups, workN;
    static double sigma, votSigma, bPrice, bTime, bEarly, bLate, transitPower;
    static int[] ptr, to, group, homeNode, homeTract, homeFrom, homeTo, workPtr, workNode;
    static double[] free, homeShare, homeQ, workShare, people, car, transit, other, joint, late, slotHours;
    static int tracts;

    // this round
    static double[] cost, toll, on5, on90, bias;
    static double lam, tollWeight;
    static double comfortLam;  // how strongly an easier drive, rather than a cheaper or faster one, brings in new car trips
    static double[][] kinds = {{1, 1, 1, 0}};  // per group: share of drivers, weight on time, cars on the road per car trip, share of the fee paid
    static double[] fee;  // dollars per link and slot, on top of tolls
    static float[] base;  // homes' pairs x T x 2 (what drivers weigh up, minutes)
    static long[] baseAt;

    static final int TOTALS = 7, SUMS = 7;  // see main

    static class Room {
        double[] dist = new double[n], c = new double[m], load = new double[n];
        double[] aTime = new double[n], aToll = new double[n], a5 = new double[n], a90 = new double[n];
        int[] prevEdge = new int[n], prev = new int[n], order = new int[n], heap = new int[n + 1], pos = new int[n];
        double[] y = new double[T * m];
        double[] totals = new double[TOTALS * T], sums = new double[SUMS], tract = new double[tracts * 4];
        int size, settled;
        int[][] orders = new int[T][], prevs = new int[T][], edges = new int[T][];

        void up(int i) {
            int v = heap[i]; double d = dist[v];
            while (i > 0) { int q = (i - 1) >> 2; int u = heap[q]; if (dist[u] <= d) break; heap[i] = u; pos[u] = i; i = q; }
            heap[i] = v; pos[v] = i;
        }
        void down(int i) {
            int v = heap[i]; double d = dist[v];
            while (true) {
                int f = 4 * i + 1; if (f >= size) break;
                int b = f, e = Math.min(f + 4, size);
                for (int k = f + 1; k < e; k++) if (dist[heap[k]] < dist[heap[b]]) b = k;
                int u = heap[b]; if (dist[u] >= d) break;
                heap[i] = u; pos[u] = i; i = b;
            }
            heap[i] = v; pos[v] = i;
        }
        void dijkstra(int s) {
            Arrays.fill(dist, Double.POSITIVE_INFINITY); Arrays.fill(pos, -1);
            settled = 0; size = 1; heap[0] = s; pos[s] = 0; dist[s] = 0; prev[s] = -1; prevEdge[s] = -1;
            while (size > 0) {
                int v = heap[0]; size--;
                if (size > 0) { heap[0] = heap[size]; pos[heap[0]] = 0; down(0); }
                pos[v] = -2; order[settled++] = v;
                double d = dist[v];
                for (int e = ptr[v]; e < ptr[v + 1]; e++) {
                    int w = to[e]; double x = d + c[e];
                    if (x < dist[w]) {
                        dist[w] = x; prev[w] = v; prevEdge[w] = e;
                        if (pos[w] == -1) { heap[size] = w; up(size++); } else up(pos[w]);
                    }
                }
            }
        }
    }

    static void home(int h, String mode, float[] out, Room r, double[] kind) {
        int i = homeTract[h], a0 = homeFrom[h], J = homeTo[h] - a0;
        double hs = homeShare[h] * kind[0], ease = kind[1], perTrip = kind[2], pays = kind[3];
        SplittableRandom rng = new SplittableRandom(1000003L * h + 17);
        double[] opinion = new double[nGroups];
        for (int g = 0; g < nGroups; g++) opinion[g] = Math.exp(sigma * rng.nextGaussian() - sigma * sigma / 2);
        opinion[0] = 1;
        double vot0 = homeQ[h], vot = vot0 * ease, perDollar = tollWeight * bPrice / (bTime * vot);
        double[] C = new double[J * T], D = new double[J * T], P = new double[J * T], U5 = new double[J * T], U90 = new double[J * T], U = new double[J * T], K = new double[J * T];
        for (int t = 0; t < T; t++) {
            int o = t * m;
            for (int e = 0; e < m; e++) r.c[e] = Math.max(cost[o + e] + free[e] * (opinion[group[e]] - 1) + bias[e] + (toll[o + e] + (pays == 0 ? 0 : pays * fee[o + e])) * perDollar, 1e-6);
            r.dijkstra(homeNode[h]);
            for (int k = 0; k < r.settled; k++) {
                int v = r.order[k], u = r.prev[v];
                if (u < 0) { r.aTime[v] = r.aToll[v] = r.a5[v] = r.a90[v] = 0; continue; }
                int e = r.prevEdge[v];
                r.aTime[v] = r.aTime[u] + cost[o + e]; r.aToll[v] = r.aToll[u] + toll[o + e] + (pays == 0 ? 0 : pays * fee[o + e]);
                r.a5[v] = r.a5[u] + on5[e]; r.a90[v] = r.a90[u] + on90[e];
            }
            for (int j = 0; j < J; j++) {
                int w = workOf(a0 + j), q = j * T + t;
                for (int k = workPtr[w]; k < workPtr[w + 1]; k++) {
                    int v = workNode[k]; double s = workShare[k];
                    C[q] += s * r.dist[v]; D[q] += s * r.aTime[v]; P[q] += s * r.aToll[v]; K[q] += s * (r.a5[v] + r.a90[v]);
                    if (r.a5[v] > .5) U5[q] += s; if (r.a90[v] > .5) U90[q] += s; if (r.a5[v] + r.a90[v] > .5) U[q] += s;
                }
            }
            r.orders[t] = Arrays.copyOf(r.order, r.settled); r.prevs[t] = new int[r.settled]; r.edges[t] = new int[r.settled];
            for (int k = 0; k < r.settled; k++) { r.prevs[t][k] = r.prev[r.order[k]]; r.edges[t][k] = r.prevEdge[r.order[k]]; }
        }
        double[] who = new double[A], P0 = new double[A * (T + 2)], slot = new double[T + 2];
        int jo = i * A * (T + 2);
        for (int a = 0; a < A; a++) {
            for (int t = 0; t < T + 2; t++) { double x = joint[jo + a * (T + 2) + t]; who[a] += x; slot[t] += x; }
            for (int t = 0; t < T + 2; t++) P0[a * (T + 2) + t] = joint[jo + a * (T + 2) + t] / Math.max(who[a], 1e-12);
        }
        double allSlots = 0; for (double x : slot) allSlots += x;
        double[] demand = new double[J * T];
        double[] V = new double[T + 2];
        for (int j = 0; j < J; j++) {
            int p = a0 + j;
            double N = people[p] * hs, c0 = car[p], t0 = transit[p], x0 = other[p];
            if (!mode.equals("elastic")) {
                for (int t = 0; t < T; t++) demand[j * T + t] = N * c0 * slot[t + 1];
                r.sums[3] += N * c0 * (slot[0] + slot[T + 1]);
                continue;
            }
            int bo = (int) baseAt[h] + j * T * 2;
            double today = 0, hrs = 0;
            for (int t = 0; t < T; t++) { today += base[bo + t * 2 + 1] * slotHours[t]; hrs += slotHours[t]; }
            today = Math.max(today / hrs, 5);
            for (int a = 0; a < A; a++) {
                if (who[a] <= 0) continue;
                double sum = 0, plain = 0;  // plain: without the drive being less of a burden
                for (int t = 0; t < T + 2; t++) {
                    int u = Math.max(Math.min(t, T) - 1, 0);
                    double v = 0, comfort = bTime * vot0 * (1 - ease) * (C[j * T + u] - perDollar * P[j * T + u]);
                    if (t > 0) {
                        // after 10 a.m. changes as 9 to 10 does: tolls carry on into the late morning
                        double dC = C[j * T + u] - (1 - ease) * perDollar * P[j * T + u] - base[bo + u * 2], dD = D[j * T + u] - base[bo + u * 2 + 1], l = late[a * (T + 2) + t];
                        v = -bTime * vot0 * dC + ((1 - l) * bEarly - l * bLate) * dD;  // arriving later helps those who would be early
                    }
                    V[t] = P0[a * (T + 2) + t] * Math.exp(Math.max(-60, Math.min(60, v + comfort)));
                    plain += P0[a * (T + 2) + t] * Math.exp(Math.max(-60, Math.min(60, v)));
                    sum += V[t];
                }
                double loss = -Math.log(Math.max(sum, 1e-25));
                double easier = -Math.log(Math.max(plain, 1e-25)) - loss;  // the part of the change that is only the drive being less of a burden
                double fT = Math.pow(Math.max(1 + loss / (bTime * vot0) / today, .3), transitPower), fO = Math.exp(lam * (loss + easier) - comfortLam * easier);
                // drivers choose between car and transit, then whether to drive at all; transit riders don't react to giving up a drive
                double k = (c0 + t0) / Math.max(c0 + t0 * fT, 1e-12), c1 = c0 * k, c2 = c1 * (c1 + x0) / Math.max(c1 + x0 * fO, 1e-12);
                double mass = N * who[a], q0 = mass * c0, q1 = mass * c2;
                for (int t = 0; t < T + 2; t++) {
                    double q = q1 * V[t] / sum;
                    if (t > 0 && t <= T) demand[j * T + t - 1] += q; else r.sums[3] += q;
                }
                double gain = -(q0 + q1) / 2 * loss / bPrice;
                r.sums[0] += gain;
                r.sums[1] += mass * t0 * (fT * k - 1);
                r.sums[2] += mass * (c1 - c2);
                if (loss > 1e-3) r.sums[4] += q0;
                if (loss > 0) r.sums[5] += q0 * loss / bPrice;
                r.sums[6] += q0;
                r.tract[i * 4] += gain;
            }
        }
        if (out != null) {
            int bo = (int) baseAt[h];
            for (int q = 0; q < J * T; q++) { out[bo + q * 2] = (float) C[q]; out[bo + q * 2 + 1] = (float) D[q]; }
        }
        for (int t = 0; t < T; t++) {
            Arrays.fill(r.load, 0);
            for (int j = 0; j < J; j++) {
                int w = workOf(a0 + j), q = j * T + t; double d = demand[q];
                for (int k = workPtr[w]; k < workPtr[w + 1]; k++) r.load[workNode[k]] += d * perTrip * workShare[k];
                r.totals[t] += d; r.totals[T + t] += d * P[q]; r.totals[2 * T + t] += d * D[q]; r.totals[3 * T + t] += d * U5[q];
                r.totals[4 * T + t] += d * U90[q]; r.totals[5 * T + t] += d * U[q]; r.totals[6 * T + t] += d * K[q];
                r.tract[i * 4 + 1] += d * P[q]; r.tract[i * 4 + 2] += d; r.tract[i * 4 + 3] += d * U[q];
            }
            int[] ord = r.orders[t], prev = r.prevs[t], pe = r.edges[t];
            for (int k = ord.length - 1; k > 0; k--) {
                int v = ord[k]; double x = r.load[v];
                if (x == 0) continue;
                r.load[prev[k]] += x; r.y[t * m + pe[k]] += x;
            }
        }
    }
    static int[] pairWork;
    static int workOf(int p) { return pairWork[p]; }

    public static void main(String[] args) throws Exception {
        ByteBuffer b = load(args[0]);
        int[] s = ints(b, 9); n = s[0]; m = s[1]; T = s[2]; A = s[3]; homes = s[4]; pairs = s[5]; nGroups = s[6]; workN = s[7]; tracts = s[8]; ints(b, 1);
        double[] f = doubles(b, 7); sigma = f[0]; bPrice = f[1]; bTime = f[2]; bEarly = f[3]; bLate = f[4]; transitPower = f[5];
        ptr = ints(b, n + 1); to = ints(b, m); group = ints(b, m); homeNode = ints(b, homes); homeTract = ints(b, homes); homeFrom = ints(b, homes); homeTo = ints(b, homes);
        pairWork = ints(b, pairs); workPtr = ints(b, tracts + 1); workNode = ints(b, workN);
        free = doubles(b, m); homeShare = doubles(b, homes); homeQ = doubles(b, homes); workShare = doubles(b, workN);
        people = doubles(b, pairs); car = doubles(b, pairs); transit = doubles(b, pairs); other = doubles(b, pairs);
        joint = doubles(b, tracts * A * (T + 2)); late = doubles(b, A * (T + 2)); slotHours = doubles(b, T);
        baseAt = new long[homes + 1];
        for (int h = 0; h < homes; h++) baseAt[h + 1] = baseAt[h] + (long) (homeTo[h] - homeFrom[h]) * T * 2;
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String line, loaded = "";
        System.out.println("ready"); System.out.flush();
        while ((line = in.readLine()) != null) {
            String[] w = line.split("\\|");
            ByteBuffer q = load(w[1]);
            lam = doubles(q, 1)[0]; tollWeight = doubles(q, 1)[0]; cost = doubles(q, T * m); toll = doubles(q, T * m); on5 = doubles(q, m); on90 = doubles(q, m); bias = doubles(q, m);
            if (!w[3].equals("-") && !w[3].equals(loaded)) {
                base = new float[(int) baseAt[homes]]; load(w[3]).asFloatBuffer().get(base); loaded = w[3];
            }
            if (w.length > 4) {
                ByteBuffer g = load(w[4]);
                int K = (int) doubles(g, 1)[0]; comfortLam = doubles(g, 1)[0]; kinds = new double[K][];
                for (int k = 0; k < K; k++) kinds[k] = doubles(g, 4);
                fee = doubles(g, T * m);
            } else { kinds = new double[][]{{1, 1, 1, 0}}; comfortLam = 0; }
            float[] out = w[0].equals("costs") ? new float[(int) baseAt[homes]] : null;
            List<Room> rooms = Collections.synchronizedList(new ArrayList<>());
            ThreadLocal<Room> mine = ThreadLocal.withInitial(() -> { Room r = new Room(); rooms.add(r); return r; });
            IntStream.range(0, homes).parallel().forEach(h -> { for (double[] kind : kinds) home(h, w[0], out, mine.get(), kind); });
            double[] y = new double[T * m], tail = new double[TOTALS * T + SUMS + tracts * 4];
            for (Room r : rooms) {
                for (int k = 0; k < y.length; k++) y[k] += r.y[k];
                for (int k = 0; k < TOTALS * T; k++) tail[k] += r.totals[k];
                for (int k = 0; k < SUMS; k++) tail[TOTALS * T + k] += r.sums[k];
                for (int k = 0; k < r.tract.length; k++) tail[TOTALS * T + SUMS + k] += r.tract[k];
            }
            ByteBuffer o = ByteBuffer.allocate(8 * (y.length + tail.length)).order(ByteOrder.LITTLE_ENDIAN);
            o.asDoubleBuffer().put(y).put(tail);
            Files.write(Path.of(w[2]), o.array());
            if (out != null) {
                ByteBuffer g = ByteBuffer.allocate(4 * out.length).order(ByteOrder.LITTLE_ENDIAN);
                g.asFloatBuffer().put(out);
                Files.write(Path.of(w[2] + ".costs"), g.array());
            }
            System.out.println("done"); System.out.flush();
        }
    }
}
