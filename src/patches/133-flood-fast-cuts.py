"""133 · Flood on fast cuts, plain walls and upside-down people; grain that lasts.
From the user's own export, ref 7616 (11 s, eleven shots of 0.6 to 1.6 s, pale studio wall, one shot upside down).
1. Grain: straight lines at 9.4 degrees after about 7 s, no grain below them. fract(sin(dot())) loses its accuracy on phone
   graphics chips once its argument grows, and the frame number was in it. New hash without sin, and small offsets. Flood
   and Chronophotography (whose grain had the same fault).
2. The flood rises at the clip's own pace (0.8 of the recent shots' length, 0.7 to 2.6 s; it was always 2.6 s).
3. Plain walls: a row's middle tone leaves the people out (a wall beside a dark figure went blank white), and a wall with no
   light and dark of its own gets soft folds.
4. The clothes model loses people who are upside down or lying (10% of a jacket kept when turned): when it is unsure, the
   picture is tried turned, and the way up it is surest of is kept for the shot.

usage: python3 133-flood-fast-cuts.py in.html out.html   (after 132)
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'expected {count} of: {old[:80]!r}, found {n}')
    s = s.replace(old, new)


# 1. grain
swap("  float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }",
     "  float hash(vec2 p){ vec3 a = fract(vec3(p.xyx) * 0.1031); a += dot(a, a.yzx + 33.33); return fract((a.x + a.y) * a.z); }", 3)
swap("vec2(fr * 5.17, fr * 2.39)", "vec2(mod(fr * 37.0, 211.0), mod(fr * 53.0, 197.0))")
swap("vec2(fr * 7.13, fr * 3.71)", "vec2(mod(fr * 37.0, 211.0), mod(fr * 53.0, 197.0))", 2)

# 2. pace
swap("    if (fresh) { FL.t0 = still ? -99 : t; FL.top = null;",
     "    if (fresh) {\n      // the flood keeps the clip's own pace: it rises within the length of the shots before\n"
     "      if (vf && !FL.vfOn) FL.pace = null; const len = t - FL.t0; if (cutAge === 0 && !still && len > 0.25 && len < 20) FL.pace = FL.pace == null ? len : FL.pace + (len - FL.pace) * 0.5;\n"
     "      FL.t0 = still ? -99 : t; FL.top = null;")
swap("    FL.t = t; FL.fr++;\n", "    FL.t = t; FL.fr++; FL.vfOn = !!vf; const T = Math.min(2.6, Math.max(0.7, 0.8 * (FL.pace == null ? 2.2 : FL.pace)));\n")
swap("Math.max(0, t - FL.t0 + 0.04) / 2.6)", "Math.max(0, t - FL.t0 + 0.04) / T)")

# 3. walls
swap("    for (int i = 0; i < 24; i++) m += texture2D(a, vec2((float(i) + 0.5) / 24.0, q.y)).r; m /= 24.0;\n",
     "    // the row's middle tone and how much it varies, the people left out\n"
     "    float mw = 1e-3, dv = 0.0; for (int i = 0; i < 24; i++) { vec4 s = texture2D(a, vec2((float(i) + 0.5) / 24.0, q.y)); float g = 0.03 + (1.0 - s.g) * (1.0 - s.g); m += g * s.r; mw += g; } m /= mw;\n"
     "    for (int i = 0; i < 24; i++) { vec4 s = texture2D(a, vec2((float(i) + 0.5) / 24.0, q.y)); dv += (0.03 + (1.0 - s.g) * (1.0 - s.g)) * abs(s.r - m); } dv /= mw;\n")
swap("clamp(0.40 + (c - m) * 2.3 + (m - 0.45) * 0.35, 0.0, 1.1) / 1.1, p / tp",
     "clamp(0.40 + (c - m) * 2.3 + (m - 0.45) * 0.35 + (1.0 - ss(0.03, 0.11, dv)) * FOLD(q), 0.0, 1.1) / 1.1, p / tp")
swap("  // their contrast drawn out across the picture\n  const fsFlH = flHead + `\n",
     "  // their contrast drawn out across the picture; a plain wall gets soft folds of its own\n  const fsFlH = flHead + `\n"
     "  float FOLD(vec2 q){ float x = q.x * asp / 0.5625 + 0.03 * sin(q.y * 4.0); return 0.20 * sin(x * 7.3 + 1.1 + 1.4 * sin(x * 2.9)) + 0.13 * sin(x * 17.0 + 2.0 * sin(x * 4.3 + q.y)) + 0.05 * sin(x * 41.0 + 0.7); }\n")

# no seam between throat and chin when the flood goes over them: skin and head are kept out of it as one
swap("float bare = m.b * P * (1.0 - face), over =", "float own = hasDep > 0.5 ? ss(0.2, 0.7, dot(soft(dep, q, 5.0).ba, vec2(1.0))) : 0.0, bare = m.b * P * (1.0 - face), over =")
swap("* (1.0 - face * (1.0 - 0.8 * sub)) * (1.0 - 0.88 * bare * (1.0 - 0.7 * sub));", "* (1.0 - max(own, face) * (1.0 - 0.8 * sub));")
swap("* ss(-0.12, 0.10, dp) * 0.42 * rise", "* ss(-0.12, 0.10, dp) * (1.0 - 0.7 * ss(0.05, 0.25, dp)) * 0.32 * rise")

# 4. which way up
swap("      CLO.a.segment(CLO.c, r => { const m = r.confidenceMasks || []; if (m.length > 4) { w = m[0].width; h = m[0].height; M = m.slice(0, 6).map(k => Float32Array.from(k.getAsFloat32Array())); } });\n      if (!M) return;\n      if (CLO.b) CLO.b.segment(CLO.c, r => { const m = r.confidenceMasks || [], k = m[m.length - 1]; if (k && k.width === w && k.height === h) G = Float32Array.from(k.getAsFloat32Array()); });\n",
     """      // one run on the picture turned by q quarters; the masks come back the right way up
      const turned = (seg, q, pick) => { let c = CLO.c; if (q) { if (!CLO.r) { CLO.r = document.createElement('canvas'); CLO.rx = CLO.r.getContext('2d', {willReadFrequently: true}); } c = CLO.r; c.width = q & 1 ? H : W; c.height = q & 1 ? W : H; CLO.rx.setTransform(1, 0, 0, 1, c.width / 2, c.height / 2); CLO.rx.rotate(q * Math.PI / 2); CLO.rx.drawImage(CLO.c, -W / 2, -H / 2); }
        let out = null; seg.segment(c, r => { const m = pick(r.confidenceMasks || []); if (!m) return; const mw = m[0].width, mh = m[0].height; if (q ? mw !== c.width || mh !== c.height : false) return; w = q & 1 ? mh : mw; h = q & 1 ? mw : mh;
          out = m.map(k => { const f = k.getAsFloat32Array(); if (!q) return Float32Array.from(f); const o = new Float32Array(w * h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) o[y * w + x] = f[q === 1 ? x * mw + (mw - 1 - y) : q === 2 ? (mh - 1 - y) * mw + (mw - 1 - x) : (mh - 1 - x) * mw + y]; return o; }); }); return out; };
      const six = m => m.length > 4 ? m.slice(0, 6) : null, sure = M => { let c = 0, n = 0; for (let i = 0; i < w * h; i += 5) { n++; if (Math.max(M[0][i], M[1][i], M[2][i], M[3][i], M[4][i]) > 0.9) c++; } return c / n; };
      if (fresh || CLO.q == null) CLO.q = 0;
      M = turned(CLO.a, CLO.q, six); if (!M) return;
      // unsure? somebody may be upside down or lying. The model is surest the right way up (tried on 20 frames with a known
      // answer), so the picture is tried turned, once a shot, and again while it stays very unsure
      { const f = sure(M); if (f < 0.8 && (fresh || f < 0.6 && Math.abs(t - CLO.qt) > 0.5)) { CLO.qt = t; let best = f + 0.05; const was = CLO.q;
        [2, 1, 3, 0].forEach(q => { if (q === was) return; const N = turned(CLO.a, q, six); if (!N) return; const v = sure(N); if (v > best + 0.03) { best = v; M = N; CLO.q = q; } }); } }
      if (CLO.b) { const g = turned(CLO.b, CLO.q, m => m.length ? [m[m.length - 1]] : null); G = g && g[0].length === M[0].length ? g[0] : null; }
""")
swap("      let sy = -1; if (mxw > 0.08)", "      let sy = -1; if (!CLO.q && mxw > 0.08)")

# changelog
swap("      <li><b>23 Dec 2026 · Flood</b>.",
     "      <li><b>23 Dec 2026 · Flood: fast cuts and plain walls</b>. The flood now rises at the pace of the clip\u2019s own cuts, plain walls hang in curtains instead of going white, and people who are upside down or lying keep their metal. In Flood and Chronophotography the grain no longer fades after a few seconds, which left faint straight lines across plain areas.</li>\n"
     "      <li><b>23 Dec 2026 · Flood</b>.")
open(dst, 'w', encoding='utf-8').write(s)
