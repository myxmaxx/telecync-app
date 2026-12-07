"""062 · Bokeh: single glints come out smooth too, and disc edges are clean.

- Seen on the user's dappled-wall clip at full strength: one tiny glint (a pixel or two) still opened into a dotted
  disc, as 061's 4x4 spread is narrower than the gaps between samples on a wide disc. The extra light is now spread
  over an 8x8 patch, worked out at an eighth of the size (about the same work), so even a single-pixel glint is caught
  evenly.
- Disc edges fade over a pixel or so instead of switching on and off, so the rims are clean round edges with no
  hair-like fringe.

usage: python3 062-bokeh-glints.py in.html out.html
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


swap('''  // Bokeh: each bright spot's extra light (a tenth of it), spread over a 4x4 patch at a quarter of the size, so the
  // disc samples can't miss a small spot; the total light stays the same''', '''  // Bokeh: each bright spot's extra light (a tenth of it), spread over an 8x8 patch at an eighth of the size, so the
  // disc samples can't miss even a single-pixel glint; the total light stays the same''')
swap('''    for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) {
      vec2 p = uv + (vec2(float(i), float(j)) - 1.5) * tx;''', '''    for (int j = 0; j < 8; j++) for (int i = 0; i < 8; i++) {
      vec2 p = uv + (vec2(float(i), float(j)) - 3.5) * tx;''')
swap("    gl_FragColor = vec4(min(e / 16.0, vec3(1.0)), 1.0);", "    gl_FragColor = vec4(min(e / 64.0, vec3(1.0)), 1.0);")
swap("          const qw = Math.max(4, accW >> 2), qh = Math.max(4, accH >> 2);", "          const qw = Math.max(4, accW >> 3), qh = Math.max(4, accH >> 3);")
# soft disc edges (bokeh branch only; the plain Depth of field pass is unchanged)
swap('''        float ds = texture2D(dep, p).r, cs = coc(ds);
        float k = step(r, cs) * (ds >= d0 - 0.03 ? 1.0 : step(r, c0));
        // where this pixel sits in that sample's disc''', '''        float ds = texture2D(dep, p).r, cs = coc(ds);
        // the disc's edge fades over about a pixel and a half, so rims are clean rather than fringed
        float k = clamp((cs - r) / ee + 0.5, 0.0, 1.0) * (ds >= d0 - 0.03 ? 1.0 : clamp((c0 - r) / ee + 0.5, 0.0, 1.0));
        // where this pixel sits in that sample's disc''')
swap('''      vec3 c = texture2D(src, q).rgb, a = c * c + 10.0 * texture2D(hi, q).rgb; float w = 1.0;''', '''      vec3 c = texture2D(src, q).rgb, a = c * c + 10.0 * texture2D(hi, q).rgb; float w = 1.0, ee = 0.6 * ins.x;''')
swap('      <li><b>7 Dec 2026 · Bokeh, even</b>.',
     '      <li><b>7 Dec 2026 · Bokeh, glints</b>. Even a single tiny glint now opens into a smooth disc, and disc edges are clean round edges with no hair-like fringe.</li>\n      <li><b>7 Dec 2026 · Bokeh, even</b>.')
open(dst, 'w', encoding='utf-8').write(s)
