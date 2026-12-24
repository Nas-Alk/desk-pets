// Everything that is asked of Windows directly.
using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32;

namespace DeskPets
{
    static class Native
    {
        [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
        [StructLayout(LayoutKind.Sequential)] public struct POINT { public int X, Y; public POINT(int x, int y) { X = x; Y = y; } }
        [StructLayout(LayoutKind.Sequential)] public struct SIZE { public int W, H; }
        [StructLayout(LayoutKind.Sequential, Pack = 1)] public struct BLEND { public byte Op, Flags, Alpha, Format; }
        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
        public struct MONITORINFOEX { public int Size; public RECT Monitor, Work; public uint Flags; [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 32)] public string Name; }
        [StructLayout(LayoutKind.Sequential)]
        public struct BITMAPINFO { public int Size, Width, Height; public short Planes, Bits; public int Compression, ImageSize, Xp, Yp, Used, Important, Colour; }
        [StructLayout(LayoutKind.Sequential)] public struct TRACKMOUSE { public int Size, Flags; public IntPtr Window; public int Hover; }

        public delegate bool WindowProc(IntPtr h, IntPtr l);
        public delegate bool MonitorProc(IntPtr m, IntPtr dc, ref RECT r, IntPtr l);
        public delegate void EventProc(IntPtr hook, uint what, IntPtr h, int obj, int child, uint thread, uint time);

        [DllImport("user32.dll")] public static extern bool EnumWindows(WindowProc f, IntPtr l);
        [DllImport("user32.dll")] public static extern bool EnumDisplayMonitors(IntPtr dc, IntPtr clip, MonitorProc f, IntPtr l);
        [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern bool GetMonitorInfo(IntPtr m, ref MONITORINFOEX i);
        [DllImport("shcore.dll")] public static extern int GetDpiForMonitor(IntPtr m, int kind, out uint x, out uint y);
        [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
        [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
        [DllImport("user32.dll")] public static extern bool IsZoomed(IntPtr h);
        [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
        [DllImport("user32.dll", EntryPoint = "GetWindowLongW")] public static extern int GetWindowLong(IntPtr h, int i);
        [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
        [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
        [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
        [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
        [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h, int a, out RECT r, int n);
        [DllImport("dwmapi.dll")] public static extern int DwmGetWindowAttribute(IntPtr h, int a, out int v, int n);
        [DllImport("dwmapi.dll")] public static extern int DwmSetWindowAttribute(IntPtr h, int a, ref int v, int n);
        [DllImport("shell32.dll")] public static extern int SHQueryUserNotificationState(out int s);
        [DllImport("kernel32.dll")] public static extern IntPtr OpenProcess(uint access, bool inherit, uint pid);
        [DllImport("kernel32.dll")] public static extern bool CloseHandle(IntPtr h);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] public static extern bool QueryFullProcessImageName(IntPtr h, int flags, StringBuilder s, ref int n);
        [DllImport("user32.dll", SetLastError = true)] public static extern bool UpdateLayeredWindow(IntPtr h, IntPtr dst, ref POINT to, ref SIZE size, IntPtr src, ref POINT from, int key, ref BLEND b, int flags);
        [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int w, int t, uint flags);
        [DllImport("user32.dll")] public static extern IntPtr SetCapture(IntPtr h);
        [DllImport("user32.dll")] public static extern bool ReleaseCapture();
        [DllImport("user32.dll")] public static extern bool GetCursorPos(out POINT p);
        [DllImport("user32.dll")] public static extern bool TrackMouseEvent(ref TRACKMOUSE t);
        [DllImport("user32.dll")] public static extern IntPtr SetWinEventHook(uint from, uint to, IntPtr dll, EventProc f, uint pid, uint thread, uint flags);
        [DllImport("user32.dll")] public static extern bool UnhookWinEvent(IntPtr h);
        [DllImport("gdi32.dll")] public static extern IntPtr CreateCompatibleDC(IntPtr dc);
        [DllImport("gdi32.dll")] public static extern bool DeleteDC(IntPtr dc);
        [DllImport("gdi32.dll")] public static extern IntPtr SelectObject(IntPtr dc, IntPtr o);
        [DllImport("gdi32.dll")] public static extern bool DeleteObject(IntPtr o);
        [DllImport("gdi32.dll")] public static extern IntPtr CreateDIBSection(IntPtr dc, ref BITMAPINFO i, int usage, out IntPtr bits, IntPtr section, int offset);
    }

    /// <summary>One look at the real desktop: reads only, touches nothing.</summary>
    sealed class DesktopScan
    {
        readonly Dictionary<uint, string> names = new Dictionary<uint, string>();
        readonly StringBuilder text = new StringBuilder(1024);
        int looks;

        public DeskState Read()
        {
            DeskState d = new DeskState();
            try
            {
                if (++looks % 300 == 0) names.Clear();
                Native.EnumDisplayMonitors(IntPtr.Zero, IntPtr.Zero, delegate(IntPtr m, IntPtr dc, ref Native.RECT r, IntPtr l)
                {
                    Native.MONITORINFOEX i = new Native.MONITORINFOEX(); i.Size = Marshal.SizeOf(i);
                    if (!Native.GetMonitorInfo(m, ref i)) return true;
                    uint x, y; double scale = 1;
                    try { if (Native.GetDpiForMonitor(m, 0, out x, out y) == 0) scale = x / 96.0; } catch (Exception) { }
                    d.Screens.Add(new ScreenInfo { Name = i.Name, Bounds = B(i.Monitor), Work = B(i.Work), Primary = (i.Flags & 1) != 0, Scale = scale });
                    return true;
                }, IntPtr.Zero);
                d.Foreground = Native.GetForegroundWindow().ToInt64();
                bool all = Native.EnumWindows(delegate(IntPtr h, IntPtr l) { Add(d, h); return true; }, IntPtr.Zero);
                int state;
                if (Native.SHQueryUserNotificationState(out state) == 0) d.FullScreenNotice = state == 3 || state == 4;
                d.Failed = !all;
            }
            catch (Exception e) { d.Failed = true; Log.Write("The desktop could not be read: " + e.Message); }
            return d;
        }

        static Box B(Native.RECT r) { return new Box(r.L, r.T, r.R, r.B); }

        void Add(DeskState d, IntPtr h)
        {
            if (!Native.IsWindowVisible(h)) return;
            WinInfo w = new WinInfo { Id = h.ToInt64(), Minimised = Native.IsIconic(h) };
            if (w.Minimised) return;
            int cloaked; Native.RECT r;
            if (Native.DwmGetWindowAttribute(h, 14, out cloaked, 4) == 0 && cloaked != 0) return;
            if (Native.DwmGetWindowAttribute(h, 9, out r, 16) != 0 && !Native.GetWindowRect(h, out r)) return;
            w.Rect = B(r);
            if (w.Rect.Empty) return;
            int style = Native.GetWindowLong(h, -16), ex = Native.GetWindowLong(h, -20);
            w.Caption = (style & 0xC00000) == 0xC00000; w.Zoomed = Native.IsZoomed(h);
            w.Layered = (ex & 0x80000) != 0; w.ClickThrough = (ex & 0x20) != 0; w.Tool = (ex & 0x80) != 0; w.NoActivate = (ex & 0x8000000) != 0; w.NoBitmap = (ex & 0x200000) != 0;
            text.Length = 0; Native.GetClassName(h, text, 256); w.Class = text.ToString();
            uint pid; Native.GetWindowThreadProcessId(h, out pid); w.Process = NameOf(pid);
            if (w.Class == "Shell_TrayWnd" || w.Class == "Shell_SecondaryTrayWnd") d.Bars.Add(w.Rect);
            d.Windows.Add(w);
        }

        string NameOf(uint pid)
        {
            string s;
            if (names.TryGetValue(pid, out s)) return s;
            s = "";
            IntPtr p = Native.OpenProcess(0x1000, false, pid);
            if (p != IntPtr.Zero)
                try { int n = 1000; text.Length = 0; if (Native.QueryFullProcessImageName(p, 0, text, ref n)) s = Path.GetFileNameWithoutExtension(text.ToString()).ToLowerInvariant(); }
                finally { Native.CloseHandle(p); }
            names[pid] = s; return s;
        }
    }

    /// <summary>"Start with Windows": one value under the current user's Run key, nothing else.</summary>
    static class AutoStart
    {
        const string Path = @"Software\Microsoft\Windows\CurrentVersion\Run", Name = "DeskPets";
        static string Line { get { return "\"" + System.Windows.Forms.Application.ExecutablePath + "\""; } }

        public static bool On
        {
            get
            {
                try { using (RegistryKey k = Registry.CurrentUser.OpenSubKey(Path)) return k != null && string.Equals(k.GetValue(Name) as string, Line, StringComparison.OrdinalIgnoreCase); }
                catch (Exception e) { Log.Write("Start with Windows could not be read: " + e.Message); return false; }
            }
            set
            {
                Ui.Check();
                using (RegistryKey k = Registry.CurrentUser.CreateSubKey(Path)) { if (value) k.SetValue(Name, Line); else k.DeleteValue(Name, false); }
            }
        }
    }

    /// <summary>The Windows light or dark setting for programs.</summary>
    static class Theme
    {
        public static bool Dark
        {
            get
            {
                try { using (RegistryKey k = Registry.CurrentUser.OpenSubKey(@"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")) { object v = k == null ? null : k.GetValue("AppsUseLightTheme"); return v is int && (int)v == 0; } }
                catch (Exception) { return false; }
            }
        }
    }

    /// <summary>Nothing may appear on the screen before Program says so; the self-test never says so.</summary>
    static class Ui
    {
        public static bool Allowed;
        public static void Check() { if (!Allowed) throw new InvalidOperationException("No window is allowed in this run."); }
    }
}
