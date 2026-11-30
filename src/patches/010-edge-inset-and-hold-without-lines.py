# Patch 010 (made by the artifact-comment reply on 30 Nov, reviewed): the pass-1 effects read from 2 pixels inside the
# picture's edge, so a stray bright edge column from the encoder isn't spread; hold-to-compare and the left of Split
# show the plain picture without dropout lines. python3 patch.py in out
import sys
NOTE = ("      <li><b>30 Nov 2026 · Fix: white line down the left edge; dropout lines in hold-to-compare</b>. The line wasn't in the original picture, so it came from the effects: many clips have a stray bright line in their outermost pixel column, left by the encoder and too thin to notice, and the sideways filters (line smear, chroma bleed, colour offset and others) repeat the edge pixel when they read past it, spreading that hairline into a visible strip. The effects now read from 2 pixels inside the edge, so the stray column is never used. Separately, the moving white dropout lines were still showing while holding the picture to compare and on the left of the Split divider; those now show the plain picture as intended.</li>")
R = [
 ("    <ul>", "    <ul>\n" + NOTE),
 ("    if (orig > 0.5 || uv.x < splitX) { gl_FragColor = vec4(S(uv).rgb, 1.0); return; }",
  "    if (orig > 0.5 || uv.x < splitX) { gl_FragColor = vec4(texture2D(tex, vec2(uv.x, 1.0 - uv.y)).rgb, 1.0); return; } // no dropout lines: they are part of the effect"),
 ("  uniform float ghost, first, chroma;",
  "  uniform float ghost, first, chroma;\n"
  "  // the clip's outermost pixel columns and rows are often a stray bright or coloured line left by the encoder,\n"
  "  // too thin to see on their own; every filter here repeats the edge when it reads past it, which spread that line\n"
  "  // into a visible strip. So reads stay 2 source pixels inside the picture\n"
  "  uniform vec2 srcIn;\n"
  "  vec4 srcT(vec2 p){ return texture2D(src, clamp(p, srcIn, 1.0 - srcIn)); }"),
 ("  void main(){\n    vec3 c = texture2D(src, uv).rgb;", "  void main(){\n    vec3 c = srcT(uv).rgb;"),
 ("vec3 sx = texture2D(src, uv + vec2(x * tvs, 0.0)).rgb;", "vec3 sx = srcT(uv + vec2(x * tvs, 0.0)).rgb;"),
 ("vec3 s = toYIQ(texture2D(src, uv - vec2(x * tq, 0.0)).rgb);", "vec3 s = toYIQ(srcT(uv - vec2(x * tq, 0.0)).rgb);"),
 ("vec2 iq = (toYIQ(texture2D(src, uv - off).rgb).yz * 2.0 + toYIQ(texture2D(src, uv - off + dy).rgb).yz + toYIQ(texture2D(src, uv - off - dy).rgb).yz) * 0.25;",
  "vec2 iq = (toYIQ(srcT(uv - off).rgb).yz * 2.0 + toYIQ(srcT(uv - off + dy).rgb).yz + toYIQ(srcT(uv - off - dy).rgb).yz) * 0.25;"),
 ("b = toYIQ(texture2D(src, uv - vec2(0.0, 1.0 / 288.0)).rgb);", "b = toYIQ(srcT(uv - vec2(0.0, 1.0 / 288.0)).rgb);"),
 ("vec3 m = 0.25 * (texture2D(src, bc + bsz * vec2(-0.25, -0.25)).rgb + texture2D(src, bc + bsz * vec2(0.25, -0.25)).rgb\n"
  "                     + texture2D(src, bc + bsz * vec2(-0.25, 0.25)).rgb + texture2D(src, bc + bsz * vec2(0.25, 0.25)).rgb);",
  "vec3 m = 0.25 * (srcT(bc + bsz * vec2(-0.25, -0.25)).rgb + srcT(bc + bsz * vec2(0.25, -0.25)).rgb\n"
  "                     + srcT(bc + bsz * vec2(-0.25, 0.25)).rgb + srcT(bc + bsz * vec2(0.25, 0.25)).rgb);"),
 ("'comp','accRes','vcol'].forEach(n => UA[n]", "'comp','accRes','vcol','srcIn'].forEach(n => UA[n]"),
 ("gl.uniform2f(UA.accRes, SWW, SWH); gl.uniform1f(UA.tvs,", "gl.uniform2f(UA.accRes, SWW, SWH); gl.uniform2f(UA.srcIn, 0, 0); gl.uniform1f(UA.tvs,"),
 ("  const dsc = document.createElement('canvas'), dsx = dsc.getContext('2d', {alpha: false});",
  "  const dsc = document.createElement('canvas'), dsx = dsc.getContext('2d', {alpha: false});\n"
  "  let srcW = 960, srcH = 720; // size of the picture last handed to the graphics card"),
 ("      if (up) { try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, up); } catch(e) {} }",
  "      if (up) {\n"
  "        try { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, up); } catch(e) {}\n"
  "        srcW = up.videoWidth || up.naturalWidth || up.displayWidth || up.width || canvas.width;\n"
  "        srcH = up.videoHeight || up.naturalHeight || up.displayHeight || up.height || canvas.height;\n"
  "      }"),
 ("gl.uniform1f(UA.comp, compv); gl.uniform2f(UA.accRes, accW, accH);",
  "gl.uniform1f(UA.comp, compv); gl.uniform2f(UA.accRes, accW, accH); gl.uniform2f(UA.srcIn, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH));"),
]
s = open(sys.argv[1]).read()
for a, b in R:
    assert s.count(a) == 1, (a[:60], s.count(a))
    s = s.replace(a, b)
open(sys.argv[2], 'w').write(s)
