// HeadlessPoints2Mar.cs - ADDED 30 Nov 2026 for HSM-Cluster Step 6 (A6). Not part of the 2 Mar 2026 original.
// The 2 Mar 2026 Cluster.cs (paper 2D code) is byte-identical. The original headless mode only makes its own uniform points;
// this adds:  --points <xy float64 file> <C> <seed> <outDir> <tag> [initMode=deterministic]
// It loads the points (cast to float32, as the original RunHeadless uses float32), seeds _rnd, sets C through the original
// SetNumClusters (GUI cap 1000), and calls the ORIGINAL private ClusterOptimize(initMode, "", posX, posY) = Pass 2 + Pass 3.
using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;

namespace MagaCuster
{
    public partial class MazCluster
    {
        public static int RunFromPoints2Mar(string[] a)
        {
            var ci = CultureInfo.InvariantCulture;
            string pf = a[1]; int C = int.Parse(a[2]); int seed = int.Parse(a[3]); string outDir = a[4]; string tag = a[5];
            string initMode = a.Length > 6 ? a[6] : "deterministic";
            Directory.CreateDirectory(outDir);
            string metaPath = Path.Combine(outDir, tag + "_meta.txt");
            if (File.Exists(metaPath)) { Console.WriteLine("EXISTS, refusing: " + metaPath); return 2; }
            byte[] raw = File.ReadAllBytes(pf); int n = raw.Length / 16;
            float[] px = new float[n], py = new float[n];
            for (int i = 0; i < n; i++) { px[i] = (float)BitConverter.ToDouble(raw, 16 * i); py[i] = (float)BitConverter.ToDouble(raw, 16 * i + 8); }
            using (var app = new MazCluster())
            {
                app._rnd = new Random(seed);
                app._totalNodes = n;
                app.SetNumClusters(C);
                var sw = Stopwatch.StartNew();
                app.ClusterOptimize(initMode, "", px, py);
                double t = sw.Elapsed.TotalSeconds;
                using (var bw = new BinaryWriter(File.Create(Path.Combine(outDir, tag + "_assign.bin"))))
                    for (int i = 0; i < n; i++) bw.Write(app._nodeGrpno[i]);
                var sb = new StringBuilder("cluster,head_id,head_x,head_y\n");
                for (int g = 0; g < app._clusterHeads.Count; g++)
                {
                    int h = app._clusterHeads[g];
                    sb.AppendFormat(ci, "{0},{1},{2:R},{3:R}\n", g, h, h >= 0 ? px[h] : float.NaN, h >= 0 ? py[h] : float.NaN);
                }
                File.WriteAllText(Path.Combine(outDir, tag + "_heads.csv"), sb.ToString());
                string m = string.Format(ci, "code=2 Mar 2026 Cluster.cs (unchanged) via HeadlessPoints2Mar.cs\npoints_file={0}\nN={1}\nC={2}\nseed={3}\ninit_mode={4}\nt_clustering_s={5:F3}\nthreads={6}\n",
                    pf, n, app._clusterHeads.Count, seed, initMode, t, Environment.ProcessorCount);
                File.WriteAllText(metaPath, m); Console.Write(m);
            }
            return 0;
        }
    }
}
