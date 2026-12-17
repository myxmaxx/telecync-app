"""105 · Caravaggio: no line on the cheek.
The user's 7395/7396 (7350, Light from 0.45, Light height 0, Chiaroscuro 0, Spread 0.6, Follow face off): a shadow line
down the cheek, from under the eye to the jaw: "needs to be faded in". Not in the footage, not the face mesh's terms
(each switched off in turn: no change): the rounded head (096). Its surface, a half-ellipsoid with height
sqrt(1 - r^2), turns side-on suddenly near its rim, so the light falls off in a narrow band there; with the face
turned, the rim lands on the cheek and the band prints as a line.
- The rounded head's height is now 1 - 0.55 r^2 (at least 0.12): it turns away gradually all the way out, so the shade
  comes in softly across the cheek. A strong side light still gives the same shadow side.

usage: python3 105-soft-cheek-edge.py in.html out.html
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


swap("      vec3 hn = normalize(vec3(hp.x, -hy, sqrt(max(0.0, 1.0 - min(hp.x * hp.x + hy * hy, 1.0))) + 0.05));",
     "      // (no sudden turn near the edge: a half-ellipsoid turns side-on in a narrow band, which printed a line on a turned cheek)\n"
     "      float r2 = min(hp.x * hp.x + hy * hy, 1.6); vec3 hn = normalize(vec3(hp.x, -hy, max(0.12, 1.0 - 0.55 * r2)));")

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Caravaggio: smooth shadows</b>",
     "      <li><b>18 Dec 2026 · Caravaggio: no line on the cheek</b>. When the face turns, the shade now comes in "
     "gradually across the cheek instead of starting at a line from the eye to the jaw.</li>\n"
     "      <li><b>18 Dec 2026 · Caravaggio: smooth shadows</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
