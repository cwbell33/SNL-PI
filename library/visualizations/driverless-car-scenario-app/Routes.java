/* Finds the routes used by export.py's sampled commutes: started by export.py with `java Routes.java`, never by hand.

For every home point, every departure slot and every set of road conditions it is given, finds the fastest route to each sampled
workplace, with that home's own opinion of each road (the same random draws as ../../analysis/i5-i90-toll-diversion/Assign.java).
Keeps each different route once. Arguments: static file, sample file, output file, then one condition file per set of conditions.
*/
import java.io.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.IntStream;

public class Routes {
    static ByteBuffer load(String p) throws IOException { return ByteBuffer.wrap(Files.readAllBytes(Path.of(p))).order(ByteOrder.LITTLE_ENDIAN); }
    static int[] ints(ByteBuffer b, int n) { int[] a = new int[n]; b.asIntBuffer().get(a); b.position(b.position() + 4 * n); return a; }
    static double[] doubles(ByteBuffer b, int n) { double[] a = new double[n]; b.asDoubleBuffer().get(a); b.position(b.position() + 8 * n); return a; }

    public static void main(String[] args) throws Exception {
        ByteBuffer b = load(args[0]);
        int[] s = ints(b, 10);
        final int n = s[0], m = s[1], T = s[2], homes = s[4], nGroups = s[6];
        double sigma = doubles(b, 7)[0];
        final int[] ptr = ints(b, n + 1), to = ints(b, m), group = ints(b, m), homeNode = ints(b, homes);
        b = load(args[1]);  // for each home, its sampled workplaces' nodes; then minutes at no traffic on every edge and the value of time by home
        final int S = ints(b, 1)[0];
        final int[] from = ints(b, homes + 1), node = ints(b, S);
        final double[] free = doubles(b, m), today = doubles(b, m), bias = doubles(b, m), perDollar = doubles(b, homes);
        int C = args.length - 3;
        final double[][] cost = new double[C][], toll = new double[C][];
        final double[] ease = new double[C];
        for (int c = 0; c < C; c++) { ByteBuffer q = load(args[3 + c]); ease[c] = doubles(q, 1)[0]; cost[c] = doubles(q, T * m); toll[c] = doubles(q, T * m); }
        final byte[][] out = new byte[S][];
        IntStream.range(0, homes).parallel().forEach(h -> {
            int K = from[h + 1] - from[h];
            if (K == 0) return;
            SplittableRandom rng = new SplittableRandom(1000003L * h + 17);
            double[] opinion = new double[nGroups];
            for (int g = 0; g < nGroups; g++) opinion[g] = Math.exp(sigma * rng.nextGaussian() - sigma * sigma / 2);
            opinion[0] = 1;
            List<LinkedHashMap<String, int[]>> found = new ArrayList<>();
            for (int k = 0; k < K; k++) found.add(new LinkedHashMap<>());
            double[] dist = new double[n]; int[] prev = new int[n], edge = new int[n];
            for (int c = 0; c < C; c++) for (int t = 0; t < T; t++) {
                Arrays.fill(dist, Double.POSITIVE_INFINITY);
                PriorityQueue<double[]> heap = new PriorityQueue<>((x, y) -> Double.compare(x[0], y[0]));
                dist[homeNode[h]] = 0; prev[homeNode[h]] = -1; heap.add(new double[]{0, homeNode[h]});
                int left = K;
                Set<Integer> want = new HashSet<>();
                for (int k = 0; k < K; k++) want.add(node[from[h] + k]);
                int o = t * m;
                while (!heap.isEmpty() && !want.isEmpty()) {
                    double[] top = heap.poll(); int v = (int) top[1];
                    if (top[0] > dist[v]) continue;
                    want.remove(v);
                    for (int e = ptr[v]; e < ptr[v + 1]; e++) {
                        double x = top[0] + Math.max(cost[c][o + e] + free[e] * (opinion[group[e]] - 1) + bias[e] + toll[c][o + e] * perDollar[h] / ease[c], 1e-6);
                        if (x < dist[to[e]]) { dist[to[e]] = x; prev[to[e]] = v; edge[to[e]] = e; heap.add(new double[]{x, to[e]}); }
                    }
                }
                for (int k = 0; k < K; k++) {
                    int v = node[from[h] + k];
                    if (Double.isInfinite(dist[v])) continue;
                    int len = 0;
                    for (int u = v; prev[u] >= 0; u = prev[u]) len++;
                    int[] path = new int[len];
                    for (int u = v; prev[u] >= 0; u = prev[u]) path[--len] = edge[u];
                    int[] had = found.get(k).get(Arrays.toString(path));
                    if (had != null) had[had.length - 1]++;
                    else { int[] p = Arrays.copyOf(path, path.length + 1); p[path.length] = 1; found.get(k).put(Arrays.toString(path), p); }
                }
            }
            for (int k = 0; k < K; k++) {
                int size = 4;
                for (int[] p : found.get(k).values()) size += 16 + 4 * (p.length - 1);
                ByteBuffer o = ByteBuffer.allocate(size).order(ByteOrder.LITTLE_ENDIAN);
                o.putInt(found.get(k).size());
                for (int[] p : found.get(k).values()) {  // times used, dislike of the route in minutes, length, edges
                    double odd = 0;
                    for (int i = 0; i < p.length - 1; i++) { int e = p[i]; odd += Math.max(today[e] + free[e] * (opinion[group[e]] - 1) + bias[e], 1e-6) - today[e]; }
                    o.putInt(p[p.length - 1]); o.putDouble(odd); o.putInt(p.length - 1);
                    for (int i = 0; i < p.length - 1; i++) o.putInt(p[i]);
                }
                out[from[h] + k] = o.array();
            }
        });
        try (OutputStream f = new BufferedOutputStream(new FileOutputStream(args[2]))) { for (byte[] x : out) f.write(x); }
        System.out.println("done");
    }
}
