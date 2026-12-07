"""059 · Bokeh: no bright outlines round clusters of highlights.

- Seen in the app on the user's own clip (into the sun through leaves, Depth of field .60, Bokeh .60): where
  highlights bunched together, the blur showed hard white outlines round the bunch. Cause: a point was only lifted if
  it was brighter than the area round the pixel being drawn, so the edges of a bright patch were lifted and its middle
  wasn't. Now each point is judged against its own surroundings, from a small soft copy of the frame (96 pixels
  across, drawn only with Bokeh on), so a point is lifted the same wherever it lands.
- Rims a little softer (1 + 1.4, was 1 + 2).

usage: python3 059-bokeh-edges.py in.html out.html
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


# shader: per-sample surroundings from the soft copy
swap('''  uniform sampler2D src, dep;
  uniform float amt, foc, asp, bok;''', '''  uniform sampler2D src, dep, low;
  uniform float amt, foc, asp, bok;''')
swap('''  // only points brighter than the area round this pixel (L), and only where they are themselves blurred, so a sharp
  // face or a plain white wall is left alone
  float L = 0.0;
  vec3 lift(vec3 c, float cs){
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
    float h = smoothstep(0.62, 1.0, l) * smoothstep(0.06, 0.3, l - L) * clamp(cs / (0.3 * amt), 0.0, 1.0);''', '''  // only points brighter than their own surroundings (from the soft copy), and only where they are themselves
  // blurred, so a sharp face or a plain white wall is left alone, and a point is lifted the same wherever it lands
  vec3 lift(vec3 c, float cs, vec2 p){
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722)), Ls = dot(texture2D(low, p).rgb, vec3(0.2126, 0.7152, 0.0722));
    float h = smoothstep(0.62, 1.0, l) * smoothstep(0.04, 0.25, l - Ls) * clamp(cs / (0.3 * amt), 0.0, 1.0);''')
swap('''      for (int j = 0; j < 12; j++) {
        float an = float(j) * 0.5236 + rot;
        L += dot(texture2D(src, clamp(q + vec2(cos(an), sin(an) * asp) * amt * 0.7, ins, 1.0 - ins)).rgb, vec3(0.2126, 0.7152, 0.0722));
      }
      L /= 12.0;
      vec3 a = lift(texture2D(src, q).rgb, c0); float w = 1.0;''', '''      vec3 a = lift(texture2D(src, q).rgb, c0, q); float w = 1.0;''')
swap("        float rim = 1.0 + 2.0 * smoothstep(0.72, 1.0, u);", "        float rim = 1.0 + 1.4 * smoothstep(0.72, 1.0, u);")
swap("        a += lift(texture2D(src, p).rgb, cs) * k; w += k;", "        a += lift(texture2D(src, p).rgb, cs, p) * k; w += k;")
# uniforms and the soft copy
swap("UDf = {}; ['src','dep','amt','foc','asp','ins','bok'].forEach",
     "UDf = {}; ['src','dep','low','amt','foc','asp','ins','bok'].forEach")
swap("  let progLow, ULo, vhLow = null, vhLW = 0, vhLH = 0;",
     "  let progLow, ULo, vhLow = null, vhLW = 0, vhLH = 0, bkLow = null, bkLW = 0, bkLH = 0;")
swap("progLow = mkProg(fsLow); vhLow = null;", "progLow = mkProg(fsLow); vhLow = null; bkLow = null;")
swap('''  function vhsLow(srcTex, w, h){''', '''  // Bokeh: the same small soft copy, kept apart from the tape's, for each point's surroundings
  function bokLow(srcTex, w, h){
    const lw = 96, lh = Math.max(8, Math.round(96 * h / Math.max(1, w)));
    if (!bkLow || lw !== bkLW || lh !== bkLH) { bkLow = mkFB(lw, lh); bkLW = lw; bkLH = lh; }
    gl.useProgram(progLow); gl.bindFramebuffer(gl.FRAMEBUFFER, bkLow.f); gl.viewport(0, 0, lw, lh);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcTex); gl.uniform1i(ULo.src, 0); gl.uniform2f(ULo.lres, lw, lh);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
  function vhsLow(srcTex, w, h){''')
swap('''        if (!DA.fb || DA.fbW !== accW || DA.fbH !== accH) { DA.fb = mkFB(accW, accH); DA.fbW = accW; DA.fbH = accH; }
        gl.useProgram(progDof);''', '''        if (!DA.fb || DA.fbW !== accW || DA.fbH !== accH) { DA.fb = mkFB(accW, accH); DA.fbW = accW; DA.fbH = accH; }
        const bokOn = (P.tbok || 0) > 0;
        if (bokOn) bokLow(tex, accW, accH);
        gl.useProgram(progDof);''')
swap("        gl.uniform1i(UDf.src, 0); gl.uniform1i(UDf.dep, 2);",
     "        gl.uniform1i(UDf.src, 0); gl.uniform1i(UDf.dep, 2);\n        if (bokOn) { gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, bkLow.t); gl.uniform1i(UDf.low, 3); gl.activeTexture(gl.TEXTURE0); }")
swap('      <li><b>7 Dec 2026 · Bokeh</b>.',
     '      <li><b>7 Dec 2026 · Bokeh, cleaner</b>. Bunches of highlights no longer get a hard white outline round them; each point is now judged against its own surroundings. Rims a little softer.</li>\n      <li><b>7 Dec 2026 · Bokeh</b>.')
open(dst, 'w', encoding='utf-8').write(s)
