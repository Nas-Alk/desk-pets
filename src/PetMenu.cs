// The small floating menu "Pets": who, and what they should do. PetMenu knows and draws it without any window, so the
// self-test can use it; PetMenuWindow shows it. Lengths in the layout are for 100% scaling; z = the screen pixels of one of them.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Drawing.Text;

namespace DeskPets
{
    sealed class PetMenu
    {
        public const int BaseW = 310, BaseH = 230, PillW = 100, PillH = 38;

        /// <summary>One thing that can be clicked.</summary>
        public sealed class Spot { public string Id, Text; public int Who; public Do Do; public RectangleF R; }

        readonly Settings set;
        readonly HideGate gate;
        Troupe troupe;
        public int Target = -1;                                   // the chosen pet, or -1 for all
        public bool Open = true;
        public string Hover, Down;                                // the Id of the spot under the mouse, and of the pressed one
        public event Action<Do, Pet> Order;
        public event Action Changed;                              // something to remember between runs

        public PetMenu(Settings settings, HideGate hideGate) { set = settings; gate = hideGate; }

        public Troupe Troupe { get { return troupe; } set { troupe = value; Target = -1; Hover = Down = null; } }
        public bool Small { get { return set.MenuSmall; } }
        /// <summary>The same rule as for the pets: gone while a Remote Desktop or a full-screen program is visible. Hidden by the user: it stays, to bring them back.</summary>
        public bool Showing { get { return Open && troupe != null && !gate.ByRule; } }
        public Pet Only { get { return troupe == null || Target < 0 || Target >= troupe.Pets.Count ? null : troupe.Pets[Target]; } }
        public bool Hidden(Pet p) { return gate.ByUser || p.Mind.Away; }
        static bool Asleep(Pet p) { return p.Mind.Sleeping || p.Mind.SleepOrdered; }

        /// <summary>Does this action make sense for the chosen pets now?</summary>
        public bool Can(Do d)
        {
            if (d == Do.Chooser || d == Do.Quit) return true;
            if (troupe == null) return false;
            foreach (Pet p in troupe.Who(Only))
                if (d == Do.Sleep ? !Asleep(p) : d == Do.Wake ? Asleep(p) : d == Do.PetHide ? !Hidden(p) : d == Do.PetShow ? Hidden(p) : true) return true;
            return false;
        }

        string NameOf(int i)
        {
            int same = 1;
            for (int k = 0; k < i; k++) if (troupe.Pets[k].Art == troupe.Pets[i].Art) same++;
            return troupe.Pets[i].Art.Title + (same > 1 ? " " + same : "");
        }

        static readonly Do[] Deeds = { Do.Feed, Do.Play, Do.Fly, Do.Come, Do.Sleep, Do.Wake, Do.PetHide, Do.PetShow };
        static readonly string[] DeedNames = { "Feed", "Play", "Fly", "Come here", "Sleep", "Wake", "Hide", "Show" };

        public List<Spot> Spots()
        {
            List<Spot> l = new List<Spot>();
            if (Small) { l.Add(new Spot { Id = "title", R = new RectangleF(0, 0, PillW, PillH) }); return l; }
            l.Add(new Spot { Id = "title", R = new RectangleF(0, 0, BaseW - 68, 34) });
            l.Add(new Spot { Id = "shrink", R = new RectangleF(BaseW - 68, 3, 30, 28) });
            l.Add(new Spot { Id = "close", R = new RectangleF(BaseW - 36, 3, 30, 28) });
            for (int i = 0; troupe != null && i <= troupe.Pets.Count; i++)
            {
                bool all = i == troupe.Pets.Count;
                l.Add(new Spot { Id = all ? "all" : "pet" + i, Who = all ? -1 : i, Text = all ? "All" : NameOf(i), R = new RectangleF(10 + i * 74, 38, 68, 68) });
            }
            for (int i = 0; i < Deeds.Length; i++) l.Add(new Spot { Id = "do", Do = Deeds[i], Text = DeedNames[i], R = new RectangleF(10 + i % 4 * 74, 114 + i / 4 * 38, 68, 32) });
            l.Add(new Spot { Id = "do", Do = Do.Chooser, Text = "Settings", R = new RectangleF(10, 195, 142, 25) });
            l.Add(new Spot { Id = "do", Do = Do.Quit, Text = "Put them away", R = new RectangleF(158, 195, 142, 25) });
            foreach (Spot s in l) if (s.Id == "do") s.Id += s.Do;
            return l;
        }

        /// <summary>What is at this place; null: only the background.</summary>
        public Spot At(double x, double y) { foreach (Spot s in Spots()) if (s.R.Contains((float)x, (float)y)) return s; return null; }
        public Spot ById(string id) { foreach (Spot s in Spots()) if (s.Id == id) return s; return null; }

        int? turned;                                              // when it was made small or big
        /// <summary>A click at a time in milliseconds. The second half of a double click does nothing: another button, "Put them away" too, may lie under the mouse now.</summary>
        public void Click(Spot s, int time)
        {
            if (s == null || turned.HasValue && unchecked((uint)(time - turned.Value)) <= System.Windows.Forms.SystemInformation.DoubleClickTime) return;
            if (s.Id == "title" || s.Id == "shrink") turned = time;
            Click(s);
        }

        public void Click(Spot s)
        {
            if (s == null) return;
            if (s.Id == "title" || s.Id == "shrink") { set.MenuSmall = !set.MenuSmall; Hover = null; Tell(); }
            else if (s.Id == "close") Open = false;
            else if (s.Id.StartsWith("do")) { if (Can(s.Do) && Order != null) Order(s.Do, Only); }
            else Target = s.Who;
        }
        void Tell() { if (Changed != null) Changed(); }

        /// <summary>"Show the menu": there, and big.</summary>
        public void ShowBig() { Open = true; if (set.MenuSmall) { set.MenuSmall = false; Tell(); } }
        public void PutAt(Point p) { set.MenuAt = p; Tell(); }

        public string Tip(Spot s)
        {
            if (Small) return "Click: open the menu.  Drag: move it";
            if (s.Id == "title") return "Click: make it small.  Drag: move it";
            if (s.Id == "shrink") return "Make it small";
            if (s.Id == "close") return "Close. Back again: right-click a pet or the icon near the clock, \"Show the menu\"";
            if (s.Id == "all") return "The buttons work for all pets";
            if (s.Id.StartsWith("pet")) { Pet p = troupe.Pets[s.Who]; return "The buttons work for " + s.Text + " only" + (Hidden(p) ? " (hidden now)" : Asleep(p) ? " (asleep now)" : ""); }
            bool can = Can(s.Do);
            switch (s.Do)
            {
                case Do.Feed: return "Gives food";
                case Do.Play: return "Runs and jumps after your mouse for a few seconds";
                case Do.Fly: return "Flies a round over the screen";
                case Do.Come: return "Comes to this menu";
                case Do.Sleep: return can ? "Sleeps until you wake it" : "Already asleep";
                case Do.Wake: return can ? "Wakes up" : "Nobody is asleep";
                case Do.PetHide: return can ? "Off the screen until you want it back" : "Already hidden";
                case Do.PetShow: return can ? "Back on the screen" : "Nobody is hidden";
                case Do.Chooser: return "Other pets, colours and sizes";
                default: return "Closes Desk Pets. Start the program again to get them back";
            }
        }

        // ---- the place
        public static Size SizeOf(bool small, double z) { return new Size((int)Math.Round((small ? PillW : BaseW) * z), (int)Math.Round((small ? PillH : BaseH) * z)); }

        /// <summary>Where it goes: the remembered place, but always whole on a screen that is there. The remembered place itself stays.</summary>
        public Box Place(World w, out double z)
        {
            ScreenInfo s = set.MenuAt.HasValue ? w.At(set.MenuAt.Value.X + 20, set.MenuAt.Value.Y + 10) : w.Main;
            z = s.Scale; Size n = SizeOf(Small, z); Box k = s.Work;
            Point p = set.MenuAt ?? new Point(k.R - (int)((BaseW + 16) * z), k.T + (int)((k.H - BaseH * z) / 2));
            int x = Math.Max(k.L, Math.Min(k.R - n.Width, p.X)), y = Math.Max(k.T, Math.Min(k.B - n.Height, p.Y));
            return new Box(x, y, x + n.Width, y + n.Height);
        }

        /// <summary>Where "Come here" goes: under the menu, or beside it when the menu itself is down there.</summary>
        public Point ComeTo(World w)
        {
            double z, wide = 0, tall = 0; Box b = Place(w, out z);
            ScreenInfo s = w.At((b.L + b.R) / 2, b.T + 1);
            foreach (Pet p in troupe.Who(Only)) { wide += p.Art.Half * p.Mind.U * 1.6; tall = Math.Max(tall, p.Art.Tall * p.Mind.U); }
            double x = b.B < s.Floor - tall ? (b.L + b.R) / 2 : b.L - s.Work.L > s.Work.R - b.R ? b.L - wide / 2 : b.R + wide / 2;
            return new Point((int)Math.Max(s.Work.L + 1, Math.Min(s.Work.R - 1, x)), b.T + 1);      // never on the next screen
        }

        // ---- drawing, in the program's dark colours
        /// <summary>Changes when the picture has to be drawn again.</summary>
        public string Key(double z)
        {
            string k = z + "|" + Small + "|" + Target + "|" + Hover + "|" + Down;
            foreach (Pet p in troupe.Pets) k += "|" + p.Art.Id + p.Colour.Id + (Hidden(p) ? "h" : "") + (Asleep(p) ? "z" : "");
            return k;
        }

        static RectangleF Z(RectangleF r, double z) { return new RectangleF((float)(r.X * z), (float)(r.Y * z), (float)(r.Width * z), (float)(r.Height * z)); }
        static void Fill(Graphics g, RectangleF r, double round, Color fill, Color line, double pen)
        {
            r.Inflate(-(float)pen / 2, -(float)pen / 2);
            using (GraphicsPath p = ChooserView.Round(r, (float)round * 2)) using (SolidBrush b = new SolidBrush(fill)) using (Pen n = new Pen(line, (float)pen)) { g.FillPath(b, p); g.DrawPath(n, p); }
        }
        static Font F(string name, double size, double z) { return new Font(name, (float)(size * z), GraphicsUnit.Pixel); }

        /// <summary>A pet as big as fits, in whole blocks; face: only its upper part.</summary>
        static void Draw(Graphics g, Pet p, RectangleF r, bool asleep, bool face)
        {
            int frame = p.Art.Clips[(int)(asleep && !face ? Anim.Sleep : Anim.Sit)].Frames[0]; Box b = p.Art.Boxes[frame];
            if (face) b.B = b.T + Math.Min(b.H, 19);
            int u = Math.Max(1, (int)Math.Min(r.Width / b.W, r.Height / b.H));
            Raster k = new Raster(); Painter.Pet(k, p.Art, p.Colour, frame, false, 1);
            GraphicsState s = g.Save();
            g.SetClip(r); g.InterpolationMode = InterpolationMode.NearestNeighbor; g.PixelOffsetMode = PixelOffsetMode.Half; g.SmoothingMode = SmoothingMode.None;
            using (Bitmap m = k.ToBitmap()) g.DrawImage(m, new Rectangle((int)(r.X + (r.Width - b.W * u) / 2), (int)(r.Bottom - b.H * u), b.W * u, b.H * u), new Rectangle(b.L, b.T, b.W, b.H), GraphicsUnit.Pixel);
            g.Restore(s);
        }

        public Bitmap Picture(double z)
        {
            Look l = Look.Dark; Size n = SizeOf(Small, z);
            Bitmap bmp = new Bitmap(n.Width, n.Height, PixelFormat.Format32bppPArgb);
            using (Graphics g = Graphics.FromImage(bmp))
            using (Font bold = F("Segoe UI Semibold", 14, z)) using (Font normal = F("Segoe UI", 12.5, z)) using (Font small = F("Segoe UI", 11.5, z))
            {
                g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
                Fill(g, new RectangleF(0, 0, n.Width, n.Height), (Small ? 18 : 10) * z, Small && Hover != null ? l.Hover : l.Back, l.Line, Math.Max(1, z));
                Pet face = Only ?? troupe.Pets[0];
                Draw(g, face, Z(new RectangleF(10, 5, 28, Small ? 27 : 26), z), false, true);
                ChooserView.Text(g, "Pets", bold, l.Text, Z(new RectangleF(44, 0, 50, Small ? PillH : 34), z), StringAlignment.Near);
                if (Small) return bmp;
                foreach (Spot s in Spots())
                {
                    RectangleF r = Z(s.R, z); bool on = Hover == s.Id, press = on && Down == s.Id;
                    if (s.Id == "title") continue;
                    if (s.Id == "shrink" || s.Id == "close")
                    {
                        if (on) Fill(g, r, 6 * z, l.Hover, l.Hover, 1);
                        float mx = r.X + r.Width / 2, my = r.Y + r.Height / 2, d = (float)(5 * z);
                        using (Pen p = new Pen(l.Text, (float)(1.6 * z)))
                            if (s.Id == "shrink") g.DrawLine(p, mx - d, my, mx + d, my); else { g.DrawLine(p, mx - d, my - d, mx + d, my + d); g.DrawLine(p, mx - d, my + d, mx + d, my - d); }
                        continue;
                    }
                    if (s.Id.StartsWith("do"))
                    {
                        bool can = Can(s.Do), low = s.Do == Do.Chooser || s.Do == Do.Quit;
                        Fill(g, r, 7 * z, !can || low && !on ? l.Back : press ? l.Pick : on ? l.Hover : l.Button, can ? l.Line : l.Button, Math.Max(1, z));
                        ChooserView.Text(g, s.Text, low ? small : normal, !can ? l.Line : low ? l.Soft : l.Text, r, StringAlignment.Center);
                        continue;
                    }
                    bool chosen = Target == s.Who, grey = s.Who >= 0 && Hidden(troupe.Pets[s.Who]);
                    Color back = chosen ? l.Pick : on ? l.Hover : l.Panel;
                    Fill(g, r, 9 * z, back, chosen ? l.Accent : l.Line, (chosen ? 2 : 1) * Math.Max(1, z));
                    RectangleF pic = Z(new RectangleF(s.R.X + 5, s.R.Y + 5, s.R.Width - 10, 42), z);
                    if (s.Who >= 0) Draw(g, troupe.Pets[s.Who], pic, Asleep(troupe.Pets[s.Who]), false);
                    else
                    {
                        float w = pic.Width / troupe.Pets.Count;      // everybody, small and side by side
                        for (int i = 0; i < troupe.Pets.Count; i++) Draw(g, troupe.Pets[i], new RectangleF(pic.X + i * w, pic.Y, w, pic.Height), false, true);
                    }
                    if (grey) using (SolidBrush b = new SolidBrush(Color.FromArgb(175, back))) g.FillRectangle(b, pic);
                    ChooserView.Text(g, s.Text, small, grey ? l.Soft : l.Text, Z(new RectangleF(s.R.X + 2, s.R.Y + 48, s.R.Width - 4, 18), z), StringAlignment.Center);
                }
            }
            return bmp;
        }

        public static Bitmap TipPicture(string text, double z)
        {
            using (Font f = F("Segoe UI", 12.5, z))
            {
                SizeF n; using (Bitmap one = new Bitmap(1, 1)) using (Graphics g = Graphics.FromImage(one)) n = g.MeasureString(text, f);
                Bitmap b = new Bitmap((int)(n.Width + 16 * z), (int)(n.Height + 10 * z), PixelFormat.Format32bppPArgb);
                using (Graphics g = Graphics.FromImage(b))
                {
                    g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
                    RectangleF r = new RectangleF(0, 0, b.Width, b.Height);
                    Fill(g, r, 5 * z, Look.Dark.Button, Look.Dark.Line, Math.Max(1, z)); ChooserView.Text(g, text, f, Look.Dark.Text, r, StringAlignment.Center);
                }
                return b;
            }
        }
    }

    /// <summary>The menu on the screen: the same kind of window as a pet, so it never takes the keyboard and is not in the taskbar.</summary>
    sealed class PetMenuWindow : IDisposable
    {
        const int Rest = 500;                                     // the mouse rests this long before the short explanation comes
        readonly PetMenu view;
        readonly LayeredWindow win, tip;
        World world;
        string key, tipFor;
        Box at; double z = 1;
        bool pressed, dragging;
        Native.POINT start, from;
        int since;

        public PetMenuWindow(PetMenu menu) { Ui.Check(); view = menu; win = new LayeredWindow(false); tip = new LayeredWindow(true); win.Mouse += OnMouse; }

        /// <summary>Shows it as it should be now, or hides it.</summary>
        public void Refresh(World w)
        {
            world = w;
            if (!view.Showing || w.Screens.Count == 0) { Hide(); return; }
            if (view.Hover != null && !win.UnderMouse()) view.Hover = null;
            at = view.Place(w, out z);
            string k = view.Key(z); Point p = new Point(at.L, at.T);
            if (k != key || !win.Shown) { key = k; using (Bitmap b = view.Picture(z)) win.Show(Painter.FromBitmap(b), p); } else win.MoveTo(p);
            ShowTip();
        }

        void ShowTip()
        {
            PetMenu.Spot s = view.Hover == null || pressed ? null : view.ById(view.Hover);
            if (s == null || unchecked(Environment.TickCount - since) < Rest) { tip.Hide(); tipFor = null; return; }
            string text = view.Tip(s);
            if (text == tipFor && tip.Shown) return;
            tipFor = text;
            using (Bitmap b = PetMenu.TipPicture(text, z))
            {
                Box k = world.At(at.L + 20, at.T + 10).Work; int gap = (int)(5 * z);
                int x = Math.Max(k.L, Math.Min(k.R - b.Width, at.L + (int)(s.R.X * z))), y = at.B + gap + b.Height <= k.B ? at.B + gap : at.T - gap - b.Height;
                tip.Show(Painter.FromBitmap(b), new Point(x, y));
            }
        }

        void OnMouse(Mouse m, int n)
        {
            Native.POINT p; Native.GetCursorPos(out p);
            PetMenu.Spot s = m == Mouse.Leave ? null : view.At((p.X - at.L) / z, (p.Y - at.T) / z);
            string id = s == null ? null : s.Id;
            if (id != view.Hover) { view.Hover = id; since = Environment.TickCount; }
            switch (m)
            {
                case Mouse.Down: pressed = true; view.Down = id; start = p; from = new Native.POINT(at.L, at.T); break;
                case Mouse.Move:
                    if (pressed && !dragging && (view.Down == "title" || view.Down == null) && Math.Abs(p.X - start.X) + Math.Abs(p.Y - start.Y) > 6 * z) dragging = true;
                    if (dragging) view.PutAt(new Point(from.X + p.X - start.X, from.Y + p.Y - start.Y));
                    break;
                case Mouse.Up:
                    bool click = pressed && !dragging && id != null && id == view.Down;
                    LetGo();
                    if (click) view.Click(s, Environment.TickCount);
                    break;
                case Mouse.Lost: LetGo(); break;
            }
            Refresh(world);
        }

        void LetGo() { if (dragging) view.PutAt(new Point(at.L, at.T)); pressed = dragging = false; view.Down = null; }

        public void Raise() { win.Raise(); tip.Raise(); }
        public Point ComeTo() { return view.ComeTo(world); }
        void Hide() { if (pressed) { LetGo(); Native.ReleaseCapture(); } view.Hover = null; tip.Hide(); win.Hide(); }
        public void Dispose() { win.Dispose(); tip.Dispose(); }
    }
}
