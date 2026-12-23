"""134 · Kasuritron (first called Bleed; the name is the user's): a new Film preset (pixel sorting; from the user's ref 7651, mocked on 7518: pixel-sort-bleed.mp4).
Behind the person every row of pixels is sorted from dark to light, within a band of tones that opens with the sound; which
rows run on changes three times a second. Here and there the sorting bleeds on to the body, most on bare skin, never on the
face or hair. Colours are the footage's own. Uses Flood's two models and its reading of the sound.

The sort runs on the graphics chip: a 512-wide index picture, RGBA = source column (2 bytes), key, run number. A bitonic
network (45 passes, every comparison the same way round) orders each row by run number, then key, then column, so every run is
sorted in place and everything outside a run stays put. Bottom half: the background (runs go on behind the person). Top half:
the person.

usage: python3 134-kasuritron.py in.html out.html   (after 133)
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


# controls, preset, help
swap("      ['aut',      'Autochrome',         0, 1,   0.01],\n",
     "      ['bld',      'Kasuritron look',    0, 1,   0.01],\n      ['bls',      'Streaks',            0, 1,   0.01],\n"
     "      ['blb',      'Bleed',              0, 1,   0.01],\n      ['blo',      'Streak sound',       0, 1,   0.01],\n"
     "      ['aut',      'Autochrome',         0, 1,   0.01],\n")
swap("flo:0,flh:.6,flm:1,fls:.5,", "flo:0,flh:.6,flm:1,fls:.5,bld:0,bls:.6,blb:.5,blo:.5,")
swap("    'Autochrome':  {aut:.7,autg:.5},\n", "    'Kasuritron':  {bld:1,bls:.6,blb:.5,blo:.5},\n    'Autochrome':  {aut:.7,autg:.5},\n")
swap("'Flood', 'Autochrome'],", "'Flood', 'Kasuritron', 'Autochrome'],")
swap('"flo": "The whole Flood look:',
     '"bld": "The whole Kasuritron look, named after kasuri, the Japanese weaving with feathered, streaky edges: behind the person, every row of pixels is put in order from dark to light, so the place runs into long streaks. The colours are your own. Here and there it bleeds on to the body, <b>never on to the face or hair. Tells people from the background with the same small model as Flood (about 17 MB the first time, then offline, on your device).</b>", '
     '"bls": "With Kasuritron: how much of the background is sorted. <b>At 60 you can still tell where you are; at 100 it dissolves into bands of colour.</b>", '
     '"blb": "With Kasuritron: how far the streaks get on to the body. Bare skin goes first, clothes only a little. At 0 the person stays whole.", '
     '"blo": "With Kasuritron: how strongly the music opens up the streaks. Bass counts most. At 0 they keep an even strength.", '
     '"flo": "The whole Flood look:')
swap("      <li>Only when you use Flood: the same MediaPipe,", "      <li>Only when you use Flood or Kasuritron: the same MediaPipe,")

# shaders (before the Autochrome ones)
swap("  // Autochrome. First the slow plate:", r'''  // Bleed. A row of N cells is sorted by its run number, then by its key. Everything is measured in the picture's own
  // directions, as in Flood; the cells are read with no smoothing
  const BLN = 512;
  const blHead = flHead + `
  const float N = ${BLN}.0;
  uniform float R;
  float by(float v){ return floor(v * 255.0 + 0.5); }
  float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y); }
  float gn(vec2 p){ return (vn(p) - 0.5) / 0.19; }
  `;
  // the background with the person taken out: filled from the sides, or from above and below where a row is all person
  const blBg = `
  uniform sampler2D src, dep, fa, fb; uniform float hasDep;
  float some(vec2 q){ if (hasDep < 0.5) return 0.0; vec2 o = u1 * 4.0; return max(max(texture2D(dep, C(q)).r, max(texture2D(dep, C(q + vec2(o.x, 0.0))).r, texture2D(dep, C(q - vec2(o.x, 0.0))).r)), max(texture2D(dep, C(q + vec2(0.0, o.y))).r, texture2D(dep, C(q - vec2(0.0, o.y))).r)); }
  vec3 back(vec2 q){ float w = ss(0.06, 0.26, some(q)); vec3 c = texture2D(src, C(q)).rgb; if (w <= 0.0) return c;
    vec4 a = texture2D(fa, q), b = texture2D(fb, q); vec3 f = mix(b.rgb / max(b.a, 0.004), a.rgb / max(a.a, 0.004), ss(0.02, 0.10, a.a)); return mix(c, f, w); }
  `;
  const fsBlA = blHead + `
  uniform sampler2D src, dep; uniform float hasDep;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y); float p = 0.0;
    if (hasDep > 0.5) for (int i = 0; i < 9; i++) p = max(p, texture2D(dep, C(q + u1 * 5.0 * vec2(mod(float(i), 3.0) - 1.0, floor(float(i) / 3.0) - 1.0))).r);
    float k = 1.0 - ss(0.04, 0.16, p); gl_FragColor = vec4(soft(src, q, 5.0).rgb * k, k); }`;
  const fsBlB = blHead + `
  uniform sampler2D a; uniform vec2 dir;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y); vec4 s = vec4(0.0); float n = 0.0;
    for (int i = -12; i <= 12; i++) { float x = float(i) / 12.0; vec2 p = q + dir * x; if (p.x < 0.0 || p.y < 0.0 || p.x > 1.0 || p.y > 1.0) continue; float w = exp(-4.0 * x * x); s += w * texture2D(a, p); n += w; }
    gl_FragColor = s / n; }`;
  // each cell: r its brightness, g what it is (background: 0 stays, 1 runs. person: 0 stays, else skin, cloth, an edge)
  const fsBlK = blHead + blBg + `
  uniform float stp, t, v, str, bleed, sd, lim; uniform vec2 band;
  float lum(vec3 c){ return dot(c, vec3(0.299, 0.587, 0.114)) * 255.0; }
  void main(){
    float top = step(R, gl_FragCoord.y); vec2 q = vec2((floor(gl_FragCoord.x) + 0.5) / N, (floor(gl_FragCoord.y - top * R) + 0.5) / R), p = q / u1;
    float jt = gn(vec2(p.x / 62.0, p.y / 3.2) + 61.0 * vec2(hash(vec2(stp, 3.0)), hash(vec2(stp, 8.0)))), g, k = 0.0;
    if (top < 0.5) {
      g = lum((back(q) * 2.0 + back(q + vec2(u1.x, 0.0)) + back(q - vec2(u1.x, 0.0))) / 4.0);
      k = (g >= band.x - 8.0 * jt - 2.0 && g <= band.y + 8.0 * jt) || jt > 0.55 - 0.9 * v + 1.6 * (1.0 - str) ? 1.0 : 0.0;
      if (str <= 0.0) k = 0.0;
    } else {
      vec3 c = soft(src, q, 0.8).rgb; g = lum(c);
      vec4 m = hasDep > 0.5 ? soft(dep, q, 2.5) : vec4(0.0); float hd = 0.0;
      if (hasDep > 0.5) for (int i = 0; i < 12; i++) { float an = 0.5236 * float(i); hd = max(hd, texture2D(dep, C(q + u1 * (mod(float(i), 2.0) < 0.5 ? 13.0 : 24.0) * vec2(cos(an), sin(an)))).a); } hd = max(hd, m.a);
      float skin = ss(0.3, 0.7, m.b), f = gn(p / vec2(200.0, 122.0) + vec2(0.07, -0.18) * t + sd) + 0.45 * gn(p / vec2(58.0, 36.0) + vec2(0.52, 0.50) * t + sd * 1.7) + 0.16 * jt;
      float in4 = hasDep > 0.5 ? min(min(texture2D(dep, C(q + vec2(u1.x * 6.0, 0.0))).r, texture2D(dep, C(q - vec2(u1.x * 6.0, 0.0))).r), min(texture2D(dep, C(q + vec2(0.0, u1.y * 6.0))).r, texture2D(dep, C(q - vec2(0.0, u1.y * 6.0))).r)) : 0.0;
      if (bleed > 0.0 && q.y > lim && in4 > 0.5 && m.g + m.b > 0.5 && hd < 0.14 && f > 1.75 - 0.75 * v - 1.75 * skin + 3.0 * (0.5 - bleed)) {
        float r1 = texture2D(src, C(q + vec2(4.0 * u1.x, 0.0))).r, r0 = texture2D(src, C(q - vec2(4.0 * u1.x, 0.0))).r;
        k = 1.0 + (m.b > 0.5 ? 1.0 : 0.0) + (abs(r1 - r0) * 255.0 > 9.0 + 25.0 * c.r ? 2.0 : 0.0); }
    }
    gl_FragColor = vec4(clamp(g / 255.0, 0.0, 1.0), k / 8.0, 0.0, 1.0);
  }`;
  // the run numbers: one more at every change along the row, added up by doubling
  const fsBlP = blHead + `
  uniform sampler2D a; uniform float sh;
  vec4 at(float x){ return texture2D(a, vec2((x + 0.5) / N, gl_FragCoord.y / (2.0 * R))); }
  void main(){ float x = floor(gl_FragCoord.x), n;
    if (sh < 0.5) n = x > 0.5 && abs(at(x).g - at(x - 1.0).g) > 0.06 ? 1.0 : 0.0;
    else n = min(255.0, by(at(x).r) + (x >= sh ? by(at(x - sh).r) : 0.0));
    gl_FragColor = vec4(n / 255.0, 0.0, 0.0, 1.0); }`;
  const fsBlI = blHead + `
  uniform sampler2D a, b;
  void main(){ vec2 p = gl_FragCoord.xy / vec2(N, 2.0 * R); vec4 k = texture2D(a, p); float x = floor(gl_FragCoord.x);
    gl_FragColor = vec4(floor(x / 256.0) / 255.0, mod(x, 256.0) / 255.0, k.g > 0.06 ? k.r : floor(x / 2.0) / 255.0, texture2D(b, p).r); }`;
  // one step of the sort: each cell meets one other; the left one keeps the smaller
  const fsBlS = blHead + `
  uniform sampler2D a; uniform float blk, mir;
  void main(){ float x = floor(gl_FragCoord.x), y = gl_FragCoord.y / (2.0 * R), i = mod(x, blk), h = blk * 0.5, o = mir > 0.5 ? x - i + (blk - 1.0 - i) : (i < h ? x + h : x - h);
    vec4 A = texture2D(a, vec2((x + 0.5) / N, y)), B = texture2D(a, vec2((o + 0.5) / N, y));
    float d = (by(A.a) - by(B.a)) * 256.0 + by(A.b) - by(B.b); if (abs(d) < 0.5) d = (by(A.r) - by(B.r)) * 256.0 + by(A.g) - by(B.g);
    gl_FragColor = (i < h) == (d < 0.0) ? A : B; }`;
  const fsBl = blHead + blBg + `
  uniform sampler2D ix; uniform float amt, hasP;
  float from(float x, float l, float y){ vec4 c = texture2D(ix, vec2((clamp(x, 0.0, N - 1.0) + 0.5) / N, (floor(y * R) + 0.5 + l * R) / (2.0 * R))); return by(c.r) * 256.0 + by(c.g); }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y); vec3 pic = texture2D(src, C(q)).rgb; float P = person(dep, q, hasDep), x = floor(q.x * N), f = q.x * N - 0.5, x0 = floor(f), w = f - x0; vec3 o = pic;
    if (P < 0.999) { float s0 = from(x, 0.0, q.y); if (abs(s0 - x) < 0.5) o = back(q); else o = mix(back(vec2((from(x0, 0.0, q.y) + 0.5) / N, q.y)), back(vec2((from(x0 + 1.0, 0.0, q.y) + 0.5) / N, q.y)), w); }
    if (P > 0.001) { vec3 h = pic; if (hasP > 0.5) { float s0 = from(x, 1.0, q.y); if (abs(s0 - x) > 0.5) h = texture2D(src, C(vec2((s0 + 0.5) / N, q.y))).rgb; } o = mix(o, h, P); }
    gl_FragColor = vec4(mix(pic, o, amt), 1.0); }`;
  // Autochrome. First the slow plate:''')

# engine
swap("  let progAuT = null, progAut = null,", r'''  // Bleed: its programs, the sorting cells and its own idea of where a shot began
  var BL = {pr: null, fb: null, w: 0, h: 0, t: -1, v: 0.5, bq: null, n: 0, any: false, lim: 1};
  const sgOn = () => (P.flo || 0) > 0 || (P.bld || 0) > 0;   // Flood and Bleed share the people models
  function blDraw(srcT, W, H){
    if (!BL.pr) {
      BL.pr = {};
      Object.entries({A: fsBlA, B: fsBlB, K: fsBlK, P: fsBlP, I: fsBlI, S: fsBlS, F: fsBl}).forEach(([k, f]) => {
        const p = mkProg(f), l = gl.getAttribLocation(p, 'p'), u = {}; gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
        for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i).name; u[a.replace('[0]', '')] = gl.getUniformLocation(p, a); }
        BL.pr[k] = {p, u};
      });
    }
    const R = H >= W ? 512 : Math.max(256, Math.round(512 * Math.min(1, H / W * 1.25)));
    if (!BL.fb || BL.w !== W || BL.h !== H) {
      if (BL.fb) Object.values(BL.fb).forEach(f => { gl.deleteFramebuffer(f.f); gl.deleteTexture(f.t); });
      const F = (w, h, near) => { const o = Object.assign(mkFB(w, h), {w, h}); if (near) { gl.bindTexture(gl.TEXTURE_2D, o.t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST); } return o; };
      const k = 160 / Math.max(W, H), aw = Math.max(16, Math.round(W * k)), ah = Math.max(16, Math.round(H * k));
      BL.fb = {a: F(aw, ah), b: F(aw, ah), c: F(aw, ah), k: F(BLN, R * 2, 1), x: F(BLN, R * 2, 1), y: F(BLN, R * 2, 1), out: F(W, H)}; BL.w = W; BL.h = H; BL.t = -1;
    }
    const t = hasVideo ? (vf ? vf.t : video.currentTime) : 0, fresh = BL.t < 0 || accFresh || t < BL.t - 0.05 || t > BL.t + 1 || cutAge === 0, dt = fresh ? 0 : Math.min(0.25, Math.max(0, t - BL.t));
    if (cutAge === 0 && !vf && CLO.rt < t - 0.02) CLO.old = CLO.n;
    BL.t = t;
    if (!CLO.have || !CLO.tex || CLO.old === CLO.n || !BL.bq) return srcT;   // until this shot's people are known nothing is sorted, so no face ever is
    const snd = P.blo == null ? 0.5 : P.blo, b = snd > 0 && hasVideo ? ((P.flo || 0) > 0 && (P.fls || 0) > 0 ? FL.b : flBeat(t, dt, snd)) : 0.35 / 1.3;
    const v = Math.min(1, 0.35 + (snd > 0 ? 2 * snd : 1) * 0.65 * Math.min(1, b)), str = (P.bls == null ? 0.6 : P.bls) / 0.6, sm = Math.min(W, H) / 720;
    const qw = Math.min(1, (0.60 + 0.40 * v) * str), Q = x => { const i = Math.max(0, Math.min(1, x)) * 20, j = Math.min(19, Math.floor(i)); return BL.bq[j] + (BL.bq[j + 1] - BL.bq[j]) * (i - j); }, all = Math.max(0, (str - 1) / 0.667), lo = Q(0.5 - qw / 2) * (1 - all) - 30 * all, hi = Q(0.5 + qw / 2) * (1 - all) + 285 * all;
    const go = (k, fb, tx, x, hh) => { const {p, u} = BL.pr[k]; gl.useProgram(p); gl.bindFramebuffer(gl.FRAMEBUFFER, fb.f); gl.viewport(0, 0, fb.w, hh || fb.h);
      Object.entries(tx).forEach(([n, T], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, T); if (u[n]) gl.uniform1i(u[n], i); });
      if (u.R) gl.uniform1f(u.R, R); if (u.u1) gl.uniform2f(u.u1, sm / W, sm / H); if (u.ins) gl.uniform2f(u.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH)); if (u.hasDep) gl.uniform1f(u.hasDep, FL.body || BL.any ? 1 : 0);
      if (x) x(u); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
    const B = BL.fb, dep = CLO.tex, two = !!BL.any && (P.blb == null ? 0.5 : P.blb) > 0, hh = two ? R * 2 : R, bgT = {src: srcT, dep, fa: B.b.t, fb: B.c.t}, stp = Math.floor(t * 3 + 0.001) % 199;
    go('A', B.a, {src: srcT, dep}); go('B', B.b, {a: B.a.t}, u => gl.uniform2f(u.dir, 0.55, 0)); go('B', B.c, {a: B.b.t}, u => gl.uniform2f(u.dir, 0, 0.5));
    go('K', B.k, bgT, u => { gl.uniform1f(u.stp, stp); gl.uniform1f(u.t, t % 600); gl.uniform1f(u.v, v); gl.uniform1f(u.str, Math.min(1, str)); gl.uniform1f(u.bleed, P.blb == null ? 0.5 : P.blb); gl.uniform1f(u.sd, (Math.floor(BL.n) % 40) * 5.3); gl.uniform1f(u.lim, BL.lim); gl.uniform2f(u.band, lo, hi); }, hh);
    let a = B.x, c = B.y; const step = (k, tx, x) => { go(k, c, tx, x, hh); const q = a; a = c; c = q; };
    step('P', {a: B.k.t}, u => gl.uniform1f(u.sh, 0)); for (let s = 1; s < BLN; s *= 2) step('P', {a: a.t}, u => gl.uniform1f(u.sh, s));
    step('I', {a: B.k.t, b: a.t});
    for (let k = 2; k <= BLN; k *= 2) for (let j = k; j >= 2; j /= 2) step('S', {a: a.t}, u => { gl.uniform1f(u.blk, j); gl.uniform1f(u.mir, j === k ? 1 : 0); });
    if (fresh) BL.n += 1;
    go('F', B.out, {...bgT, ix: a.t}, u => { gl.uniform1f(u.amt, Math.min(1, P.bld)); gl.uniform1f(u.hasP, two ? 1 : 0); });
    return B.out.t;
  }
  let progAuT = null, progAut = null,''')
swap("FL.pr = null; FL.fb = null;", "BL.pr = null; BL.fb = null; BL.t = -1; FL.pr = null; FL.fb = null;")
# the background's own range of brightness, in twenty steps, for the band that is sorted
swap("d = CLO.x.getImageData(0, 0, W, H).data, all = [], own = [];", "d = CLO.x.getImageData(0, 0, W, H).data, all = [], own = [], bk = [];")
swap("* w + Math.floor((i % W + 0.5) * w / W)) * 4] > 160) own.push(L); }",
     "* w + Math.floor((i % W + 0.5) * w / W)) * 4] > 160) own.push(L); else bk.push(L * 255); }\n"
     "    BL.any = own.length > 3; { const a = (bk.length > 40 ? bk : all.map(v => v * 255)).sort((x, y) => x - y), n = Array.from({length: 21}, (_, i) => a[Math.min(a.length - 1, Math.round(i / 20 * (a.length - 1)))]); BL.bq = fresh || !BL.bq ? n : BL.bq.map((v, i) => v + (n[i] - v) * 0.2); }")
swap("function flBeat(t, dt){\n    if (!((P.fls || 0) > 0) || !hasVideo) return 0;", "function flBeat(t, dt, snd = P.fls || 0){\n    if (!(snd > 0) || !hasVideo) return 0;")
swap("      if (!showOrig && (P.flo || 0) > 0) {\n        // Flood: the print replaces the frame. Its models", "      if (!showOrig && sgOn()) {\n        // Flood and Bleed: the print replaces the frame. Their models")
swap("        srcNow = flDraw(srcNow, accW, accH, calm);", "        if ((P.flo || 0) > 0) srcNow = flDraw(srcNow, accW, accH, calm);\n        if ((P.bld || 0) > 0) srcNow = blDraw(srcNow, accW, accH);")
swap("if (CLO.dirty) { CLO.dirty = false; if ((P.flo || 0) > 0 &&", "if (CLO.dirty) { CLO.dirty = false; if (sgOn() &&")
swap("P.chr > 0 || P.flo > 0 || P.aut > 0 ||", "P.chr > 0 || P.flo > 0 || P.bld > 0 || P.aut > 0 ||")
swap("    if ((P.flo || 0) > 0) { if (!CLO.ready) await sgLoad(); sgRun(up, 0, true); }", "    if (sgOn()) { if (!CLO.ready) await sgLoad(); sgRun(up, 0, true); }")
swap("          if ((P.flo || 0) > 0) { if (!CLO.ready && !CLO.failed) await sgLoad();", "          if (sgOn()) { if (!CLO.ready && !CLO.failed) await sgLoad();")
swap("+ '|' + (P.fls || 0)", "+ '|' + (P.fls || 0) + '|' + (P.bld || 0) + '|' + (P.bls || 0) + '|' + (P.blb || 0) + '|' + (P.blo || 0)")
swap("Math.round((P.flo || 0) > 0 || (P.aut || 0) > 0", "Math.round(sgOn() || (P.aut || 0) > 0")
swap("((P.flo || 0) > 0 || (P.aut || 0) > 0 && (P.autg || 0) > 0 ? 2.2 : 1)", "(sgOn() || (P.aut || 0) > 0 && (P.autg || 0) > 0 ? 2.2 : 1)")
swap("if ((P.flo || 0) > 0 && (P.fls || 0) > 0 && at &&", "if (((P.flo || 0) > 0 && (P.fls || 0) > 0 || (P.bld || 0) > 0 && (P.blo || 0) > 0) && at &&")

# the people, for Bleed on its own (Flood's stay as they were): where the first model is sure of itself, what only the second
# one calls a person above the shoulders (a tree behind the hair) is left out; where it isn't (glare), the second one looks at
# a copy with the haze taken out. And a line under the head, above which nothing on the person is ever sorted
swap("      if (CLO.b) { const g = turned(CLO.b, CLO.q,", """      const alone = (P.bld || 0) > 0 && !((P.flo || 0) > 0), su = alone ? sure(M) : 1, trust = su > 0.9;
      if (CLO.b && alone && !trust) blClear(W, H);
      if (CLO.b) { const g = turned(CLO.b, CLO.q,""")
swap("g = G ? G[i] : 0, p = Math.max(1 - bg, g),", "g = G ? G[i] : 0, gs = alone && trust && (sy < 0 || y / h < sy) ? g * Math.min(1, Math.max(0, (0.75 - bg) / 0.35)) : g, p = Math.max(1 - bg, gs),")
swap("      if (!CLO.tex) CLO.tex = mkTex();\n      gl.activeTexture(gl.TEXTURE5);", """      { let y0 = -1, ha2 = 0; for (let i = 0; i < n; i++) { if (y0 < 0 && px[i * 4] > 127) y0 = (i / w | 0) / h; if (px[i * 4 + 3] > 127) ha2++; }
        BL.lim = sy >= 0 && y0 >= 0 ? y0 + 0.65 * Math.max(0, sy - y0) : ha2 > n * 0.002 ? 0 : 1; }
      if (!CLO.tex) CLO.tex = mkTex();
      gl.activeTexture(gl.TEXTURE5);""")
swap("  // the light levels: the whole picture's, and", """  // Bleed, in glare: the small copy the models look at, with its local brightness and contrast evened out
  function blClear(W, H){
    const im = CLO.x.getImageData(0, 0, W, H), d = im.data, S = 14, gw = Math.ceil(W / S), gh = Math.ceil(H / S), g = new Float32Array(gw * gh * 5); let all = 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, j = ((y / S | 0) * gw + (x / S | 0)) * 5; let q = 0; for (let c = 0; c < 3; c++) { const v = d[i + c]; g[j + c] += v; q += v * v / 3; all += v / 3; } g[j + 3] += q; g[j + 4]++; }
    all /= W * H; const b = new Float32Array(gw * gh * 5);
    for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) { const X = Math.max(0, Math.min(gw - 1, x + u)), Y = Math.max(0, Math.min(gh - 1, y + v)), w = (2 - Math.abs(u)) * (2 - Math.abs(v)); for (let c = 0; c < 5; c++) b[(y * gw + x) * 5 + c] += w * g[(Y * gw + X) * 5 + c]; }
    for (let i = 0; i < gw * gh; i++) { const j = i * 5, n = b[j + 4]; let m = 0; for (let c = 0; c < 3; c++) { b[j + c] /= n; m += b[j + c] * b[j + c] / 3; } b[j + 3] = Math.sqrt(Math.max(0, b[j + 3] / n - m)); }
    const A = [0, 0, 0, 0];
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const fx = Math.max(0, Math.min(gw - 1.001, (x + 0.5) / S - 0.5)), fy = Math.max(0, Math.min(gh - 1.001, (y + 0.5) / S - 0.5)), x0 = fx | 0, y0 = fy | 0, a = fx - x0, e = fy - y0, x1 = Math.min(gw - 1, x0 + 1), y1 = Math.min(gh - 1, y0 + 1);
      for (let c = 0; c < 4; c++) A[c] = (b[(y0 * gw + x0) * 5 + c] * (1 - a) + b[(y0 * gw + x1) * 5 + c] * a) * (1 - e) + (b[(y1 * gw + x0) * 5 + c] * (1 - a) + b[(y1 * gw + x1) * 5 + c] * a) * e;
      const i = (y * W + x) * 4, k = 38 / Math.max(9, A[3]); for (let c = 0; c < 3; c++) d[i + c] = 118 + (d[i + c] - A[c] * 0.75 - all * 0.25) * k; }
    CLO.x.putImageData(im, 0, 0); CLO.hz = true;
  }
  // the light levels: the whole picture's, and""")
# the light levels are read from the same small copy, so it is drawn afresh after the haze was taken out of it
swap("      flLight(px, w, h, !same);", "      if (CLO.hz) { CLO.x.drawImage(img, 0, 0, W, H); CLO.hz = false; }\n      flLight(px, w, h, !same);")

# changelog
swap("      <li><b>23 Dec 2026 · Flood: fast cuts and plain walls</b>.",
     "      <li><b>24 Dec 2026 · Kasuritron</b>. A new Film preset: behind the person, every row of pixels is put in order from dark to light, so the place runs into long streaks that jump three times a second and open up with the music. The colours are your own. Here and there it bleeds on to the body, bare skin first; faces and hair are left alone. <b>Streaks</b> sets how much of the background goes, <b>Bleed</b> how far it gets on to the body, <b>Streak sound</b> how hard the music pushes.</li>\n"
     "      <li><b>23 Dec 2026 · Flood: fast cuts and plain walls</b>.")
open(dst, 'w', encoding='utf-8').write(s)
