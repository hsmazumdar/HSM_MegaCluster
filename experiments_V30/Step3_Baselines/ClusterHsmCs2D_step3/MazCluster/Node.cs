using System;

namespace MagaCuster
{
    /// <summary>
    /// Single node on the grid. Mirrors Python: id, x, y, row, col.
    /// </summary>
    public class Node
    {
        public int Id;
        public double X;
        public double Y;
        public int Row;
        public int Col;

        public Node(int id, double x, double y, int row, int col)
        {
            Id = id;
            X = x;
            Y = y;
            Row = row;
            Col = col;
        }
    }
}
