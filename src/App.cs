// The running program: the tray icon, the timers, and the rule that the pets stay out of the way.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Windows.Forms;

namespace DeskPets
{
    sealed class App : ApplicationContext
    {
        readonly Library lib;
        readonly Settings set;
        readonly string folder;
        readonly DesktopScan scan = new DesktopScan();
        readonly HideGate gate = new HideGate();
        readonly Random rnd = new Random();
        readonly Stopwatch clock = Stopwatch.StartNew();
        readonly Timer move = new Timer { Interval = 30 }, watch = new Timer { Interval = 200 };
        readonly NotifyIcon tray = new NotifyIcon();
        readonly ContextMenuStrip trayMenu = new ContextMenuStrip(), petMenu = new ContextMenuStrip();
        readonly Native.EventProc hookProc;                       // kept here so that it is not collected
        readonly List<IntPtr> hooks = new List<IntPtr>();
        readonly List<PetView> views = new List<PetView>();
        readonly List<double> faults = new List<double>();
        Troupe troupe;
        World world;
        ChooserForm chooser; AboutForm about;
        readonly PetMenu panel; readonly PetMenuWindow panelWindow;      // the floating menu
        bool chooserWanted, chooserLate, quitting;
        double lastMove, lastFiles = -1e9, saveAt = -1, lastRaise;
        string fileReason;
        IntPtr before;                                            // the program that had the keyboard before our menu

        double Now { get { return clock.Elapsed.TotalMilliseconds; } }

        public App(Library library, Settings settings, string settingsFolder)
        {
            Ui.Check();
            lib = library; set = settings; folder = settingsFolder;
            // First look: nothing is shown before the rule has spoken.
            DeskState d = scan.Read();
            world = DeskRules.MakeWorld(d);
            gate.Update(Now, Reason(d));

            panel = new PetMenu(set, gate); panelWindow = new PetMenuWindow(panel);
            panel.Changed += SaveSoon;
            System.Threading.SynchronizationContext here = System.Threading.SynchronizationContext.Current;
            panel.Order += delegate(Do what, Pet p) { here.Post(delegate { if (!quitting && !gate.ByRule && troupe != null) Act(what, 0, p, panelWindow.ComeTo()); }, null); };      // after the click: "Put them away" ends the menu itself

            tray.Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
            tray.ContextMenuStrip = trayMenu;
            trayMenu.Opening += delegate(object o, System.ComponentModel.CancelEventArgs e) { Fill(trayMenu, null); e.Cancel = false; };
            petMenu.Closed += delegate { GiveBack(); };
            tray.MouseDoubleClick += delegate(object o, MouseEventArgs e) { if (e.Button == MouseButtons.Left) WantChooser(); };
            tray.MouseMove += delegate { Tip(); };
            Tip(); tray.Visible = true;

            move.Tick += delegate { MoveOn(); };
            watch.Tick += delegate { Watch(); };
            hookProc = delegate { try { Watch(); } catch (Exception e) { Fault(e); } };                     // another window came to the front: look at once
            foreach (uint what in new uint[] { 0x0003, 0x0017 }) { IntPtr h = Native.SetWinEventHook(what, what, IntPtr.Zero, hookProc, 0, 0, 2); if (h != IntPtr.Zero) hooks.Add(h); }

            if (set.Started) LetOut(); else WantChooser();
            watch.Start();
        }

        // ---- the rule
        string Reason(DeskState d)
        {
            if (Now - lastFiles >= 1000)
            {
                lastFiles = Now; fileReason = null;
                foreach (string f in set.HideWhileFiles) if (File.Exists(f)) { fileReason = Path.GetFileName(f) + " is there"; break; }
            }
            return DeskRules.HideReason(d) ?? fileReason;
        }

        void Watch()
        {
            if (quitting) return;
            bool hidden = gate.Hidden; string why = gate.Why;
            DeskState d = scan.Read();
            gate.Update(Now, Reason(d));
            if (d.Screens.Count > 0 && !d.Failed) world = DeskRules.MakeWorld(d);
            if (troupe != null) troupe.Return(Now);
            if (gate.Hidden != hidden || gate.Why != why) Arrange();
            else if (!gate.Hidden && troupe != null)
            {
                MoveOn();                                         // up to this moment, before something may change
                troupe.See(world);
                foreach (PetView v in views) v.Watch();
                if (Now - lastRaise > 5000) { lastRaise = Now; foreach (PetView v in views) v.Raise(); panelWindow.Raise(); }
                Kick();
            }
            if (set.Started && troupe == null && world.Screens.Count > 0) LetOut();
            if (chooserWanted && !gate.ByRule) OpenChooser();
            if (saveAt >= 0 && Now >= saveAt) Save();
            if (!quitting) panelWindow.Refresh(world);
        }

        /// <summary>Shows or hides everything, as the rule and the user want it.</summary>
        void Arrange()
        {
            if (gate.ByRule)
            {
                trayMenu.Close(); petMenu.Close();
                if (about != null) about.Close();
                if (chooser != null && chooser.Visible) { chooser.Hide(); chooserWanted = chooserLate = true; }
            }
            if (gate.Hidden) { move.Stop(); foreach (PetView v in views) v.Hide(); }
            else if (troupe != null) { troupe.See(world); lastMove = Now; foreach (Pet p in troupe.Pets) troupe.Now(p); move.Interval = 1; move.Start(); }
            panelWindow.Refresh(world);
            Tip();
        }

        void Tip() { string s = Troupe.Short(gate.Hidden ? gate.Why : AllAway ? "Hidden by you" : troupe != null ? troupe.TrayText() : "Desk Pets"); if (tray.Text != s) tray.Text = s; }

        // ---- moving
        void MoveOn()
        {
            if (gate.Hidden || troupe == null) { move.Stop(); return; }
            double dt = Math.Min(Now - lastMove, 300); lastMove = Now;      // after a pause of the PC it goes on calmly
            troupe.Toy(Cursor.Position.X);
            double wait = troupe.Step(dt);
            foreach (PetView v in views) v.Draw();
            int next = (int)Math.Max(15, Math.Min(500, wait - 2));
            if (move.Interval != next) move.Interval = next;
        }

        void Touched(Pet p) { if (troupe != null) troupe.Now(p); Kick(); }
        void Kick() { if (troupe != null && !gate.Hidden && (move.Interval > 60 || !move.Enabled)) foreach (Pet p in troupe.Pets) if (p.Wait <= 0 && !p.Mind.Away) { move.Interval = 1; move.Start(); return; } }

        void LetOut()
        {
            TakeIn();
            if (world.Screens.Count == 0) return;
            troupe = new Troupe(lib, set, world, rnd, delegate { return DateTime.UtcNow; });
            troupe.Fed += delegate { SaveSoon(); Tip(); };
            foreach (Pet p in troupe.Pets)
            {
                PetView v = new PetView(p, lib.Fx);
                v.Before += delegate { MoveOn(); };
                v.Clicked += delegate(PetView w) { MoveOn(); w.Pet.Mind.Tap(); Touched(w.Pet); };
                v.FeedPressed += delegate(PetView w) { MoveOn(); w.Pet.Mind.Feed(); Touched(w.Pet); };
                v.Changed += delegate(PetView w) { Touched(w.Pet); };
                v.SizeWheel += delegate(PetView w, int n) { SetSize(w.Pet, w.Pet.Choice.Size + n); };
                v.Menu += OpenPetMenu;
                views.Add(v);
            }
            panel.Troupe = troupe;
            Arrange();
        }

        void TakeIn() { move.Stop(); foreach (PetView v in views) v.Dispose(); views.Clear(); panel.Troupe = troupe = null; }

        // ---- the chooser
        public void WantChooser() { chooserWanted = true; if (gate.ByRule) { chooserLate = true; Tip(); } else OpenChooser(); }

        void OpenChooser()
        {
            bool late = chooserLate; chooserWanted = chooserLate = false;
            if (chooser == null)
            {
                ChooserView v = new ChooserView(lib, set, AutoStart.On, rnd);
                chooser = new ChooserForm(v, delegate { Point p = chooser != null && chooser.Visible ? new Point(chooser.Left + chooser.Width / 2, chooser.Top + 40) : Cursor.Position; return world.At(p.X, p.Y); });
                chooser.Go += Chosen;
                chooser.FormClosed += delegate { ChooserForm c = chooser; chooser = null; c.Dispose(); if (!set.Started && !quitting) Quit(); };
            }
            chooser.Open(late);
        }

        void Chosen(ChooserView v)
        {
            set.Count = v.Draft.Count; set.SameSize = v.Draft.SameSize; set.Started = true;
            for (int i = 0; i < Settings.MaxPets; i++) set.Pets[i] = v.Draft.Pets[i].Copy();
            SetAutoStart(v.AutoStart);
            Save(); chooser.Close(); gate.ShowByUser(); panel.Open = true; LetOut();
        }

        void SetAutoStart(bool on)
        {
            try { if (AutoStart.On != on) AutoStart.On = on; } catch (Exception e) { Log.Write("Start with Windows could not be changed: " + e.Message); }
        }

        // ---- the menu
        void OpenPetMenu(PetView v)
        {
            if (gate.Hidden) return;
            Fill(petMenu, v.Pet);
            before = Native.GetForegroundWindow();
            Native.SetForegroundWindow(petMenu.Handle);           // a menu has to be in front, or it does not close again
            petMenu.Show(Cursor.Position);
        }
        /// <summary>The menu is closed: the keyboard goes back to the program that had it, unless the user clicked another one meanwhile.</summary>
        void GiveBack()
        {
            uint pid = 0; IntPtr front = Native.GetForegroundWindow();
            if (front != IntPtr.Zero) Native.GetWindowThreadProcessId(front, out pid);
            if (before != IntPtr.Zero && (front == IntPtr.Zero || pid == Process.GetCurrentProcess().Id) && (chooser == null || !chooser.Visible) && about == null) Native.SetForegroundWindow(before);
            before = IntPtr.Zero;
        }

        MenuState State(Pet p)
        {
            MenuState s = new MenuState { One = p != null, Pets = set.Count, Running = troupe != null, AutoStart = AutoStart.On, Hidden = gate.Hidden || AllAway, ByUser = gate.ByUser || AllAway, Why = gate.Hidden ? gate.Why : "Hidden by you" };
            List<Pet> who = Who(p);
            s.Title = who.Count == 1 ? troupe.FedLine(who[0]) : who.Count == 0 ? "Desk Pets" : "All pets";
            s.AllAsleep = who.Count > 0;
            foreach (Pet q in who) { if (!q.Mind.Sleeping && !q.Mind.SleepOrdered) s.AllAsleep = false; s.Size = q == who[0] || s.Size == q.Choice.Size ? q.Choice.Size : 0; }
            return s;
        }
        List<Pet> Who(Pet p) { return troupe != null ? troupe.Who(p) : new List<Pet>(); }
        bool AllAway { get { return troupe != null && troupe.AllAway; } }

        void Fill(ContextMenuStrip m, Pet p)
        {
            while (m.Items.Count > 0) { ToolStripItem i = m.Items[0]; m.Items.RemoveAt(0); i.Dispose(); }
            Add(m.Items, MenuModel.Make(State(p)), p);
        }
        void Add(ToolStripItemCollection to, List<MenuLine> lines, Pet p)
        {
            foreach (MenuLine l in lines)
            {
                if (l.Text == "-") { to.Add(new ToolStripSeparator()); continue; }
                ToolStripMenuItem i = new ToolStripMenuItem(l.Text.Replace("&", "&&")) { Enabled = l.Enabled, Checked = l.Ticked };
                if (l.More != null) Add(i.DropDownItems, l.More, p);
                else if (l.Do != Do.Nothing) { MenuLine now = l; i.Click += delegate { Act(now.Do, now.Value, p, Cursor.Position); }; }
                to.Add(i);
            }
        }

        /// <summary>For the menus of a pet and of the icon, and for the floating menu. at: where "Come here" is.</summary>
        void Act(Do what, int value, Pet p, Point at)
        {
            if (troupe != null && p != null && !troupe.Pets.Contains(p)) p = null;
            MoveOn();
            switch (what)
            {
                case Do.Chooser: WantChooser(); return;
                case Do.Bigger: foreach (Pet q in Who(p)) SetSize(q, q.Choice.Size + 1, p == null); break;
                case Do.Smaller: foreach (Pet q in Who(p)) SetSize(q, q.Choice.Size - 1, p == null); break;
                case Do.Size: foreach (Pet q in Who(p)) SetSize(q, value, p == null); break;
                case Do.Count: if (value != set.Count) { set.Count = value; Save(); LetOut(); } return;
                case Do.FeedAll: Act(Do.Feed, 0, null, at); return;
                case Do.Feed: case Do.Come: case Do.Fly: case Do.Play: case Do.Sleep: case Do.Wake: case Do.PetHide: case Do.PetShow:
                    if (troupe == null || gate.ByRule) return;
                    bool back = gate.ByUser;
                    troupe.See(world); troupe.Order(what, p, at.X, at.Y, gate);
                    if (back) Arrange();
                    foreach (PetView v in views) v.Draw();        // hidden or back at once
                    panelWindow.Refresh(world); Tip(); break;
                case Do.Menu: panel.ShowBig(); panelWindow.Refresh(world); return;
                case Do.HideHour: gate.HideByUser(Now + 3600000); Arrange(); return;
                case Do.Hide: gate.HideByUser(-1); Arrange(); return;
                case Do.Show: if (troupe != null) troupe.Order(Do.PetShow, null, 0, 0, gate); gate.ShowByUser(); Arrange(); return;
                case Do.AutoStart: SetAutoStart(!AutoStart.On); return;
                case Do.About: OpenAbout(); return;
                case Do.Quit: Quit(); return;
            }
            foreach (Pet q in Who(p)) Touched(q);
        }

        void SetSize(Pet p, int size) { SetSize(p, size, false); }
        void SetSize(Pet p, int size, bool each)
        {
            if (set.SameSize && !each) { foreach (Pet q in Who(null)) SetSize(q, size, true); return; }
            MoveOn(); p.Choice.Size = Settings.Fit(size); p.Mind.Resized(); SaveSoon(); Touched(p);
        }

        void OpenAbout()
        {
            if (gate.ByRule) return;
            if (about != null) { about.Open(false); return; }
            List<string> lines = new List<string>();
            foreach (Pet p in Who(null)) lines.Add(troupe.FedLine(p));
            if (lines.Count == 0) lines.Add("No pet is out yet.");
            if (lib.Skipped.Count > 0) lines.Add(lib.Skipped.Count + " pet file(s) could not be read, see log.txt.");
            about = new AboutForm(Program.Version, lines, world.At(Cursor.Position.X, Cursor.Position.Y));
            about.FormClosed += delegate { AboutForm a = about; about = null; a.Dispose(); };
            about.Open(false);
        }

        // ---- settings, faults, the end
        void SaveSoon() { saveAt = Now + 1000; }
        void Save() { saveAt = -1; try { set.Save(folder); } catch (Exception e) { Log.Write("The settings could not be saved: " + e.Message); } }

        /// <summary>A fault: note it and go on; let the pets out afresh when it keeps coming, and close quietly when that does not help.</summary>
        public void Fault(Exception e)
        {
            Log.Write(e.ToString());
            try
            {
                faults.Add(Now); faults.RemoveAll(delegate(double t) { return Now - t > 60000; });
                if (faults.Count >= 12) Quit(); else if (faults.Count % 4 == 0 && set.Started) LetOut();
            }
            catch (Exception x) { Log.Write(x.ToString()); Environment.Exit(1); }
        }

        void Quit()
        {
            if (quitting) return;
            quitting = true; watch.Stop(); move.Stop();
            if (set.Started) Save();
            foreach (IntPtr h in hooks) Native.UnhookWinEvent(h);
            TakeIn(); panelWindow.Dispose(); tray.Visible = false; tray.Dispose();
            if (chooser != null) chooser.Close();
            if (about != null) about.Close();
            ExitThread();
        }
    }
}
