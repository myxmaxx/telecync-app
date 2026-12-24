"""139 · Fold, a control in Kasuritron (the user ran a Kasuritron export through Datamosh, ref 7663; mock kasuritron-fold.mp4; "Go").
While the sound is up, the last picture is carried along by the movement in the footage, again and again, with a slow swell
that bends it, and each frame's changes are added on top: the streaks fold like cloth. It lets go slowly and starts afresh at
cuts. Edges of the body go along, its middle holds. Head and neck are laid back on untouched, and never enter the carried
picture (or a ghost face would drift off).

usage: python3 139-fold.py in.html out.html   (after 138)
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


# control, preset, help
swap("      ['blo',      'Streak sound',       0, 1,   0.01],\n", "      ['blf',      'Fold',               0, 1,   0.01],\n      ['blo',      'Streak sound',       0, 1,   0.01],\n")
swap("bld:0,bls:.6,blb:.5,blo:.5,", "bld:0,bls:.6,blb:.5,blf:0,blo:.5,")
swap("{bld:1,bls:.6,blb:.5,blo:.5}", "{bld:1,bls:.6,blb:.5,blf:.6,blo:.5}")
swap('"blo": "', '"blf": "With Kasuritron, on video: when the sound rises, the streaks are carried along by the movement in the picture and fold like cloth; when it quietens they settle. The edges of clothes and hair go with them, <b>the face and neck stay whole.</b> At 0 the streaks stay flat.", "blo": "')

# shaders
swap("uniform sampler2D ix; uniform float amt, hasP;", "uniform sampler2D ix; uniform float amt, hasP, nohd, lim;")
swap("float P = person(dep, q, hasDep), x = floor(q.x * N)", "float P = person(dep, q, hasDep) * (nohd > 0.5 && hasDep > 0.5 ? (1.0 - ss(0.45, 0.85, soft(dep, q, 2.0).a)) * ss(lim - 0.11, lim - 0.06, q.y) : 1.0), x = floor(q.x * N)")
i = s.index("  // Bleed: its programs, the sorting cells")
s = s[:i] + r'''  // Fold. A small copy to find movement in; the movement that is held; the picture that is carried; and the head laid back on
  const fsBfC = blHead + `
  uniform sampler2D src; void main(){ gl_FragColor = texture2D(src, C(vec2(uv.x, 1.0 - uv.y))); }`;
  const fsBfH = blHead + `
  uniform sampler2D a, b; uniform float k; void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y); gl_FragColor = mix(texture2D(a, q), texture2D(b, q), k); }`;
  const fsBfS = blHead + `
  uniform sampler2D a, k0, k1, mv, dep; uniform float hasDep, fo, str, t, dtk, sd, start;
  vec2 rf(vec2 q){ return 1.0 - abs(1.0 - abs(q)); }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y); vec3 K = texture2D(k1, q).rgb; if (start > 0.5) { gl_FragColor = vec4(K, 1.0); return; }
    vec2 o = vec2(0.0); float ow = 0.0; for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { float w = exp(-0.4 * float(i * i + j * j)); o += w * (texture2D(mv, clamp(q + vec2(float(i), float(j)) * 26.0 * u1, 0.0, 1.0)).xy - 0.5) * 24.0; ow += w; } o /= ow; o.y = -o.y; float m = length(o); o *= m < 0.14 ? 0.0 : 1.3 / (m + 0.35);
    vec2 V = -o * (1.2 + 5.2 * fo) * fo + fo * vec2(2.6 * sin(6.2832 * 2.3 * q.y + 1.3 * t + sd), 1.5 * sin(6.2832 * (1.6 * q.x + 1.2 * q.y) + 1.7 * t));
    vec3 A = texture2D(a, rf(q - V * str * dtk * u1)).rgb, r = K - texture2D(k0, q).rgb; r = sign(r) * max(abs(r) - 0.012, 0.0); A += r * 0.44 * fo * min(1.2, str);
    float inner = 0.0;
    if (hasDep > 0.5) { inner = 1.0; for (int i = 0; i < 8; i++) { float an = 0.7854 * float(i); inner = min(inner, texture2D(dep, C(q + 34.0 * u1 * vec2(cos(an), sin(an)))).r); } inner = ss(0.35, 0.9, inner); }
    float h = min(1.0, (1.0 - fo) * (1.0 - fo) * 0.30 + 0.012 + ss(0.30, 0.02, fo)); h = max(h, inner * (0.10 + 0.5 * (1.0 - fo)));
    gl_FragColor = vec4(mix(A, K, 1.0 - pow(1.0 - min(h, 0.999), max(dtk, 0.001))), 1.0);
  }`;
  const fsBfF = blHead + `
  uniform sampler2D a, k1, dep; uniform float hasDep, lim, neck;
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y); float k = 0.0;
    if (hasDep > 0.5) { float P = person(dep, q, hasDep), hd = soft(dep, q, 4.0).a;
      for (int i = 0; i < 8; i++) { float an = 0.7854 * float(i); hd = max(hd, 0.9 * soft(dep, q + 7.0 * u1 * vec2(cos(an), sin(an)), 3.0).a); } k = ss(0.12, 0.6, hd);
      for (int i = 1; i <= 7; i++) { float j = float(i) / 7.0; k = max(k, P * ss(0.3, 0.7, texture2D(dep, C(q - vec2(0.0, neck * j))).a) * (1.0 - ss(0.4, 1.0, j))); }
      k = max(k, ss(0.25, 0.7, P) * (1.0 - ss(lim, lim + 0.07, q.y))); }
    gl_FragColor = vec4(mix(texture2D(a, q).rgb, texture2D(k1, q).rgb, k), 1.0);
  }`;
''' + s[i:]

# engine
swap("any: false, lim: 1}", "any: false, lim: 1, e: 0, f: 0, t0: 0, neck: 0.05, fo: null, live: false}")
swap("I: fsBlI, S: fsBlS, F: fsBl})", "I: fsBlI, S: fsBlS, F: fsBl, c: fsBfC, h: fsBfH, s: fsBfS, f: fsBfF, m: fsMv})")
swap("CLO.old === CLO.n || !BL.bq) return srcT;", "CLO.old === CLO.n || !BL.bq) { BL.live = false; return srcT; }")
swap("ix: a.t}, u => { gl.uniform1f(u.amt, Math.min(1, P.bld)); gl.uniform1f(u.hasP, two ? 1 : 0); });\n    return B.out.t;",
     r'''ix: a.t}, u => { gl.uniform1f(u.amt, Math.min(1, P.bld)); gl.uniform1f(u.hasP, two ? 1 : 0); gl.uniform1f(u.nohd, 0); });
    const fold = P.blf || 0; if (!(fold > 0) || !hasVideo) { BL.live = false; return B.out.t; }
    if (!BL.fo || BL.fo.w !== W || BL.fo.h !== H) {
      if (BL.fo) Object.values(BL.fo).forEach(f => { if (f && f.f) { gl.deleteFramebuffer(f.f); gl.deleteTexture(f.t); } });
      const F = (w, h) => Object.assign(mkFB(w, h), {w, h}), sw = 480, sh = Math.max(16, Math.round(480 * H / W)), gw = 30, gh = Math.max(4, Math.round(30 * H / W));
      BL.fo = {w: W, h: H, c0: F(sw, sh), c1: F(sw, sh), m: F(gw, gh), h0: F(gw, gh), h1: F(gw, gh), s0: F(W, H), s1: F(W, H), n0: F(W, H), n1: F(W, H), o: F(W, H)}; BL.live = false;
    }
    const D = BL.fo, start = fresh || !BL.live;
    if (start) { BL.f = 0; BL.e = 0; BL.t0 = t; }
    if (start || dt > 0) {
      // how far it folds: the beat, let go slowly; without any sound it breathes by itself. Not in the first moment of a shot
      const heard = snd > 0 && (vf ? !!(FL.arr && FL.arr.length) : !!memAn), sst = (a, b, x) => { const y = Math.max(0, Math.min(1, (x - a) / (b - a))); return y * y * (3 - 2 * y); };
      BL.e = heard ? Math.max(Math.min(1, b) * 2 * snd, BL.e * Math.exp(-2.4 * dt)) : 0.55 + 0.2 * Math.sin(t * 1.3);
      const was = BL.f; BL.f = Math.max(sst(0.26, 0.70, BL.e) * sst(0.25, 0.70, t - BL.t0), was * Math.exp(-1.15 * dt));
      [D.c0, D.c1] = [D.c1, D.c0]; [D.n0, D.n1] = [D.n1, D.n0]; go('c', D.c1, {src: srcT});
      go('F', D.n1, {...bgT, ix: a.t}, u => { gl.uniform1f(u.amt, Math.min(1, P.bld)); gl.uniform1f(u.hasP, two ? 1 : 0); gl.uniform1f(u.nohd, 1); gl.uniform1f(u.lim, BL.any && BL.lim < 1 ? BL.lim : 0); });
      if (!start) {
        go('m', D.m, {cur: D.c1.t, prv: D.c0.t}, u => { gl.uniform2f(u.sres, D.c1.w, D.c1.h); gl.uniform2f(u.grid, D.m.w, D.m.h); });
        if (!BL.held || BL.f > was + 0.01) { [D.h0, D.h1] = [D.h1, D.h0]; go('h', D.h1, {a: D.h0.t, b: D.m.t}, u => gl.uniform1f(u.k, BL.held ? 0.25 : 1)); BL.held = true; }
      } else BL.held = false;
      [D.s0, D.s1] = [D.s1, D.s0];
      go('s', D.s1, {a: D.s0.t, k0: D.n0.t, k1: D.n1.t, mv: BL.held ? D.h1.t : D.m.t, dep}, u => { gl.uniform1f(u.fo, start ? 0 : BL.f); gl.uniform1f(u.str, fold / 0.6); gl.uniform1f(u.t, t % 600); gl.uniform1f(u.dtk, Math.min(2.5, dt * 25)); gl.uniform1f(u.sd, (BL.n % 20) * 2.1); gl.uniform1f(u.start, start ? 1 : 0); });
      BL.live = true;
    }
    go('f', D.o, {a: D.s1.t, k1: B.out.t, dep}, u => { gl.uniform1f(u.lim, BL.any ? BL.lim : 0); gl.uniform1f(u.neck, BL.neck); });
    return D.o.t;''')
swap("BL.pr = null; BL.fb = null; BL.t = -1;", "BL.pr = null; BL.fb = null; BL.fo = null; BL.live = false; BL.t = -1;")
swap("        BL.lim = sy >= 0", "        BL.neck = Math.max(0.02, Math.min(0.12, 0.34 * Math.sqrt(ha2 / n * w / h)));\n        BL.lim = sy >= 0")
swap("+ '|' + (P.blo || 0)", "+ '|' + (P.blo || 0) + '|' + (P.blf || 0)")

i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>24 Dec 2026 · Fold</b>. A new slider in Kasuritron: when the sound rises, the streaks are carried along by the movement in the picture and fold like cloth, and when it quietens they settle. Edges of clothes and hair go with them; the face and neck stay whole. At 0, Kasuritron is as it was.</li>\n" + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
