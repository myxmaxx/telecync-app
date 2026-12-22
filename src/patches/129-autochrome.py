"""129 · Autochrome (Film preset).
After the Lumiere brothers' colour plates of 1907: potato starch dyed red-orange, green and blue-violet, a layer of it
on glass, a black and white picture behind it. Measured from three real plates (Wikimedia Commons: Egyptian dancer,
still life SLNSW, lady seated outdoor c. 1920), then retuned to seven more the user sent (7560, 7562-7567). Mocked on 7517 (autochrome.mp4); the user: "Go".
- Each pixel gets a random share of the three grain colours (clumps of about 3 px at 1080, red against green and blue
  together, as measured) and passes the light the silver lets through behind each; strong colours speckle less.
- Dark, long-toed tones, bright parts pale and faintly pink, deep brown-blacks with grain in them, soft colours muted, strong ones kept but darker, a slight glow, a
  touch of softness in movement (the slow plate), the corners a little darker.
- A fresh plate of grain every 1/15 s of the clip's own time, so nothing sits still on the picture and preview and
  export match. No AI model, nothing to download.
- Exports with it on get about three times the data, so the grain survives (files are larger).
Controls (Film): Autochrome (70 is the measured look; above it, richer and darker, towards the dancer plate) and Starch
grain (50 is as measured). Preset 'Autochrome' {aut:.7, autg:.5}. Black clothes stay nearly black (a trace of
brown).

usage: python3 129-autochrome.py in.html out.html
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


# ---- controls, defaults, preset, help ----
swap("      ['pdyw',     'Wake',               0, 1,   0.01],\n",
     "      ['pdyw',     'Wake',               0, 1,   0.01],\n"
     "      ['aut',      'Autochrome',         0, 1,   0.01],\n"
     "      ['autg',     'Starch grain',       0, 1,   0.01],\n")
swap("pdy:0,pdyw:.5,", "pdy:0,pdyw:.5,aut:0,autg:.5,")
swap("    'Photodynamism': {pdy:1,pdyw:.5,grain:.05,gsize:.3},",
     "    'Photodynamism': {pdy:1,pdyw:.5,grain:.05,gsize:.3},\n    'Autochrome':  {aut:.7,autg:.5},")
swap("'Chronophotography', 'Photodynamism'],", "'Chronophotography', 'Photodynamism', 'Autochrome'],")
swap('"pdyw": "With Photodynamism:',
     '"aut": "Autochrome, the Lumière brothers\' colour plates of 1907: a layer of potato starch dyed red-orange, green and '
     'blue-violet, with a black and white picture behind it. Soft, dark colour, pale, faintly pink highlights and deep brown-blacks; reds '
     'are the strongest colour. <b>70 is the look of the real plates; higher is richer and darker.</b>'
     '", '
     '"autg": "With Autochrome: the clumps of coloured starch. <b>50 is as strong as on the real plates.</b>", '
     '"pdyw": "With Photodynamism:')

# ---- shaders ----
swap("  const fsDof = `",
     """  // Autochrome. First the slow plate: a little of the frame before stays (read at q, where the pixel sits)
  const fsAuT = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, st;
  uniform float k;
  uniform vec2 ins;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y);
    gl_FragColor = vec4(mix(texture2D(src, clamp(q, ins, 1.0 - ins)).rgb, texture2D(st, q).rgb, k), 1.0); }`;
  // then the plate: what the silver lets through behind each colour of starch, times how much of that colour is there.
  // seed: r and g the clumps of colour, b the silver's own fine grain (0.5 + value / 8)
  const fsAut = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, st, lowT, seed;
  uniform float amt, rich, grn, gk, asp;
  uniform vec2 ins, px;
  uniform vec4 off;
  const vec3 LW = vec3(0.25, 0.67, 0.08);
  vec3 lin(vec3 c){ return pow(max(c, 0.0), vec3(2.2)); }
  vec3 S(vec2 q){ return texture2D(st, clamp(q, ins, 1.0 - ins)).rgb; }
  vec3 LO(vec2 q){ q = clamp(q, 0.01, 0.99); return max(lin(texture2D(lowT, vec2(q.x, 1.0 - q.y)).rgb) - 0.45, 0.0); }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y), d = px * 0.75;
    vec3 pic = texture2D(src, clamp(q, ins, 1.0 - ins)).rgb;
    vec3 L = lin((S(q) * 2.0 + S(q + d) + S(q - d) + S(q + vec2(d.x, -d.y)) + S(q + vec2(-d.x, d.y))) / 6.0);
    vec2 g1 = vec2(0.022, 0.022 * asp);
    L += 0.16 * (LO(q) * 2.0 + LO(q + g1) + LO(q - g1) + LO(q + vec2(g1.x, -g1.y)) + LO(q + vec2(-g1.x, g1.y))) / 6.0;
    // tones: dark, long-toed, never quite white
    float Y = max(dot(L, LW), 1e-4);
    float T = mix(0.80, 0.62, rich) * (1.0 - exp(-1.28 * pow(Y, mix(1.20, 1.36, rich)))) / 0.72196;
    L *= T / Y;
    // soft colours (skin, straw) go muted; only strong ones stay strong, and those go darker, as a pure colour comes
    // through a third of the starch
    float s0 = (max(L.r, max(L.g, L.b)) - min(L.r, min(L.g, L.b))) / max(max(L.r, max(L.g, L.b)), 0.004), st1 = smoothstep(0.55, 0.92, s0);
    float cool = smoothstep(0.0, 0.25, (max(L.g, L.b) - L.r) / max(max(L.g, L.b), 0.004));
    L = (T + (L - T) * mix(mix(0.72, 0.95, cool), 1.12, st1) * (1.0 + 0.22 * rich)) * (1.0 - 0.32 * st1);
    T *= 1.0 - 0.32 * st1;
    float m = clamp((T - 0.35) / 0.45, 0.0, 1.0) * 0.35; L = max(mix(L, vec3(T), m), 0.0);
    float mx = max(L.r, max(L.g, L.b)), mn = min(L.r, min(L.g, L.b));
    float sp = 1.0 - 0.55 * (mx - mn) / max(mx, 0.02);
    // the starch
    vec3 n = (texture2D(seed, (gl_FragCoord.xy * gk * off.zw + off.xy) / 512.0).rgb - 0.5) * 8.0;
    vec3 pl = max((1.0 + 0.40 * grn * vec3(n.r, -0.42 * n.r + 0.30 * n.g, -0.42 * n.r - 0.30 * n.g)) * (1.0 + 0.15 * grn * n.b), 0.05);
    vec3 t = clamp(mat3(1.36481, -0.09564, -0.04775, -0.17467, 1.39916, -0.26357, -0.19013, -0.30352, 1.31132) * L, 0.0, 1.2);
    vec3 c = mat3(0.74576, 0.05946, 0.03911, 0.11864, 0.75676, 0.15642, 0.13559, 0.18378, 0.80447) * (t * (1.0 + (pl - 1.0) * sp));
    vec2 v = q * 2.0 - 1.0;
    c *= mix(mix(vec3(1.07, 0.965, 0.89), vec3(1.035, 0.965, 0.955), smoothstep(0.05, 0.45, T)), vec3(1.10, 0.93, 0.76), rich) * (1.0 - 0.22 * pow(min(v.x * v.x * 0.8 + v.y * v.y * 0.9, 1.7), 1.5));
    c += vec3(0.0066, 0.0047, 0.0040) * clamp(1.0 + (pl - 1.0) * 2.2, 0.3, 2.5);
    gl_FragColor = vec4(mix(pic, pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)), amt), 1.0);
  }`;
  // the starch, made once: random numbers blurred to clumps about 3 px across (it tiles)
  function autSeed(){
    const N = 512; let a = 20071907; const rnd = () => { a = (Math.imul(a, 1664525) + 1013904223) >>> 0; return (a + 0.5) / 4294967296; };
    const field = sg => {
      const f = new Float32Array(N * N); for (let i = 0; i < f.length; i += 2) { const r = Math.sqrt(-2 * Math.log(rnd())), t = 6.283185 * rnd(); f[i] = r * Math.cos(t); f[i + 1] = r * Math.sin(t); }
      const R = Math.ceil(sg * 3), w = []; for (let k = -R; k <= R; k++) w.push(Math.exp(-0.5 * k * k / (sg * sg)));
      const pass = (g, dx, dy) => { const o = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let v = 0; for (let k = -R; k <= R; k++) v += w[k + R] * g[((y + k * dy) & 511) * N + ((x + k * dx) & 511)]; o[y * N + x] = v; } return o; };
      const o = pass(pass(f, 1, 0), 0, 1); let q = 0; for (const v of o) q += v * v; q = 1 / Math.sqrt(q / o.length); return o.map(v => v * q);
    };
    const A = field(1.15), B = field(1.15), C = field(0.55), px = new Uint8Array(N * N * 4), u = v => Math.max(0, Math.min(255, Math.round((0.5 + v / 8) * 255)));
    for (let i = 0; i < N * N; i++) { px[i * 4] = u(A[i]); px[i * 4 + 1] = u(B[i]); px[i * 4 + 2] = u(C[i]); px[i * 4 + 3] = 255; }
    return px;
  }
  const fsDof = `""")

# ---- programs ----
swap("progPd = mkProg(fsPd); pdFB = null;", "progPd = mkProg(fsPd); pdFB = null; progAuT = mkProg(fsAuT); progAut = mkProg(fsAut); autFB = null; autTex = null;")
swap("progPdS, progPd, progDofMix,", "progPdS, progPd, progAuT, progAut, progDofMix,")
swap("    UPd = {}; ['src','st',",
     "    UAt = {}; ['src','st','k','ins'].forEach(n => UAt[n] = gl.getUniformLocation(progAuT, n));\n"
     "    UAu = {}; ['src','st','lowT','seed','amt','rich','grn','gk','asp','ins','px','off'].forEach(n => UAu[n] = gl.getUniformLocation(progAut, n));\n"
     "    UPd = {}; ['src','st',")
swap("  let progPdS = null, progPd = null,",
     "  let progAuT = null, progAut = null, UAt = null, UAu = null, autFB = null, autS = null, autCur = 0, autW = 0, autH = 0, autT = -1, autTex = null, autPx = null; // Autochrome\n"
     "  let progPdS = null, progPd = null,")

# ---- drawing ----
swap("+ '|' + (P.pdyw || 0);", "+ '|' + (P.pdyw || 0) + '|' + (P.aut || 0) + '|' + (P.autg || 0);")
swap("P.chr > 0 || P.pdy > 0 || P.vcut > 0)", "P.chr > 0 || P.pdy > 0 || P.aut > 0 || P.vcut > 0)")
swap("      const vhOn = !showOrig &&",
     """      if (!showOrig && (P.aut || 0) > 0) {
        // Autochrome: the plate replaces the frame for everything after
        if (!autFB || autW !== accW || autH !== accH) { autFB = mkFB(accW, accH); autS = [mkFB(accW, accH), mkFB(accW, accH)]; autW = accW; autH = accH; autT = -1; }
        if (!autTex) {
          if (!autPx) autPx = autSeed();
          autTex = mkTex(); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 512, 512, 0, gl.RGBA, gl.UNSIGNED_BYTE, autPx);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.REPEAT);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        }
        const t = hasVideo ? (vf ? vf.t : video.currentTime) : 0, fresh = autT < 0 || accFresh || !hasVideo || t < autT - 0.05 || cutAge === 0;
        const at = Math.min(1, P.aut / 0.7), ins = [2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH)];
        gl.useProgram(progAuT); gl.bindFramebuffer(gl.FRAMEBUFFER, autS[1 - autCur].f); gl.viewport(0, 0, accW, accH);
        gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, autS[autCur].t);
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
        gl.uniform1i(UAt.src, 0); gl.uniform1i(UAt.st, 3); gl.uniform1f(UAt.k, fresh ? 0 : Math.exp(-Math.max(0.008, t - autT) / 0.024)); gl.uniform2f(UAt.ins, ins[0], ins[1]);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        autCur = 1 - autCur; autT = t;
        bokLow(srcNow, accW, accH);   // the small soft copy, for the glow
        gl.useProgram(progAut); gl.bindFramebuffer(gl.FRAMEBUFFER, autFB.f); gl.viewport(0, 0, accW, accH);
        gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, bkLow.t);
        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, autTex);
        gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, autS[autCur].t);
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
        gl.uniform1i(UAu.src, 0); gl.uniform1i(UAu.lowT, 1); gl.uniform1i(UAu.seed, 2); gl.uniform1i(UAu.st, 3);
        gl.uniform1f(UAu.amt, at); gl.uniform1f(UAu.rich, Math.max(0, (P.aut - 0.7) / 0.3)); gl.uniform1f(UAu.grn, P.autg == null ? 0.5 : P.autg);
        gl.uniform1f(UAu.gk, 1080 / Math.max(1, Math.min(accW, accH))); gl.uniform1f(UAu.asp, accW / Math.max(1, accH));
        gl.uniform2f(UAu.ins, ins[0], ins[1]); gl.uniform2f(UAu.px, 1 / Math.max(1, accW), 1 / Math.max(1, accH));
        // a fresh piece of the plate 15 times a second of the clip's own time, turned over at random
        let h = Math.imul(Math.floor(t * 15 + 0.01) + 11, 2654435761) >>> 0; h = Math.imul(h ^ (h >>> 15), 2246822519) >>> 0; h = (h ^ (h >>> 13)) >>> 0;
        gl.uniform4f(UAu.off, h & 511, (h >>> 9) & 511, h & 0x40000 ? 1 : -1, h & 0x80000 ? 1 : -1);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        srcNow = autFB.t;
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
      }
      const vhOn = !showOrig &&""")

# ---- export: the starch needs more data, or the encoder smooths it away (measured: 3.7 left of 11 at the usual rate) ----
swap("Math.round(Math.min(20e6, Math.max(3e6, W * H * fps * 0.13)));",
     "Math.round((P.aut || 0) > 0 && (P.autg || 0) > 0 ? Math.min(45e6, Math.max(8e6, W * H * fps * 0.42)) : Math.min(20e6, Math.max(3e6, W * H * fps * 0.13)));")
swap("const bps = canvas.width * canvas.height > 1.5e6 ? 12e6 : 8e6;",
     "const bps = (canvas.width * canvas.height > 1.5e6 ? 12e6 : 8e6) * ((P.aut || 0) > 0 && (P.autg || 0) > 0 ? 2.2 : 1);")

# ---- changelog ----
swap("      <li><b>22 Dec 2026 · Safer saving</b>.",
     "      <li><b>22 Dec 2026 · Autochrome</b>. A new Film preset after the Lumière brothers' colour plates of 1907, matched to ten real ones: soft colour through clumps of dyed potato starch, strong reds, pale pinkish highlights, deep brown-blacks. Two adjustments: <b>Autochrome</b> (70 is the real plates; higher is richer and darker) and <b>Starch grain</b>. Nothing to download.</li>\n"
     "      <li><b>22 Dec 2026 · Safer saving</b>.")

open(dst, 'w', encoding='utf-8').write(s)
