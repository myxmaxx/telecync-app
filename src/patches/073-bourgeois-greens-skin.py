"""073 · Bourgeois: summer greens stay olive, deeper skin kept truer.

- Greens were all turned the same amount towards gold. The bench park's dull, bluish greens landed on olive-gold,
  but summer grass and leaves are already yellowish, so they carried on to orange-gold and looked like autumn.
  Greens now move towards an olive-gold target instead, so already-yellow greens only move a little.
- Skin protection now covers the redder end of skin colour too and gives skin a gentler curve; it lets a little
  more of the rich colour through than 072 (the warmth the user picked on the deep-skin test), evenly for every tone.
- The bench park changes by about 1.4%: grass and trees a touch greener.

usage: python3 073-bourgeois-greens-skin.py in.html out.html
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


swap("float sk = hueNear(hsv.x, 20.0 / 360.0, 18.0 / 360.0)", "float sk = hueNear(hsv.x, 18.0 / 360.0, 24.0 / 360.0)")
swap("      hsv.x = fract(hsv.x - (g * 48.0 + b * 16.0) / 360.0);\n      hsv.y = sv * (1.0 + (0.5 * (1.0 - b) + 0.4 * o) * (1.0 - 0.85 * sk));",
     "      // greens move towards olive-gold (about 50 degrees), so already-yellow summer greens only move a little\n"
     "      hsv.x = fract(hsv.x - (g * clamp((hsv.x * 360.0 - 50.0) * 0.92, 0.0, 48.0) + b * 16.0) / 360.0);\n"
     "      hsv.y = sv * (1.0 + (0.5 * (1.0 - b) + 0.4 * o) * (1.0 - 0.665 * sk));")
swap("(1.0 - 0.6 * sk) * (vec3(1.04, 0.98, 0.84) - 1.0)", "(1.0 - 0.56 * sk) * (vec3(1.04, 0.98, 0.84) - 1.0)")
swap("      float lc = pow(max((l0 - bp) / (1.0 - bp), 0.0), gm);", "      float lc = pow(max((l0 - bp) / (1.0 - bp), 0.0), gm - 0.05); // a touch gentler curve on skin")
swap("      x = mix(x, xl, 0.8 * sk);", "      x = mix(x, xl, 0.63 * sk);")
swap('      <li><b>10 Dec 2026 · Bourgeois keeps skin natural</b>.',
     '      <li><b>10 Dec 2026 · Bourgeois: summer greens, deeper skin</b>. Summer grass and leaves no longer turn autumn orange: greens now move towards olive-gold, so greens that are already yellowish only move a little. Skin protection also covers the redder end of skin colour, so deeper skin in daylight keeps its brightness, with a little of the rich warmth let through on every skin tone.</li>\n      <li><b>10 Dec 2026 · Bourgeois keeps skin natural</b>.')
open(dst, 'w', encoding='utf-8').write(s)
