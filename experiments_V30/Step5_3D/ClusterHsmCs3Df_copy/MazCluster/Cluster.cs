// =============================================================================
// Objective:    Windows Forms app for large-scale 2D point clustering in O(N)
//             time. Uses an O(N,K) sparse distance structure (X/Y sort + top-K
//             neighbors per node), O(N) position arrays, and on-demand distance
//             computation—no full N×N matrix. Pass-2 seeds cluster heads and
//             assigns nodes; Pass-3 refines by reassigning to nearest head and
//             recomputing heads. Parallelized with ThreadPool for scalability.
//
// Author:     Himanshu S. Mazumdar
// Date:       2026-02-16
// Version:    1.0
// =============================================================================

using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Data;
using System.Diagnostics;
using System.Drawing;
using System.Text;
using System.Threading;
using System.Windows.Forms;

namespace MagaCuster
{
    public enum ViewPlane { XY, XZ, YZ }

    public partial class MazCluster : Form
    {
        // ---- Grid/Canvas (mirror Python grid_node_visualizer) ----
        private const int GridRows = 3;
        private const int GridCols = 3;
        private const int CanvasPadding = 6;

        private int _canvasWidth = 800;
        private int _canvasHeight = 600;
        private int _nodeSize = 5;
        private int _totalNodes = 100;

        /// <summary>Nodes list; populated by GenerateNodes().</summary>
        private List<Node> _nodes = new List<Node>();

        /// <summary>O(N,K) sparse distance matrix; built on Nodes/Regenerate. K > N/clusters.</summary>
        private SparseDistanceMatrix _sparseDmat;

        /// <summary>Selected node id on mouse down; -1 if none. K neighbours shown in red.</summary>
        private int _selectedNodeId = -1;
        private List<int> _selectedNeighborIds = new List<int>();

        /// <summary>After Cluster: node id -> group index (0..grpmx-1). Null if not clustered.</summary>
        private int[] _nodeGrpno;
        /// <summary>After Cluster: cluster_heads[g] = node id of head for group g.</summary>
        private List<int> _clusterHeads;
        private string _clusterStatus = "";

        /// <summary>Last DM build time (seconds); -1 if not yet built. Used for timing label.</summary>
        private double _lastDmSeconds = -1;
        /// <summary>Last clustering time (seconds); -1 if not yet run. Used for timing label.</summary>
        private double _lastClusteringSeconds = -1;

        private Random _rnd = new Random();

        /// <summary>Which 2D plane to project onto for display: XY, XZ, or YZ.</summary>
        private ViewPlane _viewPlane = ViewPlane.XY;

        // TODO: OpenGL 3D view
        // Add mouse-interactive 3D view (e.g. OpenTK GLControl in a panel or tab):
        // - Add NuGet OpenTK, add GLControl to form (or second panel/tab "3D view").
        // - Render _nodes at (X,Y,Z), cluster links node->head, same colors as DrawNodes.
        // - Camera: orbit (drag), zoom (wheel), pan (middle/Shift+drag); optional pick ray for node selection.
        // - Toggle or tab: keep current 2D (XY/XZ/YZ) and add "3D" option that shows GL view.

        /// <summary>Data bounds for projection (match node generation). Used so each view fills the canvas.</summary>
        private void GetDataBounds(out double xMin, out double xMax, out double yMin, out double yMax, out double zMin, out double zMax)
        {
            double pad = CanvasPadding;
            double zRange = Math.Max(1, _canvasHeight - 2.0 * pad);
            xMin = pad;
            xMax = _canvasWidth - pad;
            yMin = pad;
            yMax = _canvasHeight - pad;
            zMin = pad;
            zMax = pad + zRange;
        }

        /// <summary>Get projected (sx, sy) in canvas coordinates so each view fills the canvas (fixes YZ narrow width).</summary>
        private void GetProjectedCoords(Node n, out double sx, out double sy)
        {
            double xMin, xMax, yMin, yMax, zMin, zMax;
            GetDataBounds(out xMin, out xMax, out yMin, out yMax, out zMin, out zMax);
            double pad = CanvasPadding;
            double drawW = Math.Max(1, _canvasWidth - 2 * pad);
            double drawH = Math.Max(1, _canvasHeight - 2 * pad);

            switch (_viewPlane)
            {
                case ViewPlane.XZ:
                    sx = (n.X - xMin) / (xMax - xMin) * drawW + pad;
                    sy = (n.Z - zMin) / (zMax - zMin) * drawH + pad;
                    break;
                case ViewPlane.YZ:
                    // Y and Z both span canvas height; scale first axis to full width so YZ view is not narrow
                    sx = (n.Y - yMin) / (yMax - yMin) * drawW + pad;
                    sy = (n.Z - zMin) / (zMax - zMin) * drawH + pad;
                    break;
                default: // XY
                    sx = (n.X - xMin) / (xMax - xMin) * drawW + pad;
                    sy = (n.Y - yMin) / (yMax - yMin) * drawH + pad;
                    break;
            }
        }

        //************************************************************
        public MazCluster()
        {
            InitializeComponent();
        }

        /// <summary>
        /// Populate _nodes: grid layout like Python generate_nodes().
        /// Uses current pbxCanvas size; distributes nodes evenly across cells, then shuffles.
        /// </summary>
        private void GenerateNodes()
        {
            SyncParamsFromUI();
            _nodes.Clear();
            _selectedNodeId = -1;
            _selectedNeighborIds.Clear();
            _nodeGrpno = null;
            _clusterHeads = null;
            _clusterStatus = "";

            int totalCells = GridRows * GridCols;
            double cellWidth = (_canvasWidth - 2.0 * CanvasPadding) / GridCols;
            double cellHeight = (_canvasHeight - 2.0 * CanvasPadding) / GridRows;

            int nodesPerCell = _totalNodes / totalCells;
            int extraNodes = _totalNodes % totalCells;

            int nodeCount = 0;
            for (int row = 0; row < GridRows; row++)
            {
                for (int col = 0; col < GridCols; col++)
                {
                    double cellX = CanvasPadding + col * cellWidth;
                    double cellY = CanvasPadding + row * cellHeight;

                    int cellNodes = nodesPerCell + (nodeCount < extraNodes ? 1 : 0);

                    double r = _nodeSize / 2.0;
                    double xLo = Math.Max(cellX, CanvasPadding + r);
                    double xHi = Math.Min(cellX + cellWidth, _canvasWidth - CanvasPadding - r);
                    double yLo = Math.Max(cellY, CanvasPadding + r);
                    double yHi = Math.Min(cellY + cellHeight, _canvasHeight - CanvasPadding - r);
                    double zRange = Math.Max(1, _canvasHeight - 2.0 * CanvasPadding);
                    double zLo = CanvasPadding;
                    double zHi = zLo + zRange;

                    for (int i = 0; i < cellNodes; i++)
                    {
                        double x;
                        double y;
                        if (xLo < xHi && yLo < yHi)
                        {
                            x = xLo + _rnd.NextDouble() * (xHi - xLo);
                            y = yLo + _rnd.NextDouble() * (yHi - yLo);
                        }
                        else
                        {
                            x = cellX + cellWidth / 2.0;
                            y = cellY + cellHeight / 2.0;
                        }
                        double z = zLo + _rnd.NextDouble() * (zHi - zLo);

                        _nodes.Add(new Node(_nodes.Count, x, y, z, row, col));
                    }
                    nodeCount += cellNodes;
                }
            }

            ShuffleNodes();
        }

        /// <summary>Fisher-Yates shuffle so node order is random (like Python random.shuffle).</summary>
        private void ShuffleNodes()
        {
            for (int i = _nodes.Count - 1; i > 0; i--)
            {
                int j = _rnd.Next(i + 1);
                Node tmp = _nodes[i];
                _nodes[i] = _nodes[j];
                _nodes[j] = tmp;
            }
        }

        //************************************************************
        private void btnExit_Click(object sender, EventArgs e)
        {
            this.Close();
        }
        private void MazCluster_Resize(object sender, EventArgs e)
        {
            if (!IsHandleCreated)
                return;
            BeginInvoke(new MethodInvoker(RefreshCanvasAfterResize));
        }

        //************************************************************
        private void MazCluster_Shown(object sender, EventArgs e)
        {
            GenerateNodes();
            try
            {
                Cursor = Cursors.WaitCursor;
                Stopwatch sw = Stopwatch.StartNew();
                BuildSparseDistanceMatrix();
                sw.Stop();
                _lastDmSeconds = sw.Elapsed.TotalSeconds;
            }
            finally
            {
                Cursor = Cursors.Default;
            }
            _lastClusteringSeconds = -1;
            SyncParamsFromUI();
            SyncNodeSizeComboToCurrent();
            UpdateTimingLabel();
            DrawNodes();
        }
        //************************************************************
        private void cmbbxNodeSize_DrawItem(object sender, DrawItemEventArgs e)
        {
            if (e.Index < 0)
                return;
            e.DrawBackground();
            using (var sf = new StringFormat())
            {
                sf.Alignment = StringAlignment.Center;
                sf.LineAlignment = StringAlignment.Center;
                using (var brush = new SolidBrush(e.ForeColor))
                    e.Graphics.DrawString(cmbbxNodeSize.Items[e.Index].ToString(), e.Font, brush, e.Bounds, sf);
            }
            e.DrawFocusRectangle();
        }

        private void cmbbxNodeSize_SelectedIndexChanged(object sender, EventArgs e)
        {
            if (cmbbxNodeSize.SelectedIndex < 0)
                return;
            string s = cmbbxNodeSize.Items[cmbbxNodeSize.SelectedIndex]?.ToString();
            if (string.IsNullOrEmpty(s))
                return;
            int n;
            if (!int.TryParse(s, out n) || n < 2)
                return;
            n = Math.Min(50, n);
            if (n == _nodeSize)
                return;
            _nodeSize = n;
            //if (txbxNodeSize != null)
            //    txbxNodeSize.Text = n.ToString();
            if (pbxCanvas != null)
                DrawNodes();
        }

        /// <summary>Set cmbbxNodeSize selection to current _nodeSize (closest match). Call after load so combo reflects state.</summary>
        private void SyncNodeSizeComboToCurrent()
        {
            if (cmbbxNodeSize == null || cmbbxNodeSize.Items.Count == 0)
                return;
            int bestIdx = 0;
            int bestDiff = int.MaxValue;
            for (int i = 0; i < cmbbxNodeSize.Items.Count; i++)
            {
                string s = cmbbxNodeSize.Items[i]?.ToString();
                int v;
                if (!int.TryParse(s, out v))
                    continue;
                int diff = Math.Abs(v - _nodeSize);
                if (diff < bestDiff) { bestDiff = diff; bestIdx = i; }
            }
            if (cmbbxNodeSize.SelectedIndex != bestIdx)
                cmbbxNodeSize.SelectedIndex = bestIdx;
        }

        //************************************************************
        /// <summary>Draw grid and all nodes on pbxCanvas (like Python draw_nodes).</summary>
        private void DrawNodes()
        {
            if (pbxCanvas == null || _canvasWidth <= 0 || _canvasHeight <= 0)
                return;

            Bitmap bmp = new Bitmap(_canvasWidth, _canvasHeight);
            using (Graphics g = Graphics.FromImage(bmp))
            {
                g.Clear(Color.White);
                DrawGrid(g, _canvasWidth, _canvasHeight);

                float r = _nodeSize / 2f;
                Color[] cellColors = new Color[] {
                    Color.FromArgb(255, 107, 107),   // #FF6B6B
                    Color.FromArgb(78, 205, 196),    // #4ECDC4
                    Color.FromArgb(69, 183, 209),    // #45B7D1
                    Color.FromArgb(150, 206, 180),   // #96CEB4
                    Color.FromArgb(255, 238, 173),   // #FFEEAD
                };
                Color[] clusterColors = new Color[] {
                    Color.FromArgb(230, 57, 70), Color.FromArgb(69, 123, 157), Color.FromArgb(42, 157, 143),
                    Color.FromArgb(233, 196, 106), Color.FromArgb(244, 162, 97), Color.FromArgb(155, 93, 229),
                    Color.FromArgb(0, 187, 249), Color.FromArgb(0, 245, 212), Color.FromArgb(254, 228, 64), Color.FromArgb(241, 91, 181),
                };
                Color headColor = Color.FromArgb(29, 53, 87);

                if (_nodeGrpno != null && _clusterHeads != null)
                {
                    var nodeById = new Dictionary<int, Node>(_nodes.Count);
                    foreach (Node n in _nodes)
                        nodeById[n.Id] = n;
                    using (Pen linkPen = new Pen(Color.Gray, 1f))
                    {
                        foreach (Node node in _nodes)
                        {
                            if (!IsNodeVisible(node))
                                continue;
                            int grp = node.Id < _nodeGrpno.Length ? _nodeGrpno[node.Id] : -1;
                            if (grp < 0 || grp >= _clusterHeads.Count)
                                continue;
                            int headId = _clusterHeads[grp];
                            if (headId < 0 || node.Id == headId)
                                continue;
                            Node headNode;
                            if (!nodeById.TryGetValue(headId, out headNode))
                                continue;
                            if (IsNodeVisible(headNode))
                            {
                                double nx, ny, hx, hy;
                                GetProjectedCoords(node, out nx, out ny);
                                GetProjectedCoords(headNode, out hx, out hy);
                                g.DrawLine(linkPen, (float)nx, (float)ny, (float)hx, (float)hy);
                            }
                        }
                    }
                }

                foreach (Node node in _nodes)
                {
                    if (!IsNodeVisible(node))
                        continue;
                    double sx, sy;
                    GetProjectedCoords(node, out sx, out sy);
                    Color fillColor;
                    if (_nodeGrpno != null && node.Id < _nodeGrpno.Length)
                    {
                        int grp = _nodeGrpno[node.Id];
                        if (grp >= 0 && _clusterHeads != null && grp < _clusterHeads.Count && _clusterHeads[grp] == node.Id)
                            fillColor = headColor;
                        else if (grp >= 0)
                            fillColor = clusterColors[grp % clusterColors.Length];
                        else
                            fillColor = cellColors[(node.Row * GridCols + node.Col) % cellColors.Length];
                    }
                    else
                        fillColor = cellColors[(node.Row * GridCols + node.Col) % cellColors.Length];
                    using (SolidBrush brush = new SolidBrush(fillColor))
                    using (Pen pen = new Pen(Color.Black, 1f))
                    {
                        float x = (float)(sx - r);
                        float y = (float)(sy - r);
                        g.FillEllipse(brush, x, y, _nodeSize, _nodeSize);
                        g.DrawEllipse(pen, x, y, _nodeSize, _nodeSize);
                    }
                    if (_nodeSize >= 20)
                    {
                        using (SolidBrush textBrush = new SolidBrush(Color.White))
                        using (StringFormat sf = new StringFormat())
                        {
                            sf.Alignment = StringAlignment.Center;
                            sf.LineAlignment = StringAlignment.Center;
                            int fontSize = Math.Max(8, _nodeSize / 3);
                            using (Font font = new Font("Arial", fontSize))
                                g.DrawString(node.Id.ToString(), font, textBrush, (float)sx, (float)sy, sf);
                        }
                    }
                }

                DrawSelection(g, r);
            }

            if (pbxCanvas.Image != null)
                pbxCanvas.Image.Dispose();
            pbxCanvas.Image = bmp;
        }

        private void DrawGrid(Graphics g, int w, int h)
        {
            using (Pen pen = new Pen(Color.LightGray, 1f))
            {
                for (int col = 0; col <= GridCols; col++)
                {
                    float x = CanvasPadding + col * (float)(w - 2 * CanvasPadding) / GridCols;
                    g.DrawLine(pen, x, CanvasPadding, x, h - CanvasPadding);
                }
                for (int row = 0; row <= GridRows; row++)
                {
                    float y = CanvasPadding + row * (float)(h - 2 * CanvasPadding) / GridRows;
                    g.DrawLine(pen, CanvasPadding, y, w - CanvasPadding, y);
                }
            }
            using (SolidBrush brush = new SolidBrush(Color.LightBlue))
            using (Font font = new Font("Arial", 8f))
            {
                for (int row = 0; row < GridRows; row++)
                {
                    for (int col = 0; col < GridCols; col++)
                    {
                        float x = CanvasPadding + col * (float)(w - 2 * CanvasPadding) / GridCols + 10f;
                        float y = CanvasPadding + row * (float)(h - 2 * CanvasPadding) / GridRows + 15f;
                        g.DrawString(string.Format("({0},{1})", row, col), font, brush, x, y);
                    }
                }
            }
        }

        private bool IsNodeVisible(Node node)
        {
            double sx, sy;
            GetProjectedCoords(node, out sx, out sy);
            float r = _nodeSize / 2f;
            return r <= sx && sx <= _canvasWidth - r && r <= sy && sy <= _canvasHeight - r;
        }

        /// <summary>Return index in _nodes of the node whose projected center is nearest to (canvasX, canvasY). -1 if none.</summary>
        private int FindNearestNodeIndex(int canvasX, int canvasY)
        {
            if (_nodes == null || _nodes.Count == 0)
                return -1;
            int best = -1;
            double bestD2 = double.MaxValue;
            for (int i = 0; i < _nodes.Count; i++)
            {
                Node n = _nodes[i];
                double sx, sy;
                GetProjectedCoords(n, out sx, out sy);
                double dx = sx - canvasX;
                double dy = sy - canvasY;
                double d2 = dx * dx + dy * dy;
                if (d2 < bestD2)
                {
                    bestD2 = d2;
                    best = i;
                }
            }
            return best;
        }

        /// <summary>K used for neighbour highlight (red circles). Match Python DM_K for display.</summary>
        private const int DisplayK = 100;

        /// <summary>Get K nearest neighbour node ids from sparse matrix (for algo). Row indexed by node Id.</summary>
        private List<int> GetKNeighborIds(int nodeId)
        {
            List<int> ids = new List<int>();
            if (_sparseDmat == null || nodeId < 0 || nodeId >= _sparseDmat.N)
                return ids;
            foreach (NeighborEntry e in _sparseDmat.GetRow(nodeId))
                ids.Add(e.NodeId);
            return ids;
        }

        /// <summary>Brute-force K nearest by Euclidean distance for display (circular neighbours like Python _get_k_nearest_ids).</summary>
        private List<int> GetKNeighborIdsForDisplay(int nodeId)
        {
            List<int> ids = new List<int>();
            if (_nodes == null || _nodes.Count < 2)
                return ids;
            Node sel = null;
            foreach (Node n in _nodes)
            {
                if (n.Id == nodeId) { sel = n; break; }
            }
            if (sel == null)
                return ids;
            int k = Math.Min(DisplayK, _nodes.Count - 1);
            if (k <= 0)
                return ids;

            List<KeyValuePair<double, int>> distId = new List<KeyValuePair<double, int>>();
            double sx = sel.X, sy = sel.Y;
            foreach (Node n in _nodes)
            {
                if (n.Id == nodeId)
                    continue;
                double dx = n.X - sx;
                double dy = n.Y - sy;
                double d2 = dx * dx + dy * dy;
                distId.Add(new KeyValuePair<double, int>(d2, n.Id));
            }
            distId.Sort(delegate(KeyValuePair<double, int> a, KeyValuePair<double, int> b) { return a.Key.CompareTo(b.Key); });
            for (int i = 0; i < k && i < distId.Count; i++)
                ids.Add(distId[i].Value);
            return ids;
        }

        /// <summary>Draw selection: blue ring + label on selected node, red rings on K neighbours (Python _draw_selection).</summary>
        private void DrawSelection(Graphics g, float r)
        {
            if (_selectedNodeId < 0)
                return;
            Node sel = null;
            int selIndex = -1;
            for (int i = 0; i < _nodes.Count; i++)
            {
                if (_nodes[i].Id == _selectedNodeId)
                {
                    sel = _nodes[i];
                    selIndex = i;
                    break;
                }
            }
            if (sel == null || !IsNodeVisible(sel))
                return;

            double sx, sy;
            GetProjectedCoords(sel, out sx, out sy);
            float x = (float)sx, y = (float)sy;
            using (Pen bluePen = new Pen(Color.DarkBlue, 3f))
            {
                g.DrawEllipse(bluePen, x - r - 3f, y - r - 3f, _nodeSize + 6f, _nodeSize + 6f);
            }
            int fontSz = Math.Max(10, (int)(_nodeSize * 0.6f));
            float labelY = y - r - fontSz;
            using (SolidBrush brush = new SolidBrush(Color.DarkBlue))
            using (Font font = new Font("Arial", fontSz, FontStyle.Bold))
            using (StringFormat sf = new StringFormat())
            {
                sf.Alignment = StringAlignment.Center;
                sf.LineAlignment = StringAlignment.Center;
                g.DrawString(string.Format("Node {0}", _selectedNodeId), font, brush, new PointF(x, labelY), sf);
            }

            foreach (int nid in _selectedNeighborIds)
            {
                Node n = null;
                for (int i = 0; i < _nodes.Count; i++)
                {
                    if (_nodes[i].Id == nid) { n = _nodes[i]; break; }
                }
                if (n == null || !IsNodeVisible(n))
                    continue;
                double npx, npy;
                GetProjectedCoords(n, out npx, out npy);
                float nx = (float)npx, ny = (float)npy;
                using (Pen redPen = new Pen(Color.Red, 2f))
                    g.DrawEllipse(redPen, nx - r - 2f, ny - r - 2f, _nodeSize + 4f, _nodeSize + 4f);
            }
        }

        //************************************************************
        /// <summary>Read canvas size from pbxCanvas and node params from text boxes.</summary>
        private void SyncParamsFromUI()
        {
            if (pbxCanvas != null && pbxCanvas.ClientSize.Width > 0 && pbxCanvas.ClientSize.Height > 0)
            {
                _canvasWidth = pbxCanvas.ClientSize.Width;
                _canvasHeight = pbxCanvas.ClientSize.Height;
            }
            int n;
            if (txbxNodes != null && int.TryParse(txbxNodes.Text, out n) && n > 0)
                _totalNodes = n; // temp expt: max limit removed
            //if (txbxNodeSize != null && int.TryParse(txbxNodeSize.Text, out n) && n >= 2)
            //    _nodeSize = Math.Min(50, n);
        }
        /// <summary>Parse cluster count from UI; default 10.</summary>
        private int GetNumClusters()
        {
            int n;
            if (txbxClusters != null && int.TryParse(txbxClusters.Text, out n) && n >= 1)
                return Math.Min(100, n);
            return 10;
        }

        /// <summary>Build O(N,K) sparse distance matrix with K > N/clusters. Call after GenerateNodes().</summary>
        private void BuildSparseDistanceMatrix()
        {
            _sparseDmat = null;
            if (_nodes == null || _nodes.Count < 2)
                return;
            int numClusters = GetNumClusters();
            _sparseDmat = SparseDistanceMatrix.Build(_nodes, numClusters);
        }

        /// <summary>Update timing label: DM line and Clustering line below it.</summary>
        private void UpdateTimingLabel()
        {
            if (lblTiming == null) return;
            string dmLine = _lastDmSeconds >= 0
                ? string.Format("DM: {0:0.00} s  K: {1}", _lastDmSeconds, _sparseDmat != null ? _sparseDmat.K : 0)
                : "DM: —  K: —";
            string clusterLine = _lastClusteringSeconds >= 0
                ? string.Format("Clustering: {0:0.00} s", _lastClusteringSeconds)
                : "Clustering: —";
            lblTiming.Text = dmLine + Environment.NewLine + clusterLine;
        }

        private void ViewPlane_CheckedChanged(object sender, EventArgs e)
        {
            if (rdoViewXY != null && rdoViewXY.Checked) _viewPlane = ViewPlane.XY;
            else if (rdoViewXZ != null && rdoViewXZ.Checked) _viewPlane = ViewPlane.XZ;
            else if (rdoViewYZ != null && rdoViewYZ.Checked) _viewPlane = ViewPlane.YZ;
            DrawNodes();
        }

        private void pbxCanvas_MouseDown(object sender, MouseEventArgs e)
        {
            if (e.Button != MouseButtons.Left || _nodes == null || _nodes.Count == 0)
                return;
            int idx = FindNearestNodeIndex(e.X, e.Y);
            if (idx < 0)
                return;
            _selectedNodeId = _nodes[idx].Id;
            _selectedNeighborIds = GetKNeighborIdsForDisplay(_selectedNodeId);
            DrawNodes();
        }

        //************************************************************
        private void btnNodes_Click(object sender, EventArgs e)
        {
            GenerateNodes();
            try
            {
                Cursor = Cursors.WaitCursor;
                Stopwatch sw = Stopwatch.StartNew();
                BuildSparseDistanceMatrix();
                sw.Stop();
                _lastDmSeconds = sw.Elapsed.TotalSeconds;
            }
            finally
            {
                Cursor = Cursors.Default;
            }
            _lastClusteringSeconds = -1;
            UpdateTimingLabel();
            DrawNodes();
        }

        private void pbxCanvas_Resize(object sender, EventArgs e)
        {
            if (!IsHandleCreated)
                return;
            BeginInvoke(new MethodInvoker(RefreshCanvasAfterResize));
        }

        private void RefreshCanvasAfterResize()
        {
            if (pbxCanvas == null || IsDisposed || pbxCanvas.IsDisposed)
                return;
            int w = pbxCanvas.ClientSize.Width;
            int h = pbxCanvas.ClientSize.Height;
            if (w <= 0 || h <= 0)
                return;
            if (w == _canvasWidth && h == _canvasHeight)
                return;
            _canvasWidth = w;
            _canvasHeight = h;
            GenerateNodes();
            BuildSparseDistanceMatrix();
            DrawNodes();
        }

        /// <summary>3D distance between node i and j from positions (O(1)).</summary>
        private static double Dist(int i, int j, double[] posX, double[] posY, double[] posZ)
        {
            double dx = posX[i] - posX[j];
            double dy = posY[i] - posY[j];
            double dz = posZ[i] - posZ[j];
            return Math.Sqrt(dx * dx + dy * dy + dz * dz);
        }

        /// <summary>3D distance from point (xr, yr, zr) to node j.</summary>
        private static double DistFromPoint(double xr, double yr, double zr, int j, double[] posX, double[] posY, double[] posZ)
        {
            double dx = xr - posX[j];
            double dy = yr - posY[j];
            double dz = zr - posZ[j];
            return Math.Sqrt(dx * dx + dy * dy + dz * dz);
        }

        /// <summary>
        /// Find furthest point from Pr(xr, yr, zr) by searching the 6 ends of ASx, ASy, ASz (3D six-ends heuristic).
        /// Stops after kTrials consecutive rounds with no improvement.
        /// </summary>
        public static void FurthestFromPointBySixEnds(
            double xr, double yr, double zr, double[] posX, double[] posY, double[] posZ,
            int[] asx, int[] asy, int[] asz, int kTrials,
            bool fullScanForResearch,
            out int bestIdx, out double bestDist,
            out int fullScanBestIdx, out double fullScanBestDist)
        {
            fullScanBestIdx = -1;
            fullScanBestDist = -1;
            int N = posX.Length;
            if (N == 0) { bestIdx = -1; bestDist = -1; return; }

            bestDist = -1;
            bestIdx = -1;
            int noImprove = 0;
            int round = 0;
            int maxRound = (N + 1) / 2;

            while (round < maxRound && noImprove < kTrials)
            {
                int[] cand = new int[] {
                    asx[round], asx[N - 1 - round],
                    asy[round], asy[N - 1 - round],
                    asz[round], asz[N - 1 - round]
                };
                bool improved = false;
                for (int c = 0; c < cand.Length; c++)
                {
                    int j = cand[c];
                    if (j < 0 || j >= N) continue;
                    double d = DistFromPoint(xr, yr, zr, j, posX, posY, posZ);
                    if (d > bestDist) { bestDist = d; bestIdx = j; improved = true; }
                }
                if (improved) noImprove = 0; else noImprove++;
                round++;
            }

            if (fullScanForResearch)
            {
                fullScanBestDist = -1;
                fullScanBestIdx = -1;
                for (int j = 0; j < N; j++)
                {
                    double d = DistFromPoint(xr, yr, zr, j, posX, posY, posZ);
                    if (d > fullScanBestDist) { fullScanBestDist = d; fullScanBestIdx = j; }
                }
            }
        }

        /// <summary>Build ASx, ASy, ASz (indices sorted by posX, posY, posZ ascending). O(N log N).</summary>
        public static void BuildArgsortXYZ(double[] posX, double[] posY, double[] posZ, int n, out int[] asx, out int[] asy, out int[] asz)
        {
            int N = Math.Min(n, Math.Min(Math.Min(posX.Length, posY.Length), posZ.Length));
            asx = new int[N];
            asy = new int[N];
            asz = new int[N];
            for (int i = 0; i < N; i++) { asx[i] = i; asy[i] = i; asz[i] = i; }
            Array.Sort(asx, (i, j) => posX[i].CompareTo(posX[j]));
            Array.Sort(asy, (i, j) => posY[i].CompareTo(posY[j]));
            Array.Sort(asz, (i, j) => posZ[i].CompareTo(posZ[j]));
        }

        /// <summary>Fill posX, posY, posZ by node id (O(N)).</summary>
        private void BuildPositions(int N, double[] posX, double[] posY, double[] posZ)
        {
            foreach (Node n in _nodes)
            {
                int id = n.Id;
                if (id >= 0 && id < N)
                {
                    posX[id] = n.X;
                    posY[id] = n.Y;
                    posZ[id] = n.Z;
                }
            }
        }

        private const bool UseExactFullScanForFirstHead = false;
        private const int FirstHeadSixEndsKTrials = 5;

        /// <summary>First cluster head: random Pr, then furthest point via 3D six-ends heuristic.</summary>
        private static int GetFirstClusterHeadFromExtremes(int N, double[] posX, double[] posY, double[] posZ, Random rnd)
        {
            if (N <= 0) return 0;
            int ndno = rnd.Next(N);
            double xr = posX[ndno], yr = posY[ndno], zr = posZ[ndno];
            int[] asx, asy, asz;
            BuildArgsortXYZ(posX, posY, posZ, N, out asx, out asy, out asz);
            int bestIdx;
            double bestDist;
            int fullScanBestIdx;
            double fullScanBestDist;
            FurthestFromPointBySixEnds(xr, yr, zr, posX, posY, posZ, asx, asy, asz, FirstHeadSixEndsKTrials,
                UseExactFullScanForFirstHead, out bestIdx, out bestDist, out fullScanBestIdx, out fullScanBestDist);
            if (UseExactFullScanForFirstHead && fullScanBestIdx >= 0)
                return fullScanBestIdx;
            return bestIdx >= 0 ? bestIdx : 0;
        }

        /// <summary>
        /// Fast: array of indices of the top k points by max-X (largest X first).
        /// One pass, min-heap of size k → O(N log k) time, O(k) space. Good for 1M points, k=50.
        /// </summary>
        public static int[] TopKMaxX(double[] x, int n, int k = 50)
        {
            if (x == null || n <= 0 || k <= 0) return Array.Empty<int>();
            int N = Math.Min(n, x.Length);
            if (N <= k) { var r = new int[N]; for (int i = 0; i < N; i++) r[i] = i; return r; }

            var heap = new TopKMinHeap(k);
            for (int i = 0; i < N; i++)
            {
                double xi = x[i];
                if (heap.Count < k)
                    heap.Add(i, xi);
                else if (xi > heap.PeekX())
                {
                    heap.ReplaceMin(i, xi);
                }
            }
            return heap.GetIndicesSortedByXDescending();
        }

        /// <summary>Pass-2: Clustering using O(N) 3D positions; distances on demand. Inner loops parallelized.</summary>
        private void ClusterPass2(int N, int grpmx, double[] posX, double[] posY, double[] posZ,
            int[] grpno, int?[] clusterHeads, int[] grpsz)
        {
            int maxThreads = Math.Max(1, Environment.ProcessorCount - 1);
            int clHd;
            double dmax;

            for (int g = 0; g < grpmx; g++)
                grpsz[g] = N / grpmx;
            for (int i = 0; i < (N % grpmx); i++)
                grpsz[i]++;

            for (int i = 0; i < N; i++)
                grpno[i] = -1;

            // First cluster head: random Pr, then furthest point (3D six-ends heuristic).
            clHd = GetFirstClusterHeadFromExtremes(N, posX, posY, posZ, _rnd);

            for (int gno = 0; gno < grpmx; gno++)
            {
                if (gno > 0)
                {
                    // Parallel: find farthest unassigned node from current clHd
                    int numChunks = Math.Min(maxThreads, N);
                    int chunkSize = Math.Max(1, (N + numChunks - 1) / numChunks);
                    double[] chunkMax = new double[numChunks];
                    int[] chunkBestJ = new int[numChunks];
                    for (int c = 0; c < numChunks; c++)
                        chunkMax[c] = -1;
                    using (ManualResetEvent done = new ManualResetEvent(false))
                    {
                        int pending = numChunks;
                        int head = clHd;
                        for (int c = 0; c < numChunks; c++)
                        {
                            int start = c * chunkSize;
                            int end = (c == numChunks - 1) ? N : Math.Min(N, start + chunkSize);
                            int ci = c;
                            ThreadPool.QueueUserWorkItem(delegate
                            {
                                double dm = -1;
                                int bj = -1;
                                for (int j = start; j < end; j++)
                                {
                                    if (grpno[j] != -1) continue;
                                    double d = Dist(head, j, posX, posY, posZ);
                                    if (d > dm) { dm = d; bj = j; }
                                }
                                chunkMax[ci] = dm;
                                chunkBestJ[ci] = bj;
                                if (Interlocked.Decrement(ref pending) == 0)
                                    done.Set();
                            });
                        }
                        done.WaitOne();
                    }
                    dmax = -1;
                    for (int c = 0; c < numChunks; c++)
                    {
                        if (chunkMax[c] > dmax)
                        { dmax = chunkMax[c]; clHd = chunkBestJ[c]; }
                    }
                }
                grpno[clHd] = gno;
                int sz = grpsz[gno];

                // Parallel: build candidate list (dist, j) then sort and assign
                int numC = Math.Min(maxThreads, N);
                int cChunk = Math.Max(1, (N + numC - 1) / numC);
                List<KeyValuePair<double, int>>[] chunkLists = new List<KeyValuePair<double, int>>[numC];
                for (int c = 0; c < numC; c++)
                    chunkLists[c] = new List<KeyValuePair<double, int>>();
                using (ManualResetEvent done = new ManualResetEvent(false))
                {
                    int pending = numC;
                    int head = clHd;
                    for (int c = 0; c < numC; c++)
                    {
                        int start = c * cChunk;
                        int end = (c == numC - 1) ? N : Math.Min(N, start + cChunk);
                        int ci = c;
                        ThreadPool.QueueUserWorkItem(delegate
                        {
                            List<KeyValuePair<double, int>> list = chunkLists[ci];
                            for (int j = start; j < end; j++)
                            {
                                if (grpno[j] == -1 || j == head)
                                    list.Add(new KeyValuePair<double, int>(Dist(head, j, posX, posY, posZ), j));
                            }
                            if (Interlocked.Decrement(ref pending) == 0)
                                done.Set();
                        });
                    }
                    done.WaitOne();
                }
                List<KeyValuePair<double, int>> candidates = new List<KeyValuePair<double, int>>();
                for (int c = 0; c < numC; c++)
                    candidates.AddRange(chunkLists[c]);
                candidates.Sort(delegate(KeyValuePair<double, int> a, KeyValuePair<double, int> b) { return a.Key.CompareTo(b.Key); });
                for (int t = 0; t < sz && t < candidates.Count; t++)
                    grpno[candidates[t].Value] = gno;

                List<int> members = new List<int>();
                for (int j = 0; j < N; j++)
                    if (grpno[j] == gno)
                        members.Add(j);
                double cx = 0, cy = 0, cz = 0;
                foreach (int j in members)
                { cx += posX[j]; cy += posY[j]; cz += posZ[j]; }
                cx /= members.Count;
                cy /= members.Count;
                cz /= members.Count;
                // Parallel: find best head in members (closest to 3D centroid)
                double bestD = double.MaxValue;
                int bestJ = members[0];
                if (members.Count > 1)
                {
                    int mChunks = Math.Min(maxThreads, members.Count);
                    int mChunkSize = Math.Max(1, (members.Count + mChunks - 1) / mChunks);
                    double[] mChunkBestD = new double[mChunks];
                    int[] mChunkBestJ = new int[mChunks];
                    for (int c = 0; c < mChunks; c++)
                        mChunkBestD[c] = double.MaxValue;
                    using (ManualResetEvent done = new ManualResetEvent(false))
                    {
                        int pending = mChunks;
                        for (int c = 0; c < mChunks; c++)
                        {
                            int mStart = c * mChunkSize;
                            int mEnd = (c == mChunks - 1) ? members.Count : Math.Min(members.Count, mStart + mChunkSize);
                            int ci = c;
                            ThreadPool.QueueUserWorkItem(delegate
                            {
                                double bd = double.MaxValue;
                                int bj = members[0];
                                for (int mi = mStart; mi < mEnd; mi++)
                                {
                                    int j = members[mi];
                                    double dx = posX[j] - cx, dy = posY[j] - cy, dz = posZ[j] - cz;
                                    double d = dx * dx + dy * dy + dz * dz;
                                    if (d < bd) { bd = d; bj = j; }
                                }
                                mChunkBestD[ci] = bd;
                                mChunkBestJ[ci] = bj;
                                if (Interlocked.Decrement(ref pending) == 0)
                                    done.Set();
                            });
                        }
                        done.WaitOne();
                    }
                    for (int c = 0; c < mChunks; c++)
                    {
                        if (mChunkBestD[c] < bestD)
                        { bestD = mChunkBestD[c]; bestJ = mChunkBestJ[c]; }
                    }
                    clHd = bestJ;
                }
                else
                    clHd = bestJ;
                clusterHeads[gno] = clHd;
            }
        }

        /// <summary>Pass-3: Optimize using O(N) 3D positions; distances on demand (no N×N). Parallel over nodes and over groups.</summary>
        private void OptimizePass3(int N, int grpmx, double[] posX, double[] posY, double[] posZ,
            int[] grpno, int?[] clusterHeads)
        {
            int maxThreads = Math.Max(1, Environment.ProcessorCount - 1);

            double Goodness()
            {
                int numChunks = Math.Min(maxThreads, N);
                int chunkSize = Math.Max(1, (N + numChunks - 1) / numChunks);
                double[] partial = new double[numChunks];
                using (ManualResetEvent done = new ManualResetEvent(false))
                {
                    int pending = numChunks;
                    for (int c = 0; c < numChunks; c++)
                    {
                        int start = c * chunkSize;
                        int end = (c == numChunks - 1) ? N : Math.Min(N, start + chunkSize);
                        int ci = c;
                        ThreadPool.QueueUserWorkItem(delegate
                        {
                            double s = 0;
                            for (int n = start; n < end; n++)
                            {
                                if (grpno[n] < 0) continue;
                                int? h = clusterHeads[grpno[n]];
                                if (h.HasValue)
                                    s += Dist(n, h.Value, posX, posY, posZ);
                            }
                            partial[ci] = s;
                            if (Interlocked.Decrement(ref pending) == 0)
                                done.Set();
                        });
                    }
                    done.WaitOne();
                }
                double sum = 0;
                for (int c = 0; c < numChunks; c++)
                    sum += partial[c];
                return sum;
            }

            double best = Goodness();
            for (int iter = 0; iter < 50; iter++)
            {
                // Parallel: reassign each node to nearest cluster head
                int nChunks = Math.Min(maxThreads, N);
                int nChunkSize = Math.Max(1, (N + nChunks - 1) / nChunks);
                using (ManualResetEvent done = new ManualResetEvent(false))
                {
                    int pending = nChunks;
                    for (int c = 0; c < nChunks; c++)
                    {
                        int start = c * nChunkSize;
                        int end = (c == nChunks - 1) ? N : Math.Min(N, start + nChunkSize);
                        ThreadPool.QueueUserWorkItem(delegate
                        {
                            for (int n = start; n < end; n++)
                            {
                                double dmin = double.MaxValue;
                                int gbest = -1;
                                for (int g = 0; g < grpmx; g++)
                                {
                                    if (!clusterHeads[g].HasValue) continue;
                                    double d = Dist(n, clusterHeads[g].Value, posX, posY, posZ);
                                    if (d < dmin) { dmin = d; gbest = g; }
                                }
                                if (gbest >= 0)
                                    grpno[n] = gbest;
                            }
                            if (Interlocked.Decrement(ref pending) == 0)
                                done.Set();
                        });
                    }
                    done.WaitOne();
                }

                // Parallel: recompute cluster head for each group
                int gChunks = Math.Min(maxThreads, grpmx);
                int gChunkSize = Math.Max(1, (grpmx + gChunks - 1) / gChunks);
                using (ManualResetEvent done = new ManualResetEvent(false))
                {
                    int pending = gChunks;
                    for (int c = 0; c < gChunks; c++)
                    {
                        int gStart = c * gChunkSize;
                        int gEnd = (c == gChunks - 1) ? grpmx : Math.Min(grpmx, gStart + gChunkSize);
                        ThreadPool.QueueUserWorkItem(delegate
                        {
                            for (int g = gStart; g < gEnd; g++)
                            {
                                List<int> members = new List<int>();
                                for (int j = 0; j < N; j++)
                                    if (grpno[j] == g)
                                        members.Add(j);
                                if (members.Count == 0) continue;
                                double cx = 0, cy = 0, cz = 0;
                                foreach (int j in members)
                                { cx += posX[j]; cy += posY[j]; cz += posZ[j]; }
                                cx /= members.Count;
                                cy /= members.Count;
                                cz /= members.Count;
                                double bestD = double.MaxValue;
                                int bestJ = members[0];
                                foreach (int j in members)
                                {
                                    double dx = posX[j] - cx, dy = posY[j] - cy, dz = posZ[j] - cz;
                                    double d = dx * dx + dy * dy + dz * dz;
                                    if (d < bestD) { bestD = d; bestJ = j; }
                                }
                                clusterHeads[g] = bestJ;
                            }
                            if (Interlocked.Decrement(ref pending) == 0)
                                done.Set();
                        });
                    }
                    done.WaitOne();
                }

                double gval = Goodness();
                if (gval >= best)
                    break;
                best = gval;
            }
        }

        /// <summary>Run Pass-2 + Pass-3 using O(N) positions only; no N×N matrix (N×K / on-demand distances).</summary>
        private void ClusterOptimize()
        {
            if (_nodes == null || _nodes.Count == 0)
                return;
            int N = _nodes.Count;
            int grpmx = Math.Max(2, Math.Min(GetNumClusters(), N));

            double[] posX = new double[N];
            double[] posY = new double[N];
            double[] posZ = new double[N];
            BuildPositions(N, posX, posY, posZ);

            int[] grpno = new int[N];
            int?[] clusterHeads = new int?[grpmx];
            int[] grpsz = new int[grpmx];

            try
            {
                Cursor = Cursors.WaitCursor;
                Stopwatch sw = Stopwatch.StartNew();
                ClusterPass2(N, grpmx, posX, posY, posZ, grpno, clusterHeads, grpsz);
                OptimizePass3(N, grpmx, posX, posY, posZ, grpno, clusterHeads);
                sw.Stop();
                _lastClusteringSeconds = sw.Elapsed.TotalSeconds;
            }
            finally
            {
                Cursor = Cursors.Default;
            }

            _nodeGrpno = grpno;
            _clusterHeads = new List<int>();
            for (int g = 0; g < grpmx; g++)
                _clusterHeads.Add(clusterHeads[g].HasValue ? clusterHeads[g].Value : -1);

            double txRange = 0.15 * Math.Sqrt(_canvasWidth * _canvasWidth + _canvasHeight * _canvasHeight + _canvasHeight * _canvasHeight);
            int err = 0;
            for (int i = 0; i < N; i++)
            {
                if (grpno[i] < 0 || grpno[i] >= _clusterHeads.Count)
                    continue;
                int h = _clusterHeads[grpno[i]];
                if (h >= 0 && Dist(i, h, posX, posY, posZ) > txRange)
                    err++;
            }
            _clusterStatus = string.Format(" Clusters:{0} Err:{1}", grpmx, err);

            UpdateTimingLabel();
        }

        //************************************************************
        private void btnClusters_Click(object sender, EventArgs e)
        {
            if (_nodes == null || _nodes.Count == 0)
                return;
            ClusterOptimize();
            // Show clustering time in label immediately, before slow plot redraw
            if (lblTiming != null)
            {
                lblTiming.Refresh();
                Application.DoEvents();
            }
            DrawNodes();
        }
        //************************************************************
        private void btnNodeSize_Click(object sender, EventArgs e)
        {

        }
        //************************************************************
        /// <summary>Used by 3D popup form to read current nodes.</summary>
        internal List<Node> GetNodesFor3D()
        {
            return _nodes;
        }
        internal int[] GetNodeGrpnoFor3D()
        {
            return _nodeGrpno;
        }
        internal List<int> GetClusterHeadsFor3D()
        {
            return _clusterHeads;
        }

        private void btn3DView_Click(object sender, EventArgs e)
        {
            var f3d = new Form3DView(this);
            f3d.Show(this);
        }
        //************************************************************
    }

    /// <summary>Min-heap of (index, x) for top-k max-X: keeps k smallest x so far, so we evict min when we see larger.</summary>
    internal sealed class TopKMinHeap
    {
        private readonly int[] _idx;
        private readonly double[] _x;
        private int _count;

        public TopKMinHeap(int capacity)
        {
            _idx = new int[capacity];
            _x = new double[capacity];
            _count = 0;
        }

        public int Count => _count;

        public double PeekX() => _count > 0 ? _x[0] : double.MinValue;

        public void Add(int index, double x)
        {
            int i = _count++;
            _idx[i] = index;
            _x[i] = x;
            HeapifyUp(i);
        }

        public void ReplaceMin(int index, double x)
        {
            _idx[0] = index;
            _x[0] = x;
            HeapifyDown(0);
        }

        private void HeapifyUp(int i)
        {
            while (i > 0)
            {
                int p = (i - 1) / 2;
                if (_x[p] <= _x[i]) break;
                Swap(p, i);
                i = p;
            }
        }

        private void HeapifyDown(int i)
        {
            int k = _count;
            while (true)
            {
                int c = 2 * i + 1;
                if (c >= k) break;
                if (c + 1 < k && _x[c + 1] < _x[c]) c++;
                if (_x[i] <= _x[c]) break;
                Swap(i, c);
                i = c;
            }
        }

        private void Swap(int a, int b)
        {
            int ti = _idx[a]; _idx[a] = _idx[b]; _idx[b] = ti;
            double tx = _x[a]; _x[a] = _x[b]; _x[b] = tx;
        }

        /// <summary>Return indices of the k elements, sorted by X descending (top max-X first).</summary>
        public int[] GetIndicesSortedByXDescending()
        {
            var list = new List<KeyValuePair<double, int>>(_count);
            for (int i = 0; i < _count; i++)
                list.Add(new KeyValuePair<double, int>(_x[i], _idx[i]));
            list.Sort((a, b) => b.Key.CompareTo(a.Key));
            int[] result = new int[_count];
            for (int i = 0; i < _count; i++) result[i] = list[i].Value;
            return result;
        }
    }
}
