using System; using System.IO; using System.Linq; using System.Text; using System.Collections.Generic;
namespace LckCarMaker {
 static class App { public static byte[] Resource(string n) { return File.ReadAllBytes(Path.Combine(AppDomain.CurrentDomain.BaseDirectory, n)); } }
 static class Conv {
  static int Main(string[] a) {
   System.Threading.Thread.CurrentThread.CurrentCulture = System.Globalization.CultureInfo.InvariantCulture;
   try {
    string car = a[0], tool = a[1], game = a[2], outd = a[3], donor = a[4], cls = a[5]; Action<string> log = s => Console.WriteLine(s);
    var g = tool == "--raw" ? null : new S21Game(tool, game, Path.Combine(outd, "cache")); var m = OwnModel.Open(car, l => l[0]); Scene sc = m.Read(false, log);
    foreach (var n in sc.Notes) log("note: " + n);
    Tidy.Go(sc, log);
    // width and height over the axles for this car
    Func<int, float> num = i => a.Length > i ? float.Parse(a[i]) : 0; Builder.Width = num(6); Builder.LiftFront = num(7); Builder.LiftRear = num(8);
    foreach (var d in DonorCar.Load(File.ReadAllText(Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "donors.txt"))).OrderBy(x => x.Differs(sc)).Take(6)) log("fits: " + d.Name + " " + d.Differs(sc).ToString("0.000"));
    var raw = new Dictionary<string, byte[]>(); foreach (string u in Maker.Suffixes) { raw[u] = g == null ? File.ReadAllBytes(Path.Combine(game, donor + u + ".raw")) : g.Get("levels.rpf", H.Name64("levels/americas/vehicles/" + cls), H.Name64(donor + u), donor + u); log("game file " + donor + u + " " + raw[u].Length + " starts " + BitConverter.ToString(raw[u], 0, 16)); }
    Builder.Plan.Dump = Path.Combine(outd, "near.bin");
    var r = Builder.Make(sc, raw, log);
    foreach (string u in Maker.Suffixes) { byte[] b = r[u].Renamed(donor, donor, u); File.WriteAllBytes(Path.Combine(outd, donor + u + ".raw"), b); log("made " + donor + u + " virt " + r[u].Virt + " total " + b.Length); }
    return 0; } catch (Exception e) { Console.WriteLine("FAILED: " + e); return 1; } } } }
