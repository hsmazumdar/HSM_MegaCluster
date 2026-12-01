using System;

namespace MagaCuster
{
    /// <summary>
    /// Single node on the grid. Id, x, y, z (3D), row, col (2D cell for layout).
    /// </summary>
    public class Node
    {
        public int Id;
        public double X;
        public double Y;
        public double Z;
        public int Row;
        public int Col;

        public Node(int id, double x, double y, double z, int row, int col)
        {
            Id = id;
            X = x;
            Y = y;
            Z = z;
            Row = row;
            Col = col;
        }
    }
}
