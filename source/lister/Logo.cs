using System; using System.IO; using System.Linq; using System.Collections.Generic;
// Logo.exe car.yft folder name : writes every picture whose name starts with `name` (colour and relief) as raw BGRA
namespace LckCarMaker { static class LogoIt { static int Main(string[] a) { Scene s = OwnModel.Open(a[0], l => l[0]).Read(false, x => { });
 foreach (var p in s.Near.SelectMany(q => new[] { q.M.Dif, q.M.Bump }).Where(q => q != null && q.Name.StartsWith(a[2])).GroupBy(q => q.Name).Select(q => q.First())) { byte[] x = Pics.Open(p, 0); Console.WriteLine(p.Name + " " + p.W + "x" + p.H + " format " + p.Format + " " + (x == null ? "not read" : "ok")); if (x != null) File.WriteAllBytes(Path.Combine(a[1], p.Name + "." + p.W + "x" + p.H + ".bgra"), x); }
 return 0; } } }
