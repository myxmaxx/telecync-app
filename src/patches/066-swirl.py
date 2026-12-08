"""066 · Lens: Swirl, after the Super-Takumar wide open on full frame.

- New Lens control, Swirl (with Depth of field and Bokeh on). From the user's sample of a fern shot on a
  Super-Takumar 50mm f/1.4 (the background seems to spin round the frame): out-of-focus discs lean into mild ovals
  lying along circles round the middle, more so towards the edges; the blur grows a little towards the corners (an
  old lens focuses on a slightly curved surface); and discs that aren't blown out get bright outlines, so blurred
  stems and leaves pick up the doubled, busy edges of the sample. Blown-out discs stay smooth, as in the user's own
  shots of lights (a clipped disc can't show its edge).
- About 0.5 is the Super-Tak on full film; 1 is a strong, Helios-like spin. At 0 nothing changes.
- Same blur, samples placed differently: no extra cost to speak of.

usage: python3 066-swirl.py in.html out.html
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


swap("      ['tbok',     'Bokeh',              0, 1,   0.01],",
     "      ['tbok',     'Bokeh',              0, 1,   0.01],\n      ['tswl',     'Swirl',              0, 1,   0.01],")
swap("tdof:0,tfoc:0,tpull:0,tbok:0};", "tdof:0,tfoc:0,tpull:0,tbok:0,tswl:0};")
swap("const LENS = ['tdof', 'tfoc', 'tpull', 'tbok'];", "const LENS = ['tdof', 'tfoc', 'tpull', 'tbok', 'tswl'];")
swap('const HELP = {"tbok": ',
     'const HELP = {"tswl": "With Depth of field and Bokeh: the blurred background seems to spin round the picture. Out-of-focus discs lean into ovals along circles round the middle, the corners blur a little more, and discs that aren\'t blown out get bright outlines. <b>About 50 is a Super-Takumar wide open on film; 100 is a strong, dizzy spin.</b>", "tbok": ')
swap("(P.tpull || 0) + '|' + (P.tbok || 0);", "(P.tpull || 0) + '|' + (P.tbok || 0) + '|' + (P.tswl || 0);")
swap("    UDf = {}; ['src','dep','low','hi','glw','glw2','amt','foc','asp','ins','bok'].forEach",
     "    UDf = {}; ['src','dep','low','hi','glw','glw2','amtU','foc','asp','ins','bok','sw'].forEach")
swap("        gl.uniform1f(UDf.amt, bAmt); gl.uniform1f(UDf.bok, P.tbok || 0);",
     "        gl.uniform1f(UDf.amtU, bAmt); gl.uniform1f(UDf.sw, P.tswl || 0); gl.uniform1f(UDf.bok, P.tbok || 0);")
# shader
swap('''  uniform sampler2D src, dep, low, hi, glw, glw2;
  uniform float amt, foc, asp, bok;''', '''  uniform sampler2D src, dep, low, hi, glw, glw2;
  uniform float amtU, foc, asp, bok, sw;
  float amt;   // the blur's size here: amtU, grown towards the edges by Swirl''')
swap('''  void main(){
    vec2 q = clamp(vec2(uv.x, 1.0 - uv.y), ins, 1.0 - ins);
    float d0 = texture2D(dep, q).r, c0 = coc(d0);
    if (bok > 0.0) {''', '''  void main(){
    amt = amtU;
    vec2 q = clamp(vec2(uv.x, 1.0 - uv.y), ins, 1.0 - ins);
    float d0 = texture2D(dep, q).r, c0 = coc(d0);
    if (bok > 0.0) {
      // Swirl: where this pixel sits from the middle; the blur grows towards the corners (a curved field)
      vec2 pc = q * 2.0 - 1.0; float rq = length(pc);
      vec2 rd = rq > 0.001 ? pc / rq : vec2(1.0, 0.0), tg = vec2(-rd.y, rd.x);
      amt = amtU * (1.0 + 0.5 * sw * rq * rq); c0 = coc(d0);''')
swap('''        vec2 p = clamp(q + vec2(o.x, o.y * asp) * r, ins, 1.0 - ins);
        float ds = texture2D(dep, p).r, cs = coc(ds);
        // the disc's edge fades''', '''        // Swirl: each disc a mild oval lying along circles round the middle, more so towards the edges
        vec2 os = rd * (dot(o, rd) * (1.0 - 0.3 * sw * rq)) + tg * (dot(o, tg) * (1.0 + 0.35 * sw * rq));
        vec2 p = clamp(q + vec2(os.x, os.y * asp) * r, ins, 1.0 - ins);
        float ds = texture2D(dep, p).r, cs = coc(ds);
        // the disc's edge fades''')
swap('''        float rim = 1.0 + 0.4 * smoothstep(0.72, 1.0, u);
        float cut = 1.0 - smoothstep(0.9, 1.05, length(0.4 * (p * 2.0 - 1.0) - o * u));
        k *= mix(1.0, rim * cut, bok);
        c = texture2D(src, p).rgb;''', '''        c = texture2D(src, p).rgb;
        // with Swirl, discs that aren't blown out get bright outlines (a clipped disc can't show its edge); the rim
        // ramps in gently so it reads as an outline rather than a ring of grain
        float lp = dot(c, vec3(0.2126, 0.7152, 0.0722));
        float rim = 1.0 + (0.4 + 2.0 * sw * (1.0 - smoothstep(0.9, 0.99, lp))) * smoothstep(mix(0.72, 0.6, sw), 1.0, u);
        float cut = 1.0 - smoothstep(0.9, 1.05, length(0.4 * (p * 2.0 - 1.0) - o * u));
        k *= mix(1.0, rim * cut, bok);''')
swap('      <li><b>8 Dec 2026 · Bokeh, the right way up</b>.',
     '      <li><b>8 Dec 2026 · Swirl</b>. New in Lens, with Depth of field and Bokeh on: the blurred background seems to spin round the picture, as on a Super-Takumar wide open on film. Discs lean into ovals along circles round the middle, the corners blur a little more, and discs that aren\'t blown out get bright outlines. About 50 is the Takumar; 100 is a strong, dizzy spin.</li>\n      <li><b>8 Dec 2026 · Bokeh, the right way up</b>.')
open(dst, 'w', encoding='utf-8').write(s)
