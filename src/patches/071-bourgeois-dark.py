"""071 · Bourgeois on dark clips: no more crushed shadows.

- Rich print's deep blacks and dense midtones were matched on a bright park, so on an already dark clip (dusk
  water, deep shade) they pushed the picture almost to black. It now looks at how bright the scene is (the
  same slow running average the camcorder exposure uses) and, as the scene gets darker, eases off the black
  point and the extra density, so dark clips keep their shadow detail. Bright scenes are unchanged.

usage: python3 071-bourgeois-dark.py in.html out.html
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


swap("""      x = pow(max((x - 0.04) / 0.96, 0.0), vec3(1.25));""",
"""      // on a dark scene (average below about 0.3) ease off the black point and the density, so it isn't crushed
      float dk = 1.0 - smoothstep(0.18, 0.30, dot(texture2D(avgSTex, vec2(0.5)).rgb, vec3(0.299, 0.587, 0.114)));
      float bp = 0.04 * (1.0 - dk);
      x = pow(max((x - bp) / (1.0 - bp), 0.0), vec3(1.25 - 0.4 * dk));""")
swap("    if ((P.rbloom > 0 || P.haze > 0 || P.expo > 0 || P.abl > 0) && !showOrig) {",
     "    if ((P.rbloom > 0 || P.haze > 0 || P.expo > 0 || P.abl > 0 || P.rich > 0) && !showOrig) {")
swap('      <li><b>10 Dec 2026 · Bourgeois</b> (Film).',
     '      <li><b>10 Dec 2026 · Bourgeois on dark clips</b>. Rich print no longer crushes dark footage to black: on a dark scene it eases off the deep blacks so the shadows keep their detail. Bright scenes look the same as before.</li>\n      <li><b>10 Dec 2026 · Bourgeois</b> (Film).')
open(dst, 'w', encoding='utf-8').write(s)
