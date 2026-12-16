"""084 · Chronophotography (Film preset), with Shutter drag and Solarisation.
After Etienne-Jules Marey's plates (the user's 7303-7310): the room goes black and the moving person becomes a pale
figure; a moment is caught every 0.24 s and laid on the same plate, each exposure adding light (so overlaps go brighter
and translucent, as in his pole vault); a fresh plate every 1.44 s, at a cut, or on a seek. Albumen-print sepia (a dark
brown shed RGB 44/34/28, warm cream lights 240/226/200), the lit ground at the foot of the frame, a soft vignette,
dust and a few scratches that change with each plate.
- Shutter drag: each pose frozen sharp, as by a flash, with the open shutter's smear of the moment before (about
  0.12 s, eased) trailing behind it.
- Solarisation (Sabattier; Man Ray, Lee Miller): the tone curve folds over, so the brightest parts turn back to
  silver-grey, and a thin dark Mackie line forms wherever light meets dark, outlining every pose.
The figure: the depth model (as for Depth of field), measured against the usual depth of its own row, so a person
standing on a beach or a floor stands out from the ground plane (mocked on 7302, 130-141 s). Until the depth is ready
the picture's brightest parts stand in.
Two passes before pass 1, after Rayograph: a state pass (r: the plate, g: the plate with drag, b: the running smear;
ping-pong, read and written in its own coordinates) and the print, read and written like fsDof.
Controls (Film): Chronophotography (amount), Shutter drag, Solarisation. Preset 'Chronophotography'
{chr:1, chrd:0, chrs:0, grain:.05, gsize:.3}.

usage: python3 084-chronophotography.py in.html out.html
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


swap("      ['carl',     'Light from',         0, 1,   0.01],\n",
     "      ['carl',     'Light from',         0, 1,   0.01],\n"
     "      ['chr',      'Chronophotography',  0, 1,   0.01],\n"
     "      ['chrd',     'Shutter drag',       0, 1,   0.01],\n"
     "      ['chrs',     'Solarisation',       0, 1,   0.01],\n")
swap("car:0,carh:.3,carl:.15,", "car:0,carh:.3,carl:.15,chr:0,chrd:0,chrs:0,")
swap("    'Caravaggio':  {car:1,carh:.3,carl:.15,grain:.05,gsize:.3},",
     "    'Caravaggio':  {car:1,carh:.3,carl:.15,grain:.05,gsize:.3},\n    'Chronophotography': {chr:1,chrd:0,chrs:0,grain:.05,gsize:.3},")
swap("    Film: ['Film', 'Art Film', 'Bourgeois', 'Tintype', 'Bayard', 'Memory', 'Rayograph', 'Caravaggio'],",
     "    Film: ['Film', 'Art Film', 'Bourgeois', 'Tintype', 'Bayard', 'Memory', 'Rayograph', 'Caravaggio', 'Chronophotography'],")
swap('"rayt": "',
     '"chr": "Chronophotography, as Etienne-Jules Marey made it in the 1880s: the room goes dark and the moving person becomes a pale figure, a moment caught every quarter of a second and laid on the same plate, so a movement fans out into a row of poses. A fresh plate starts every second and a half. Albumen sepia, dust and scratches. <b>Matched to Marey\'s plates. Needs movement: someone walking, dancing or jumping across a wide shot. Uses the depth model from Depth of field: the first time it downloads (about 30 to 50 MB), then works offline, on your device.</b>", '
     '"chrd": "With Chronophotography: each pose is frozen sharp, as by a flash, with the smear of the moment before trailing behind it, as when the shutter stays open. Fast arms leave soft streaks between the poses.", '
     '"chrs": "With Chronophotography: solarised, as Man Ray and Lee Miller did it. The brightest tones turn back to silver-grey and a thin dark line forms wherever light meets dark, so every pose is outlined, like an engraving.", '
     '"rayt": "')

# ---- the passes ----
swap("  const fsDof = `",
     """  // Chronophotography. The figure: depth above the usual depth of its row (rmd: one texel per row), so a person
  // stands out from a floor or a beach; without depth, the picture's brightest parts
  const chrFig = `
  vec2 C(vec2 q){ return clamp(q, ins, 1.0 - ins); }
  float LU(vec2 q){ return dot(texture2D(src, C(q)).rgb, vec3(0.299, 0.587, 0.114)); }
  float FIG(vec2 q){ float L = LU(q);
    float k = hasDep > 0.5 ? smoothstep(0.08, 0.2, texture2D(dep, C(q)).r - texture2D(rmd, vec2(0.5, C(q).y)).r) : smoothstep(0.55, 0.85, L);
    return (0.45 + 0.55 * clamp((L - 0.08) / 0.75, 0.0, 1.0)) * k; }`;
  // the state, in its own coordinates (uv): r the plate, g the plate with drag, b the running smear. Each exposure
  // adds light to the plate (a screen: overlaps go brighter, translucent)
  const fsChrS = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, dep, rmd, st;
  uniform float hasDep, expo, reset, dk;
  uniform vec2 ins;
  ` + chrFig + `
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y);
    vec4 s = reset > 0.5 ? vec4(0.0) : texture2D(st, uv);
    float f = FIG(q);
    float drag = mix(s.b, f, dk);
    float df = max(f, 0.55 * drag);
    float pr = s.r, pg = s.g;
    if (expo > 0.5) { pr = 1.0 - (1.0 - pr) * (1.0 - 0.6 * f); pg = 1.0 - (1.0 - pg) * (1.0 - 0.6 * df); }
    gl_FragColor = vec4(pr, pg, drag, 1.0);
  }`;
  // the print: the plate with this moment on it, the lit ground, solarised if asked, toned like an albumen print.
  // Read and written like fsDof
  const fsChr = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, dep, rmd, st;
  uniform float hasDep, amt, drg, sol, seed, fr;
  uniform vec2 ins, px;
  ` + chrFig + `
  float LIVE(vec2 q, vec2 u){
    vec4 s = texture2D(st, u); float f = FIG(q);
    float a = 1.0 - (1.0 - s.r) * (1.0 - 0.6 * f);
    float b = 1.0 - (1.0 - s.g) * (1.0 - 0.6 * max(f, 0.55 * s.b));
    float v = mix(a, b, drg);
    // the ground at the foot of the frame, faintly lit (Marey's track)
    float gr = smoothstep(0.62, 0.87, q.y) * 0.25 * clamp((LU(q) - 0.2) * 1.5, 0.0, 1.0);
    return clamp(v + gr * (1.0 - v), 0.0, 1.0); }
  float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y);
    vec3 pic = texture2D(src, C(q)).rgb;
    float v = LIVE(q, uv);
    if (sol > 0.0) {
      // Sabattier: the curve folds over (the brightest turn back to silver-grey); a thin dark Mackie line where
      // light meets dark (q runs down, uv up)
      vec2 dx = vec2(px.x * 1.5, 0.0), dy = vec2(0.0, px.y * 1.5);
      float gx = LIVE(q + dx, uv + dx) - LIVE(q - dx, uv - dx), gy = LIVE(q + dy, uv - dy) - LIVE(q - dy, uv + dy);
      float r = clamp(1.9 * v * (1.0 - v) * 1.045 + 0.18 * v, 0.0, 1.0);
      float mk = clamp(length(vec2(gx, gy)) * 8.8 - 0.15, 0.0, 1.0);
      v = mix(v, r * (1.0 - 0.8 * mk), sol);
    }
    // the plate: a soft vignette, dust and a few scratches that change with each plate, a little grain
    v *= clamp(1.15 - 0.55 * (pow((q.x - 0.5) / 0.62, 2.0) + pow((q.y - 0.5) / 0.75, 2.0)), 0.0, 1.0);
    float w = step(0.9975, hash(floor(gl_FragCoord.xy / 2.0) + seed)) * (0.3 + 0.7 * hash(floor(gl_FragCoord.xy / 2.0) - seed));
    for (int i = 0; i < 4; i++) { float fi = float(i); float sx = hash(vec2(seed, fi)), sl = (hash(vec2(fi, seed)) - 0.5) * 0.08;
      w += (1.0 - smoothstep(0.0, px.x * 1.2, abs(q.x - sx - sl * q.y))) * (0.15 + 0.25 * hash(vec2(seed + fi, 3.0))); }
    v = clamp(v + 0.5 * w + (hash(gl_FragCoord.xy + vec2(fr * 7.13, fr * 3.71)) - 0.5) * 0.06 * (0.4 + v), 0.0, 1.0);
    // albumen print: a dark brown shed, warm cream lights
    vec3 D = vec3(44.0, 34.0, 28.0) / 255.0, Lc = vec3(240.0, 226.0, 200.0) / 255.0;
    vec3 col = mix(D, Lc, v) * (0.2 + 0.8 * pow(v, 0.9)) + D * 0.35;
    gl_FragColor = vec4(mix(pic, clamp(col, 0.0, 1.0), amt), 1.0);
  }`;
  const fsDof = `""")
swap("progCar = mkProg(fsCar); carFB = null;", "progCar = mkProg(fsCar); carFB = null; progChrS = mkProg(fsChrS); progChr = mkProg(fsChr); chrFB = null; chrRow = null; chrPrev = null;")
swap("[prog, progAcc, progAvg, progCopy, progMv, progDag, progLow, progDof, progRay, progCar,", "[prog, progAcc, progAvg, progCopy, progMv, progDag, progLow, progDof, progRay, progCar, progChrS, progChr,")
swap("    UCa = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr','hrd','lfrom'].forEach(n => UCa[n] = gl.getUniformLocation(progCar, n));",
     "    UCa = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr','hrd','lfrom'].forEach(n => UCa[n] = gl.getUniformLocation(progCar, n));\n"
     "    UCs = {}; ['src','dep','rmd','st','hasDep','expo','reset','dk','ins'].forEach(n => UCs[n] = gl.getUniformLocation(progChrS, n));\n"
     "    UCh = {}; ['src','dep','rmd','st','hasDep','amt','drg','sol','seed','fr','ins','px'].forEach(n => UCh[n] = gl.getUniformLocation(progChr, n));")
swap("  let progCar = null, UCa = null, carFB = null,",
     "  let progChrS = null, progChr = null, UCs = null, UCh = null, chrFB = null, chrS = null, chrCur = 0, chrW = 0, chrH = 0, chrRow = null, chrPrev = null, chrT = -1, chrEb = -1, chrPb = -1, chrSeed = 0, chrN = 0; // Chronophotography\n"
     "  let progCar = null, UCa = null, carFB = null,")

# ---- depth, redraws, the export's depth, the cut detector, the pass key ----
swap("if (DA && DA.dirty) { DA.dirty = false; if (((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }",
     "if (DA && DA.dirty) { DA.dirty = false; if (((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0 || (P.chr || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }")
swap("      const depOn = !showOrig && ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) && !!DA;   // Rayograph and Caravaggio need the depth too",
     "      const depOn = !showOrig && ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0 || (P.chr || 0) > 0) && !!DA;   // Rayograph, Caravaggio and Chronophotography need the depth too")
swap("          if ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) {\n            if (t === trimA) { DA.snap = true;",
     "          if ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0 || (P.chr || 0) > 0) {\n            if (t === trimA) { DA.snap = true;")
swap("      if (((P.pcut > 0 && P.phone > 0) || P.mem > 0) && up && hasVideo && !showOrig) {",
     "      if (((P.pcut > 0 && P.phone > 0) || P.mem > 0 || P.chr > 0) && up && hasVideo && !showOrig) {")
swap("+ '|' + (P.car || 0) + '|' + (P.carh || 0) + '|' + (P.carl || 0);",
     "+ '|' + (P.car || 0) + '|' + (P.carh || 0) + '|' + (P.carl || 0) + '|' + (P.chr || 0) + '|' + (P.chrd || 0) + '|' + (P.chrs || 0);")

# ---- run after Rayograph, before pass 1 ----
swap("""      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;
      if (vhOn) vhsLow(srcNow, accW, accH);""",
     """      if (!showOrig && (P.chr || 0) > 0) {
        // Chronophotography: the state (plate, plate with drag, smear) ping-pongs; the print replaces the frame
        if (!chrFB || chrW !== accW || chrH !== accH) { chrFB = mkFB(accW, accH); chrS = [mkFB(accW, accH), mkFB(accW, accH)]; chrW = accW; chrH = accH; chrT = -1; }
        const hd = !!(DA && DA.have && DA.tex);
        if (hd && DA.prev && DA.prev !== chrPrev) {
          // the usual depth of each row (its median), one texel per row
          chrPrev = DA.prev; const pw = DA.pw, ph = DA.ph, rm = new Uint8Array(ph), row = new Float32Array(Math.ceil(pw / 2));
          for (let y = 0; y < ph; y++) { let k = 0; for (let x = 0; x < pw; x += 2) row[k++] = DA.prev[y * pw + x]; const r = row.subarray(0, k).sort(); rm[y] = Math.round(r[k >> 1] * 255); }
          if (!chrRow) chrRow = mkTex();
          gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, chrRow); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, 1, ph, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, rm);
          gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.activeTexture(gl.TEXTURE0);
        }
        // an exposure every 0.24 s of the clip's own time; a fresh plate every 1.44 s, at a cut, on a seek or a restart
        const t = hasVideo ? (vf ? vf.t : video.currentTime) : 0, pb = Math.floor(t / 1.44), eb = Math.floor(t / 0.24);
        const reset = chrT < 0 || accFresh || t < chrT - 0.05 || pb !== chrPb || cutAge === 0;
        const expo = reset || eb !== chrEb;
        const dt = chrT < 0 ? 0 : Math.max(0, Math.min(0.25, t - chrT)), dk = reset ? 1 : 1 - Math.exp(-dt / 0.12);
        if (reset) chrSeed = (Math.abs(pb) * 7.31 + (cutAge === 0 ? 3.7 : 0)) % 97;
        chrPb = pb; chrEb = eb; chrT = t; chrN++;
        const rmdT = chrRow || srcNow;
        gl.useProgram(progChrS); gl.bindFramebuffer(gl.FRAMEBUFFER, chrS[1 - chrCur].f); gl.viewport(0, 0, accW, accH);
        gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, rmdT);
        gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, chrS[chrCur].t);
        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, hd ? DA.tex : srcNow);
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
        gl.uniform1i(UCs.src, 0); gl.uniform1i(UCs.dep, 2); gl.uniform1i(UCs.st, 3); gl.uniform1i(UCs.rmd, 4);
        gl.uniform1f(UCs.hasDep, hd && chrRow ? 1 : 0); gl.uniform1f(UCs.expo, expo ? 1 : 0); gl.uniform1f(UCs.reset, reset ? 1 : 0); gl.uniform1f(UCs.dk, dk);
        gl.uniform2f(UCs.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        chrCur = 1 - chrCur;
        gl.useProgram(progChr); gl.bindFramebuffer(gl.FRAMEBUFFER, chrFB.f); gl.viewport(0, 0, accW, accH);
        gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, chrS[chrCur].t);
        gl.activeTexture(gl.TEXTURE0);
        gl.uniform1i(UCh.src, 0); gl.uniform1i(UCh.dep, 2); gl.uniform1i(UCh.st, 3); gl.uniform1i(UCh.rmd, 4);
        gl.uniform1f(UCh.hasDep, hd && chrRow ? 1 : 0); gl.uniform1f(UCh.amt, Math.min(1, P.chr)); gl.uniform1f(UCh.drg, P.chrd || 0); gl.uniform1f(UCh.sol, P.chrs || 0);
        gl.uniform1f(UCh.seed, chrSeed); gl.uniform1f(UCh.fr, chrN % 997);
        gl.uniform2f(UCh.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH)); gl.uniform2f(UCh.px, 1 / Math.max(1, accW), 1 / Math.max(1, accH));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        srcNow = chrFB.t;
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
      }
      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;
      if (vhOn) vhsLow(srcNow, accW, accH);""")

swap("      <li><b>16 Dec 2026 · Caravaggio: lost edges</b>.",
     "      <li><b>16 Dec 2026 · Chronophotography</b>. A new Film preset after Etienne-Jules Marey's photographs of movement: the room goes dark and a moving person becomes a pale figure, caught every quarter of a second on the same plate, so a movement fans out into a row of poses, in albumen sepia with dust and scratches. Two adjustments: <b>Shutter drag</b> freezes each pose with the smear of the moment before behind it, and <b>Solarisation</b> outlines every pose in silver and dark lines, as Man Ray did. Best on someone walking, dancing or jumping across a wide shot.</li>\n"
     "      <li><b>16 Dec 2026 · Caravaggio: lost edges</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
