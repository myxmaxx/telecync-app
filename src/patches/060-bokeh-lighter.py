"""060 · Bokeh: lighter on the graphics chip, smoother discs.

- Previewing with Bokeh on, the blur is worked out at half size (a quarter of the pixels) and laid back over the full
  picture, where the picture is out of focus; parts in focus stay full size. Exports still use full size. The user's
  Mac struggled at Depth of field 1, Bokeh 1.
- Dark points skip the check against their surroundings (one fewer lookup for most of the picture), and each sample's
  direction is turned on from the last instead of worked out with cos and sin.
- No ripples: each pixel's sample rings sit at slightly different distances, so the faint record-groove rings seen at
  full strength melt into smooth discs.
- Bunched discs no longer fill in flat white: out-of-focus highlights roll off gently, so overlapping discs stay a
  little see-through, with their rims showing; in-focus parts are untouched.

usage: python3 060-bokeh-lighter.py in.html out.html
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


swap('''  vec3 lift(vec3 c, float cs, vec2 p){
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722)), Ls = dot(texture2D(low, p).rgb, vec3(0.2126, 0.7152, 0.0722));''', '''  vec3 lift(vec3 c, float cs, vec2 p){
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
    if (l < 0.62) return c * c;   // too dark to become a disc: skip the look at its surroundings
    float Ls = dot(texture2D(low, p).rgb, vec3(0.2126, 0.7152, 0.0722));''')
swap('''      float rot = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
      vec3 a = lift(texture2D(src, q).rgb, c0, q); float w = 1.0;
      for (int i = 0; i < 48; i++) {
        float fi = float(i) + 0.5, nr = sqrt(fi / 48.0), r = nr * amt, an = fi * 2.39996 + rot;
        vec2 o = vec2(cos(an), sin(an));''', '''      float rot = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
      // and the rings sit at slightly different distances per pixel, so they don't show as grooves
      float jr = fract(52.9829189 * fract(dot(gl_FragCoord.xy + vec2(47.0, 17.0), vec2(0.06711056, 0.00583715)))) - 0.5;
      vec3 a = lift(texture2D(src, q).rgb, c0, q); float w = 1.0;
      // each direction turned on from the last by the golden angle (cos and sin of 2.39996)
      vec2 o = vec2(cos(rot + 1.19998), sin(rot + 1.19998));
      for (int i = 0; i < 48; i++) {
        float fi = float(i) + 0.5, nr = sqrt(clamp(fi + jr, 0.1, 48.0) / 48.0), r = nr * amt;
        if (i > 0) o = vec2(o.x * -0.737369 - o.y * 0.675490, o.x * 0.675490 + o.y * -0.737369);''')
swap('''      vec3 m = a / w;
      gl_FragColor = vec4(sqrt(min(m, vec3(1.0))), 1.0);''', '''      vec3 m = a / w;
      // out of focus, highlights roll off gently so bunched discs stay see-through; in focus, unchanged
      vec3 sh = 0.75 + 0.25 * (1.0 - exp(-max(m - 0.75, 0.0) / 0.25)), soft = mix(m, sh, step(0.75, m));
      gl_FragColor = vec4(sqrt(min(mix(m, soft, smoothstep(0.0, 0.3 * amt, c0)), vec3(1.0))), 1.0);''')
# half-size preview: a small pass lays the blur back over the full picture where it is out of focus
swap('''  // VHS: a small soft copy of the frame (each pixel the average of 4x4 points over its cell), for the tape's colour''', '''  // Bokeh preview: the half-size blur laid over the full picture where it is out of focus (sharp parts stay full size)
  const fsDofMix = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, dep, hlf;
  uniform float amt, foc, px;
  uniform vec2 ins;
  float coc(float d){ return clamp(abs(d - foc) / 0.35, 0.0, 1.0) * amt; }
  void main(){
    vec2 q = clamp(vec2(uv.x, 1.0 - uv.y), ins, 1.0 - ins);
    float c0 = coc(texture2D(dep, q).r);
    gl_FragColor = vec4(mix(texture2D(src, q).rgb, texture2D(hlf, uv).rgb, smoothstep(0.5 * px, 2.5 * px, c0)), 1.0);
  }`;
  // VHS: a small soft copy of the frame (each pixel the average of 4x4 points over its cell), for the tape's colour''')
swap("  let progDof, UDf;", "  let progDof, UDf, progDofMix, UDm;")
swap("progDof = mkProg(fsDof); if (DA) DA.fb = null;", "progDof = mkProg(fsDof); progDofMix = mkProg(fsDofMix); if (DA) { DA.fb = null; DA.hb = null; }")
swap("[prog, progAcc, progAvg, progCopy, progMv, progLow, progDof].forEach", "[prog, progAcc, progAvg, progCopy, progMv, progLow, progDof, progDofMix].forEach")
swap("    UDf = {}; ['src','dep','low','amt','foc','asp','ins','bok'].forEach(n => UDf[n] = gl.getUniformLocation(progDof, n));",
     "    UDf = {}; ['src','dep','low','amt','foc','asp','ins','bok'].forEach(n => UDf[n] = gl.getUniformLocation(progDof, n));\n    UDm = {}; ['src','dep','hlf','amt','foc','px','ins'].forEach(n => UDm[n] = gl.getUniformLocation(progDofMix, n));")
swap('''        const bokOn = (P.tbok || 0) > 0;
        if (bokOn) bokLow(tex, accW, accH);
        gl.useProgram(progDof); gl.bindFramebuffer(gl.FRAMEBUFFER, DA.fb.f); gl.viewport(0, 0, accW, accH);''', '''        const bokOn = (P.tbok || 0) > 0;
        if (bokOn) bokLow(tex, accW, accH);
        // previewing with Bokeh: work the blur out at half size; exports (vf) stay full size
        const halfOn = bokOn && !vf, hw = Math.max(8, accW >> 1), hh = Math.max(8, accH >> 1);
        if (halfOn && (!DA.hb || DA.hbW !== hw || DA.hbH !== hh)) { DA.hb = mkFB(hw, hh); DA.hbW = hw; DA.hbH = hh; }
        gl.useProgram(progDof);
        if (halfOn) { gl.bindFramebuffer(gl.FRAMEBUFFER, DA.hb.f); gl.viewport(0, 0, hw, hh); }
        else { gl.bindFramebuffer(gl.FRAMEBUFFER, DA.fb.f); gl.viewport(0, 0, accW, accH); }''')
swap('''        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        srcNow = DA.fb.t;''', '''        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        if (halfOn) {
          gl.useProgram(progDofMix); gl.bindFramebuffer(gl.FRAMEBUFFER, DA.fb.f); gl.viewport(0, 0, accW, accH);
          gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, DA.hb.t);
          gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, DA.tex);
          gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex);
          gl.uniform1i(UDm.src, 0); gl.uniform1i(UDm.dep, 2); gl.uniform1i(UDm.hlf, 3);
          gl.uniform1f(UDm.amt, 0.012 * P.tdof / 0.7 * (1 + 0.8 * (P.tbok || 0))); gl.uniform1f(UDm.foc, foc); gl.uniform1f(UDm.px, 1 / Math.max(1, accW));
          gl.uniform2f(UDm.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH));
          gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        }
        srcNow = DA.fb.t;''')
swap('      <li><b>7 Dec 2026 · Bokeh, cleaner</b>.',
     '      <li><b>7 Dec 2026 · Bokeh, lighter</b>. Easier on the graphics chip while previewing (the blur is worked out at half size; parts in focus and exports stay full size). Smoother discs with no faint rings, and bunched discs stay see-through instead of filling in white.</li>\n      <li><b>7 Dec 2026 · Bokeh, cleaner</b>.')
open(dst, 'w', encoding='utf-8').write(s)
