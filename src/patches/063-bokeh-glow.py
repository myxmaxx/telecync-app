"""063 · Bokeh: the Super-Tak glow, and softer disc edges, from the user's own lens.

- From the user's own Super-Takumar 50mm f/1.4 on an X-T30, a ceiling light thrown fully out of focus: the disc is
  smooth and evenly bright with no bright rim, and round it a wide soft glow fades out to about four times the disc's
  radius (about two-thirds as bright as the disc just outside its edge, a quarter at twice the radius). This is the
  old single coating scattering light.
- Glow: the highlights' extra light (from fsHi) is blurred wide at an eighth of the size (two passes) and added back
  round the discs, scaled to the blur, so a bright out-of-focus light gets its halo and the picture its haze.
- Rims much softer (1 + 0.4, was 1 + 1.4), as the lens shows.

usage: python3 063-bokeh-glow.py in.html out.html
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


swap('''  uniform sampler2D src, dep, low, hi;
  uniform float amt, foc, asp, bok;''', '''  uniform sampler2D src, dep, low, hi, glw;
  uniform float amt, foc, asp, bok;''')
swap("        float rim = 1.0 + 1.4 * smoothstep(0.72, 1.0, u);", "        float rim = 1.0 + 0.4 * smoothstep(0.72, 1.0, u);")
# fsHi: blown-out lights count even on a bright background (a lamp on a pale ceiling), and the alpha channel
# carries all bright light, for the glow
swap('''    vec3 e = vec3(0.0);
    for (int j = 0; j < 8; j++) for (int i = 0; i < 8; i++) {''', '''    vec3 e = vec3(0.0); float g = 0.0;
    for (int j = 0; j < 8; j++) for (int i = 0; i < 8; i++) {''')
swap('''        float h = smoothstep(0.62, 1.0, l) * smoothstep(0.04, 0.25, l - Ls) * clamp(cs / (0.3 * amt), 0.0, 1.0);
        e += c * c * bok * h * h;
      }
    }
    gl_FragColor = vec4(min(e / 64.0, vec3(1.0)), 1.0);''', '''        float h = smoothstep(0.62, 1.0, l) * max(smoothstep(0.04, 0.25, l - Ls), 0.6 * step(0.98, l)) * clamp(cs / (0.3 * amt), 0.0, 1.0);
        e += c * c * bok * h * h;
        g += l * l * smoothstep(0.8, 1.0, l);
      }
    }
    gl_FragColor = vec4(min(e / 64.0, vec3(1.0)), g / 64.0);''')
swap('''      vec3 m = a / w;
      // out of focus, highlights roll off gently''', '''      // the glow of the old single coating round bright out-of-focus lights (wide blur of their extra light)
      vec3 m = a / w + 3.0 * bok * texture2D(glw, q).a * vec3(1.0, 0.97, 0.92);
      // out of focus, highlights roll off gently''')
swap('''  // Bokeh preview: the half-size blur laid over the full picture''', '''  // Bokeh glow: one direction of a wide soft blur (13 taps, gaussian), run across then down at an eighth of the size
  const fsGlow = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D t;
  uniform vec2 dir;
  void main(){
    vec4 a = vec4(0.0); float w = 0.0;
    for (int i = -6; i <= 6; i++) { float fi = float(i), k = exp(-0.5 * fi * fi / 9.0); a += texture2D(t, uv + dir * fi) * k; w += k; }
    gl_FragColor = a / w;
  }`;
  // Bokeh preview: the half-size blur laid over the full picture''')
swap("  let progDof, UDf, progDofMix, UDm, progHi, UHi, bkHi = null, bkHW = 0, bkHH = 0;",
     "  let progDof, UDf, progDofMix, UDm, progHi, UHi, bkHi = null, bkHW = 0, bkHH = 0, progGlow, UGl, bkG1 = null, bkG2 = null;")
swap("progHi = mkProg(fsHi); bkHi = null;", "progHi = mkProg(fsHi); bkHi = null; progGlow = mkProg(fsGlow); bkG1 = null; bkG2 = null;")
swap("[prog, progAcc, progAvg, progCopy, progMv, progLow, progDof, progDofMix, progHi].forEach", "[prog, progAcc, progAvg, progCopy, progMv, progLow, progDof, progDofMix, progHi, progGlow].forEach")
swap("    UDf = {}; ['src','dep','low','hi','amt','foc','asp','ins','bok'].forEach(n => UDf[n] = gl.getUniformLocation(progDof, n));",
     "    UDf = {}; ['src','dep','low','hi','glw','amt','foc','asp','ins','bok'].forEach(n => UDf[n] = gl.getUniformLocation(progDof, n));\n    UGl = {}; ['t','dir'].forEach(n => UGl[n] = gl.getUniformLocation(progGlow, n));")
swap('''          if (!bkHi || bkHW !== qw || bkHH !== qh) { bkHi = mkFB(qw, qh); bkHW = qw; bkHH = qh; }''', '''          if (!bkHi || bkHW !== qw || bkHH !== qh) { bkHi = mkFB(qw, qh); bkG1 = mkFB(qw, qh); bkG2 = mkFB(qw, qh); bkHW = qw; bkHH = qh; }''')
swap('''          gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
          gl.useProgram(progDof);''', '''          gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
          // the glow: blur the spread highlights wide, across then down; the spread scales with the blur (about the
          // disc's radius per sigma), so the halo reaches about four times the disc's radius
          const sg = 0.6 * bAmt;
          gl.useProgram(progGlow); gl.uniform1i(UGl.t, 6);
          gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, bkHi.t);
          gl.bindFramebuffer(gl.FRAMEBUFFER, bkG1.f); gl.uniform2f(UGl.dir, sg, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
          gl.bindTexture(gl.TEXTURE_2D, bkG1.t);
          gl.bindFramebuffer(gl.FRAMEBUFFER, bkG2.f); gl.uniform2f(UGl.dir, 0, sg * accW / Math.max(1, accH)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
          gl.useProgram(progDof);''')
swap('''          gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, bkHi.t); gl.uniform1i(UDf.hi, 4);''', '''          gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, bkHi.t); gl.uniform1i(UDf.hi, 4);
          gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, bkG2.t); gl.uniform1i(UDf.glw, 6);''')
swap('      <li><b>7 Dec 2026 · Bokeh, glints</b>.',
     '      <li><b>7 Dec 2026 · Bokeh glow</b>. Matched to a real Super-Takumar 50mm f/1.4 on a Fujifilm X-T30: bright out-of-focus lights now get the lens\'s wide soft glow round them, and disc edges are softer, with no bright rim.</li>\n      <li><b>7 Dec 2026 · Bokeh, glints</b>.')
open(dst, 'w', encoding='utf-8').write(s)
