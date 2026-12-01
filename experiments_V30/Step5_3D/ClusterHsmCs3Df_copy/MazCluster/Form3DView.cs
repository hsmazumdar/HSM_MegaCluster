// =============================================================================
// Popup form for real 3D view: mouse rotate (orbit), zoom (wheel), pan (right-drag).
// Software-rendered orthographic projection; no OpenGL dependency.
// =============================================================================

using System;
using System.Collections.Generic;
using System.Drawing;
using System.Windows.Forms;

namespace MagaCuster
{
    public class Form3DView : Form
    {
        private MazCluster _mainForm;
        private Panel _panel;
        private int _lastMouseX, _lastMouseY;
        private bool _leftDown, _rightDown;
        private bool _autoRotate;
        private Timer _autoRotateTimer;

        // Camera: orbit angles (radians), distance from center, 2D pan
        private double _azimuth = 0.4;
        private double _elevation = 0.35;
        private double _distance = 1200;
        private float _panX, _panY;

        private static readonly Color[] CellColors = new Color[] {
            Color.FromArgb(255, 107, 107), Color.FromArgb(78, 205, 196), Color.FromArgb(69, 183, 209),
            Color.FromArgb(150, 206, 180), Color.FromArgb(255, 238, 173),
        };
        private static readonly Color[] ClusterColors = new Color[] {
            Color.FromArgb(230, 57, 70), Color.FromArgb(69, 123, 157), Color.FromArgb(42, 157, 143),
            Color.FromArgb(233, 196, 106), Color.FromArgb(244, 162, 97), Color.FromArgb(155, 93, 229),
            Color.FromArgb(0, 187, 249), Color.FromArgb(0, 245, 212), Color.FromArgb(254, 228, 64), Color.FromArgb(241, 91, 181),
        };
        private static readonly Color HeadColor = Color.FromArgb(29, 53, 87);
        private const int GridCols = 3;

        public Form3DView(MazCluster mainForm)
        {
            _mainForm = mainForm;
            Text = "3D View — Drag to rotate, Wheel to zoom, Right-drag to pan, Double-click to slow rotate / stop";
            Size = new Size(900, 700);
            StartPosition = FormStartPosition.CenterParent;
            FormBorderStyle = FormBorderStyle.Sizable;
            MinimizeBox = true;
            MaximizeBox = true;
            BackColor = Color.White;

            _panel = new Panel
            {
                Dock = DockStyle.Fill,
                BackColor = Color.White,
                TabStop = true,
            };
            Shown += (s, ev) => _panel.Focus();
            Activated += (s, ev) => _panel.Invalidate(); // refresh when switching back (e.g. after running Clusters)
            typeof(Panel).InvokeMember("DoubleBuffered",
                System.Reflection.BindingFlags.SetProperty | System.Reflection.BindingFlags.Instance | System.Reflection.BindingFlags.NonPublic,
                null, _panel, new object[] { true });
            _panel.Paint += Panel_Paint;
            _panel.Resize += (s, e) => _panel.Invalidate();
            _panel.MouseDown += Panel_MouseDown;
            _panel.MouseMove += Panel_MouseMove;
            _panel.MouseUp += Panel_MouseUp;
            _panel.MouseWheel += Panel_MouseWheel;
            _panel.MouseDoubleClick += Panel_MouseDoubleClick;

            _autoRotateTimer = new Timer { Interval = 50 };
            _autoRotateTimer.Tick += AutoRotateTimer_Tick;

            Controls.Add(_panel);
        }

        private void Panel_MouseDoubleClick(object sender, MouseEventArgs e)
        {
            _autoRotate = !_autoRotate;
            if (_autoRotate)
                _autoRotateTimer.Start();
            else
                _autoRotateTimer.Stop();
        }

        private void AutoRotateTimer_Tick(object sender, EventArgs e)
        {
            _azimuth += 0.008;
            _panel.Invalidate();
        }

        private void Panel_MouseDown(object sender, MouseEventArgs e)
        {
            _lastMouseX = e.X;
            _lastMouseY = e.Y;
            if (e.Button == MouseButtons.Left) _leftDown = true;
            if (e.Button == MouseButtons.Right) _rightDown = true;
        }

        private void Panel_MouseUp(object sender, MouseEventArgs e)
        {
            if (e.Button == MouseButtons.Left) _leftDown = false;
            if (e.Button == MouseButtons.Right) _rightDown = false;
        }

        private void Panel_MouseMove(object sender, MouseEventArgs e)
        {
            int dx = e.X - _lastMouseX;
            int dy = e.Y - _lastMouseY;
            _lastMouseX = e.X;
            _lastMouseY = e.Y;

            if (_leftDown)
            {
                _azimuth -= dx * 0.005;
                _elevation += dy * 0.005;
                const double maxEl = Math.PI / 2 - 0.05;
                if (_elevation > maxEl) _elevation = maxEl;
                if (_elevation < -maxEl) _elevation = -maxEl;
                _panel.Invalidate();
            }
            else if (_rightDown)
            {
                _panX += dx;
                _panY += dy;
                _panel.Invalidate();
            }
        }

        private void Panel_MouseWheel(object sender, MouseEventArgs e)
        {
            double scale = e.Delta > 0 ? 1.0 / 1.08 : 1.08;
            _distance *= scale;
            if (_distance < 200) _distance = 200;
            if (_distance > 20000) _distance = 20000;
            _panel.Invalidate();
        }

        private void Panel_Paint(object sender, PaintEventArgs e)
        {
            List<Node> nodes = _mainForm.GetNodesFor3D();
            int[] grpno = _mainForm.GetNodeGrpnoFor3D();
            List<int> heads = _mainForm.GetClusterHeadsFor3D();

            if (nodes == null || nodes.Count == 0)
            {
                using (var sf = new StringFormat())
                using (var br = new SolidBrush(Color.Gray))
                {
                    sf.Alignment = StringAlignment.Center;
                    sf.LineAlignment = StringAlignment.Center;
                    e.Graphics.DrawString("No nodes. Generate nodes and optionally run Clusters in the main window.", Font, br, _panel.ClientRectangle, sf);
                }
                return;
            }

            e.Graphics.Clear(Color.White);
            e.Graphics.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.AntiAlias;

            // Bounding box center
            double cx = 0, cy = 0, cz = 0;
            foreach (Node n in nodes)
            {
                cx += n.X; cy += n.Y; cz += n.Z;
            }
            int N = nodes.Count;
            cx /= N; cy /= N; cz /= N;

            // View direction (camera looks at center from spherical position)
            double cosEl = Math.Cos(_elevation);
            double sinEl = Math.Sin(_elevation);
            double cosAz = Math.Cos(_azimuth);
            double sinAz = Math.Sin(_azimuth);
            // Camera "forward" = -viewDir: (cosEl*cosAz, cosEl*sinAz, sinEl) from center
            double vx = cosEl * cosAz;
            double vy = cosEl * sinAz;
            double vz = sinEl;
            // Right vector (for screen X): right = up × view, with up = (0,0,1)
            double rx = -vy;
            double ry = vx;
            double rz = 0;
            double lenR = Math.Sqrt(rx * rx + ry * ry);
            if (lenR > 1e-6) { rx /= lenR; ry /= lenR; }
            // Up vector (for screen Y): up = view × right
            double ux = vy * rz - vz * ry;
            double uy = vz * rx - vx * rz;
            double uz = vx * ry - vy * rx;
            double lenU = Math.Sqrt(ux * ux + uy * uy + uz * uz);
            if (lenU > 1e-6) { ux /= lenU; uy /= lenU; uz /= lenU; }

            // Orthographic scale: fit scene in panel (use distance to scale)
            int w = _panel.ClientSize.Width;
            int h = _panel.ClientSize.Height;
            if (w < 10 || h < 10) return;
            double scale = Math.Min(w, h) / _distance;

            Func<double, double, double, PointF> project = (double x, double y, double z) =>
            {
                double px = x - cx;
                double py = y - cy;
                double pz = z - cz;
                double sx = (px * rx + py * ry + pz * rz) * scale;
                double sy = (px * ux + py * uy + pz * uz) * scale;
                return new PointF((float)(w / 2.0 + sx + _panX), (float)(h / 2.0 - sy + _panY));
            };

            var nodeById = new Dictionary<int, Node>(nodes.Count);
            foreach (Node n in nodes)
                nodeById[n.Id] = n;

            // Draw links: each cluster member -> its cluster head (same as main form)
            if (grpno != null && heads != null && grpno.Length > 0)
            {
                using (Pen linkPen = new Pen(Color.Gray, 2f))
                {
                    foreach (Node node in nodes)
                    {
                        if (node.Id < 0 || node.Id >= grpno.Length) continue;
                        int g = grpno[node.Id];
                        if (g < 0 || g >= heads.Count) continue;
                        int headId = heads[g];
                        if (headId < 0 || headId == node.Id) continue; // no head or node is the head
                        Node headNode;
                        if (!nodeById.TryGetValue(headId, out headNode)) continue;
                        PointF p1 = project(node.X, node.Y, node.Z);
                        PointF p2 = project(headNode.X, headNode.Y, headNode.Z);
                        e.Graphics.DrawLine(linkPen, p1, p2);
                    }
                }
            }

            // Draw nodes
            float nodeR = Math.Max(2f, (float)(scale * 8));
            foreach (Node node in nodes)
            {
                Color fillColor;
                if (grpno != null && node.Id < grpno.Length && heads != null)
                {
                    int g = grpno[node.Id];
                    if (g >= 0 && g < heads.Count && heads[g] == node.Id)
                        fillColor = HeadColor;
                    else if (g >= 0)
                        fillColor = ClusterColors[g % ClusterColors.Length];
                    else
                        fillColor = CellColors[(node.Row * GridCols + node.Col) % CellColors.Length];
                }
                else
                    fillColor = CellColors[(node.Row * GridCols + node.Col) % CellColors.Length];

                PointF pt = project(node.X, node.Y, node.Z);
                using (SolidBrush brush = new SolidBrush(fillColor))
                using (Pen pen = new Pen(Color.Black, 1f))
                {
                    e.Graphics.FillEllipse(brush, pt.X - nodeR, pt.Y - nodeR, nodeR * 2, nodeR * 2);
                    e.Graphics.DrawEllipse(pen, pt.X - nodeR, pt.Y - nodeR, nodeR * 2, nodeR * 2);
                }
            }
        }
    }
}
