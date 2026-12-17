"""104 · Caravaggio: smooth cast shadows.
The user's 7385 (Caravaggio on 7350, 1080 square, Follow face off): inside the nose's shadow the cheek looked speckled,
like dirty skin. 102 offsets the march's steps at each texel (fixed steps print streaks), which leaves a fine grain in
the 320-texel shadow; with a large face the grain is enlarged to blotches, and the small cross read in the Caravaggio
pass didn't hide it.
- The shadow is blurred in two passes (across, then down; 9 taps, about +-6 texels) on its own small texture before
  the Caravaggio pass reads it: the grain goes and the edge softens a little, as a lamp's would.
The user's 7387 (same clip, Light from 0.45, Light height 0, Spread 0.6): a shadow on the right side of the forehead.
Not the cast shadows: the rounded head (096) curved away above the brows like an egg, so with a level lamp the top of
the forehead counted as turned away; inside the face mesh the face-shape term partly lifted it, outside (near the
hairline) it didn't, leaving a patch with an edge.
- The rounded head is flatter above the brows (its height there taken at 0.45): the forehead stays lit to the hairline,
  only the temple on the far side turns to shade.

usage: python3 104-smooth-cast-shadows.py in.html out.html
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


# ---- the blur pass ----
swap("  let progCast = null, UCc = null, castFB = null, hFB = null, castW = 0, castH = 0, castBox = null;",
     "  const fsCastBlur = `\n"
     "  precision highp float;\n"
     "  varying vec2 uv;\n"
     "  uniform sampler2D t;\n"
     "  uniform vec2 st;\n"
     "  void main(){\n"
     "    vec2 q = vec2(uv.x, 1.0 - uv.y);\n"
     "    float v = 0.2 * texture2D(t, q).r;\n"
     "    v += 0.175 * (texture2D(t, q + st).r + texture2D(t, q - st).r);\n"
     "    v += 0.125 * (texture2D(t, q + 2.0 * st).r + texture2D(t, q - 2.0 * st).r);\n"
     "    v += 0.075 * (texture2D(t, q + 3.0 * st).r + texture2D(t, q - 3.0 * st).r);\n"
     "    v += 0.025 * (texture2D(t, q + 4.0 * st).r + texture2D(t, q - 4.0 * st).r);\n"
     "    gl_FragColor = vec4(v, 0.0, 0.0, 1.0);\n"
     "  }`;\n"
     "  let progCastBlur = null, UCb = null;\n"
     "  let progCast = null, UCc = null, castFB = null, hFB = null, castW = 0, castH = 0, castBox = null;")
swap(" try { progCast = mkProg(fsCast);",
     " try { progCastBlur = mkProg(fsCastBlur); UCb = {t: gl.getUniformLocation(progCastBlur, 't'), st: gl.getUniformLocation(progCastBlur, 'st')}; } catch (e) { progCastBlur = null; }"
     " try { progCast = mkProg(fsCast);")
# hFB (the height) is free once the shadow is made: blur across into it, then down back into castFB
swap("      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.activeTexture(gl.TEXTURE0); castBox = fbox;",
     "      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);\n"
     "      // soften: the steps' per-texel offsets leave a grain that a large face would show as blotches\n"
     "      if (progCastBlur) {\n"
     "        gl.useProgram(progCastBlur); gl.uniform1i(UCb.t, 3);\n"
     "        gl.bindFramebuffer(gl.FRAMEBUFFER, hFB.f); gl.bindTexture(gl.TEXTURE_2D, castFB.t); gl.uniform2f(UCb.st, 1.5 / CW, 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);\n"
     "        gl.bindFramebuffer(gl.FRAMEBUFFER, castFB.f); gl.bindTexture(gl.TEXTURE_2D, hFB.t); gl.uniform2f(UCb.st, 0, 1.5 / CH); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);\n"
     "      }\n"
     "      gl.activeTexture(gl.TEXTURE0); castBox = fbox;")

# ---- a flatter forehead on the rounded head ----
swap("      vec3 hn = normalize(vec3(hp.x, -hp.y, sqrt(max(0.0, 1.0 - min(hr * hr, 1.0))) + 0.05));",
     "      float hy = hp.y < 0.0 ? hp.y * 0.45 : hp.y;   // a forehead is much flatter than an egg: little curve above the brows\n"
     "      vec3 hn = normalize(vec3(hp.x, -hy, sqrt(max(0.0, 1.0 - min(hp.x * hp.x + hy * hy, 1.0))) + 0.05));")

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Keep the clip</b>",
     "      <li><b>18 Dec 2026 · Caravaggio: smooth shadows</b>. The shadows the nose and brow throw are now smooth: on a "
     "large face they showed a speckle, like dirty skin, inside the shadow. Their edges are a little softer too. With a "
     "level lamp the top of the forehead no longer falls into shadow near the hairline.</li>\n"
     "      <li><b>18 Dec 2026 · Keep the clip</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
