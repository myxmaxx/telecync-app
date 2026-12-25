"""140 · Glow, in Solid Metal Liquid (ref 7677, a poster: "Part of solid metal liquid"; "Keep blue"; mock
solid-metal-liquid-blue-glow.mp4; "Do whatever needs to be done").
Faces, hair and bare skin turn pale bone, exposed by the head's own brightness, so nobody goes dark blue; a blue halo comes
off them and, faintly, off the metal, and swells with the sound. The curtains sink a little so the halo shows. The blue, the
metal and its rust edge are the preset's own. The grain sits in the tone before it is coloured, never on top.

usage: python3 140-glow.py in.html out.html   (after 139)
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
swap("      ['fls',      'Sound',              0, 1,   0.01],\n", "      ['flg',      'Glow',               0, 1,   0.01],\n      ['fls',      'Sound',              0, 1,   0.01],\n")
swap("flo:0,flh:.6,flm:1,fls:.5,", "flo:0,flh:.6,flm:1,flg:.6,fls:.5,")
swap("{flo:1,flh:.6,flm:1,fls:.5}", "{flo:1,flh:.6,flm:1,flg:.6,fls:.5}")
swap('"fls": "With Solid Metal Liquid: how strongly the music pushes the water up. Bass counts most. At 0 it rises by itself."',
     '"flg": "With Solid Metal Liquid: a blue halo round faces, hair and skin, and faintly round the metal, that swells with the sound. The curtains sink into the dark to let it show. <b>At 0 there is no halo and the curtains are at their brightest; the pale face stays.</b>", "fls": "With Solid Metal Liquid: how strongly the music pushes the water up and swells the glow. Bass counts most. At 0 the water rises by itself and the glow stays even."')
swap("bone white with edges of deep blue and rust. <b>Faces, hair and skin are never turned to metal.", "bone white with edges of deep blue and rust. Faces, hair and skin go pale and glow. <b>They are never turned to metal.")

# shaders
i = s.index("  // the print\n  const fsFl = flHead + `")
s = s[:i] + r'''  // the pale parts: face, hair, bare skin and the neck between them; their tone, set by how bright the head is; and their
  // colours, from the look's own near-black through its blue to bone
  const flPale = `
  uniform float neck, lim; uniform vec2 fx;
  float PALE(sampler2D dep, vec2 q, float P){ if (P <= 0.0) return 0.0; vec4 d = soft(dep, q, 3.0); float k = max(ss(0.2, 0.7, d.a), ss(0.2, 0.7, d.b)), n = 0.0; vec2 e = vec2(neck / asp, 0.0);   // the neck hangs under the middle of the head, not under the ends of the hair
    for (int i = 1; i <= 10; i++) { float j = float(i) / 10.0; vec2 o = q - vec2(0.0, neck * 2.2 * j); n = max(n, ss(0.3, 0.7, min(texture2D(dep, C(o)).a, min(texture2D(dep, C(o + e)).a, texture2D(dep, C(o - e)).a))) * (1.0 - ss(0.6, 1.0, j))); }
    float sure = ss(0.36, 0.66, d.r); n = max(n * ss(0.35, 0.75, d.r), sure * (1.0 - ss(lim - 0.02, lim + 0.03, q.y)));
    // an open collar: only straight below the head, not out along the shoulders
    if (lim > 0.0 && q.y < lim + 0.16) n = max(n, sure * (1.0 - ss(lim + 0.05, lim + 0.16, q.y)) * ss(0.4, 0.8, min(min(texture2D(dep, C(q - vec2(0.0, 0.06) + e)).r, texture2D(dep, C(q - vec2(0.0, 0.06) - e)).r), min(texture2D(dep, C(q - vec2(0.0, 0.11) + e)).r, texture2D(dep, C(q - vec2(0.0, 0.11) - e)).r)))); return P * max(k, n * (1.0 - ss(0.30, 0.60, d.g))); }
  float TONE(float L){ float t = clamp((L - fx.x) / max(0.06, fx.y - fx.x), 0.0, 1.6) * 0.72; return t > 0.72 ? 0.72 + (t - 0.72) * 0.4 : t; }
  `;
  // the halo's light: small, then spread twice, near (r) and far (g)
  const fsFlG = flHead + flPale + `
  uniform sampler2D a, dep; uniform float hasDep, metal; uniform vec4 lv;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y); float r = 0.0;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 p = clamp(q + vec2(float(x), float(y)) * 2.7 * u1, 0.0, 1.0); float P = person(dep, p, hasDep), k = PALE(dep, p, P);
      r += max(TONE(lv.x + texture2D(a, p).r * 1.1 * max(0.12, lv.y - lv.x)) * k, 0.14 * metal * P * (1.0 - k)); }
    r /= 9.0; gl_FragColor = vec4(r, r, 0.0, 1.0); }`;
  const fsFlB = flHead + `
  uniform sampler2D a; uniform vec2 dir;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y), s = vec2(0.0), w = vec2(0.0);
    for (int i = -16; i <= 16; i++) { float x = float(i); vec2 g = vec2(exp(-x * x * 0.0122), exp(-x * x * 0.0102)); s += g * vec2(texture2D(a, q + dir * u1 * x * 5.0).r, texture2D(a, q + dir * u1 * x * 16.0).g); w += g; }
    gl_FragColor = vec4(s / w, 0.0, 1.0); }`;
''' + s[i:]
swap("  const fsFl = flHead + `\n  uniform sampler2D src, dep, cu, ln, mt; uniform float hasDep, amt, t, rise, top, sub, beat, metal, fr;",
     "  const fsFl = flHead + flPale + `\n  uniform sampler2D src, dep, cu, ln, mt, sm, ga; uniform float hasDep, amt, t, rise, top, sub, beat, metal, fr, glo, hum;")
swap("  float wrap(float a){ return mod(a + 3.14159, 6.28318) - 3.14159; }\n  void main(){\n    vec2 q = vec2(uv.x, 1.0 - uv.y); vec3 pic = texture2D(src, C(q)).rgb;",
     r'''  float wrap(float a){ return mod(a + 3.14159, 6.28318) - 3.14159; }
  vec3 pal(float v){ vec3 c = vec3(10.0, 10.0, 18.0) / 255.0; c = st(c, 26.0, 32.0, 50.0, 0.0, 0.14, v); c = st(c, 48.0, 66.0, 94.0, 0.14, 0.30, v); c = st(c, 84.0, 122.0, 148.0, 0.30, 0.46, v); c = st(c, 150.0, 170.0, 180.0, 0.46, 0.60, v); c = st(c, 218.0, 204.0, 196.0, 0.60, 0.74, v); return st(c, 242.0, 228.0, 218.0, 0.74, 1.0, v); }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y); vec3 pic = texture2D(src, C(q)).rgb;
    vec2 g = gl_FragCoord.xy + vec2(mod(fr * 37.0, 211.0), mod(fr * 53.0, 197.0)); float gr = hash(g) + hash(g + 17.3) + hash(g * 1.13 + 5.1) + hash(g + 41.7) - 2.0, gn = gr * 1.73;''')
swap("    float v = cw.r * 1.1 * (1.0 - 0.80 * ss(0.05, 0.8, cs.g));\n",
     "    float v = cw.r * 1.1 * (1.0 - 0.80 * ss(0.05, 0.8, cs.g));\n    v = mix(v, v * (0.45 + 0.30 * ss(0.15, 0.45, v)) - 0.11 * ss(0.6, 1.0, v), min(glo, 1.0));   // the same blue, lower, so the halo shows\n")
swap("o = mix(o, glass(gx, gr0 * 0.9), wm);\n", r'''o = mix(o, glass(gx, gr0 * 0.9), wm);
    // face, hair and skin: pale, their own drawing a little stronger
    float pk = PALE(dep, q, P);
    if (pk > 0.004) { float b = 0.0, w = 0.0; for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { vec2 e = vec2(float(x), float(y)); float c = exp(-dot(e, e) * 0.28); b += c * texture2D(sm, q + e * 12.0 * u1).r; w += c; }
      float r = max(0.12, lv.y - lv.x), f = TONE(dot(pic, vec3(0.299, 0.587, 0.114))); f = clamp(f + 0.6 * (f - TONE(lv.x + b / w * 1.1 * r)), 0.0, 1.0);
      o = mix(o, pal(clamp(f * (1.0 - 0.45 * sub) + gn * (0.016 + 0.028 * ss(0.2, 0.6, f)), 0.0, 1.0)), pk); }
''')
swap("(1.0 - max(own, face) * (1.0 - 0.8 * sub));", "(1.0 - max(max(own, face), pk) * (1.0 - 0.8 * sub));")
swap("gw = min(gw, 0.86);", "gw = min(gw, 0.86 - 0.22 * min(glo, 1.0));")
swap("* 0.32 * rise * (1.0 - hk));", "* 0.08 * rise * (1.0 - hk));\n    // the halo, in the look's own blue, on everything behind them\n    vec2 hs = texture2D(ga, q).rg; float ha = clamp((0.55 * hs.r + 0.85 * hs.g) * hum * (1.0 - 0.7 * sub) * glo, 0.0, 1.0); ha = clamp(ha + gn * 0.05 * ss(0.08, 0.40, ha), 0.0, 1.0);\n    o = mix(1.0 - (1.0 - o) * (1.0 - pal(0.14 + 0.62 * ha) * vec3(0.90, 1.02, 1.08) * min(1.0, 1.9 * ha)), o, P);")
swap("    vec2 g = gl_FragCoord.xy + vec2(mod(fr * 37.0, 211.0), mod(fr * 53.0, 197.0)); float gr = hash(g) + hash(g + 17.3) + hash(g * 1.13 + 5.1) + hash(g + 41.7) - 2.0; o += gr * 1.73 * (0.036",
     "    o += gn * (1.0 - 0.6 * pk) * (0.036")

# engine
swap("S: fsFlS, F: fsFl})", "S: fsFlS, G: fsFlG, B: fsFlB, F: fsFl})")
swap("s1: F(aw, ah), out: F(W, H)}; FL.w = W;", "s1: F(aw, ah), g0: F(Math.max(16, Math.round(90 * W / sm)), Math.max(16, Math.round(90 * H / sm))), g1: F(Math.max(16, Math.round(90 * W / sm)), Math.max(16, Math.round(90 * H / sm))), out: F(W, H)}; FL.w = W;")
swap("    go('F', B.out, {src: srcT, dep, cu: B.h.t, ln: B.l.t, mt: mt.t}, u => {",
     r'''    // the pale parts and the halo. With nobody there the room keeps its light; it changes over half a second, not in a jump
    const lv = FL.lv, rg = Math.max(0.12, lv[1] - lv[0]), lo = lv[0] + lv[2] * rg, wait = !!(CLO.old === CLO.n && !vf && !still), here = hd && BL.any ? 1 : 0;
    if (!wait) FL.here = fresh || still || FL.here == null ? here : FL.here + (here - FL.here) * (1 - Math.exp(-dt / 0.25));
    const glo = Math.min(1, P.flg == null ? 0.6 : P.flg) / 0.6 * (FL.here || 0), pale = u => { gl.uniform1f(u.neck, BL.neck); gl.uniform1f(u.lim, BL.any && BL.lim > 0 && BL.lim < 1 ? BL.lim : -1); gl.uniform2f(u.fx, lo, Math.max(lo + 0.06, FL.hf == null ? lv[0] + lv[3] * rg * 0.75 : FL.hf)); };
    const heard = hasVideo && (P.fls || 0) > 0 && (vf ? !!(FL.arr && FL.arr.length) : !!memAn);
    if (glo > 0) { go('G', B.g0, {a: B.a.t, dep}, u => { pale(u); gl.uniform1f(u.metal, met ? Math.min(1, P.flm) : 0); }); go('B', B.g1, {a: B.g0.t}, u => gl.uniform2f(u.dir, 1, 0)); go('B', B.g0, {a: B.g1.t}, u => gl.uniform2f(u.dir, 0, 1)); }
    go('F', B.out, {src: srcT, dep, cu: B.h.t, ln: B.l.t, mt: mt.t, sm: B.a.t, ga: B.g0.t}, u => { pale(u); gl.uniform1f(u.glo, glo); gl.uniform1f(u.hum, heard ? 0.80 + 0.80 * Math.min(1, beat) : 1.15);''')
swap("d = CLO.x.getImageData(0, 0, W, H).data, all = [], own = [], bk = [];", "d = CLO.x.getImageData(0, 0, W, H).data, all = [], own = [], bk = [], hf = [], nc = [];")
swap("* w + Math.floor((i % W + 0.5) * w / W)) * 4] > 160) own.push(L); else bk.push(L * 255); }",
     "* w + Math.floor((i % W + 0.5) * w / W)) * 4] > 160) own.push(L); else bk.push(L * 255); }\n    const low = H * (BL.lim > 0 && BL.lim < 1 ? BL.lim : 1);   // above the shoulders only: in a glare a jacket can pass for hair\n    for (let y = 0; y < low; y += 2) for (let x = y & 2 ? 1 : 0; x < W; x += 2) if (px[(Math.floor((y + 0.5) * h / H) * w + Math.floor((x + 0.5) * w / W)) * 4] > 150) { const k = (Math.floor((y + 0.5) * h / H) * w + Math.floor((x + 0.5) * w / W)) * 4, j = (y * W + x) * 4, L = (d[j] * 0.299 + d[j + 1] * 0.587 + d[j + 2] * 0.114) / 255; if (px[k + 3] > 150) hf.push(L); else if (px[k + 1] < 90) nc.push(L); }\n    if (hf.length < 24) hf.push(...nc);   // no head seen for sure? then whatever of them isn't clothes")
swap("    FL.lv = FL.lv.map((v, i) => v + (lv[i] - v) * k); FL.have = true;\n",
     "    // how bright the head is: it sets how the pale parts are exposed\n    if (hf.length > 8) { const v = Math.max(pc(hf, 0.62) * 0.84, pc(hf, 0.95) * 0.71); FL.hf = fresh || FL.hf == null ? v : FL.hf + (v - FL.hf) * 0.12; } else if (fresh) FL.hf = null;\n    FL.lv = FL.lv.map((v, i) => v + (lv[i] - v) * k); FL.have = true;\n")
swap("+ '|' + (P.fls || 0) + '|' + (P.bld || 0)", "+ '|' + (P.fls || 0) + '|' + (P.flg == null ? 0.6 : P.flg) + '|' + (P.bld || 0)")

# crumbs left where a lamp post was trimmed off (they were dark before, and would shine now)
swap("      const big = Math.max(...size), px = new Uint8Array(n * 4); let area = 0, cx = 0, cy = 0;\n      for (let i = 0; i < n; i++) { const o = ",
     "      const big = Math.max(...size), px = new Uint8Array(n * 4), on = new Uint8Array(n), l2 = new Int32Array(n), z2 = [0]; let area = 0, cx = 0, cy = 0, M2 = 0;\n      for (let i = 0; i < n; i++) on[i] = ")
swap("|| st[i * 4 + 1] > 0.5) ? 1 : 0; for (let c = 0; c < 4; c++) px",
     "|| st[i * 4 + 1] > 0.5) ? 1 : 0;\n      for (let s = 0; s < n; s++) if (on[s] && !l2[s]) { M2++; let a0 = 0, a1 = 1; q[0] = s; l2[s] = M2; while (a0 < a1) { const i = q[a0++], x = i % w; for (const j of [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, i - w, i + w]) if (j >= 0 && j < n && on[j] && !l2[j]) { l2[j] = M2; q[a1++] = j; } } z2.push(a1); }\n      const crumb = Math.max(...z2) * 0.006;\n      for (let i = 0; i < n; i++) { const o = on[i] && z2[l2[i]] >= crumb ? 1 : 0; for (let c = 0; c < 4; c++) px")
i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>26 Dec 2026 · Solid Metal Liquid glows</b>. Faces, hair and skin are pale now instead of dark blue, with a blue halo round them that swells with the sound. The blue, the metal and its rust edges are as they were; the curtains sink a little to let the light show. A new slider, Glow, turns the halo up or down.</li>\n" + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
