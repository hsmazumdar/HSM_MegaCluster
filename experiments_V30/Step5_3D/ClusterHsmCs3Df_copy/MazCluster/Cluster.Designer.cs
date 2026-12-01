namespace MagaCuster
{
    partial class MazCluster
    {
        /// <summary>
        /// Required designer variable.
        /// </summary>
        private System.ComponentModel.IContainer components = null;

        /// <summary>
        /// Clean up any resources being used.
        /// </summary>
        /// <param name="disposing">true if managed resources should be disposed; otherwise, false.</param>
        protected override void Dispose(bool disposing)
        {
            if (disposing && (components != null))
            {
                components.Dispose();
            }
            base.Dispose(disposing);
        }

        #region Windows Form Designer generated code

        /// <summary>
        /// Required method for Designer support - do not modify
        /// the contents of this method with the code editor.
        /// </summary>
        private void InitializeComponent()
        {
            this.pnlMenu = new System.Windows.Forms.Panel();
            this.label1 = new System.Windows.Forms.Label();
            this.cmbbxNodeSize = new System.Windows.Forms.ComboBox();
            this.btn3DView = new System.Windows.Forms.Button();
            this.grpViewPlane = new System.Windows.Forms.GroupBox();
            this.rdoViewYZ = new System.Windows.Forms.RadioButton();
            this.rdoViewXZ = new System.Windows.Forms.RadioButton();
            this.rdoViewXY = new System.Windows.Forms.RadioButton();
            this.lblTiming = new System.Windows.Forms.Label();
            this.btnExit = new System.Windows.Forms.Button();
            this.btnClusters = new System.Windows.Forms.Button();
            this.txbxClusters = new System.Windows.Forms.TextBox();
            this.btnNodes = new System.Windows.Forms.Button();
            this.txbxNodes = new System.Windows.Forms.TextBox();
            this.pnlCanvas = new System.Windows.Forms.Panel();
            this.pbxCanvas = new System.Windows.Forms.PictureBox();
            this.pnlMenu.SuspendLayout();
            this.grpViewPlane.SuspendLayout();
            this.pnlCanvas.SuspendLayout();
            ((System.ComponentModel.ISupportInitialize)(this.pbxCanvas)).BeginInit();
            this.SuspendLayout();
            // 
            // pnlMenu
            // 
            this.pnlMenu.Controls.Add(this.label1);
            this.pnlMenu.Controls.Add(this.cmbbxNodeSize);
            this.pnlMenu.Controls.Add(this.btn3DView);
            this.pnlMenu.Controls.Add(this.grpViewPlane);
            this.pnlMenu.Controls.Add(this.lblTiming);
            this.pnlMenu.Controls.Add(this.btnExit);
            this.pnlMenu.Controls.Add(this.btnClusters);
            this.pnlMenu.Controls.Add(this.txbxClusters);
            this.pnlMenu.Controls.Add(this.btnNodes);
            this.pnlMenu.Controls.Add(this.txbxNodes);
            this.pnlMenu.Dock = System.Windows.Forms.DockStyle.Right;
            this.pnlMenu.Location = new System.Drawing.Point(591, 0);
            this.pnlMenu.Margin = new System.Windows.Forms.Padding(0);
            this.pnlMenu.Name = "pnlMenu";
            this.pnlMenu.Size = new System.Drawing.Size(137, 448);
            this.pnlMenu.TabIndex = 1;
            // 
            // label1
            // 
            this.label1.AutoSize = true;
            this.label1.Location = new System.Drawing.Point(4, 126);
            this.label1.Name = "label1";
            this.label1.Size = new System.Drawing.Size(56, 13);
            this.label1.TabIndex = 11;
            this.label1.Text = "Node Size";
            // 
            // cmbbxNodeSize
            // 
            this.cmbbxNodeSize.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Left) 
            | System.Windows.Forms.AnchorStyles.Right)));
            this.cmbbxNodeSize.DrawMode = System.Windows.Forms.DrawMode.OwnerDrawFixed;
            this.cmbbxNodeSize.DropDownStyle = System.Windows.Forms.ComboBoxStyle.DropDownList;
            this.cmbbxNodeSize.FormattingEnabled = true;
            this.cmbbxNodeSize.Items.AddRange(new object[] {
            "2",
            "3",
            "4",
            "5",
            "6",
            "7",
            "8",
            "9",
            "10",
            "11",
            "13",
            "15",
            "17",
            "19",
            "20",
            "21",
            "23",
            "25"});
            this.cmbbxNodeSize.Location = new System.Drawing.Point(4, 142);
            this.cmbbxNodeSize.Name = "cmbbxNodeSize";
            this.cmbbxNodeSize.Size = new System.Drawing.Size(129, 21);
            this.cmbbxNodeSize.TabIndex = 10;
            this.cmbbxNodeSize.DrawItem += new System.Windows.Forms.DrawItemEventHandler(this.cmbbxNodeSize_DrawItem);
            this.cmbbxNodeSize.SelectedIndexChanged += new System.EventHandler(this.cmbbxNodeSize_SelectedIndexChanged);
            // 
            // btn3DView
            // 
            this.btn3DView.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Left) 
            | System.Windows.Forms.AnchorStyles.Right)));
            this.btn3DView.FlatStyle = System.Windows.Forms.FlatStyle.Popup;
            this.btn3DView.Location = new System.Drawing.Point(4, 168);
            this.btn3DView.Margin = new System.Windows.Forms.Padding(2);
            this.btn3DView.Name = "btn3DView";
            this.btn3DView.Size = new System.Drawing.Size(130, 23);
            this.btn3DView.TabIndex = 9;
            this.btn3DView.Text = "3D View";
            this.btn3DView.UseVisualStyleBackColor = true;
            this.btn3DView.Click += new System.EventHandler(this.btn3DView_Click);
            // 
            // grpViewPlane
            // 
            this.grpViewPlane.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Left) 
            | System.Windows.Forms.AnchorStyles.Right)));
            this.grpViewPlane.Controls.Add(this.rdoViewYZ);
            this.grpViewPlane.Controls.Add(this.rdoViewXZ);
            this.grpViewPlane.Controls.Add(this.rdoViewXY);
            this.grpViewPlane.Location = new System.Drawing.Point(2, 235);
            this.grpViewPlane.Margin = new System.Windows.Forms.Padding(2);
            this.grpViewPlane.Name = "grpViewPlane";
            this.grpViewPlane.Padding = new System.Windows.Forms.Padding(2);
            this.grpViewPlane.Size = new System.Drawing.Size(130, 68);
            this.grpViewPlane.TabIndex = 8;
            this.grpViewPlane.TabStop = false;
            this.grpViewPlane.Text = "View plane";
            // 
            // rdoViewYZ
            // 
            this.rdoViewYZ.AutoSize = true;
            this.rdoViewYZ.Location = new System.Drawing.Point(6, 46);
            this.rdoViewYZ.Margin = new System.Windows.Forms.Padding(2);
            this.rdoViewYZ.Name = "rdoViewYZ";
            this.rdoViewYZ.Size = new System.Drawing.Size(39, 17);
            this.rdoViewYZ.TabIndex = 2;
            this.rdoViewYZ.Text = "YZ";
            this.rdoViewYZ.UseVisualStyleBackColor = true;
            this.rdoViewYZ.CheckedChanged += new System.EventHandler(this.ViewPlane_CheckedChanged);
            // 
            // rdoViewXZ
            // 
            this.rdoViewXZ.AutoSize = true;
            this.rdoViewXZ.Location = new System.Drawing.Point(6, 31);
            this.rdoViewXZ.Margin = new System.Windows.Forms.Padding(2);
            this.rdoViewXZ.Name = "rdoViewXZ";
            this.rdoViewXZ.Size = new System.Drawing.Size(39, 17);
            this.rdoViewXZ.TabIndex = 1;
            this.rdoViewXZ.Text = "XZ";
            this.rdoViewXZ.UseVisualStyleBackColor = true;
            this.rdoViewXZ.CheckedChanged += new System.EventHandler(this.ViewPlane_CheckedChanged);
            // 
            // rdoViewXY
            // 
            this.rdoViewXY.AutoSize = true;
            this.rdoViewXY.Checked = true;
            this.rdoViewXY.Location = new System.Drawing.Point(6, 15);
            this.rdoViewXY.Margin = new System.Windows.Forms.Padding(2);
            this.rdoViewXY.Name = "rdoViewXY";
            this.rdoViewXY.Size = new System.Drawing.Size(39, 17);
            this.rdoViewXY.TabIndex = 0;
            this.rdoViewXY.TabStop = true;
            this.rdoViewXY.Text = "XY";
            this.rdoViewXY.UseVisualStyleBackColor = true;
            this.rdoViewXY.CheckedChanged += new System.EventHandler(this.ViewPlane_CheckedChanged);
            // 
            // lblTiming
            // 
            this.lblTiming.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Left) 
            | System.Windows.Forms.AnchorStyles.Right)));
            this.lblTiming.Location = new System.Drawing.Point(3, 205);
            this.lblTiming.Margin = new System.Windows.Forms.Padding(3);
            this.lblTiming.Name = "lblTiming";
            this.lblTiming.Size = new System.Drawing.Size(130, 25);
            this.lblTiming.TabIndex = 7;
            this.lblTiming.Text = "DM: —\r\nClustering: —";
            this.lblTiming.TextAlign = System.Drawing.ContentAlignment.MiddleLeft;
            // 
            // btnExit
            // 
            this.btnExit.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Bottom | System.Windows.Forms.AnchorStyles.Left) 
            | System.Windows.Forms.AnchorStyles.Right)));
            this.btnExit.FlatStyle = System.Windows.Forms.FlatStyle.Popup;
            this.btnExit.Location = new System.Drawing.Point(4, 420);
            this.btnExit.Name = "btnExit";
            this.btnExit.Size = new System.Drawing.Size(130, 23);
            this.btnExit.TabIndex = 6;
            this.btnExit.Text = "Exit";
            this.btnExit.UseVisualStyleBackColor = true;
            this.btnExit.Click += new System.EventHandler(this.btnExit_Click);
            // 
            // btnClusters
            // 
            this.btnClusters.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Left) 
            | System.Windows.Forms.AnchorStyles.Right)));
            this.btnClusters.FlatStyle = System.Windows.Forms.FlatStyle.Popup;
            this.btnClusters.Location = new System.Drawing.Point(4, 96);
            this.btnClusters.Name = "btnClusters";
            this.btnClusters.Size = new System.Drawing.Size(130, 23);
            this.btnClusters.TabIndex = 3;
            this.btnClusters.Text = "Clusters";
            this.btnClusters.UseVisualStyleBackColor = true;
            this.btnClusters.Click += new System.EventHandler(this.btnClusters_Click);
            // 
            // txbxClusters
            // 
            this.txbxClusters.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Left) 
            | System.Windows.Forms.AnchorStyles.Right)));
            this.txbxClusters.Location = new System.Drawing.Point(4, 69);
            this.txbxClusters.Name = "txbxClusters";
            this.txbxClusters.Size = new System.Drawing.Size(130, 20);
            this.txbxClusters.TabIndex = 2;
            this.txbxClusters.Text = "10";
            this.txbxClusters.TextAlign = System.Windows.Forms.HorizontalAlignment.Center;
            // 
            // btnNodes
            // 
            this.btnNodes.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Left) 
            | System.Windows.Forms.AnchorStyles.Right)));
            this.btnNodes.FlatStyle = System.Windows.Forms.FlatStyle.Popup;
            this.btnNodes.Location = new System.Drawing.Point(4, 40);
            this.btnNodes.Name = "btnNodes";
            this.btnNodes.Size = new System.Drawing.Size(130, 23);
            this.btnNodes.TabIndex = 1;
            this.btnNodes.Text = "Nodes";
            this.btnNodes.UseVisualStyleBackColor = true;
            this.btnNodes.Click += new System.EventHandler(this.btnNodes_Click);
            // 
            // txbxNodes
            // 
            this.txbxNodes.Anchor = ((System.Windows.Forms.AnchorStyles)(((System.Windows.Forms.AnchorStyles.Top | System.Windows.Forms.AnchorStyles.Left) 
            | System.Windows.Forms.AnchorStyles.Right)));
            this.txbxNodes.Location = new System.Drawing.Point(4, 13);
            this.txbxNodes.Name = "txbxNodes";
            this.txbxNodes.Size = new System.Drawing.Size(130, 20);
            this.txbxNodes.TabIndex = 0;
            this.txbxNodes.Text = "300";
            this.txbxNodes.TextAlign = System.Windows.Forms.HorizontalAlignment.Center;
            // 
            // pnlCanvas
            // 
            this.pnlCanvas.Controls.Add(this.pbxCanvas);
            this.pnlCanvas.Dock = System.Windows.Forms.DockStyle.Fill;
            this.pnlCanvas.Location = new System.Drawing.Point(0, 0);
            this.pnlCanvas.Margin = new System.Windows.Forms.Padding(0);
            this.pnlCanvas.Name = "pnlCanvas";
            this.pnlCanvas.Padding = new System.Windows.Forms.Padding(3);
            this.pnlCanvas.Size = new System.Drawing.Size(591, 448);
            this.pnlCanvas.TabIndex = 2;
            // 
            // pbxCanvas
            // 
            this.pbxCanvas.Dock = System.Windows.Forms.DockStyle.Fill;
            this.pbxCanvas.Location = new System.Drawing.Point(3, 3);
            this.pbxCanvas.Margin = new System.Windows.Forms.Padding(0);
            this.pbxCanvas.Name = "pbxCanvas";
            this.pbxCanvas.Size = new System.Drawing.Size(585, 442);
            this.pbxCanvas.TabIndex = 0;
            this.pbxCanvas.TabStop = false;
            this.pbxCanvas.MouseDown += new System.Windows.Forms.MouseEventHandler(this.pbxCanvas_MouseDown);
            this.pbxCanvas.Resize += new System.EventHandler(this.pbxCanvas_Resize);
            // 
            // MazCluster
            // 
            this.AutoScaleDimensions = new System.Drawing.SizeF(6F, 13F);
            this.AutoScaleMode = System.Windows.Forms.AutoScaleMode.Font;
            this.ClientSize = new System.Drawing.Size(728, 448);
            this.Controls.Add(this.pnlCanvas);
            this.Controls.Add(this.pnlMenu);
            this.Margin = new System.Windows.Forms.Padding(0);
            this.Name = "MazCluster";
            this.Text = "Mega Cluster";
            this.Shown += new System.EventHandler(this.MazCluster_Shown);
            this.Resize += new System.EventHandler(this.MazCluster_Resize);
            this.pnlMenu.ResumeLayout(false);
            this.pnlMenu.PerformLayout();
            this.grpViewPlane.ResumeLayout(false);
            this.grpViewPlane.PerformLayout();
            this.pnlCanvas.ResumeLayout(false);
            ((System.ComponentModel.ISupportInitialize)(this.pbxCanvas)).EndInit();
            this.ResumeLayout(false);

        }

        #endregion

        private System.Windows.Forms.Panel pnlMenu;
        private System.Windows.Forms.Button btn3DView;
        private System.Windows.Forms.GroupBox grpViewPlane;
        private System.Windows.Forms.RadioButton rdoViewYZ;
        private System.Windows.Forms.RadioButton rdoViewXZ;
        private System.Windows.Forms.RadioButton rdoViewXY;
        private System.Windows.Forms.Label lblTiming;
        private System.Windows.Forms.Button btnExit;
        private System.Windows.Forms.Button btnClusters;
        private System.Windows.Forms.TextBox txbxClusters;
        private System.Windows.Forms.Button btnNodes;
        private System.Windows.Forms.TextBox txbxNodes;
        private System.Windows.Forms.Panel pnlCanvas;
        private System.Windows.Forms.PictureBox pbxCanvas;
        private System.Windows.Forms.ComboBox cmbbxNodeSize;
        private System.Windows.Forms.Label label1;
    }
}

