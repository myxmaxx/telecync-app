"""115 · Caravaggio: no fine lines on the skin.
7437 (113 in the app): fine diagonal lines over the cheeks, chin and forehead. Isolated in the test render: the depth
light's slope (113) came from the per-pixel turned taps (DS), which print a hatch on smooth skin. The slope now comes
from a wide, steady neighbourhood (8 fixed taps, 0.03 apart): the lines go, the light is the same.
Checked on the 7350 test frames: the high-pass of the skin shows no hatch, and the render differs from 114 only by
render noise elsewhere. The shadows from the depth (113) and the rest of the lamp are untouched; DS stays for any
other use.

usage: python3 115-no-lines-on-skin.py in.html out.html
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


swap("""      float gx = DS(q + vec2(e2.x, 0.0)) - DS(q - vec2(e2.x, 0.0)), gy = DS(q + vec2(0.0, e2.y)) - DS(q - vec2(0.0, e2.y));
      vec3 dn = normalize(vec3(-gx, gy, 0.0) * (0.8 / (2.0 * e2.x)) + vec3(0.0, 0.0, 1.0));""",
     """      // the slope over a wide, steady neighbourhood (per-pixel turned taps printed fine diagonal lines on the skin)
      vec2 ex = vec2(0.03, 0.0), ey = vec2(0.0, 0.03 * asp); float gx = 0.0, gy = 0.0;
      for (int i = 0; i < 8; i++) { float an = float(i) * 0.785398 + 0.2; vec2 o = vec2(cos(an), sin(an) * asp) * 0.02;
        gx += D(q + o + ex) - D(q + o - ex); gy += D(q + o + ey) - D(q + o - ey); }
      gx /= 8.0; gy /= 8.0;
      vec3 dn = normalize(vec3(-gx, gy, 0.0) * (0.8 / (2.0 * ex.x)) + vec3(0.0, 0.0, 1.0));""")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: only what it uses</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: no lines on the skin</b>. Fine diagonal lines on the cheeks, chin and forehead "
     "are gone; the light is the same.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: only what it uses</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
