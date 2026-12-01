// HeadlessRun.cs - ADDED 30 Nov 2026 for HSM-Cluster Step 2 (honeycomb measurement).
// Not part of the Feb 2026 original. Cluster.cs is left byte-identical; this partial class
// calls the original private GenerateNodes / BuildPositions / ClusterPass2 / OptimizePass3
// with a fixed seed and fixed canvas size, then saves points, assignments, heads, centroids.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;

namespace MagaCuster
{
    public partial class MazCluster
    {
        // Headless constructor: no InitializeComponent(), so pbxCanvas/txbx* are null and
        // SyncParamsFromUI() keeps the field values set here.
        public MazCluster(int seed, int canvasW, int canvasH, int totalNodes, int nodeSize)
        {
            _rnd = new Random(seed);
            _canvasWidth = canvasW;
            _canvasHeight = canvasH;
            _totalNodes = totalNodes;
            _nodeSize = nodeSize;
        }

        public static int RunHeadless(string[] args)
        {
            // args: N C seed canvasW canvasH nodeSize outDir [buildDM 0/1]
            var ci = CultureInfo.InvariantCulture;
            int N = int.Parse(args[0]); int C = int.Parse(args[1]); int seed = int.Parse(args[2]);
            int W = int.Parse(args[3]); int H = int.Parse(args[4]); int ns = int.Parse(args[5]);
            string outDir = args[6]; bool buildDm = args.Length > 7 && args[7] == "1";
            Directory.CreateDirectory(outDir);
            string tag = string.Format("N{0}_C{1:D4}_seed{2}", N, C, seed);
            string metaPath = Path.Combine(outDir, tag + "_meta.txt");
            if (File.Exists(metaPath)) { Console.WriteLine("EXISTS, refusing to overwrite: " + metaPath); return 2; }

            var f = new MazCluster(seed, W, H, N, ns);
            var swAll = Stopwatch.StartNew();
            var sw = Stopwatch.StartNew();
            f.GenerateNodes();
            double tGen = sw.Elapsed.TotalSeconds;
            double tDm = -1;
            if (buildDm) { sw.Restart(); f._sparseDmat = SparseDistanceMatrix.Build(f._nodes, Math.Min(1000, C)); tDm = sw.Elapsed.TotalSeconds; }

            int n = f._nodes.Count;
            int grpmx = Math.Max(2, Math.Min(Math.Min(1000, C), n));   // same clamp as GetNumClusters/ClusterOptimize
            double[] posX = new double[n]; double[] posY = new double[n];
            f.BuildPositions(n, posX, posY);
            int[] grpno = new int[n]; int?[] heads = new int?[grpmx]; int[] grpsz = new int[grpmx];

            sw.Restart();
            f.ClusterPass2(n, grpmx, posX, posY, grpno, heads, grpsz);
            double tP2 = sw.Elapsed.TotalSeconds;
            int[] p2 = (int[])grpno.Clone();
            int[] p2Heads = new int[grpmx]; for (int g = 0; g < grpmx; g++) p2Heads[g] = heads[g] ?? -1;
            sw.Restart();
            f.OptimizePass3(n, grpmx, posX, posY, grpno, heads);
            double tP3 = sw.Elapsed.TotalSeconds;
            double tCluster = tP2 + tP3;

            // ---- diagnostics (not part of the original algorithm) ----
            long[] s2 = new long[grpmx]; long[] s3 = new long[grpmx];
            double[] cx = new double[grpmx], cy = new double[grpmx];
            int unassigned = 0;
            for (int i = 0; i < n; i++)
            {
                if (p2[i] >= 0) s2[p2[i]]++;
                int g = grpno[i]; if (g < 0) { unassigned++; continue; }
                s3[g]++; cx[g] += posX[i]; cy[g] += posY[i];
            }
            for (int g = 0; g < grpmx; g++) if (s3[g] > 0) { cx[g] /= s3[g]; cy[g] /= s3[g]; }
            double sseCentroid = 0, sseHead = 0, sumDistHead = 0; long notNearest = 0;
            object lk = new object();
            int[] hd = new int[grpmx]; for (int g = 0; g < grpmx; g++) hd[g] = heads[g] ?? -1;
            System.Threading.Tasks.Parallel.For(0, 20, () => new double[4], (chunk, st, acc) =>
            {
                int a = (int)((long)n * chunk / 20), b = (int)((long)n * (chunk + 1) / 20);
                for (int i = a; i < b; i++)
                {
                    int g = grpno[i]; if (g < 0) continue;
                    double dx = posX[i] - cx[g], dy = posY[i] - cy[g]; acc[0] += dx * dx + dy * dy;
                    if (hd[g] >= 0) { double hx = posX[i] - posX[hd[g]], hy = posY[i] - posY[hd[g]]; double d2 = hx * hx + hy * hy; acc[1] += d2; acc[2] += Math.Sqrt(d2);
                        for (int k = 0; k < grpmx; k++) { if (hd[k] < 0) continue; double ex = posX[i] - posX[hd[k]], ey = posY[i] - posY[hd[k]]; if (ex * ex + ey * ey < d2 - 1e-9) { acc[3] += 1; break; } } }
                }
                return acc;
            }, acc => { lock (lk) { sseCentroid += acc[0]; sseHead += acc[1]; sumDistHead += acc[2]; notNearest += (long)acc[3]; } });
            double tAll = swAll.Elapsed.TotalSeconds;

            // ---- save ----
            string ptsPath = Path.Combine(outDir, string.Format("points_N{0}_seed{1}_W{2}_H{3}_ns{4}.bin", N, seed, W, H, ns));
            if (!File.Exists(ptsPath))
                using (var bw = new BinaryWriter(File.Create(ptsPath)))
                    for (int i = 0; i < n; i++) { bw.Write(posX[i]); bw.Write(posY[i]); }
            string asgPath = Path.Combine(outDir, tag + "_assign.bin");
            using (var bw = new BinaryWriter(File.Create(asgPath)))
                for (int i = 0; i < n; i++) { bw.Write(p2[i]); bw.Write(grpno[i]); }
            var sb = new StringBuilder("cluster,head_id,head_x,head_y,centroid_x,centroid_y,size_pass3,size_pass2,pass2_target,pass2_head_id\n");
            for (int g = 0; g < grpmx; g++)
                sb.AppendFormat(ci, "{0},{1},{2:R},{3:R},{4:R},{5:R},{6},{7},{8},{9}\n", g, hd[g],
                    hd[g] >= 0 ? posX[hd[g]] : double.NaN, hd[g] >= 0 ? posY[hd[g]] : double.NaN, cx[g], cy[g], s3[g], s2[g], grpsz[g], p2Heads[g]);
            File.WriteAllText(Path.Combine(outDir, tag + "_clusters.csv"), sb.ToString());
            var m = new StringBuilder();
            m.AppendFormat(ci, "N={0}\nC={1}\nseed={2}\ncanvas_w={3}\ncanvas_h={4}\nnode_size={5}\ngrid={6}x{7}\npadding={8}\n", n, grpmx, seed, W, H, ns, GridRows, GridCols, CanvasPadding);
            m.AppendFormat(ci, "sparse_dm_built={0}\nt_dm_s={1:F3}\nt_generate_s={2:F3}\nt_pass2_s={3:F3}\nt_pass3_s={4:F3}\nt_clustering_s={5:F3}\nt_total_incl_diag_s={6:F3}\n", buildDm, tDm, tGen, tP2, tP3, tCluster, tAll);
            m.AppendFormat(ci, "unassigned={0}\nsse_to_centroid={1:R}\nsse_to_head={2:R}\nsum_dist_to_head={3:R}\npoints_not_assigned_to_nearest_final_head={4}\n", unassigned, sseCentroid, sseHead, sumDistHead, notNearest);
            m.AppendFormat("threads={0}\nexe={1}\npoints_file={2}\nassign_file={3} (int32 pass2,int32 pass3 per point, point order = node id)\n", Environment.ProcessorCount, typeof(MazCluster).Assembly.Location, Path.GetFileName(ptsPath), Path.GetFileName(asgPath));
            File.WriteAllText(metaPath, m.ToString());
            Console.WriteLine(m.ToString());
            return 0;
        }
    }
}
