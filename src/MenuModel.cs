// The menu of a pet and of the tray icon, as plain data: the program shows it, the self-test reads it.
using System;
using System.Collections.Generic;

namespace DeskPets
{
    enum Do { Nothing, Chooser, Bigger, Smaller, Size, Count, Feed, FeedAll, Come, Fly, Play, Sleep, Wake, PetHide, PetShow, HideHour, Hide, Show, Menu, AutoStart, About, Quit }

    sealed class MenuLine
    {
        public string Text;            // "-" = a line between two parts
        public Do Do; public int Value;
        public bool Enabled = true, Ticked;
        public List<MenuLine> More;
    }

    /// <summary>What the menu has to know.</summary>
    struct MenuState
    {
        public string Title;           // the pet it is for, or "All pets"
        public bool One;               // for one pet
        public int Pets, Size;         // Size 0: the pets have different sizes
        public bool Running, AllAsleep, AutoStart, Hidden, ByUser;
        public string Why;
    }

    static class MenuModel
    {
        static MenuLine L(string t, Do d, bool on) { return new MenuLine { Text = t, Do = d, Enabled = on }; }

        public static List<MenuLine> Make(MenuState s)
        {
            List<MenuLine> m = new List<MenuLine>();
            bool on = s.Running && !s.Hidden;
            m.Add(L(s.Hidden ? s.Why : s.Title, Do.Nothing, false));
            m.Add(L("-", Do.Nothing, true));
            m.Add(L("Change pets...", Do.Chooser, true));
            MenuLine size = L("Size", Do.Nothing, s.Running), many = L("How many", Do.Nothing, s.Running);
            size.More = new List<MenuLine> { L("Bigger", Do.Bigger, s.Size != Settings.MaxSize), L("Smaller", Do.Smaller, s.Size != Settings.MinSize), L("-", Do.Nothing, true) };
            for (int i = Settings.MinSize; i <= Settings.MaxSize; i++) size.More.Add(new MenuLine { Text = i + (i == 1 ? "  (smallest)" : i == Settings.MaxSize ? "  (biggest)" : ""), Do = Do.Size, Value = i, Ticked = i == s.Size });
            many.More = new List<MenuLine>();
            for (int i = Settings.MinPets; i <= Settings.MaxPets; i++) many.More.Add(new MenuLine { Text = i + (i == 1 ? " pet" : " pets"), Do = Do.Count, Value = i, Ticked = i == s.Pets });
            m.Add(size); m.Add(many);
            m.Add(L("-", Do.Nothing, true));
            if (s.One || s.Pets == 1) m.Add(L("Feed", Do.Feed, on));
            if (s.Pets > 1) m.Add(L("Feed all", Do.FeedAll, on));
            m.Add(L("Come here", Do.Come, on));
            m.Add(L("Play", Do.Play, on));
            m.Add(L("Fly now", Do.Fly, on));
            m.Add(s.AllAsleep ? L("Wake up", Do.Wake, on) : L("Sleep", Do.Sleep, on));
            m.Add(L("-", Do.Nothing, true));
            m.Add(L("Show the menu", Do.Menu, s.Running));
            m.Add(L("Hide for one hour", Do.HideHour, s.Running && !s.ByUser));
            m.Add(s.ByUser ? L("Show", Do.Show, true) : L("Hide", Do.Hide, s.Running));
            m.Add(new MenuLine { Text = "Start with Windows", Do = Do.AutoStart, Ticked = s.AutoStart });
            m.Add(L("-", Do.Nothing, true));
            m.Add(L("About", Do.About, true));
            m.Add(L("Quit", Do.Quit, true));
            return m;
        }
    }
}
