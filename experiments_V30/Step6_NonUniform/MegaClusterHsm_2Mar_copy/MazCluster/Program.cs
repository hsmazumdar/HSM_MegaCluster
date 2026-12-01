using System;
using System.Collections.Generic;
using System.Windows.Forms;

namespace MagaCuster
{
    static class Program
    {
        /// <summary>
        /// The main entry point for the application.
        /// </summary>
        [STAThread]
        static void Main(string[] args)
        {
            // Step6 copy (30 Nov 2026): points-file mode
            if (args.Length >= 6 && args[0] == "--points") { Environment.ExitCode = MazCluster.RunFromPoints2Mar(args); return; }
            if (args.Length > 0)
            {
                // Headless / Command-line mode
                int nodes = 1000;
                int clusters = 10;
                string outputFile = "";
                string logFile = "";
                string initMode = "random";
                string energyLog = "";

                for (int i = 0; i < args.Length; i++)
                {
                    if (args[i] == "--nodes" && i + 1 < args.Length)
                        int.TryParse(args[++i], out nodes);
                    else if (args[i] == "--clusters" && i + 1 < args.Length)
                        int.TryParse(args[++i], out clusters);
                    else if (args[i] == "--output" && i + 1 < args.Length)
                        outputFile = args[++i];
                    else if (args[i] == "--logfile" && i + 1 < args.Length)
                        logFile = args[++i];
                    else if (args[i] == "--init_mode" && i + 1 < args.Length)
                        initMode = args[++i];
                    else if (args[i] == "--energy_log" && i + 1 < args.Length)
                        energyLog = args[++i];
                }

                using (var app = new MazCluster())
                {
                    app.RunHeadless(nodes, clusters, outputFile, logFile, initMode, energyLog);
                }
            }
            else
            {
                // GUI mode
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                Application.Run(new MazCluster());
            }
        }
    }
}
