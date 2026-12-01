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
            if (args.Length > 0)
            {
                // Headless / Command-line mode
                int nodes = 1000;
                int clusters = 10;
                string outputFile = "";

                for (int i = 0; i < args.Length; i++)
                {
                    if (args[i] == "--nodes" && i + 1 < args.Length)
                        int.TryParse(args[++i], out nodes);
                    else if (args[i] == "--clusters" && i + 1 < args.Length)
                        int.TryParse(args[++i], out clusters);
                    else if (args[i] == "--output" && i + 1 < args.Length)
                        outputFile = args[++i];
                }

                using (var app = new MazCluster())
                {
                    app.RunHeadless(nodes, clusters, outputFile);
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
