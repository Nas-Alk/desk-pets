// One, two or three pets together: their tummies, what they do with each other, and when each of them needs its next step.
using System;
using System.Collections.Generic;

namespace DeskPets
{
    /// <summary>A tummy that empties over about six hours. Nothing bad ever happens when it is empty.</summary>
    sealed class Tummy
    {
        public const double Hours = 6, HungryBelow = 0.25, LivelyMinutes = 10;
        public double Full = 0.8;                                 // 1 = just fed, 0 = empty, at the time At
        public DateTime At, FedAt = DateTime.MinValue;            // UTC
        public int Fed;                                           // times on Day
        public string Day = "";

        public Tummy(DateTime utc) { At = utc; }

        public double Level(DateTime utc)
        {
            double gone = Math.Max(0, (utc - At).TotalHours);     // a clock set back does no harm
            return Math.Max(0, Math.Min(1, Full - gone / Hours));
        }
        public bool Hungry(DateTime utc) { return Level(utc) < HungryBelow; }
        public bool Lively(DateTime utc) { double m = (utc - FedAt).TotalMinutes; return m >= 0 && m < LivelyMinutes; }

        public void Feed(DateTime utc)
        {
            Full = 1; At = FedAt = utc;
            string day = utc.ToLocalTime().ToString("yyyy-MM-dd", System.Globalization.CultureInfo.InvariantCulture);
            if (Day != day) { Day = day; Fed = 0; }
            Fed++;
        }
        public int FedToday(DateTime utc) { return Day == utc.ToLocalTime().ToString("yyyy-MM-dd", System.Globalization.CultureInfo.InvariantCulture) ? Fed : 0; }
    }

    /// <summary>One pet on the desktop.</summary>
    sealed class Pet
    {
        public PetArt Art;
        public PetColour Colour;
        public PetChoice Choice;                                  // shared with the settings
        public Tummy Tummy;
        public Mind Mind;
        public double Waited, Wait;
        public double BackAt = -1;                                // hidden for a time: when it comes back, or -1
        public int Scale { get { return (int)Mind.U; } }
    }

    sealed class Troupe
    {
        public readonly List<Pet> Pets = new List<Pet>();
        public World World;
        public event Action<Pet> Fed;
        readonly Random rnd;
        readonly Func<DateTime> now;
        double clock, sceneAt, sceneEnd, feelAt;
        string scene;                                             // "greet", "follow", "sleep" or null
        Pet first, second;
        string layout = "";
        public readonly Dictionary<string, int> Scenes = new Dictionary<string, int>();     // for the self-test

        public Troupe(Library lib, Settings set, World world, Random random, Func<DateTime> utcNow)
        {
            rnd = random; now = utcNow; World = world; layout = Layout(world); sceneAt = 25000 + 20000 * rnd.NextDouble();
            ScreenInfo s = world.Main;
            for (int i = 0; i < set.Count; i++)
            {
                PetChoice c = set.Pets[i];
                Pet p = new Pet { Choice = c, Art = lib.Get(c.Pet) };
                p.Colour = p.Art.Colour(c.Colour); p.Tummy = set.TummyOf(i, now());
                p.Mind = new Mind(p.Art, rnd, delegate(ScreenInfo on) { return ScaleOn(p.Choice.Size, on, World); });
                p.Mind.Eaten += delegate { p.Tummy.Feed(now()); Feel(p); if (Fed != null) Fed(p); };
                Pets.Add(p);
            }
            foreach (Pet p in Pets) foreach (Pet o in Pets) if (o != p) p.Mind.Others.Add(o.Mind);
            for (int i = 0; i < Pets.Count; i++)
                Pets[i].Mind.Place(s, world, s.Work.L + s.Work.W * (i + 0.5 + 0.4 * (rnd.NextDouble() - 0.5)) / Pets.Count);
        }

        /// <summary>The size step on a screen: a screen with a higher scaling than the main one gets bigger blocks, always whole ones.</summary>
        public static int ScaleOn(int size, ScreenInfo s, World w)
        {
            double main = w != null && w.Main != null ? w.Main.Scale : s.Scale;
            return Math.Max(1, (int)Math.Round(size * s.Scale / Math.Max(0.5, main)));
        }

        static string Layout(World w)
        {
            string s = "";
            foreach (ScreenInfo i in w.Screens) s += i.Name + i.Bounds + i.Work + i.Floor + i.Scale;
            return s;
        }

        public void See(World w)
        {
            string l = Layout(w);
            bool changed = l != layout;
            layout = l; World = w;
            foreach (Pet p in Pets)
            {
                On before = p.Mind.On;
                p.Mind.See(w, changed);
                if (changed || before != p.Mind.On) Now(p);
            }
        }

        void Feel(Pet p)
        {
            DateTime t = now();
            p.Mind.Hungry = p.Tummy.Hungry(t); p.Mind.Lively = p.Tummy.Lively(t);
        }

        /// <summary>Moves everybody on by dt milliseconds; returns how long nothing changes.</summary>
        public double Step(double dt)
        {
            clock += dt;
            if (clock >= feelAt) { feelAt = clock + 1000; foreach (Pet p in Pets) Feel(p); }
            foreach (Pet p in Pets)
            {
                if (p.Mind.Away) continue;
                p.Waited += dt;
                if (p.Waited >= p.Wait - 4) { p.Wait = p.Mind.Step(p.Waited); p.Waited = 0; }
            }
            Scene();
            double wait = 1000;
            foreach (Pet p in Pets) if (!p.Mind.Away) wait = Math.Min(wait, p.Wait - p.Waited);
            return Math.Max(1, wait);
        }

        /// <summary>Something was done to this pet: its next step comes at once, and the time it sat before does not count for the new move.</summary>
        public void Now(Pet p) { p.Wait = p.Waited = 0; }

        // ---- together
        void Scene()
        {
            if (Pets.Count < 2) return;
            if (scene == null)
            {
                // One lies down: a friend that has nothing to do may come and sleep beside it.
                foreach (Pet p in Pets)
                    if (p.Mind.Napping && p.Mind.NapLeft > 60000 && p.Mind.NapLeft < 239000 && clock >= sleepAskAt)
                    {
                        sleepAskAt = clock + 15000;
                        foreach (Pet o in Pets)
                            if (o != p && o.Mind.Idle && !o.Mind.Attention && Near(p, o) && rnd.NextDouble() < 0.6)
                            {
                                Start("sleep", p, o, 40000);
                                o.Mind.GoTo(new Goal { X = Beside(p, o), Y = p.Mind.Gy, Screen = p.Mind.Screen.Name, Then = "sleep", Time = Math.Max(30000, p.Mind.NapLeft - 5000 + 10000 * rnd.NextDouble()) });
                                Now(o); return;
                            }
                    }
                if (clock < sceneAt) return;
                sceneAt = clock + 6000;
                Pet a = Pets[rnd.Next(Pets.Count)], b = Pets[rnd.Next(Pets.Count)];
                if (a == b || !a.Mind.Idle || !b.Mind.Idle || a.Mind.Attention || b.Mind.Attention || !Near(a, b)) return;
                if (rnd.NextDouble() < 0.6)
                {
                    Start("greet", a, b, 14000);
                    a.Mind.WaitHere(12000); Now(a); GoBeside(b, a, false);
                }
                else { Start("follow", a, b, 14000 + 8000 * rnd.NextDouble()); a.Mind.Stroll = true; }
                return;
            }
            bool off = clock >= sceneEnd || first.Mind.Away || second.Mind.Away || !first.Mind.Grounded && scene != "follow" || second.Mind.On == On.Hand || first.Mind.On == On.Hand;
            if (scene == "greet")
            {
                if (!off && second.Mind.GoalDone)
                {
                    first.Mind.Greet(second.Mind.X); second.Mind.Greet(first.Mind.X); Now(first); Now(second); Count("greet"); End(40000, 90000);
                }
                else if (off || !second.Mind.HasGoal) { second.Mind.CancelGoal(); End(15000, 40000); }
            }
            else if (scene == "follow")
            {
                if (off) { first.Mind.Stroll = false; second.Mind.CancelGoal(); Count("follow"); End(40000, 90000); }
                else if (second.Mind.Idle && first.Mind.Grounded && Near(first, second) && Math.Abs(first.Mind.X - second.Mind.X) > Gap(first, second) * 1.25) GoBeside(second, first, Math.Abs(first.Mind.X - second.Mind.X) > 110 * second.Mind.U);
            }
            else if (off || second.Mind.GoalDone || !second.Mind.HasGoal)
            {
                if (second.Mind.GoalDone && second.Mind.Sleeping) Count("sleep");
                second.Mind.CancelGoal(); End(20000, 60000);
            }
        }
        double sleepAskAt;

        void Count(string s) { int n; Scenes.TryGetValue(s, out n); Scenes[s] = n + 1; }
        void Start(string s, Pet a, Pet b, double time) { scene = s; first = a; second = b; sceneEnd = clock + time; b.Mind.GoalDone = false; }
        void End(double a, double b) { scene = null; sceneAt = clock + a + (b - a) * rnd.NextDouble(); }
        static bool Near(Pet a, Pet b) { return a.Mind.Screen == b.Mind.Screen && Math.Abs(a.Mind.Gy - b.Mind.Gy) <= 4; }
        static double Gap(Pet a, Pet b) { return (a.Art.Half * a.Mind.U + b.Art.Half * b.Mind.U) * 0.88; }
        static double Beside(Pet a, Pet b)
        {
            double side = b.Mind.X >= a.Mind.X ? 1 : -1, x = a.Mind.X + side * Gap(a, b);
            ScreenInfo s = a.Mind.Screen;
            if (x < s.Work.L + b.Art.Half * b.Mind.U || x > s.Work.R - b.Art.Half * b.Mind.U) x = a.Mind.X - side * Gap(a, b);
            return x;
        }
        void GoBeside(Pet who, Pet whom, bool hurry)
        {
            who.Mind.GoTo(new Goal { X = Beside(whom, who), Y = whom.Mind.Gy, Screen = whom.Mind.Screen.Name, Hurry = hurry });
            Now(who);
        }

        // ---- what the user asks for, from the menu of a pet and from the floating menu
        /// <summary>One pet, or all of them for null.</summary>
        public List<Pet> Who(Pet only) { return Pets.FindAll(delegate(Pet p) { return only == null || p == only; }); }
        public bool AllAway { get { return Pets.TrueForAll(delegate(Pet p) { return p.Mind.Away; }); } }

        /// <summary>Hidden pets come back first; when all were hidden, only the chosen ones do. x, y: where to come.</summary>
        public void Order(Do what, Pet only, double x, double y, HideGate gate)
        {
            List<Pet> who = Who(only);
            if (gate.ByUser)
            {
                foreach (Pet p in Pets) if (!p.Mind.Away) { p.Mind.Away = true; p.BackAt = gate.UserUntil; }
                gate.ShowByUser();
            }
            if (scene != null && (who.Contains(first) || who.Contains(second))) { first.Mind.Stroll = false; second.Mind.CancelGoal(); End(15000, 40000); }      // its end would cancel the order
            foreach (Pet p in who)
            {
                p.Mind.Away = what == Do.PetHide; p.BackAt = -1;
                switch (what)
                {
                    case Do.Feed: p.Mind.Feed(); break;
                    case Do.Play: p.Mind.PlayNow(); break;
                    case Do.Fly: p.Mind.FlyNow(); break;
                    case Do.Sleep: case Do.Wake: p.Mind.SleepNow(what == Do.Sleep); break;
                }
                Now(p);
            }
            if (what == Do.Come) Come(only, x, y);
        }

        /// <summary>"Hide for one hour" is over for those that are still away.</summary>
        public void Return(double time) { foreach (Pet p in Pets) if (p.Mind.Away && p.BackAt >= 0 && time >= p.BackAt) { p.Mind.Away = false; p.BackAt = -1; Now(p); } }

        /// <summary>Where the mouse is; more pets play side by side.</summary>
        public void Toy(double x) { for (int i = 0; i < Pets.Count; i++) Pets[i].Mind.ToyX = x + (i - (Pets.Count - 1) / 2.0) * Pets[i].Art.Half * Pets[i].Mind.U * 1.6; }

        /// <summary>Come here: everybody runs to the mouse, side by side.</summary>
        public void Come(Pet only, double x, double y)
        {
            ScreenInfo s = World.At(x, y);
            if (s == null) return;
            double wide = 0, at;
            foreach (Pet p in Pets) if (only == null || p == only) wide += p.Art.Half * p.Mind.U * 1.6;
            at = x - wide / 2;
            foreach (Pet p in Pets)
            {
                if (only != null && p != only) continue;
                double w = p.Art.Half * p.Mind.U * 1.6;
                p.Mind.GoTo(new Goal { X = only != null ? x : at + w / 2, Y = s.Floor, Screen = s.Name, Hurry = true, Then = "cheer", ByUser = true });
                at += w; Now(p);
            }
        }

        public string FedLine(Pet p)
        {
            int n = p.Tummy.FedToday(now());
            return p.Art.Title + ": " + (n == 0 ? "not fed yet today" : n == 1 ? "fed once today" : "fed " + n + " times today");
        }

        /// <summary>The text at the tray icon; Windows allows 63 letters.</summary>
        public string TrayText()
        {
            string s;
            if (Pets.Count == 1) s = FedLine(Pets[0]);
            else
            {
                s = "Fed today:";
                foreach (Pet p in Pets) s += (s.EndsWith(":") ? " " : ", ") + p.Art.Title + " " + p.Tummy.FedToday(now());
            }
            return Short(s);
        }
        public static string Short(string s) { return s.Length <= 63 ? s : s.Substring(0, 60) + "..."; }
    }

    /// <summary>When the FEED button shows: after the mouse rests on a pet, or after a click; it stays a few seconds more.</summary>
    sealed class FeedHint
    {
        public const double After = 350, Stay = 3500;
        double since = -1, until = -1;
        bool over;
        public void Mouse(bool onPetOrButton, double now)
        {
            if (onPetOrButton && !over) since = now;
            over = onPetOrButton;
            if (over && now - since >= After || over && Visible(now)) until = now + Stay;
        }
        public void Clicked(double now) { until = now + Stay; }
        public void Close() { until = -1; since = double.MaxValue / 4; }
        public bool Visible(double now) { return now < until; }
    }

    static class Layouts
    {
        /// <summary>The FEED button: just above the head, always whole on the screen.</summary>
        public static System.Drawing.Point Button(Mind m, int size)
        {
            Box b = m.Screen.Bounds;
            double x = m.X - size / 2.0, y = m.Y - Math.Max(m.HeadTall, m.Art.SitTall) * m.U - size - 4;
            if (y < b.T) { y = m.Y - m.Art.SitTall * m.U; x = m.X + (m.X < (b.L + b.R) / 2 ? 1 : -1) * (m.Art.Half * m.U + size * 0.6) - size / 2.0; }
            return new System.Drawing.Point((int)Math.Max(b.L, Math.Min(b.R - size, x)), (int)Math.Max(b.T, Math.Min(b.B - size, y)));
        }
        public static int ButtonSize(ScreenInfo s, int scale) { return (int)Math.Round(Math.Max(38, Math.Min(56, 26 + 4 * scale / s.Scale)) * s.Scale); }
    }
}
