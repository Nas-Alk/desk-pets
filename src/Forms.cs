// The two ordinary windows: the chooser and About.
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Windows.Forms;

namespace DeskPets
{
    abstract class PlainForm : Form
    {
        bool quiet;
        protected PlainForm()
        {
            Ui.Check();
            AutoScaleMode = AutoScaleMode.None; FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false; StartPosition = FormStartPosition.Manual;
            Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        }
        /// <summary>Shows it; quietly = without taking the keyboard away from the program in front.</summary>
        public void Open(bool quietly) { quiet = quietly; Show(); if (!quietly) { if (WindowState == FormWindowState.Minimized) WindowState = FormWindowState.Normal; Activate(); } }
        protected override bool ShowWithoutActivation { get { return quiet; } }
        protected override void SetVisibleCore(bool value) { if (value) Ui.Check(); base.SetVisibleCore(value); }

        Size wanted;
        /// <summary>The inside gets exactly this size, also on a screen with another scaling than the main one.</summary>
        protected void Inside(Size s)
        {
            wanted = s; ClientSize = s;
            if (ClientSize != s) Size = new Size(Width + s.Width - ClientSize.Width, Height + s.Height - ClientSize.Height);
        }
        protected override void OnShown(EventArgs e) { base.OnShown(e); if (!wanted.IsEmpty) Inside(wanted); }

        protected void DarkTitle(bool dark) { int v = dark ? 1 : 0; Native.DwmSetWindowAttribute(Handle, 20, ref v, 4); }
        protected void Centre(ScreenInfo s) { if (s != null) Location = new Point(s.Work.L + (s.Work.W - Width) / 2, s.Work.T + Math.Max(0, (s.Work.H - Height) / 2)); }
    }

    sealed class ChooserForm : PlainForm
    {
        readonly ChooserView view;
        readonly Timer timer = new Timer { Interval = 85 };
        readonly System.Diagnostics.Stopwatch clock = System.Diagnostics.Stopwatch.StartNew();
        readonly Func<ScreenInfo> screen;
        public event Action<ChooserView> Go;

        public ChooserForm(ChooserView v, Func<ScreenInfo> whichScreen)
        {
            view = v; screen = whichScreen;
            Text = "Desk Pets"; KeyPreview = true;
            SetStyle(ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.UserPaint | ControlStyles.Opaque, true);
            ScreenInfo s = screen();
            Fit(s); Centre(s); Paper();
            view.Redraw += Invalidate;
            view.Started += delegate { if (Go != null) Go(view); };
            timer.Tick += delegate { double dt = clock.Elapsed.TotalMilliseconds; clock.Restart(); foreach (Rectangle r in view.Tick(Math.Min(dt, 300))) Invalidate(r); };
        }

        void Fit(ScreenInfo s)
        {
            if (s == null) return;
            view.Resize(ChooserView.Fit(s.Scale, s.Work.W - 24, s.Work.H - (int)(44 * s.Scale)));
            Inside(view.Size);
        }
        void Paper() { bool dark = Theme.Dark; view.Colours = dark ? Look.Dark : Look.Light; BackColor = view.Colours.Back; DarkTitle(dark); Invalidate(); }

        protected override void OnVisibleChanged(EventArgs e) { base.OnVisibleChanged(e); clock.Restart(); timer.Enabled = Visible; }
        protected override void OnPaint(PaintEventArgs e) { view.Paint(e.Graphics, e.ClipRectangle); }
        protected override void OnMouseDown(MouseEventArgs e) { base.OnMouseDown(e); if (e.Button == MouseButtons.Left) view.MouseDown(e.X, e.Y); }
        protected override void OnMouseMove(MouseEventArgs e) { base.OnMouseMove(e); view.MouseMove(e.X, e.Y); Cursor = view.Hand(e.X, e.Y) ? Cursors.Hand : Cursors.Default; }
        protected override void OnMouseUp(MouseEventArgs e) { base.OnMouseUp(e); view.MouseUp(); }
        protected override void OnMouseLeave(EventArgs e) { base.OnMouseLeave(e); view.MouseLeave(); }
        protected override void OnMouseWheel(MouseEventArgs e) { base.OnMouseWheel(e); view.Wheel(e.X, e.Y, Math.Sign(e.Delta) * Math.Max(1, Math.Abs(e.Delta) / 120)); }

        protected override bool ProcessCmdKey(ref Message m, Keys k)
        {
            switch (k)
            {
                case Keys.Tab: view.KeyDown(Key.Next); return true;
                case Keys.Shift | Keys.Tab: view.KeyDown(Key.Back); return true;
                case Keys.Left: view.KeyDown(Key.Left); return true;
                case Keys.Right: view.KeyDown(Key.Right); return true;
                case Keys.Up: view.KeyDown(Key.Up); return true;
                case Keys.Down: view.KeyDown(Key.Down); return true;
                case Keys.PageUp: view.KeyDown(Key.PageUp); return true;
                case Keys.PageDown: view.KeyDown(Key.PageDown); return true;
                case Keys.Home: view.KeyDown(Key.Home); return true;
                case Keys.End: view.KeyDown(Key.End); return true;
                case Keys.Space: case Keys.Enter: view.KeyDown(Key.Press); return true;
                case Keys.Escape: Close(); return true;
            }
            return base.ProcessCmdKey(ref m, k);
        }

        protected override void WndProc(ref Message m)
        {
            base.WndProc(ref m);
            if (m.Msg == 0x02E0 && view != null) Fit(screen());     // moved to a screen with another scaling
            if (m.Msg == 0x001A && view != null) Paper();           // light or dark was changed
        }
        protected override void Dispose(bool disposing) { if (disposing) { timer.Dispose(); view.Dispose(); } base.Dispose(disposing); }
    }

    sealed class AboutForm : PlainForm
    {
        public AboutForm(string version, List<string> lines, ScreenInfo s)
        {
            double z = s == null ? 1 : s.Scale; Look l = Theme.Dark ? Look.Dark : Look.Light;
            Text = "About Desk Pets"; BackColor = l.Back; ForeColor = l.Text; MinimizeBox = false; ShowInTaskbar = false;
            Font f = new Font("Segoe UI", (float)(14 * z), GraphicsUnit.Pixel); Font = f;
            string text = "Desk Pets " + version + "\r\n\r\n" + string.Join("\r\n", lines.ToArray()) + "\r\n\r\nClick: hearts.   Drag: carry it.   Ctrl + wheel: bigger or smaller.\r\nRight-click: the menu.\r\n\r\nThe pets hide by themselves while a Remote Desktop window\r\nor a full-screen program is visible.\r\nNo internet, nothing is collected.";
            Label t = new Label { Text = text, AutoSize = true, Location = new Point((int)(20 * z), (int)(16 * z)), UseMnemonic = false };
            Controls.Add(t);
            Button ok = new Button { Text = "OK", Size = new Size((int)(96 * z), (int)(34 * z)), FlatStyle = FlatStyle.Flat, BackColor = l.Accent, ForeColor = l.OnAccent };
            ok.FlatAppearance.BorderSize = 0;
            Size want = t.GetPreferredSize(Size.Empty);
            Inside(new Size(want.Width + (int)(40 * z), want.Height + (int)(84 * z)));
            ok.Location = new Point(ClientSize.Width - ok.Width - (int)(20 * z), ClientSize.Height - ok.Height - (int)(16 * z));
            ok.Click += delegate { Close(); };
            Controls.Add(ok); AcceptButton = ok; CancelButton = ok;
            DarkTitle(Theme.Dark); Centre(s);
        }
    }
}
