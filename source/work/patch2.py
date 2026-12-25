p='converter/Build.cs';s=open(p,encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
rep('''                Store(o, x.Mat, q, ch, n, rec, box, T, P, bo, wide, bw);
            }''','''                if (q.Family == Lens) Patch(q, of, P, bo, ch, uw);
                Store(o, x.Mat, q, ch, n, rec, box, T, P, bo, wide, bw);
            }
            /// A lamp glows by the place its points have on the game's light picture: every point takes it (and its tint) from the same place on the game's own lamp of that name.
            void Patch(Shell.Sec like, Out[] of, float[] P, int[] bo, byte[][] ch, int uw)
            {
                var all = d.Level.Where(z => z != null).First(z => z.Contains(like)); int n = bo.Length;
                foreach (var g in Enumerable.Range(0, n).GroupBy(i => of[i].Cover ? (P[3 * i] < 0 ? "headlightcase_lf_glass" : "headlightcase_rf_glass") + (P[3 * i + 1] < 0 ? " rear" : "") : d.Bone[bo[i]]))
                {
                    int id; if (!d.Id.TryGetValue(g.Key.Split(' ')[0], out id)) continue; Shell.Sec q = all.FirstOrDefault(z => z.Family == Lens && z.Mat == like.Mat && d.Width(z, 20) > 0 && d.BonesOf(z).Contains(id)); if (q == null) { log("  lamp " + g.Key + ": none of its own on this level"); continue; }
                    int[] b = d.BonesOf(q); float[] w = d.PointsOf(q); var from = Enumerable.Range(0, b.Length).Where(i => b[i] == id).ToList(); var to = g.ToList(); float[] lo = { 1e9f, 1e9f, 1e9f }, hi = { -1e9f, -1e9f, -1e9f }, lo2 = { 1e9f, 1e9f, 1e9f }, hi2 = { -1e9f, -1e9f, -1e9f };
                    foreach (int i in from) for (int k = 0; k < 3; k++) { lo[k] = Math.Min(lo[k], w[3 * i + k]); hi[k] = Math.Max(hi[k], w[3 * i + k]); } foreach (int i in to) for (int k = 0; k < 3; k++) { lo2[k] = Math.Min(lo2[k], P[3 * i + k]); hi2[k] = Math.Max(hi2[k], P[3 * i + k]); }
                    foreach (int i in to) { int best = from[0]; double top = 1e9; foreach (int j in from) { double m = 0; for (int k = 0; k < 3; k++) { double u = hi2[k] - lo2[k] < 1e-5 ? .5 : (P[3 * i + k] - lo2[k]) / (hi2[k] - lo2[k]), v = hi[k] - lo[k] < 1e-5 ? .5 : (w[3 * j + k] - lo[k]) / (hi[k] - lo[k]); m += (u - v) * (u - v) * (k == 1 ? 0.15 : 1); } if (m < top) { top = m; best = j; } }
                        foreach (int c in new[] { 24, 25, 26, 27, 28, 29, 30, 31 }) { int wd = d.Width(q, c); if (wd == 0 || ch[c] == null || c == 28 && wd != uw || ch[c].Length != wd * n) continue; Buffer.BlockCopy(d.G, d.Where(q, c, best), ch[c], wd * i, wd); } }
                    log("  lamp " + g.Key + ": " + to.Count + " points take their light from " + from.Count);
                }
            }''')
rep('public bool Pictured; public float[] Uv; }','public bool Pictured, Cover; public float[] Uv; }')
rep('Sample(x, cq, "headlightcase_lf_glass"); x.P.Add(p)','Sample(x, cq, "headlightcase_lf_glass"); x.Cover = true; x.P.Add(p)')
rep('if (i == 2) p = Slim.Seen(p, Bone); return step[i] = Slim.Down(p, Bone, Most[i]); }','if (i == 2) p = Slim.Seen(p, Bone); if (i == 3) return step[i] = Slim.Down(p, Bone, Most[i]); var lamps = p.Where(q => q.M.Role == Role.Lamp || q.M.Role == Role.Glass).ToList(); var rest = p.Where(q => !lamps.Contains(q)).ToList(); rest = Slim.Down(rest, Bone, Most[i] - Slim.Count(lamps)); rest.AddRange(lamps); return step[i] = rest; }')
rep('foreach (string k in new[] { "exhaust", "exhaust_2" })','foreach (string k in new[] { "exhaust", "exhaust_2", "plate_f", "plate_r" })')
open(p,'w',encoding='utf8').write(s)
p='converter/Tidy.cs';s=open(p,encoding='utf8').read()
rep('{ note("empty front number plate left out", tris); continue; }','{ s.Pivot["plate_f"] = new[] { 0f, b[4] + 0.004f, z }; note("empty front number plate left out", tris); continue; }\n    if (part == "boot" && n == "bw00a" && sh == "vehicle_mesh") s.Pivot["plate_r"] = new[] { 0f, y - 0.006f, z };')
open(p,'w',encoding='utf8').write(s)
