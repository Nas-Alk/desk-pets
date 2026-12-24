// The pretend desktop of the self-test: ten minutes of screens, taskbars and windows that move, close and cover each other.
using System;
using System.Collections.Generic;

namespace DeskPets
{
    sealed class FakeDesk
    {
        public const double Length = 600000;
        public readonly int Kind;                                 // 0: two screens side by side, 1: one small screen, 2: one above the other, taskbar hidden

        public FakeDesk(int kind) { Kind = kind; }

        /// <summary>The times in which the pets must be hidden, with the reason.</summary>
        public static readonly object[][] MustHide =
        {
            new object[] { 200000.0, 230000.0, "Remote" },        // the Remote Desktop fills the screen
            new object[] { 250000.0, 262000.0, "Remote" },        // the window over it was made smaller: a strip shows
            new object[] { 300000.0, 320000.0, "full-screen" },
            new object[] { 330000.0, 334000.0, "full-screen" },   // Windows says: presentation
            new object[] { 520000.0, 524000.0, "is there" },      // a file from hideWhileFiles
        };

        static ScreenInfo S(string n, Box b, Box w, double scale, bool main) { return new ScreenInfo { Name = n, Bounds = b, Work = w, Scale = scale, Primary = main }; }
        static WinInfo Win(long id, Box r) { return new WinInfo { Id = id, Rect = r, Class = "Chrome_WidgetWin_1", Process = "chrome" }; }

        public string FileReason(double t) { return t >= 520000 && t < 524000 ? "stop.txt is there" : null; }

        public DeskState At(double t)
        {
            DeskState d = new DeskState();
            bool left = t >= 460000 && t < 500000, plugged = !(t >= 380000 && t < 420000);
            int mw = Kind == 1 ? 1366 : 1920, mh = Kind == 1 ? 768 : 1080;
            Box all = new Box(0, 0, mw, mh), work = left ? new Box(62, 0, mw, mh) : new Box(0, 0, mw, mh - 48);
            bool hiddenBar = Kind == 2 && !left;
            if (hiddenBar) work = all;
            d.Screens.Add(S("one", all, work, 1, true));
            if (Kind == 0 && plugged) d.Screens.Add(S("two", new Box(1920, -120, 4480, 1320), new Box(1920, -120, 4480, 1248), t >= 440000 ? 1.25 : 1.5, false));
            if (Kind == 2 && plugged) d.Screens.Add(S("two", new Box(200, -1050, 1880, 0), new Box(200, -1050, 1880, -40), 1, false));
            Box bar = left ? new Box(0, 0, 62, mh) : new Box(0, mh - 48, mw, mh);
            if (hiddenBar) bar = t % 60000 < 5000 ? new Box(0, mh - 48, mw, mh) : new Box(0, mh - 2, mw, mh + 46);     // it slides out once a minute
            d.Bars.Add(bar);
            WinInfo taskbar = new WinInfo { Id = 1, Rect = bar, Class = "Shell_TrayWnd", Process = "explorer", Tool = true, Caption = false };

            // From back to front; turned round at the end.
            List<WinInfo> w = new List<WinInfo>();
            w.Add(new WinInfo { Id = 2, Rect = all, Class = "Progman", Process = "explorer", Tool = true, Caption = false });
            double fx = mw / 1920.0, fy = mh / 1080.0;
            Func<int, int, int, int, Box> at = delegate(int l, int tp, int r, int b) { return new Box((int)(l * fx), (int)(tp * fy), (int)(r * fx), (int)(b * fy)); };
            if (!(t >= 90000 && t < 120000)) w.Add(Win(10, at(260, 560, 1080, 960)));
            int step = (int)(t / 40000); double k = Math.Min(1, t % 40000 / 1200);     // moves for 1.2 seconds, every 40 seconds
            int a0 = (step * 370) % 900, a1 = ((step + 1) * 370) % 900, b0 = (step * 130) % 300, b1 = ((step + 1) * 130) % 300;
            int mx = (int)(a0 + (a1 - a0) * k), my = (int)(b0 + (b1 - b0) * k);
            w.Add(Win(11, at(700 + mx / 2, 480 + my, 1400 + mx / 2, 800 + my)));
            if (Kind != 1 && plugged) { Box s = d.Screens[1].Work; w.Add(Win(12, new Box(s.L + 300, s.B - 520, s.L + 1100, s.B - 60))); }
            if (t >= 150000 && t < 170000) w.Add(new WinInfo { Id = 13, Rect = work, Class = "XLMAIN", Process = "excel", Zoomed = true });
            if (t >= 200000 && t < 290000)
            {
                w.Add(new WinInfo { Id = 20, Rect = all, Class = "TscShellContainerClass", Process = "mstsc", Caption = false, Minimised = t >= 262000 && t < 275000, Cloaked = t >= 275000 });
                if (t >= 230000 && t < 250000) w.Add(new WinInfo { Id = 21, Rect = work, Class = "XLMAIN", Process = "excel", Zoomed = true });
                if (t >= 250000) w.Add(new WinInfo { Id = 21, Rect = new Box(0, 0, mw, mh - 200), Class = "XLMAIN", Process = "excel" });
            }
            if (t >= 300000 && t < 320000) w.Add(new WinInfo { Id = 30, Rect = all, Class = "Game", Process = "game", Caption = false });
            if (t >= 310000 && t < 320000) w.Add(Win(31, at(300, 300, 900, 700)));       // a small window over the full-screen program
            d.FullScreenNotice = t >= 330000 && t < 334000;
            d.Foreground = w[w.Count - 1].Id;
            w.Add(new WinInfo { Id = 40, Rect = all, Class = "Overlay", Process = "overlay", Layered = true, ClickThrough = true, NoActivate = true, Caption = false });
            w.Add(taskbar);
            w.Reverse(); d.Windows = w;
            return d;
        }
    }
}
