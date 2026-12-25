import re
p='converter/Tidy.cs';s=open(p,encoding='utf-8-sig').read()
i=s.index('  public static void Go(');head=s[:i];head=head.replace('BMW M2 G87, tkg87','BMW M5 F90, bao481')
go=r'''  // Trim codes of the game: 09 black outside, 0a bright, 2c/2d/2e cloth, plastic, leather inside.
  static readonly Dictionary<string, Mat> made = new Dictionary<string, Mat>();
  static Mat As(Mat m, Role role, int code, bool inside, float[] color = null, bool cover = false) { string k = System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(m) + "|" + role + "|" + code + "|" + inside + "|" + (color != null) + "|" + cover; Mat r; if (made.TryGetValue(k, out r)) return r; r = Copy(m, role); r.Code = code; r.Inside = inside; r.Cover = cover; if (color != null) { r.Color = color; r.Dif = null; r.Missing = null; } return made[k] = r; }
  public static void Go(Scene s, Action<string> log) {
   var edges = new List<Piece>(); var o = new List<Piece>(); var count = new SortedDictionary<string, int>(); Action<string, int> note = (k, n) => { int v; count.TryGetValue(k, out v); count[k] = v + n; };
   foreach (Piece p0 in s.Near) {
    Piece p = p0; string n = p.M.Dif != null ? p.M.Dif.Name.ToLowerInvariant() : "?" + (p.M.Missing ?? "").ToLowerInvariant(), sh = p.M.Shader, part = p.Part; int tris = p.T.Length / 3; float[] b = Scene.Box(new[] { p }); float x = (b[0] + b[3]) / 2, y = (b[1] + b[4]) / 2, z = (b[2] + b[5]) / 2;
    if (part.StartsWith("extra_") || part == "dials") { note("phone, money, live dials left out", tris); continue; }
    if (n == "wannimane" || n == "tounima") { note("logo on the ground left out", tris); continue; }
    if (part == "bumper_f" && n == "bw00a" && sh == "vehicle_mesh") { note("empty front number plate left out", tris); continue; }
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
'''
open(p,'w',encoding='utf8').write(head+go)
p='converter/Build.cs';s=open(p,encoding='utf-8-sig').read()
def rep(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:80]);s=s.replace(a,b)
rep('p.M.Role == Role.Solid && p.Part == "chassis" && pic(p) == "m2b_bw20", p => p.M.Role == Role.Paint || pic(p) == "carbon_grey"','p.M.Role == Role.Solid && !p.M.Inside && p.M.Code == 9 && pic(p) == "bw00a", p => p.M.Role == Role.Paint || pic(p) == "carbon"')
rep('''if (lamp != null && (p.M.Role == Role.Lamp || lampGlass)) {''','''if (p.M.Role == Role.Lamp && lamp == "platelight") return x < 0 ? "platelight_glass" : "platelight_glass1"; if (p.M.Role == Role.Lamp && lamp == "taillight" && p.Part == "boot") return x < 0 ? "taillight_m1_glass" : "taillight_m2_glass"; if (p.M.Role == Role.Lamp && lamp == "indicator" && p.Part.StartsWith("door_")) return x < 0 ? "indicator_lm_glass" : "indicator_rm_glass";
                if (lamp != null && (p.M.Role == Role.Lamp || lampGlass)) {''')
rep('case "drlight": t.AddRange','case "headlight_hi": t.AddRange(new[] { "headlight_hi_" + s1, "headlight_" + s1 }); break; case "drlight": t.AddRange')
rep('(m.Shader=="emissive" && dif.Name=="carplay_screen")','dif.Name=="dash" || dif.Name=="display"')
i=s.index('surfaces = new HashSet<string> {');j=s.index('};',i)
s=s[:i]+'surfaces = new HashSet<string> { "leather1","carpet","cinture","carbon","car_bmw_f90_2017_engine_d2","bottom"\n  '+s[j:]
s=s.replace('case "leather":case "leather_2"','case "leather1":case "leather":case "leather_2"').replace('case "carpet2_spec":rough','case "carpet":case "cinture":case "carpet2_spec":rough').replace('case "carbon_grey":','case "carbon":case "carbon_grey":').replace('case "m2b_engine_diff":rough','case "car_bmw_f90_2017_engine_d2":case "bottom":case "m2b_engine_diff":rough').replace('case "carplay_screen":','case "dash":case "display":case "carplay_screen":').replace('case "bmw logo":rough','case "bmw logo":case "car_bmw_f90_2017_badge_d":case "compettition":rough')
open(p,'w',encoding='utf8').write(s)
p='converter/Room.cs';s=open(p,encoding='utf-8-sig').read()
rep('if (p.Part != "chassis" || p.M.Role == Role.Glass)','if (p.M.Role == Role.Glass || p.M.Role == Role.Paint || p.M.Role == Role.Lamp || !(p.Part == "chassis" || p.Part == "bodyshell" || p.Part.StartsWith("wing_") || p.Part.StartsWith("bumper_")))')
rep('p.M.Role == Role.Solid && p.M.Code == 9 && p.Part == "chassis" && p.M.Dif != null && p.M.Dif.Name.ToLowerInvariant() == "m2b_bw20"','p.M.Role == Role.Solid && p.M.Code == 9 && !p.M.Inside && p.M.Dif != null && p.M.Dif.Name.ToLowerInvariant() == "bw00a"')
rep('{ 0.350f, 0.353f }','{ 0.363f, 0.363f }');rep('Round = 0.378f','Round = 0.388f')
open(p,'w',encoding='utf8').write(s)
p='converter/Conv.cs';s=open(p,encoding='utf-8-sig').read()
s=re.sub(r'\n    // the M2 at its real width[^\n]*\n[^\n]*','\n    // width and height over the axles for this car\n    Func<int, float> num = i => a.Length > i ? float.Parse(a[i]) : 0; Builder.Width = num(6); Builder.LiftFront = num(7); Builder.LiftRear = num(8);',s)
open(p,'w',encoding='utf8').write(s)
