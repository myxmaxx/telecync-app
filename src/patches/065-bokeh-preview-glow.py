"""065 · Bokeh: the right way up. Fixes an upside-down preview and lifted highlights in the wrong places.

- Seen on the user's phone, adjusting Bokeh on a photo: the picture turned upside down, with patches of sky painted
  over the subject. Cause: everything this app draws into its own buffers is stored upside down (the shared vertex
  shader flips uv), and the Bokeh helper copies (the soft copy, the spread highlights, the glow, and the half-size
  preview) were read back as if they weren't. So the half-size preview came out upside down, and since 059 the
  highlights have been judged, lifted and glowed from the mirror-image place in the frame. All of them are now read
  the right way up. (Earlier tests ran outside the app, without the flip, which is why they looked right.)
- Also: while previewing, the glow no longer stops in a stepped line where the picture comes into focus.

(first written as:)
065 · Bokeh: no stepped edge where the glow meets sharp parts, while previewing.

- Seen on the user's dappled-wall clip after 064: a jagged, stepped line where the glow's haze stopped at the edge of
  the dark door frame. While previewing (and in a real-time recording), the blur is worked out at half size and the
  sharp parts are taken from the full picture, but the glow was only on the half-size part, so it stopped dead at
  the edge of focus. The sharp parts now get the same glow.

usage: python3 065-bokeh-preview-glow.py in.html out.html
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


swap('''  uniform sampler2D src, dep, hlf;
  uniform float amt, foc, px;
  uniform vec2 ins;
  float coc(float d){ return clamp(abs(d - foc) / 0.35, 0.0, 1.0) * amt; }
  void main(){
    vec2 q = clamp(vec2(uv.x, 1.0 - uv.y), ins, 1.0 - ins);
    float c0 = coc(texture2D(dep, q).r);
    gl_FragColor = vec4(mix(texture2D(src, q).rgb, texture2D(hlf, uv).rgb, smoothstep(0.5 * px, 2.5 * px, c0)), 1.0);''', '''  uniform sampler2D src, dep, hlf, glw, glw2;
  uniform float amt, foc, px, bok, asp;
  uniform vec2 ins;
  float coc(float d){ return clamp(abs(d - foc) / 0.35, 0.0, 1.0) * amt; }
  void main(){
    vec2 q = clamp(vec2(uv.x, 1.0 - uv.y), ins, 1.0 - ins);
    float c0 = coc(texture2D(dep, q).r);
    // the sharp parts get the same glow as the blurred ones (as in fsDof), so the haze doesn't stop at the edge of focus
    vec2 g1 = vec2(0.25 * amt, 0.25 * amt * asp), g2 = 2.5 * g1, f = vec2(q.x, 1.0 - q.y);   // glow buffers are stored flipped
    float gn = 0.25 * (texture2D(glw, f + g1).a + texture2D(glw, f - g1).a + texture2D(glw, f + vec2(g1.x, -g1.y)).a + texture2D(glw, f + vec2(-g1.x, g1.y)).a);
    float gw = 0.25 * (texture2D(glw2, f + g2).a + texture2D(glw2, f - g2).a + texture2D(glw2, f + vec2(g2.x, -g2.y)).a + texture2D(glw2, f + vec2(-g2.x, g2.y)).a);
    vec3 gs = bok * 0.5 * (1.5 * gn + 8.0 * gw) * vec3(1.0, 0.97, 0.92), c = texture2D(src, q).rgb;
    vec3 sharp = sqrt(min(c * c + 0.45 * (1.0 - exp(-gs / 0.45)), vec3(1.0)));
    // the half-size blur was drawn by this app, so it is stored flipped like everything else
    gl_FragColor = vec4(mix(sharp, texture2D(hlf, vec2(uv.x, 1.0 - uv.y)).rgb, smoothstep(0.5 * px, 2.5 * px, c0)), 1.0);''')
# fsHi: the soft copy is stored flipped
swap("        float Ls = dot(texture2D(low, p).rgb, vec3(0.2126, 0.7152, 0.0722)), cs = coc(texture2D(dep, p).r);",
     "        float Ls = dot(texture2D(low, vec2(p.x, 1.0 - p.y)).rgb, vec3(0.2126, 0.7152, 0.0722)), cs = coc(texture2D(dep, p).r);")
# fsDof: spread highlights and glow are stored flipped
swap("      vec3 c = texture2D(src, q).rgb, a = c * c + 10.0 * texture2D(hi, q).rgb; float w = 1.0, ee = 0.6 * ins.x;",
     "      vec3 c = texture2D(src, q).rgb, a = c * c + 10.0 * texture2D(hi, vec2(q.x, 1.0 - q.y)).rgb; float w = 1.0, ee = 0.6 * ins.x;")
swap("        a += (c * c + 10.0 * texture2D(hi, p).rgb) * k; w += k;",
     "        a += (c * c + 10.0 * texture2D(hi, vec2(p.x, 1.0 - p.y)).rgb) * k; w += k;")
swap('''      vec2 g1 = vec2(0.25 * amt, 0.25 * amt * asp), g2 = 2.5 * g1;
      float gn = 0.25 * (texture2D(glw, q + g1).a + texture2D(glw, q - g1).a + texture2D(glw, q + vec2(g1.x, -g1.y)).a + texture2D(glw, q + vec2(-g1.x, g1.y)).a);
      float gw = 0.25 * (texture2D(glw2, q + g2).a + texture2D(glw2, q - g2).a + texture2D(glw2, q + vec2(g2.x, -g2.y)).a + texture2D(glw2, q + vec2(-g2.x, g2.y)).a);''', '''      vec2 g1 = vec2(0.25 * amt, 0.25 * amt * asp), g2 = 2.5 * g1, f = vec2(q.x, 1.0 - q.y);   // glow buffers are stored flipped
      float gn = 0.25 * (texture2D(glw, f + g1).a + texture2D(glw, f - g1).a + texture2D(glw, f + vec2(g1.x, -g1.y)).a + texture2D(glw, f + vec2(-g1.x, g1.y)).a);
      float gw = 0.25 * (texture2D(glw2, f + g2).a + texture2D(glw2, f - g2).a + texture2D(glw2, f + vec2(g2.x, -g2.y)).a + texture2D(glw2, f + vec2(-g2.x, g2.y)).a);''')
swap("    UDm = {}; ['src','dep','hlf','amt','foc','px','ins'].forEach", "    UDm = {}; ['src','dep','hlf','glw','glw2','amt','foc','px','ins','bok','asp'].forEach")
swap('''          gl.uniform1i(UDm.src, 0); gl.uniform1i(UDm.dep, 2); gl.uniform1i(UDm.hlf, 3);''', '''          gl.uniform1i(UDm.src, 0); gl.uniform1i(UDm.dep, 2); gl.uniform1i(UDm.hlf, 3); gl.uniform1i(UDm.glw, 6); gl.uniform1i(UDm.glw2, 7);
          gl.uniform1f(UDm.bok, P.tbok || 0); gl.uniform1f(UDm.asp, accW / Math.max(1, accH));''')
swap('      <li><b>7 Dec 2026 · Bokeh glow, wider</b>.',
     '      <li><b>8 Dec 2026 · Bokeh, the right way up</b>. Adjusting Bokeh no longer turns the picture upside down, and bright points are now lifted and glow where they really are (they were being taken from the mirror-image place in the frame). The glow also no longer stops in a stepped line where the picture comes into focus.</li>\n      <li><b>7 Dec 2026 · Bokeh glow, wider</b>.')
open(dst, 'w', encoding='utf-8').write(s)
