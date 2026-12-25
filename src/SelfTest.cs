// DeskPets.exe --selftest <folder> [pet ids]: checks the rules on a pretend desktop and draws pictures, without any window.
// It writes only into the folder: no registry, no real settings.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Globalization;
using System.IO;
using System.Text;

namespace DeskPets
{
    static class SelfTest
    {
        static readonly StringBuilder report = new StringBuilder();
        static readonly Dictionary<string, int> bad = new Dictionary<string, int>();
        static int checks, wrong;
        static string folder;

        static void Say(string s) { report.AppendLine(s); }
        static readonly Dictionary<string, string> example = new Dictionary<string, string>();
        static void Check(bool ok, string what, string where = null)
        {
            checks++;
            if (ok) return;
            wrong++; int n; bad.TryGetValue(what, out n); bad[what] = n + 1;
            if (n == 0) example[what] = where;
        }
        static bool Part(string name, Action a)
        {
            int before = wrong; Stopwatch s = Stopwatch.StartNew();
            try { a(); } catch (Exception e) { Check(false, name + " stopped: " + e); }
            Say((wrong == before ? "ok     " : "WRONG  ") + name + "  (" + (s.ElapsedMilliseconds / 1000.0).ToString("0.0", CultureInfo.InvariantCulture) + " s)");
            return wrong == before;
        }

        public static int Run(string[] args)
        {
            Ui.Allowed = false;                                   // whatever happens: no window, no tray icon
            if (args.Length < 2) return 2;
            folder = Path.GetFullPath(args[1]);
            Directory.CreateDirectory(folder);
            CultureInfo.DefaultThreadCurrentCulture = System.Threading.Thread.CurrentThread.CurrentCulture = CultureInfo.InvariantCulture;
            Say("Desk Pets " + Program.Version + " self-test, " + DateTime.Now.ToString("yyyy-MM-dd HH:mm"));
            try
            {
                Library lib = Library.Load(null);
                Say(lib.Pets.Count + " pets in the program: " + string.Join(", ", lib.Pets.ConvertAll<string>(delegate(PetArt a) { return a.Id; }).ToArray()));
                foreach (string s in lib.Skipped) { Say("skipped " + s); Check(false, "a packed pet file is not right: " + s); }
                List<PetArt> todo = new List<PetArt>();
                for (int i = 2; i < args.Length; i++) { PetArt a = lib.Find(args[i]); Check(a != null, "no such pet: " + args[i]); if (a != null) todo.Add(a); }
                if (args.Length == 2) todo.AddRange(lib.Pets);
                Say("");
                Part("no window can be made in this run", NoWindows);
                Part("hiding: Remote Desktop, full screen, five seconds", Hiding);
                Part("window edges and floors", Edges);
                Part("settings: saved, read back, broken file set aside, limits", SettingsFile);
                Part("menu in every state", Menus);
                Part("floating menu: who, every action, hidden pets, small and big, Remote Desktop, no focus", delegate { FloatingMenu(lib); });
                Part("floating menu: double clicks, other pets and screens, an old settings file", delegate { MenuTrouble(lib); });
                Part("floating menu: \"Come here\" at any moment", delegate { ComeAlways(lib); });
                Part("tummy over simulated hours, feed button", Tummies);
                Part("chooser by mouse and keyboard", delegate { Chooser(lib); });
                Part("pet files: broken ones refused, extra folder", delegate { Files(lib); });
                Part("a pet without eat, beg and food", delegate { Bare(lib); });
                Part("the real desktop, read only", RealDesk);
                Say("");
                foreach (PetArt a in todo) { PetArt one = a; Part("10 minutes x 9: " + a.Id, delegate { TenMinutes(lib, one); }); }
                Say("");
                Say(string.Format(CultureInfo.InvariantCulture, "steps a second while moving {0:0.0}, while sitting {1:0.0}, asleep {2:0.0}; {3:0.0} simulated hours, together: {4} greetings, {5} walks behind each other, {6} side by side asleep",
                    steps[0] / Math.Max(1, time[0]) * 1000, steps[1] / Math.Max(1, time[1]) * 1000, steps[2] / Math.Max(1, time[2]) * 1000, simulated / 3600000, scenes[0], scenes[1], scenes[2]));
                Say(string.Format(CultureInfo.InvariantCulture, "two resting pets stood in each other for {0:0.0}% of the time", 100 * tooNear / Math.Max(1, restTime)));
                Check(steps[0] / Math.Max(1, time[0]) * 1000 <= 34, "too many steps while moving");
                Check(steps[1] / Math.Max(1, time[1]) * 1000 <= 4, "too many steps while sitting");
                Check(tooNear / Math.Max(1, restTime) < 0.1, "resting pets stand in each other");
                Check(scenes[0] > 0 && scenes[1] > 0 && scenes[2] > 0, "the pets do nothing together");
                Say("");
                Part("pictures", delegate { Pictures(lib, todo); });
            }
            catch (Exception e) { Check(false, "stopped: " + e); }
            Say("");
            foreach (KeyValuePair<string, int> b in bad) Say("WRONG: " + b.Key + (b.Value > 1 ? "  (" + b.Value + " times)" : "") + (example[b.Key] == null ? "" : "\r\n         first: " + example[b.Key]));
            Say(wrong == 0 ? "ALL RIGHT: " + checks + " checks" : wrong + " of " + checks + " checks went wrong");
            File.WriteAllText(Path.Combine(folder, "report.txt"), report.ToString(), new UTF8Encoding(false));
            try { Console.Out.Write(report.ToString()); Console.Out.Flush(); } catch (Exception) { }
            return wrong == 0 ? 0 : 1;
        }

        // ---------------------------------------------------------------- the rules by themselves
        static void NoWindows()
        {
            Check(Program.Refused(0, "1") == 3 && Program.Refused(1, "1") == 3 && Program.Refused(0, null) == 0 && Program.Refused(1, null) == 2, "DESKPETS_NO_UI is not obeyed");
            Action[] all = { delegate { new LayeredWindow(false); }, delegate { new AboutForm("", new List<string>(), null); }, delegate { new ChooserForm(null, null); }, delegate { new App(null, null, null); }, delegate { new PetMenuWindow(null); }, delegate { AutoStart.On = false; } };
            foreach (Action a in all) { bool refused = false; try { a(); } catch (InvalidOperationException) { refused = true; } Check(refused, "a window could be made in the self-test"); }
        }

        static DeskState Desk(params WinInfo[] front)
        {
            DeskState d = new DeskState();
            d.Screens.Add(new ScreenInfo { Name = "one", Bounds = new Box(0, 0, 1920, 1080), Work = new Box(0, 0, 1920, 1032), Primary = true });
            d.Windows.AddRange(front); if (front.Length > 0) d.Foreground = front[0].Id;
            d.Windows.Add(new WinInfo { Id = 900, Rect = new Box(0, 0, 1920, 1080), Class = "Progman", Process = "explorer", Tool = true, Caption = false });
            return d;
        }
        static WinInfo W(long id, int l, int t, int r, int b) { return new WinInfo { Id = id, Rect = new Box(l, t, r, b), Class = "X", Process = "x" }; }
        static WinInfo Rdp(int l, int t, int r, int b) { WinInfo w = W(50, l, t, r, b); w.Class = "TscShellContainerClass"; w.Process = "mstsc"; w.Caption = false; return w; }

        static void Hiding()
        {
            WinInfo bar = W(1, 0, 1032, 1920, 1080); bar.Class = "Shell_TrayWnd"; bar.Tool = true; bar.Caption = false;
            WinInfo max = W(2, 0, 0, 1920, 1032); max.Zoomed = true;
            Func<DeskState, string> why = DeskRules.HideReason;
            Check(why(Desk()) == null, "an empty desktop hides the pets");
            Check(why(Desk(max)) == null, "a maximised window hides the pets");
            Check(why(Desk(Rdp(0, 0, 1920, 1080))) != null, "a full Remote Desktop does not hide the pets");
            Check(why(Desk(Rdp(100, 100, 900, 700))) != null, "a Remote Desktop window does not hide the pets");
            Check(why(Desk(bar, max, Rdp(0, 0, 1920, 1080))) == null, "a completely covered Remote Desktop hides the pets");
            Check(why(Desk(max, Rdp(0, 0, 1920, 1080))) != null, "a strip of 48 rows of the Remote Desktop is not seen");
            Check(why(Desk(W(3, 0, 0, 960, 1080), W(4, 961, 0, 1920, 1080), Rdp(0, 0, 1920, 1080))) != null, "one column of the Remote Desktop is not seen");
            Check(why(Desk(W(3, 0, 0, 960, 1080), W(4, 960, 0, 1920, 1080), Rdp(0, 0, 1920, 1080))) == null, "a Remote Desktop covered by two windows hides the pets");
            WinInfo glass = W(5, 0, 0, 1920, 1080); glass.Layered = true; glass.Zoomed = true;
            Check(why(Desk(glass, Rdp(0, 0, 900, 700))) != null, "a see-through window counts as a cover");
            WinInfo r = Rdp(0, 0, 900, 700); r.Minimised = true; Check(why(Desk(r)) == null, "a minimised Remote Desktop hides the pets");
            r = Rdp(0, 0, 900, 700); r.Cloaked = true; Check(why(Desk(r)) == null, "a cloaked Remote Desktop hides the pets");
            r = Rdp(3000, 0, 3900, 700); Check(why(Desk(r)) == null, "a Remote Desktop off the screens hides the pets");
            r = W(6, 0, 0, 900, 700); r.Process = "msrdc"; Check(why(Desk(r)) != null, "msrdc is not known");
            r = W(6, 0, 0, 900, 700); r.Process = "mstsc"; Check(why(Desk(r)) != null, "mstsc is not known by its name");
            r = W(6, 0, 0, 900, 700); r.Class = "TscShellContainerClass"; Check(why(Desk(r)) != null, "the window class is not known");
            WinInfo full = W(7, 0, 0, 1920, 1080); full.Caption = false;
            Check(why(Desk(full)) != null, "a full-screen program does not hide the pets");
            Check(why(Desk(W(8, 10, 10, 500, 500), full)) != null, "a full-screen program behind a small window does not hide the pets");
            Check(why(Desk(W(8, 0, 0, 1920, 1080), full)) != null, "a window without a frame over the whole screen is not full screen");
            Check(why(Desk(bar, max, full)) == null, "a completely covered full-screen program hides the pets");
            Check(why(Desk(max, full)) != null, "a strip of a full-screen program is not seen");
            WinInfo typing = W(14, 0, 0, 1920, 1080); typing.Process = "textinputhost"; typing.Caption = false;
            Check(why(Desk(typing, Rdp(0, 0, 1920, 1080))) != null, "a window of Windows itself in front hides the Remote Desktop from the rule");
            Check(why(Desk(typing, full)) != null, "a window of Windows itself in front hides a full-screen program from the rule");
            WinInfo veil = W(15, 0, 0, 1920, 1080); veil.Layered = true; veil.Caption = false; Check(why(Desk(W(8, 10, 10, 500, 500), veil)) == null, "a see-through window behind an ordinary one counts as full screen");
            WinInfo app = W(16, 0, 0, 1920, 1080); app.Zoomed = true; Check(why(Desk(app)) != null, "a program that covers the taskbar too is not full screen");
            WinInfo hiddenBarMax = W(9, 0, 0, 1920, 1080); hiddenBarMax.Zoomed = true; DeskState noBar = Desk(hiddenBarMax); noBar.Screens[0].Work = noBar.Screens[0].Bounds; Check(why(noBar) == null, "a maximised window with a hidden taskbar counts as full screen");
            WinInfo start = W(9, 0, 0, 1920, 1080); start.Process = "searchhost"; start.Caption = false; Check(why(Desk(start)) == null, "the start menu counts as full screen");
            DeskState two = Desk(W(8, 10, 10, 500, 500)); two.Screens.Add(new ScreenInfo { Name = "two", Bounds = new Box(1920, 0, 3840, 1080), Work = new Box(1920, 0, 3840, 1032) });
            WinInfo film = W(12, 1920, 0, 3840, 1080); film.Caption = false; two.Windows.Insert(1, film);
            Check(why(two) != null, "a full-screen film on the second screen does not hide the pets");
            DeskState f = Desk(); f.Failed = true; Check(why(f) != null, "an unreadable desktop does not hide the pets");

            HideGate g = new HideGate(); g.Update(0, null); Check(!g.Hidden, "hidden without a reason");
            g.Update(1000, "x"); Check(g.Hidden, "not hidden at once");
            g.Update(2000, null); g.Update(6900, null); Check(g.Hidden, "back before five seconds");
            g.Update(6950, "x"); g.Update(7100, null); g.Update(11900, null); Check(g.Hidden, "the five seconds did not start again");
            g.Update(12100, null); Check(!g.Hidden, "not back after five seconds");
            g.HideByUser(3600000); g.Update(3599000, null); Check(g.Hidden, "back before the hour was over"); g.Update(3600001, null); Check(!g.Hidden, "not back after an hour");
            g.HideByUser(-1); g.Update(9e9, null); Check(g.Hidden, "Hide did not last"); g.ShowByUser(); Check(!g.Hidden, "Show does nothing");
            g.Update(9e9, "x"); g.ShowByUser(); Check(g.Hidden, "Show switched the rule off");
        }

        /// <summary>One look at the real desktop, as the program takes it five times a second. It only reads.</summary>
        static void RealDesk()
        {
            DesktopScan scan = new DesktopScan(); DeskState d = scan.Read(); Stopwatch s = Stopwatch.StartNew();
            for (int i = 0; i < 20; i++) d = scan.Read();
            double ms = s.Elapsed.TotalMilliseconds / 20;
            Check(!d.Failed && d.Screens.Count > 0 && d.Windows.Count > 0, "the desktop cannot be read"); Check(ms < 40, "one look takes too long: " + ms.ToString("0.0") + " ms");
            World w = DeskRules.MakeWorld(d);
            Say(string.Format("       {0} screen(s), {1} windows, {2} edges to walk on, {3:0.0} ms for one look; now: {4}", d.Screens.Count, d.Windows.Count, w.Ledges.Count, ms, DeskRules.HideReason(d) ?? "the pets could be out"));
        }

        static void Edges()
        {
            World w = DeskRules.MakeWorld(Desk(W(2, 500, 300, 900, 700), W(3, 200, 400, 1200, 900)));
            Check(w.Ledges.Count == 3, "wrong number of window edges: " + w.Ledges.Count);
            Check(w.Screens[0].Floor == 1032, "the floor is not the top of the taskbar");
            int a = 0; foreach (Ledge l in w.Ledges) if (l.Id == 3) { a++; Check(l.Y == 400 && (l.X0 == 200 && l.X1 == 500 || l.X0 == 900 && l.X1 == 1200), "a covered part of an edge can be walked on"); }
            Check(a == 2, "the edge behind another window is not in two parts");
            WinInfo max = W(2, 0, 0, 1920, 1032); max.Zoomed = true; Check(DeskRules.MakeWorld(Desk(max)).Ledges.Count == 0, "a maximised window has an edge");
            DeskState d = Desk(); d.Screens[0].Work = d.Screens[0].Bounds; d.Bars.Add(new Box(0, 1032, 1920, 1080)); Check(DeskRules.MakeWorld(d).Screens[0].Floor == 1032, "a taskbar that slid out is not the floor");
            d.Bars[0] = new Box(0, 1078, 1920, 1126); Check(DeskRules.MakeWorld(d).Screens[0].Floor == 1080, "a hidden taskbar is the floor");
            d.Bars[0] = new Box(0, 0, 62, 1080); Check(DeskRules.MakeWorld(d).Screens[0].Floor == 1080, "a taskbar on the side is the floor");
        }

        static void SettingsFile()
        {
            string dir = Path.Combine(folder, "settings test " + DateTime.Now.ToString("HHmmss fff")); string note;
            Settings s = Settings.Load(dir, 4, out note);
            Check(note == null && s.Count == 1 && s.Pets[0].Pet == "bunny" && s.Pets[0].Size == 4 && !s.Started, "the first settings are wrong");
            s.Count = 9; Check(s.Count == 3, "more than 3 pets"); s.Count = 0; Check(s.Count == 1, "less than 1 pet"); s.Count = 2;
            s.SetSize(0, 99); Check(s.Pets[0].Size == 8 && s.Pets[1].Size == 4, "size limits"); s.SetSize(0, -4); Check(s.Pets[0].Size == 1, "size limits");
            s.SameSize = true; s.SetSize(1, 5); Check(s.Pets[0].Size == 5 && s.Pets[2].Size == 5, "Same size for all does not move the others"); s.SameSize = false;
            s.Pets[1] = new PetChoice { Pet = "bunny", Colour = "grey", Size = 7 }; s.HideWhileFiles.Add(@"C:\x\stop ünï.txt"); s.Started = true;
            DateTime t = new DateTime(2026, 12, 24, 10, 0, 0, DateTimeKind.Utc);
            s.TummyOf(0, t).Feed(t); s.TummyOf(1, t).Feed(t); s.TummyOf(1, t).Feed(t);
            s.Save(dir); s.Save(dir);
            Settings b = Settings.Load(dir, 3, out note);
            Check(note == null && b.Count == 2 && b.Started && !b.SameSize && b.Pets[1].Colour == "grey" && b.Pets[1].Size == 7 && b.HideWhileFiles.Count == 1 && b.HideWhileFiles[0] == s.HideWhileFiles[0], "the settings are not read back as saved");
            Check(b.TummyOf(0, t).FedToday(t) == 1 && b.TummyOf(1, t).FedToday(t) == 2 && b.Tummies.Count == 2 && b.TummyOf(0, t).Lively(t.AddMinutes(3)), "the tummies are not read back as saved");
            string file = Path.Combine(dir, "settings.json");
            foreach (string junk in new[] { "{\"count\": 2, ", "[1,2]", "" })
            {
                File.WriteAllText(file, junk); Settings c = Settings.Load(dir, 3, out note);
                Check(note != null && c.Count == 1 && !File.Exists(file), "a broken settings file is not set aside"); System.Threading.Thread.Sleep(3);
            }
            Check(Directory.GetFiles(dir, "settings broken*.json").Length == 3, "the broken files are not kept");
            File.WriteAllText(file, "{\"count\":77,\"pets\":[{\"pet\":\"gone\",\"size\":-5},7,null],\"tummies\":{\"bunny\":{\"at\":\"rubbish\"}},\"hideWhileFiles\":3}");
            Settings odd = Settings.Load(dir, 3, out note); odd.Check(Library.Load(null)); Check(odd.Count == 3 && odd.Pets[0].Size == 1 && odd.Pets[0].Pet != "gone", "odd values are not put right");
            string was = Log.Folder; Log.Folder = dir;
            for (int i = 0; i < 400; i++) Log.Write(new string('x', 1000));
            Log.Folder = was; long size = new FileInfo(Path.Combine(dir, "log.txt")).Length; Check(size <= Log.Most && size > 50000, "log.txt has " + size + " bytes");
        }

        static void Menus()
        {
            for (int pets = 1; pets <= 3; pets++) foreach (bool one in new[] { true, false }) for (int size = 0; size <= 8; size++) for (int bits = 0; bits < 16; bits++)
            {
                MenuState s = new MenuState { Title = "Bunny", One = one, Pets = pets, Size = size, Running = true, AllAsleep = (bits & 1) != 0, AutoStart = (bits & 2) != 0, Hidden = (bits & 4) != 0, ByUser = (bits & 12) == 12, Why = "Hidden: x" };
                Dictionary<Do, MenuLine> m = new Dictionary<Do, MenuLine>(); int ticks = 0, counts = 0;
                foreach (MenuLine l in MenuModel.Make(s)) { m[l.Do] = l; if (l.More != null) foreach (MenuLine k in l.More) { if (k.Do == Do.Size && k.Ticked) { ticks++; Check(k.Value == size, "wrong size ticked"); } if (k.Do == Do.Count) { counts++; Check(k.Value >= 1 && k.Value <= 3 && k.Ticked == (k.Value == pets), "wrong number ticked"); } if (k.Do != Do.Nothing && k.Do != Do.Size && k.Do != Do.Count) m[k.Do] = k; } }
                foreach (Do d in new[] { Do.Chooser, Do.Bigger, Do.Smaller, Do.Come, Do.Fly, Do.Play, Do.Menu, Do.HideHour, Do.AutoStart, Do.About, Do.Quit }) Check(m.ContainsKey(d), "the menu has no " + d);
                Check(ticks == (size == 0 ? 0 : 1) && counts == 3, "sizes or numbers in the menu");
                Check(m[Do.Bigger].Enabled == (size != 8) && m[Do.Smaller].Enabled == (size != 1), "Bigger or Smaller at the end");
                Check(m.ContainsKey(Do.Wake) == s.AllAsleep && m.ContainsKey(Do.Sleep) != s.AllAsleep, "Sleep or Wake up");
                Check(m.ContainsKey(Do.Show) == s.ByUser && m.ContainsKey(Do.Hide) != s.ByUser, "Hide or Show");
                Check(m[Do.Fly].Enabled != s.Hidden && m[Do.AutoStart].Ticked == s.AutoStart, "menu while hidden");
                Check(m.ContainsKey(Do.Feed) == (one || pets == 1) && m.ContainsKey(Do.FeedAll) == (pets > 1), "Feed and Feed all");
                Check(m[Do.Quit].Enabled && m[Do.Chooser].Enabled, "Quit or Change pets cannot be used");
            }
        }

        /// <summary>The floating menu as in App, with three calm pets on the pretend desktop.</summary>
        sealed class Bench
        {
            public readonly Settings Set = Settings.Fresh(3); public readonly HideGate Gate = new HideGate(); public readonly Troupe Troupe; public readonly PetMenu Menu; public readonly World World;
            public int Orders; public Point To = new Point(960, 300);
            public Bench(Library lib, int seed, int pets = 3)
            {
                Set.Count = pets; Set.Check(lib); World = DeskRules.MakeWorld(new FakeDesk(0).At(0)); DateTime t = new DateTime(2026, 12, 25, 9, 0, 0, DateTimeKind.Utc);
                Troupe = new Troupe(lib, Set, World, new Random(seed), delegate { return t; });
                Menu = new PetMenu(Set, Gate) { Troupe = Troupe };
                Menu.Order += delegate(Do d, Pet p) { Orders++; Troupe.Order(d, p, To.X, To.Y, Gate); };
            }
            public bool Run(double ms, Func<bool> stop) { for (double t = 0; t < ms; t += 33) { Troupe.Step(33); if (stop != null && stop()) return true; } return false; }
            public void Calm() { Check(Run(300000, delegate { return Troupe.Pets.TrueForAll(delegate(Pet p) { return p.Mind.Idle; }); }), "the pets are never calm together"); }
            public void Press(string id) { PetMenu.Spot s = Menu.ById(id); Check(s != null, "the floating menu has no " + id); if (s != null) Menu.Click(Menu.At(s.R.X + s.R.Width / 2, s.R.Y + s.R.Height / 2)); }
        }

        static bool Has(Do d, Mind m)
        {
            switch (d)
            {
                case Do.Feed: return m.Food != null; case Do.Play: return m.Playing; case Do.Fly: return m.Doing == "fly"; case Do.Come: return m.HasGoal;
                case Do.Sleep: return m.SleepOrdered; case Do.Wake: return !m.Sleeping && !m.SleepOrdered; case Do.PetHide: return m.Away; default: return !m.Away;
            }
        }

        static void FloatingMenu(Library lib)
        {
            // Who and what: every action, for all and for each one alone, from calm (Wake: all asleep; Show: all hidden).
            Do[] deeds = { Do.Feed, Do.Play, Do.Fly, Do.Come, Do.Sleep, Do.Wake, Do.PetHide, Do.PetShow };
            int seed = 1;
            foreach (Do d in deeds) foreach (string who in new[] { "all", "pet0", "pet1", "pet2" })
            {
                Bench b = new Bench(lib, seed++); b.Calm(); Check(b.Menu.Only == null, "All is not the choice at the start");
                if (d == Do.Wake) { b.Press("doSleep"); b.Run(500, null); } if (d == Do.PetShow) b.Press("doPetHide");
                b.Press(who); Pet only = b.Menu.Only; Check(who == "all" ? only == null : only == b.Troupe.Pets[who[3] - '0'], "the wrong pet is chosen: " + who);
                b.Press("do" + d);
                foreach (Pet p in b.Troupe.Pets) Check(Has(d, p.Mind) == (only == null || p == only), d + " for " + who + " is wrong for a pet", p.Art.Id + ": " + p.Mind.Doing);
                Check(!b.Menu.Can(Do.PetHide) == b.Troupe.Who(only).TrueForAll(delegate(Pet p) { return p.Mind.Away; }), "Hide is not true to the screen");
                Check(b.Menu.Can(Do.PetShow) == b.Troupe.Who(only).Exists(delegate(Pet p) { return p.Mind.Away; }), "Show is not true to the screen");
                if (d == Do.Play) { Pet q = only ?? b.Troupe.Pets[0]; int jumps = 0; double x = q.Mind.X, least = 1e9; b.Troupe.Toy(1500); b.Run(20000, delegate { if (q.Mind.Doing == "happy") jumps++; least = Math.Min(least, Math.Abs(q.Mind.X - q.Mind.ToyX)); return !q.Mind.Playing; }); Check(!q.Mind.Playing && jumps > 0 && least < Math.Abs(x - q.Mind.ToyX) + 1, "playing does not end, or without a jump"); }
                if (d == Do.Fly) { Pet q = only ?? b.Troupe.Pets[0]; Check(b.Run(5000, delegate { return q.Mind.On == On.Air; }), "it does not fly"); Check(b.Run(120000, delegate { return q.Mind.Grounded; }), "it does not come down"); }
            }
            foreach (PetArt a in lib.Pets)
            {
                Bench b = new Bench(lib, seed++, 1); b.Set.Pets[0].Pet = a.Id; b.Set.Pets[0].Colour = ""; Troupe t = new Troupe(lib, b.Set, b.World, new Random(seed), delegate { return new DateTime(2026, 12, 25); });
                for (int i = 0; i < 9000 && !t.Pets[0].Mind.Idle; i++) t.Step(33);
                t.Order(Do.Fly, null, 0, 0, b.Gate); bool up = false; for (int i = 0; i < 200; i++) { t.Step(33); up |= t.Pets[0].Mind.On == On.Air && t.Pets[0].Mind.Y < t.Pets[0].Mind.Screen.Floor - 60; } Check(up, "Fly does not lift the " + a.Id);
            }
            // Hidden, by this menu or by "Hide" of the other menus: an action brings back the chosen one and nobody else.
            foreach (bool gate in new[] { true, false }) foreach (Do d in deeds)
            {
                if (d == Do.PetHide || d == Do.Wake) continue;
                Bench b = new Bench(lib, seed++); b.Calm(); if (gate) b.Gate.HideByUser(50000); else b.Press("doPetHide");
                Check(b.Menu.Showing && b.Menu.Troupe.Pets.TrueForAll(b.Menu.Hidden) && !b.Menu.Can(Do.PetHide) && b.Menu.Can(Do.PetShow), "the menu does not see that all are hidden");
                b.Press("pet1"); b.Press("do" + d);
                Check(!b.Gate.Hidden && !b.Menu.Hidden(b.Troupe.Pets[1]) && b.Menu.Hidden(b.Troupe.Pets[0]) && b.Menu.Hidden(b.Troupe.Pets[2]), d + " does not bring back the hidden pet, or the others too");
                Check(d == Do.PetShow || Has(d, b.Troupe.Pets[1].Mind), d + " is lost when the pet was hidden");
                double x = b.Troupe.Pets[0].Mind.X; b.Run(9000, null); Check(b.Troupe.Pets[0].Mind.X == x, "a hidden pet walks");
                b.Troupe.Return(49999); Check(b.Troupe.Pets[0].Mind.Away, "back too early"); b.Troupe.Return(50001); Check(b.Troupe.Pets[0].Mind.Away != gate, "\"Hide for one hour\" is lost for the others");
            }
            // Wake only when somebody sleeps.
            Bench w = new Bench(lib, 900); w.Calm(); Check(!w.Menu.Can(Do.Wake) && w.Menu.Can(Do.Sleep), "Wake can be used when nobody sleeps");
            w.Press("doWake"); Check(w.Orders == 0, "a grey button does something");
            w.Press("pet2"); w.Press("doSleep"); Check(w.Menu.Can(Do.Wake) && !w.Menu.Can(Do.Sleep), "Wake cannot be used for a sleeping pet"); w.Press("pet0"); Check(!w.Menu.Can(Do.Wake), "Wake can be used for the wrong pet"); w.Press("all"); Check(w.Menu.Can(Do.Wake) && w.Menu.Can(Do.Sleep), "Wake or Sleep for all");
            foreach (PetMenu.Spot s in w.Menu.Spots()) Check(w.Menu.Tip(s).Length > 5 && s.R.Right <= PetMenu.BaseW && s.R.Bottom <= PetMenu.BaseH, "a button without an explanation or outside: " + s.Id);
            // One, two or three pets in the row, and All.
            for (int n = 1; n <= 3; n++) Check(new Bench(lib, n, n).Menu.Spots().FindAll(delegate(PetMenu.Spot s) { return s.Id == "all" || s.Id.StartsWith("pet"); }).Count == n + 1, "the row of pets");
            // Small and big, the place, and all of it after a new start.
            int told = 0; w.Menu.Changed += delegate { told++; }; double z;
            string dir = Path.Combine(folder, "settings test menu " + DateTime.Now.ToString("HHmmss fff")), note;
            w.Set.Save(dir); Settings r = Settings.Load(dir, 3, out note); Check(!r.MenuSmall && r.MenuAt == null, "the first place of the menu");
            Box first = w.Menu.Place(w.World, out z); Check(w.World.Main.Work.Covers(first), "the first place is outside");
            w.Menu.PutAt(new Point(1850, 1000)); w.Press("title"); Box pill = w.Menu.Place(w.World, out z); Check(w.Menu.Small && pill.W == PetMenu.PillW && w.World.Main.Work.Covers(pill), "a click on the title does not make it small");
            w.Set.Save(dir); r = Settings.Load(dir, 3, out note); Check(note == null && r.MenuSmall && r.MenuAt == new Point(1850, 1000) && told == 2, "small or its place is not remembered");
            w.Press("title"); Box big = w.Menu.Place(w.World, out z); Check(!w.Menu.Small && w.World.Main.Work.Covers(big) && w.Set.MenuAt == new Point(1850, 1000), "a click on the pill does not make it big on the screen");
            w.Set.Save(dir); Check(!Settings.Load(dir, 3, out note).MenuSmall, "big is not remembered"); w.Press("shrink"); Check(w.Menu.Small, "the small button");
            w.Menu.PutAt(new Point(90000, -90000)); bool on = false; foreach (ScreenInfo s in w.World.Screens) on |= s.Work.Covers(w.Menu.Place(w.World, out z)); Check(on, "the menu is lost when its screen is gone");
            w.Menu.ShowBig(); Check(!w.Menu.Small && w.Menu.Showing, "Show the menu"); w.Press("close"); Check(!w.Menu.Showing, "the close button"); w.Menu.ShowBig(); Check(w.Menu.Showing, "Show the menu after closing");
            // Hidden together with the pets, all through the pretend desktop.
            for (int kind = 0; kind < 3; kind++)
            {
                Bench b = new Bench(lib, 950 + kind); FakeDesk desk = new FakeDesk(kind); int gone = 0;
                for (double t = 0; t < FakeDesk.Length; t += 200)
                {
                    b.Gate.Update(t, DeskRules.HideReason(desk.At(t)) ?? desk.FileReason(t)); bool must = false; if (!b.Menu.Showing) gone++;
                    foreach (object[] m in FakeDesk.MustHide) if (t >= (double)m[0] && t < (double)m[1] + 4900) must = true;
                    Check(!must || !b.Menu.Showing, "the menu is there while the pets must be hidden"); Check(b.Menu.Showing == !b.Gate.ByRule, "the menu does not follow the rule");
                }
                Check(gone > 100, "the rule never hid the menu"); Check(b.Menu.Showing, "the menu does not come back");
            }
            // It never takes the keyboard: no activation, tool window, always on top.
            Check((LayeredWindow.ExStyle(false) & 0x08000088) == 0x08000088 && (LayeredWindow.ShowFlags & 0x10) != 0 && LayeredWindow.NoFocusOnClick == 3, "the window could take the focus");
        }

        /// <summary>What can go wrong around the floating menu: double clicks, other pets while it is open, other screens, an old settings file.</summary>
        static void MenuTrouble(Library lib)
        {
            double z; string note; int now = int.MaxValue - 70000;      // the clock of Windows starts again at its lowest number
            // A double click: the window changes under the mouse, the second click must not press what lies there now.
            for (int x = 0; x < 1920; x += 60) for (int y = 0; y < 1032; y += 43) foreach (bool small in new[] { true, false })
            {
                Bench b = Benches(lib, 3); b.Set.MenuAt = new Point(x, y); b.Set.MenuSmall = small; int orders = b.Orders, who = b.Menu.Target;
                bool quit = false; Action<Do, Pet> seen = delegate { quit = true; }; b.Menu.Order += seen;
                Box a = b.Menu.Place(b.World, out z); int px = a.L + 60, py = a.T + 20;
                now = unchecked(now + 60000);
                foreach (int time in new[] { now, unchecked(now + 250) }) { a = b.Menu.Place(b.World, out z); b.Menu.Click(b.Menu.At((px - a.L) / z, (py - a.T) / z), time); }
                Check(b.Menu.Small != small && !quit && b.Menu.Open && b.Menu.Target == who, "a double click on the title presses something else", (small ? "pill at " : "menu at ") + x + "," + y + (quit ? ": a button" : ""));
                b.Menu.Order -= seen; b.Menu.ShowBig(); b.Menu.Target = -1; b.Menu.Open = true;
            }
            // All, with one and with two pets.
            foreach (int n in new[] { 1, 2 }) foreach (Do d in new[] { Do.Feed, Do.Play, Do.Fly, Do.Come, Do.Sleep, Do.PetHide })
            { Bench b = new Bench(lib, 1200 + n, n); b.Calm(); b.Press("all"); b.Press("do" + d); foreach (Pet p in b.Troupe.Pets) Check(Has(d, p.Mind), d + " for all of " + n + " is wrong"); }
            // Three foods are waiting and it sleeps: Feed still wakes it.
            { Bench b = new Bench(lib, 1300, 1); b.Calm(); for (int i = 0; i < 3; i++) b.Press("doFeed"); b.Press("doSleep"); b.Run(3000, null); Check(b.Troupe.Pets[0].Mind.Sleeping, "it does not sleep"); b.Press("doFeed"); Check(b.Run(30000, delegate { return b.Troupe.Pets[0].Mind.Doing == "eat"; }), "Feed does not wake a pet that has three foods waiting"); }
            // Other pets, or none, while the menu is open and one is chosen.
            {
                Bench b = new Bench(lib, 1400); b.Press("pet2"); b.Menu.Hover = b.Menu.Down = "pet2"; string key = b.Menu.Key(1);
                b.Menu.Troupe = new Bench(lib, 1401, 1).Troupe; Check(b.Menu.Only == null && b.Menu.Hover == null && b.Menu.Key(1) != key && b.Menu.ById("pet2") == null && b.Menu.ById("pet0") != null, "the row does not follow the pets");
                using (Bitmap p = b.Menu.Picture(1)) Check(p.Width == PetMenu.BaseW, "the menu cannot be drawn after a change");
                b.Menu.Troupe = null; Check(!b.Menu.Showing && b.Menu.Only == null && b.Menu.ById("pet0") == null, "the menu is there without pets"); int o = b.Orders; b.Press("doFeed"); Check(b.Orders == o, "a button works without pets");
            }
            // Any place, any screens, any size of the pets: whole on a screen, and "Come here" is on the same one.
            Random r = new Random(5);
            for (int i = 0; i < 6000; i++)
            {
                Bench b = Benches(lib, 1 + i % 3); World w = i % 4 == 3 ? Tall() : DeskRules.MakeWorld(new FakeDesk(i % 4).At(i * 100)); b.Set.MenuAt = new Point(r.Next(-6000, 9000), r.Next(-4000, 5000)); b.Set.MenuSmall = r.Next(2) == 0;
                foreach (PetChoice c in b.Set.Pets) c.Size = 1 + r.Next(8); foreach (Pet p in b.Troupe.Pets) p.Mind.Resized();
                Box a = b.Menu.Place(w, out z); ScreenInfo on = w.Screens.Find(delegate(ScreenInfo s) { return s.Work.Covers(a); }); Check(on != null, "the menu is not whole on a screen");
                Point to = b.Menu.ComeTo(w); if (on != null) Check(w.At(to.X, to.Y) == on, "\"Come here\" goes to another screen than the menu's", a + " to " + to.X);
                b.Set.MenuSmall = false;
            }
            // The file of version 1.0, and rubbish in the new part.
            string dir = Path.Combine(folder, "settings test old " + DateTime.Now.ToString("HHmmss fff")); Directory.CreateDirectory(dir);
            foreach (string menu in new[] { "", ",\"menu\":7", ",\"menu\":{\"small\":\"x\",\"x\":\"a\",\"y\":null}", ",\"menu\":{\"x\":1e300,\"y\":5}" })
            {
                File.WriteAllText(Path.Combine(dir, "settings.json"), "{\"format\":1,\"count\":3,\"sameSize\":false,\"started\":true,\"pets\":[{\"pet\":\"parrot\",\"colour\":\"blue\",\"size\":3},{\"pet\":\"frog\",\"colour\":\"blue\",\"size\":3},{\"pet\":\"unicorn\",\"colour\":\"rainbow\",\"size\":3}],\"hideWhileFiles\":[],\"tummies\":{}" + menu + "}");
                Settings s = Settings.Load(dir, 3, out note); s.Check(lib); Check(note == null && s.Count == 3 && s.Started && s.Pets[1].Pet == "frog" && !s.MenuSmall, "an old settings file is not read", menu);
            }
        }
        static readonly Bench[] benches = new Bench[4];
        static Bench Benches(Library lib, int pets) { return benches[pets] ?? (benches[pets] = new Bench(lib, 1500 + pets, pets)); }
        /// <summary>Two high screens at 200% beside each other.</summary>
        static World Tall()
        {
            DeskState d = new DeskState();
            d.Screens.Add(new ScreenInfo { Name = "one", Bounds = new Box(0, 0, 1080, 1920), Work = new Box(0, 0, 1080, 1824), Scale = 2, Primary = true });
            d.Screens.Add(new ScreenInfo { Name = "two", Bounds = new Box(1080, 0, 2160, 1920), Work = new Box(1080, 0, 2160, 1824), Scale = 2 });
            return DeskRules.MakeWorld(d);
        }

        /// <summary>Called at any moment, from the air, from sleep, while eating, in the middle of a greeting, hidden: they come.</summary>
        static void ComeAlways(Library lib)
        {
            string[] ids = { "", "doFeed", "doPlay", "doFly", "doSleep", "doPetHide" }; int scene = 0;
            for (int i = 0; i < 1200; i++)
            {
                Bench b = new Bench(lib, 3000 + i); b.Menu.PutAt(new Point(i * 397 % 4300, i * 211 % 1000));
                b.Run(20000 + i * 911 % 60000, null);
                if (i % 2 == 0) b.Run(60000, delegate { return b.Troupe.Scenes.Count > 0 || b.Troupe.Pets.Exists(delegate(Pet p) { return p.Mind.HasGoal; }); });
                foreach (Pet p in b.Troupe.Pets) if (p.Mind.HasGoal) scene++;
                string id = ids[i % ids.Length]; if (id != "") { b.Press(id); b.Run(i % 5 * 400, null); }
                b.To = b.Menu.ComeTo(b.World); b.Press("doCome");
                List<Pet> late = new List<Pet>(b.Troupe.Pets);
                b.Run(60000, delegate { late.RemoveAll(delegate(Pet p) { return p.Mind.GoalDone && !p.Mind.Away && p.Mind.Screen == b.World.At(b.To.X, b.To.Y); }); return late.Count == 0; });
                Check(late.Count == 0, "\"Come here\" did not bring a pet", "try " + i + " after " + id + ": " + (late.Count == 0 ? "" : late[0].Art.Id + " " + late[0].Mind.Doing));
            }
            Check(scene > 10, "no scene was interrupted");
        }

        static void MenuPictures(Library lib, List<PetArt> todo)
        {
            Settings set = Settings.Fresh(3); set.Count = 3; for (int i = 0; i < 3; i++) set.Pets[i].Pet = todo[(i * 4) % todo.Count].Id; set.Check(lib);
            HideGate gate = new HideGate(); World w = DeskRules.MakeWorld(new FakeDesk(0).At(0));
            PetMenu m = new PetMenu(set, gate) { Troupe = new Troupe(lib, set, w, new Random(3), delegate { return DateTime.UtcNow; }) };
            using (Bitmap sheet = new Bitmap(1180, 800, PixelFormat.Format32bppPArgb)) using (Graphics g = Graphics.FromImage(sheet))
            {
                g.Clear(Color.FromArgb(96, 140, 170));
                Action<int, int, double> draw = delegate(int x, int y, double z) { using (Bitmap b = m.Picture(z)) g.DrawImage(b, new Rectangle(x, y, b.Width, b.Height)); };
                draw(20, 20, 1);
                m.Troupe.Pets[0].Mind.Away = true; m.Target = 1; m.Hover = "doPlay"; draw(20, 280, 1); draw(360, 20, 1.5);
                using (Bitmap b = PetMenu.TipPicture(m.Tip(m.ById("doPlay")), 1.5)) g.DrawImage(b, new Rectangle(360, 375, b.Width, b.Height));
                m.Target = -1; m.Hover = null; set.MenuSmall = true; draw(20, 540, 1); draw(150, 540, 1.5); draw(330, 540, 2);
                set.MenuSmall = false; set.Count = 1; m.Troupe = new Troupe(lib, set, w, new Random(3), delegate { return DateTime.UtcNow; }); draw(850, 20, 1); gate.ByUser = true; draw(850, 280, 1);
                Save(sheet, "floating menu.png");
            }
        }

        static void Tummies()
        {
            DateTime t = new DateTime(2026, 12, 24, 6, 0, 0, DateTimeKind.Utc);
            Tummy a = new Tummy(t); a.Feed(t);
            Check(a.Level(t) == 1 && a.Lively(t.AddMinutes(9)) && !a.Lively(t.AddMinutes(11)), "just fed");
            Check(!a.Hungry(t.AddHours(4)) && a.Hungry(t.AddHours(5)), "hungry at the wrong time");
            Check(Math.Abs(a.Level(t.AddHours(3)) - 0.5) < 1e-9 && a.Level(t.AddHours(6)) == 0 && a.Level(t.AddHours(5.9)) > 0, "the tummy does not empty over six hours");
            Check(a.Level(t.AddDays(400)) == 0 && a.Level(t.AddHours(-9)) == 1, "a long time or a clock set back");
            a.Feed(t.AddHours(1)); Check(a.FedToday(t.AddHours(2)) == 2 && a.FedToday(t.AddDays(1).AddHours(2)) == 0, "fed today"); a.Feed(t.AddDays(1)); Check(a.FedToday(t.AddDays(1)) == 1, "a new day starts at 0");
            FeedHint h = new FeedHint(); h.Mouse(true, 0); h.Mouse(true, 200); Check(!h.Visible(200), "the FEED button comes before the mouse rests"); h.Mouse(true, 400); Check(h.Visible(400), "the FEED button does not come");
            h.Mouse(false, 600); Check(h.Visible(3000) && !h.Visible(4200), "the FEED button stays too short or too long"); h.Clicked(9000); Check(h.Visible(9001), "no FEED button after a click"); h.Close(); Check(!h.Visible(9002), "the FEED button does not close");
            Check(Troupe.Short(new string('a', 90)).Length <= 63, "the tray text is too long");
        }

        static void Chooser(Library lib)
        {
            using (ChooserView v = new ChooserView(lib, Settings.Fresh(3), false, new Random(5)))
            {
                int started = 0; v.Started += delegate { started++; };
                v.MouseDown(190 + 84 * 2 + 20, 40); v.MouseUp(); Check(v.Draft.Count == 3, "the button 3 does nothing");
                v.MouseDown(20 + 3 * 247 - 100, 100); v.MouseUp(); Check(v.Selected == 2, "a click on the third card does not choose it");
                string before = v.Draft.Pets[0].Pet; int other = lib.Pets.Count - 1;
                v.PickPet(other); Check(v.Draft.Pets[2].Pet == lib.Pets[other].Id && v.Draft.Pets[0].Pet == before, "the picked pet is on the wrong card");
                v.MouseDown(30, 612); v.MouseUp(); Check(v.Draft.SameSize, "Same size for all cannot be ticked");
                v.MouseDown(20 + 232 - 26, 80 + 455); v.MouseUp(); Check(v.Draft.Pets[0].Size == 8 && v.Draft.Pets[2].Size == 8, "the size slider: " + v.Draft.Pets[0].Size);
                v.MouseMove(20, 535); Check(v.Draft.Pets[0].Size == 8, "the slider moves without the button held");
                v.Wheel(900, 300, -30); v.Wheel(900, 300, 60);
                v.Surprise(); if (lib.Pets.Count >= 3) Check(v.Draft.Pets[0].Pet != v.Draft.Pets[1].Pet && v.Draft.Pets[1].Pet != v.Draft.Pets[2].Pet, "a surprise with the same pet twice");
                // Everything by keyboard: once round, and each stop used.
                HashSet<string> seen = new HashSet<string>(); int guard = 0;
                while (v.Focus != "count:0" && guard++ < 40) v.KeyDown(Key.Next);
                for (int i = 0; i < 40; i++) { if (!seen.Add(v.Focus)) break; if (!v.Focus.StartsWith("start")) foreach (Key k in Enum.GetValues(typeof(Key))) if (k != Key.Next && k != Key.Back) v.KeyDown(k); v.KeyDown(Key.Next); }
                Check(seen.Count == 1 + (v.Draft.Count > 1 ? 1 : 0) + 2 * v.Draft.Count + 5, "the keyboard does not reach everything: " + seen.Count);
                Check(v.Draft.Count >= 1 && v.Draft.Count <= 3, "the keyboard makes a wrong number");
                while (v.Focus != "start:0" && guard++ < 90) v.KeyDown(Key.Next);
                v.KeyDown(Key.Press); v.MouseDown(1100, 610); Check(started == 2, "Start was heard " + started + " times");
                foreach (PetChoice c in v.Draft.Pets) Check(lib.Find(c.Pet) != null && c.Size >= 1 && c.Size <= 8, "a wrong choice came out");
            }
            foreach (double s in new[] { 1, 1.25, 1.5, 1.75, 2 }) foreach (Size room in new[] { new Size(1366, 720), new Size(1920, 1032), new Size(3840, 2100) })
            {
                double z = ChooserView.Fit(s, room.Width - 24, room.Height - (int)(44 * s));
                Check(ChooserView.BaseW * z <= room.Width && ChooserView.BaseH * z + 40 * s <= room.Height && z >= 0.9, "the chooser does not fit " + room + " at " + s + ": " + z);
            }
        }

        static string Json1(Library lib, string id)
        {
            using (Stream s = System.Reflection.Assembly.GetExecutingAssembly().GetManifestResourceStream("pet." + id))
            using (System.IO.Compression.GZipStream z = new System.IO.Compression.GZipStream(s, System.IO.Compression.CompressionMode.Decompress))
            using (StreamReader r = new StreamReader(z, Encoding.UTF8)) return r.ReadToEnd();
        }

        static void Files(Library lib)
        {
            string good = Json1(lib, "bunny"), dir = Path.Combine(folder, "extra pets"); Directory.CreateDirectory(dir);
            File.WriteAllText(Path.Combine(dir, "half.json"), good.Substring(0, good.Length / 2)); File.WriteAllText(Path.Combine(dir, "empty.json"), "");
            File.WriteAllText(Path.Combine(dir, "nothing.json"), "{}"); File.WriteAllText(Path.Combine(dir, "same.json"), good); File.WriteAllText(Path.Combine(dir, "_fx.json"), "{");
            Dictionary<string, object> d = Json.Object(good); d["id"] = "mine"; d["title"] = "Mine"; d["group"] = "My own";
            File.WriteAllText(Path.Combine(dir, "mine.json"), Json.Write(d));
            Library l = Library.Load(dir);
            Check(l.Pets.Count == lib.Pets.Count + 1 && l.Find("mine") != null && l.Skipped.Count == lib.Skipped.Count + 4, "the extra folder: " + l.Pets.Count + " pets, " + l.Skipped.Count + " skipped");
            Check(l.Pets[l.Pets.Count - 1].Id == "mine", "a new group is not at the end");
        }

        static PetArt BarePet(Library lib)
        {
            Dictionary<string, object> d = Json.Object(Json1(lib, "bunny")); d["id"] = "bare"; d.Remove("food");
            Json.Sub(d, "anims").Remove("eat"); Json.Sub(d, "anims").Remove("beg");
            return PetArt.Read(Json.Write(d));
        }

        static void Bare(Library lib)
        {
            Library l = Library.Load(null); PetArt a = BarePet(lib); l.Add(a);
            Check(!a.HasEat && !a.HasBeg && a.Food < 0 && a.Clips[(int)Anim.Eat] == a.Clips[(int)Anim.Happy], "happy does not stand in");
            Size s = Painter.FoodSize(l.Fx, a); Check(s.Width == 9 && s.Height == 8, "no heart stands in for the food");
            Raster r = new Raster(); Painter.Food(r, l.Fx, a, a.Colours[0], 2); int n = 0; foreach (int p in r.Px) if (p != 0) n++; Check(n > 100, "the heart is not drawn");
            TenMinutes(l, a);
        }

        // ---------------------------------------------------------------- ten minutes on the pretend desktop
        static readonly double[] steps = new double[3], time = new double[3];
        static readonly int[] scenes = new int[3];
        static double simulated, tooNear, restTime;

        static void TenMinutes(Library lib, PetArt art)
        {
            bool[] used = new bool[PetArt.Kinds]; int eaten = 0, begged = 0;
            int at = lib.Pets.IndexOf(art), k = 0;
            for (int count = 1; count <= 3; count++) foreach (int size in new[] { 1, 3, 8 })
            {
                Settings set = Settings.Fresh(size); set.Count = count;
                for (int i = 0; i < 3; i++) set.Pets[i].Pet = lib.Pets[(at + i * 3) % lib.Pets.Count].Id;
                set.Check(lib);
                Sim s = new Sim(lib, set, k % 3, 1000 * at + k); k++;
                s.Go(FakeDesk.Length, null);
                s.Settle();
                for (int i = 0; i < used.Length; i++) used[i] |= s.Troupe.Pets[0].Mind.Used[i];
                eaten += s.Eaten; begged += s.Begged;
                simulated += FakeDesk.Length;
                int n; s.Troupe.Scenes.TryGetValue("greet", out n); scenes[0] += n; s.Troupe.Scenes.TryGetValue("follow", out n); scenes[1] += n; s.Troupe.Scenes.TryGetValue("sleep", out n); scenes[2] += n;
            }
            for (int i = 0; i < used.Length; i++) Check(used[i], art.Id + ": the animation " + (Anim)i + " never came");
            Check(eaten >= 9 * 3, art.Id + ": fed, but it ate only " + eaten + " times"); Check(begged > 0, art.Id + ": hungry, but it never asked");
        }

        /// <summary>The same loop as in App, with a pretend desktop and a pretend clock.</summary>
        sealed class Sim
        {
            public readonly Troupe Troupe; public readonly FakeDesk Desk; public DeskState Look; public double T; public int Eaten, Begged;
            public readonly HideGate Gate = new HideGate();
            readonly Random rnd; readonly Library lib; readonly string who;
            readonly DateTime birth = new DateTime(2026, 12, 24, 3, 0, 0, DateTimeKind.Utc);
            double nextWatch, nextMove, lastMove, dragEnd = -1; Pet dragged; int fedAsked;
            readonly List<string> doing = new List<string>();

            public Sim(Library l, Settings set, int kind, int seed)
            {
                lib = l; Desk = new FakeDesk(kind); rnd = new Random(seed); Look = Desk.At(0);
                Troupe = new Troupe(lib, set, DeskRules.MakeWorld(Look), rnd, delegate { return birth.AddMilliseconds(T * 90); });       // the clock runs 90 times faster: 10 minutes are 15 hours
                Troupe.Fed += delegate { Eaten++; };
                who = set.Pets[0].Pet + " x" + set.Count + " size " + set.Pets[0].Size + " desk " + kind;
                foreach (Pet p in Troupe.Pets) doing.Add("");
                for (double t = 23000; t < FakeDesk.Length; t += 9000 + rnd.NextDouble() * 9000) deeds.Add(t);
            }
            readonly List<double> deeds = new List<double>(); int deed;

            void Bad(bool ok, string what, string more = "") { if (ok) checks++; else Check(false, what, who + ", at " + (int)T + " ms, " + Where() + more); }
            string Where() { string s = ""; foreach (Pet p in Troupe.Pets) s += p.Art.Id + ":" + p.Mind.Doing + "/" + p.Mind.On + "/" + (int)p.Mind.X + "," + (int)p.Mind.Y + "/" + p.Mind.Screen.Name + " "; return s; }

            /// <summary>Runs until the time or until stop says so.</summary>
            public bool Go(double until, Func<bool> stop)
            {
                while (T < until)
                {
                    if (nextWatch <= nextMove) { T = nextWatch; nextWatch += 200; Watch(); }
                    else
                    {
                        T = nextMove;
                        double dt = Math.Min(T - lastMove, 300); lastMove = T;
                        if (Gate.Hidden) { nextMove = T + 200; continue; }
                        double before = T; double wait = Troupe.Step(dt);
                        Bad(wait > 0 && wait <= 1000, "a wrong wait", wait.ToString());
                        nextMove = T + Math.Max(15, Math.Min(500, wait - 2));
                        LookAt(dt);
                        if (stop != null && stop()) return true;
                    }
                }
                return false;
            }

            void Watch()
            {
                Look = Desk.At(T);
                Gate.Update(T, DeskRules.HideReason(Look) ?? Desk.FileReason(T));
                bool must = false, may = false;
                foreach (object[] m in FakeDesk.MustHide)
                {
                    double a = (double)m[0], b = (double)m[1];
                    if (T >= a + 250 && T < b + 4900) { must = true; if (T < b) Bad(Gate.Why.Contains((string)m[2]), "the wrong reason: " + Gate.Why); }
                    if (T >= a && T < b + 5450) may = true;
                }
                Bad(!must || Gate.Hidden, "not hidden when it must be"); Bad(may || !Gate.Hidden, "hidden without need");
                if (Gate.Hidden) { if (dragged != null) { dragged.Mind.Release(); dragged = null; } return; }
                nextMove = T + Math.Max(15, Math.Min(500, Troupe.Step(Math.Min(T - lastMove, 300)) - 2)); lastMove = T;
                Troupe.See(DeskRules.MakeWorld(Look));
                foreach (Pet p in Troupe.Pets)
                {
                    Mind m = p.Mind;
                    if (m.On == On.Floor) Bad(Math.Abs(m.Gy - m.Screen.Floor) < 1, "it stands beside the floor");
                    if (m.On == On.Window) { bool there = false; foreach (Ledge l in Troupe.World.Ledges) if (l.Id == m.Ledge && Math.Abs(l.Y - m.Gy) <= 1 && m.X >= l.X0 - 5 * m.U && m.X <= l.X1 + 5 * m.U) there = true; Bad(there, "it stands on a window that is not there"); }
                    if (m.Grounded && m.On != On.Air) Bad(Math.Abs(m.Y - (m.Gy - m.Up)) < 0.01, "the feet are off");
                }
                Deeds();
                foreach (Pet p in Troupe.Pets) if (p.Wait <= 0) nextMove = Math.Min(nextMove, T);
            }

            // What a person does: click, feed, carry, call, send flying, put to bed, change the size.
            void Deeds()
            {
                if (dragged != null)
                {
                    double q = (dragEnd - T) / 2600; Box all = Look.Screens[Look.Screens.Count - 1].Bounds;
                    dragged.Mind.DragTo(all.L - 60 + (all.W + 120) * Math.Abs(Math.Sin(q * 5)), all.T - 40 + (all.H + 80) * Math.Abs(Math.Cos(q * 3)));
                    if (T >= dragEnd) { dragged.Mind.Release(); dragged = null; }
                    foreach (Pet p in Troupe.Pets) Troupe.Now(p);
                }
                if (deed >= deeds.Count || T < deeds[deed]) return;
                foreach (Pet p in Troupe.Pets) if (p.Mind.Away) Troupe.Order(Do.Come, p, 500, 500, Gate);
                int k = deed++ % 13; Pet one = Troupe.Pets[rnd.Next(Troupe.Pets.Count)];
                Box s = Look.Screens[rnd.Next(Look.Screens.Count)].Bounds;
                switch (k)
                {
                    case 0: case 4: one.Mind.Tap(); break;
                    case 1: case 6: case 9: if (T > 150000 && T < 400000) break; foreach (Pet p in Troupe.Pets) p.Mind.Feed(); fedAsked++; break;
                    case 2: Troupe.Come(null, s.L + s.W * rnd.NextDouble(), s.T + s.H * rnd.NextDouble()); break;
                    case 3: one.Mind.Grab(); dragged = one; dragEnd = T + 2600; break;
                    case 5: one.Mind.FlyNow(); break;
                    case 7: { int was = one.Choice.Size; one.Choice.Size = Settings.Fit(was + (rnd.Next(2) == 0 ? 1 : -1)); one.Mind.Resized(); one.Choice.Size = was; one.Mind.Resized(); break; }
                    case 8: one.Mind.SleepNow(true); break;
                    case 11: Troupe.Toy(s.L + s.W * rnd.NextDouble()); Troupe.Order(Do.Play, rnd.Next(2) == 0 ? one : null, 0, 0, Gate); break;
                    case 12: Troupe.Order(Do.PetHide, one, 0, 0, Gate); break;
                    case 10: foreach (Pet p in Troupe.Pets) p.Mind.SleepNow(false); deeds.RemoveAll(delegate(double d) { return d > T && d < T + 320000 && T < 300000 && T > 90000; }); break;     // now and then nobody touches them for a long time
                }
                foreach (Pet p in Troupe.Pets) Troupe.Now(p);
            }

            void LookAt(double dt)
            {
                Bad(Troupe.Pets.Count >= 1 && Troupe.Pets.Count <= 3, "the number of pets");
                for (int i = 0; i < Troupe.Pets.Count; i++)
                {
                    Pet p = Troupe.Pets[i]; Mind m = p.Mind; int u = p.Scale;
                    if (m.Away) continue;
                    if (m.Doing == "beg" && doing[i] != "beg") Begged++;
                    doing[i] = m.Doing;
                    if (p.Waited == 0) { int kind = m.Sleeping ? 2 : m.Doing == "sit" && m.Fx.Count == 0 && m.Food == null ? 1 : 0; if (kind > 0 || m.Moving) { steps[kind]++; time[kind] += p.Wait; } }
                    Bad(!double.IsNaN(m.X) && !double.IsNaN(m.Y) && m.U == u && u >= 1, "a wrong number");
                    Point c = Painter.PetCorner(p.Art, m.X, m.Y, m.Mirror, u); Box b = p.Art.Boxes[m.Frame];
                    Box on = m.Mirror ? new Box(c.X + (PetArt.W - b.R) * u, c.Y + b.T * u, c.X + (PetArt.W - b.L) * u, c.Y + b.B * u) : new Box(c.X + b.L * u, c.Y + b.T * u, c.X + b.R * u, c.Y + b.B * u);
                    Bad(Inside(new Box(on.L + 2, on.T + 2, on.R - 2, Math.Min(on.B - 2, (int)m.Y))), "it is outside the screens", on.ToString());
                    Bad(m.Crossing || on.B <= m.Screen.Bounds.B + 2 + p.Art.Below * u, "it hangs far below the screen");
                    ScreenInfo fs = m.Food == null ? null : Troupe.World.ByName(m.Food.Screen);
                    if (fs != null) Bad(fs.Bounds.Has(m.Food.X, m.Food.Y - 1), "the food is outside the screen", (int)m.Food.X + "," + (int)m.Food.Y);
                    int size = Layouts.ButtonSize(m.Screen, u); Point q = Layouts.Button(m, size);
                    Bad(m.Screen.Bounds.Covers(new Box(q.X, q.Y, q.X + size, q.Y + size)), "the FEED button is outside the screen");
                    for (int j = 0; j < i; j++)
                    {
                        Mind o = Troupe.Pets[j].Mind;
                        if (o.Away || m.Doing != "sit" || o.Doing != "sit" || o.Screen != m.Screen || Math.Abs(o.Gy - m.Gy) > 4) continue;
                        restTime += dt; if (Math.Abs(o.X - m.X) < (p.Art.Half * u + Troupe.Pets[j].Art.Half * o.U) * 0.4) tooNear += dt;
                    }
                }
            }

            bool Inside(Box b)
            {
                List<Box> left = new List<Box> { b };
                foreach (ScreenInfo s in Look.Screens) left = Box.Without(left, s.Bounds);
                foreach (Box r in left) if (!r.Empty) return false;
                return true;
            }

            /// <summary>At the end everybody comes down by itself.</summary>
            public void Settle()
            {
                foreach (Pet p in Troupe.Pets) { p.Mind.Away = false; p.Mind.Release(); }
                bool down = false;
                for (int i = 0; i < 90000 / 33 && !down; i++) { Troupe.Step(33); down = Troupe.Pets.TrueForAll(delegate(Pet p) { return p.Mind.Grounded; }); }
                Bad(down, "it does not come down at the end");
            }
        }

        // ---------------------------------------------------------------- pictures
        static void Save(Bitmap b, string name) { b.Save(Path.Combine(folder, name), ImageFormat.Png); }

        static void DrawPet(Graphics g, FxArt fx, Pet p, bool button)
        {
            Mind m = p.Mind; int u = p.Scale; Raster r = new Raster();
            if (m.Food != null) { Painter.Food(r, fx, p.Art, p.Colour, u); using (Bitmap b = r.ToBitmap()) g.DrawImage(b, new Rectangle((int)(m.Food.X - b.Width / 2.0), (int)Math.Round(m.Food.Y) - b.Height, b.Width, b.Height)); }
            Painter.Pet(r, p.Art, p.Colour, m.Frame, m.Mirror, u);
            using (Bitmap b = r.ToBitmap()) g.DrawImage(b, new Rectangle(Painter.PetCorner(p.Art, m.X, m.Y, m.Mirror, u), b.Size));
            Painter.Fx(r, fx, m.Fx.ToArray(), p.Art, p.Colour, u);
            using (Bitmap b = r.ToBitmap()) g.DrawImage(b, new Rectangle(Painter.FxCorner(m.X, m.Y, u), b.Size));
            if (button) { int s = Layouts.ButtonSize(m.Screen, u); using (Bitmap b = Painter.FeedButton(fx, p.Art, p.Colour, s, false, false).ToBitmap()) g.DrawImage(b, new Rectangle(Layouts.Button(m, s), b.Size)); }
        }

        static void DrawDesk(Graphics g, DeskState d)
        {
            using (LinearGradientBrush b = new LinearGradientBrush(new Rectangle(-10, -1100, 4600, 2500), Color.FromArgb(52, 92, 138), Color.FromArgb(136, 176, 190), 60f)) foreach (ScreenInfo s in d.Screens) g.FillRectangle(b, s.Bounds.L, s.Bounds.T, s.Bounds.W, s.Bounds.H);
            for (int i = d.Windows.Count - 1; i >= 0; i--)
            {
                WinInfo w = d.Windows[i]; if (!w.Shown || w.Class == "Progman" || w.ClickThrough) continue;
                bool bar = w.Class == "Shell_TrayWnd";
                using (SolidBrush b = new SolidBrush(bar ? Color.FromArgb(28, 34, 46) : w.Id % 2 == 0 ? Color.FromArgb(250, 250, 252) : Color.FromArgb(38, 44, 58))) g.FillRectangle(b, w.Rect.L, w.Rect.T, w.Rect.W, w.Rect.H);
                if (!bar) using (SolidBrush b = new SolidBrush(w.Id % 2 == 0 ? Color.FromArgb(222, 228, 238) : Color.FromArgb(58, 66, 86))) g.FillRectangle(b, w.Rect.L, w.Rect.T, w.Rect.W, 32);
            }
        }

        static void Pictures(Library lib, List<PetArt> todo)
        {
            // 1. The chooser: numbers of pets, light and dark, scalings.
            object[][] looks = { new object[] { "chooser 3 light 100%.png", 3, 1.0, false }, new object[] { "chooser 1 dark 100%.png", 1, 1.0, true }, new object[] { "chooser 2 dark 150%.png", 2, 1.5, true }, new object[] { "chooser 3 light 200%.png", 3, 2.0, false }, new object[] { "chooser 1366x768 at 125%.png", 3, ChooserView.Fit(1.25, 1366 - 24, 720 - 55), false } };
            foreach (object[] l in looks)
            {
                Settings set = Settings.Fresh(3); set.Count = (int)l[1]; set.Pets[1].Size = 5; set.Pets[2].Size = 8;
                for (int i = 0; i < 3; i++) set.Pets[i].Pet = todo[(i * 4) % todo.Count].Id;
                using (ChooserView v = new ChooserView(lib, set, false, new Random(1)))
                {
                    v.Resize((double)l[2]); v.Colours = (bool)l[3] ? Look.Dark : Look.Light; v.Selected = set.Count - 1; v.Tick(1500);
                    if (set.Count == 2) { v.KeyDown(Key.Back); v.KeyDown(Key.Back); v.KeyDown(Key.Back); v.KeyDown(Key.PageDown); }
                    using (Bitmap b = new Bitmap(v.Size.Width, v.Size.Height, PixelFormat.Format32bppPArgb)) { using (Graphics g = Graphics.FromImage(b)) v.Paint(g, new Rectangle(Point.Empty, b.Size)); Save(b, (string)l[0]); }
                }
            }
            // 2. One whole pretend desktop.
            Settings three = Settings.Fresh(3); three.Count = 3;
            for (int i = 0; i < 3; i++) three.Pets[i].Pet = todo[(i * 4) % todo.Count].Id;
            three.Check(lib);
            Sim desk = new Sim(lib, three, 0, 77);
            desk.Go(62000, null); desk.Go(200000, delegate { return desk.Troupe.Pets.Exists(delegate(Pet p) { return p.Mind.On == On.Window; }); });
            using (Bitmap b = new Bitmap(4480, 1440, PixelFormat.Format32bppPArgb))
            {
                using (Graphics g = Graphics.FromImage(b)) { g.Clear(Color.Black); g.TranslateTransform(0, 120); DrawDesk(g, desk.Look); foreach (Pet p in desk.Troupe.Pets) DrawPet(g, lib.Fx, p, false); }
                using (Bitmap half = new Bitmap(b, 2240, 720)) Save(half, "desktop with three pets (half size).png");
            }
            MenuPictures(lib, todo);
            // 3. Moments, cut out of running time.
            Moments(lib, todo);
        }

        static void Moments(Library lib, List<PetArt> todo)
        {
            const int W = 460, H = 330;
            string[] names = { "on a window", "eat", "beg", "greet", "hearts", "run", "fly", "glide", "leap", "fall", "dangle", "sleep", "wash", "feed button", "food drops", "dance" };
            int rows = (names.Length + 3) / 4;
            using (Bitmap sheet = new Bitmap(W * 4, H * rows, PixelFormat.Format32bppPArgb))
            using (Graphics g = Graphics.FromImage(sheet))
            using (Font f = new Font("Segoe UI", 15, GraphicsUnit.Pixel))
            {
                g.Clear(Color.Black);
                for (int n = 0; n < names.Length; n++)
                {
                    string name = names[n]; Pet hit = null; Sim s = null;
                    for (int seed = 0; seed < 30 && hit == null; seed++)
                    {
                        Settings set = Settings.Fresh(4); set.Count = 2; set.Pets[0].Pet = todo[(n + seed) % todo.Count].Id; set.Pets[1].Pet = todo[(n + seed + 3) % todo.Count].Id; set.Pets[0].Size = set.Pets[1].Size = 4;
                        set.Pets[0].Colour = lib.Get(set.Pets[0].Pet).Colours[n % lib.Get(set.Pets[0].Pet).Colours.Count].Id; set.Check(lib);
                        s = new Sim(lib, set, 1, 500 + n * 40 + seed); Sim now = s;
                        s.Go(name == "beg" ? FakeDesk.Length : 199000, delegate { foreach (Pet p in now.Troupe.Pets) if (Is(name, p.Mind)) { hit = p; return true; } return false; });
                    }
                    Check(hit != null, "no moment found for a picture: " + name);
                    if (hit == null) continue;
                    if (name == "eat" || name == "beg" || name == "hearts" || name == "dance") { double until = s.T + (name == "eat" ? 900 : 500); s.Go(until, null); }
                    int x = n % 4 * W, y = n / 4 * H; GraphicsState keep = g.Save();
                    g.SetClip(new Rectangle(x, y, W - 2, H - 2));
                    double cx = Math.Max(W / 2, Math.Min(1366 - W / 2, hit.Mind.X)), cy = Math.Max(H / 2, Math.Min(768 - H / 2, hit.Mind.Y - 90));
                    g.TranslateTransform((float)(x + W / 2 - cx), (float)(y + H / 2 - cy));
                    DrawDesk(g, s.Look); foreach (Pet p in s.Troupe.Pets) DrawPet(g, lib.Fx, p, name == "feed button" && p == hit);
                    g.Restore(keep);
                    g.DrawString(name + ": " + hit.Art.Title, f, Brushes.White, x + 7, y + 5); g.DrawString(name + ": " + hit.Art.Title, f, Brushes.Black, x + 6, y + 4);
                }
                Save(sheet, "moments.png");
            }
            // The three sizes side by side.
            using (Bitmap b = new Bitmap(900, 420, PixelFormat.Format32bppPArgb))
            {
                using (Graphics g = Graphics.FromImage(b))
                {
                    g.Clear(Color.FromArgb(232, 238, 247)); int x = 60; Raster r = new Raster();
                    for (int u = 1; u <= 8; u += u == 1 ? 2 : 5) { PetArt a = todo[0]; Painter.Pet(r, a, a.Colours[0], a.Clips[0].Frames[0], false, u); using (Bitmap p = r.ToBitmap()) g.DrawImage(p, new Rectangle(Painter.PetCorner(a, x + 22 * u, 390, false, u), p.Size)); x += 44 * u + 60; }
                }
                Save(b, "sizes 1, 3 and 8.png");
            }
        }

        static bool Is(string name, Mind m)
        {
            switch (name)
            {
                case "on a window": return m.On == On.Window && m.Doing == "sit";
                case "hearts": return m.Fx.Count == 3 && m.Grounded;
                case "greet": return m.Fx.Count == 1 && m.Fx[0].Kind == FxKind.SmallHeart && m.Grounded;
                case "fly": return m.Doing == "fly" && m.On == On.Air && m.Y < 500;
                case "glide": return m.Doing == "fly" && m.Frame == m.Art.Clips[(int)Anim.Glide].Frames[0];
                case "feed button": return m.Doing == "sit" && m.On == On.Floor;
                case "food drops": return m.Food != null && !m.Food.Landed && m.Food.V > 60;
                case "dance": foreach (FxSpot s in m.Fx) if (s.Kind == FxKind.Note) return true; return false;
            }
            return m.Doing == name && m.Fx.Count >= (name == "sleep" ? 1 : 0);
        }
    }
}
