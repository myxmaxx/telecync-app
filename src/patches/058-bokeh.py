"""058 · Lens: Bokeh, after the Super-Takumar 50mm f/1.4 (8-element) wide open.

- New Lens control, Bokeh (with Depth of field on). Small bright points in the blur (lights, sparkles on water, sun
  through leaves) become soft discs with brighter rims, squashed into cat's eyes towards the edges of the frame. Out
  of focus lines pick up the lens's faint doubled edge from the rims. Matched by eye to the user's sample photos
  from this lens; to be fine-tuned against the user's own shots on an X-T30.
- Built into the Depth of field pass: in linear light, bright samples are lifted so they carry into discs, each
  sample is weighted by where this pixel sits in its disc (rim) and whether the disc's cat's-eye cut reaches it;
  48 samples, turned per pixel so disc edges stay smooth. Only points brighter than their surroundings, and
  themselves out of focus, are lifted, so a sharp face or a white wall is left alone.
- Bokeh also opens the blur up to 1.8 times, as the lens wide open at f/1.4, so the discs have room to show.
- Bokeh at 0 runs the old pass unchanged. Lens settings survive presets, as before.

usage: python3 058-bokeh.py in.html out.html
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


swap("      ['tpull',    'Focus pull',         0, 1,   0.01],",
     "      ['tpull',    'Focus pull',         0, 1,   0.01],\n      ['tbok',     'Bokeh',              0, 1,   0.01],")
swap("tdof:0,tfoc:0,tpull:0};", "tdof:0,tfoc:0,tpull:0,tbok:0};")
swap("const LENS = ['tdof', 'tfoc', 'tpull'];", "const LENS = ['tdof', 'tfoc', 'tpull', 'tbok'];")
swap('const HELP = {"tfoc": ',
     'const HELP = {"tbok": "With Depth of field: small bright points in the blur, such as lights, sparkles on water or sun through leaves, become soft discs with brighter rims, squashed into cat\'s eyes towards the edges. <b>After a Super-Takumar 50mm f/1.4 wide open.</b> Needs bright points behind the subject; on a plain background it changes little.", "tfoc": ')
swap("(P.tdof || 0) + '|' + (P.tfoc || 0) + '|' + (P.tpull || 0);",
     "(P.tdof || 0) + '|' + (P.tfoc || 0) + '|' + (P.tpull || 0) + '|' + (P.tbok || 0);")
swap("UDf = {}; ['src','dep','amt','foc','asp','ins'].forEach",
     "UDf = {}; ['src','dep','amt','foc','asp','ins','bok'].forEach")
swap("gl.uniform1f(UDf.amt, 0.012 * P.tdof / 0.7); gl.uniform1f(UDf.foc, foc);",
     "gl.uniform1f(UDf.amt, 0.012 * P.tdof / 0.7 * (1 + 0.8 * (P.tbok || 0))); gl.uniform1f(UDf.bok, P.tbok || 0); gl.uniform1f(UDf.foc, foc);")
swap('''  uniform float amt, foc, asp;
  uniform vec2 ins; // stay 2 source pixels inside the picture, as pass 1 does, so a stray edge line isn't spread
  float coc(float d){ return clamp(abs(d - foc) / 0.35, 0.0, 1.0) * amt; }
  void main(){
    vec2 q = clamp(vec2(uv.x, 1.0 - uv.y), ins, 1.0 - ins);
    float d0 = texture2D(dep, q).r, c0 = coc(d0);
    vec3 a = texture2D(src, q).rgb; float w = 1.0;''', '''  uniform float amt, foc, asp, bok;
  uniform vec2 ins; // stay 2 source pixels inside the picture, as pass 1 does, so a stray edge line isn't spread
  float coc(float d){ return clamp(abs(d - foc) / 0.35, 0.0, 1.0) * amt; }
  // bokeh: linear light with bright points lifted, so they carry into discs
  // only points brighter than the area round this pixel (L), and only where they are themselves blurred, so a sharp
  // face or a plain white wall is left alone
  float L = 0.0;
  vec3 lift(vec3 c, float cs){
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
    float h = smoothstep(0.62, 1.0, l) * smoothstep(0.06, 0.3, l - L) * clamp(cs / (0.3 * amt), 0.0, 1.0);
    return c * c * (1.0 + 10.0 * bok * h * h);
  }
  void main(){
    vec2 q = clamp(vec2(uv.x, 1.0 - uv.y), ins, 1.0 - ins);
    float d0 = texture2D(dep, q).r, c0 = coc(d0);
    if (bok > 0.0) {
      // turned per pixel (a gradient noise, no sin) so disc edges come out smooth rather than spiky
      float rot = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));
      for (int j = 0; j < 12; j++) {
        float an = float(j) * 0.5236 + rot;
        L += dot(texture2D(src, clamp(q + vec2(cos(an), sin(an) * asp) * amt * 0.7, ins, 1.0 - ins)).rgb, vec3(0.2126, 0.7152, 0.0722));
      }
      L /= 12.0;
      vec3 a = lift(texture2D(src, q).rgb, c0); float w = 1.0;
      for (int i = 0; i < 48; i++) {
        float fi = float(i) + 0.5, nr = sqrt(fi / 48.0), r = nr * amt, an = fi * 2.39996 + rot;
        vec2 o = vec2(cos(an), sin(an));
        vec2 p = clamp(q + vec2(o.x, o.y * asp) * r, ins, 1.0 - ins);
        float ds = texture2D(dep, p).r, cs = coc(ds);
        float k = step(r, cs) * (ds >= d0 - 0.03 ? 1.0 : step(r, c0));
        // where this pixel sits in that sample's disc: brighter towards the rim, and cut to a cat's eye off-centre
        float u = r / max(cs, 1e-5);
        float rim = 1.0 + 2.0 * smoothstep(0.72, 1.0, u);
        float cut = 1.0 - smoothstep(0.9, 1.05, length(0.4 * (p * 2.0 - 1.0) - o * u));
        k *= mix(1.0, rim * cut, bok);
        a += lift(texture2D(src, p).rgb, cs) * k; w += k;
      }
      vec3 m = a / w;
      gl_FragColor = vec4(sqrt(min(m, vec3(1.0))), 1.0);
      return;
    }
    vec3 a = texture2D(src, q).rgb; float w = 1.0;''')
swap('      <li><b>7 Dec 2026 · Copy settings</b>.',
     "      <li><b>7 Dec 2026 · Bokeh</b>. New in Lens, with Depth of field on: small bright points in the blur, such as lights, sparkles on water or sun through leaves, become soft discs with brighter rims, squashed into cat's eyes towards the edges, after a Super-Takumar 50mm f/1.4 wide open.</li>\n      <li><b>7 Dec 2026 · Copy settings</b>.")
open(dst, 'w', encoding='utf-8').write(s)
