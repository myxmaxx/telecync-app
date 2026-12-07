"""061 · Bokeh: even discs, no dotted texture.

- Seen on the user's clip of sunlight dappling a wall (Depth of field 1, Bokeh 1): discs from small bright spots came
  out dotted, light and dark at random. Each disc pixel checks 48 points round it, and whether those land on a small
  spot is luck. Now a small first pass, at a quarter of the size, works out each spot's extra brightness spread over
  a 4x4 patch (the same total light), so every pixel of the disc catches it evenly and the disc fills in smooth, with
  its rim. Ordinary detail still comes from the full picture.
- The check against a point's surroundings moves into that first pass, so the main pass has one fewer lookup.

usage: python3 061-bokeh-even.py in.html out.html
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


swap('''  uniform sampler2D src, dep, low;
  uniform float amt, foc, asp, bok;''', '''  uniform sampler2D src, dep, low, hi;
  uniform float amt, foc, asp, bok;''')
swap('''      vec3 a = lift(texture2D(src, q).rgb, c0, q); float w = 1.0;''', '''      // each point's own colour, plus the extra light of nearby highlights, already spread a little (see fsHi)
      vec3 c = texture2D(src, q).rgb, a = c * c + 10.0 * texture2D(hi, q).rgb; float w = 1.0;''')
swap('''        a += lift(texture2D(src, p).rgb, cs, p) * k; w += k;''', '''        c = texture2D(src, p).rgb;
        a += (c * c + 10.0 * texture2D(hi, p).rgb) * k; w += k;''')
swap('''  // Bokeh preview: the half-size blur laid over the full picture''', '''  // Bokeh: each bright spot's extra light (a tenth of it), spread over a 4x4 patch at a quarter of the size, so the
  // disc samples can't miss a small spot; the total light stays the same
  const fsHi = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, dep, low;
  uniform float amt, foc, bok;
  uniform vec2 tx;
  float coc(float d){ return clamp(abs(d - foc) / 0.35, 0.0, 1.0) * amt; }
  void main(){
    vec3 e = vec3(0.0);
    for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) {
      vec2 p = uv + (vec2(float(i), float(j)) - 1.5) * tx;
      vec3 c = texture2D(src, p).rgb; float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
      if (l >= 0.62) {
        float Ls = dot(texture2D(low, p).rgb, vec3(0.2126, 0.7152, 0.0722)), cs = coc(texture2D(dep, p).r);
        float h = smoothstep(0.62, 1.0, l) * smoothstep(0.04, 0.25, l - Ls) * clamp(cs / (0.3 * amt), 0.0, 1.0);
        e += c * c * bok * h * h;
      }
    }
    gl_FragColor = vec4(min(e / 16.0, vec3(1.0)), 1.0);
  }`;
  // Bokeh preview: the half-size blur laid over the full picture''')
swap("  let progDof, UDf, progDofMix, UDm;", "  let progDof, UDf, progDofMix, UDm, progHi, UHi, bkHi = null, bkHW = 0, bkHH = 0;")
swap("progDofMix = mkProg(fsDofMix); if (DA) { DA.fb = null; DA.hb = null; }", "progDofMix = mkProg(fsDofMix); progHi = mkProg(fsHi); bkHi = null; if (DA) { DA.fb = null; DA.hb = null; }")
swap("[prog, progAcc, progAvg, progCopy, progMv, progLow, progDof, progDofMix].forEach", "[prog, progAcc, progAvg, progCopy, progMv, progLow, progDof, progDofMix, progHi].forEach")
swap("    UDf = {}; ['src','dep','low','amt','foc','asp','ins','bok'].forEach(n => UDf[n] = gl.getUniformLocation(progDof, n));",
     "    UDf = {}; ['src','dep','low','hi','amt','foc','asp','ins','bok'].forEach(n => UDf[n] = gl.getUniformLocation(progDof, n));\n    UHi = {}; ['src','dep','low','amt','foc','bok','tx'].forEach(n => UHi[n] = gl.getUniformLocation(progHi, n));")
# the focus is worked out further down; the first pass needs it, so draw it just before the blur
swap('''        gl.uniform1f(UDf.amt, 0.012 * P.tdof / 0.7 * (1 + 0.8 * (P.tbok || 0))); gl.uniform1f(UDf.bok, P.tbok || 0); gl.uniform1f(UDf.foc, foc);''', '''        const bAmt = 0.012 * P.tdof / 0.7 * (1 + 0.8 * (P.tbok || 0));
        if (bokOn) {
          const qw = Math.max(4, accW >> 2), qh = Math.max(4, accH >> 2);
          if (!bkHi || bkHW !== qw || bkHH !== qh) { bkHi = mkFB(qw, qh); bkHW = qw; bkHH = qh; }
          gl.useProgram(progHi); gl.bindFramebuffer(gl.FRAMEBUFFER, bkHi.f); gl.viewport(0, 0, qw, qh);
          gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, bkLow.t);
          gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, DA.tex);
          gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex);
          gl.uniform1i(UHi.src, 0); gl.uniform1i(UHi.dep, 2); gl.uniform1i(UHi.low, 3);
          gl.uniform1f(UHi.amt, bAmt); gl.uniform1f(UHi.foc, foc); gl.uniform1f(UHi.bok, P.tbok || 0); gl.uniform2f(UHi.tx, 1 / Math.max(1, accW), 1 / Math.max(1, accH));
          gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
          gl.useProgram(progDof);
          if (halfOn) { gl.bindFramebuffer(gl.FRAMEBUFFER, DA.hb.f); gl.viewport(0, 0, hw, hh); }
          else { gl.bindFramebuffer(gl.FRAMEBUFFER, DA.fb.f); gl.viewport(0, 0, accW, accH); }
          gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, bkHi.t); gl.uniform1i(UDf.hi, 4);
          gl.activeTexture(gl.TEXTURE0);
        }
        gl.uniform1f(UDf.amt, bAmt); gl.uniform1f(UDf.bok, P.tbok || 0); gl.uniform1f(UDf.foc, foc);''')
swap('      <li><b>7 Dec 2026 · Bokeh, lighter</b>.',
     '      <li><b>7 Dec 2026 · Bokeh, even</b>. Discs from small bright spots, such as sunlight dappling a wall, fill in smooth instead of dotted: each spot\'s light is spread a little before the blur, so every part of the disc catches it.</li>\n      <li><b>7 Dec 2026 · Bokeh, lighter</b>.')
open(dst, 'w', encoding='utf-8').write(s)
