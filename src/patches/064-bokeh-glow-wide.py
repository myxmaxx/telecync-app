"""064 · Bokeh glow: big bright lights flood the frame with haze; small ones stay gentle.

- From the user's Super-Takumar and phone pairs (a downlight near the edge of the frame, a bare bulb, everything out
  of focus): a big, bright light hazes most of its half of the frame, not just round its disc, while small lights
  keep a tighter halo, and the disc's own edge stays fairly crisp.
- The glow is now two blurs of the bright light: the near halo (as 063, a little weaker, so disc edges read
  crisper) plus a much wider one (about three times as wide, run on from the first at an eighth of the size, so little extra cost). Small
  sparkles spread so thin in the wide blur that it barely shows; a big lamp carries enough light to haze the frame,
  as the old single coating does.

usage: python3 064-bokeh-glow-wide.py in.html out.html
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


swap('''  uniform sampler2D src, dep, low, hi, glw;''', '''  uniform sampler2D src, dep, low, hi, glw, glw2;''')
swap('''      vec3 m = a / w + 3.0 * bok * texture2D(glw, q).a * vec3(1.0, 0.97, 0.92);''',
     '''      // glow: each blur read at four nearby points (smooth, no blocky steps from the small copy), added with a soft
      // limit so a blown-out sun hazes the picture without washing it out
      vec2 g1 = vec2(0.25 * amt, 0.25 * amt * asp), g2 = 2.5 * g1;
      float gn = 0.25 * (texture2D(glw, q + g1).a + texture2D(glw, q - g1).a + texture2D(glw, q + vec2(g1.x, -g1.y)).a + texture2D(glw, q + vec2(-g1.x, g1.y)).a);
      float gw = 0.25 * (texture2D(glw2, q + g2).a + texture2D(glw2, q - g2).a + texture2D(glw2, q + vec2(g2.x, -g2.y)).a + texture2D(glw2, q + vec2(-g2.x, g2.y)).a);
      vec3 gs = bok * 0.5 * (1.5 * gn + 8.0 * gw) * vec3(1.0, 0.97, 0.92);
      vec3 m = a / w + 0.45 * (1.0 - exp(-gs / 0.45));''')
swap('''      gl_FragColor = vec4(sqrt(min(mix(m, soft, smoothstep(0.0, 0.3 * amt, c0)), vec3(1.0))), 1.0);''', '''      // a touch of fine noise, so the soft glow doesn't band
      gl_FragColor = vec4(sqrt(min(mix(m, soft, smoothstep(0.0, 0.3 * amt, c0)), vec3(1.0))) + (rot / 6.2832 - 0.5) / 255.0, 1.0);''')
# a blown-out light is far brighter than the white it was clipped to: weight it more in the glow
swap("        g += l * l * smoothstep(0.8, 1.0, l);", "        g += l * l * smoothstep(0.8, 1.0, l) * (1.0 + 3.0 * step(0.985, l));")
swap("    gl_FragColor = vec4(min(e / 64.0, vec3(1.0)), g / 64.0);", "    gl_FragColor = vec4(min(e / 64.0, vec3(1.0)), min(g / 32.0, 1.0));   // glow stored 2x larger: finer steps")
swap("bkHi = null, bkHW = 0, bkHH = 0, progGlow, UGl, bkG1 = null, bkG2 = null;", "bkHi = null, bkHW = 0, bkHH = 0, progGlow, UGl, bkG1 = null, bkG2 = null, bkG3 = null, bkG4 = null;")
swap("progGlow = mkProg(fsGlow); bkG1 = null; bkG2 = null;", "progGlow = mkProg(fsGlow); bkG1 = null; bkG2 = null; bkG3 = null; bkG4 = null;")
swap("    UDf = {}; ['src','dep','low','hi','glw','amt','foc','asp','ins','bok'].forEach", "    UDf = {}; ['src','dep','low','hi','glw','glw2','amt','foc','asp','ins','bok'].forEach")
swap("bkHi = mkFB(qw, qh); bkG1 = mkFB(qw, qh); bkG2 = mkFB(qw, qh);", "bkHi = mkFB(qw, qh); bkG1 = mkFB(qw, qh); bkG2 = mkFB(qw, qh); bkG3 = mkFB(qw, qh); bkG4 = mkFB(qw, qh);")
swap('''          gl.bindFramebuffer(gl.FRAMEBUFFER, bkG2.f); gl.uniform2f(UGl.dir, 0, sg * accW / Math.max(1, accH)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);''', '''          gl.bindFramebuffer(gl.FRAMEBUFFER, bkG2.f); gl.uniform2f(UGl.dir, 0, sg * accW / Math.max(1, accH)); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
          // and the wide haze, about three times as wide, run on from the near halo (two passes each way, so it stays
          // smooth)
          const ay = accW / Math.max(1, accH);
          [[bkG2, bkG3, 2 * sg, 0], [bkG3, bkG4, 2 * sg, 0], [bkG4, bkG3, 0, 2 * sg * ay], [bkG3, bkG4, 0, 2 * sg * ay]].forEach(([a, b, dx, dy]) => {
            gl.bindTexture(gl.TEXTURE_2D, a.t); gl.bindFramebuffer(gl.FRAMEBUFFER, b.f); gl.uniform2f(UGl.dir, dx, dy); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
          });''')
swap('''          gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, bkG2.t); gl.uniform1i(UDf.glw, 6);''', '''          gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, bkG2.t); gl.uniform1i(UDf.glw, 6);
          gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, bkG4.t); gl.uniform1i(UDf.glw2, 7);''')
swap('      <li><b>7 Dec 2026 · Bokeh glow</b>.',
     '      <li><b>7 Dec 2026 · Bokeh glow, wider</b>. Big, bright lights now flood the frame with haze, as on the Super-Takumar wide open, while small sparkles keep a gentle halo and discs keep a crisper edge.</li>\n      <li><b>7 Dec 2026 · Bokeh glow</b>.')
open(dst, 'w', encoding='utf-8').write(s)
