"""077 · Memory as a decaying daguerreotype (replaces 075's fading colour print).

The clip becomes a daguerreotype: blue-sensitive silver tones (0.08R/0.27G/0.65B), deep darks, whites up to about
0.77 with a soft bloom, sharp in the middle and softer to the edges like a Petzval lens. Long exposure (preset
lexp .35) leaves ghosts on movement, as Bayard's plates do.

Forgetting is a real plate's decay. Seven Library of Congress daguerreotypes whose sitters are nearly gone
(plates/*.jpg) are loaded once; each shot takes one plate for its tarnish and relief and another for its fine surface
(scratches, specks, wipes), flipped and placed so the face is hit least. The decay is a state that grows like
tarnish: it starts where the plate is most damaged, the picture is weakest (flat areas) and at the edges, then
spreads to its neighbours, slowly; the voice slows it. Its edge is ragged by the plate's own surface. The face
(a prior at the upper middle, plus skin colour nearby) is kept clear. Everything is carried with the picture by
block motion (the Datamosh search, on a small copy), easing back to rest.

The plate is a dented sheet of silvered metal: its relief bends the picture seen in it and catches a cold sheen
from a slowly moving light, more where the decay has grown; the relief drifts very slowly. At a cut nothing snaps:
the old plate and its decay recede over 2.5 s while the new plate starts.

Units: 6 = the state (decay, tarnish, surface, relief); 7 = the old state while it fades, else the moment kept for
deja vu. The state is 8-bit, so growth is rounded at random (unbiased) rather than lost.

usage: python3 077-dag-memory.py in.html out.html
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


# ---- preset and help ----
swap("    'Memory':      {mem:.75,memv:.7,memdj:.5,grain:.06,gsize:.2},",
     "    'Memory':      {mem:.75,memv:.7,memdj:.5,lexp:.35},")
i0 = s.index('"mem": "'); i1 = s.index('", "memv"', i0)
s = s[:i0] + ('"mem": "The picture becomes a daguerreotype and forgets each shot the longer it stays on screen. '
              'Tarnish from real decayed plates creeps in from the damaged parts and the edges and spreads slowly, '
              'while her face is kept clear; the silver bends the picture like dented metal and catches the light. '
              'A cut brings it back as the old plate fades. <b>Plates from the Library of Congress.</b> Higher forgets faster.') + s[i1:]

# ---- main shader: uniforms and helpers ----
swap("  uniform float memOn, memA, memE, memDJ, memT, memFlip, memMix; uniform sampler2D memTex, memTex2; // Memory: on, age of the shot, voice, deja vu, clip time; a moment 2-4 s back",
     "  uniform float memOn, memA, memE, memDJ, memT, memFlip, memFade; uniform sampler2D memTex, memD; // Memory: on, age of the shot, voice, deja vu, clip time; the moment kept for deja vu (or the old plate while it fades); the plate's state\n"
     "  vec2 gMemG = vec2(0.0); float gMemB = 0.0; // Memory: the slope of the plate's relief here, and how decayed it is nearby")
# helpers just before the main shader's main()
swap("""  void main(){
    // hold-to-compare, or the left of the before/after divider: the plain picture""",
     """  // Memory: the plate's state (stored flipped, like everything drawn here) and the old plate while it fades
  // the state is two halves side by side: left the decay and where the plate has been carried, right the plate itself
  uniform vec2 memRes;
  vec2 mcl(vec2 q){ q = 1.0 - abs(1.0 - abs(q)); return clamp(q, 0.5 / memRes, 1.0 - 0.5 / memRes); }
  vec4 MDL(vec2 q){ q = mcl(q); return texture2D(memD, vec2(q.x * 0.5, 1.0 - q.y)); }
  vec4 MDR(vec2 q){ q = mcl(q); return texture2D(memD, vec2(0.5 + q.x * 0.5, 1.0 - q.y)); }
  vec4 MOL(vec2 q){ q = mcl(q); return texture2D(memTex, vec2(q.x * 0.5, 1.0 - q.y)); }
  vec4 MOR(vec2 q){ q = mcl(q); return texture2D(memTex, vec2(0.5 + q.x * 0.5, 1.0 - q.y)); }
  // the plate as carried to here: decay, tarnish, surface, relief
  vec4 MD(vec2 q){ vec4 l = MDL(q); vec4 r = MDR(q + (l.gb - 0.5) * 0.12); return vec4(l.r, r.r, r.g, r.b); }
  vec4 MO(vec2 q){ vec4 l = MOL(q); vec4 r = MOR(q + (l.gb - 0.5) * 0.12); return vec4(l.r, r.r, r.g, r.b); }
  void main(){
    // hold-to-compare, or the left of the before/after divider: the plain picture""")

# ---- main shader: the bend, after the camera geometry ----
swap("""      t = 0.5 + k / vec2(asp, 1.0);
    }

    // tracking loss, studied frame by frame""",
     """      t = 0.5 + k / vec2(asp, 1.0);
    }
    // Memory: the plate is a dented sheet of silvered metal; its relief (drifting very slowly, like something
    // settling) bends the picture seen in it, more where the decay has grown
    vec2 tm0 = t;
    if (memOn > 0.5) {
      vec2 e5 = vec2(5.0 * res.y / res.x, 5.0) / 640.0;
      vec2 brd = vec2(7.0 / 360.0 * sin(memT * 0.11 + t.y * 8.0), 6.0 / 640.0 * cos(memT * 0.08 + t.x * 3.8));
      vec2 tb = t + brd;
      gMemG = vec2(MD(tb + vec2(e5.x, 0.0)).a - MD(tb - vec2(e5.x, 0.0)).a, MD(tb + vec2(0.0, e5.y)).a - MD(tb - vec2(0.0, e5.y)).a) / 10.0;
      vec2 e12 = e5 * 2.4;
      gMemB = 0.25 * (MD(t + e12).r + MD(t - e12).r + MD(t + vec2(e12.x, -e12.y)).r + MD(t + vec2(-e12.x, e12.y)).r);
      t += 160.0 * (1.5 + 7.0 * gMemB) * gMemG * vec2(res.y / res.x, 1.0) / 640.0;
    }

    // tracking loss, studied frame by frame""")

# ---- main shader: replace 075's print fading with the daguerreotype ----
i0 = s.index("    // Memory: the shot is forgotten as it goes on.")
i1 = s.index("    // black and white: film turns colour to grey with its own balance")
s = s[:i0] + """    // Memory: the picture as a daguerreotype, forgotten into the real plate's decay (state worked out per frame in fsDag)
    if (memOn > 0.5) {
      float ks = res.y / 640.0; // sizes were set on a 640-high picture
      vec3 wB = vec3(0.08, 0.27, 0.65); // the plate sees mostly blue
      vec2 mt = vec2(t.x, mix(t.y, 1.0 - t.y, memFlip));
      vec3 oldc = memDJ > 0.0 ? texture2D(memTex, mt).rgb : col;
      float L = dot(mix(col, oldc, memDJ), wB);
      // the lens: sharp in the middle, softer towards the edges
      float rr = length((t - vec2(0.5, 0.42)) * vec2(res.x / res.y, 1.0));
      float pw = pow(clamp((rr - 0.25) / 0.4, 0.0, 1.0), 1.5);
      if (pw > 0.0) L = mix(L, dot(mix(blur(t, 2.0 * ks), oldc, memDJ), wB), pw * 0.8);
      // silver tones: deep darks, whites up to about 0.77, a soft bloom round the lights
      float img = 0.03 + 0.74 * pow(clamp((L - 0.03) / 0.9, 0.0, 1.0), 1.1);
      img += clamp(0.03 + 0.74 * dot(blur(t, 5.0 * ks), wB) - 0.6, 0.0, 1.0) * 0.35;
      vec4 st = MD(tm0);
      float hi = st.b - 0.5, face = clamp(1.4 * exp(-(pow((tm0.x - 0.5) * res.x / res.y / 0.19, 2.0) + pow((tm0.y - 0.28) / 0.25, 2.0))), 0.0, 1.0);
      // the surface is there from the start, faintly; where the decay has grown, the plate's own tarnish takes over
      float m = clamp((st.r + 0.35 * hi - 0.45) / 0.25, 0.0, 1.0) * (1.0 - 0.9 * face);
      float o = img + hi * (0.35 + 0.65 * memA);
      o = mix(o, st.g * 0.85 + img * 0.15, m);
      // after a cut the old plate and its decay recede
      if (memFade > 0.0) {
        vec4 so = MO(tm0);
        float mo = clamp((so.r + 0.35 * (so.b - 0.5) - 0.45) / 0.25, 0.0, 1.0) * memFade * (1.0 - 0.9 * face);
        o = mix(o + (so.b - 0.5) * memFade * 0.5, so.g * 0.85 + img * 0.15, mo);
      }
      // the light catching the slopes of the metal, sliding slowly as the light moves
      vec2 ld = vec2(cos(memT * 0.09) * 0.7, -0.7 + 0.2 * sin(memT * 0.12));
      float sh = clamp(dot(gMemG, ld) * 160.0, 0.0, 1.0);
      o += sh * sh * (0.08 + 0.25 * gMemB);
      o = mix(o, o * 0.88 + 0.04, memDJ);
      col = vec3(clamp(o, 0.0, 1.0));
    }
""" + s[i1:]

# ---- the state pass ----
swap("  const fsAcc = `",
     """  // Memory: the plate's state, one pass per new frame. R = how far the decay has grown, G = the plate's tarnish,
  // B = its fine surface (+0.5), A = its relief; all carried with the picture by the block movement and easing back
  // to rest. The decay grows like tarnish, from damaged plate, weak picture and the edges, spreading to neighbours;
  // the face is kept clear. 8-bit, so each step is rounded at random (unbiased) instead of lost
  const fsDag = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D prv, mv, cur, plA, plB;
  uniform vec4 pa, pb;
  uniform float fresh, rate, medA, mvOn, asp, fr, relax;
  uniform vec2 sres, cres, mgrid;
  float hash(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }
  float vnoise(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y); }
  vec2 cl(vec2 q){ q = 1.0 - abs(1.0 - abs(q)); return clamp(q, 0.5 / sres, 1.0 - 0.5 / sres); }
  vec4 SL(vec2 q){ q = cl(q); return texture2D(prv, vec2(q.x * 0.5, 1.0 - q.y)); }
  vec4 SR(vec2 q){ q = cl(q); return texture2D(prv, vec2(0.5 + q.x * 0.5, 1.0 - q.y)); }
  vec3 C(vec2 q){ return texture2D(cur, vec2(q.x, 1.0 - q.y)).rgb; }
  float B(vec2 q){ return dot(C(q), vec3(0.08, 0.27, 0.65)); }
  void main(){
    bool right = uv.x >= 0.5;
    vec2 p = vec2(fract(uv.x * 2.0), uv.y);
    if (right) {
      // the shot's plate, at rest: tarnish, fine surface (+0.5), relief, damage; made once, then kept texel for texel
      if (fresh > 0.5) {
        vec4 a = texture2D(plA, pa.xy + p * pa.zw), b = texture2D(plB, pb.xy + p * pb.zw);
        gl_FragColor = vec4(a.r, clamp(0.5 + 0.6 * (a.r - a.b) + 0.6 * (b.r - b.b), 0.0, 1.0), a.g, a.a);
      } else gl_FragColor = SR(p);
      return;
    }
    if (fresh > 0.5) { gl_FragColor = vec4(0.0, 0.5, 0.5, 0.0); return; }
    // carried with the picture: what is here now came from p + m, so its plate coordinate is that one's plus m
    // the block movement, smoothed over neighbouring blocks, with small jitter ignored, so the plate moves as one
    // sheet with the picture instead of tearing into a swirl
    vec2 m = vec2(0.0);
    if (mvOn > 0.5) {
      vec2 gs = 1.0 / mgrid;
      for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) m += (texture2D(mv, vec2(p.x + float(i) * gs.x, 1.0 - p.y - float(j) * gs.y)).xy - 0.5) * 24.0 * (i == 0 && j == 0 ? 0.2 : 0.1);
      m = sign(m) * max(abs(m) - 0.35, 0.0) / cres;
    }
    vec2 q = p + m;
    vec4 s = SL(q);
    vec2 off = (s.gb - 0.5) * 0.12 + m;
    // easing back to rest: a little each frame, and every other frame the whole plate steps one notch home, together
    off *= 0.992;
    off -= sign(off) * min(abs(off), vec2(relax * 0.12 / 255.0));
    vec4 r = SR(p + off);
    // neighbours, for spreading
    vec2 px = 2.5 * sres.y / 640.0 / sres;
    float nb = 0.0;
    for (int k = 0; k < 8; k++) { float an = float(k) * 0.7854; nb += SL(q + vec2(cos(an), sin(an)) * px).r; }
    nb = 0.4 * s.r + 0.6 * nb / 8.0;
    // weak picture: little local contrast
    vec2 e = vec2(1.0 / asp, 1.0) / 640.0;
    float lc = 0.0;
    for (int k = 0; k < 4; k++) {
      vec2 z = p + vec2(k == 0 || k == 2 ? 5.0 : -5.0, k < 2 ? 5.0 : -5.0) * e;
      lc += abs(B(z) - 0.25 * (B(z + vec2(3.0, 0.0) * e) + B(z - vec2(3.0, 0.0) * e) + B(z + vec2(0.0, 3.0) * e) + B(z - vec2(0.0, 3.0) * e)));
    }
    float weak = 1.0 - clamp(lc / 4.0 / 0.02, 0.0, 1.0);
    float d = r.a;
    vec2 na = (p + off) * vec2(asp, 1.0) * 8.0;
    float ord = ((vnoise(na) + 0.55 * vnoise(na * 2.0 + 7.1) + 0.3 * vnoise(na * 4.0 + 3.3)) / 1.85 - 0.5) / 0.15;
    float edged = min(min(p.x * asp, (1.0 - p.x) * asp), min(p.y, 1.0 - p.y)) / min(asp, 1.0);
    float score = 0.9 * d + 0.6 * weak + 0.35 * ord + 1.3 * (0.2 - edged);
    // her face is kept clear: a prior at the upper middle, and skin colour near it
    vec3 c = C(p);
    float mx = max(c.r, max(c.g, c.b)), mn = min(c.r, min(c.g, c.b)), sat = mx > 0.0 ? (mx - mn) / mx : 0.0;
    float hue = mx == c.r ? mod((c.g - c.b) / max(1e-4, mx - mn), 6.0) / 6.0 : 0.5;
    float hd = min(abs(hue - 0.05), 1.0 - abs(hue - 0.05));
    float sk = exp(-hd * hd / 0.0044) * smoothstep(0.08, 0.18, sat) * (1.0 - smoothstep(0.75, 0.9, sat)) * smoothstep(0.04, 0.12, mx);
    float kp = clamp(1.4 * exp(-(pow((p.x - 0.5) * asp / 0.17, 2.0) + pow((p.y - 0.28) / 0.23, 2.0))), 0.0, 1.0);
    float wide = exp(-(pow((p.x - 0.5) * asp / 0.35, 2.0) + pow((p.y - 0.4) / 0.4, 2.0)));
    float face = max(kp, 0.6 * sk * wide);
    float sus = clamp((score - 0.35) / 1.2, 0.0, 1.0) * (1.0 - 0.95 * face);
    float dM = rate * sus * (0.05 * clamp(score - 1.3, 0.0, 1.0) + 1.1 * nb * (1.0 - s.r));
    float M = floor((s.r + dM) * 255.0 + 0.001 + hash(p * sres + vec2(fr * 1.7, fr * 0.31))) / 255.0;
    gl_FragColor = vec4(clamp(M, 0.0, 1.0), clamp(off / 0.12 + 0.5, 0.0, 1.0), 0.0);
  }`;
  const fsAcc = `""")

# ---- programs ----
swap("progCopy = mkProg(fsCopy); progMv = mkProg(fsMv);",
     "progCopy = mkProg(fsCopy); progMv = mkProg(fsMv); progDag = mkProg(fsDag); dgS = null; dgHave = false; if (dgPl) dgPl.forEach(pl => pl.tex = null);")
swap("[prog, progAcc, progAvg, progCopy, progMv, progLow,",
     "[prog, progAcc, progAvg, progCopy, progMv, progDag, progLow,")
swap("    UM = {}; ['cur','prv','sres','grid'].forEach(n => UM[n] = gl.getUniformLocation(progMv, n));",
     "    UM = {}; ['cur','prv','sres','grid'].forEach(n => UM[n] = gl.getUniformLocation(progMv, n));\n"
     "    UD = {}; ['prv','mv','cur','plA','plB','pa','pb','fresh','rate','medA','mvOn','asp','fr','relax','sres','cres','mgrid'].forEach(n => UD[n] = gl.getUniformLocation(progDag, n));")
swap("'memOn','memA','memE','memDJ','memT','memTex','memFlip','memMix','memTex2']",
     "'memOn','memA','memE','memDJ','memT','memTex','memFlip','memFade','memD','memRes']")

# ---- JS: plates, the state, its step ----
swap("  let memT0 = 0, memCur = 0, memSnapT = -99, memHave = false, memEnv = 0, memEnvT = 0, memAn = null, memBuf = null, memEnvArr = null;",
     """  let memT0 = 0, memCur = 0, memSnapT = -99, memHave = false, memEnv = 0, memEnvT = 0, memAn = null, memBuf = null, memEnvArr = null;
  // Memory's plates: seven Library of Congress daguerreotypes whose sitters are nearly gone, loaded once. Each is
  // kept as RGBA: the plate (levelled to the same silver), its tarnish (blurred wide), its detail (blurred a little),
  // and how damaged it is; plus a small damage map for placing the crop away from the face
  const DG_NAMES = ['p31c', 'p34', 'p35', 'p36', 'p39', 'p40', 'p41'];
  let progDag = null, UD = null, dgPl = null, dgReq = false, dgS = null, dgOld = null, dgSm = null, dgMvF = null;
  let dgW = 0, dgH = 0, dgSmW = 0, dgSmH = 0, dgGW = 0, dgGH = 0, dgCur = 0, dgSmCur = 0, dgHave = false, dgT0 = null, dgCutT = -99, dgLastT = 0, dgFr = 0;
  let dgA = 0, dgB = 1, dgPA = [0, 0, 1, 1], dgPB = [0, 0, 1, 1];
  function dgBlur(a, w, h, sg){
    const R = Math.max(1, Math.round(Math.sqrt(sg * sg + 0.25) - 0.5)), n = 2 * R + 1;
    let s0 = a;
    for (let it = 0; it < 3; it++) {
      const b = new Float32Array(w * h), c = new Float32Array(w * h);
      for (let y = 0; y < h; y++) {
        const o = y * w; let acc = 0;
        for (let x = -R; x <= R; x++) acc += s0[o + Math.min(w - 1, Math.max(0, x))];
        for (let x = 0; x < w; x++) { b[o + x] = acc / n; acc += s0[o + Math.min(w - 1, x + R + 1)] - s0[o + Math.max(0, x - R)]; }
      }
      for (let x = 0; x < w; x++) {
        let acc = 0;
        for (let y = -R; y <= R; y++) acc += b[Math.min(h - 1, Math.max(0, y)) * w + x];
        for (let y = 0; y < h; y++) { c[y * w + x] = acc / n; acc += b[Math.min(h - 1, y + R + 1) * w + x] - b[Math.max(0, y - R) * w + x]; }
      }
      s0 = c;
    }
    return s0;
  }
  function dgPrep(im){
    const w = im.naturalWidth, h = im.naturalHeight, cv = document.createElement('canvas'); cv.width = w; cv.height = h;
    const x = cv.getContext('2d'); x.drawImage(im, 0, 0);
    const d = x.getImageData(0, 0, w, h).data, g = new Float32Array(w * h);
    for (let i = 0; i < w * h; i++) g[i] = d[i * 4] / 255;
    const med = q => { const sm = []; for (let i = 0; i < q.length; i += 7) sm.push(q[i]); sm.sort((u, v) => u - v); return sm[sm.length >> 1]; };
    const k = Math.log(0.3) / Math.log(Math.max(0.05, med(g)));
    for (let i = 0; i < w * h; i++) g[i] = Math.pow(Math.min(1, Math.max(0, g[i])), k);
    const lo = dgBlur(g, w, h, 9.4), mid = dgBlur(g, w, h, 2.8), ml = med(lo), out = new Uint8Array(w * h * 4);
    const cl = v => Math.max(0, Math.min(255, Math.round(v * 255)));
    for (let i = 0; i < w * h; i++) { out[i * 4] = cl(g[i]); out[i * 4 + 1] = cl(lo[i]); out[i * 4 + 2] = cl(mid[i]); out[i * 4 + 3] = cl(Math.min(1, Math.abs(lo[i] - ml) / 0.12)); }
    const sw = w >> 2, sh = h >> 2, ds = new Float32Array(sw * sh);
    for (let y = 0; y < sh; y++) for (let xx = 0; xx < sw; xx++) ds[y * sw + xx] = Math.min(1, Math.abs(lo[y * 4 * w + xx * 4] - ml) / 0.12);
    return {w, h, data: out, ml, sw, sh, ds, tex: null};
  }
  function dgLoad(){
    if (dgReq) return; dgReq = true;
    Promise.all(DG_NAMES.map(n => new Promise(res => { const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = 'plates/' + n + '.jpg'; })))
      .then(ims => { if (ims.some(im => !im)) { setTimeout(() => { dgReq = false; }, 5000); return; } dgPl = ims.map(dgPrep); accFresh = true; imgDirty = true; });
  }
  function dgTex(pl){
    if (pl.tex) return pl.tex;
    const t = mkTex();
    const fl = gl.getParameter(gl.UNPACK_FLIP_Y_WEBGL), pm = gl.getParameter(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, pl.w, pl.h, 0, gl.RGBA, gl.UNSIGNED_BYTE, pl.data);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, fl); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, pm);
    pl.tex = t; return t;
  }
  function dgSize(){
    const sc = Math.min(1, 720 / Math.max(accW, accH)), w = Math.max(8, Math.round(accW * sc)), h = Math.max(8, Math.round(accH * sc));
    if (dgS && w === dgW && h === dgH) return;
    dgS = [mkFB(2 * w, h), mkFB(2 * w, h)]; dgOld = mkFB(2 * w, h); dgW = w; dgH = h;
    dgSmW = 160; dgSmH = Math.max(16, Math.round(160 * h / w)); dgSm = [mkFB(dgSmW, dgSmH), mkFB(dgSmW, dgSmH)];
    dgGW = 20; dgGH = Math.max(4, Math.round(20 * h / w)); dgMvF = mkFB(dgGW, dgGH);
    dgHave = false; dgT0 = null;
  }
  // a new shot: one plate for the tarnish and relief, another for the surface, chosen from when the shot began (so
  // preview and export match), flipped at random, the tarnish placed where it hits the face least
  function dgPick(t0){
    let sd = (Math.floor(Math.max(0, t0) * 30) * 2654435761 + 12345) % 4294967296;
    const rnd = () => { sd = (sd * 1664525 + 1013904223) % 4294967296; return sd / 4294967296; };
    dgA = Math.floor(rnd() * DG_NAMES.length); dgB = (dgA + 1 + Math.floor(rnd() * (DG_NAMES.length - 1))) % DG_NAMES.length;
    const asp = dgW / dgH;
    const place = (pl, tries) => {
      const pa = pl.w / pl.h, fx = rnd() < 0.5, fy = rnd() < 0.5; let best = null;
      for (let c = 0; c < tries; c++) {
        let v;
        if (asp < pa) { const sx = asp / pa; v = [rnd() * (1 - sx), 0, sx, 1]; } else { const sy = pa / asp; v = [0, rnd() * (1 - sy), 1, sy]; }
        if (fx) v = [v[0] + v[2], v[1], -v[2], v[3]];
        if (fy) v = [v[0], v[1] + v[3], v[2], -v[3]];
        let sm = 0, sf = 0;
        for (let j = 0; j < 12; j++) for (let i = 0; i < 12; i++) {
          const px = (i + 0.5) / 12, py = (j + 0.5) / 12, f = Math.exp(-(((px - 0.5) * asp / 0.13) ** 2 + ((py - 0.31) / 0.16) ** 2));
          const u = v[0] + px * v[2], w = v[1] + py * v[3];
          sm += f * pl.ds[Math.min(pl.sh - 1, Math.max(0, Math.floor(w * pl.sh))) * pl.sw + Math.min(pl.sw - 1, Math.max(0, Math.floor(u * pl.sw)))]; sf += f;
        }
        if (!best || sm / sf < best[0]) best = [sm / sf, v];
      }
      return best[1];
    };
    dgPA = place(dgPl[dgA], 6); dgPB = place(dgPl[dgB], 1);
  }
  // one step of the state: a small copy of the new picture, the block movement since the last one, then the pass
  function dgStep(fresh, mvOn, dt){
    const nsm = 1 - dgSmCur;
    gl.useProgram(progCopy); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform1i(UC.src, 0);
    gl.bindFramebuffer(gl.FRAMEBUFFER, dgSm[nsm].f); gl.viewport(0, 0, dgSmW, dgSmH); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    if (mvOn) {
      gl.useProgram(progMv); gl.bindFramebuffer(gl.FRAMEBUFFER, dgMvF.f); gl.viewport(0, 0, dgGW, dgGH);
      gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, dgSm[nsm].t);
      gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, dgSm[dgSmCur].t);
      gl.uniform1i(UM.cur, 2); gl.uniform1i(UM.prv, 3); gl.uniform2f(UM.sres, dgSmW, dgSmH); gl.uniform2f(UM.grid, dgGW, dgGH);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }
    dgSmCur = nsm;
    const voice = memEnv * (P.memv || 0);
    gl.useProgram(progDag); gl.bindFramebuffer(gl.FRAMEBUFFER, dgS[1 - dgCur].f); gl.viewport(0, 0, 2 * dgW, dgH);
    gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, dgS[dgCur].t);
    gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, dgMvF.t);
    gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, dgSm[dgSmCur].t);
    gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, dgTex(dgPl[dgA]));
    gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, dgTex(dgPl[dgB]));
    gl.uniform1i(UD.prv, 2); gl.uniform1i(UD.mv, 3); gl.uniform1i(UD.cur, 4); gl.uniform1i(UD.plA, 5); gl.uniform1i(UD.plB, 6);
    gl.uniform4f(UD.pa, dgPA[0], dgPA[1], dgPA[2], dgPA[3]); gl.uniform4f(UD.pb, dgPB[0], dgPB[1], dgPB[2], dgPB[3]);
    gl.uniform1f(UD.fresh, fresh ? 1 : 0); gl.uniform1f(UD.mvOn, mvOn ? 1 : 0);
    gl.uniform1f(UD.rate, dt * (1 - 0.6 * voice) * (0.4 + 0.8 * (P.mem || 0)));
    gl.uniform1f(UD.medA, dgPl[dgA].ml); gl.uniform1f(UD.asp, dgW / dgH); gl.uniform1f(UD.fr, (dgFr = (dgFr + 1) % 9973)); gl.uniform1f(UD.relax, dgFr % 2 === 0 ? 1 : 0);
    gl.uniform2f(UD.sres, dgW, dgH); gl.uniform2f(UD.cres, dgSmW, dgSmH); gl.uniform2f(UD.mgrid, dgGW, dgGH);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    dgCur = 1 - dgCur;
  }""")

# ---- per new frame: run the state ----
swap("""      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      accCur = 1 - accCur; accFresh = false;""",
     """      if (P.mem > 0 && !showOrig && accW > 0) {
        // Memory's plate: a new shot (cut, fresh start or jump) takes new plates; at a cut the old state is kept
        // to fade out. Then one step per new frame; a photo is aged at once, about 5 s worth
        dgLoad();
        if (dgPl) {
          dgSize();
          const shot = hasVideo ? memT0 : -1;
          if (accFresh || !dgHave || dgT0 !== shot) {
            if (hasVideo && dgHave && cutAge === 0) { const sp = dgOld; dgOld = dgS[dgCur]; dgS[dgCur] = sp; dgCutT = dct; } else dgCutT = -99;
            dgPick(shot); dgT0 = shot; dgLastT = dct;
            dgStep(true, false, 0); dgHave = true;
            if (!hasVideo) for (let k = 0; k < 150; k++) dgStep(false, false, 1 / 30);
          } else if (hasVideo) {
            const dt = Math.min(0.1, Math.max(0, dct - dgLastT)); dgLastT = dct;
            dgStep(false, true, dt);
          }
        }
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      accCur = 1 - accCur; accFresh = false;""")

# ---- memUniforms: units 6 and 7 ----
swap("""    const on = (P.mem || 0) > 0 && !showOrig;
    gl.uniform1f(U.memOn, on ? 1 : 0);
    if (!on) { gl.uniform1i(U.memTex, 6); gl.uniform1i(U.memTex2, 7); gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, acc[accCur].t); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, acc[accCur].t); return; }""",
     """    const on = (P.mem || 0) > 0 && !showOrig && dgHave && !!dgS;
    gl.uniform1f(U.memOn, on ? 1 : 0);
    if (!on) { gl.uniform1i(U.memD, 6); gl.uniform1i(U.memTex, 7); gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, acc[accCur].t); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, acc[accCur].t); gl.uniform1f(U.memFade, 0); return; }""")
swap("""    gl.uniform1f(U.memA, age); gl.uniform1f(U.memE, memEnv * (P.memv || 0)); gl.uniform1f(U.memDJ, dj); gl.uniform1f(U.memT, hasVideo ? tc : 0);
    // the stored moments are copies (the right way up); with none yet, the current picture (stored flipped) stands in
    const useStore = memHave && hasVideo;
    gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, useStore ? acc[4 + memCur].t : acc[accCur].t); gl.uniform1i(U.memTex, 6);
    gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, useStore ? acc[4 + (1 - memCur)].t : acc[accCur].t); gl.uniform1i(U.memTex2, 7);
    gl.uniform1f(U.memFlip, useStore ? 0 : 1); gl.uniform1f(U.memMix, useStore ? Math.min(1, Math.max(0, (tc - memSnapT) / 2)) : 0);""",
     """    // unit 6: the plate's state. Unit 7: for 2.5 s after a cut the old plate, fading; otherwise the older stored moment
    // for deja vu (a copy, the right way up; with none yet, the current picture, stored flipped, stands in)
    const fd = hasVideo ? Math.max(0, Math.min(1, 1 - (tc - dgCutT) / 2.5)) : 0;
    if (fd > 0) dj = 0;
    gl.uniform1f(U.memA, age); gl.uniform1f(U.memE, memEnv * (P.memv || 0)); gl.uniform1f(U.memDJ, dj); gl.uniform1f(U.memT, hasVideo ? tc : 0);
    gl.uniform1f(U.memFade, fd * fd * (3 - 2 * fd)); gl.uniform2f(U.memRes, dgW, dgH);
    gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, dgS[dgCur].t); gl.uniform1i(U.memD, 6);
    const useStore = memHave && hasVideo;
    gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, fd > 0 ? dgOld.t : useStore ? acc[4 + memCur].t : acc[accCur].t); gl.uniform1i(U.memTex, 7);
    gl.uniform1f(U.memFlip, useStore ? 0 : 1);""")

# ---- changelog ----
swap("      <li><b>15 Dec 2026 · Filmed TV, rebuilt</b>",
     "      <li><b>15 Dec 2026 · Memory, a decaying daguerreotype</b>. Memory is now a daguerreotype that forgets: the picture turns to silver, with ghosts where things move, and as a shot goes on, tarnish from real decayed plates (Library of Congress) creeps in slowly from the damaged parts and the edges and spreads, carried with the picture as it moves. Her face is kept clear. The plate's dented metal bends the picture and catches a slowly moving light. At a cut the old plate fades away over a couple of seconds while a new one begins. Voice holds and Déjà vu still work.</li>\n"
     "      <li><b>15 Dec 2026 · Filmed TV, rebuilt</b>")

# a photo has no new frames: switching Memory on must redo pass 1 so the plate is made
s2 = s
swap("    const pk = passKey + '|' + (showOrig ? 1 : 0);", "    const pk = passKey + '|' + (showOrig ? 1 : 0) + '|' + ((P.mem || 0) > 0 ? 1 : 0);")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
