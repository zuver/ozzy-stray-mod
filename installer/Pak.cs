/* Reads files out of Stray's archive, applies Ozzy's changes to them and writes the results as a second small mod file.
   Copyright (C) 2026 the Ozzy mod's author. GNU General Public License, version 3 or later; see COPYING.txt. */
using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;

namespace OzzyMod
{
    public class Pak : IDisposable
    {
        const uint Magic = 0x5A6F12E1;
        readonly FileStream f; readonly BinaryReader r; readonly string[] methods = new string[6]; readonly Dictionary<string, long> files = new Dictionary<string, long>(StringComparer.OrdinalIgnoreCase);

        public Pak(string path)
        {
            f = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite); r = new BinaryReader(f);
            f.Position = f.Length - 221 + 16; bool locked = r.ReadByte() != 0;
            if (r.ReadUInt32() != Magic || r.ReadInt32() != 11 || locked) throw new Exception("This version of Stray keeps its files in a way this installer does not know.");
            long at = r.ReadInt64(); r.ReadInt64(); r.ReadBytes(20); methods[0] = "";
            for (int i = 1; i < 6; i++) methods[i] = Encoding.ASCII.GetString(r.ReadBytes(32)).TrimEnd('\0');
            f.Position = at; string mount = Text(r); r.ReadInt32(); r.ReadUInt64();
            if (r.ReadInt32() != 0) { r.ReadBytes(36); }
            if (r.ReadInt32() == 0) throw new Exception("Stray's archive has no list of its files.");
            long list = r.ReadInt64(); r.ReadBytes(28); byte[] e = r.ReadBytes(r.ReadInt32());
            f.Position = list; int dirs = r.ReadInt32();
            for (int d = 0; d < dirs; d++)
            {
                string dir = Text(r); int n = r.ReadInt32();
                for (int i = 0; i < n; i++) { string name = Text(r); int o = r.ReadInt32(); if (o >= 0) files[(mount + (dir == "/" ? "" : dir) + name).Replace("../", "")] = Offset(e, o); }
            }
        }
        static long Offset(byte[] e, int o)
        {
            uint v = BitConverter.ToUInt32(e, o); int p = o + 4 + ((v & 0x3F) == 0x3F ? 4 : 0);
            return (v & 0x80000000) != 0 ? BitConverter.ToUInt32(e, p) : BitConverter.ToInt64(e, p);
        }
        static string Text(BinaryReader r) { int n = r.ReadInt32(); return n >= 0 ? Encoding.ASCII.GetString(r.ReadBytes(n)).TrimEnd('\0') : Encoding.Unicode.GetString(r.ReadBytes(-2 * n)).TrimEnd('\0'); }

        public bool Has(string name) { return files.ContainsKey(name); }
        public ICollection<string> Names { get { return files.Keys; } }
        public byte[] Read(string name)
        {
            long at; if (!files.TryGetValue(name, out at)) throw new Exception("Stray's archive has no " + name + ".");
            f.Position = at; r.ReadInt64(); r.ReadInt64(); long size = r.ReadInt64(); int method = r.ReadInt32(); r.ReadBytes(20);
            if (method == 0) { r.ReadBytes(5); return r.ReadBytes((int)size); }
            int n = r.ReadInt32(); long[] b = new long[2 * n]; for (int i = 0; i < 2 * n; i++) b[i] = r.ReadInt64();
            r.ReadByte(); int block = r.ReadInt32(); byte[] o = new byte[size];
            for (int i = 0; i < n; i++)
            {
                f.Position = at + b[2 * i]; byte[] c = r.ReadBytes((int)(b[2 * i + 1] - b[2 * i])); int want = (int)Math.Min(block, size - (long)i * block);
                byte[] d; if (methods[method] == "Oodle") d = Kraken.Decompress(c, want); else if (methods[method] == "Zlib") d = Inflate(c, want); else throw new Exception("Stray's archive is packed with " + methods[method] + ", which this installer does not know.");
                Buffer.BlockCopy(d, 0, o, i * block, want);
            }
            return o;
        }
        static byte[] Inflate(byte[] c, int want)
        {
            byte[] o = new byte[want]; int got = 0; using (DeflateStream s = new DeflateStream(new MemoryStream(c, 2, c.Length - 2), CompressionMode.Decompress)) while (got < want) { int k = s.Read(o, got, want - got); if (k == 0) throw new Exception("Part of Stray's archive could not be read."); got += k; }
            return o;
        }
        public void Dispose() { f.Dispose(); }
        public static string Sum(byte[] b) { using (SHA1 h = SHA1.Create()) return BitConverter.ToString(h.ComputeHash(b)).Replace("-", ""); }

        // ---- writing: plain, not compressed, with the same kind of index as Unreal's own tool
        static void Put(BinaryWriter w, string s) { w.Write(s.Length + 1); w.Write(Encoding.ASCII.GetBytes(s)); w.Write((byte)0); }
        static ulong Hash(string s, ulong seed) { ulong h = 0xcbf29ce484222325UL + seed; foreach (byte b in Encoding.Unicode.GetBytes(s.ToLowerInvariant())) h = unchecked((h ^ b) * 0x100000001b3UL); return h; }
        static void Directory(BinaryWriter w, SortedDictionary<string, SortedDictionary<string, int>> dirs)
        {
            w.Write(dirs.Count); foreach (KeyValuePair<string, SortedDictionary<string, int>> d in dirs) { Put(w, d.Key); w.Write(d.Value.Count); foreach (KeyValuePair<string, int> e in d.Value) { Put(w, e.Key); w.Write(e.Value); } }
        }
        static byte[] Sha(byte[] b) { using (SHA1 h = SHA1.Create()) return h.ComputeHash(b); }
        public static void Write(string path, List<KeyValuePair<string, byte[]>> add)
        {
            const string mount = "../../../"; const ulong seed = 0x4F7A7A79; SortedDictionary<string, SortedDictionary<string, int>> dirs = new SortedDictionary<string, SortedDictionary<string, int>>(StringComparer.Ordinal);
            using (FileStream o = new FileStream(path, FileMode.Create)) using (BinaryWriter w = new BinaryWriter(o))
            {
                MemoryStream em = new MemoryStream(), hm = new MemoryStream(), dm = new MemoryStream(), im = new MemoryStream(); BinaryWriter e = new BinaryWriter(em), h = new BinaryWriter(hm), d = new BinaryWriter(dm), x = new BinaryWriter(im);
                dirs["/"] = new SortedDictionary<string, int>(StringComparer.Ordinal); h.Write(add.Count);
                foreach (KeyValuePair<string, byte[]> a in add)
                {
                    long at = o.Position; int entry = (int)em.Position; w.Write(0L); w.Write((long)a.Value.Length); w.Write((long)a.Value.Length); w.Write(0); w.Write(Sha(a.Value)); w.Write((byte)0); w.Write(0); w.Write(a.Value);
                    e.Write(0xE0000000u); e.Write((uint)at); e.Write((uint)a.Value.Length); h.Write(Hash(a.Key, seed)); h.Write(entry);
                    int cut = a.Key.LastIndexOf('/') + 1; string dir = a.Key.Substring(0, cut);
                    for (int i = dir.IndexOf('/'); i >= 0; i = dir.IndexOf('/', i + 1)) { string up = dir.Substring(0, i + 1); if (!dirs.ContainsKey(up)) dirs[up] = new SortedDictionary<string, int>(StringComparer.Ordinal); }
                    dirs[dir][a.Key.Substring(cut)] = entry;
                }
                h.Write(0); Directory(d, dirs); byte[] hash = hm.ToArray(), list = dm.ToArray(), entries = em.ToArray(); long index = o.Position; int len = 4 + mount.Length + 1 + 4 + 8 + 2 * (4 + 16 + 20) + 4 + entries.Length + 4;
                Put(x, mount); x.Write(add.Count); x.Write(seed); x.Write(1); x.Write(index + len); x.Write((long)hash.Length); x.Write(Sha(hash)); x.Write(1); x.Write(index + len + hash.Length); x.Write((long)list.Length); x.Write(Sha(list)); x.Write(entries.Length); x.Write(entries); x.Write(0);
                byte[] main = im.ToArray(); if (main.Length != len) throw new Exception("index length"); w.Write(main); w.Write(hash); w.Write(list);
                w.Write(new byte[17]); w.Write(Magic); w.Write(11); w.Write(index); w.Write((long)len); w.Write(Sha(main)); w.Write(new byte[160]);
            }
        }

        // ---- the changes: for each new file, what to keep from Stray's own file and what is added
        public static int Make(string stray, string changes, string output)
        {
            List<KeyValuePair<string, byte[]>> made = new List<KeyValuePair<string, byte[]>>();
            using (Pak p = new Pak(stray)) using (BinaryReader c = new BinaryReader(new GZipStream(File.OpenRead(changes), CompressionMode.Decompress)))
            {
                if (Encoding.ASCII.GetString(c.ReadBytes(4)) != "OZZ1") throw new Exception("The file with Ozzy's changes is damaged. Please download the mod again.");
                for (int n = c.ReadInt32(); n > 0; n--)
                {
                    string from = c.ReadString(), to = c.ReadString(), was = c.ReadString(), becomes = c.ReadString(); byte[] s = p.Read(from), o = new byte[c.ReadInt32()]; int at = 0;
                    if (Sum(s) != was) throw new Exception("Your version of Stray is not the one this mod was made for (" + from + " is different). Nothing was changed.");
                    for (int k = c.ReadInt32(); k > 0; k--) { int start = c.ReadInt32(), len = c.ReadInt32(); if (start >= 0) Buffer.BlockCopy(s, start, o, at, len); else Buffer.BlockCopy(c.ReadBytes(len), 0, o, at, len); at += len; }
                    if (at != o.Length || Sum(o) != becomes) throw new Exception(to + " did not come out right. Nothing was changed.");
                    made.Add(new KeyValuePair<string, byte[]>(to, o));
                }
            }
            Write(output, made); return made.Count;
        }
    }
}
