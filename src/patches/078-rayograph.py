"""078 · Rayograph (Film preset).

A photogram, as Man Ray and Moholy-Nagy made them: the subject is laid on the paper and lit from overhead; where it
stops the light the paper stays cream, everywhere else prints a warm brown-black. The depth model (the one Depth of
field uses) decides how sharp each part is: the nearest parts touch the paper and print crisp, the further from the
paper, the softer the edge. Nearly solid, with a faint trace of features; brighter in the middle of each shape and
greyer towards its edges. Toned from a real photogram (7245): brown-black RGB 20/18/16 to cream 206/193/168, the
ground greyer towards one corner. Without depth (still loading, or unavailable) the picture's brightness stands in.

A pass of its own before pass 1, written the right way up like Depth of field's, so everything after it works on the
print. Control: Film > Rayograph. Preset 'Rayograph' {ray:1, grain:.06, gsize:.3}. It starts the depth model.

usage: python3 078-rayograph.py in.html out.html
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


swap("      ['memdj',    'Déjà vu',            0, 1,   0.01],\n    ]],",
     "      ['memdj',    'Déjà vu',            0, 1,   0.01],\n      ['ray',      'Rayograph',          0, 1,   0.01],\n    ]],")
swap("mem:0,memv:0,memdj:0,", "mem:0,memv:0,memdj:0,ray:0,")
swap("    'Memory':      {mem:.75,memv:.7,memdj:.5,lexp:.35},",
     "    'Memory':      {mem:.75,memv:.7,memdj:.5,lexp:.35},\n    'Rayograph':   {ray:1,grain:.06,gsize:.3},")
swap("    Film: ['Film', 'Art Film', 'Bourgeois', 'Tintype', 'Bayard', 'Memory'],",
     "    Film: ['Film', 'Art Film', 'Bourgeois', 'Tintype', 'Bayard', 'Memory', 'Rayograph'],")
swap('"memdj": "', '"ray": "A photogram, as Man Ray and Moholy-Nagy made them: the subject is laid on the photographic paper and lit from above, so it prints as a glowing cream shape on warm black. The nearest parts touch the paper and print sharp; the further away, the softer the edge. <b>Toned from a real 1920s photogram. Uses the depth model from Depth of field: the first time it downloads (about 30 to 50 MB), then works offline, on your device.</b> Until the depth is ready, the picture\'s brightness stands in.", "memdj": "')

# ---- the pass ----
swap("  const fsDof = `",
     """  // Rayograph: the subject laid on photographic paper, lit from overhead. Where it stops the light the paper stays
  // cream; elsewhere it prints brown-black. Depth (1 = near, as for Depth of field) decides how far each part is from
  // the paper: the nearest touch it and print sharp, the rest print softer. Read and written like fsDof, so pass 1
  // reads the print exactly as it reads the frame
  const fsRay = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, dep;
  uniform float foc, asp, hasDep, amt;
  uniform vec2 ins;
  float D(vec2 q){ return hasDep > 0.5 ? texture2D(dep, q).r : mix(0.25, 0.95, dot(texture2D(src, q).rgb, vec3(0.299, 0.587, 0.114))); }
  float OBJ(float d){ return smoothstep(foc - 0.44, foc - 0.32, d); }
  // how much light this part stops: nearly solid, a faint trace of features (darker features stop a little more)
  float STOP(vec2 q, out float o){ q = clamp(q, ins, 1.0 - ins); float d = D(q); o = OBJ(d);
    float L = dot(texture2D(src, q).rgb, vec3(0.299, 0.587, 0.114));
    return o * clamp(1.02 + 0.2 * (0.5 - L), 0.9, 1.0); }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y);
    float o0, s0 = STOP(q, o0), d0 = D(clamp(q, ins, 1.0 - ins));
    // height above the paper: the nearest parts (near the focus, the nearest large thing) touch it
    float hgt = pow(clamp((foc + 0.01 - d0) / 0.3, 0.0, 1.0), 1.5) * o0 + 0.1 * (1.0 - o0);
    // the soft shadow: a gaussian of the stop over about 3% of the width, and of the shape itself wider, for the
    // brighter middle of each shape
    vec2 sc = vec2(1.0, asp) * amt;
    float ws = 1.0, ss = s0, wo = 1.0, so = o0;
    // turned and spaced per pixel (a gradient noise), so the samples never line up into rings
    float rot = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
    float jr = fract(52.9829189 * fract(dot(gl_FragCoord.xy + vec2(47.0, 17.0), vec2(0.06711056, 0.00583715))));
    for (int i = 1; i < 28; i++) {
      float fi = float(i), r = sqrt((fi - 1.0 + jr) / 27.0) * 2.4, a = fi * 2.39996 + rot;
      vec2 off = vec2(cos(a), sin(a)) * r * sc;
      float oo, st = STOP(q + off, oo), w = exp(-0.5 * r * r);
      ss += st * w; ws += w;
      if (mod(fi, 2.0) < 0.5) { so += OBJ(D(clamp(q + off * 2.2, ins, 1.0 - ins))); wo += 1.0; }
    }
    float soft = ss / ws, body = so / wo;
    float sh = s0 * (1.0 - hgt) + soft * hgt;
    sh *= 0.88 + 0.12 * smoothstep(0.4, 1.0, body);
    // the light on the paper, uneven: greyer towards one corner
    float fall = 0.62 + 0.38 * pow(clamp(length(vec2(q.x - 0.05, q.y)) / 0.9, 0.0, 1.0), 0.8);
    float e = (1.0 - sh) * fall;
    float v = 1.0 - (1.0 - exp(-3.2 * e)) / (1.0 - exp(-3.2));
    v = pow(clamp(0.04 + 0.92 * v, 0.0, 1.0), 1.25);
    gl_FragColor = vec4((vec3(20.0, 18.0, 16.0) + v * vec3(186.0, 175.0, 152.0)) / 255.0, 1.0);
  }`;
  const fsDof = `""")
swap("progDof = mkProg(fsDof);", "progDof = mkProg(fsDof); progRay = mkProg(fsRay); rayFB = null;")
swap("[prog, progAcc, progAvg, progCopy, progMv, progDag, progLow, progDof,", "[prog, progAcc, progAvg, progCopy, progMv, progDag, progLow, progDof, progRay,")
swap("    UDf = {}; ['src','dep','low','hi','glw','glw2','amtU','foc','asp','ins','bok','sw'].forEach(n => UDf[n] = gl.getUniformLocation(progDof, n));",
     "    UDf = {}; ['src','dep','low','hi','glw','glw2','amtU','foc','asp','ins','bok','sw'].forEach(n => UDf[n] = gl.getUniformLocation(progDof, n));\n"
     "    URy = {}; ['src','dep','foc','asp','hasDep','amt','ins'].forEach(n => URy[n] = gl.getUniformLocation(progRay, n));")
swap("  let progDag = null, UD = null,", "  let progRay = null, URy = null, rayFB = null, rayW = 0, rayH = 0; // Rayograph\n  let progDag = null, UD = null,")

# ---- the depth model also runs for Rayograph ----
swap("""      const dofOn = !showOrig && (P.tdof || 0) > 0 && !!DA;
      if (dofOn && !DA.loading) daLoad();
      if (dofOn && DA.sess && !vf && up && !DA.busy) daRun(up);""",
     """      const dofOn = !showOrig && (P.tdof || 0) > 0 && !!DA;
      const depOn = !showOrig && ((P.tdof || 0) > 0 || (P.ray || 0) > 0) && !!DA;   // Rayograph needs the depth too
      if (depOn && !DA.loading) daLoad();
      if (depOn && DA.sess && !vf && up && !DA.busy) daRun(up);""")
swap("if (DA && DA.dirty) { DA.dirty = false; if ((P.tdof || 0) > 0 && (!hasVideo || video.paused) && !vf) changed = true; }",
     "if (DA && DA.dirty) { DA.dirty = false; if (((P.tdof || 0) > 0 || (P.ray || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }")
swap("          if ((P.tdof || 0) > 0) {\n            if (t === trimA) { DA.snap = true;",
     "          if ((P.tdof || 0) > 0 || (P.ray || 0) > 0) {\n            if (t === trimA) { DA.snap = true;")
swap("+ '|' + (P.tbok || 0) + '|' + (P.tswl || 0);", "+ '|' + (P.tbok || 0) + '|' + (P.tswl || 0) + '|' + (P.ray || 0);")

# ---- run the pass after Depth of field, before pass 1 ----
swap("""      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;
      if (vhOn) vhsLow(srcNow, accW, accH);""",
     """      if (!showOrig && (P.ray || 0) > 0) {
        // Rayograph: the print replaces the frame for everything after (mixed by the control)
        const rw = Math.max(8, accW >> 1), rh = Math.max(8, accH >> 1);   // half size: the depth itself is coarse, the print soft
        if (!rayFB || rayW !== rw || rayH !== rh) { rayFB = mkFB(rw, rh); rayW = rw; rayH = rh; }
        const hd = !!(DA && DA.have && DA.tex);
        gl.useProgram(progRay); gl.bindFramebuffer(gl.FRAMEBUFFER, rayFB.f); gl.viewport(0, 0, rw, rh);
        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, hd ? DA.tex : srcNow);
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
        gl.uniform1i(URy.src, 0); gl.uniform1i(URy.dep, 2); gl.uniform1f(URy.hasDep, hd ? 1 : 0);
        gl.uniform1f(URy.foc, hd ? Math.max(0.5, DA.focus) : 0.86); gl.uniform1f(URy.asp, accW / Math.max(1, accH));
        gl.uniform1f(URy.amt, 0.029 * Math.min(1, P.ray)); gl.uniform2f(URy.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        srcNow = rayFB.t;
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
      }
      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;
      if (vhOn) vhsLow(srcNow, accW, accH);""")

swap("      <li><b>15 Dec 2026 · Memory, a decaying daguerreotype</b>",
     "      <li><b>15 Dec 2026 · Rayograph</b>. A new Film preset: a photogram, as Man Ray and Moholy-Nagy made them. The subject is laid on the paper and lit from above, so it prints as a glowing cream shape on warm black; the nearest parts print sharp and the further away, the softer the edge. Toned from a real 1920s photogram. It uses the depth model from Depth of field (downloaded once, then offline).</li>\n"
     "      <li><b>15 Dec 2026 · Memory, a decaying daguerreotype</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
