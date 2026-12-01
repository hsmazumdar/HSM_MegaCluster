using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace MagaCuster
{
    static class Program
    {
        /// <summary>
        /// Step3 copy (30 Nov 2026): "--points ..." runs HeadlessPoints.cs; 7+ other args run HeadlessRun.cs (A2); else GUI.
        /// </summary>
        [STAThread]
        static int Main(string[] args)
        {
            if (args != null && args.Length >= 6 && args[0] == "--points")
                return MazCluster.RunFromPoints(args);
            if (args != null && args.Length >= 7)
                return MazCluster.RunHeadless(args);
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MazCluster());
            return 0;
        }
    }
}
