p='converter/Room.cs';s=open(p,encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
rep('for (int k = 0; k < 2; k++) left.Add(Shell(w[k], black)); ps = left;','''for (int k = 0; k < 2; k++) left.Add(Shell(w[k], black)); ps = left;
   // painted edges that look into a wheel arch are black
   int lip = 0; var done = new List<Piece>(); foreach (Piece p in ps) { if (p.M.Role != Role.Paint || !(p.Part == "bodyshell" || p.Part.StartsWith("wing_") || p.Part.StartsWith("bumper_"))) { done.Add(p); continue; } var a = new List<int>(); var b = new List<int>();
    for (int t = 0; t < p.T.Length; t += 3) { bool dark = false; float[] f = V3.Face(p, t); float l = V3.Len(f); if (l > 1e-12f) foreach (float[] o in w) { float cx = 0, cy = 0, cz = 0; for (int k = 0; k < 3; k++) { cx += p.P[3 * p.T[t + k]] / 3; cy += p.P[3 * p.T[t + k] + 1] / 3 - o[1] / 3; cz += p.P[3 * p.T[t + k] + 2] / 3 - o[2] / 3; } float r = (float)Math.Sqrt(cy * cy + cz * cz); if (cx * o[0] < 0 || r > 0.47f || r < 0.3f || Math.Abs(cx) < 0.5f) continue; float into = -(f[1] * cy + f[2] * cz) / (l * r); if (into > 0.45f && Math.Abs(cx) < 0.915f || Math.Abs(cx) < 0.80f) dark = true; } var to = dark ? a : b; for (int k = 0; k < 3; k++) to.Add(p.T[t + k]); }
    if (a.Count == 0) { done.Add(p); continue; } Piece q = V3.Pick(p, b); if (q != null) done.Add(q); q = V3.Pick(p, a); if (q != null) { q.M = black; done.Add(q); lip += a.Count / 3; } } ps = done; log("painted edges inside the wheel arches made black: " + lip);''')
open(p,'w',encoding='utf8').write(s)
p='converter/Build.cs';s=open(p,encoding='utf8').read()
rep('if (far) { x = at("dark" + wh','if (far && !(suf == "_mid" && Finish.KeepFar(m))) { x = at("dark" + wh')
rep('  public static bool Cutout(Mat m) {','  /// Red lamp insides stay red further away.\n  public static bool KeepFar(Mat m) { return m.Role == Role.Solid && m.Dif != null && (m.Dif.Name == "car_bmw_f90_2017_light_seta_d" || m.Dif.Name == "red_lightpls"); }\n  public static bool Cutout(Mat m) {')
open(p,'w',encoding='utf8').write(s)
