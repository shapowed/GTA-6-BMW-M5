// The black inner skin of the body: it lies a millimetre or two behind the paint and comes through it. Where paint covers it, it goes well behind.
using System; using System.Linq; using System.Collections.Generic; using System.Threading.Tasks;
namespace LckCarMaker {
 static class Skin {
  const float Cell = 0.03f;
  static long Key(int x, int y, int z) { return ((long)(x + 4096) << 40) | ((long)(y + 4096) << 20) | (uint)(z + 4096); }
  static int F(float v) { return (int)Math.Floor(v / Cell); }
  /// Nearest point of a triangle.
  static float[] Close(float[] p, float[] a, float[] b, float[] c) {
   Func<float[], float[], float[]> sub = (x, y) => new[] { x[0] - y[0], x[1] - y[1], x[2] - y[2] }; float[] ab = sub(b, a), ac = sub(c, a), ap = sub(p, a); float d1 = V3.Dot(ab, ap), d2 = V3.Dot(ac, ap); if (d1 <= 0 && d2 <= 0) return a;
   float[] bp = sub(p, b); float d3 = V3.Dot(ab, bp), d4 = V3.Dot(ac, bp); if (d3 >= 0 && d4 <= d3) return b; float vc = d1 * d4 - d3 * d2; Func<float[], float[], float, float[]> on = (o, d, t) => new[] { o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t };
   if (vc <= 0 && d1 >= 0 && d3 <= 0) return on(a, ab, d1 / (d1 - d3)); float[] cp = sub(p, c); float d5 = V3.Dot(ab, cp), d6 = V3.Dot(ac, cp); if (d6 >= 0 && d5 <= d6) return c; float vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return on(a, ac, d2 / (d2 - d6));
   float va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return on(b, sub(c, b), (d4 - d3) / (d4 - d3 + d5 - d6)); float den = 1 / (va + vb + vc); return new[] { a[0] + ab[0] * vb * den + ac[0] * vc * den, a[1] + ab[1] * vb * den + ac[1] * vc * den, a[2] + ab[2] * vb * den + ac[2] * vc * den }; }
  public static List<Piece> Cut(List<Piece> ps, Func<Piece, bool> skin, Func<Piece, bool> cover, float deep, Action<string> log) {
   var tri = new List<float[][]>(); var grid = new Dictionary<long, List<int>>(Slim.mix);
   foreach (Piece p in ps.Where(cover)) for (int t = 0; t < p.T.Length; t += 3) { var v = new float[4][]; for (int k = 0; k < 3; k++) { int i = 3 * p.T[t + k]; v[k] = new[] { p.P[i], p.P[i + 1], p.P[i + 2] }; } float[] f = V3.Face(p, t); float l = V3.Len(f); if (l < 1e-10f) continue; v[3] = new[] { f[0] / l, f[1] / l, f[2] / l }; int n = tri.Count; tri.Add(v);
     int[] lo = new int[3], hi = new int[3]; for (int k = 0; k < 3; k++) { lo[k] = F(Math.Min(v[0][k], Math.Min(v[1][k], v[2][k])) - deep); hi[k] = F(Math.Max(v[0][k], Math.Max(v[1][k], v[2][k])) + deep); } for (int x = lo[0]; x <= hi[0]; x++) for (int y = lo[1]; y <= hi[1]; y++) for (int z = lo[2]; z <= hi[2]; z++) { long key = Key(x, y, z); List<int> li; if (!grid.TryGetValue(key, out li)) grid[key] = li = new List<int>(); li.Add(n); } }
   Func<float[], bool> touch = a => { List<int> li; if (!grid.TryGetValue(Key(F(a[0]), F(a[1]), F(a[2])), out li)) return false; foreach (int t in li) { float[] c = Close(a, tri[t][0], tri[t][1], tri[t][2]); float x = a[0] - c[0], y = a[1] - c[1], z = a[2] - c[2]; if (x * x + y * y + z * z < deep * deep) return true; } return false; };
   int gone = 0, split = 0; var o = new List<Piece>(); foreach (Piece p in ps) { if (!skin(p)) { o.Add(p); continue; }
     var P = new List<float>(p.P); var N = new List<float>(p.N); var U = p.UV == null ? null : new List<float>(p.UV); var T = new List<int>(); var work = new Stack<int[]>(); for (int t = 0; t < p.T.Length; t += 3) work.Push(new[] { p.T[t], p.T[t + 1], p.T[t + 2] });
     while (work.Count > 0) { int[] q = work.Pop(); float most = 0; for (int k = 0; k < 3; k++) { int a = 3 * q[k], b = 3 * q[(k + 1) % 3]; float x = P[a] - P[b], y = P[a + 1] - P[b + 1], z = P[a + 2] - P[b + 2]; most = Math.Max(most, (float)Math.Sqrt(x * x + y * y + z * z)); }
       int n = Math.Max(1, (int)Math.Ceiling(most / 0.006f)); n = Math.Min(n, 120); bool hit = false; for (int i = 0; i <= n && !hit; i++) for (int j = 0; i + j <= n && !hit; j++) { float u = (float)i / n, v = (float)j / n, w = 1 - u - v; var a = new float[3]; for (int k = 0; k < 3; k++) a[k] = w * P[3 * q[0] + k] + u * P[3 * q[1] + k] + v * P[3 * q[2] + k]; hit = touch(a); }
       if (!hit) { T.AddRange(q); continue; } if (most < 0.04f) { gone++; continue; } split++;
       // in two across the longest edge
       int e = 0; float top = -1; for (int k = 0; k < 3; k++) { int a = 3 * q[k], b = 3 * q[(k + 1) % 3]; float x = P[a] - P[b], y = P[a + 1] - P[b + 1], z = P[a + 2] - P[b + 2], l = x * x + y * y + z * z; if (l > top) { top = l; e = k; } } int A = q[e], B1 = q[(e + 1) % 3], C = q[(e + 2) % 3], M = P.Count / 3; for (int k = 0; k < 3; k++) { P.Add((P[3 * A + k] + P[3 * B1 + k]) / 2); N.Add((N[3 * A + k] + N[3 * B1 + k]) / 2); } if (U != null) for (int k = 0; k < 2; k++) U.Add((U[2 * A + k] + U[2 * B1 + k]) / 2); work.Push(new[] { A, M, C }); work.Push(new[] { M, B1, C }); }
     p.P = P.ToArray(); p.N = N.ToArray(); if (U != null) p.UV = U.ToArray(); p.T = T.ToArray(); Piece r = T.Count == 0 ? null : V3.Pick(p, T); if (r != null) o.Add(r); }
   log("inner skin: " + gone + " bits that touch the paint cut out (" + split + " splits)"); return o; } } }
