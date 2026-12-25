// The small see-through windows on the desktop: the pet, its hearts, its food and the FEED button.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Runtime.InteropServices;
using System.Windows.Forms;

namespace DeskPets
{
    enum Mouse { Down, Move, Up, Right, Wheel, Leave, Lost }

    /// <summary>A window with a see-through picture. It never takes the focus and is not in the taskbar or Alt+Tab;
    /// clear pixels let the mouse through, with "through" all of them do.</summary>
    sealed class LayeredWindow : NativeWindow, IDisposable
    {
        const int Popup = unchecked((int)0x80000000), Layered = 0x80000, Top = 8, Tool = 0x80, NoActivate = 0x8000000, Through = 0x20;
        static readonly IntPtr TopMost = new IntPtr(-1);
        IntPtr dc, dib, old, bits;
        int w, h;
        Point at;
        bool tracking;
        public bool Shown { get; private set; }
        public event Action<Mouse, int> Mouse;                    // what, and the wheel's notches

        public static int ExStyle(bool through) { return Layered | Top | Tool | NoActivate | (through ? Through : 0); }
        public const uint ShowFlags = 0x0001 | 0x0002 | 0x0010 | 0x0040;      // no size, no move, no focus, show
        public const int NoFocusOnClick = 3;

        public LayeredWindow(bool through)
        {
            Ui.Check();
            CreateHandle(new CreateParams { Caption = "Desk Pets", Style = Popup, ExStyle = ExStyle(through), Width = 1, Height = 1 });
        }

        public void Show(Raster r, Point to)
        {
            Ui.Check();
            if (r.W < 1 || r.H < 1) return;
            if (dc == IntPtr.Zero) dc = Native.CreateCompatibleDC(IntPtr.Zero);
            if (r.W != w || r.H != h || dib == IntPtr.Zero)
            {
                FreeDib();
                Native.BITMAPINFO i = new Native.BITMAPINFO { Size = 40, Width = r.W, Height = -r.H, Planes = 1, Bits = 32 };
                dib = Native.CreateDIBSection(dc, ref i, 0, out bits, IntPtr.Zero, 0);
                if (dib == IntPtr.Zero) throw new InvalidOperationException("no memory for a picture of " + r.W + " x " + r.H);
                old = Native.SelectObject(dc, dib); w = r.W; h = r.H;
            }
            Marshal.Copy(r.Px, 0, bits, r.W * r.H);
            Native.POINT p = new Native.POINT(to.X, to.Y), zero = new Native.POINT(0, 0);
            Native.SIZE s = new Native.SIZE { W = w, H = h };
            Native.BLEND b = new Native.BLEND { Alpha = 255, Format = 1 };
            Native.UpdateLayeredWindow(Handle, IntPtr.Zero, ref p, ref s, dc, ref zero, 0, ref b, 2);
            at = to;
            if (!Shown) { Shown = true; Native.SetWindowPos(Handle, TopMost, 0, 0, 0, 0, ShowFlags); }
        }

        public void MoveTo(Point to)
        {
            if (to == at) return;
            at = to; Native.SetWindowPos(Handle, IntPtr.Zero, to.X, to.Y, 0, 0, 0x0001 | 0x0004 | 0x0010);
        }

        /// <summary>In front of other topmost windows again.</summary>
        public void Raise() { if (Shown) Native.SetWindowPos(Handle, TopMost, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010); }

        public void Hide()
        {
            if (!Shown) return;
            Shown = false; Native.SetWindowPos(Handle, IntPtr.Zero, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0004 | 0x0010 | 0x0080);
        }

        /// <summary>Is the mouse still over it? A pet can walk away from a mouse that stands still.</summary>
        public bool UnderMouse()
        {
            Native.POINT p;
            bool yes = Shown && Native.GetCursorPos(out p) && p.X >= at.X && p.X < at.X + w && p.Y >= at.Y && p.Y < at.Y + h;
            if (!yes) tracking = false;
            return yes;
        }

        void Tell(Mouse m, int n) { if (Mouse != null) Mouse(m, n); }

        protected override void WndProc(ref Message m)
        {
            switch (m.Msg)
            {
                case 0x0021: m.Result = new IntPtr(NoFocusOnClick); return;    // a click does not activate it
                case 0x0010: return;                              // nobody closes a pet by accident
                case 0x0020: Cursor.Current = Cursors.Hand; m.Result = new IntPtr(1); return;
                case 0x0200:
                    if (!tracking) { Native.TRACKMOUSE t = new Native.TRACKMOUSE { Flags = 2, Window = Handle }; t.Size = Marshal.SizeOf(t); tracking = Native.TrackMouseEvent(ref t); }
                    Tell(DeskPets.Mouse.Move, 0); return;
                case 0x02A3: tracking = false; Tell(DeskPets.Mouse.Leave, 0); return;
                case 0x0201: case 0x0203: Native.SetCapture(Handle); Tell(DeskPets.Mouse.Down, 0); return;
                case 0x0202: Tell(DeskPets.Mouse.Up, 0); Native.ReleaseCapture(); return;
                case 0x0205: Tell(DeskPets.Mouse.Right, 0); return;
                case 0x0215: Tell(DeskPets.Mouse.Lost, 0); return;
                case 0x020A: Tell(DeskPets.Mouse.Wheel, (short)((m.WParam.ToInt64() >> 16) & 0xffff)); return;
            }
            base.WndProc(ref m);
        }

        void FreeDib() { if (dib != IntPtr.Zero) { Native.SelectObject(dc, old); Native.DeleteObject(dib); dib = IntPtr.Zero; } }
        public void Dispose()
        {
            Shown = false; FreeDib();
            if (dc != IntPtr.Zero) { Native.DeleteDC(dc); dc = IntPtr.Zero; }
            if (Handle != IntPtr.Zero) DestroyHandle();
        }
    }

    /// <summary>One pet's windows. It draws only what has changed.</summary>
    sealed class PetView : IDisposable
    {
        public readonly Pet Pet;
        readonly FxArt fx;
        readonly LayeredWindow body, air, food, button;
        readonly Raster bodyPic = new Raster(), airPic = new Raster(), foodPic = new Raster();
        readonly FeedHint hint = new FeedHint();
        string bodyKey, foodKey, buttonKey;
        FxSpot[] last = new FxSpot[0]; int lastU;
        bool pressed, dragging, buttonDown, overBody, overButton;
        Native.POINT start;
        public event Action<PetView> Clicked, Menu, FeedPressed, Changed, Before;      // Before: bring the time up to now, something will be done to it
        public event Action<PetView, int> SizeWheel;

        public PetView(Pet pet, FxArt art)
        {
            Pet = pet; fx = art;
            body = new LayeredWindow(false); air = new LayeredWindow(true); food = new LayeredWindow(true); button = new LayeredWindow(false);
            body.Mouse += OnBody; button.Mouse += OnButton;
        }

        static double Now { get { return Environment.TickCount & int.MaxValue; } }
        void Tell(Action<PetView> a) { if (a != null) a(this); }

        void OnBody(Mouse m, int n)
        {
            Native.POINT p; Native.GetCursorPos(out p);
            switch (m)
            {
                case Mouse.Down: pressed = true; dragging = false; start = p; break;
                case Mouse.Move:
                    overBody = true;
                    if (pressed && !dragging && Math.Abs(p.X - start.X) + Math.Abs(p.Y - start.Y) > 6 * Pet.Mind.Screen.Scale) { dragging = true; hint.Close(); Tell(Before); Pet.Mind.Grab(); }
                    if (dragging) { Pet.Mind.DragTo(p.X, p.Y); Tell(Changed); }
                    break;
                case Mouse.Up:
                    if (dragging) EndDrag();
                    else if (pressed) { hint.Clicked(Now); Tell(Clicked); }
                    pressed = false; break;
                case Mouse.Lost: if (dragging) EndDrag(); pressed = false; break;
                case Mouse.Leave: overBody = false; break;
                case Mouse.Right: Tell(Menu); break;
                case Mouse.Wheel: if ((Control.ModifierKeys & Keys.Control) != 0 && n != 0 && SizeWheel != null) SizeWheel(this, Math.Sign(n)); break;
            }
        }
        void EndDrag() { dragging = false; Tell(Before); Pet.Mind.Release(); Tell(Changed); }

        void OnButton(Mouse m, int n)
        {
            if (m == Mouse.Move) overButton = true;
            else if (m == Mouse.Leave) overButton = buttonDown = false;
            else if (m == Mouse.Down) buttonDown = true;
            else if (m == Mouse.Up) { if (buttonDown && overButton) { hint.Close(); Tell(FeedPressed); } buttonDown = false; }
            Tell(Changed);
        }

        /// <summary>Called a few times a second: is the mouse resting on the pet?</summary>
        public void Watch()
        {
            bool before = Pet.Mind.Attention;
            if (overBody && !body.UnderMouse()) overBody = false;
            if (overButton && !button.UnderMouse()) overButton = false;
            hint.Mouse((overBody || overButton) && !dragging, Now);
            Pet.Mind.Attention = hint.Visible(Now);
            if (before != Pet.Mind.Attention) Tell(Changed);
        }

        public void Draw()
        {
            Mind m = Pet.Mind; int u = Pet.Scale;
            if (m.Away) { Hide(); return; }
            Point p = Painter.PetCorner(Pet.Art, m.X, m.Y, m.Mirror, u);
            string key = m.Frame + (m.Mirror ? "<" : ">") + u + Pet.Colour.Id;
            if (key != bodyKey || !body.Shown) { bodyKey = key; Painter.Pet(bodyPic, Pet.Art, Pet.Colour, m.Frame, m.Mirror, u); body.Show(bodyPic, p); }
            else body.MoveTo(p);

            if (m.Fx.Count == 0) air.Hide();
            else
            {
                Point q = Painter.FxCorner(m.X, m.Y, u);
                if (!Same(m.Fx) || u != lastU || !air.Shown) { last = m.Fx.ToArray(); lastU = u; Painter.Fx(airPic, fx, last, Pet.Art, Pet.Colour, u); air.Show(airPic, q); }
                else air.MoveTo(q);
            }

            if (m.Food == null) food.Hide();
            else
            {
                Size s = Painter.FoodSize(fx, Pet.Art); Point q = new Point((int)(m.Food.X - s.Width * u / 2.0), (int)Math.Round(m.Food.Y) - s.Height * u);
                key = u + Pet.Colour.Id;
                if (key != foodKey || !food.Shown) { foodKey = key; Painter.Food(foodPic, fx, Pet.Art, Pet.Colour, u); food.Show(foodPic, q); } else food.MoveTo(q);
            }

            if (!hint.Visible(Now) || dragging) { button.Hide(); overButton = buttonDown = false; }
            else
            {
                int size = Layouts.ButtonSize(m.Screen, u); Point q = Layouts.Button(m, size);
                key = size + (overButton ? "o" : "") + (buttonDown ? "d" : "") + Pet.Colour.Id;
                if (key != buttonKey || !button.Shown) { buttonKey = key; button.Show(Painter.FeedButton(fx, Pet.Art, Pet.Colour, size, overButton, buttonDown), q); } else button.MoveTo(q);
            }
        }

        bool Same(List<FxSpot> now)
        {
            if (now.Count != last.Length) return false;
            for (int i = 0; i < last.Length; i++) if (now[i].Kind != last[i].Kind || now[i].X != last[i].X || now[i].Y != last[i].Y) return false;
            return true;
        }

        public void Raise() { body.Raise(); air.Raise(); food.Raise(); button.Raise(); }

        public void Hide()
        {
            if (dragging || pressed) { bool was = dragging; dragging = pressed = false; if (was) Pet.Mind.Release(); Native.ReleaseCapture(); }
            hint.Close(); Pet.Mind.Attention = false; overBody = overButton = buttonDown = false;
            button.Hide(); air.Hide(); food.Hide(); body.Hide();
        }

        public void Dispose() { body.Dispose(); air.Dispose(); food.Dispose(); button.Dispose(); }
    }
}
