// The chooser "Desk Pets", drawn and operated without any window: ChooserForm shows it, the self-test draws it into pictures.
// Lengths in the layout are for 100% scaling; Z = the screen pixels of one of them.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;

namespace DeskPets
{
    enum Key { Next, Back, Left, Right, Up, Down, PageUp, PageDown, Home, End, Press }

    sealed class Look
    {
        public Color Back, Panel, Stage, StageLow, Line, Text, Soft, Accent, OnAccent, Button, Hover, Pick;
        public static readonly Look Light = new Look { Back = C(0xf5f7fb), Panel = C(0xffffff), Stage = C(0xe4edfb), StageLow = C(0xd2dff3), Line = C(0xc9d2e2), Text = C(0x1d2433), Soft = C(0x57627a), Accent = C(0x2369d6), OnAccent = C(0xffffff), Button = C(0xffffff), Hover = C(0xe9eff9), Pick = C(0xdce8fd) };
        public static readonly Look Dark = new Look { Back = C(0x171b24), Panel = C(0x212734), Stage = C(0x2b3447), StageLow = C(0x364159), Line = C(0x434e66), Text = C(0xf1f4fa), Soft = C(0xacb7cc), Accent = C(0x6aa5ff), OnAccent = C(0x0d1422), Button = C(0x2a3242), Hover = C(0x343e52), Pick = C(0x2f4469) };
        static Color C(int rgb) { return Color.FromArgb(255, (rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255); }
    }

    sealed class ChooserView : IDisposable
    {
        public const int BaseW = 1200, BaseH = 656;
        const int ColumnsOfGrid = 4, CellW = 102, CellH = 96, HeadH = 30;

        /// <summary>One thing that can be clicked.</summary>
        sealed class Spot { public string Kind; public int A, B; public RectangleF R; }

        readonly Library lib;
        public readonly Settings Draft;                           // a copy: nothing changes before Start
        public bool AutoStart;
        public int Selected;                                      // the card that gets the pet picked in the grid
        public Look Colours = Look.Light;
        public event Action Started, Redraw;

        double z = 1, clock;
        float scroll, gridTall;
        int cursor;                                               // the pet in the grid for the arrow keys
        string focus = "start:0"; bool keys;                      // the focus ring shows once a key was used
        Spot hover; string held;                                  // held: the slider or scroll bar being dragged
        float heldFrom, heldScroll;
        readonly Random rnd;
        readonly List<Spot> spots = new List<Spot>();
        readonly Dictionary<string, Bitmap> pictures = new Dictionary<string, Bitmap>();
        Font title, big, normal, small, bold;

        public ChooserView(Library library, Settings settings, bool autoStart, Random random)
        {
            lib = library; Draft = settings.Copy(); Draft.Check(lib); AutoStart = autoStart; rnd = random;
            cursor = lib.Pets.IndexOf(lib.Get(Draft.Pets[0].Pet));
            Resize(1);
        }

        /// <summary>The scale that makes the chooser fit: the screen's own, or less on a small screen.</summary>
        public static double Fit(double screenScale, int roomW, int roomH) { return Math.Max(0.5, Math.Min(screenScale, Math.Min(roomW / (double)BaseW, roomH / (double)BaseH))); }

        public void Resize(double scale)
        {
            z = scale; FreeFonts();
            title = F("Segoe UI Semibold", 21); big = F("Segoe UI Semibold", 18); normal = F("Segoe UI", 14); small = F("Segoe UI", 12.5f); bold = F("Segoe UI Semibold", 14);
            Arrange();
        }
        public Size Size { get { return new Size(P(BaseW), P(BaseH)); } }

        Font F(string name, float size) { return new Font(name, Math.Max(8f, (float)(size * z)), GraphicsUnit.Pixel); }
        int P(double v) { return (int)Math.Round(v * z); }
        RectangleF R(double x, double y, double w, double h) { return new RectangleF((float)(x * z), (float)(y * z), (float)(w * z), (float)(h * z)); }

        // ---- the layout, in 100% lengths
        const int CardsX = 20, CardsW = 722, Top = 80, Tall = 492, GridX = 758, GridW = 422;
        const int GridTop = Top + 40, GridTall = Tall - 48;

        RectangleF CardBase(int i)
        {
            int n = Draft.Count; double gap = 13, w = Math.Min(340, (CardsW - gap * (n - 1)) / n), x0 = CardsX + (CardsW - n * w - (n - 1) * gap) / 2;
            return new RectangleF((float)(x0 + i * (w + gap)), Top, (float)w, Tall);
        }
        RectangleF StageBase(int i) { RectangleF c = CardBase(i); return new RectangleF(c.X + 8, c.Y + 8, c.Width - 16, 258); }
        RectangleF TrackBase(int i) { RectangleF c = CardBase(i); return new RectangleF(c.X + 26, c.Y + 452, c.Width - 52, 6); }

        void Arrange()
        {
            spots.Clear();
            for (int i = 1; i <= 3; i++) Spot1("count", i, 0, R(190 + (i - 1) * 84, 18, 74, 46));
            Spot1("surprise", 0, 0, R(GridX + GridW - 150, 20, 150, 42));
            for (int i = 0; i < Draft.Count; i++)
            {
                RectangleF c = CardBase(i), t = TrackBase(i);
                Spot1("card", i, 0, R(c.X, c.Y, c.Width, c.Height));
                List<PetColour> cs = lib.Get(Draft.Pets[i].Pet).Colours;
                double w = cs.Count * 36, x = c.X + (c.Width - w) / 2;
                for (int k = 0; k < cs.Count; k++) Spot1("dot", i, k, R(x + k * 36, c.Y + 352, 36, 36));
                Spot1("size", i, 0, R(t.X - 14, t.Y - 16, t.Width + 28, 38));
            }
            // The grid: a heading for each group, then its pets.
            float y = 0; string group = null; int col = 0;
            for (int i = 0; i < lib.Pets.Count; i++)
            {
                if (lib.Pets[i].Group != group)
                {
                    if (group != null) y += CellH + 4;
                    group = lib.Pets[i].Group; col = 0;
                    Spot1("group", i, 0, R(GridX + 10, GridTop + y, GridW - 30, HeadH)); y += HeadH;
                }
                else if (col == ColumnsOfGrid) { col = 0; y += CellH; }
                Spot1("pet", i, 0, R(GridX + 5 + col * CellW, GridTop + y, CellW - 4, CellH - 4)); col++;
            }
            gridTall = y + CellH + 6;
            Spot1("same", 0, 0, R(CardsX, 594, 176, 40));
            Spot1("auto", 0, 0, R(CardsX + 196, 594, 186, 40));
            Spot1("start", 0, 0, R(GridX + GridW - 210, 588, 210, 52));
            scroll = Math.Max(0, Math.Min(scroll, gridTall - GridTall));
        }
        void Spot1(string kind, int a, int b, RectangleF r) { spots.Add(new Spot { Kind = kind, A = a, B = b, R = r }); }

        static bool InGrid(Spot s) { return s.Kind == "pet" || s.Kind == "group"; }
        RectangleF GridClip { get { return R(GridX, GridTop, GridW, GridTall); } }
        RectangleF Place(Spot s) { RectangleF r = s.R; if (InGrid(s)) r.Y -= (float)(scroll * z); return r; }

        Spot At(float x, float y)
        {
            for (int i = spots.Count - 1; i >= 0; i--)
            {
                Spot s = spots[i];
                if (s.Kind == "group" || InGrid(s) && !GridClip.Contains(x, y)) continue;
                if (Place(s).Contains(x, y)) return s;
            }
            return null;
        }

        // ---- the mouse
        public bool Hand(int x, int y) { return At(x, y) != null; }

        public void MouseDown(int x, int y)
        {
            keys = false;
            RectangleF bar = BarThumb();
            if (!bar.IsEmpty && x >= bar.X - P(5) && x <= bar.Right + P(5) && GridClip.Contains(GridClip.X + 2, y))
            {
                if (y < bar.Y || y > bar.Bottom) scroll = Clip((float)((y / z - GridTop) / GridTall * gridTall - GridTall / 2.0));
                held = "bar"; heldFrom = y; heldScroll = scroll; Again(); return;
            }
            Spot s = At(x, y);
            if (s == null) return;
            if (s.Kind == "size") { Selected = s.A; held = "size"; heldFrom = s.A; SlideTo(s.A, x); }
            else Press(s);
            if (s.Kind == "card") focus = "card:0"; else if (s.Kind == "size" || s.Kind == "dot") focus = s.Kind + ":" + s.A; else if (s.Kind == "pet") { focus = "pet:0"; cursor = s.A; } else focus = s.Kind + ":0";
            Again();
        }

        public void MouseMove(int x, int y)
        {
            if (held == "bar") { scroll = Clip(heldScroll + (float)((y - heldFrom) / z * gridTall / GridTall)); Again(); return; }
            if (held == "size") { SlideTo((int)heldFrom, x); return; }
            Spot s = At(x, y);
            if (s != hover) { hover = s; Again(); }
        }
        public void MouseUp() { held = null; }
        public void MouseLeave() { if (hover != null) { hover = null; Again(); } }

        /// <summary>The wheel: over a size slider it changes the size, everywhere else the grid moves.</summary>
        public void Wheel(int x, int y, int notches)
        {
            Spot s = At(x, y);
            if (s != null && s.Kind == "size") { Draft.SetSize(s.A, Draft.Pets[s.A].Size + Math.Sign(notches)); Again(); return; }
            scroll = Clip(scroll - notches * 64); hover = At(x, y); Again();
        }

        float Clip(float v) { return Math.Max(0, Math.Min(v, Math.Max(0, gridTall - GridTall))); }
        void SlideTo(int card, float x)
        {
            RectangleF t = TrackBase(card);
            Draft.SetSize(card, 1 + (int)Math.Round((x / z - t.X) / t.Width * (Settings.MaxSize - 1))); Again();
        }
        void Again() { if (Redraw != null) Redraw(); }

        void Press(Spot s)
        {
            switch (s.Kind)
            {
                case "count": SetCount(s.A); break;
                case "surprise": Surprise(); break;
                case "card": Selected = s.A; cursor = lib.Pets.IndexOf(lib.Get(Draft.Pets[s.A].Pet)); break;
                case "dot": Selected = s.A; Draft.Pets[s.A].Colour = lib.Get(Draft.Pets[s.A].Pet).Colours[s.B].Id; break;
                case "pet": PickPet(s.A); break;
                case "same": Draft.SameSize = !Draft.SameSize; if (Draft.SameSize) Draft.SetSize(Selected, Draft.Pets[Selected].Size); break;
                case "auto": AutoStart = !AutoStart; break;
                case "start": if (Started != null) Started(); break;
            }
        }

        public void SetCount(int n) { Draft.Count = n; Selected = Math.Min(Selected, Draft.Count - 1); hover = null; Arrange(); }
        public void PickPet(int index)
        {
            PetChoice c = Draft.Pets[Selected];
            if (c.Pet != lib.Pets[index].Id) { c.Pet = lib.Pets[index].Id; c.Colour = lib.Pets[index].Colours[0].Id; }
            cursor = index; hover = null; Arrange();
        }
        public void Surprise()
        {
            List<int> left = new List<int>();
            for (int i = 0; i < Draft.Count; i++)
            {
                if (left.Count == 0) for (int k = 0; k < lib.Pets.Count; k++) left.Add(k);
                int at = rnd.Next(left.Count); PetArt a = lib.Pets[left[at]]; left.RemoveAt(at);
                Draft.Pets[i].Pet = a.Id; Draft.Pets[i].Colour = a.Colours[rnd.Next(a.Colours.Count)].Id;
            }
            cursor = lib.Pets.IndexOf(lib.Get(Draft.Pets[Selected].Pet)); Arrange(); ShowCursor(); Again();
        }

        // ---- the keyboard: Tab goes from group to group, the arrows inside a group, Space or Enter presses
        List<string> Stops()
        {
            List<string> l = new List<string> { "count:0" };
            if (Draft.Count > 1) l.Add("card:0");
            for (int i = 0; i < Draft.Count; i++) { l.Add("dot:" + i); l.Add("size:" + i); }
            l.Add("surprise:0"); l.Add("pet:0"); l.Add("same:0"); l.Add("auto:0"); l.Add("start:0");
            return l;
        }
        public string Focus { get { return focus; } }

        public void KeyDown(Key k)
        {
            keys = true;
            List<string> l = Stops(); int at = Math.Max(0, l.IndexOf(focus));
            if (k == Key.Next || k == Key.Back)
            {
                focus = l[(at + (k == Key.Next ? 1 : l.Count - 1)) % l.Count];
                if (focus == "pet:0") ShowCursor();
                Again(); return;
            }
            focus = l[at];
            string kind = focus.Substring(0, focus.IndexOf(':')); int n = int.Parse(focus.Substring(focus.IndexOf(':') + 1));
            int step = k == Key.Left || k == Key.Down ? -1 : k == Key.Right || k == Key.Up ? 1 : 0;
            if (kind == "count" && step != 0) SetCount(Draft.Count + step);
            else if (kind == "card" && step != 0) { Selected = (Selected + step + Draft.Count) % Draft.Count; cursor = lib.Pets.IndexOf(lib.Get(Draft.Pets[Selected].Pet)); }
            else if (kind == "size" && (step != 0 || k == Key.Home || k == Key.End)) { Selected = n; Draft.SetSize(n, k == Key.Home ? 1 : k == Key.End ? 8 : Draft.Pets[n].Size + step); }
            else if (kind == "dot" && step != 0)
            {
                Selected = n; List<PetColour> c = lib.Get(Draft.Pets[n].Pet).Colours;
                int i = c.IndexOf(lib.Get(Draft.Pets[n].Pet).Colour(Draft.Pets[n].Colour));
                Draft.Pets[n].Colour = c[(i + step + c.Count) % c.Count].Id;
            }
            else if (kind == "pet")
            {
                if (k == Key.Press) PickPet(cursor);
                else if (k == Key.Home) cursor = 0; else if (k == Key.End) cursor = lib.Pets.Count - 1;
                else if (k == Key.Left) cursor = Math.Max(0, cursor - 1); else if (k == Key.Right) cursor = Math.Min(lib.Pets.Count - 1, cursor + 1);
                else MoveCursor(k);
                ShowCursor();
            }
            else if (k == Key.Press) foreach (Spot s in spots) if (s.Kind == kind && kind != "count" && kind != "card" && kind != "size" && kind != "dot") { Press(s); break; }
            if (kind != "pet" && (k == Key.PageUp || k == Key.PageDown)) scroll = Clip(scroll + (k == Key.PageDown ? 1 : -1) * GridTall * 0.8f);
            Again();
        }

        Spot SpotOf(int pet) { foreach (Spot s in spots) if (s.Kind == "pet" && s.A == pet) return s; return null; }

        void MoveCursor(Key k)
        {
            Spot from = SpotOf(cursor), best = null; if (from == null) return;
            bool down = k == Key.Down || k == Key.PageDown; float want = (k == Key.PageDown || k == Key.PageUp ? 3 : 1) * (float)(CellH * z), least = float.MaxValue;
            foreach (Spot s in spots)
            {
                if (s.Kind != "pet") continue;
                float dy = (s.R.Y - from.R.Y) * (down ? 1 : -1);
                if (dy < 2) continue;
                float cost = Math.Abs(dy - want) * 4 + Math.Abs(s.R.X - from.R.X);
                if (cost < least) { least = cost; best = s; }
            }
            if (best != null) cursor = best.A;
        }

        void ShowCursor()
        {
            Spot s = SpotOf(cursor); if (s == null) return;
            float top = (float)(s.R.Y / z) - GridTop, low = top + CellH;
            if (top - HeadH < scroll) scroll = Clip(top - HeadH); else if (low > scroll + GridTall) scroll = Clip(low - GridTall + 4);
        }

        // ---- the pictures move
        /// <summary>Moves the pictures on; returns the areas that have to be drawn again.</summary>
        public List<Rectangle> Tick(double dt)
        {
            clock += dt;
            List<Rectangle> l = new List<Rectangle>();
            for (int i = 0; i < Draft.Count; i++) { RectangleF s = StageBase(i); l.Add(Rectangle.Ceiling(R(s.X, s.Y, s.Width, s.Height))); }
            l.Add(Rectangle.Ceiling(GridClip));
            return l;
        }

        /// <summary>The pet of a card shows what it can do; moves that are wider than room (in art pixels) are left out.</summary>
        static int PreviewFrame(PetArt a, double t, double room)
        {
            Anim[] show = { Anim.Sit, Anim.Blink, Anim.Sit, Anim.Idle2, Anim.Sit, Anim.Walk, Anim.Walk, Anim.Walk, Anim.Sit, Anim.Blink, Anim.Happy, Anim.Happy, Anim.Sit, Anim.Wash, Anim.Wash, Anim.Wash };
            double all = 0;
            for (int i = 0; i < show.Length; i++) foreach (int f in a.Clips[(int)show[i]].Frames) if (2 * Math.Max(a.Boxes[f].R - SitMiddle(a), SitMiddle(a) - a.Boxes[f].L) > room) { show[i] = Anim.Sit; break; }
            foreach (Anim s in show) all += Length(a, s);
            t %= all;
            foreach (Anim s in show) { double d = Length(a, s); if (t < d) return FrameAt(a, s, t); t -= d; }
            return FrameAt(a, Anim.Sit, 0);
        }
        /// <summary>The middle column of the sitting pet, tail included.</summary>
        static double SitMiddle(PetArt a) { Box b = a.Boxes[a.Clips[(int)Anim.Sit].Frames[0]]; return (b.L + b.R) / 2.0; }
        static double Length(PetArt a, Anim s) { return s == Anim.Sit ? 1100 : s == Anim.Blink ? 170 : a.Clips[(int)s].Length; }
        static int FrameAt(PetArt a, Anim s, double t) { Clip c = a.Clips[(int)s]; return c.Frames[(int)(t / c.Ms) % c.Frames.Length]; }
        static int ThumbFrame(PetArt a, double t, bool lively)
        {
            if (lively) return FrameAt(a, Anim.Happy, t);
            double idle = a.Clips[(int)Anim.Idle2].Length; t = (t + a.Id.GetHashCode() % 977 * 7 + 1e5) % (4200 + idle);
            return t < 2300 ? FrameAt(a, Anim.Sit, 0) : t < 2470 ? FrameAt(a, Anim.Blink, 0) : t < 2470 + idle ? FrameAt(a, Anim.Idle2, t - 2470) : FrameAt(a, Anim.Sit, 0);
        }

        Bitmap Picture(PetArt a, PetColour c, int frame)
        {
            string key = a.Id + "|" + c.Id + "|" + frame; Bitmap b;
            if (pictures.TryGetValue(key, out b)) return b;
            Raster r = new Raster(); Painter.Pet(r, a, c, frame, false, 1);
            return pictures[key] = r.ToBitmap();
        }
        Bitmap FoodPicture(PetArt a, PetColour c)
        {
            string key = a.Id + "|" + c.Id + "|food"; Bitmap b;
            if (pictures.TryGetValue(key, out b)) return b;
            Raster r = new Raster(); Painter.Food(r, lib.Fx, a, c, 1);
            return pictures[key] = r.ToBitmap();
        }

        static void Sharp(Graphics g, Bitmap b, float x, float y, int u)
        {
            GraphicsState s = g.Save();
            g.InterpolationMode = InterpolationMode.NearestNeighbor; g.PixelOffsetMode = PixelOffsetMode.Half; g.SmoothingMode = SmoothingMode.None;
            g.DrawImage(b, new Rectangle((int)Math.Round(x), (int)Math.Round(y), b.Width * u, b.Height * u));
            g.Restore(s);
        }

        // ---- drawing
        public void Paint(Graphics g, Rectangle clip)
        {
            g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = TextRenderingHint.ClearTypeGridFit;
            g.SmoothingMode = SmoothingMode.None;
            using (SolidBrush b = new SolidBrush(Colours.Back)) g.FillRectangle(b, clip);
            g.SmoothingMode = SmoothingMode.AntiAlias;
            if (clip.Y < P(Top) || clip.Bottom > P(Top + Tall))
            {
                Text(g, "How many pets?", title, Colours.Text, R(CardsX, 18, 170, 46), StringAlignment.Near);
                Text(g, "Click a card, then pick its pet on the right.", normal, Colours.Soft, R(452, 18, 290, 46), StringAlignment.Near);
                foreach (Spot s in spots)
                {
                    if (s.Kind == "count") Button(g, s, s.A.ToString(), title, Draft.Count == s.A);
                    if (s.Kind == "surprise") Button(g, s, "Surprise me", bold, false);
                    if (s.Kind == "same") Tick(g, s, "Same size for all", Draft.SameSize);
                    if (s.Kind == "auto") Tick(g, s, "Start with Windows", AutoStart);
                    if (s.Kind == "start") Button(g, s, "Start", title, true);
                }
                Text(g, "Right-click a pet for its menu.", small, Colours.Soft, R(CardsX + 400, 594, 320, 40), StringAlignment.Near);
            }
            for (int i = 0; i < Draft.Count; i++) { RectangleF c = CardBase(i); if (R(c.X, c.Y, c.Width, c.Height).IntersectsWith(clip)) Card(g, i); }
            if (R(GridX, Top, GridW, Tall).IntersectsWith(clip)) Grid(g);
        }

        public static void Text(Graphics g, string s, Font f, Color c, RectangleF r, StringAlignment how)
        {
            using (StringFormat sf = new StringFormat(StringFormatFlags.NoWrap) { Alignment = how, LineAlignment = StringAlignment.Center, Trimming = StringTrimming.EllipsisCharacter })
            using (SolidBrush b = new SolidBrush(c)) g.DrawString(s, f, b, r, sf);
        }

        public static GraphicsPath Round(RectangleF r, float d)
        {
            GraphicsPath p = new GraphicsPath(); d = Math.Min(d, Math.Min(r.Width, r.Height));
            p.AddArc(r.X, r.Y, d, d, 180, 90); p.AddArc(r.Right - d, r.Y, d, d, 270, 90); p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90); p.AddArc(r.X, r.Bottom - d, d, d, 90, 90); p.CloseFigure();
            return p;
        }
        void Panel(Graphics g, RectangleF r, double round, Color fill, Color line, double pen)
        {
            r.Inflate(-(float)(pen * z / 2), -(float)(pen * z / 2));
            using (GraphicsPath p = Round(r, (float)(round * 2 * z)))
            {
                using (SolidBrush b = new SolidBrush(fill)) g.FillPath(b, p);
                if (pen > 0) using (Pen n = new Pen(line, (float)(pen * z))) g.DrawPath(n, p);
            }
        }
        void Ring(Graphics g, string name, RectangleF r, double round)
        {
            if (!keys || focus != name) return;
            r.Inflate((float)(3 * z), (float)(3 * z));
            using (GraphicsPath p = Round(r, (float)((round + 3) * 2 * z))) using (Pen n = new Pen(Colours.Text, (float)(2 * z)) { DashStyle = DashStyle.Dot }) g.DrawPath(n, p);
        }

        void Button(Graphics g, Spot s, string text, Font f, bool strong)
        {
            bool h = hover == s;
            Panel(g, s.R, 10, strong ? h ? Mix(Colours.Accent, Colours.Text, 0.12) : Colours.Accent : h ? Colours.Hover : Colours.Button, strong ? Colours.Accent : Colours.Line, 1);
            Text(g, text, f, strong ? Colours.OnAccent : Colours.Text, s.R, StringAlignment.Center);
            if (s.Kind != "count" || s.A == Draft.Count) Ring(g, s.Kind + ":0", s.R, 10);
        }
        static Color Mix(Color a, Color b, double k) { return Color.FromArgb(255, (int)(a.R + (b.R - a.R) * k), (int)(a.G + (b.G - a.G) * k), (int)(a.B + (b.B - a.B) * k)); }

        void Tick(Graphics g, Spot s, string text, bool on)
        {
            RectangleF b = new RectangleF(s.R.X + P(4), s.R.Y + (s.R.Height - P(22)) / 2, P(22), P(22));
            Panel(g, b, 5, on ? Colours.Accent : hover == s ? Colours.Hover : Colours.Button, on ? Colours.Accent : Colours.Soft, 1.4);
            if (on) using (Pen n = new Pen(Colours.OnAccent, (float)(2.6 * z)) { StartCap = LineCap.Round, EndCap = LineCap.Round, LineJoin = LineJoin.Round })
                    g.DrawLines(n, new[] { new PointF(b.X + b.Width * 0.24f, b.Y + b.Height * 0.52f), new PointF(b.X + b.Width * 0.43f, b.Y + b.Height * 0.71f), new PointF(b.X + b.Width * 0.77f, b.Y + b.Height * 0.31f) });
            Text(g, text, normal, Colours.Text, new RectangleF(b.Right + P(8), s.R.Y, s.R.Right - b.Right - P(8), s.R.Height), StringAlignment.Near);
            Ring(g, s.Kind + ":0", s.R, 6);
        }

        void Card(Graphics g, int i)
        {
            PetChoice c = Draft.Pets[i]; PetArt a = lib.Get(c.Pet); PetColour col = a.Colour(c.Colour);
            RectangleF b = CardBase(i), r = R(b.X, b.Y, b.Width, b.Height), sb = StageBase(i), s = R(sb.X, sb.Y, sb.Width, sb.Height);
            bool on = Selected == i && Draft.Count > 1;
            Panel(g, r, 14, Colours.Panel, on ? Colours.Accent : Colours.Line, on ? 2.5 : 1);
            if (Selected == i) Ring(g, "card:0", r, 14);

            // The pet, at the size it will have on the desktop.
            GraphicsState keep = g.Save();
            using (GraphicsPath p = Round(s, (float)(20 * z)))
            {
                using (SolidBrush q = new SolidBrush(Colours.Stage)) g.FillPath(q, p);
                g.SetClip(p, CombineMode.Intersect);
                float ground = s.Bottom - P(26);
                using (SolidBrush q = new SolidBrush(Colours.StageLow)) g.FillRectangle(q, s.X, ground, s.Width, s.Bottom - ground);
                int u = c.Size;
                Sharp(g, Picture(a, col, PreviewFrame(a, clock + i * 1700, s.Width / u + 1)), s.X + s.Width / 2 - (float)SitMiddle(a) * u, ground + P(3) - (a.Ground + 1) * u, u);
            }
            g.Restore(keep);

            SizeF n = g.MeasureString(a.Title, big);
            Bitmap food = FoodPicture(a, col); int fu = Math.Max(1, (int)Math.Round(1.7 * z));
            Text(g, a.Title, big, Colours.Text, R(b.X, b.Y + 272, b.Width, 30), StringAlignment.Center);
            string eats = a.Food >= 0 ? "Food: " + a.FoodTitle.ToLowerInvariant() : "Food: little hearts";
            SizeF e = g.MeasureString(eats, small);
            float w = e.Width + food.Width * fu + P(6), x = r.X + (r.Width - w) / 2, my = (float)((b.Y + 318) * z);
            Sharp(g, food, x, my - food.Height * fu / 2f, fu);
            Text(g, eats, small, Colours.Soft, new RectangleF(x + food.Width * fu + P(6), my - P(14), e.Width + P(4), P(28)), StringAlignment.Near);

            foreach (Spot d in spots)
            {
                if (d.Kind != "dot" || d.A != i) continue;
                PetColour k = a.Colours[d.B]; RectangleF q = d.R; q.Inflate(-P(6), -P(6));
                using (SolidBrush f = new SolidBrush(Color.FromArgb(unchecked((int)0xff000000 | k.Dot)))) g.FillEllipse(f, q);
                using (Pen o = new Pen(Colours.Soft, (float)z)) g.DrawEllipse(o, q);
                if (k == col) { q.Inflate(P(4), P(4)); using (Pen o = new Pen(Colours.Accent, (float)(2.4 * z))) g.DrawEllipse(o, q); Ring(g, "dot:" + i, d.R, 18); }
                else if (hover == d) { q.Inflate(P(3), P(3)); using (Pen o = new Pen(Colours.Line, (float)(2 * z))) g.DrawEllipse(o, q); }
            }
            Text(g, col.Title, small, Colours.Soft, R(b.X, b.Y + 387, b.Width, 20), StringAlignment.Center);

            // The size: eight steps, a small paw print of dots from small to big.
            RectangleF t = TrackBase(i);
            Text(g, "Size " + c.Size, bold, Colours.Text, R(t.X - 6, t.Y - 40, 80, 24), StringAlignment.Near);
            Text(g, c.Size == 1 ? "smallest" : c.Size == 8 ? "biggest" : "", small, Colours.Soft, R(t.Right - 74, t.Y - 40, 80, 24), StringAlignment.Far);
            RectangleF tr = R(t.X, t.Y, t.Width, t.Height); float at = tr.X + tr.Width * (c.Size - 1) / 7f;
            Panel(g, tr, 3, Colours.Line, Colours.Line, 0);
            Panel(g, new RectangleF(tr.X, tr.Y, Math.Max(tr.Height, at - tr.X), tr.Height), 3, Colours.Accent, Colours.Accent, 0);
            for (int k = 0; k < 8; k++)
            {
                float d = (float)((3 + k * 0.8) * z), cx = tr.X + tr.Width * k / 7f;
                using (SolidBrush f = new SolidBrush(k < c.Size ? Colours.Accent : Colours.Soft)) g.FillEllipse(f, cx - d / 2, tr.Bottom + P(9) - d / 2 + P(3), d, d);
            }
            float big2 = (float)(20 * z); RectangleF knob = new RectangleF(at - big2 / 2, tr.Y + tr.Height / 2 - big2 / 2, big2, big2);
            using (SolidBrush f = new SolidBrush(Colours.Accent)) g.FillEllipse(f, knob);
            knob.Inflate(-P(5), -P(5)); using (SolidBrush f = new SolidBrush(Colours.Panel)) g.FillEllipse(f, knob);
            Ring(g, "size:" + i, R(t.X - 12, t.Y - 12, t.Width + 24, 34), 8);
        }

        RectangleF BarThumb()
        {
            if (gridTall <= GridTall) return RectangleF.Empty;
            double h = Math.Max(30, GridTall * GridTall / gridTall), y = GridTop + (GridTall - h) * scroll / (gridTall - GridTall);
            return R(GridX + GridW - 9, y, 5, h);
        }

        void Grid(Graphics g)
        {
            Panel(g, R(GridX, Top, GridW, Tall), 14, Colours.Panel, Colours.Line, 1);
            Text(g, Draft.Count > 1 ? "All pets, for card " + (Selected + 1) : "All pets", bold, Colours.Text, R(GridX + 12, Top + 6, 260, 30), StringAlignment.Near);
            Text(g, lib.Pets.Count + " pets", small, Colours.Soft, R(GridX + GridW - 112, Top + 6, 100, 30), StringAlignment.Far);
            GraphicsState keep = g.Save();
            g.SetClip(GridClip, CombineMode.Intersect);
            string mine = lib.Get(Draft.Pets[Selected].Pet).Id;
            int u = Math.Max(1, (int)(2 * z + 0.15));
            foreach (Spot s in spots)
            {
                if (!InGrid(s)) continue;
                RectangleF r = Place(s);
                if (!r.IntersectsWith(GridClip)) continue;
                PetArt a = lib.Pets[s.A];
                if (s.Kind == "group") { Text(g, a.Group, small, Colours.Soft, r, StringAlignment.Near); continue; }
                bool on = a.Id == mine;
                if (on || hover == s) Panel(g, r, 10, on ? Colours.Pick : Colours.Hover, Colours.Accent, on ? 1.6 : 0);
                float feet = r.Y + r.Height - P(24);
                PetColour col = on ? a.Colour(Draft.Pets[Selected].Colour) : a.Colours[0];
                Sharp(g, Picture(a, col, ThumbFrame(a, clock, hover == s)), r.X + r.Width / 2 - 21.5f * u, feet - (a.Ground + 1) * u, u);
                Bitmap food = FoodPicture(a, col); int fu = Math.Max(1, (int)(z + 0.5));
                float room = r.Width - food.Width * fu - P(6), w = Math.Min(room, g.MeasureString(a.Title, small).Width + 1), x = r.X + (r.Width - w - food.Width * fu - P(1)) / 2;
                Text(g, a.Title, small, Colours.Text, new RectangleF(x, feet, w, P(22)), StringAlignment.Near);
                Sharp(g, food, x + w + P(1), feet + P(11) - food.Height * fu / 2f, fu);
                if (s.A == cursor) { RectangleF q = r; q.Inflate(-P(4), -P(4)); Ring(g, "pet:0", q, 8); }
            }
            g.Restore(keep);
            RectangleF bar = BarThumb();
            if (!bar.IsEmpty) Panel(g, bar, 2.5, Colours.Soft, Colours.Soft, 0);
        }

        void FreeFonts() { foreach (Font f in new[] { title, big, normal, small, bold }) if (f != null) f.Dispose(); }
        public void Dispose() { FreeFonts(); foreach (Bitmap b in pictures.Values) b.Dispose(); pictures.Clear(); }
    }
}
