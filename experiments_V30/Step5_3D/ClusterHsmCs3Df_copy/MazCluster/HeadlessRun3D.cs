// HeadlessRun3D.cs - ADDED 30 Nov 2026 for HSM-Cluster Step 5 (A5, 3D). Not part of the Feb 2026 original.
// Cluster.cs of ClusterHsmCs3Df is byte-identical to the 16 Feb 2026 source. This partial class calls the ORIGINAL
// private GenerateNodes / BuildPositions / ClusterPass2 / OptimizePass3 (3D) with a fixed seed and fixed canvas.
// Modes:  gen    <N> <C> <seed> <canvasW> <canvasH> <nodeSize> <outDir> <tag>   (original 3D generator, saves points)
//         points <pointsFile xyz float64> <C> <seed> <outDir> <tag>              (seed feeds only rnd.Next(N) in Pass 2)
// NOTE: the GUI caps clusters at 100 (GetNumClusters: Math.Min(100,n)); this headless path uses C as given.
using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Text;

namespace MagaCuster
{
    public partial class MazCluster
    {
        public MazCluster(int seed, int canvasW, int canvasH, int totalNodes, int nodeSize)
        {
            _rnd = new Random(seed); _canvasWidth = canvasW; _canvasHeight = canvasH; _totalNodes = totalNodes; _nodeSize = nodeSize;
        }

        public static int RunHeadless3D(string[] a)
        {
            var ci = CultureInfo.InvariantCulture;
            bool gen = a[0] == "gen";
            int C; int seed; string outDir, tag; MazCluster f; double tGen = 0;
            if (gen)
            {
                int N = int.Parse(a[1]); C = int.Parse(a[2]); seed = int.Parse(a[3]);
                int W = int.Parse(a[4]), H = int.Parse(a[5]), ns = int.Parse(a[6]); outDir = a[7]; tag = a[8];
                f = new MazCluster(seed, W, H, N, ns);
                var s0 = Stopwatch.StartNew(); f.GenerateNodes(); tGen = s0.Elapsed.TotalSeconds;
            }
            else
            {
                string pf = a[1]; C = int.Parse(a[2]); seed = int.Parse(a[3]); outDir = a[4]; tag = a[5];
                byte[] raw = File.ReadAllBytes(pf); int n0 = raw.Length / 24;
                f = new MazCluster(seed, 1000, 1000, n0, 5);
                for (int i = 0; i < n0; i++)
                    f._nodes.Add(new Node(i, BitConverter.ToDouble(raw, 24 * i), BitConverter.ToDouble(raw, 24 * i + 8), BitConverter.ToDouble(raw, 24 * i + 16), 0, 0));
            }
            Directory.CreateDirectory(outDir);
            string metaPath = Path.Combine(outDir, tag + "_meta.txt");
            if (File.Exists(metaPath)) { Console.WriteLine("EXISTS, refusing: " + metaPath); return 2; }
            int n = f._nodes.Count;
            int grpmx = Math.Max(2, Math.Min(C, n));
            double[] px = new double[n], py = new double[n], pz = new double[n];
            f.BuildPositions(n, px, py, pz);
            int[] grpno = new int[n]; int?[] heads = new int?[grpmx]; int[] grpsz = new int[grpmx];
            var sw = Stopwatch.StartNew();
            f.ClusterPass2(n, grpmx, px, py, pz, grpno, heads, grpsz);
            double tP2 = sw.Elapsed.TotalSeconds; int[] p2 = (int[])grpno.Clone();
            sw.Restart();
            f.OptimizePass3(n, grpmx, px, py, pz, grpno, heads);
            double tP3 = sw.Elapsed.TotalSeconds;
            if (gen)
            {
                string pp = Path.Combine(outDir, tag + "_points_xyz.bin");
                using (var bw = new BinaryWriter(File.Create(pp))) for (int i = 0; i < n; i++) { bw.Write(px[i]); bw.Write(py[i]); bw.Write(pz[i]); }
            }
            using (var bw = new BinaryWriter(File.Create(Path.Combine(outDir, tag + "_assign.bin"))))
                for (int i = 0; i < n; i++) { bw.Write(p2[i]); bw.Write(grpno[i]); }
            var sb = new StringBuilder("cluster,head_id,head_x,head_y,head_z,pass2_target\n");
            for (int g = 0; g < grpmx; g++)
            {
                int h = heads[g] ?? -1;
                sb.AppendFormat(ci, "{0},{1},{2:R},{3:R},{4:R},{5}\n", g, h, h >= 0 ? px[h] : double.NaN, h >= 0 ? py[h] : double.NaN, h >= 0 ? pz[h] : double.NaN, grpsz[g]);
            }
            File.WriteAllText(Path.Combine(outDir, tag + "_heads.csv"), sb.ToString());
            string m = string.Format(ci, "mode={0}\nN={1}\nC={2}\nseed={3}\ncanvas_w={4}\ncanvas_h={5}\nnode_size={6}\nt_generate_s={7:F3}\nt_pass2_s={8:F3}\nt_pass3_s={9:F3}\nt_clustering_s={10:F3}\nthreads={11}\n",
                a[0], n, grpmx, seed, f._canvasWidth, f._canvasHeight, f._nodeSize, tGen, tP2, tP3, tP2 + tP3, Environment.ProcessorCount);
            File.WriteAllText(metaPath, m); Console.Write(m);
            return 0;
        }
    }
}
