// The pets' pictures: reads the pet files (format 1), checks them, and hands out frames and colours.
using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Text;
using System.Web.Script.Serialization;

namespace DeskPets
{
    enum Anim { Sit, Blink, Idle2, Front, Happy, Wash, Walk, Run, Crouch, Air, Fall, Land, Takeoff, Fly, Glide, Dangle, Sleep, Eat, Beg }

    sealed class Clip
    {
        public int[] Frames;
        public double Ms;
        public double Length { get { return Frames.Length * Ms; } }
    }

    sealed class PetColour
    {
        public string Id, Title;
        public int[] Ink;              // 256 colours by letter, premultiplied ARGB, 0 = clear
        public int Dot;                // the colour that covers most of the sitting pet: its dot in the chooser
    }

    sealed class PetArt
    {
        public const int W = 44, H = 42, Mid = 21, Kinds = 19;
        public string Id, Title, Group, FlyStyle, FoodTitle;
        public List<PetColour> Colours = new List<PetColour>();
        public List<string[]> Frames = new List<string[]>();
        public Box[] Boxes;            // the drawn part of each frame
        public Clip[] Clips = new Clip[Kinds];
        public bool HasEat, HasBeg;
        public int Food = -1;          // the frame with the food, or -1
        public int Ground;             // the lowest row of the sitting pet: its feet
        public int Half;               // the room it needs left and right of its feet, any frame
        public int Tall;               // the room it needs above its feet, any frame
        public int Below;              // rows that hang under the feet while it flies or dangles
        public int SitTall, SleepTall; // how high it is when it sits and sleeps
        public bool Hopper;            // its walk is a hop (bunny, frog)
        public bool HappyLifts;        // its happy frames jump by themselves
        public double FlyPace;         // art pixels a second

        public PetColour Colour(string id)
        {
            foreach (PetColour c in Colours) if (c.Id == id) return c;
            return Colours[0];
        }

        static readonly string[] Names = { "sit", "blink", "idle2", "front", "happy", "wash", "walk", "run", "crouch", "air", "fall", "land", "takeoff", "fly", "glide", "dangle", "sleep", "eat", "beg" };

        /// <summary>Reads one pet file. Throws with a clear sentence when it is not right.</summary>
        public static PetArt Read(string json)
        {
            Dictionary<string, object> d = Json.Object(json);
            if (Json.Int(d, "format", 0) != 1) throw new FormatException("format is not 1");
            if (Json.Int(d, "w", 0) != W || Json.Int(d, "h", 0) != H) throw new FormatException("the canvas is not 44 x 42");
            PetArt a = new PetArt();
            a.Id = Json.Text(d, "id", ""); a.Title = Json.Text(d, "title", a.Id); a.Group = Json.Text(d, "group", "More"); a.FlyStyle = Json.Text(d, "flyStyle", "wings");
            if (a.Id.Length == 0 || a.Id.Length > 40 || a.Title.Length == 0 || a.Title.Length > 40) throw new FormatException("no usable id or title");

            Dictionary<string, object> frames = Json.Sub(d, "frames");
            if (frames == null || frames.Count == 0 || frames.Count > 400) throw new FormatException("no frames");
            Dictionary<string, int> at = new Dictionary<string, int>();
            foreach (KeyValuePair<string, object> f in frames)
            {
                object[] rows = f.Value as object[];
                if (rows == null || rows.Length != H) throw new FormatException("frame " + f.Key + " does not have 42 rows");
                string[] text = new string[H];
                for (int i = 0; i < H; i++)
                {
                    text[i] = rows[i] as string;
                    if (text[i] == null || text[i].Length != W) throw new FormatException("frame " + f.Key + ", row " + i + " does not have 44 letters");
                    foreach (char c in text[i]) if (c > 255) throw new FormatException("frame " + f.Key + " has a letter that is not allowed");
                }
                at[f.Key] = a.Frames.Count; a.Frames.Add(text);
            }

            Dictionary<string, object> anims = Json.Sub(d, "anims");
            if (anims == null) throw new FormatException("no anims");
            for (int k = 0; k < Kinds; k++)
            {
                Dictionary<string, object> one = Json.Sub(anims, Names[k]);
                if (one == null) { if (k >= (int)Anim.Eat) continue; throw new FormatException("animation " + Names[k] + " is missing"); }
                object[] list = one.ContainsKey("frames") ? one["frames"] as object[] : null;
                if (list == null || list.Length == 0) throw new FormatException("animation " + Names[k] + " has no frames");
                Clip clip = new Clip { Frames = new int[list.Length], Ms = Math.Max(20, Json.Number(one, "ms", 150)) };
                for (int i = 0; i < list.Length; i++)
                {
                    string n = list[i] as string;
                    if (n == null || !at.ContainsKey(n)) throw new FormatException("animation " + Names[k] + " names a frame that is not there: " + n);
                    clip.Frames[i] = at[n];
                }
                a.Clips[k] = clip;
            }
            a.HasEat = a.Clips[(int)Anim.Eat] != null; a.HasBeg = a.Clips[(int)Anim.Beg] != null;
            if (!a.HasEat) a.Clips[(int)Anim.Eat] = a.Clips[(int)Anim.Happy];
            if (!a.HasBeg) a.Clips[(int)Anim.Beg] = a.Clips[(int)Anim.Happy];
            Dictionary<string, object> food = Json.Sub(d, "food");
            if (food != null && at.ContainsKey(Json.Text(food, "frame", ""))) { a.Food = at[Json.Text(food, "frame", "")]; a.FoodTitle = Json.Text(food, "title", "Food"); }

            object[] colours = d.ContainsKey("colours") ? d["colours"] as object[] : null;
            if (colours == null || colours.Length == 0) throw new FormatException("no colours");
            foreach (object o in colours) a.Colours.Add(ReadColour(o as Dictionary<string, object>, a));
            a.Measure();
            return a;
        }

        static PetColour ReadColour(Dictionary<string, object> d, PetArt a)
        {
            Dictionary<string, object> p = d == null ? null : Json.Sub(d, "palette");
            if (p == null) throw new FormatException("a colour without a palette");
            PetColour c = new PetColour { Id = Json.Text(d, "id", "c" + a.Colours.Count), Title = Json.Text(d, "title", "Colour"), Ink = Pal.Read(p) };
            int[] count = new int[256];
            foreach (string row in a.Frames[a.Clips[(int)Anim.Sit].Frames[0]]) foreach (char l in row) if (l != '.' && l != 'K') count[l]++;
            int most = 0;
            for (int i = 1; i < 256; i++) if (count[i] > count[most]) most = i;
            c.Dot = c.Ink[most];
            foreach (string[] f in a.Frames) foreach (string row in f) foreach (char l in row)
                if (l != '.' && c.Ink[l] == 0) { if (!p.ContainsKey(l.ToString())) throw new FormatException("colour " + c.Id + " has no letter " + l); }
            return c;
        }

        void Measure()
        {
            Boxes = new Box[Frames.Count];
            for (int i = 0; i < Frames.Count; i++) Boxes[i] = Around(Frames[i]);
            Box sit = Boxes[Clips[(int)Anim.Sit].Frames[0]];
            if (sit.Empty) throw new FormatException("the sitting pet is empty");
            Ground = sit.B - 1; SitTall = Ground + 1 - sit.T;
            SleepTall = Ground + 1 - Boxes[Clips[(int)Anim.Sleep].Frames[0]].T;
            Half = 8; Tall = SitTall; Below = 0;
            foreach (Clip c in Clips) foreach (int f in c.Frames)
            {
                Box b = Boxes[f];
                if (b.Empty) throw new FormatException("an animation has an empty frame");
                Half = Math.Max(Half, Math.Max(Mid + 1 - b.L, b.R - Mid));
                Tall = Math.Max(Tall, Ground + 1 - b.T);
                Below = Math.Max(Below, b.B - 1 - Ground);
            }
            int crouch = Clips[(int)Anim.Crouch].Frames[0];
            Hopper = Array.IndexOf(Clips[(int)Anim.Walk].Frames, crouch) >= 0;
            foreach (int f in Clips[(int)Anim.Happy].Frames) if (Boxes[f].B - 1 <= Ground - 2) HappyLifts = true;
            string s = FlyStyle.ToLowerInvariant();
            FlyPace = Has(s, "balloon", "parachute", "umbrella", "leaf", "bubble", "float", "cloud", "kite") ? 56 : Has(s, "jet", "rocket", "broom") ? 92 : 78;
        }

        static bool Has(string s, params string[] words)
        {
            foreach (string w in words) if (s.Contains(w)) return true;
            return false;
        }

        static Box Around(string[] rows)
        {
            Box b = new Box(99, 99, 0, 0);
            for (int y = 0; y < rows.Length; y++) for (int x = 0; x < rows[y].Length; x++)
                if (rows[y][x] != '.') { b.L = Math.Min(b.L, x); b.T = Math.Min(b.T, y); b.R = Math.Max(b.R, x + 1); b.B = Math.Max(b.B, y + 1); }
            return b;
        }
    }

    /// <summary>Colours by letter.</summary>
    static class Pal
    {
        public static int[] Read(Dictionary<string, object> p)
        {
            int[] ink = new int[256];
            foreach (KeyValuePair<string, object> e in p)
            {
                if (e.Key.Length != 1 || e.Key[0] > 255) throw new FormatException("palette letter " + e.Key);
                ink[e.Key[0]] = Parse(e.Value as string);
            }
            return ink;
        }

        /// <summary>#rrggbb or #rrggbbaa to premultiplied ARGB.</summary>
        public static int Parse(string s)
        {
            uint v;
            if (s == null || s.Length != 7 && s.Length != 9 || s[0] != '#' || !uint.TryParse(s.Substring(1), System.Globalization.NumberStyles.HexNumber, null, out v)) throw new FormatException("colour " + s);
            uint a = s.Length == 9 ? v & 255 : 255;
            if (s.Length == 9) v >>= 8;
            return Pre(a, (v >> 16) & 255, (v >> 8) & 255, v & 255);
        }

        public static int Pre(uint a, uint r, uint g, uint b)
        {
            return unchecked((int)(a << 24 | (r * a + 127) / 255 << 16 | (g * a + 127) / 255 << 8 | (b * a + 127) / 255));
        }
    }

    /// <summary>The small pictures: hearts, Z, notes, stars, a bubble, crumbs. Built in, and replaced by _fx.json where it has them.</summary>
    sealed class FxArt
    {
        public readonly Dictionary<string, string[]> Frames = new Dictionary<string, string[]>();
        public readonly int[] Ink;

        public FxArt(string json)
        {
            Dictionary<string, string> own = new Dictionary<string, string> { { "K", "#4d5f8c" }, { "H", "#ff5c7f" }, { "h", "#ffc2d0" }, { "Z", "#5b93ee" }, { "N", "#8a63e8" }, { "S", "#ffd34d" }, { "t", "#fff3c4" }, { "Q", "#ffffff" }, { "C", "#c98d4e" }, { "c", "#8a5a2c" } };
            Dictionary<string, object> pal = new Dictionary<string, object>();
            foreach (KeyValuePair<string, string> e in own) pal[e.Key] = e.Value;
            Frames["heart1"] = new[] { "..KK.KK..", ".KHHKHHK.", "KHhHHHHHK", "KHHHHHHHK", ".KHHHHHK.", "..KHHHK..", "...KHK...", "....K...." };
            Frames["heart2"] = new[] { "..K.K..", ".KHKHK.", "KHhHHHK", ".KHHHK.", "..KHK..", "...K..." };
            Frames["z1"] = new[] { "ZZZZ", "..Z.", ".Z..", "ZZZZ" };
            Frames["z2"] = new[] { "ZZZZZ", "...Z.", "..Z..", ".Z...", "ZZZZZ" };
            Frames["note"] = Frames["heart2"]; Frames["star"] = Frames["heart2"];
            Frames["crumb1"] = new[] { "cC", "Cc" };
            Frames["crumb2"] = new[] { "C" };
            // The bubble leaves room for a 12 x 12 food picture in its middle; its tail points down to the pet.
            Frames["bubble"] = new[] { "....KKKKKKKKKK....", "..KKQQQQQQQQQQKK..", ".KQQQQQQQQQQQQQQK.", ".KQQQQQQQQQQQQQQK.", "KQQQQQQQQQQQQQQQQK", "KQQQQQQQQQQQQQQQQK", "KQQQQQQQQQQQQQQQQK", "KQQQQQQQQQQQQQQQQK", "KQQQQQQQQQQQQQQQQK", "KQQQQQQQQQQQQQQQQK", "KQQQQQQQQQQQQQQQQK", "KQQQQQQQQQQQQQQQQK", "KQQQQQQQQQQQQQQQQK", ".KQQQQQQQQQQQQQQK.", ".KQQQQQQQQQQQQQQK.", "..KKQQQQQQQQQQKK..", "....KKKKKKKKKK....", "...KKK............", "..KQQQK...........", "...KKK............", ".KK...............", ".KK..............." };
            if (json != null)
                try
                {
                    Dictionary<string, object> d = Json.Object(json), f = Json.Sub(d, "frames"), p = Json.Sub(d, "palette");
                    if (p != null) { Pal.Read(p); foreach (KeyValuePair<string, object> e in p) pal[e.Key] = e.Value; }
                    if (f != null) foreach (KeyValuePair<string, object> e in f)
                    {
                        if (e.Key == "bubble") continue;     // our own: its middle is known
                        object[] rows = e.Value as object[]; if (rows == null || rows.Length == 0) continue;
                        string[] t = new string[rows.Length]; bool good = true;
                        for (int i = 0; i < t.Length; i++) { t[i] = rows[i] as string; good &= t[i] != null && t[i].Length == (rows[0] as string ?? "").Length; }
                        if (good) Frames[e.Key] = t;
                    }
                }
                catch (Exception) { /* the built-in ones stay */ }
            Ink = Pal.Read(pal);
        }
    }

    /// <summary>All pets there are: those inside the program and extra files in the user's folder.</summary>
    sealed class Library
    {
        public static readonly string[] GroupOrder = { "Home", "Forest", "Birds", "Farm and desert", "Water", "Fantasy" };
        public readonly List<PetArt> Pets = new List<PetArt>();
        public readonly List<string> Skipped = new List<string>();
        public FxArt Fx;

        public PetArt Find(string id)
        {
            foreach (PetArt p in Pets) if (p.Id == id) return p;
            return null;
        }

        /// <summary>The pet with this id, or the first one there is.</summary>
        public PetArt Get(string id) { return Find(id) ?? Pets[0]; }

        public void Add(PetArt a)
        {
            if (Find(a.Id) != null) throw new FormatException("a pet with the id " + a.Id + " is already there");
            Pets.Add(a);
        }

        public static Library Load(string extraFolder)
        {
            Library lib = new Library();
            Assembly me = Assembly.GetExecutingAssembly();
            string fx = null;
            foreach (string name in me.GetManifestResourceNames())
            {
                if (!name.StartsWith("pet.")) continue;
                try
                {
                    string text;
                    using (Stream s = me.GetManifestResourceStream(name))
                    using (GZipStream z = new GZipStream(s, CompressionMode.Decompress))
                    using (StreamReader r = new StreamReader(z, Encoding.UTF8)) text = r.ReadToEnd();
                    if (name == "pet._fx") fx = text; else lib.Add(PetArt.Read(text));
                }
                catch (Exception e) { lib.Skipped.Add(name + ": " + e.Message); }
            }
            lib.Fx = new FxArt(fx);
            lib.AddFolder(extraFolder);
            if (lib.Pets.Count == 0) throw new InvalidOperationException("There is no pet in the program.");
            lib.Pets.Sort(delegate(PetArt a, PetArt b)
            {
                int g = Rank(a.Group).CompareTo(Rank(b.Group));
                if (g == 0) g = string.Compare(a.Group, b.Group, StringComparison.OrdinalIgnoreCase);
                if (g == 0) g = (a.Id == "bunny" ? 0 : 1).CompareTo(b.Id == "bunny" ? 0 : 1);
                return g != 0 ? g : string.Compare(a.Title, b.Title, StringComparison.OrdinalIgnoreCase);
            });
            return lib;
        }

        public void AddFolder(string folder)
        {
            if (folder == null || !Directory.Exists(folder)) return;
            foreach (string f in Directory.GetFiles(folder, "*.json"))
            {
                if (Path.GetFileName(f).StartsWith("_")) continue;
                try
                {
                    if (new FileInfo(f).Length > 4000000) throw new FormatException("the file is too big");
                    Add(PetArt.Read(File.ReadAllText(f, Encoding.UTF8)));
                }
                catch (Exception e) { Skipped.Add(Path.GetFileName(f) + ": " + e.Message); }
            }
        }

        static int Rank(string g) { int i = Array.IndexOf(GroupOrder, g); return i < 0 ? 99 : i; }
    }

    /// <summary>Small helpers around the JSON reader that comes with Windows.</summary>
    static class Json
    {
        public static Dictionary<string, object> Object(string text)
        {
            JavaScriptSerializer js = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
            Dictionary<string, object> d = js.DeserializeObject(text.TrimStart('\uFEFF')) as Dictionary<string, object>;
            if (d == null) throw new FormatException("not a JSON object");
            return d;
        }
        public static string Write(object o) { return new JavaScriptSerializer { MaxJsonLength = int.MaxValue }.Serialize(o); }
        public static Dictionary<string, object> Sub(Dictionary<string, object> d, string k) { object v; return d != null && d.TryGetValue(k, out v) ? v as Dictionary<string, object> : null; }
        public static string Text(Dictionary<string, object> d, string k, string other) { object v; return d != null && d.TryGetValue(k, out v) && v is string ? (string)v : other; }
        public static bool Flag(Dictionary<string, object> d, string k, bool other) { object v; return d != null && d.TryGetValue(k, out v) && v is bool ? (bool)v : other; }
        public static double Number(Dictionary<string, object> d, string k, double other)
        {
            object v;
            if (d == null || !d.TryGetValue(k, out v) || !(v is int || v is long || v is decimal || v is double)) return other;
            double n = Convert.ToDouble(v); return double.IsNaN(n) || double.IsInfinity(n) ? other : n;
        }
        public static int Int(Dictionary<string, object> d, string k, int other) { double n = Number(d, k, other); return n < -1e9 || n > 1e9 ? other : (int)n; }
    }
}
