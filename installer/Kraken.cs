/*
Reads files compressed with Oodle Kraken, the compression of Stray's archive.
Adapted for C# from "Kraken Decompressor for Windows", Copyright (C) 2016, Powzix (https://github.com/powzix/ooz), 2026.
Changes: Kraken only, plain copies instead of SSE, padded buffers.

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License
as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.
This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty
of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU General Public License for more details.
You should have received a copy of the GNU General Public License along with this program (COPYING.txt).
If not, see <http://www.gnu.org/licenses/>.
*/
using System;

namespace OzzyMod
{
    public static unsafe class Kraken
    {
        struct Bits { public byte* p, end; public uint bits; public int pos; }
        struct Bits2 { public byte* p, end; public int pos; }
        struct Lz { public byte* cmd, lit; public int cmdN, litN, offN, lenN; public int* off, len; }
        struct Ent { public uint x; public byte bits, sym; public ushort w; }

        const int Pad = 256, Scratch = 0x6C000;

        public static byte[] Decompress(byte[] src, int size)
        {
            byte[] s = new byte[src.Length + 2 * Pad], d = new byte[size + 2 * Pad], w = new byte[Scratch + 2 * Pad];
            Buffer.BlockCopy(src, 0, s, Pad, src.Length);
            fixed (byte* s0 = s, d0 = d, w0 = w)
            {
                byte* p = s0 + Pad, end = p + src.Length, dst = d0 + Pad;
                int at = 0; bool raw = false, sums = false;
                while (at < size)
                {
                    if ((at & 0x3FFFF) == 0)
                    {
                        if (end - p < 2 || (p[0] & 0xF) != 0xC || ((p[0] >> 4) & 3) != 0) Bad();
                        raw = (p[0] & 0x40) != 0; sums = (p[1] & 0x80) != 0;
                        if ((p[1] & 0x7F) != 6) throw new Exception("This part of Stray's archive is packed in a way this installer does not know.");
                        p += 2;
                    }
                    int n = Math.Min(0x40000, size - at);
                    if (raw) { if (end - p < n) Bad(); Copy(dst + at, p, n); p += n; at += n; continue; }
                    if (end - p < 4) Bad();
                    uint v = (uint)(p[0] << 16 | p[1] << 8 | p[2]), c = v & 0x3FFFF;
                    if (c == 0x3FFFF)
                    {
                        if (v >> 18 != 1) Bad();
                        Fill(dst + at, p[3], n); p += 4; at += n; continue;
                    }
                    c++; p += sums ? 6 : 3;
                    if (c > end - p || c > n) Bad();
                    if (c == n) Copy(dst + at, p, n);
                    else if (Quantum(dst + at, dst + at + n, dst, p, p + c, w0 + Pad, w0 + Pad + Scratch) != c) Bad();
                    p += c; at += n;
                }
                if (p != end) Bad();
            }
            byte[] o = new byte[size]; Buffer.BlockCopy(d, Pad, o, 0, size); return o;
        }

        static void Bad() { throw new Exception("Part of Stray's archive could not be read."); }
        static void Copy(byte* d, byte* s, long n) { if (d < s) for (long i = 0; i < n; i++) d[i] = s[i]; else for (long i = n - 1; i >= 0; i--) d[i] = s[i]; }
        static void Fill(byte* d, byte v, long n) { for (long i = 0; i < n; i++) d[i] = v; }
        static uint U16(byte* p) { return (uint)(p[0] | p[1] << 8); }
        static uint U32(byte* p) { return *(uint*)p; }
        static uint Swap(uint v) { return v >> 24 | (v >> 8 & 0xFF00) | (v << 8 & 0xFF0000) | v << 24; }
        static uint Rotl(uint v, int n) { n &= 31; return n == 0 ? v : v << n | v >> (32 - n); }
        static int Bsr(uint v) { int n = -1; while (v != 0) { v >>= 1; n++; } return n; }
        static int Bsf(uint v) { int n = 0; while ((v & 1) == 0) { v >>= 1; n++; } return n; }
        static int Clz(uint v) { return 31 - Bsr(v); }

        // ---- bits, read forwards and backwards
        static void Refill(ref Bits b) { while (b.pos > 0) { b.bits |= (uint)(b.p < b.end ? *b.p : 0) << b.pos; b.pos -= 8; b.p++; } }
        static void RefillB(ref Bits b) { while (b.pos > 0) { b.p--; b.bits |= (uint)(b.p >= b.end ? *b.p : 0) << b.pos; b.pos -= 8; } }
        static int Take(ref Bits b, int n) { int r = (int)(b.bits >> 1 >> (31 - n)); b.bits = n > 31 ? 0 : b.bits << n; b.pos += n; return r; }      // n may be 0
        static uint More(ref Bits b, int n, bool back)
        {
            uint r;
            if (n <= 24) r = (uint)Take(ref b, n);
            else { r = (uint)Take(ref b, 24) << (n - 24); if (back) RefillB(ref b); else Refill(ref b); r += (uint)Take(ref b, n - 24); }
            if (back) RefillB(ref b); else Refill(ref b);
            return r;
        }
        static uint Distance(ref Bits b, uint v, bool back)
        {
            int n = v < 0xF0 ? (int)(v >> 4) + 4 : (int)(v - 0xF0) + 4; uint w = Rotl(b.bits | 1, n), m = (2u << n) - 1, r;
            b.pos += n; b.bits = w & ~m;
            if (v < 0xF0) r = ((w & m) << 4) + (v & 0xF) - 248;
            else { r = 8322816 + ((w & m) << 12); if (back) RefillB(ref b); else Refill(ref b); r += b.bits >> 20; b.pos += 12; b.bits <<= 12; }
            if (back) RefillB(ref b); else Refill(ref b);
            return r;
        }
        static uint Length(ref Bits b, bool back)
        {
            if (b.bits == 0) Bad();
            int n = Clz(b.bits); if (n > 12) Bad();
            b.pos += n; b.bits <<= n; if (back) RefillB(ref b); else Refill(ref b);
            n += 7; b.pos += n; uint r = (b.bits >> (32 - n)) - 64; b.bits <<= n; if (back) RefillB(ref b); else Refill(ref b);
            return r;
        }
        static int Fluff(ref Bits b, int syms)
        {
            if (syms == 256) return 0;
            int x = 2 * Math.Min(257 - syms, syms), y = Bsr((uint)(x - 1)) + 1; uint v = b.bits >> (32 - y), z = (uint)((1 << y) - x);
            if (v >> 1 >= z) { b.bits <<= y; b.pos += y; return (int)(v - z); }
            b.bits <<= y - 1; b.pos += y - 1; return (int)(v >> 1);
        }

        // ---- lengths written as runs of zero bits
        static void Rice(byte* dst, int size, ref Bits2 b)
        {
            int run = 0, i = 0, pos = b.pos; byte* p = b.p;
            while (i < size)
            {
                if (p >= b.end) Bad();
                if ((*p >> (7 - pos) & 1) != 0) { dst[i++] = (byte)run; run = 0; } else run++;
                if (++pos == 8) { pos = 0; p++; }
            }
            b.p = p; b.pos = pos;
        }
        static void RiceBits(byte* dst, int size, int count, ref Bits2 b)
        {
            for (int i = 0; i < size && count > 0; i++)
                for (int k = 0; k < count; k++)
                {
                    if (b.p >= b.end) Bad();
                    dst[i] = (byte)(dst[i] * 2 + (*b.p >> (7 - b.pos) & 1)); if (++b.pos == 8) { b.pos = 0; b.p++; }
                }
        }
        static Bits2 ToRice(ref Bits b) { Bits2 r; r.pos = (b.pos - 24) & 7; r.end = b.end; r.p = b.p - ((24 - b.pos + 7) >> 3); return r; }
        static void FromRice(ref Bits b, Bits2 r) { b.pos = 24; b.p = r.p; b.bits = 0; Refill(ref b); b.bits <<= r.pos; b.pos += r.pos; }
        static int Ranges(int* sym, int* num, int syms, int P, byte* len, ref Bits b)
        {
            int n = P >> 1, at = 0, used = 0, v;
            if ((P & 1) != 0) { Refill(ref b); v = *len++; if (v >= 8) return -1; at = Take(ref b, v + 1) + (1 << (v + 1)) - 1; }
            for (int i = 0; i < n; i++)
            {
                Refill(ref b); v = len[0]; if (v >= 9) return -1; int c = Take(ref b, v) + (1 << v);
                v = len[1]; if (v >= 8) return -1; int gap = Take(ref b, v + 1) + (1 << (v + 1)) - 1;
                sym[i] = at; num[i] = c; used += c; at += c + gap; len += 2;
            }
            if (at >= 256 || used >= syms || at + syms - used > 256) return -1;
            sym[n] = at; num[n] = syms - used; return n + 1;
        }

        // ---- Huffman
        static int LengthsOld(ref Bits b, byte* syms, uint* prefix)
        {
            if (Take(ref b, 1) != 0)
            {
                int sym = 0, count = 0, avg = 32, forced = Take(ref b, 2); uint limit = 1u << (31 - (int)(20u >> forced));
                Refill(ref b); bool skip = Take(ref b, 1) != 0;
                do
                {
                    if (!skip)
                    {
                        if ((b.bits & 0xFF000000) == 0) return -1;
                        sym += Take(ref b, 2 * (Clz(b.bits) + 1)) - 1; if (sym >= 256) break;
                    }
                    skip = false; Refill(ref b); if ((b.bits & 0xFF000000) == 0) return -1;
                    int n = Take(ref b, 2 * (Clz(b.bits) + 1)) - 1; if (sym + n > 256 || n < 1) return -1;
                    Refill(ref b); count += n;
                    do
                    {
                        if (b.bits < limit) return -1;
                        int lz = Clz(b.bits), v = Take(ref b, lz + forced + 1) + ((lz - 1) << forced), len = (-(v & 1) ^ (v >> 1)) + ((avg + 2) >> 2);
                        if (len < 1 || len > 11) return -1;
                        avg = len + ((3 * avg + 2) >> 2); Refill(ref b); syms[prefix[len]++] = (byte)sym++;
                    } while (--n != 0);
                } while (sym != 256);
                return sym == 256 && count >= 2 ? count : -1;
            }
            int c = Take(ref b, 8); if (c == 0) return -1;
            if (c == 1) { syms[0] = (byte)Take(ref b, 8); return 1; }
            int bits = Take(ref b, 3); if (bits > 4) return -1;
            for (int i = 0; i < c; i++) { Refill(ref b); int s = Take(ref b, 8), len = Take(ref b, bits) + 1; if (len > 11) return -1; syms[prefix[len]++] = (byte)s; }
            return c;
        }
        static int LengthsNew(ref Bits b, byte* syms, uint* prefix)
        {
            int forced = Take(ref b, 2), n = Take(ref b, 8) + 1, fluff = Fluff(ref b, n); byte* len = stackalloc byte[640]; int* rs = stackalloc int[136], rn = stackalloc int[136];
            Bits2 r = ToRice(ref b); Rice(len, n + fluff, ref r); Fill(len + n + fluff, 0, 16); RiceBits(len, n, forced, ref r); FromRice(ref b, r);
            int sum = 0x1E;
            for (int i = 0; i < n; i++) { int v = len[i]; v = -(v & 1) ^ (v >> 1); int l = v + (sum >> 2) + 1; if (l < 1 || l > 11) return -1; len[i] = (byte)l; sum += v; }
            int k = Ranges(rs, rn, n, fluff, len + n, ref b); if (k <= 0) return -1;
            for (int i = 0; i < k; i++) { int s = rs[i], c = rn[i]; do syms[prefix[*len++]++] = (byte)s++; while (--c != 0); }
            return n;
        }
        static readonly uint[] Start = { 0, 0, 2, 6, 0xE, 0x1E, 0x3E, 0x7E, 0xFE, 0x1FE, 0x2FE, 0x3FE };
        static int Huffman(byte* src, int size, byte* dst, int n, bool four)
        {
            byte* end = src + size; Bits b; b.pos = 24; b.bits = 0; b.p = src; b.end = end; Refill(ref b);
            uint* prefix = stackalloc uint[12]; for (int i = 0; i < 12; i++) prefix[i] = Start[i];
            byte* syms = stackalloc byte[1280], ln = stackalloc byte[2048], sy = stackalloc byte[2048], rl = stackalloc byte[2048], rs = stackalloc byte[2048]; int count;
            if (Take(ref b, 1) == 0) count = LengthsOld(ref b, syms, prefix); else if (Take(ref b, 1) == 0) count = LengthsNew(ref b, syms, prefix); else return -1;
            if (count < 1) return -1;
            src = b.p - (24 - b.pos) / 8;
            if (count == 1) { Fill(dst, syms[0], n); return src == end ? size : -1; }
            int at = 0;
            for (int i = 1; i <= 11; i++)
            {
                int c = (int)(prefix[i] - Start[i]), step = 1 << (11 - i); if (at + c * step > 2048) return -1;
                for (int j = 0; j < c; j++) for (int k = 0; k < step; k++) { ln[at] = (byte)i; sy[at++] = syms[Start[i] + j]; }
            }
            if (at != 2048) return -1;
            for (int i = 0; i < 2048; i++) { int v = 0; for (int k = 0; k < 11; k++) if ((i >> k & 1) != 0) v |= 1 << (10 - k); rl[i] = ln[v]; rs[i] = sy[v]; }
            if (!four)
            {
                if (src + 3 > end) return -1;
                uint m = U16(src); src += 2; return Three(src, src + m, end, dst, dst + n, rl, rs) ? size : -1;
            }
            if (src + 6 > end) return -1;
            int half = (n + 1) >> 1; uint mid = U32(src) & 0xFFFFFF; src += 3; if (mid > end - src) return -1;
            byte* sm = src + mid; uint left = U16(src); src += 2; if (sm - src < left + 2 || end - sm < 3) return -1;
            uint right = U16(sm); if (end - (sm + 2) < right + 2) return -1;
            return Three(src, src + left, sm, dst, dst + half, rl, rs) && Three(sm + 2, sm + 2 + right, end, dst + half, dst + n, rl, rs) ? size : -1;
        }
        static bool Three(byte* src, byte* mid, byte* end, byte* dst, byte* dend, byte* len, byte* sym)      // three streams side by side: from the start, from the end backwards, and from the middle
        {
            byte* org = mid; uint a = 0, e = 0, m = 0; int pa = 0, pe = 0, pm = 0; if (src > mid) return false;
            while (dst < dend)
            {
                if (mid - src <= 1) { if (mid - src == 1) a |= (uint)*src << pa; } else a |= U16(src) << pa;
                uint k = a & 0x7FF; int n = len[k]; pa -= n; a >>= n; *dst++ = sym[k]; src += (7 - pa) >> 3; pa &= 7;
                if (dst < dend)
                {
                    if (end - mid <= 1) { if (end - mid == 1) { e |= (uint)*mid << pe; m |= (uint)*mid << pm; } }
                    else { uint v = U16(end - 2); e |= ((v >> 8 | v << 8) & 0xFFFF) << pe; m |= U16(mid) << pm; }
                    k = e & 0x7FF; n = len[k]; *dst++ = sym[k]; pe -= n; e >>= n; end -= (7 - pe) >> 3; pe &= 7;
                    if (dst < dend) { k = m & 0x7FF; n = len[k]; *dst++ = sym[k]; pm -= n; m >>= n; mid += (7 - pm) >> 3; pm &= 7; }
                }
                if (src > mid || mid > end) return false;
            }
            return src == org && end == mid;
        }

        // ---- tANS
        static bool TansTable(ref Bits b, int L_bits, byte* A, uint* B, out int na, out int nb)
        {
            na = nb = 0; int L = 1 << L_bits; Refill(ref b);
            if (Take(ref b, 1) != 0)
            {
                int Q = Take(ref b, 3), n = Take(ref b, 8) + 1; if (n < 2) return false;
                int fluff = Fluff(ref b, n), all = fluff + n; byte* rice = stackalloc byte[640]; int* rs = stackalloc int[136], rn = stackalloc int[136];
                Bits2 r = ToRice(ref b); Rice(rice, all, ref r); Fill(rice + all, 0, 16); FromRice(ref b, r);
                int k = Ranges(rs, rn, n, fluff, rice + n, ref b); if (k < 0) return false;
                Refill(ref b); int avg = 6, sum = 0;
                for (int i = 0; i < k; i++)
                {
                    int s = rs[i], c = rn[i];
                    do
                    {
                        Refill(ref b); int x = Q + *rice++; if (x > 15) return false;
                        int v = Take(ref b, x) + (1 << x) - (1 << Q), q = avg >> 2, lim = 2 * q;
                        if (v <= lim) v = q + (-(v & 1) ^ (int)((uint)v >> 1));
                        if (lim > v) lim = v;
                        v++; avg += lim - q; if (v == 1) A[na++] = (byte)s; else if (v >= 2) B[nb++] = (uint)((s << 16) + v);
                        sum += v; s++;
                    } while (--c != 0);
                }
                return sum == L;
            }
            bool* seen = stackalloc bool[256]; for (int i = 0; i < 256; i++) seen[i] = false;
            int count = Take(ref b, 3) + 1, per = Bsr((uint)L_bits) + 1, md = Take(ref b, per); if (md == 0 || md > L_bits) return false;
            int w = 0, total = 0, sy;
            do
            {
                Refill(ref b); sy = Take(ref b, 8); if (seen[sy]) return false;
                w += Take(ref b, md); if (w == 0) return false;
                seen[sy] = true; if (w == 1) A[na++] = (byte)sy; else B[nb++] = (uint)((sy << 16) + w);
                total += w;
            } while (--count != 0);
            Refill(ref b); sy = Take(ref b, 8); if (seen[sy] || L - total < w || L - total <= 1) return false;
            B[nb++] = (uint)((sy << 16) + (L - total));
            for (int i = 1; i < na; i++) { byte t = A[i]; int j = i; for (; j > 0 && t < A[j - 1]; j--) A[j] = A[j - 1]; A[j] = t; }
            for (int i = 1; i < nb; i++) { uint t = B[i]; int j = i; for (; j > 0 && t < B[j - 1]; j--) B[j] = B[j - 1]; B[j] = t; }
            return true;
        }
        static void TansLut(byte* A, uint* B, int na, int nb, int L_bits, Ent* lut)
        {
            Ent** at = stackalloc Ent*[4]; int L = 1 << L_bits, left = L - na, sa = left >> 2, sb = sa + ((left & 3) > 0 ? 1 : 0);
            at[0] = lut; at[1] = lut + sb; sb += sa + ((left & 3) > 1 ? 1 : 0); at[2] = lut + sb; sb += sa + ((left & 3) > 2 ? 1 : 0); at[3] = lut + sb;
            for (int i = 0; i < na; i++) { Ent e; e.w = 0; e.bits = (byte)L_bits; e.x = (uint)(L - 1); e.sym = A[i]; lut[left + i] = e; }
            int sum = 0;
            for (int i = 0; i < nb; i++)
            {
                int w = (int)(B[i] & 0xFFFF), s = (int)(B[i] >> 16);
                if (w > 4)
                {
                    int sbits = Bsr((uint)w), Z = L_bits - sbits, add = 1 << Z, X = (1 << (sbits + 1)) - w; Ent e; e.sym = (byte)s; e.bits = (byte)Z; e.x = (uint)((1 << Z) - 1); e.w = (ushort)((L - 1) & (w << Z));
                    for (int j = 0; j < 4; j++)
                    {
                        Ent* d = at[j]; int Y = (w + ((sum - j - 1) & 3)) >> 2;
                        if (X >= Y) { for (int n = Y; n != 0; n--) { *d++ = e; e.w = (ushort)(e.w + add); } X -= Y; }
                        else
                        {
                            for (int n = X; n != 0; n--) { *d++ = e; e.w = (ushort)(e.w + add); }
                            Z--; add >>= 1; e.bits = (byte)Z; e.w = 0; e.x >>= 1;
                            for (int n = Y - X; n != 0; n--) { *d++ = e; e.w = (ushort)(e.w + add); }
                            X = w;
                        }
                        at[j] = d;
                    }
                }
                else
                {
                    uint bits = (uint)(((1 << w) - 1) << (sum & 3)); bits |= bits >> 4; int ww = w;
                    for (int n = w; n != 0; n--)
                    {
                        int k = Bsf(bits); bits &= bits - 1; Ent* d = at[k]++; int wb = Bsr((uint)ww);
                        d->sym = (byte)s; d->bits = (byte)(L_bits - wb); d->x = (uint)((1 << (L_bits - wb)) - 1); d->w = (ushort)((L - 1) & (ww++ << (L_bits - wb)));
                    }
                }
                sum += w;
            }
        }
        static int Tans(byte* src, int size, byte* dst, int n)
        {
            if (size < 8 || n < 5) return -1;
            byte* end = src + size; Bits b; b.pos = 24; b.bits = 0; b.p = src; b.end = end; Refill(ref b);
            if (Take(ref b, 1) != 0) return -1;
            int Lb = Take(ref b, 2) + 8, na, nb; byte* A = stackalloc byte[260]; uint* B = stackalloc uint[260];
            if (!TansTable(ref b, Lb, A, B, out na, out nb)) return -1;
            src = b.p - (24 - b.pos) / 8; if (src >= end) return -1;
            Ent* lut = stackalloc Ent[(1 << Lb) + 8]; TansLut(A, B, na, nb, Lb, lut);
            uint mask = (uint)((1 << Lb) - 1), f = U32(src), r = Swap(U32(end - 4)); src += 4; end -= 4; int pf = 32, pb = 32; uint* st = stackalloc uint[5];
            st[0] = f & mask; st[1] = r & mask; f >>= Lb; pf -= Lb; r >>= Lb; pb -= Lb;
            st[2] = f & mask; st[3] = r & mask; f >>= Lb; pf -= Lb; r >>= Lb; pb -= Lb;
            f |= U32(src) << pf; src += (31 - pf) >> 3; pf |= 24; st[4] = f & mask; f >>= Lb; pf -= Lb;
            byte* p = src - (pf >> 3), q = end + (pb >> 3), dend = dst + n - 5; pf &= 7; pb &= 7; if (p > q) return -1;
            int turn = 0;      // five states forwards, then the same five backwards; new bits come in before the first, third and fifth
            while (dst < dend)
            {
                int i = turn % 5; bool back = turn >= 5;
                if ((i & 1) == 0)
                {
                    if (back) { r |= Swap(U32(q - 4)) << pb; q -= (31 - pb) >> 3; pb |= 24; }
                    else { f |= U32(p) << pf; p += (31 - pf) >> 3; pf |= 24; }
                }
                if (st[i] > mask) return -1;
                Ent* e = lut + st[i]; *dst++ = e->sym;
                if (back) { pb -= e->bits; st[i] = (r & e->x) + e->w; r >>= e->bits; } else { pf -= e->bits; st[i] = (f & e->x) + e->w; f >>= e->bits; }
                turn = (turn + 1) % 10;
                if (p > q + 8) return -1;
            }
            if (q - p + (pf >> 3) + (pb >> 3) != 0) return -1;
            for (int i = 0; i < 5; i++) { if (st[i] > 255) return -1; dend[i] = (byte)st[i]; }
            return size;
        }

        // ---- runs, and blocks made of blocks
        static int Runs(byte* src, int size, byte* dst, int n, byte* sc, byte* scEnd)
        {
            if (size <= 1) { if (size != 1) return -1; Fill(dst, src[0], n); return 1; }
            byte* dend = dst + n, c = src + 1, ce = src + size;
            if (src[0] != 0)
            {
                byte* o = sc; int got, k = Block(ref o, src, src + size, out got, scEnd - sc, true, sc, scEnd); if (k <= 0) return -1;
                int len = size - k + got; if (len > scEnd - sc) return -1;
                Copy(o + got, src + k, size - k); c = o; ce = o + len;
            }
            byte v = 0;
            while (c < ce)
            {
                uint cmd = ce[-1]; long lit = 0, run = 0;
                if (cmd - 1 >= 0x2F) { ce--; lit = ~cmd & 0xF; run = cmd >> 4; }
                else if (cmd >= 0x10) { uint d = U16(ce - 2) - 4096; ce -= 2; lit = d & 0x3F; run = d >> 6; }
                else if (cmd == 1) { v = *c++; ce--; continue; }
                else if (cmd >= 9) { run = (U16(ce - 2) - 0x8FF) * 128; ce -= 2; }
                else { lit = (U16(ce - 2) - 511) * 64; ce -= 2; }
                if (dend - dst < lit + run || ce - c < lit) return -1;
                Copy(dst, c, lit); c += lit; dst += lit; Fill(dst, v, run); dst += run;
            }
            return c == ce && dst == dend ? size : -1;
        }
        static int Recursive(byte* src, int size, byte* dst, int n, byte* sc, byte* scEnd)
        {
            byte* org = src, dend = dst + n, end = src + size; if (size < 6) return -1;
            int k = src[0] & 0x7F, got; if (k < 2) return -1;
            if ((src[0] & 0x80) == 0)
            {
                src++;
                do { byte* o = dst; int u = Block(ref o, src, end, out got, dend - dst, true, sc, scEnd); if (u < 0) return -1; dst += got; src += u; } while (--k != 0);
                return dst == dend ? (int)(src - org) : -1;
            }
            int used = Multi(src, end, dst, dend, out got, sc, scEnd); return used >= 0 && dst + got == dend ? used : -1;
        }
        static uint Low(int n) { return n >= 31 ? 0xFFFFFFFF : (2u << n) - 1; }
        static int Multi(byte* src, byte* end, byte* dst, byte* dend, out int total, byte* sc, byte* scEnd)      // one array, put together from pieces of several
        {
            byte* org = src; total = 0; if (end - src < 4) return -1;
            int n = *src++; if ((n & 0x80) == 0) return -1; n &= 0x3F; if (n > 32) return -1;
            if (dst == sc) { sc += (scEnd - sc - 0xC000) >> 1; dend = sc; }
            int got, u; byte* o;
            if (n == 0) { o = dst; u = Block(ref o, src, end, out got, dend - dst, true, sc, scEnd); if (u < 0) return -1; total = got; return (int)(src + u - org); }
            byte** data = stackalloc byte*[32]; int* size = stackalloc int[32]; byte* s = sc;
            for (int k = 0; k < n; k++) { o = s; u = Block(ref o, src, end, out got, scEnd - s, true, s, scEnd); if (u < 0) return -1; data[k] = o; size[k] = got; s += got; total += got; src += u; }
            if (end - src < 3) return -1;
            uint Q = U16(src); src += 2; int num = BlockSize(src, end, total); if (num < 2) return -1;
            int lens = num - 1; if (scEnd - s < 2 * num) return -1;
            byte* lg = s, ix = s + num; s += 2 * num; o = ix; u = Block(ref o, src, end, out got, num, true, s, scEnd); if (u < 0 || got != num) return -1; src += u;
            bool packed = (Q & 0x8000) != 0;
            if (packed) { for (int k = 0; k < num; k++) { lg[k] = (byte)(ix[k] >> 4); ix[k] &= 0xF; } lens = num; }
            else { o = lg; u = Block(ref o, src, end, out got, lens, true, s, scEnd); if (u < 0 || got != lens) return -1; src += u; for (int k = 0; k < lens; k++) if (lg[k] > 16) return -1; }
            uint[] iv = new uint[lens]; int cl = (int)(Q & 0x3FFF); if (end - src < cl) return -1;
            byte* f = src, stop = src + cl, b = stop; uint bf = 0, bb = 0; int pf = 24, pb = 24, i = 0;
            for (; i + 2 <= lens; i += 2)
            {
                bf |= Swap(U32(f)) >> (24 - pf); f += (pf + 7) >> 3; bb |= U32(b - 4) >> (24 - pb); b -= (pb + 7) >> 3; int nf = lg[i], nb = lg[i + 1];
                bf = Rotl(bf | 1, nf); pf += nf - 8 * ((pf + 7) >> 3); bb = Rotl(bb | 1, nb); pb += nb - 8 * ((pb + 7) >> 3);
                iv[i] = bf & Low(nf); bf &= ~Low(nf); iv[i + 1] = bb & Low(nb); bb &= ~Low(nb);
            }
            if (i < lens) { bf |= Swap(U32(f)) >> (24 - pf); bf = Rotl(bf | 1, lg[i]); iv[i] = bf & Low(lg[i]); }
            if (ix[num - 1] != 0) return -1;
            int a = 0, l = 0, from; byte* d0 = dst;
            while ((from = ix[a++]) != 0)
            {
                if (from > n || l >= lens || a >= num) return -1;
                long c = iv[l++]; if (c > size[from - 1] || c > dend - dst) return -1;
                Copy(dst, data[from - 1], c); dst += c; size[from - 1] -= (int)c; data[from - 1] += c;
            }
            if (packed) l++;
            if (a != num || l != lens) return -1;
            for (int k = 0; k < n; k++) if (size[k] != 0) return -1;
            total = (int)(dst - d0); return (int)(stop - org);
        }

        // ---- one block of bytes, packed in one of six ways
        static bool Head(ref byte* src, byte* end, out int kind, out int size, out int n)
        {
            kind = size = n = 0; if (end - src < 3) return false;
            kind = src[0] >> 4 & 7;
            if (kind == 0)
            {
                if (src[0] >= 0x80) { size = (src[0] << 8 | src[1]) & 0xFFF; src += 2; } else { size = src[0] << 16 | src[1] << 8 | src[2]; if ((size & ~0x3FFFF) != 0) return false; src += 3; }
                n = size; return end - src >= size;
            }
            if (kind >= 6) return false;
            if (src[0] >= 0x80) { int v = src[0] << 16 | src[1] << 8 | src[2]; size = v & 0x3FF; n = size + (v >> 10 & 0x3FF) + 1; src += 3; }
            else { if (end - src < 5) return false; uint v = (uint)(src[1] << 24 | src[2] << 16 | src[3] << 8 | src[4]); size = (int)(v & 0x3FFFF); n = (int)((v >> 18 | (uint)src[0] << 14) & 0x3FFFF) + 1; if (size >= n) return false; src += 5; }
            return end - src >= size;
        }
        static int BlockSize(byte* src, byte* end, int max) { int k, s, n; return Head(ref src, end, out k, out s, out n) && n <= max ? n : -1; }
        static int Block(ref byte* output, byte* src, byte* end, out int got, long max, bool copy, byte* sc, byte* scEnd)
        {
            byte* org = src, dst = output; int kind, size, n, u = -1; got = 0;
            if (end - src == 2 && src[0] == 0x80 && src[1] == 0) { if (!copy) output = src + 2; return 2; }      // nothing at all
            if (!Head(ref src, end, out kind, out size, out n) || n > max) return -1;
            got = n;
            if (kind == 0) { if (copy) Copy(dst, src, n); else output = src; return (int)(src + n - org); }
            if (dst == sc) { if (scEnd - sc < n) return -1; sc += n; }
            if (kind == 2 || kind == 4) u = Huffman(src, size, dst, n, kind == 4); else if (kind == 5) u = Recursive(src, size, dst, n, sc, scEnd); else if (kind == 3) u = Runs(src, size, dst, n, sc, scEnd); else u = Tans(src, size, dst, n);
            return u == size ? (int)(src + size - org) : -1;
        }

        // ---- literals and matches
        static bool Table(int mode, byte* src, byte* end, byte* dst, int n, bool first, byte* sc, byte* scEnd, ref Lz t)
        {
            if (mode > 1 || end - src < 13) return false;
            if (first) { Copy(dst, src, 8); src += 8; }
            int u, got; byte* o = sc;
            u = Block(ref o, src, end, out got, Math.Min(scEnd - sc, n), true, sc, scEnd); if (u < 0) return false; src += u; t.lit = o; t.litN = got; sc += got;
            o = sc; u = Block(ref o, src, end, out got, Math.Min(scEnd - sc, n), true, sc, scEnd); if (u < 0) return false; src += u; t.cmd = o; t.cmdN = got; sc += got;
            if (end - src < 3) return false;
            int scale = 0; byte* extra = null, po, pl;
            if ((src[0] & 0x80) != 0) { scale = src[0] - 127; src++; }
            po = sc; u = Block(ref po, src, end, out t.offN, Math.Min(scEnd - sc, t.cmdN), true, sc, scEnd); if (u < 0) return false; src += u; sc += t.offN;
            if (scale > 1) { extra = sc; u = Block(ref extra, src, end, out got, Math.Min(scEnd - sc, t.offN), true, sc, scEnd); if (u < 0 || got != t.offN) return false; src += u; sc += got; }
            pl = sc; u = Block(ref pl, src, end, out t.lenN, Math.Min(scEnd - sc, n >> 2), true, sc, scEnd); if (u < 0) return false; src += u; sc += t.lenN;
            sc = (byte*)(((long)sc + 15) & ~15L); t.off = (int*)sc; sc += t.offN * 4; sc = (byte*)(((long)sc + 15) & ~15L); t.len = (int*)sc; sc += t.lenN * 4; if (sc + 64 > scEnd) return false;

            Bits a, b; a.pos = 24; a.bits = 0; a.p = src; a.end = end; Refill(ref a); b.pos = 24; b.bits = 0; b.p = end; b.end = src; RefillB(ref b);
            if (b.bits < 0x2000) return false;
            int k = Clz(b.bits); b.pos += k; b.bits <<= k; RefillB(ref b); k++; int big = (int)(b.bits >> (32 - k)) - 1; b.pos += k; b.bits <<= k; RefillB(ref b); if (big > 512 || big < 0) return false;
            for (int i = 0; i < t.offN; i++)
            {
                bool back = (i & 1) != 0; uint c = po[i];
                if (scale == 0) t.off[i] = back ? -(int)Distance(ref b, c, true) : -(int)Distance(ref a, c, false);
                else
                {
                    int e = (int)(c >> 3); if (e > 26) return false;
                    uint v = (8 + (c & 7)) << e | (back ? More(ref b, e, true) : More(ref a, e, false)); t.off[i] = 8 - (int)v;
                    if (scale > 1) t.off[i] = scale * t.off[i] - extra[i];
                }
            }
            uint* lg = stackalloc uint[514]; for (int i = 0; i < big; i++) lg[i] = (i & 1) != 0 ? Length(ref b, true) : Length(ref a, false);
            a.p -= (24 - a.pos) >> 3; b.p += (24 - b.pos) >> 3; if (a.p != b.p) return false;
            int j = 0; for (int i = 0; i < t.lenN; i++) { uint v = pl[i]; if (v == 255) { if (j >= big) return false; v = lg[j++] + 255; } t.len[i] = (int)v + 3; }
            return j == big;
        }
        static bool Run(bool add, ref Lz t, byte* dst, byte* dend, byte* start)
        {
            int r0 = -8, r1 = -8, r2 = -8, last = -8, io = 0, il = 0; byte* lit = t.lit, lend = lit + t.litN;
            for (int c = 0; c < t.cmdN; c++)
            {
                int f = t.cmd[c], n = f & 3, m = f >> 2 & 0xF, w = f >> 6, off;
                if (n == 3) { if (il >= t.lenN) return false; n = t.len[il++]; }
                if (n < 0 || n > dend - dst || n > lend - lit) return false;
                if (add) for (int i = 0; i < n; i++) dst[i] = (byte)(lit[i] + dst[i + last]); else for (int i = 0; i < n; i++) dst[i] = lit[i];
                dst += n; lit += n;
                if (w == 0) off = r0; else if (w == 1) { off = r1; r1 = r0; } else if (w == 2) { off = r2; r2 = r1; r1 = r0; } else { if (io >= t.offN) return false; off = t.off[io++]; r2 = r1; r1 = r0; }
                r0 = off; last = off; if (off >= 0 || off < start - dst) return false;
                if (m != 15) m += 2; else { if (il >= t.lenN) return false; m = 14 + t.len[il++]; }
                if (m < 0 || m > dend - dst) return false;
                byte* s = dst + off; for (int i = 0; i < m; i++) dst[i] = s[i];
                dst += m;
            }
            if (io != t.offN || il != t.lenN || dend - dst != lend - lit) return false;
            while (dst < dend) { *dst = add ? (byte)(*lit + dst[last]) : *lit; dst++; lit++; }
            return true;
        }
        static long Quantum(byte* dst, byte* dend, byte* start, byte* src, byte* end, byte* sc, byte* scEnd)
        {
            byte* org = src;
            while (dst < dend)
            {
                int n = (int)Math.Min(0x20000, dend - dst), u, got; if (end - src < 4) return -1;
                int h = src[2] | src[1] << 8 | src[0] << 16;
                if ((h & 0x800000) == 0) { byte* o = dst; u = Block(ref o, src, end, out got, n, true, sc, scEnd); if (u < 0 || got != n) return -1; }
                else
                {
                    src += 3; u = h & 0x7FFFF; int mode = h >> 19 & 0xF; if (end - src < u) return -1;
                    if (u < n)
                    {
                        Lz t = new Lz(); if (!Table(mode, src, src + u, dst, n, dst == start, sc, sc + Math.Min(Math.Min(3 * n + 32 + 0xD000, Scratch), scEnd - sc), ref t)) return -1;
                        if (!Run(mode == 0, ref t, dst + (dst == start ? 8 : 0), dend < dst + n ? dend : dst + n, start)) return -1;
                    }
                    else if (u > n || mode != 0) return -1; else Copy(dst, src, n);
                }
                src += u; dst += n;
            }
            return src - org;
        }
    }
}
