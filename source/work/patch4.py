p='converter/Room.cs';s=open(p,encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
rep('   int lip = 0; var done','''   // outermost paint round each arch, in 5 degree steps: what lies behind it is the inner lip
   var skin = new float[w.Count(), 72]; Func<float, float, int> step = (cy, cz) => Math.Min(71, (int)((Math.Atan2(cz, cy) + Math.PI) / (2 * Math.PI) * 72));
   foreach (Piece p in ps) if (p.M.Role == Role.Paint && (p.Part == "bodyshell" || p.Part.StartsWith("wing_") || p.Part.StartsWith("bumper_"))) for (int i = 0; i < p.Points; i++) { int e = 0; foreach (float[] o in w) { float cy = p.P[3 * i + 1] - o[1], cz = p.P[3 * i + 2] - o[2], r = (float)Math.Sqrt(cy * cy + cz * cz); if (p.P[3 * i] * o[0] > 0 && r > 0.36f && r < 0.45f) { int z = step(cy, cz); skin[e, z] = Math.Max(skin[e, z], Math.Abs(p.P[3 * i])); } e++; } }
   int lip = 0; var done''')
rep('if (l > 1e-12f) foreach (float[] o in w) { float cx','int e = -1; if (l > 1e-12f) foreach (float[] o in w) { e++; float cx')
rep('|| Math.Abs(cx) < 0.80f) dark = true;','|| Math.Abs(cx) < 0.80f || r < 0.42f && Math.Abs(cx) < skin[e, step(cy, cz)] - 0.012f) dark = true;')
if 'using System.Linq' not in s: s='using System.Linq;\n'+s
open(p,'w',encoding='utf8').write(s)
