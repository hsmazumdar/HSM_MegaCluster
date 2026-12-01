// HeadlessPoints.cs - ADDED 30 Nov 2026 for HSM-Cluster Step 3 (baselines on the same points).
// Not part of the Feb 2026 original. Cluster.cs is byte-identical to the 17 Feb 2026 source.
// Loads points (float64 x,y little-endian, one pair per point) instead of calling GenerateNodes(),
// then runs the ORIGINAL BuildPositions -> ClusterPass2 -> OptimizePass3 exactly as ClusterOptimize does.
// The seed only feeds _rnd, which the original code uses once: rnd.Next(N) for the random reference
// point in GetFirstClusterHeadFromExtremes (Pass 2 first head).
using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;

namespace MagaCuster
{
    public partial class MazCluster
    {
        public static int RunFromPoints(string[] args)
        {
            // args: --points <pointsFile> <C> <seed> <outDir> <tag>
            var ci = CultureInfo.InvariantCulture;
            string ptsFile = args[1]; int C = int.Parse(args[2]); int seed = int.Parse(args[3]);
            string outDir = args[4]; string tag = args[5];
            Directory.CreateDirectory(outDir);
            string metaPath = Path.Combine(outDir, tag + "_meta.txt");
            if (File.Exists(metaPath)) { Console.WriteLine("EXISTS, refusing to overwrite: " + metaPath); return 2; }
            byte[] raw = File.ReadAllBytes(ptsFile);
            int n = raw.Length / 16;
            var f = new MazCluster(seed, 1777, 1011, n, 3);
            f._nodes.Clear();
            for (int i = 0; i < n; i++)
                f._nodes.Add(new Node(i, BitConverter.ToDouble(raw, 16 * i), BitConverter.ToDouble(raw, 16 * i + 8), 0, 0));
            int grpmx = Math.Max(2, Math.Min(Math.Min(1000, C), n));
            double[] posX = new double[n]; double[] posY = new double[n];
            f.BuildPositions(n, posX, posY);
            int[] grpno = new int[n]; int?[] heads = new int?[grpmx]; int[] grpsz = new int[grpmx];
            var sw = Stopwatch.StartNew();
            f.ClusterPass2(n, grpmx, posX, posY, grpno, heads, grpsz);
            double tP2 = sw.Elapsed.TotalSeconds;
            int[] p2 = (int[])grpno.Clone();
            sw.Restart();
            f.OptimizePass3(n, grpmx, posX, posY, grpno, heads);
            double tP3 = sw.Elapsed.TotalSeconds;
            using (var bw = new BinaryWriter(File.Create(Path.Combine(outDir, tag + "_assign.bin"))))
                for (int i = 0; i < n; i++) { bw.Write(p2[i]); bw.Write(grpno[i]); }
            var sb = new StringBuilder("cluster,head_id,head_x,head_y,pass2_target\n");
            for (int g = 0; g < grpmx; g++)
            {
                int h = heads[g] ?? -1;
                sb.AppendFormat(ci, "{0},{1},{2:R},{3:R},{4}\n", g, h, h >= 0 ? posX[h] : double.NaN, h >= 0 ? posY[h] : double.NaN, grpsz[g]);
            }
            File.WriteAllText(Path.Combine(outDir, tag + "_heads.csv"), sb.ToString());
            string m = string.Format(ci, "points_file={0}\nN={1}\nC={2}\nseed={3}\nt_pass2_s={4:F3}\nt_pass3_s={5:F3}\nt_clustering_s={6:F3}\nthreads={7}\n",
                ptsFile, n, grpmx, seed, tP2, tP3, tP2 + tP3, Environment.ProcessorCount);
            File.WriteAllText(metaPath, m);
            Console.Write(m);
            return 0;
        }
    }
}
