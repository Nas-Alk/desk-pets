// Draws art pixels as sharp blocks into plain pixel arrays (premultiplied ARGB). No windows, no smoothing.
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;

namespace DeskPets
{
    sealed class Raster
    {
        public int W, H;
        public int[] Px = new int[0];

        public void Clear(int w, int h)
        {
            W = w; H = h;
            if (Px.Length != w * h) Px = new int[w * h]; else Array.Clear(Px, 0, Px.Length);
        }

        /// <summary>Text rows as blocks of u x u at (x, y); mirror = left and right swapped.</summary>
        public void Draw(string[] rows, int[] ink, int x, int y, int u, bool mirror)
        {
            for (int r = 0; r < rows.Length; r++)
            {
                string row = rows[r];
                for (int c = 0; c < row.Length; c++)
                {
                    char l = row[mirror ? row.Length - 1 - c : c];
                    if (l == '.') continue;
                    Block(x + c * u, y + r * u, u, ink[l]);
                }
            }
        }

        /// <summary>Only a part of the rows, for the food picture.</summary>
        public void DrawPart(string[] rows, Box part, int[] ink, int x, int y, int u)
        {
            for (int r = part.T; r < part.B; r++) for (int c = part.L; c < part.R; c++)
                if (rows[r][c] != '.') Block(x + (c - part.L) * u, y + (r - part.T) * u, u, ink[rows[r][c]]);
        }

        void Block(int x, int y, int u, int colour)
        {
            uint a = (uint)colour >> 24;
            if (a == 0) return;
            int x1 = Math.Min(W, x + u), y1 = Math.Min(H, y + u);
            for (int j = Math.Max(0, y); j < y1; j++) for (int i = Math.Max(0, x), at = j * W + i; i < x1; i++, at++)
                Px[at] = a == 255 ? colour : Over(colour, Px[at], a);
        }

        static int Over(int top, int under, uint a)
        {
            uint n = 255 - a, u = (uint)under, t = (uint)top, sum = 0;
            for (int s = 0; s < 32; s += 8) sum |= Math.Min(255, ((t >> s) & 255) + (((u >> s) & 255) * n + 127) / 255) << s;
            return unchecked((int)sum);
        }

        public Bitmap ToBitmap()
        {
            Bitmap b = new Bitmap(Math.Max(1, W), Math.Max(1, H), PixelFormat.Format32bppPArgb);
            BitmapData d = b.LockBits(new Rectangle(0, 0, b.Width, b.Height), ImageLockMode.WriteOnly, b.PixelFormat);
            try { for (int y = 0; y < H; y++) Marshal.Copy(Px, y * W, new IntPtr(d.Scan0.ToInt64() + (long)y * d.Stride), W); }
            finally { b.UnlockBits(d); }
            return b;
        }
    }

    enum FxKind { Heart, SmallHeart, Z, BigZ, Note, Star, Bubble, Crumb, BigCrumb }

    /// <summary>One small picture near a pet. X, Y: art pixels from its feet to the picture's middle; up is negative.</summary>
    struct FxSpot
    {
        public FxKind Kind; public double X, Y;
        public FxSpot(FxKind k, double x, double y) { Kind = k; X = x; Y = y; }
    }

    static class Painter
    {
        public const int FxW = 84, FxH = 84, FxFeet = 76;      // the canvas of the small pictures; the feet are at (42, 76)
        static readonly string[] FxNames = { "heart1", "heart2", "z1", "z2", "note", "star", "bubble", "crumb2", "crumb1" };

        /// <summary>One frame of a pet, u screen pixels for one art pixel.</summary>
        public static void Pet(Raster to, PetArt a, PetColour c, int frame, bool mirror, int u)
        {
            to.Clear(PetArt.W * u, PetArt.H * u);
            to.Draw(a.Frames[frame], c.Ink, 0, 0, u, mirror);
        }

        /// <summary>Where the pet's picture goes when its feet are at (x, y).</summary>
        public static Point PetCorner(PetArt a, double x, double y, bool mirror, int u)
        {
            double mid = mirror ? PetArt.W - 1 - PetArt.Mid + 0.5 : PetArt.Mid + 0.5;
            return new Point((int)Math.Round(x - mid * u), (int)Math.Round(y) - (a.Ground + 1) * u);
        }

        public static void Fx(Raster to, FxArt fx, FxSpot[] spots, PetArt a, PetColour c, int u)
        {
            to.Clear(FxW * u, FxH * u);
            foreach (FxSpot s in spots)
            {
                string[] rows = fx.Frames[FxNames[(int)s.Kind]];
                int x = (int)Math.Round(FxW / 2 + s.X - rows[0].Length / 2.0), y = (int)Math.Round(FxFeet + s.Y - rows.Length / 2.0);
                to.Draw(rows, fx.Ink, x * u, y * u, u, s.Kind == FxKind.Bubble && s.X < 0);      // the bubble's tail points to the pet
                if (s.Kind == FxKind.Bubble) FoodAt(to, fx, a, c, (x + 9) * u, (y + 9) * u - u / 2, u);     // the middle of the bubble
            }
        }

        public static Point FxCorner(double x, double y, int u)
        {
            return new Point((int)Math.Round(x) - FxW / 2 * u, (int)Math.Round(y) - FxFeet * u);
        }

        static void FoodAt(Raster to, FxArt fx, PetArt a, PetColour c, int midX, int midY, int u)
        {
            if (a.Food >= 0) { Box b = a.Boxes[a.Food]; to.DrawPart(a.Frames[a.Food], b, c.Ink, midX - b.W * u / 2, midY - b.H * u / 2, u); }
            else { string[] h = fx.Frames["heart1"]; to.Draw(h, fx.Ink, midX - h[0].Length * u / 2, midY - h.Length * u / 2, u, false); }
        }

        /// <summary>The food alone, just as big as it is; a small heart when the pet has no food picture.</summary>
        public static void Food(Raster to, FxArt fx, PetArt a, PetColour c, int u)
        {
            Size s = FoodSize(fx, a);
            to.Clear(s.Width * u, s.Height * u);
            FoodAt(to, fx, a, c, to.W / 2, to.H / 2, u);
        }

        public static Size FoodSize(FxArt fx, PetArt a)
        {
            if (a.Food >= 0) return new Size(a.Boxes[a.Food].W, a.Boxes[a.Food].H);
            string[] h = fx.Frames["heart1"];
            return new Size(h[0].Length, h.Length);
        }

        /// <summary>The round FEED button. size: its width and height in screen pixels.</summary>
        public static Raster FeedButton(FxArt fx, PetArt a, PetColour c, int size, bool warm, bool pressed)
        {
            Raster food = new Raster();
            Size f = FoodSize(fx, a);
            int u = Math.Max(1, (int)(size * 0.62 / Math.Max(f.Width, f.Height)));
            Food(food, fx, a, c, u);
            using (Bitmap b = new Bitmap(size, size, PixelFormat.Format32bppPArgb))
            {
                using (Graphics g = Graphics.FromImage(b))
                using (Bitmap pic = food.ToBitmap())
                using (SolidBrush fill = new SolidBrush(pressed ? Color.FromArgb(255, 226, 232) : warm ? Color.FromArgb(255, 240, 243) : Color.White))
                using (Pen ring = new Pen(Color.FromArgb(255, 92, 127), Math.Max(2f, size / 17f)))
                {
                    g.SmoothingMode = SmoothingMode.AntiAlias;
                    float e = ring.Width / 2 + 0.5f;
                    g.FillEllipse(fill, e, e, size - 2 * e, size - 2 * e);
                    g.DrawEllipse(ring, e, e, size - 2 * e, size - 2 * e);
                    g.InterpolationMode = InterpolationMode.NearestNeighbor; g.PixelOffsetMode = PixelOffsetMode.Half;
                    g.DrawImage(pic, new Rectangle((size - pic.Width) / 2, (size - pic.Height) / 2, pic.Width, pic.Height));
                }
                return FromBitmap(b);
            }
        }

        public static Raster FromBitmap(Bitmap b)
        {
            Raster r = new Raster(); r.Clear(b.Width, b.Height);
            BitmapData d = b.LockBits(new Rectangle(0, 0, b.Width, b.Height), ImageLockMode.ReadOnly, PixelFormat.Format32bppPArgb);
            try { for (int y = 0; y < r.H; y++) Marshal.Copy(new IntPtr(d.Scan0.ToInt64() + (long)y * d.Stride), r.Px, y * r.W, r.W); }
            finally { b.UnlockBits(d); }
            return r;
        }
    }
}
