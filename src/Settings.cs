// The choices: which pets, their colours and sizes, their tummies. Kept in %APPDATA%\DeskPets\settings.json.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;

namespace DeskPets
{
    sealed class PetChoice
    {
        public string Pet, Colour;
        public int Size;
        public PetChoice Copy() { return new PetChoice { Pet = Pet, Colour = Colour, Size = Size }; }
    }

    sealed class Settings
    {
        public const int MinPets = 1, MaxPets = 3, MinSize = 1, MaxSize = 8;
        int count = 1;
        public int Count { get { return count; } set { count = Math.Max(MinPets, Math.Min(MaxPets, value)); } }
        public PetChoice[] Pets = new PetChoice[MaxPets];         // always three; the first Count are out
        public bool SameSize, Started;                            // Started: the pets have been let out once
        public bool MenuSmall;                                    // the floating menu is a small pill
        public System.Drawing.Point? MenuAt;                      // where the user put it; null: the usual place
        public List<string> HideWhileFiles = new List<string>();
        public Dictionary<string, Tummy> Tummies = new Dictionary<string, Tummy>();

        public static Settings Fresh(int size)
        {
            Settings s = new Settings();
            string[] ids = { "bunny", "cat", "fox" };
            for (int i = 0; i < MaxPets; i++) s.Pets[i] = new PetChoice { Pet = ids[i], Colour = "", Size = Fit(size) };
            return s;
        }
        public static int Fit(int size) { return Math.Max(MinSize, Math.Min(MaxSize, size)); }

        /// <summary>The usual size: 3, one more on a high-resolution screen.</summary>
        public static int UsualSize(ScreenInfo main) { return main != null && (main.Scale >= 1.5 || main.Bounds.H >= 1400) ? 4 : 3; }

        /// <summary>Unknown pets (a file that is gone) become known ones; colours that do not exist become the first one.</summary>
        public void Check(Library lib)
        {
            foreach (PetChoice c in Pets)
            {
                if (lib.Find(c.Pet) == null) { c.Pet = lib.Pets[0].Id; c.Colour = ""; }
                c.Colour = lib.Get(c.Pet).Colour(c.Colour).Id;
                c.Size = Fit(c.Size);
            }
        }

        /// <summary>Two bunnies have two tummies: "bunny" and "bunny#2".</summary>
        public Tummy TummyOf(int slot, DateTime utc)
        {
            int same = 1;
            for (int i = 0; i < slot; i++) if (Pets[i].Pet == Pets[slot].Pet) same++;
            string key = Pets[slot].Pet + (same > 1 ? "#" + same : "");
            Tummy t;
            if (!Tummies.TryGetValue(key, out t)) Tummies[key] = t = new Tummy(utc);
            return t;
        }

        public void SetSize(int slot, int size)
        {
            size = Fit(size);
            if (SameSize) foreach (PetChoice c in Pets) c.Size = size; else Pets[slot].Size = size;
        }

        /// <summary>The choices only, without the tummies: the chooser works on a copy.</summary>
        public Settings Copy()
        {
            Settings s = (Settings)MemberwiseClone();
            s.Pets = new PetChoice[MaxPets];
            for (int i = 0; i < MaxPets; i++) s.Pets[i] = Pets[i].Copy();
            return s;
        }

        // ---- the file
        public static string Folder { get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "DeskPets"); } }

        public static Settings Load(string folder, int usualSize, out string note)
        {
            note = null;
            string file = Path.Combine(folder, "settings.json");
            if (!File.Exists(file)) return Fresh(usualSize);
            try { return Read(File.ReadAllText(file, Encoding.UTF8), usualSize); }
            catch (Exception e)
            {
                note = "settings.json could not be read (" + e.Message + "); it was set aside and the usual settings are used";
                if (!(e is IOException) && !(e is UnauthorizedAccessException))
                    try { File.Move(file, Path.Combine(folder, "settings broken " + DateTime.Now.ToString("yyyy-MM-dd HHmmss fff", CultureInfo.InvariantCulture) + ".json")); }
                    catch (Exception x) { note += " (setting aside failed: " + x.Message + ")"; }
                return Fresh(usualSize);
            }
        }

        static Settings Read(string text, int usualSize)
        {
            Dictionary<string, object> d = Json.Object(text);
            Settings s = Fresh(usualSize);
            s.Count = Json.Int(d, "count", 1); s.SameSize = Json.Flag(d, "sameSize", false); s.Started = Json.Flag(d, "started", false);
            object v;
            object[] pets = d.TryGetValue("pets", out v) ? v as object[] : null;
            for (int i = 0; pets != null && i < pets.Length && i < MaxPets; i++)
            {
                Dictionary<string, object> p = pets[i] as Dictionary<string, object>;
                if (p == null) continue;
                s.Pets[i] = new PetChoice { Pet = Json.Text(p, "pet", s.Pets[i].Pet), Colour = Json.Text(p, "colour", ""), Size = Fit(Json.Int(p, "size", usualSize)) };
            }
            Dictionary<string, object> menu = Json.Sub(d, "menu");
            s.MenuSmall = Json.Flag(menu, "small", false);
            if (menu != null && menu.ContainsKey("x") && menu.ContainsKey("y")) s.MenuAt = new System.Drawing.Point(Json.Int(menu, "x", 0), Json.Int(menu, "y", 0));
            object[] files = d.TryGetValue("hideWhileFiles", out v) ? v as object[] : null;
            if (files != null) foreach (object f in files) if (f is string && ((string)f).Length > 0) s.HideWhileFiles.Add((string)f);
            Dictionary<string, object> all = Json.Sub(d, "tummies");
            if (all != null) foreach (string key in all.Keys)
            {
                Dictionary<string, object> t = Json.Sub(all, key);
                DateTime at, fed;
                if (t == null || !Time(Json.Text(t, "at", ""), out at)) continue;
                Tummy m = new Tummy(at) { Full = Math.Max(0, Math.Min(1, Json.Number(t, "full", 0.8))), Fed = Math.Max(0, Json.Int(t, "fed", 0)), Day = Json.Text(t, "day", "") };
                if (Time(Json.Text(t, "fedAt", ""), out fed)) m.FedAt = fed;
                s.Tummies[key] = m;
            }
            return s;
        }

        static bool Time(string s, out DateTime t) { return DateTime.TryParse(s, CultureInfo.InvariantCulture, DateTimeStyles.AdjustToUniversal | DateTimeStyles.AssumeUniversal, out t); }
        static string Time(DateTime t) { return t.ToString("yyyy-MM-dd'T'HH:mm:ss'Z'", CultureInfo.InvariantCulture); }

        public void Save(string folder)
        {
            List<object> pets = new List<object>();
            foreach (PetChoice c in Pets) pets.Add(new Dictionary<string, object> { { "pet", c.Pet }, { "colour", c.Colour }, { "size", c.Size } });
            Dictionary<string, object> tummies = new Dictionary<string, object>();
            foreach (KeyValuePair<string, Tummy> t in Tummies)
                tummies[t.Key] = new Dictionary<string, object> { { "full", Math.Round(t.Value.Full, 3) }, { "at", Time(t.Value.At) }, { "fedAt", Time(t.Value.FedAt) }, { "fed", t.Value.Fed }, { "day", t.Value.Day } };
            Dictionary<string, object> d = new Dictionary<string, object> { { "format", 1 }, { "count", Count }, { "sameSize", SameSize }, { "started", Started }, { "pets", pets }, { "hideWhileFiles", HideWhileFiles }, { "tummies", tummies } };
            Dictionary<string, object> menu = new Dictionary<string, object> { { "small", MenuSmall } };
            if (MenuAt.HasValue) { menu["x"] = MenuAt.Value.X; menu["y"] = MenuAt.Value.Y; }
            d["menu"] = menu;
            Directory.CreateDirectory(folder);
            string file = Path.Combine(folder, "settings.json"), fresh = file + ".new";
            File.WriteAllText(fresh, Json.Write(d), new UTF8Encoding(false));
            if (File.Exists(file)) File.Replace(fresh, file, null); else File.Move(fresh, file);
        }
    }

    /// <summary>log.txt, never bigger than 200 KB. A log that cannot be written is no reason to stop.</summary>
    static class Log
    {
        public const int Most = 200 * 1024;
        static readonly object gate = new object();
        public static string Folder;                              // null: nothing is written
        public static void Write(string text)
        {
            lock (gate)
                try
                {
                    if (Folder == null) return;
                    if (text.Length > 8000) text = text.Substring(0, 8000);
                    Directory.CreateDirectory(Folder);
                    string file = Path.Combine(Folder, "log.txt");
                    byte[] line = Encoding.UTF8.GetBytes(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss ", CultureInfo.InvariantCulture) + text + "\r\n");
                    if (File.Exists(file) && new FileInfo(file).Length + line.Length > Most)
                    {
                        byte[] old = File.ReadAllBytes(file); int keep = Math.Min(old.Length, Most / 2);
                        byte[] half = new byte[keep]; Array.Copy(old, old.Length - keep, half, 0, keep);
                        File.WriteAllBytes(file, half);
                    }
                    using (FileStream f = new FileStream(file, FileMode.Append, FileAccess.Write, FileShare.ReadWrite)) f.Write(line, 0, line.Length);
                }
                catch (Exception) { }
        }
    }
}
