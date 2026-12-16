"""087 · Photodynamism (Film preset), and Chronophotography's exposure scaled to the people.
From 7313 (Chronophotography on a handheld party clip, close up: six exposures of people filling the frame stacked to
white fog). The user liked the chaos, so it becomes its own preset, after the Bragaglia brothers' Fotodinamismo
futurista (1911-13), who argued against Marey's separate poses and left the shutter open:
- Photodynamism: each frame is averaged in over about a quarter of a second (moving parts turn into translucent
  streaks, whatever holds still stays solid), and over it a wake: the brightest of the last second or so, fading, so
  gestures leave long trails; the camera's own movement adds to the swirl. The footage's own tones are kept, so faces
  surface out of the blur. Silver gelatin: neutral silver-grey, deep blacks, a soft glow round the brightest, grain.
  Only people print (the pose model's person mask, as Chronophotography).
  Controls (Film): Photodynamism (amount), Wake (how long the trails last: about 0.3 s at 0, 1.4 s at 50, 2.5 s at
  100). Preset 'Photodynamism' {pdy:1, pdyw:.5, grain:.05, gsize:.3}.
- Chronophotography: each exposure adds less light the more of the frame the people fill (full strength up to a fifth
  of the frame, down to a quarter of it when they fill it), so close-ups stay readable; the current pose stays full.
Mocked on 6856 (the original of 7312/7313).

usage: python3 087-photodynamism.py in.html out.html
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


swap("      ['chrl',     'Lines',              0, 1,   0.01],\n",
     "      ['chrl',     'Lines',              0, 1,   0.01],\n"
     "      ['pdy',      'Photodynamism',      0, 1,   0.01],\n"
     "      ['pdyw',     'Wake',               0, 1,   0.01],\n")
swap("chr:0,chrd:0,chrs:0,chrl:0,", "chr:0,chrd:0,chrs:0,chrl:0,pdy:0,pdyw:.5,")
swap("    'Chronophotography': {chr:1,chrd:0,chrs:0,grain:.05,gsize:.3},",
     "    'Chronophotography': {chr:1,chrd:0,chrs:0,grain:.05,gsize:.3},\n    'Photodynamism': {pdy:1,pdyw:.5,grain:.05,gsize:.3},")
swap("'Rayograph', 'Caravaggio', 'Chronophotography'],", "'Rayograph', 'Caravaggio', 'Chronophotography', 'Photodynamism'],")
swap('"chrl": "',
     '"pdy": "Photodynamism, as the Bragaglia brothers made it in Rome in 1911 to 1913: the shutter stays open, so a gesture becomes a ghostly streak while whatever holds still stays solid, and every movement leaves a fading wake. Close, crowded, handheld clips turn into a swirl that faces surface out of. Silver gelatin greys on black; only people print. <b>Finds the people with the same small pose model as Chronophotography (about 20 MB the first time, then offline, on your device).</b>", '
     '"pdyw": "With Photodynamism: how long the trails last. Low leaves short streaks; high leaves long, slow wakes behind every gesture.", '
     '"chrl": "')

# ---- Chronophotography: exposure scaled to how much of the frame the people fill ----
swap("  uniform float hasDep, expo, reset, dk;", "  uniform float hasDep, expo, reset, dk, est;")
swap("    if (expo > 0.5) { pr = 1.0 - (1.0 - pr) * (1.0 - 0.6 * f); pg = 1.0 - (1.0 - pg) * (1.0 - 0.6 * df); }",
     "    if (expo > 0.5) { pr = 1.0 - (1.0 - pr) * (1.0 - est * f); pg = 1.0 - (1.0 - pg) * (1.0 - est * df); }")
swap("    UCs = {}; ['src','dep','rmd','st','hasDep','expo','reset','dk','ins'].forEach(",
     "    UCs = {}; ['src','dep','rmd','st','hasDep','expo','reset','dk','est','ins'].forEach(")
swap("        gl.uniform1f(UCs.hasDep, hd ? 1 : 0);",
     "        gl.uniform1f(UCs.hasDep, hd ? 1 : 0); gl.uniform1f(UCs.est, hd ? 0.6 * Math.min(1, Math.max(0.25, 0.2 / Math.max(0.001, PO.cov || 0))) : 0.6);")
swap("        if (!mk) mk = new Uint8Array(1);",
     "        if (!mk) mk = new Uint8Array(1);\n"
     "        { let sm = 0; for (let i = 0; i < mk.length; i += 3) sm += mk[i]; PO.cov = sm / (255 * Math.ceil(mk.length / 3)); }   // how much of the frame the people fill")

# ---- Photodynamism: the passes ----
swap("  const fsDof = `",
     """  // Photodynamism. The state, read where the pixel sits (q): r the open shutter (frames averaged), g the wake (the
  // brightest of the last second or so, fading). The figure: the people (the pose model's mask, bound as dep) in their
  // own tones; until it is ready, the brightest parts
  const pdFig = `
  vec2 C(vec2 q){ return clamp(q, ins, 1.0 - ins); }
  float PF(vec2 q){ float L = dot(texture2D(src, C(q)).rgb, vec3(0.299, 0.587, 0.114));
    float k = hasDep > 0.5 ? smoothstep(0.3, 0.7, texture2D(dep, C(q)).r) : smoothstep(0.55, 0.85, L);
    return (0.08 + 0.8 * pow(clamp((L - 0.05) / 0.8, 0.0, 1.0), 1.2)) * k; }`;
  const fsPdS = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, dep, st;
  uniform float hasDep, reset, ka, kg;
  uniform vec2 ins;
  ` + pdFig + `
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y);
    float f = PF(q);
    vec4 s = texture2D(st, q);
    float pd = reset > 0.5 ? f : mix(s.r, f, ka);
    float gh = reset > 0.5 ? f * 0.8 : max(s.g * kg, f * 0.8);
    gl_FragColor = vec4(pd, gh, 0.0, 1.0);
  }`;
  // the print: the open shutter with the wake over it, a soft glow round the brightest, silver gelatin. Read and
  // written like fsDof
  const fsPd = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, st;
  uniform float amt, fr;
  uniform vec2 ins, px;
  vec2 C(vec2 q){ return clamp(q, ins, 1.0 - ins); }
  float V(vec2 q){ vec4 s = texture2D(st, clamp(q, vec2(0.0), vec2(1.0))); return 1.0 - (1.0 - s.r * 0.95) * (1.0 - s.g * 0.3); }
  float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y);
    vec3 pic = texture2D(src, C(q)).rgb;
    float v = V(q), glow = 0.0;
    vec2 r = vec2(0.018, 0.018 * px.y / px.x);
    for (int i = 0; i < 8; i++) { float an = float(i) * 0.785398 + 0.3; vec2 o = vec2(cos(an), sin(an)) * r;
      glow += max(V(q + o) - 0.72, 0.0) + max(V(q + o * 2.0) - 0.72, 0.0); }
    v = clamp(v + glow / 16.0 * 0.7, 0.0, 1.0);
    v *= clamp(1.15 - 0.55 * (pow((q.x - 0.5) / 0.62, 2.0) + pow((q.y - 0.5) / 0.75, 2.0)), 0.0, 1.0);
    v = clamp(v + (hash(gl_FragCoord.xy + vec2(fr * 7.13, fr * 3.71)) - 0.5) * 0.07 * (0.35 + v), 0.0, 1.0);
    v = pow(clamp((v - 0.02) / 0.98, 0.0, 1.0), 1.12);
    vec3 col = vec3(0.97 * v + 0.035, 0.96 * v + 0.03, 0.94 * v + 0.03);   // silver gelatin
    gl_FragColor = vec4(mix(pic, clamp(col, 0.0, 1.0), amt), 1.0);
  }`;
  const fsDof = `""")
swap("progChrS = mkProg(fsChrS); progChr = mkProg(fsChr);", "progChrS = mkProg(fsChrS); progChr = mkProg(fsChr); progPdS = mkProg(fsPdS); progPd = mkProg(fsPd); pdFB = null;")
swap("progRay, progCar, progChrS, progChr,", "progRay, progCar, progChrS, progChr, progPdS, progPd,")
swap("    UCs = {}; ['src','dep','rmd','st','hasDep','expo','reset','dk','est','ins'].forEach(",
     "    UPs = {}; ['src','dep','st','hasDep','reset','ka','kg','ins'].forEach(n => UPs[n] = gl.getUniformLocation(progPdS, n));\n"
     "    UPd = {}; ['src','st','amt','fr','ins','px'].forEach(n => UPd[n] = gl.getUniformLocation(progPd, n));\n"
     "    UCs = {}; ['src','dep','rmd','st','hasDep','expo','reset','dk','est','ins'].forEach(")
swap("  let progChrS = null, progChr = null,",
     "  let progPdS = null, progPd = null, UPs = null, UPd = null, pdFB = null, pdS = null, pdCur = 0, pdW = 0, pdH = 0, pdT = -1, pdN = 0; // Photodynamism\n"
     "  let progChrS = null, progChr = null,")

# ---- the pose model runs for Photodynamism too; redraws; exports; the cut detector; the pass key ----
swap("    if (PO.dirty) { PO.dirty = false; if ((P.chr || 0) > 0 && (!hasVideo || video.paused) && !vf) changed = true; }",
     "    if (PO.dirty) { PO.dirty = false; if (((P.chr || 0) > 0 || (P.pdy || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }")
swap("          if ((P.chr || 0) > 0) { await poLoad();", "          if ((P.chr || 0) > 0 || (P.pdy || 0) > 0) { await poLoad();")
swap("      if (((P.pcut > 0 && P.phone > 0) || P.mem > 0 || P.chr > 0) && up && hasVideo && !showOrig) {",
     "      if (((P.pcut > 0 && P.phone > 0) || P.mem > 0 || P.chr > 0 || P.pdy > 0) && up && hasVideo && !showOrig) {")
swap("+ '|' + (P.chrs || 0) + '|' + (P.chrl || 0);", "+ '|' + (P.chrs || 0) + '|' + (P.chrl || 0) + '|' + (P.pdy || 0) + '|' + (P.pdyw || 0);")

swap("""      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;
      if (vhOn) vhsLow(srcNow, accW, accH);""",
     """      if (!showOrig && (P.pdy || 0) > 0) {
        // Photodynamism: the open shutter and the wake ping-pong; the print replaces the frame
        if (!pdFB || pdW !== accW || pdH !== accH) { pdFB = mkFB(accW, accH); pdS = [mkFB(accW, accH), mkFB(accW, accH)]; pdW = accW; pdH = accH; pdT = -1; }
        if (!PO.loading) poLoad();
        if (PO.lm && !vf && up && !PO.busy && performance.now() - PO.lt > 90) { PO.lt = performance.now(); poRun(up); }
        const hd = !!(PO.have && PO.tex);
        const t = hasVideo ? (vf ? vf.t : video.currentTime) : 0;
        const reset = pdT < 0 || accFresh || t < pdT - 0.05 || cutAge === 0;
        const dt = reset ? 0 : Math.max(0, Math.min(0.25, t - pdT)), tw = 0.3 + 2.2 * (P.pdyw == null ? 0.5 : P.pdyw);
        pdT = t; pdN++;
        gl.useProgram(progPdS); gl.bindFramebuffer(gl.FRAMEBUFFER, pdS[1 - pdCur].f); gl.viewport(0, 0, accW, accH);
        gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, pdS[pdCur].t);
        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, hd ? PO.tex : srcNow);
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
        gl.uniform1i(UPs.src, 0); gl.uniform1i(UPs.dep, 2); gl.uniform1i(UPs.st, 3);
        gl.uniform1f(UPs.hasDep, hd ? 1 : 0); gl.uniform1f(UPs.reset, reset ? 1 : 0);
        gl.uniform1f(UPs.ka, 1 - Math.exp(-dt / 0.25)); gl.uniform1f(UPs.kg, Math.exp(-dt / tw));
        gl.uniform2f(UPs.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        pdCur = 1 - pdCur;
        gl.useProgram(progPd); gl.bindFramebuffer(gl.FRAMEBUFFER, pdFB.f); gl.viewport(0, 0, accW, accH);
        gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, pdS[pdCur].t);
        gl.activeTexture(gl.TEXTURE0);
        gl.uniform1i(UPd.src, 0); gl.uniform1i(UPd.st, 3); gl.uniform1f(UPd.amt, Math.min(1, P.pdy)); gl.uniform1f(UPd.fr, pdN % 997);
        gl.uniform2f(UPd.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH)); gl.uniform2f(UPd.px, 1 / Math.max(1, accW), 1 / Math.max(1, accH));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        srcNow = pdFB.t;
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
      }
      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;
      if (vhOn) vhsLow(srcNow, accW, accH);""")

swap("      <li><b>16 Dec 2026 · Chronophotography: people, and Lines</b>.",
     "      <li><b>16 Dec 2026 · Photodynamism</b>. A new Film preset after the Bragaglia brothers' Futurist photographs of 1911 to 1913: the shutter stays open, so gestures become ghostly streaks and every movement leaves a fading wake, in silver greys on black; close, handheld clips turn into a swirl that faces surface out of. <b>Wake</b> sets how long the trails last. Chronophotography's close-ups no longer blow out to white: each exposure adds less light when people fill the frame.</li>\n"
     "      <li><b>16 Dec 2026 · Chronophotography: people, and Lines</b>.")
# the pose model's messages, now that two presets use it
swap("        status('Chronophotography: getting the pose model ready…');", "        status('Getting the pose model ready…');")
swap("daFetch(PO_URL, 'Chronophotography: downloading the pose model')", "daFetch(PO_URL, 'Downloading the pose model')")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
