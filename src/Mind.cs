// The mind of one pet: where it goes and what it does next. No windows and no clock of its own: See(world) tells it what is there, Step(ms) moves it on and
// returns how many milliseconds it can wait for the next step.
// Lengths are screen pixels; U = the screen pixels of one art pixel.
using System;
using System.Collections.Generic;

namespace DeskPets
{
    enum On { Air, Floor, Window, Hand }

    /// <summary>Food lying (or falling) in front of a pet.</summary>
    sealed class FoodDrop
    {
        public double X, Y, V, Age;
        public bool Landed;
        public string Screen;
    }

    /// <summary>A place to go to. Y: the height of the ground there.</summary>
    sealed class Goal
    {
        public double X, Y;
        public string Screen;
        public bool Hurry;
        public string Then;            // "cheer", "greet", "sleep" or null
        public double Look = 0;        // greet: the x to look at
        public double Time;            // sleep: how long
        public bool ByUser;            // the user asked for it: that counts as being looked after
    }

    sealed class Mind
    {
        const double Late = 6;                                    // a step may come 4 ms early: it aims a little behind the change
        const double Fast = 33, Middle = 100;                     // about 30 and 10 steps a second; sitting: only when the picture changes
        const double QuietTime = 180000;                          // this long with nothing touched: it sleeps

        /// <summary>One move. T: how long it has run.</summary>
        sealed class Act
        {
            public string N;
            public double T, D, X, Y, Dx, H, Pre, Post, V;
            public bool Nap, Mirror;
            public double X0, Y0, G, T1, Top, Len, Done;
            public double[] Blinks; public double IdleAt = -1, IdleEnd;
            public List<Pt> Path; public int I; public string To;
            public bool TurnedOnce;
        }
        struct Pt { public double X, Y, D; public string S; public bool Cross; }

        readonly Random rnd;
        readonly Func<ScreenInfo, double> sizeOn;                 // the whole-number size on a screen
        public readonly PetArt Art;
        public readonly List<Mind> Others = new List<Mind>();     // the other pets
        public readonly bool[] Used = new bool[PetArt.Kinds];     // which animations have been shown (for the self-test)

        // Where it is. X, Y: the feet. Gy: the ground under it. Up: how high above that ground.
        public double X, Y, Gy, Up, U;
        public int Face = 1, Look = 1, Frame;
        public On On = On.Air;
        public long Ledge;
        public ScreenInfo Screen;
        public bool Crossing;                                     // flying from one screen to the next right now
        public readonly List<FxSpot> Fx = new List<FxSpot>();
        public FoodDrop Food;

        public event Action Eaten;                                // the food has been taken

        World world;
        double clock, touched, flyAt, heart, cheerNotes, greetHearts, begAt;
        int foodWaiting;
        bool moved, sleepOrder;
        Act cur;
        readonly LinkedList<Act> todo = new LinkedList<Act>();
        Goal goal;

        public bool Away;                                         // hidden by the menu: it stands still, and the others do not see it
        public double ToyX;                                       // where the mouse is, for playing
        bool playing; double playEnd;                             // playEnd 0: it has not begun yet
        public bool Playing { get { return playing; } }
        public bool Hungry;                                       // set from its tummy
        public bool Lively;                                       // fed a short while ago
        public bool Attention;                                    // the mouse rests on it: it stays
        public bool Stroll;                                       // another pet follows: it walks more
        public bool GoalDone;

        public Mind(PetArt art, Random random, Func<ScreenInfo, double> size)
        {
            Art = art; rnd = random; sizeOn = size;
            flyAt = Between(35000, 70000); begAt = Between(20000, 60000);
            Frame = art.Clips[(int)Anim.Sit].Frames[0];
        }

        // ---- small helpers
        double Between(double a, double b) { return a + (b - a) * rnd.NextDouble(); }
        static double Clamp(double v, double a, double b) { return Math.Max(a, Math.Min(b, v)); }     // b < a (no room): a wins
        Clip ClipOf(Anim a) { return Art.Clips[(int)a]; }
        double Left { get { return Screen.Work.L + Art.Half * U; } }
        double Right { get { return Math.Max(Left, Screen.Work.R - Art.Half * U); } }
        double Highest { get { return Math.Min(Screen.Floor, Screen.Work.T + Art.Tall * U); } }
        bool Usable(Ledge l) { return l.X1 - l.X0 >= 30 * U && l.Y >= Screen.Work.T + Art.Tall * U + 2 && l.Y <= Screen.Floor - 12 * U && l.X1 > Left && l.X0 < Right; }
        public bool Grounded { get { return On == On.Floor || On == On.Window; } }
        public bool Mirror { get { return Face * Look < 0; } }
        public string Doing { get { return cur == null ? "" : cur.N; } }
        public bool Sleeping { get { return cur != null && cur.N == "sleep"; } }
        public bool SleepOrdered { get { return sleepOrder; } }
        public bool Napping { get { return !Away && Sleeping && !sleepOrder; } }
        public double NapLeft { get { return Sleeping ? cur.D - cur.T : 0; } }
        public bool HasGoal { get { return goal != null; } }
        /// <summary>Standing about with nothing to do.</summary>
        public bool Idle { get { return !Away && !playing && Grounded && cur != null && (cur.N == "sit" || cur.N == "wash" || cur.N == "look") && goal == null && Food == null && foodWaiting == 0 && !sleepOrder; } }
        public bool Moving { get { return !Grounded || cur != null && cur.N != "sit" && cur.N != "sleep" && cur.N != "look" && cur.N != "wash"; } }
        /// <summary>The height of its head now, in art pixels.</summary>
        public int HeadTall { get { return Art.Ground + 1 - Art.Boxes[Frame].T; } }

        Ledge Under(double x, double y, double slack, long id)
        {
            foreach (Ledge l in world.Ledges)
                if ((id == 0 || l.Id == id) && Usable(l) && x >= l.X0 - 4 * U && x <= l.X1 + 4 * U && Math.Abs(l.Y - y) <= slack) return l;
            return null;
        }

        /// <summary>Where its feet may go on what it stands on.</summary>
        void Span(out double l, out double r)
        {
            Ledge c = On == On.Window ? Under(X, Gy, 4, Ledge) : null;
            l = c != null ? Clamp(c.X0 + 8 * U, Left, Right) : Left;
            r = c != null ? Math.Max(l, Clamp(c.X1 - 8 * U, Left, Right)) : Right;
        }

        void Stand(On on, double y, long id) { On = on; Ledge = id; Gy = Y = y; Up = 0; }

        void Clear() { todo.Clear(); }
        void Add(Act a) { todo.AddLast(a); }
        static Act New(string n) { return new Act { N = n, H = double.NaN, Pre = double.NaN, Post = double.NaN }; }
        static Act Sit(double d) { Act a = New("sit"); a.D = d; return a; }

        void Drop()
        {
            if (Grounded) Y = Gy - Up;
            On = On.Air; Up = 0; Crossing = false; Clear(); Begin(New("fall"));
        }

        void Show(Anim a, int k)
        {
            Clip c = ClipOf(a);
            Frame = c.Frames[((k % c.Frames.Length) + c.Frames.Length) % c.Frames.Length];
            Used[(int)a] = true;
        }
        /// <summary>The frame of a running animation, and the wait until its next one.</summary>
        double Play(Anim a, double t)
        {
            Clip c = ClipOf(a);
            Show(a, (int)(t / c.Ms));
            return Math.Max(10, c.Ms - t % c.Ms + Late);
        }

        void SetScreen(ScreenInfo s)
        {
            Screen = s;
            double k = sizeOn(s);
            if (k != U) U = k;
        }

        // ---- the moves: Begin once, Run each step. Run returns the wait, or 0 when the move is over.
        void Begin(Act a)
        {
            if (cur != null && cur.N == "sleep" && a.N != "sleep") touched = clock;
            cur = a; a.T = 0; Look = 1;
            double l, r;
            switch (a.N)
            {
                case "sit":
                    List<double> b = new List<double>();
                    for (double t = Between(500, 2500); t < a.D; t += Between(2200, 4600)) b.Add(t);
                    a.Blinks = b.ToArray();
                    double idle = ClipOf(Anim.Idle2).Length;
                    if (a.D > idle + 900 && rnd.NextDouble() < 0.6) { a.IdleAt = Between(500, a.D - idle - 200); a.IdleEnd = a.IdleAt + idle; }
                    break;
                case "hop":
                    Span(out l, out r);
                    a.X0 = X; a.X = Clamp(X + a.Dx, l, r);
                    if (double.IsNaN(a.Pre)) a.Pre = 110;
                    if (a.D <= 0) a.D = 290;
                    if (double.IsNaN(a.H)) a.H = 9 * U;
                    a.H = Math.Min(a.H, Math.Max(0, Gy - Highest));
                    break;
                case "leap":                                      // from where it is to (X, Y), over the higher of the two
                    if (Grounded) Y = Gy - Up;
                    On = On.Air; Up = 0;
                    if (Math.Abs(a.X - X) > 1) Face = Math.Sign(a.X - X);
                    a.G = 760 * U / 1e6;
                    a.Top = Math.Max(Math.Min(Y, a.Y) - 10 * U, Math.Min(Highest, Math.Min(Y, a.Y)));
                    a.X0 = X; a.Y0 = Y; a.Pre = 170;
                    a.T1 = Math.Sqrt(2 * Math.Max(0, Y - a.Top) / a.G);
                    a.D = Math.Max(60, a.T1 + Math.Sqrt(2 * Math.Max(0, a.Y - a.Top) / a.G));
                    break;
                case "fly":
                    a.Pre = Grounded ? 2 * ClipOf(Anim.Takeoff).Ms + 60 : 0;
                    if (Grounded) Y = Gy - Up;
                    Up = 0; Route(a); a.Len = a.Path[a.Path.Count - 1].D; a.Done = 0; a.I = 1;
                    break;
            }
        }

        double Run(Act a, double dt)
        {
            double t = a.T, l, r;
            switch (a.N)
            {
                case "sit": return RunSit(a);
                case "turn":
                    Show(Anim.Front, 0);
                    if (t < 130) return Fast;
                    Face = -Face; return 0;
                case "look":
                    Look = t > 700 && t < 1700 ? -1 : 1;
                    if (t < 300 || t >= 2000) Show(Anim.Sit, 0);
                    else if (t < 700 || t >= 1700) Show(Anim.Front, 0);
                    else if (t > 1150 && t < 1320) Show(Anim.Blink, 0);
                    else Show(Anim.Sit, 0);
                    return t < 2300 ? Middle : 0;
                case "wash":
                    return t < a.D ? Play(Anim.Wash, t) : 0;
                case "walk":
                {
                    Span(out l, out r);
                    double to = Clamp(a.X, l, r), go = Math.Sign(to - X), left = Math.Abs(to - X);
                    Clip c = ClipOf(Anim.Walk);
                    double step = 14 * U / c.Length * dt;         // a full cycle of steps is about 14 art pixels long
                    if (go != 0) Face = (int)go;
                    Play(Anim.Walk, t);
                    if (left > step) { X += go * step; return Fast; }
                    X = to; return 0;
                }
                case "run":
                {
                    Span(out l, out r);
                    double to = Clamp(a.X, l, r), go = Math.Sign(to - X), left = Math.Abs(to - X);
                    double step = 105 * Math.Max(U, 2) * Clamp(85 / ClipOf(Anim.Run).Ms, 0.7, 1.2) * dt / 1000;
                    if (go != 0) Face = (int)go;
                    Play(Anim.Run, t);
                    if (left > step) { X += go * step; return Fast; }
                    X = to; return 0;
                }
                case "hop":
                {
                    double p = (t - a.Pre) / a.D;
                    if (p < 0) { Show(Anim.Crouch, 0); return Fast; }
                    if (p < 1) { X = a.X0 + (a.X - a.X0) * p; Up = 4 * a.H * p * (1 - p); JumpFrame(p); return Fast; }
                    X = a.X; Up = 0; Show(Art.Hopper ? Anim.Walk : Anim.Crouch, 0);
                    return t < a.Pre + a.D + (double.IsNaN(a.Post) ? 90 : a.Post) ? Fast : 0;
                }
                case "leap":
                {
                    double q = t - a.Pre;
                    if (q < 0) { Show(Anim.Crouch, 0); return Fast; }
                    if (q < a.D)
                    {
                        X = a.X0 + (a.X - a.X0) * q / a.D; Y = a.Top + a.G * (q - a.T1) * (q - a.T1) / 2; JumpFrame(q / a.D);
                        if (q < a.T1 || Y < Screen.Floor) return Fast;
                    }
                    else X = a.X;
                    return LandAt(Math.Min(a.Y, Screen.Floor)) ? 0 : Fast;
                }
                case "fall":
                {
                    a.V = Math.Min(120 * U, a.V + 420 * U * dt / 1000);       // gently: it never drops faster than this
                    double y0 = Y, y1 = Y + a.V * dt / 1000;
                    Ledge best = null;
                    foreach (Ledge c in world.Ledges)
                        if (Usable(c) && X >= c.X0 && X <= c.X1 && c.Y >= y0 - 1 && c.Y <= y1 && (best == null || c.Y < best.Y)) best = c;
                    Show(Anim.Fall, 0); Y = y1;
                    if (best != null) { Stand(On.Window, best.Y, best.Id); todo.AddFirst(New("land")); return 0; }
                    if (y1 >= Screen.Floor) { Stand(On.Floor, Screen.Floor, 0); todo.AddFirst(New("land")); return 0; }
                    return Fast;
                }
                case "land":
                    if (t < 120) { Show(Anim.Land, 0); return Fast; }
                    Show(Anim.Crouch, 0);
                    return t < 220 ? Fast : 0;
                case "happy":                                     // the happy jump
                {
                    double p = (t - 120) / a.D;
                    if (p < 0) { Show(Anim.Crouch, 0); return Fast; }
                    Play(Anim.Happy, t - 120);
                    if (a.Mirror) Look = (int)((t - 120) / 380) % 2 == 0 ? 1 : -1;
                    if (p >= 1) { Up = 0; Look = 1; Show(Anim.Happy, 0); return t < 120 + a.D + 260 ? Fast : 0; }
                    Up = Art.HappyLifts ? 0 : 4 * Math.Min(a.H, Math.Max(0, Gy - Highest)) * Wave(p, a.D);
                    return Fast;
                }
                case "beg":
                    Play(Anim.Beg, t);
                    return t < a.D ? Middle : 0;
                case "eat":
                    if (!a.TurnedOnce) { a.TurnedOnce = true; Food = null; if (Eaten != null) Eaten(); }
                    Play(Anim.Eat, t);
                    return t < a.D ? Middle / 1.5 : 0;
                case "fly": return RunFly(a, dt);
                case "fold":
                {
                    double ms = ClipOf(Anim.Takeoff).Ms;
                    if (t < 2 * ms) { Show(Anim.Takeoff, t < ms ? 1 : 0); return Fast; }
                    Show(Anim.Sit, 0); return t < 2 * ms + 60 ? Fast : 0;
                }
                case "sleep":
                    if (t >= a.D && !sleepOrder) return 0;
                    return Math.Min(Play(Anim.Sleep, t), 700 - t % 700 + Late);           // breathing, and the next Z
                case "dangle":
                    return On == On.Hand ? Play(Anim.Dangle, t) : 0;
            }
            return 0;
        }

        static double Wave(double p, double d) { int n = Math.Max(1, (int)Math.Round(d / 420)); double q = p * n % 1; return q * (1 - q); }

        void JumpFrame(double p)
        {
            if (Art.Hopper) Show(Anim.Walk, p < 0.35 ? 1 : p < 0.72 ? 2 : 3); else Show(p < 0.74 ? Anim.Air : Anim.Land, 0);
            if (Art.Hopper && p >= 0.35 && p < 0.72 && cur.N == "leap") Show(Anim.Air, 0);
        }

        double RunSit(Act a)
        {
            double t = a.T, wait = 1000;
            Anim show = Anim.Sit; int k = 0;
            if (a.IdleAt >= 0 && t >= a.IdleAt && t < a.IdleEnd)
            {
                show = Anim.Idle2; double ms = ClipOf(Anim.Idle2).Ms, q = t - a.IdleAt;
                k = (int)(q / ms); wait = Math.Min(wait, ms - q % ms + Late);
            }
            else if (a.IdleAt > t) wait = Math.Min(wait, a.IdleAt - t + Late);
            foreach (double b in a.Blinks)
            {
                if (t >= b && t < b + 170) { if (show == Anim.Sit) show = Anim.Blink; wait = Math.Min(wait, b + 170 - t + Late); }
                else if (b > t) { wait = Math.Min(wait, b - t + Late); break; }
            }
            Show(show, k);
            return t < a.D ? Math.Max(20, Math.Min(wait, a.D - t + Late)) : 0;
        }

        // ---- flying
        double RunFly(Act a, double dt)
        {
            if (a.T < a.Pre) { double ms = ClipOf(Anim.Takeoff).Ms; Show(Anim.Takeoff, a.T < ms ? 0 : 1); return Fast; }
            On = On.Air;
            double rest = a.Len - a.Done, slow = Math.Min(1, Math.Min(0.35 + a.Done / (30 * U), 0.35 + rest / (45 * U)));
            a.Done += Art.FlyPace * Math.Max(U, Screen.Bounds.H / 360.0) * slow * dt / 1000;       // a tiny pet would need minutes across a big screen
            while (a.I < a.Path.Count - 1 && a.Path[a.I].D < a.Done) a.I++;
            Pt p = a.Path[a.I - 1], q = a.Path[a.I];
            double span = q.D - p.D, f = span > 0 ? Clamp((a.Done - p.D) / span, 0, 1) : 1;
            X = p.X + (q.X - p.X) * f; Y = p.Y + (q.Y - p.Y) * f;
            Crossing = q.Cross && p.S != q.S;
            string there = Crossing ? (f < 0.5 ? p.S : q.S) : q.S;
            if (there != Screen.Name) { ScreenInfo s = world.ByName(there); if (s == null) { Drop(); return Fast; } SetScreen(s); }
            if (!Crossing && goal != null && goal.ByUser && (Screen.Name == goal.Screen || a.To != goal.Screen)) { Drop(); return Fast; }      // called: it does not finish its round first
            double dx = q.X - p.X, dy = q.Y - p.Y;
            if (Math.Abs(dx) > 0.35 * Math.Abs(dy)) Face = dx < 0 ? -1 : 1;
            bool glide = rest > 50 * U && a.Done > 70 * U && dy >= -0.05 * Math.Abs(dx) && a.T % 2300 > 1550;      // still while it sinks or floats level
            if (glide) Show(Anim.Glide, 0); else Play(Anim.Fly, a.T);
            if (!Crossing) { X = Clamp(X, Left, Right); Y = Clamp(Y, Highest, Screen.Floor - (rest > 20 * U ? Art.Below * U : 0)); }
            if (a.Done < a.Len) return Fast;
            Crossing = false;
            return LandAt(a.Y) ? 0 : Fast;
        }

        /// <summary>Up from here, a few far points in the upper part of the screen (over to other screens when asked), down again.</summary>
        void Route(Act a)
        {
            ScreenInfo home = Screen; double homeU = U;
            List<ScreenInfo> way = a.To != null && a.To != Screen.Name ? Way(Screen, world.ByName(a.To)) : null;
            a.Path = new List<Pt>();
            a.Path.Add(new Pt { X = X, Y = Y, D = 0, S = Screen.Name });
            List<Pt> leg = new List<Pt>();
            leg.Add(new Pt { X = X, Y = Y });
            int side = X < (Left + Right) / 2 ? 1 : -1;
            if (way != null)
            {
                foreach (ScreenInfo next in way)
                {
                    Pt from, to;
                    Gate(Screen, next, out from, out to);
                    if (Math.Abs(from.X - X) > 4) side = from.X > X ? 1 : -1;
                    if (leg.Count == 1 && Grounded) { Face = side; leg.Add(new Pt { X = X + side * 16 * U, Y = Y - 14 * U }); }
                    leg.Add(from);
                    AddLeg(a.Path, leg);
                    SetScreen(next);
                    to.S = next.Name; to.Cross = true;
                    Pt last = a.Path[a.Path.Count - 1];
                    to.D = last.D + Dist(last, to);
                    a.Path.Add(to);
                    leg.Clear(); leg.Add(to);
                }
                side = leg[0].X < (Left + Right) / 2 ? 1 : -1;
            }
            // The landing place: a window's edge or the floor.
            List<Ledge> ledges = new List<Ledge>();
            foreach (Ledge c in world.Ledges) if (Usable(c) && !(On == On.Window && c.Id == Ledge) && Free((c.X0 + c.X1) / 2.0, c.Y, (c.X1 - c.X0) / 2.0)) ledges.Add(c);
            Ledge goalLedge = way == null && ledges.Count > 0 && rnd.NextDouble() < 0.55 ? ledges[rnd.Next(ledges.Count)] : null;
            double x = goalLedge != null ? Between(Clamp(goalLedge.X0 + 8 * U, Left, Right), Clamp(goalLedge.X1 - 8 * U, Left, Right)) : FreeSpot();
            a.X = x; a.Y = goalLedge != null ? goalLedge.Y : Screen.Floor;
            double top = Highest, room = Math.Max(0, Screen.Floor - top), wide = Right - Left;
            if (way == null) { Face = side; leg.Add(new Pt { X = X + side * 16 * U, Y = Y - 14 * U }); }
            for (int n = way == null ? 1 + rnd.Next(3) : 1; n > 0; n--)
            {
                leg.Add(new Pt { X = side > 0 ? Right - Between(0, 0.2) * wide : Left + Between(0, 0.2) * wide, Y = top + room * Between(0.04, 0.42) });
                side = -side;
            }
            leg.Add(new Pt { X = x + (leg[leg.Count - 1].X > x ? 1 : -1) * 22 * U, Y = a.Y - 16 * U });
            leg.Add(new Pt { X = x, Y = a.Y });
            AddLeg(a.Path, leg);
            if (a.Path.Count < 2) a.Path.Add(new Pt { X = x, Y = a.Y, D = 1, S = Screen.Name });
            Screen = home; U = homeU;
        }

        static double Dist(Pt a, Pt b) { return Math.Sqrt((a.X - b.X) * (a.X - b.X) + (a.Y - b.Y) * (a.Y - b.Y)); }

        /// <summary>A smooth curve through the points of one leg, kept inside the present screen.</summary>
        void AddLeg(List<Pt> path, List<Pt> leg)
        {
            for (int i = 1; i < leg.Count; i++) { Pt p = leg[i]; p.X = Clamp(p.X, Left, Right); p.Y = Clamp(p.Y, Highest, Screen.Floor); leg[i] = p; }
            Func<int, Pt> at = delegate(int i) { return leg[Math.Max(0, Math.Min(leg.Count - 1, i))]; };
            for (int i = 0; i < leg.Count - 1; i++) for (int k = 1; k <= 16; k++)
            {
                Pt p0 = at(i - 1), p1 = at(i), p2 = at(i + 1), p3 = at(i + 2), last = path[path.Count - 1];
                double t = k / 16.0;
                Pt q = new Pt { X = Clamp(Curve(p0.X, p1.X, p2.X, p3.X, t), Left, Right), Y = Clamp(Curve(p0.Y, p1.Y, p2.Y, p3.Y, t), Highest, Screen.Floor), S = Screen.Name };
                q.D = last.D + Dist(last, q);
                if (q.D - last.D > 0.5) path.Add(q);
            }
        }

        static double Curve(double p0, double p1, double p2, double p3, double t)
        {
            return 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t * t * t);
        }

        /// <summary>The screens to cross on the way to another one; null when they do not touch well enough.</summary>
        List<ScreenInfo> Way(ScreenInfo from, ScreenInfo to)
        {
            if (to == null || from == to) return null;
            Dictionary<ScreenInfo, ScreenInfo> came = new Dictionary<ScreenInfo, ScreenInfo>();
            Queue<ScreenInfo> next = new Queue<ScreenInfo>();
            came[from] = null; next.Enqueue(from);
            while (next.Count > 0)
            {
                ScreenInfo s = next.Dequeue();
                if (s == to)
                {
                    List<ScreenInfo> way = new List<ScreenInfo>();
                    for (; s != from; s = came[s]) way.Insert(0, s);
                    return way;
                }
                Pt a, b;
                foreach (ScreenInfo n in world.Screens) if (!came.ContainsKey(n) && Gate(s, n, out a, out b)) { came[n] = s; next.Enqueue(n); }
            }
            return null;
        }

        /// <summary>Two points straight opposite each other, one on each screen, to cross their common edge.</summary>
        bool Gate(ScreenInfo a, ScreenInfo b, out Pt from, out Pt to)
        {
            from = new Pt(); to = new Pt();
            double ua = sizeOn(a), ub = sizeOn(b), half = Art.Half, tall = Math.Max(ua, ub) * Art.Tall, hang = Math.Max(ua, ub) * Art.Below;
            bool right = Math.Abs(a.Bounds.R - b.Bounds.L) <= 2, left = Math.Abs(b.Bounds.R - a.Bounds.L) <= 2;
            bool down = Math.Abs(a.Bounds.B - b.Bounds.T) <= 2, up = Math.Abs(b.Bounds.B - a.Bounds.T) <= 2;
            double y0 = Math.Max(a.Work.T, b.Work.T) + tall, y1 = Math.Min(a.Floor, b.Floor) - hang;
            if ((right || left) && y1 > y0)
            {
                double y = y0 + (y1 - y0) * 0.4;
                from.Y = to.Y = y;
                from.X = right ? a.Work.R - half * ua : a.Work.L + half * ua;
                to.X = right ? b.Work.L + half * ub : b.Work.R - half * ub;
                return true;
            }
            double wide = Math.Max(ua, ub) * half, x0 = Math.Max(a.Work.L, b.Work.L) + wide, x1 = Math.Min(a.Work.R, b.Work.R) - wide;
            if ((down || up) && x1 > x0)
            {
                from.X = to.X = Clamp(X, x0, x1);
                from.Y = up ? a.Work.T + Art.Tall * ua : a.Floor - Art.Below * ua;
                to.Y = up ? b.Floor - Art.Below * ub : b.Work.T + Art.Tall * ub;
                return true;
            }
            return false;
        }

        // Coming down at y: on the window that is there, or on the floor; with nothing there it falls on.
        bool LandAt(double y)
        {
            X = Clamp(X, Left, Right);
            Ledge c = Under(X, y, 24, 0);
            if (c != null) { Stand(On.Window, c.Y, c.Id); return true; }
            if (y >= Screen.Floor - 2) { Stand(On.Floor, Screen.Floor, 0); return true; }
            Y = Math.Min(y, Screen.Floor); Drop(); return false;
        }

        // ---- the others
        double Room(Mind o) { return (Art.Half * U + o.Art.Half * o.U) * 0.72; }

        /// <summary>Is there no other pet around this place?</summary>
        bool Free(double x, double y, double wide)
        {
            foreach (Mind o in Others) if (!o.Away && o.Screen == Screen && Math.Abs((o.Grounded ? o.Gy : o.Y) - y) < 12 * U && Math.Abs(o.X - x) < Room(o) - Math.Min(wide, Room(o) / 2)) return false;
            return true;
        }

        double FreeSpot()
        {
            double x = Between(Left, Right);
            for (int i = 0; i < 6 && !Free(x, Screen.Floor, 0); i++) x = Between(Left, Right);
            return x;
        }

        // ---- what comes next
        void Toward(double dir) { int d = Math.Sign(dir); if (d != 0 && d != Face) Add(New("turn")); }

        /// <summary>To a place on the same ground: hops for a bunny, steps for the others, a run when it is far or in a hurry.</summary>
        void Go(double x, bool hurry)
        {
            double l, r; Span(out l, out r); x = Clamp(x, l, r);
            double way = x - X, far = Math.Abs(way);
            if (far < 1) return;
            Toward(way);
            if (hurry && far > 24 * U || far > 150 * U) { Act a = New("run"); a.X = x; Add(a); }
            else if (Art.Hopper)
            {
                int n = Math.Max(1, (int)Math.Round(far / (16 * U)));
                for (int i = 0; i < n; i++) { Act a = New("hop"); a.Dx = way / n; if (far / n < 6 * U) a.H = 5 * U; Add(a); }
            }
            else { Act a = New("walk"); a.X = x; Add(a); }
        }

        void Leap(double x, double y) { Act a = New("leap"); a.X = x; a.Y = y; Add(a); }

        bool UpPlan()
        {
            List<Ledge> near = new List<Ledge>();
            foreach (Ledge c in world.Ledges) if (Usable(c) && Math.Abs(c.Y - Gy) > 6 * U && Gy - c.Y <= 95 * U && !(On == On.Window && c.Id == Ledge)) near.Add(c);
            if (near.Count == 0) return false;
            Ledge t = near[rnd.Next(near.Count)];
            double a = Clamp(t.X0 + 9 * U, Left, Right), b = Clamp(t.X1 - 9 * U, Left, Right), to = Clamp(X + Between(-40, 40) * U, a, b), l, r;
            Span(out l, out r);
            double from = Clamp(to, l, r);
            if (Math.Abs(to - from) > 80 * U || !Free(to, t.Y, 0)) return false;
            if (Math.Abs(from - X) > 55 * U) Go(from - Math.Sign(from - X) * Between(15, 40) * U, true);
            Leap(to, t.Y);
            return true;
        }

        Act Happy(double d, double h) { Act a = New("happy"); a.D = d; a.H = h * U; return a; }

        Act Next()
        {
            if (todo.Count > 0) { Act f = todo.First.Value; todo.RemoveFirst(); return f; }
            if (On == On.Hand) return New("dangle");
            if (!Grounded) return New("fall");
            Act a = Decide();
            if (a != null) return a;
            if (todo.Count == 0) return Sit(400);
            a = todo.First.Value; todo.RemoveFirst(); return a;
        }

        /// <summary>The next move; null when it has been put on the list.</summary>
        Act Decide()
        {
            if (sleepOrder) { Act s = New("sleep"); s.D = 1e12; return s; }
            if (foodWaiting > 0 && Food == null) { foodWaiting--; PutFood(); }
            if (Food != null) return EatPlan();
            if (goal != null) return GoalPlan();
            if (playing) { PlayPlan(); return null; }
            if (Attention) { touched = clock; return Sit(700); }
            if (StepAway()) return null;
            if (Hungry && clock >= begAt)
            {
                begAt = clock + Between(110000, 220000); moved = true;
                Act b = New("beg"); b.D = Math.Max(2600, 2 * ClipOf(Anim.Beg).Length); return b;
            }
            if (clock - touched > QuietTime) { touched = clock; Act s = New("sleep"); s.D = Between(120000, 240000); s.Nap = true; return s; }
            if (clock >= flyAt)
            {
                flyAt = clock + Between(60000, 110000); moved = true;
                Act f = New("fly");
                if (world.Screens.Count > 1 && rnd.NextDouble() < 0.35) { ScreenInfo s = world.Screens[rnd.Next(world.Screens.Count)]; if (s != Screen && Way(Screen, s) != null) f.To = s.Name; }
                Add(New("fold")); return f;
            }
            if (moved && !(Stroll && rnd.NextDouble() < 0.6)) { moved = false; return Sit(Lively ? Between(900, 2600) : Between(1800, 5200)); }
            moved = true;
            double l, r; Span(out l, out r);
            double roomL = X - l, roomR = r - X, dir = roomL < 14 * U ? 1 : roomR < 14 * U ? -1 : rnd.NextDouble() < 0.7 ? Face : -Face, k = rnd.NextDouble();
            if (Lively && k < 0.3 && !Stroll) { Dance(); return null; }
            if (Stroll) { Wander(dir, l, r); return null; }
            if (On == On.Window)
            {
                if (k < 0.24)
                {
                    double x = Clamp(X + dir * Between(24, 60) * U, Left, Right);
                    if (Free(x, Screen.Floor, 0)) { Toward(x - X); Leap(x, Screen.Floor); }
                }
                else if (k < 0.34 && UpPlan()) { }
                else if (k < 0.44) return New("look");
                else if (k < 0.54) return Wash();
                else if (r - l > 20 * U) Wander(dir, l, r);
                else return New("look");
            }
            else if (k < 0.2 && UpPlan()) { }
            else if (k < 0.29) return New("look");
            else if (k < 0.39) return Wash();
            else if (k < 0.45) return Happy(560, 13);
            else if (k < 0.55) Go(FreeSpot(), true);
            else Wander(dir, l, r);
            return null;
        }

        Act Wash() { Act a = New("wash"); a.D = ClipOf(Anim.Wash).Length * Math.Round(Between(1500, 2800) / ClipOf(Anim.Wash).Length); a.D = Math.Max(a.D, ClipOf(Anim.Wash).Length); return a; }

        void Dance()
        {
            Act a = Happy(1520, 7); a.Mirror = true; cheerNotes = 1900; Add(a);
        }

        /// <summary>A few seconds of running after the mouse, in short legs so that it can follow, with a jump after each; at the end a dance.</summary>
        void PlayPlan()
        {
            touched = clock; moved = true;
            if (playEnd == 0) playEnd = clock + 7000;
            else if (clock >= playEnd) { playing = false; Dance(); return; }
            double way = ToyX - X, far = Math.Abs(way), dir = way >= 0 ? 1 : -1;
            Go(far > 26 * U ? X + dir * Math.Min(far - 12 * U, 90 * U) : X + dir * Between(26, 44) * U, true);      // to the mouse; when it is there, past it
            Add(Happy(420, 14));
        }

        void Wander(double dir, double l, double r)
        {
            double x = Clamp(X + dir * (Art.Hopper ? (2 + rnd.Next(4)) * Between(13, 19) : Between(28, 95)) * U, l, r);
            for (int i = 0; i < 4 && !Free(x, Gy, 0); i++) x = Clamp(X + (i % 2 == 0 ? -dir : dir) * Between(20, 110) * U, l, r);
            if (Free(x, Gy, 0)) Go(x, false);
        }

        bool StepAway()
        {
            foreach (Mind o in Others)
            {
                if (o.Away || o.Screen != Screen || !o.Grounded || Math.Abs(o.Gy - Gy) > 4 || Math.Abs(o.X - X) >= Room(o) * 0.9) continue;
                double l, r; Span(out l, out r);
                double need = Room(o) * 1.15, dir = X > o.X || X == o.X && rnd.Next(2) == 0 ? 1 : -1;
                double x = o.X + dir * need;
                if (x < l || x > r) x = o.X - dir * need;
                if (x < l || x > r)
                {
                    if (On == On.Window) { x = Clamp(X + dir * 40 * U, Left, Right); Leap(x, Screen.Floor); return true; }
                    continue;
                }
                if (!Free(x, Gy, 0)) x = Clamp(x + dir * need * 0.6, l, r);
                Go(x, false); return todo.Count > 0;
            }
            return false;
        }

        Act GoalPlan()
        {
            Goal g = goal;
            if (g.ByUser) touched = clock;
            if (g.Screen != Screen.Name)
            {
                ScreenInfo to = world.ByName(g.Screen);
                if (to == null) { goal = null; return Sit(300); }
                if (Way(Screen, to) != null) { Act f = New("fly"); f.To = g.Screen; Add(New("fold")); return f; }
                SetScreen(to); X = Clamp(g.X, Left, Right); Y = Highest; On = On.Air;             // the screens do not touch: it drops in from above
                return New("fall");
            }
            if (Math.Abs(g.Y - Gy) > 4)
            {
                if (g.Y < Gy) { goal = null; return Sit(300); }      // up there is for its own mood only
                double way = Clamp(g.X - X, -60 * U, 60 * U);
                double x = Clamp(X + way, Left, Right);
                Toward(x - X); Leap(x, g.Y); return null;
            }
            double l, r; Span(out l, out r);
            double at = Clamp(g.X, l, r);
            if (Math.Abs(at - X) >= 2) { Go(at, g.Hurry); if (todo.Count > 0) return null; }
            goal = null; GoalDone = true; moved = true;
            if (g.Then == "cheer") { heart = 1100; return Happy(420, 9); }
            if (g.Then == "greet") { Greet(g.Look); return null; }
            if (g.Then == "sleep") { Act s = New("sleep"); s.D = g.Time; s.Nap = true; return s; }
            return Sit(500);
        }

        // ---- food
        void PutFood()
        {
            double l, r; Span(out l, out r);
            double dir = Face, x = X + dir * 34 * U, reach = 13 * U;
            if (x > r + reach || x < l - reach) { dir = -dir; x = X + dir * 34 * U; }
            x = Clamp(x, l, r);
            Food = new FoodDrop { X = x, Y = Math.Max(Screen.Work.T + 14 * U, Gy - 26 * U), Screen = Screen.Name };
        }

        /// <summary>The ground under the food at or below the height y.</summary>
        double FoodGround(double y)
        {
            double best = Screen.Floor;
            foreach (Ledge c in world.Ledges) if (Usable(c) && Food.X >= c.X0 && Food.X <= c.X1 && c.Y >= y - 1 && c.Y < best) best = c.Y;
            return best;
        }

        void StepFood(double dt)
        {
            if (Food == null) return;
            Food.Age += dt;
            if (Food.Landed) return;
            Food.V = Math.Min(150 * U, Food.V + 500 * U * dt / 1000);
            double y = Food.Y + Food.V * dt / 1000, g = FoodGround(Food.Y);
            if (y >= g) { Food.Y = g; Food.Landed = true; Food.V = 0; } else Food.Y = y;
        }

        Act EatPlan()
        {
            touched = clock;
            if (Food.Screen != Screen.Name) { Food = null; foodWaiting++; return Sit(100); }
            if (!Food.Landed) { if (Math.Sign(Food.X - X) == -Face) { Add(New("turn")); return null; } return Sit(120); }
            double dir = Food.X >= X ? 1 : -1, l, r, reach = 13 * U;
            bool late = Food.Age > 20000;                         // something is in the way all the time: it eats where it is
            if (!late && Math.Abs(Food.Y - Gy) > 4)
            {
                if (Food.Y < Gy) { Food.Landed = false; Food.Y = Gy - 4; return Sit(150); }                        // it lies too high: it rolls down
                double x = Clamp(Clamp(Food.X - dir * 20 * U, X - 60 * U, X + 60 * U), Left, Right);
                Toward(x - X); Leap(x, Food.Y); return null;
            }
            Span(out l, out r);
            double spot = Food.X - dir * reach;
            if (spot < l || spot > r) spot = Food.X + dir * reach;
            spot = Clamp(spot, l, r);
            if (!late && Math.Abs(spot - X) > 2) { Go(spot, false); if (todo.Count > 0) return null; }
            int want = Food.X >= X ? 1 : -1;
            if (Face != want) { Add(New("turn")); return null; }
            Clip c = ClipOf(Anim.Eat);
            Act e = New("eat"); e.D = c.Length * Math.Max(1, Math.Round(2700 / c.Length));
            Add(Happy(420, 9)); moved = true;
            return e;
        }

        // ---- what the others tell it to do
        public void Place(ScreenInfo s, World w, double x)
        {
            world = w; SetScreen(s);
            X = Clamp(x, Left, Right); Y = Math.Max(Highest, Screen.Floor - 70 * U); On = On.Air; Up = 0;
            Clear(); Begin(New("fall"));
        }

        public void Tap()
        {
            touched = clock; heart = 1100;
            if (sleepOrder || Sleeping) { sleepOrder = false; if (Grounded) { Clear(); Up = 0; Begin(Happy(420, 9)); } return; }
            if (!Grounded || cur.N == "fly" || cur.N == "eat") return;       // in the air: hearts only
            Clear(); moved = true; Up = 0; Begin(Happy(420, 9));
        }

        public void Feed()
        {
            touched = clock; sleepOrder = false;
            if (foodWaiting + (Food != null ? 1 : 0) < 3) foodWaiting++;      // three at once is plenty
            goal = null; playing = false;
            Interrupt();
        }

        public void FlyNow()
        {
            touched = clock; sleepOrder = playing = false;
            if (On == On.Air && cur.N != "fly") flyAt = clock;    // in a jump or falling: as soon as it is down
            if (!Grounded || cur.N == "fly") return;
            goal = null; Clear(); Up = 0; moved = true; flyAt = clock + Between(60000, 110000);
            Begin(New("fly")); Add(New("fold"));
        }

        public void PlayNow()
        {
            touched = clock; sleepOrder = false; goal = null; playing = true; playEnd = 0;
            Interrupt();
        }

        public void SleepNow(bool on)
        {
            touched = clock;
            if (on) { sleepOrder = true; goal = null; playing = false; if (Grounded && cur.N != "fly") { Clear(); Up = 0; Begin(Next()); } }
            else if (Sleeping || sleepOrder) { sleepOrder = false; if (Sleeping) { Clear(); Begin(Sit(1500)); } }
        }

        public void GoTo(Goal g)
        {
            goal = g; GoalDone = playing = false;
            if (g.ByUser) { sleepOrder = false; touched = clock; }
            Interrupt();
        }
        public void CancelGoal() { goal = null; }

        /// <summary>Leaves a quiet move at once; a jump or a flight ends first.</summary>
        void Interrupt()
        {
            if (Grounded && cur != null && cur.N != "fly" && cur.N != "fold" && cur.N != "eat" && cur.N != "hop") { Clear(); Up = 0; Begin(Next()); }
            else if (cur != null && cur.N != "fly" && cur.N != "eat") Clear();
        }

        public void Greet(double x)
        {
            if (!Grounded) return;
            Clear(); Up = 0; heart = 0;
            int want = x >= X ? 1 : -1;
            if (want != Face) Add(New("turn"));
            Act s = Sit(350); Add(s);
            Act h = Happy(840, 6); Add(h); Add(Sit(900)); greetHearts = 2100;
            moved = false;
            Act f = todo.First.Value; todo.RemoveFirst(); Begin(f);
        }

        public void WaitHere(double ms) { if (Idle) { Clear(); Begin(Sit(ms)); } }

        // Taken by the mouse. The feet are given; row 4 of the dangling picture hangs at the pointer.
        public void Grab() { touched = clock; sleepOrder = playing = false; Clear(); goal = null; On = On.Hand; Up = 0; Crossing = false; Begin(New("dangle")); }
        public void DragTo(double mouseX, double mouseY)
        {
            if (On != On.Hand) return;
            ScreenInfo s = world.At(mouseX, mouseY);
            if (s != null && s != Screen) SetScreen(s);
            int row = Art.Boxes[ClipOf(Anim.Dangle).Frames[0]].T + 5;
            double x = Clamp(mouseX, Left, Right), y = Clamp(mouseY + (Art.Ground + 1 - row) * U, Highest, Screen.Floor - Art.Below * U);
            if (Math.Abs(x - X) > 2) Face = x > X ? 1 : -1;
            X = x; Y = Math.Min(y, Screen.Floor); touched = clock;
        }
        public void Release() { if (On == On.Hand) { On = On.Air; Clear(); Begin(New("fall")); } }

        /// <summary>The size was changed: the feet stay where they are.</summary>
        public void Resized()
        {
            double before = U;
            U = sizeOn(Screen);
            if (U == before) return;
            if (Grounded)
            {
                bool eating = cur.N == "eat", sleeping = Sleeping;
                Up = 0;
                if (On == On.Window && Under(X, Gy, 4, Ledge) == null) { Drop(); return; }
                if (!sleeping && !eating) { Clear(); Begin(Sit(800)); }
                X = Clamp(X, Left, Right);
            }
            else if (On == On.Air) { X = Clamp(X, Left, Right); Y = Clamp(Y, Highest, Screen.Floor); Drop(); }
            Settle();
        }

        /// <summary>The desktop as it is now. layout: screens or taskbar have changed.</summary>
        public void See(World w, bool layout)
        {
            world = w;
            ScreenInfo s = w.ByName(Screen.Name);
            bool gone = s == null;
            if (gone) s = w.At(X, Y);
            if (s == null) return;
            SetScreen(s);
            if (gone || layout)
            {
                X = Clamp(X, Left, Right);
                if (Food != null && (gone || Food.X < s.Work.L || Food.X > s.Work.R)) { Food = null; foodWaiting++; }
            }
            if (On == On.Floor && (gone || Screen.Floor - Gy > 24)) { Y = Clamp(Gy - Up, Highest, Screen.Floor); On = On.Air; Drop(); }
            else if (On == On.Floor) Gy = Screen.Floor;
            else if (On == On.Window)
            {
                Ledge c = Under(X, Gy, 3, Ledge);
                if (c != null && !gone) Gy = c.Y;
                else { Y = Clamp(Gy - Up, Highest, Screen.Floor); On = On.Air; Drop(); }
            }
            else if (On == On.Air && (gone || layout)) { Y = Clamp(Y, Highest, Screen.Floor); Drop(); }
            else if (On == On.Air) Y = Math.Min(Y, Screen.Floor);
            else if (On == On.Hand) Y = Clamp(Y, Highest, Screen.Floor);
            if (Food != null && Food.Landed && Math.Abs(FoodGround(Food.Y) - Food.Y) > 1)
            {
                if (Food.Y > Screen.Floor) Food.Y = Screen.Floor; else { Food.Landed = false; Food.V = 0; }
            }
            Settle();
        }

        void Settle() { if (Grounded) Y = Gy - Up; }

        public double Step(double dt)
        {
            clock += dt;
            heart = Math.Max(0, heart - dt); cheerNotes = Math.Max(0, cheerNotes - dt); greetHearts = Math.Max(0, greetHearts - dt);
            StepFood(dt);
            if (cur == null) Begin(Next());
            cur.T += dt;
            string was = cur.N;
            double wait = Run(cur, dt);
            if (wait <= 0) { if (was == "eat") heart = 1100; Begin(Next()); if (Grounded) Up = 0; wait = cur.N == "sit" ? Math.Max(20, Run(cur, 0)) : Fast; }
            if (!Crossing && On != On.Hand) { X = Clamp(X, Left, Right); if (On == On.Air) Y = Clamp(Y, Highest, Screen.Floor); }
            if (Grounded) Up = Math.Min(Up, Math.Max(0, Gy - Highest));
            Settle(); Effects();
            if (Food != null && !Food.Landed) wait = Math.Min(wait, Fast);
            return heart > 0 || cheerNotes > 0 || greetHearts > 0 ? Math.Min(wait, Middle) : wait;
        }

        void Effects()
        {
            Fx.Clear();
            int head = Art.SitTall;
            if (heart > 0)
            {
                double p = 1 - heart / 1100;
                Fx.Add(new FxSpot(FxKind.Heart, 0, -head - 5 - Math.Round(p * 7)));
                if (p > 0.15) Fx.Add(new FxSpot(FxKind.SmallHeart, -10, -head - Math.Round(p * 9)));
                if (p > 0.3) Fx.Add(new FxSpot(FxKind.SmallHeart, 10, -head + 2 - Math.Round(p * 9)));
            }
            else if (greetHearts > 0 && greetHearts < 1700)
            {
                double p = (1700 - greetHearts) / 850 % 1;
                Fx.Add(new FxSpot(FxKind.SmallHeart, Face * (4 + Math.Round(p * 3)), -head - 3 - Math.Round(p * 8)));
            }
            else if (cheerNotes > 0)
            {
                int k = (int)(cheerNotes / 200);
                Fx.Add(new FxSpot(FxKind.Note, -11 + k % 2, -head - 2 - k % 3));
                Fx.Add(new FxSpot(FxKind.Star, 12 - k % 2, -head - 4 - (k + 1) % 3));
            }
            else if (cur.N == "sleep" && Grounded)
            {
                int k = (int)(cur.T / 700) % 5;
                if (k > 0) Fx.Add(new FxSpot(k > 2 ? FxKind.BigZ : FxKind.Z, Face * (8 + k), -Art.SleepTall - 1 - k * 2));
            }
            else if (cur.N == "beg") Fx.Add(new FxSpot(FxKind.Bubble, Face * 13, -head - 12));
            if (cur.N == "eat")
            {
                for (int i = 0; i < 4; i++)
                {
                    double q = (cur.T / 520 + i * 0.27) % 1;
                    Fx.Add(new FxSpot(i % 2 == 0 ? FxKind.BigCrumb : FxKind.Crumb, Face * (9 + i * 1.6 + q * 3), -8 + 14 * q * q - 4 * q));
                }
            }
        }
    }
}
