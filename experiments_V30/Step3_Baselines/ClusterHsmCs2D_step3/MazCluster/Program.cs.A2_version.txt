using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace MagaCuster
{
    static class Program
    {
        /// <summary>
        /// The main entry point for the application.
        /// Step2 copy (30 Nov 2026): if command-line args are given, run headless (HeadlessRun.cs).
        /// </summary>
        [STAThread]
        static int Main(string[] args)
        {
            if (args != null && args.Length >= 7)
                return MazCluster.RunHeadless(args);
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MazCluster());
            return 0;
        }
    }
}
