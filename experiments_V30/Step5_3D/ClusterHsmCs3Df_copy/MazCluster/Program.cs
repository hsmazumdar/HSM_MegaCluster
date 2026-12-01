using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace MagaCuster
{
    static class Program
    {
        /// <summary>Step5 copy (30 Nov 2026): "gen ..." or "points ..." runs HeadlessRun3D.cs; otherwise the original GUI.</summary>
        [STAThread]
        static int Main(string[] args)
        {
            if (args != null && args.Length >= 6 && (args[0] == "gen" || args[0] == "points"))
                return MazCluster.RunHeadless3D(args);
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MazCluster());
            return 0;
        }
    }
}
