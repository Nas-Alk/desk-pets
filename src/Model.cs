// What the program knows about the desktop: screens, open windows, and the rules made from them.
// Nothing here talks to Windows, so the self-test can use the very same rules on a pretend desktop.
using System;
using System.Collections.Generic;

namespace DeskPets
{
    /// <summary>A rectangle in screen pixels; right and bottom are just outside it.</summary>
    struct Box
    {
        public int L, T, R, B;
        public Box(int l, int t, int r, int b) { L = l; T = t; R = r; B = b; }
        public int W { get { return R - L; } }
        public int H { get { return B - T; } }
        public bool Empty { get { return R <= L || B <= T; } }
        public bool Has(double x, double y) { return x >= L && x < R && y >= T && y < B; }
        public Box Cut(Box o) { return new Box(Math.Max(L, o.L), Math.Max(T, o.T), Math.Min(R, o.R), Math.Min(B, o.B)); }
        public bool Covers(Box o) { return L <= o.L && T <= o.T && R >= o.R && B >= o.B; }
        public bool Same(Box o) { return L == o.L && T == o.T && R == o.R && B == o.B; }
        public override string ToString() { return L + "," + T + "-" + R + "," + B; }

        /// <summary>What is left of the boxes in the list when o lies over them.</summary>
        public static List<Box> Without(List<Box> from, Box o)
        {
            List<Box> left = new List<Box>();
            foreach (Box b in from)
            {
                Box c = b.Cut(o);
                if (c.Empty) { left.Add(b); continue; }
                if (c.T > b.T) left.Add(new Box(b.L, b.T, b.R, c.T));
                if (c.B < b.B) left.Add(new Box(b.L, c.B, b.R, b.B));
                if (c.L > b.L) left.Add(new Box(b.L, c.T, c.L, c.B));
                if (c.R < b.R) left.Add(new Box(c.R, c.T, b.R, c.B));
            }
            return left;
        }
    }

    sealed class ScreenInfo
    {
        public string Name = "";
        public Box Bounds;             // the whole screen
        public Box Work;               // without the taskbar
        public double Scale = 1;       // 1 = 100%
        public bool Primary;
        public int Floor;              // where feet stand: the top of the taskbar, or the lower edge of the screen
    }

    sealed class WinInfo
    {
        public long Id;
        public Box Rect;
        public string Class = "";
        public string Process = "";    // file name without .exe, small letters
        public bool Visible = true, Minimised, Cloaked, Layered, ClickThrough, Tool, NoActivate, Caption = true, Zoomed, NoBitmap;
        public bool Shown { get { return Visible && !Minimised && !Cloaked && !Rect.Empty; } }
        /// <summary>Does it really hide what is behind it? When in doubt: no, so the pets rather stay away.</summary>
        public bool Opaque { get { return Shown && !Layered && !ClickThrough && !(NoBitmap && !Caption); } }
    }

    /// <summary>One look at the desktop. Windows: the one in front first.</summary>
    sealed class DeskState
    {
        public List<ScreenInfo> Screens = new List<ScreenInfo>();
        public List<WinInfo> Windows = new List<WinInfo>();
        public List<Box> Bars = new List<Box>();      // taskbars
        public long Foreground;
        public bool FullScreenNotice;                 // Windows itself says: a full-screen program or a presentation is running
        public bool Failed;                           // the desktop could not be read
    }

    /// <summary>The visible part of a window's top edge.</summary>
    sealed class Ledge
    {
        public long Id;
        public int X0, X1, Y;
    }

    /// <summary>What the pets see of the desktop.</summary>
    sealed class World
    {
        public List<ScreenInfo> Screens = new List<ScreenInfo>();
        public List<Ledge> Ledges = new List<Ledge>();

        public ScreenInfo ByName(string name)
        {
            foreach (ScreenInfo s in Screens) if (s.Name == name) return s;
            return null;
        }

        public ScreenInfo At(double x, double y)
        {
            ScreenInfo best = null; double least = double.MaxValue;
            foreach (ScreenInfo s in Screens)
            {
                double dx = Math.Max(Math.Max(s.Bounds.L - x, x - s.Bounds.R), 0), dy = Math.Max(Math.Max(s.Bounds.T - y, y - s.Bounds.B), 0), d = dx * dx + dy * dy;
                if (d < least) { least = d; best = s; }
            }
            return best;
        }

        public ScreenInfo Main
        {
            get { foreach (ScreenInfo s in Screens) if (s.Primary) return s; return Screens.Count > 0 ? Screens[0] : null; }
        }
    }

    static class DeskRules
    {
        static readonly string[] ShellClasses = { "Progman", "WorkerW", "Shell_TrayWnd", "Shell_SecondaryTrayWnd", "XamlExplorerHostIslandWindow", "MultitaskingViewFrame", "ForegroundStaging" };
        static readonly string[] ShellPrograms = { "startmenuexperiencehost", "searchhost", "searchapp", "shellexperiencehost", "textinputhost" };

        static bool Shell(WinInfo w)
        {
            return Array.IndexOf(ShellClasses, w.Class) >= 0 || Array.IndexOf(ShellPrograms, w.Process) >= 0;
        }

        static bool Taskbar(WinInfo w) { return w.Class == "Shell_TrayWnd" || w.Class == "Shell_SecondaryTrayWnd"; }
        /// <summary>Does it hide what is behind it? Windows' own helper windows can be there without being seen, so only the taskbar of them counts.</summary>
        static bool Covers(WinInfo w) { return w.Opaque && (Taskbar(w) || !Shell(w)); }

        public static bool IsRemote(WinInfo w)
        {
            return w.Class == "TscShellContainerClass" || w.Process == "mstsc" || w.Process == "msrdc";
        }

        /// <summary>Why the pets must hide now, or null. The Remote Desktop comes first: it is the reason that matters.</summary>
        public static string HideReason(DeskState d)
        {
            if (d.Failed || d.Screens.Count == 0) return "the screen cannot be read now";
            if (RemoteVisible(d)) return "a Remote Desktop window is visible";
            if (d.FullScreenNotice || FullScreen(d)) return "a full-screen program is visible";
            return null;
        }

        /// <summary>Is any part of a Remote Desktop window to be seen on a screen?</summary>
        public static bool RemoteVisible(DeskState d)
        {
            for (int i = 0; i < d.Windows.Count; i++)
            {
                WinInfo w = d.Windows[i];
                if (!w.Shown || !IsRemote(w)) continue;
                List<Box> seen = new List<Box>();
                foreach (ScreenInfo s in d.Screens) { Box c = w.Rect.Cut(s.Bounds); if (!c.Empty) seen.Add(c); }
                for (int k = 0; k < i && seen.Count > 0; k++)
                    if (Covers(d.Windows[k]) && !IsRemote(d.Windows[k])) seen = Box.Without(seen, d.Windows[k].Rect);
                if (seen.Count > 0) return true;
            }
            return false;
        }

        static bool FillsScreen(DeskState d, WinInfo w, ScreenInfo s)
        {
            if (!w.Shown || Shell(w) || w.ClickThrough || w.Tool || !w.Rect.Covers(s.Bounds)) return false;
            return !(w.Zoomed && w.Caption && s.Work.Same(s.Bounds));      // with a hidden taskbar an ordinary maximised window is as big as the screen
        }

        /// <summary>Is any part of a full-screen program to be seen, also behind a smaller window?</summary>
        static bool FullScreen(DeskState d)
        {
            foreach (ScreenInfo s in d.Screens)
            {
                List<Box> seen = new List<Box> { s.Bounds };      // what the windows further in front leave free
                bool first = true;                    // a see-through window counts only when nothing ordinary lies over it
                foreach (WinInfo w in d.Windows)
                {
                    if (!w.Shown || w.Rect.Cut(s.Bounds).Empty) continue;
                    bool passing = Shell(w) || w.ClickThrough || w.Tool || w.Layered && w.NoActivate;
                    if (!passing && (first || w.Opaque) && FillsScreen(d, w, s)) return true;
                    if (!passing) first = false;
                    if (Covers(w) || Taskbar(w)) seen = Box.Without(seen, w.Rect);
                    if (seen.Count == 0) break;
                }
            }
            foreach (WinInfo w in d.Windows)
                if (w.Id == d.Foreground)
                    foreach (ScreenInfo s in d.Screens) if (FillsScreen(d, w, s)) return true;
            return false;
        }

        /// <summary>The floor of every screen and the visible top edges of ordinary windows.</summary>
        public static World MakeWorld(DeskState d)
        {
            World world = new World();
            foreach (ScreenInfo s in d.Screens)
            {
                s.Floor = s.Work.B;
                foreach (Box bar in d.Bars)           // a hidden taskbar that has slid out for a moment
                {
                    Box c = bar.Cut(s.Bounds);
                    if (!c.Empty && c.W > c.H && c.H >= 8 && c.T > s.Bounds.T + s.Bounds.H / 2) s.Floor = Math.Min(s.Floor, c.T);
                }
                world.Screens.Add(s);
            }
            for (int i = 0; i < d.Windows.Count; i++)
            {
                WinInfo w = d.Windows[i];
                if (!w.Shown || Shell(w) || IsRemote(w) || w.Tool || w.NoActivate || w.ClickThrough || w.Zoomed) continue;
                if (!w.Caption && (w.Rect.W < 240 || w.Rect.H < 120) || w.Rect.H < 24) continue;
                foreach (ScreenInfo s in d.Screens)
                {
                    int y = w.Rect.T;
                    if (y <= s.Work.T || y >= s.Floor) continue;
                    List<Box> row = new List<Box>();
                    Box edge = new Box(Math.Max(w.Rect.L, s.Work.L), y, Math.Min(w.Rect.R, s.Work.R), y + 1);
                    if (edge.Empty) continue;
                    row.Add(edge);
                    for (int k = 0; k < i && row.Count > 0; k++)
                        if (d.Windows[k].Shown && !d.Windows[k].ClickThrough && !(d.Windows[k].Layered && !d.Windows[k].Caption)) row = Box.Without(row, d.Windows[k].Rect);
                    foreach (Box b in row)
                        if (b.W >= 24) world.Ledges.Add(new Ledge { Id = w.Id, X0 = b.L, X1 = b.R, Y = y });
                }
            }
            return world;
        }
    }

    /// <summary>Are the pets on the desktop now? Hides at once, comes back only after five quiet seconds.</summary>
    sealed class HideGate
    {
        public const double Quiet = 5000;
        double clearSince = -1;
        public bool ByRule { get; private set; }
        public string Reason { get; private set; }
        public bool ByUser;                           // "Hide" in the menu
        public double UserUntil = -1;                 // "Hide for one hour": the time it ends, or -1

        public bool Hidden { get { return ByRule || ByUser; } }

        /// <summary>reason: from DeskRules.HideReason or a file; null when nothing is in the way. now: milliseconds.</summary>
        public void Update(double now, string reason)
        {
            if (reason != null) { ByRule = true; Reason = reason; clearSince = -1; }
            else if (ByRule)
            {
                if (clearSince < 0) clearSince = now;
                if (now - clearSince >= Quiet) { ByRule = false; Reason = null; }
            }
            if (ByUser && UserUntil >= 0 && now >= UserUntil) { ByUser = false; UserUntil = -1; }
        }

        public void HideByUser(double until) { ByUser = true; UserUntil = until; }
        public void ShowByUser() { ByUser = false; UserUntil = -1; }
        public string Why { get { return ByRule ? "Hidden: " + Reason : ByUser ? (UserUntil >= 0 ? "Hidden for one hour" : "Hidden by you") : ""; } }
    }
}
