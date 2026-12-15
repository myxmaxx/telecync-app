"""082 · Caravaggio (Film preset).

Tenebrism, matched to six paintings (David with the Head of Goliath, Judith Beheading Holofernes, Saint Jerome Writing,
Narcissus, The Calling of Saint Matthew, The Taking of Christ). The depth model (as for Depth of field and Rayograph)
gives the shape of the scene: one light, high on the left, falls on whatever faces it; the line between light and
shadow is soft (Judith: ~15% of a face, the shadow side about half as bright, a warm brown RGB 90/58/34) or hard
(David: ~3%, the shadow side deeper, 61/32/14); the light fades as it travels across the figure; everything behind the
subject (the depth split by Otsu, as in Rayograph) falls into near-black (RGB ~12/9/10, as Jerome and Narcissus), with
a faint glow gathering in the dark beside the figure on the light's side (Jerome's wall, Narcissus between his arms).
Lit skin is graded towards Judith's 213/157/100, shadows towards her warm brown; greens and blues are held down.

Controls (Film): Caravaggio (amount), Hard light (0 Judith's soft light .. 1 David's hard light), Light from (swings
the lamp from the left, over the top, to the right). Preset 'Caravaggio' {car:1, carh:.3, carl:.15, grain:.05,
gsize:.3}. A pass of its own before pass 1, written like Depth of field's. It starts the depth model; without depth
(still loading) the picture's brightness stands in.

usage: python3 082-caravaggio.py in.html out.html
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


swap("      ['rayt',     'Translucency',       0, 1,   0.01],\n",
     "      ['rayt',     'Translucency',       0, 1,   0.01],\n"
     "      ['car',      'Caravaggio',         0, 1,   0.01],\n"
     "      ['carh',     'Hard light',         0, 1,   0.01],\n"
     "      ['carl',     'Light from',         0, 1,   0.01],\n")
swap("ray:0,rayt:.5,", "ray:0,rayt:.5,car:0,carh:.3,carl:.15,")
swap("    'Rayograph':   {ray:1,rayt:.5,grain:.06,gsize:.3},",
     "    'Rayograph':   {ray:1,rayt:.5,grain:.06,gsize:.3},\n    'Caravaggio':  {car:1,carh:.3,carl:.15,grain:.05,gsize:.3},")
swap("    Film: ['Film', 'Art Film', 'Bourgeois', 'Tintype', 'Bayard', 'Memory', 'Rayograph'],",
     "    Film: ['Film', 'Art Film', 'Bourgeois', 'Tintype', 'Bayard', 'Memory', 'Rayograph', 'Caravaggio'],")
swap('"rayt": "',
     '"car": "Lit like a Caravaggio: one light from high on the left falls on whatever faces it, and everything behind the person sinks into near-black, with a faint glow in the dark beside them. Warm golden skin, warm brown shadows, greens and blues held down. <b>Matched to six of his paintings. Uses the depth model from Depth of field: the first time it downloads (about 30 to 50 MB), then works offline, on your device.</b> Works best on clips that are not already harshly lit.", '
     '"carh": "With Caravaggio: how hard the light is. Low is soft, as on Judith\'s face, with a gentle edge and a lighter shadow side; high is hard, as on David, with a sharp edge and a deep shadow side.", '
     '"carl": "With Caravaggio: where the light comes from. Low is from the left, the middle from above, high from the right. Swing it until the face turns into the light.", '
     '"rayt": "')

# ---- the pass ----
swap("  const fsDof = `",
     """  // Caravaggio: one light on the shape the depth gives (1 = near). Read and written like fsDof, so pass 1 reads the
  // result exactly as it reads the frame. Sizes in units of the picture's width (asp = width / height)
  const fsCar = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, dep;
  uniform float foc, asp, hasDep, amt, thr, hrd, lfrom;
  uniform vec2 ins;
  vec2 C(vec2 q){ return clamp(q, ins, 1.0 - ins); }
  float L(vec2 q){ return dot(texture2D(src, C(q)).rgb, vec3(0.299, 0.587, 0.114)); }
  float D(vec2 q){ return hasDep > 0.5 ? texture2D(dep, C(q)).r : mix(0.25, 0.95, L(q)); }
  // the depth smoothed (a broad shape: its fine detail is noise, the picture keeps its own features)
  // (13 taps over ~4% of the width: the depth arrives in coarse 8-bit steps, which would print as blocks)
  // The samples are turned and spaced differently for each pixel: slopes taken from a stretched texture jump at every
  // texel edge, which would print the depth's grid on the face; turned per pixel, that becomes fine noise
  float jr = 0.0, ja = 0.0;
  float DS(vec2 q){ vec2 e = vec2(0.02, 0.02 * asp) * (0.85 + 0.3 * jr); float s = D(q) * 0.2;
    for (int i = 0; i < 6; i++) { float an = float(i) * 1.0472 + ja; vec2 o = vec2(cos(an), sin(an)) * e; s += D(q + o) * 0.08 + D(q + o * 2.0 + vec2(o.y, -o.x) * 0.6) * 0.053; }
    return s; }
  vec3 rgb2hsv(vec3 c){ vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0); vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
    vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r)); float d = q.x - min(q.w, q.y); return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + 1e-10)), d / (q.x + 1e-10), q.x); }
  vec3 hsv2rgb(vec3 c){ vec3 p = abs(fract(c.xxx + vec3(1.0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0); return c.z * mix(vec3(1.0), clamp(p - 1.0, 0.0, 1.0), c.y); }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y);
    vec3 pic = texture2D(src, C(q)).rgb;
    ja = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
    jr = fract(52.9829189 * fract(dot(gl_FragCoord.xy + vec2(31.0, 7.0), vec2(0.06711056, 0.00583715))));
    // the shape: slopes of the smoothed depth (a jump at an object's edge is rolled off, not a cliff)
    vec2 e = vec2(0.03, 0.03 * asp);
    float z = DS(q);
    float gx = 0.28 * (DS(q + vec2(e.x, 0.0)) - DS(q - vec2(e.x, 0.0))) / (2.0 * e.x);
    float gy = 0.28 * (DS(q + vec2(0.0, e.y)) - DS(q - vec2(0.0, e.y))) / (2.0 * e.y) / asp;
    float gm = length(vec2(gx, gy)); float kk = 1.0 / (1.0 + gm * gm / 0.49); gx *= kk; gy *= kk;
    vec3 n = normalize(vec3(-gx, -gy, 1.0));
    // the lamp: Light from swings it from the left, over the top, to the right
    float a = 3.14159 * (1.0 + lfrom);
    vec3 lp = vec3(0.5 + 0.95 * cos(a), 0.25 + 0.4 * sin(a), 0.9);
    vec3 d = lp - vec3(q.x, q.y / asp * 0.0 + q.y, z * 0.6);
    float dl = length(d);
    float lam = clamp(dot(n, d) / dl, 0.0, 1.0);
    // soft (Judith) to hard (David): where the light gives way, how sharply, and how dark the shadow side stays
    float st = mix(0.40, 0.45, hrd), wd = mix(0.16, 0.06, hrd), fill = mix(0.36, 0.20, hrd);
    float hs = smoothstep(st, st + wd, lam);
    float sh = (0.12 * lam + 0.88 * hs) * (5.6 / (1.0 + 2.2 * dl * dl));
    sh = fill + (1.0 - fill) * sh;
    // what is behind the subject sinks to black
    float keep = smoothstep(thr - 0.12, thr + 0.06, D(q));
    // the surface colour: half the picture as it is, half with its own lighting flattened
    float lb = 0.0; vec2 r7 = vec2(0.07, 0.07 * asp);
    for (int i = 0; i < 8; i++) { float an = float(i) * 0.785398; lb += L(q + vec2(cos(an), sin(an)) * r7); }
    lb = (lb + L(q)) / 9.0;
    vec3 alb = 0.5 * pic + 0.5 * pic / (lb + 0.2) * 0.62;
    // greens and blues held down, everything a little less saturated
    vec3 h = rgb2hsv(clamp(alb, 0.0, 1.0));
    float cool = clamp(1.0 - abs(mod(h.x * 360.0 - 160.0 + 180.0, 360.0) - 180.0) / 80.0, 0.0, 1.0);
    h.y *= (1.0 - 0.65 * cool) * 0.85;
    alb = hsv2rgb(h) * max(1.0, max(alb.r, max(alb.g, alb.b)));
    // graded: the shadow side towards Judith's warm brown, the lit side towards her golden skin
    float lit = clamp(sh / 1.2, 0.0, 1.0);
    vec3 tint = mix(vec3(1.3, 0.82, 0.42), vec3(1.1, 1.04, 0.88), lit);
    vec3 col = alb * sh * keep * 1.05 * tint;
    // the dark is not flat: a faint glow gathers beside the figure on the light's side
    float near = 0.0; vec2 r1 = vec2(0.12, 0.12 * asp);
    for (int i = 0; i < 8; i++) { float an = float(i) * 0.785398 + 0.39; near += smoothstep(thr - 0.12, thr + 0.06, D(q + vec2(cos(an), sin(an)) * r1)) + smoothstep(thr - 0.12, thr + 0.06, D(q + vec2(cos(an), sin(an)) * r1 * 2.0)); }
    near /= 16.0;
    float side = clamp(1.2 - 1.2 * (q.x - (lp.x + 0.45) * 0.5) + 0.3 * (1.0 - q.y), 0.0, 1.0);
    col += (1.0 - keep) * near * side * 0.07 * vec3(1.15, 0.9, 0.8);
    // tone: near-black floor (Jerome, Narcissus), a cream ceiling, a shoulder
    vec3 l = col / (1.0 + 0.35 * col);
    l = pow(clamp(l, 0.0, 1.0), vec3(1.15));
    vec3 fl = vec3(12.0, 9.0, 10.0) / 255.0, ce = vec3(240.0, 223.0, 200.0) / 255.0;
    vec3 o = fl + l * (ce - fl) / 0.75;
    gl_FragColor = vec4(mix(pic, clamp(o, 0.0, 1.0), amt), 1.0);
  }`;
  const fsDof = `""")
swap("progRay = mkProg(fsRay); rayFB = null;", "progRay = mkProg(fsRay); rayFB = null; progCar = mkProg(fsCar); carFB = null;")
swap("[prog, progAcc, progAvg, progCopy, progMv, progDag, progLow, progDof, progRay,", "[prog, progAcc, progAvg, progCopy, progMv, progDag, progLow, progDof, progRay, progCar,")
swap("    URy = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr','tra'].forEach(n => URy[n] = gl.getUniformLocation(progRay, n));",
     "    URy = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr','tra'].forEach(n => URy[n] = gl.getUniformLocation(progRay, n));\n"
     "    UCa = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr','hrd','lfrom'].forEach(n => UCa[n] = gl.getUniformLocation(progCar, n));")
swap("  let progRay = null, URy = null, rayFB = null, rayW = 0, rayH = 0, raySS = null, rayThr = null; // Rayograph",
     "  let progRay = null, URy = null, rayFB = null, rayW = 0, rayH = 0, raySS = null, rayThr = null; // Rayograph\n"
     "  let progCar = null, UCa = null, carFB = null, carW = 0, carH = 0, carSS = null, carThr = null; // Caravaggio")

# ---- the depth model runs for Caravaggio too; redraws and the export's depth ----
swap("if (DA && DA.dirty) { DA.dirty = false; if (((P.tdof || 0) > 0 || (P.ray || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }",
     "if (DA && DA.dirty) { DA.dirty = false; if (((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }")
swap("      const depOn = !showOrig && ((P.tdof || 0) > 0 || (P.ray || 0) > 0) && !!DA;   // Rayograph needs the depth too",
     "      const depOn = !showOrig && ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) && !!DA;   // Rayograph and Caravaggio need the depth too")
swap("          if ((P.tdof || 0) > 0 || (P.ray || 0) > 0) {\n            if (t === trimA) { DA.snap = true;",
     "          if ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) {\n            if (t === trimA) { DA.snap = true;")
swap("+ '|' + (P.ray || 0) + '|' + (P.rayt || 0);", "+ '|' + (P.ray || 0) + '|' + (P.rayt || 0) + '|' + (P.car || 0) + '|' + (P.carh || 0) + '|' + (P.carl || 0);")

# ---- run the pass after Depth of field, before Rayograph and pass 1 ----
swap("""      if (!showOrig && (P.ray || 0) > 0) {
        // Rayograph: the print replaces the frame for everything after (mixed by the control)""",
     """      if (!showOrig && (P.car || 0) > 0) {
        // Caravaggio: the relit frame replaces the frame for everything after (mixed by the control)
        if (!carFB || carW !== accW || carH !== accH) { carFB = mkFB(accW, accH); carW = accW; carH = accH; }
        const hd = !!(DA && DA.have && DA.tex);
        if (hd && DA.ss && DA.ss !== carSS) { carSS = DA.ss; const o = Math.min(0.8, Math.max(0.2, rayOtsu(DA.ss)));
          carThr = (carThr == null || accFresh || vf) ? o : carThr * 0.75 + o * 0.25; }
        const foc = hd ? Math.max(0.5, DA.focus) : 0.86, thr = hd && carThr != null ? Math.min(carThr, foc - 0.12) : 0.48;
        gl.useProgram(progCar); gl.bindFramebuffer(gl.FRAMEBUFFER, carFB.f); gl.viewport(0, 0, accW, accH);
        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, hd ? DA.tex : srcNow);
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
        gl.uniform1i(UCa.src, 0); gl.uniform1i(UCa.dep, 2); gl.uniform1f(UCa.hasDep, hd ? 1 : 0);
        gl.uniform1f(UCa.foc, foc); gl.uniform1f(UCa.thr, thr); gl.uniform1f(UCa.asp, accW / Math.max(1, accH));
        gl.uniform1f(UCa.amt, Math.min(1, P.car)); gl.uniform1f(UCa.hrd, P.carh == null ? 0.3 : P.carh); gl.uniform1f(UCa.lfrom, P.carl == null ? 0.15 : P.carl);
        gl.uniform2f(UCa.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        srcNow = carFB.t;
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
      }
      if (!showOrig && (P.ray || 0) > 0) {
        // Rayograph: the print replaces the frame for everything after (mixed by the control)""")

swap("      <li><b>15 Dec 2026 · Rayograph: Translucency</b>.",
     "      <li><b>16 Dec 2026 · Caravaggio</b>. A new Film preset, matched to six of his paintings. One light from high on the left falls on whatever faces it, and everything behind the person sinks into near-black, with a faint glow in the dark beside them; skin turns golden and shadows a warm brown. <b>Hard light</b> goes from Judith's soft light to David's hard one, and <b>Light from</b> swings the lamp from the left, over the top, to the right. It uses the depth model from Depth of field.</li>\n"
     "      <li><b>15 Dec 2026 · Rayograph: Translucency</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
