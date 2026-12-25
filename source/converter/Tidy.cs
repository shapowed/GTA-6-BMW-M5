using System; using System.IO; using System.Linq; using System.Collections.Generic;
namespace LckCarMaker {
 /// What this one car (BMW M5 F90, bao481) needs before it is built: one pane per window, wipers and seals as plastic, the game's own trim materials.
 static class Tidy {
  static readonly Dictionary<string, int> Codes = new Dictionary<string, int> { { "g87_trim_dark", 9 }, { "m2b_bw20", 9 }, { "m2b_bw033", 9 }, { "m2b_bw00", 9 }, { "g87_col_14", 9 }, { "ext_chrome_ao", 0x0a }, { "int_dash_plastic", 0x2d }, { "int_ao", 0x2c }, { "skin", 0x2e }, { "leather", 0x2e }, { "leather_2", 0x2e }, { "leather_3", 0x2e }, { "fabric", 0x2c }, { "alcantara_diffuse", 0x2e }, { "carpet2_spec", 0x2c }, { "m2b_engine_diff", 9 }, { "m2b_bwfgd", 9 }, { "carbon_fiber2", 9 }, { "grill_1", 9 }, { "grill_1_at", 9 }, { "detail_radiator", 9 }, { "bmw exhaust", 0x12 } };
  static double Area(Piece p) { double a = 0; for (int i = 0; i < p.T.Length; i += 3) { var u = new float[3]; var v = new float[3]; for (int k = 0; k < 3; k++) { u[k] = p.P[3*p.T[i+1]+k]-p.P[3*p.T[i]+k]; v[k] = p.P[3*p.T[i+2]+k]-p.P[3*p.T[i]+k]; } a += V3.Len(V3.Cross(u, v)) / 2; } return a; }
  static List<Piece> Split(Piece p) { var par = Enumerable.Range(0, p.Points).ToArray(); Func<int, int> r = i => { while (par[i] != i) { par[i] = par[par[i]]; i = par[i]; } return i; }; var at = new Dictionary<string, int>(); for (int i = 0; i < p.Points; i++) { string k = Math.Round(p.P[3*i], 4) + "," + Math.Round(p.P[3*i+1], 4) + "," + Math.Round(p.P[3*i+2], 4); int o; if (at.TryGetValue(k, out o)) par[r(i)] = r(o); else at[k] = i; } for (int i = 0; i < p.T.Length; i += 3) { par[r(p.T[i])] = r(p.T[i+1]); par[r(p.T[i+1])] = r(p.T[i+2]); } return Enumerable.Range(0, p.T.Length / 3).GroupBy(t => r(p.T[3*t])).Select(g => V3.Pick(p, g.SelectMany(t => new[] { p.T[3*t], p.T[3*t+1], p.T[3*t+2] }).ToList())).Where(q => q != null).ToList(); }
  /// Points of `ps` that lie within `reach` of the panes go exactly `deep` behind them (what is further off stays).
  static void Under(List<Piece> ps, List<Piece> tops, float deep, float reach, bool edge, Action<string, int> note, string what) {
   int n = 0; foreach (Piece p in ps) { p.P = (float[])p.P.Clone(); for (int i = 0; i < p.Points; i++) { double best = reach * reach; float[] to = null; var a = new[] { p.P[3*i], p.P[3*i+1], p.P[3*i+2] };
     foreach (Piece q in tops) { for (int t = 0; t < q.T.Length; t += 3) { int x = 3*q.T[t], y = 3*q.T[t+1], z = 3*q.T[t+2]; if (Math.Min(q.P[x], Math.Min(q.P[y], q.P[z])) - reach > a[0] || Math.Max(q.P[x], Math.Max(q.P[y], q.P[z])) + reach < a[0] || Math.Min(q.P[x+1], Math.Min(q.P[y+1], q.P[z+1])) - reach > a[1] || Math.Max(q.P[x+1], Math.Max(q.P[y+1], q.P[z+1])) + reach < a[1]) continue;
       float[] f = V3.Face(q, t); float l = V3.Len(f); if (l < 1e-12f) continue; for (int k = 0; k < 3; k++) f[k] /= l; float h = (a[0]-q.P[x])*f[0] + (a[1]-q.P[x+1])*f[1] + (a[2]-q.P[x+2])*f[2]; if (h * h > best) continue; var c = new[] { a[0]-h*f[0], a[1]-h*f[1], a[2]-h*f[2] };
       bool inside = true; foreach (var e in new[] { new[] { x, y }, new[] { y, z }, new[] { z, x } }) { float[] ed = { q.P[e[1]]-q.P[e[0]], q.P[e[1]+1]-q.P[e[0]+1], q.P[e[1]+2]-q.P[e[0]+2] }, w = { c[0]-q.P[e[0]], c[1]-q.P[e[0]+1], c[2]-q.P[e[0]+2] }; if (V3.Dot(V3.Cross(ed, w), f) < -1e-4f * V3.Len(ed)) inside = false; } if (!inside) continue;
       best = h * h; to = new[] { c[0]-deep*f[0], c[1]-deep*f[1], c[2]-deep*f[2] }; } }
     if (to == null) continue; for (int k = 0; k < 3; k++) p.P[3*i+k] = to[k]; n++; } } note(what, n); }
  // The number plate frame, in its own plane: u across, v up, w out. The game's plate (0.291 x 0.146) is larger than the opening the maker left.
  const double Tilt = 14.33 * Math.PI / 180;
  static float[] On(float[] c, float u, float v, float w) { float co = (float)Math.Cos(Tilt), si = (float)Math.Sin(Tilt); return new[] { c[0] + u, c[1] + si * v - co * w, c[2] + co * v + si * w }; }
  static float Map(float[] a, float[] b, float x) { if (x <= a[0]) return x + b[0] - a[0]; for (int i = 1; i < a.Length; i++) if (x <= a[i]) return b[i-1] + (b[i] - b[i-1]) * (x - a[i-1]) / (a[i] - a[i-1]); return x + b[b.Length-1] - a[a.Length-1]; }
  static int Frame(Piece p, float[] c) {
   float co = (float)Math.Cos(Tilt), si = (float)Math.Sin(Tilt); int n = 0; var by = Split(p); var letters = new HashSet<string>(); Func<float, float, float, string> key = (a, d, e) => Math.Round(a, 4) + "," + Math.Round(d, 4) + "," + Math.Round(e, 4);
   Func<float, float, float, float[]> uv = (a, d, e) => new[] { a - c[0], co * (e - c[2]) + si * (d - c[1]), -co * (d - c[1]) + si * (e - c[2]) };
   foreach (Piece q in by) { bool all = true; for (int i = 0; i < q.Points; i++) { var f = uv(q.P[3*i], q.P[3*i+1], q.P[3*i+2]); if (Math.Abs(f[0]) > 0.078f || f[1] < -0.0685f || f[1] > -0.0485f) all = false; } if (all) for (int i = 0; i < q.Points; i++) letters.Add(key(q.P[3*i], q.P[3*i+1], q.P[3*i+2])); }
   float[] v0 = { -0.0725f, -0.0700f, -0.0425f, -0.0355f, 0f, 0.0500f, 0.0540f, 0.0705f, 0.0800f, 0.0825f }, v1 = { -0.0887f, -0.0862f, -0.0637f, -0.0592f, 0f, 0.0680f, 0.0745f, 0.0755f, 0.0803f, 0.0825f }, u0 = { 0f, 0.1300f, 0.1410f, 0.1437f, 0.1480f, 0.1545f }, u1 = { 0f, 0.1300f, 0.1433f, 0.1450f, 0.1480f, 0.1545f };
   p.P = (float[])p.P.Clone(); for (int i = 0; i < p.Points; i++) { var f = uv(p.P[3*i], p.P[3*i+1], p.P[3*i+2]); if (f[2] < -0.004f && Math.Abs(f[1]) < 0.046f && Math.Abs(f[0]) < 0.135f) continue; float u = f[0], v = f[1];
    if (letters.Contains(key(p.P[3*i], p.P[3*i+1], p.P[3*i+2]))) { u *= 0.8f; v = -0.0762f + 0.8f * (v + 0.0580f); }
    else { float m = (float)Math.Max(0, Math.Min(1, (0.1475f - Math.Abs(u)) / 0.0035f)); float low = v - 0.0162f * Math.Max(0, Math.Min(1, (-0.036f - v) / 0.022f)); v = m * Map(v0, v1, v) + (1 - m) * low; /* the bar below is as deep as the game's own plate holder */ u = Math.Sign(u) * Map(u0, u1, Math.Abs(u)); }
    var r = On(c, u, v, f[2]); for (int k = 0; k < 3; k++) p.P[3*i+k] = r[k]; n++; }
   return n; }
  static Mat Copy(Mat m, Role role) { return new Mat { Inside = m.Inside, Name = m.Name, Shader = m.Shader, Role = role, Dif = m.Dif, Bump = m.Bump, Missing = m.Missing, Color = m.Color, Metal = m.Metal, Rough = m.Rough }; }
  // Trim codes of the game: 09 black outside, 0a bright, 2c/2d/2e cloth, plastic, leather inside.
  static readonly Dictionary<string, Mat> made = new Dictionary<string, Mat>();
  static Mat As(Mat m, Role role, int code, bool inside, float[] color = null, bool cover = false) { string k = System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(m) + "|" + role + "|" + code + "|" + inside + "|" + (color != null) + "|" + cover; Mat r; if (made.TryGetValue(k, out r)) return r; r = Copy(m, role); r.Code = code; r.Inside = inside; r.Cover = cover; if (color != null) { r.Color = color; r.Dif = null; r.Missing = null; } return made[k] = r; }
  /// The letters round the BMW roundels are white (the user's wish). On the bonnet and the boot lid they are 3D shapes of black trim: they get the roundel's own white. The steering wheel's roundel has none: a picture with letters (rims/logo_white.py).
  static void White(Scene s, Action<string, int> note) {
   foreach (string part in new[] { "boot", "bonnet" }) { Piece logo = s.Near.First(p => p.Part == part && p.M.Dif != null && p.M.Dif.Name.ToLowerInvariant() == "bmw logo"); float[] b = Scene.Box(new[] { logo }); float cx = (b[0]+b[3])/2, cy = (b[1]+b[4])/2, cz = (b[2]+b[5])/2; int found = 0;
    foreach (Piece p in s.Near.Where(p => p.Part == part && p.M.Dif == null && p.M.Missing != null && p.M.Missing.ToLowerInvariant() == "black" && p.M.Shader == "vehicle_mesh").ToList()) { var bits = Split(p); var hit = new List<Piece>();
     foreach (Piece q in bits) { float[] c = Scene.Box(new[] { q }); float dx = (c[0]+c[3])/2-cx, dy = (c[1]+c[4])/2-cy, dz = (c[2]+c[5])/2-cz, r = (float)Math.Sqrt(dx*dx+dy*dy+dz*dz), wide = c[3]-c[0]; if (r > 0.022f && r < 0.036f && dz > 0 && wide < 0.02f) hit.Add(q); }
     if (hit.Count == 0) continue; found += hit.Count; s.Near.Remove(p); foreach (Piece q in bits) { if (hit.Contains(q)) { q.M = logo.M; q.UV = new float[2 * q.Points]; for (int i = 0; i < q.Points; i++) { q.UV[2*i] = 0.62f; q.UV[2*i+1] = 0.38f; } } s.Near.Add(q); } }
    if (found != 3) throw new Oops("white letters: found " + found + " shapes on the " + part + ", not 3"); note("white BMW letters on the " + part, found); }
   string f = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "..", "rims", "logo_wheel.png"); Pic w = Pics.FromFile("bmw logo", File.ReadAllBytes(f)); foreach (Mat m in s.Near.Select(p => p.M).Distinct().Where(m => m.Dif != null && m.Dif.Name.ToLowerInvariant() == "bmw logo")) m.Dif = w; }
  public static void Go(Scene s, Action<string> log) {
   var edges = new List<Piece>(); var o = new List<Piece>(); var count = new SortedDictionary<string, int>(); Action<string, int> note = (k, n) => { int v; count.TryGetValue(k, out v); count[k] = v + n; };
   White(s, note);
   foreach (Piece p0 in s.Near) {
    Piece p = p0; string n = p.M.Dif != null ? p.M.Dif.Name.ToLowerInvariant() : "?" + (p.M.Missing ?? "").ToLowerInvariant(), sh = p.M.Shader, part = p.Part; int tris = p.T.Length / 3; float[] b = Scene.Box(new[] { p }); float x = (b[0] + b[3]) / 2, y = (b[1] + b[4]) / 2, z = (b[2] + b[5]) / 2;
    log("  part " + part + " | " + n + " | " + sh + " | " + p.M.Role + " | tris " + tris + " | " + string.Join(" ", b.Select(v => v.ToString("0.00")).ToArray()));
    if (n == "wannimane" || n == "tounima") { note("logo projected on the ground left out (lies 15 cm under the road)", tris); continue; }
    if (part.StartsWith("extra_")) { if (p.M.Role != Role.Solid) p.M = As(p.M, Role.Solid, 0, true); p.Part = "chassis"; o.Add(p); note("phone and money", tris); continue; }
    if (part == "dials") { note("live dials left out (GTA V draws them itself)", tris); continue; }
    if (part == "bumper_f" && n == "bw00a" && sh == "vehicle_mesh") { s.Pivot["plate_f"] = new[] { 0f, b[4] + 0.004f, z }; note("empty front number plate left out", tris); continue; }
    if (part == "boot" && n == "bw033b2" && z < 0.15f) { var fr = Scene.Box(s.Near.Where(q => q.Part == "boot" && q.M.Dif != null && q.M.Dif.Name.ToLowerInvariant() == "bw00a" && q.M.Shader == "vehicle_mesh")); note("lettering on the plate frame made smaller", Frame(p, new[] { (fr[0] + fr[3]) / 2, (fr[1] + fr[4]) / 2 - 0.0016f, (fr[2] + fr[5]) / 2 - 0.0051f })); }
    if (part == "boot" && n == "bw00a" && sh == "vehicle_mesh") { float[] c0 = { x, y - 0.0016f, z - 0.0051f }; note("plate frame opened up for the game's plate", Frame(p, c0)); s.Pivot["plate_r"] = On(c0, 0, 0.0052f, 0.0005f); }
    if (sh == "vehicle_vehglass_inner") { note("inner panes left out (made anew)", tris); continue; }
    bool lampPart = System.Text.RegularExpressions.Regex.IsMatch(part, "^(headlight|taillight|indicator|brakelight|reversinglight|extralight)");
    if (p.M.Role == Role.Glass) {
     if (part.StartsWith("window_l") && part.EndsWith("r") || part.StartsWith("window_r") && part.EndsWith("r")) { foreach (Piece q in Split(p)) { float[] c = Scene.Box(new[] { q }); if ((c[1] + c[4]) / 2 < -1.0f) q.Part = "window_quarter_" + part.Substring(7); log("  pane " + q.Part + " " + string.Join(" ", c.Select(v => v.ToString("0.00")).ToArray()) + " area " + Area(q).ToString("0.000")); o.Add(q); } note("panes", tris); continue; }
     if (part.StartsWith("window_") || part.StartsWith("windscreen")) { log("  pane " + part + " area " + Area(p).ToString("0.000")); o.Add(p); note("panes", tris); continue; }
     if (n == "?black") { p.M = As(p.M, Role.Solid, 9, false); edges.Add(p); o.Add(p); note("window frames as black trim", tris); continue; }
     if (n == "bw_window2" && (part.StartsWith("headlight") || tris > 300)) { p.M = As(p.M, Role.Glass, 0, false, null, true); if (part.StartsWith("headlight")) p.Part = "bodyshell"; o.Add(p); note("clear lamp covers", tris); continue; }
     if (n == "car_bmw_f90_2017_light_seta_d") { p.M = As(p.M, Role.Solid, 0, false); o.Add(p); note("reflectors", tris); continue; }
     note("coloured glass over the lamps left out", tris); continue; }
    if (p.M.Role == Role.Lamp) {
     if (n == "lights04") { foreach (Piece q in Split(p)) { q.Lamp = "drlight"; o.Add(q); } note("hexagon running lights", tris); continue; }
     if (n == "vehiclelights128" && part == "boot") { p.M = As(p.M, Role.Solid, 0, false); o.Add(p); continue; }
     if (part == "boot" && p.Lamp == "headlight") { p.Lamp = "platelight"; o.Add(p); note("number plate lights", tris); continue; }
     if (n == "vehiclelights128" || n == "ygd") { foreach (Piece q in Split(p)) { float[] c = Scene.Box(new[] { q }); q.Lamp = Math.Abs(c[0] + c[3]) / 2 < 0.655f ? "headlight_hi" : "headlight"; o.Add(q); } note("projectors", tris); continue; }
     // these sit on the lid; the game's own reversing and indicator lamps sit on the body and would hang in the air behind an open boot
     if (part == "boot" && p.Lamp == "indicator" || part.StartsWith("reversinglight")) { p.M = As(p.M, Role.Solid, 0, false); p.Lamp = null; p.Part = "boot"; o.Add(p); note("lamp faces on the lid that only look like lamps", tris); continue; }
     if (p.Lamp != null) { o.Add(p); note(p.Lamp, tris); continue; }
     if (n == "anjian") { p.M = As(p.M, Role.Cutout, 0, true); o.Add(p); note("button signs", tris); continue; }
     if (n == "dadadajiba") { note("light haze inside left out", tris); continue; }
     if (n == "danaizi") { p.M = As(p.M, Role.Solid, 0x2c, true); o.Add(p); note("light strips inside as plain trim", tris); continue; }
     if (n == "dash" || n == "display") { p.M = As(p.M, Role.Solid, 0, true); o.Add(p); note("screens", tris); continue; }
     p.M = As(p.M, Role.Solid, 0, y > -1.5f && y < 1f); o.Add(p); note("lamp insides", tris); continue; }
    if (p.M.Role == Role.Paint) { o.Add(p); continue; }
    // what is inside and outside shares materials here: told apart triangle by triangle
    bool cabin = part == "chassis" || part == "steeringwheel"; Func<float, float, float, bool> inside = (a, d, e) => d > -1.75f && d < 1.02f && Math.Abs(a) < (e > 0.33f ? 0.78f - 0.42f * (e - 0.33f) : 0.755f) - 0.03f && e > -0.31f && e < 0.76f;
    if (p.M.Role == Role.Cutout) { p.M = As(p.M, Role.Cutout, 0, cabin || inside(x, y, z)); o.Add(p); continue; }
    int outC = -1, inC = -1; switch (n) {
     case "?black": outC = sh == "vehicle_detail2" ? 0x2c : 9; inC = sh == "vehicle_detail2" ? 0x2c : 0x2d; break; case "bw00a": case "bw033b2": outC = 9; inC = 0x2d; break; case "leather1": case "leather_paintable": case "leather_perf": outC = inC = 0x2e; break;
     case "carpet": case "cinture": outC = inC = 0x2c; break; case "carbon": outC = inC = 9; break; case "satin": outC = inC = 0x0a; break; case "bottom": case "car_bmw_f90_2017_engine_d2": outC = inC = 9; break; default: outC = inC = 0; break; }
    if (n.StartsWith("?") && n != "?black") outC = inC = 9;
    if (cabin) { p.M = As(p.M, Role.Solid, inC, true); o.Add(p); continue; }
    var ti = new List<int>(); var tx = new List<int>(); for (int t = 0; t < p.T.Length; t += 3) { float a = 0, d = 0, e = 0; for (int k = 0; k < 3; k++) { a += p.P[3 * p.T[t + k]] / 3; d += p.P[3 * p.T[t + k] + 1] / 3; e += p.P[3 * p.T[t + k] + 2] / 3; } var to = inside(a, d, e) ? ti : tx; to.Add(p.T[t]); to.Add(p.T[t + 1]); to.Add(p.T[t + 2]); }
    if (ti.Count > 0) { Piece q = V3.Pick(p, ti); if (q != null) { q.M = As(p.M, Role.Solid, inC, true); o.Add(q); } } if (tx.Count > 0) { Piece q = V3.Pick(p, tx); if (q != null) { q.M = As(p.M, Role.Solid, outC, false); o.Add(q); } } }
   foreach (Piece p in o.Where(q => q.Part == "bonnet" && q.M.Role == Role.Solid)) { int n = 0; p.P = (float[])p.P.Clone(); for (int i = 0; i < p.Points; i++) if (p.N[3*i+2] < -0.2f) { p.P[3*i+2] -= 0.008f; n++; } if (n > 0) note("bonnet underside points lowered", n); }
   Under(edges, o.Where(q => q.M.Role == Role.Glass && !q.M.Cover).ToList(), 0.0022f, 0.006f, true, note, "window edge points put under the glass");
   s.Near = o; foreach (var k in count) log("tidy: " + k.Key + " " + k.Value); } } }
