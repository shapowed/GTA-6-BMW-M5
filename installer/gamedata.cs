// Finds and unpacks pieces of the game's archives, which are only read. Used by install.ps1 (C# 5, as Windows PowerShell 5.1 has it).
// A piece is a zlib stream that begins at a multiple of 16; the pieces of one file lie behind one another.
using System; using System.Collections.Generic; using System.IO; using System.IO.Compression; using System.Security.Cryptography; using System.Threading; using System.Threading.Tasks;
public static class GameData {
    public static long Done, Size;
    static FileStream Open(string p) { return new FileStream(p, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete, 1 << 16); }
    static int Fill(Stream f, byte[] b, int n) { int g = 0, r; while (g < n && (r = f.Read(b, g, n - g)) > 0) g += r; return g; }

    // The pieces at known places, or null.
    public static byte[] Read(string path, long[] at, int[] len, int[] size) {
        using (var f = Open(path)) {
            var all = new MemoryStream();
            for (int i = 0; i < at.Length; i++) {
                if (at[i] + len[i] > f.Length) return null;
                f.Position = at[i]; var b = new byte[len[i]]; if (Fill(f, b, b.Length) != b.Length || !Head(b, 0)) return null;
                int used; var o = new byte[size[i]]; if (Inflate(b, 2, b.Length, o, out used) != o.Length || used < 0) return null;
                all.Write(o, 0, o.Length);
            }
            return all.ToArray();
        }
    }

    // The same from a place that was found: each next piece begins at the next multiple of 16 (or of 4096).
    public static byte[] Follow(string path, long start, int[] size, long[] at, int[] len) {
        using (var f = Open(path)) {
            var all = new MemoryStream(); long p = start;
            for (int i = 0; i < size.Length; i++) {
                bool ok = false;
                foreach (long q in i == 0 ? new[] { p } : new[] { (p + 15) / 16 * 16, (p + 4095) / 4096 * 4096 }) {
                    int room = (int)Math.Min(f.Length - q, size[i] + size[i] / 500 + 4096L); if (room < 8) continue;
                    var b = new byte[room]; f.Position = q; if (Fill(f, b, room) != room || !Head(b, 0)) continue;
                    int used; var o = new byte[size[i]]; if (Inflate(b, 2, room, o, out used) != o.Length || used < 0) continue;
                    at[i] = q; len[i] = used + 4; p = q + len[i]; all.Write(o, 0, o.Length); ok = true; break;   // + 4: the checksum
                }
                if (!ok) return null;
            }
            return all.ToArray();
        }
    }

    static bool Head(byte[] b, int i) { return b[i] == 0x78 && (b[i + 1] == 0xDA || b[i + 1] == 0x9C || b[i + 1] == 0x5E || b[i + 1] == 0x01); }

    // Looks through a whole archive for pieces whose first 96 unpacked bytes have one of these hashes.
    public static Task<Dictionary<string, long[]>> Start(string path, string[] heads) { Done = 0; using (var f = Open(path)) Size = f.Length; return Task.Factory.StartNew(() => Search(path, heads), TaskCreationOptions.LongRunning); }
    static Dictionary<string, long[]> Search(string path, string[] heads) {
        const int Block = 16 << 20, More = 4096;
        var want = new HashSet<string>(heads); var hit = new Dictionary<string, List<long>>(); foreach (var h in want) hit[h] = new List<long>();
        long next = 0; int workers = Math.Max(2, Math.Min(8, Environment.ProcessorCount)); var tasks = new Task[workers];
        for (int w = 0; w < workers; w++) tasks[w] = Task.Factory.StartNew(() => {
            var b = new byte[Block + More]; var o = new byte[96];
            using (var f = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete, 1)) using (var sha = SHA256.Create())
                for (;;) {
                    long at = (Interlocked.Increment(ref next) - 1) * Block; if (at >= Size) return;
                    f.Position = at; int n = Fill(f, b, b.Length), end = Math.Min(n - 8, Block);
                    for (int i = 0; i < end; i += 16) {
                        if (b[i] != 0x78 || !Head(b, i)) continue;
                        int used, got = Inflate(b, i + 2, n, o, out used); if (got <= 0) continue;
                        string h = BitConverter.ToString(sha.ComputeHash(o, 0, got), 0, 8).Replace("-", "").ToLowerInvariant();
                        if (want.Contains(h)) lock (hit) hit[h].Add(at + i);
                    }
                    Interlocked.Add(ref Done, Math.Min(n, Block));
                }
        }, TaskCreationOptions.LongRunning);
        Task.WaitAll(tasks);
        var r = new Dictionary<string, long[]>(); foreach (var k in hit) { k.Value.Sort(); r[k.Key] = k.Value.ToArray(); } return r;
    }

    // Deflate (RFC 1951). Fills o and says how many bytes came; used: bytes of b read up to the stream's end, -1 when o was full before it, -2 when the stream is bad.
    static readonly int[] LB = { 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258 }, LX = { 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0 },
        DB = { 1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577 }, DX = { 0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13 }, Order = { 16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15 };
    sealed class Bad : Exception { }
    sealed class Bits {
        public byte[] B; public int P, End, N; public uint V;
        public int Get(int n) { while (N < n) { if (P >= End) throw new Bad(); V |= (uint)B[P++] << N; N += 8; } int r = (int)(V & ((1u << n) - 1)); V >>= n; N -= n; return r; }
    }
    sealed class Code {
        readonly int[] count = new int[16], sym;
        public Code(int[] len, int from, int n) { sym = new int[n]; var o = new int[16]; for (int i = 0; i < n; i++) count[len[from + i]]++; count[0] = 0; int left = 1; for (int i = 1; i < 16; i++) { left = left * 2 - count[i]; if (left < 0) throw new Bad(); } for (int i = 1; i < 15; i++) o[i + 1] = o[i] + count[i]; for (int i = 0; i < n; i++) if (len[from + i] != 0) sym[o[len[from + i]]++] = i; }
        public int Next(Bits s) { int code = 0, first = 0, index = 0; for (int l = 1; l < 16; l++) { code |= s.Get(1); int c = count[l]; if (code - c < first) return sym[index + code - first]; index += c; first = (first + c) << 1; code <<= 1; } throw new Bad(); }
    }
    static Code fixedL, fixedD;
    static int Inflate(byte[] b, int p, int end, byte[] o, out int used) {
        // cheap test first: most places that look like a stream are none
        used = -2; if (((b[p] >> 1) & 3) == 3) return 0;
        var s = new Bits { B = b, P = p, End = end }; int n = 0;
        try {
            for (bool last = false; !last; ) {
                last = s.Get(1) == 1; int type = s.Get(2); Code L, D;
                if (type == 0) { s.P -= s.N / 8; s.N = 0; s.V = 0; int len = s.Get(16), not = s.Get(16); if ((len ^ 0xFFFF) != not || s.P + len > end) throw new Bad(); int c = Math.Min(len, o.Length - n); Buffer.BlockCopy(b, s.P, o, n, c); n += c; s.P += len; if (c < len) { used = -1; return n; } continue; }
                if (type == 3) throw new Bad();
                if (type == 1) {
                    if (fixedD == null) { var x = new int[318]; for (int i = 0; i < 288; i++) x[i] = i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : 8; for (int i = 288; i < 318; i++) x[i] = 5; fixedL = new Code(x, 0, 288); fixedD = new Code(x, 288, 30); }
                    L = fixedL; D = fixedD;
                } else {
                    int nl = s.Get(5) + 257, nd = s.Get(5) + 1, nc = s.Get(4) + 4; if (nl > 286 || nd > 30) throw new Bad();
                    var x = new int[320]; for (int i = 0; i < nc; i++) x[Order[i]] = s.Get(3); var C = new Code(x, 0, 19); x = new int[320];
                    for (int i = 0; i < nl + nd; ) { int y = C.Next(s); if (y < 16) { x[i++] = y; continue; } int v = 0, t; if (y == 16) { if (i == 0) throw new Bad(); v = x[i - 1]; t = 3 + s.Get(2); } else t = y == 17 ? 3 + s.Get(3) : 11 + s.Get(7); if (i + t > nl + nd) throw new Bad(); while (t-- > 0) x[i++] = v; }
                    if (x[256] == 0) throw new Bad(); L = new Code(x, 0, nl); D = new Code(x, nl, nd);
                }
                for (;;) {
                    int y = L.Next(s); if (y == 256) break;
                    if (n == o.Length) { used = -1; return n; }
                    if (y < 256) { o[n++] = (byte)y; continue; }
                    y -= 257; if (y > 28) throw new Bad(); int len = LB[y] + s.Get(LX[y]); y = D.Next(s); if (y > 29) throw new Bad(); int back = DB[y] + s.Get(DX[y]); if (back > n) throw new Bad();
                    while (len-- > 0) { if (n == o.Length) { used = -1; return n; } o[n] = o[n - back]; n++; }
                }
            }
            used = s.P - s.N / 8; return n;
        } catch (Bad) { used = -2; return 0; }
    }

    // A shop part: the game's own part plus our difference.
    public static byte[] Build(byte[] s, byte[] b) {
        if (b.Length < 6 || b[0] != 67 || b[1] != 80 || b[2] != 68 || b[3] != 49) throw new Exception("damaged part");
        var m = new MemoryStream(); using (var z = new DeflateStream(new MemoryStream(b, 6, b.Length - 6), CompressionMode.Decompress)) z.CopyTo(m);
        var r = m.ToArray(); int n = BitConverter.ToInt32(r, 0), k = BitConverter.ToInt32(r, 4); var o = new byte[n];
        for (int i = 0; i < k; i++) Buffer.BlockCopy(s, BitConverter.ToInt32(r, 12 + 12 * i), o, BitConverter.ToInt32(r, 8 + 12 * i), BitConverter.ToInt32(r, 16 + 12 * i));
        int q = 8 + 12 * k; for (int i = 0; i < n; i++) o[i] = (byte)(o[i] + r[q + i]); return o;
    }
}
