// Desk Pets: small pixel pets that live on the desktop. Built by build.ps1.
using System;
using System.IO;
using System.Reflection;
using System.Threading;
using System.Windows.Forms;

[assembly: AssemblyTitle("Desk Pets")]
[assembly: AssemblyProduct("Desk Pets")]
[assembly: AssemblyDescription("Small pixel pets that live on your desktop")]
[assembly: AssemblyVersion("1.1.0.0")]
[assembly: AssemblyFileVersion("1.1.0.0")]
[assembly: AssemblyInformationalVersion("1.1.0")]
[assembly: System.Runtime.Versioning.TargetFramework(".NETFramework,Version=v4.8", FrameworkDisplayName = ".NET Framework 4.8")]

namespace DeskPets
{
    static class Program
    {
        public const string Version = "1.1.0";
        const string Name = @"Local\DeskPets.8f1c2a";

        [STAThread]
        static int Main(string[] args)
        {
            if (args.Length > 0 && args[0] == "--selftest") return SelfTest.Run(args);
            int refused = Refused(args.Length, Environment.GetEnvironmentVariable("DESKPETS_NO_UI"));
            if (refused != 0) return refused;

            bool first;
            using (Mutex one = new Mutex(true, Name, out first))
            using (EventWaitHandle open = new EventWaitHandle(false, EventResetMode.AutoReset, Name + ".open"))
            {
                if (!first) { open.Set(); return 0; }             // the running one opens its chooser
                try { Start(open); return 0; }
                catch (Exception e) { Log.Write(e.ToString()); return 1; }
                finally { one.ReleaseMutex(); }
            }
        }

        /// <summary>0: the program may start. 3: DESKPETS_NO_UI=1, no window and no tray icon in this run. 2: an unknown word on the command line.</summary>
        public static int Refused(int words, string noUi) { return noUi != null && noUi.Trim() == "1" ? 3 : words > 0 ? 2 : 0; }

        static void Start(EventWaitHandle open)
        {
            string folder = Settings.Folder;
            Log.Folder = folder;
            Ui.Allowed = true;
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.SetUnhandledExceptionMode(UnhandledExceptionMode.CatchException);
            App app = null;
            Application.ThreadException += delegate(object o, ThreadExceptionEventArgs e) { if (app != null) app.Fault(e.Exception); else { Log.Write(e.Exception.ToString()); Environment.Exit(1); } };
            AppDomain.CurrentDomain.UnhandledException += delegate(object o, UnhandledExceptionEventArgs e) { Log.Write("Closing: " + e.ExceptionObject); Environment.Exit(1); };
            SynchronizationContext.SetSynchronizationContext(new WindowsFormsSynchronizationContext());
            SynchronizationContext here = SynchronizationContext.Current;

            Library lib = Library.Load(Path.Combine(folder, "pets"));
            foreach (string s in lib.Skipped) Log.Write("Pet file skipped: " + s);
            string note;
            Settings set = Settings.Load(folder, Settings.UsualSize(DeskRules.MakeWorld(new DesktopScan().Read()).Main), out note);
            if (note != null) Log.Write(note);
            set.Check(lib);
            app = new App(lib, set, folder);
            ThreadPool.RegisterWaitForSingleObject(open, delegate { here.Post(delegate { app.WantChooser(); }, null); }, null, Timeout.Infinite, false);
            Application.Run(app);
        }
    }
}
