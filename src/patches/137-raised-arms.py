"""137 · Raised arms and quiet cuts (from the user's Kasuritron export, ref 7662). For Solid Metal Liquid and Kasuritron.
- Above the shoulders, thin things that stick to the head are trimmed (lamp posts, trees). A raised arm is thin too and went
  with them. What the model is sure is bare skin or clothing is now kept.
- Two shots against the same wall differ little (0.074 and up in 7662, while movement within a shot never passed 0.056), and
  the limit was 0.13: the last shot's outline stayed for a moment. Now a jump that stands out from the movement counts too.

usage: python3 137-raised-arms.py in.html out.html   (after 135 or 136)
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


swap("if (!CLO.th || e / 192 / 255 > 0.13) fresh = true;",
     "e /= 192 * 255; if (!CLO.th || e > 0.13 || e > 0.062 && e > 3.5 * (CLO.mv == null ? 1 : CLO.mv)) fresh = true; else CLO.mv = CLO.mv == null ? e : CLO.mv + (e - CLO.mv) * 0.25;")
swap("if (cutThumb && !accFresh && diff / 192 > 0.15) cutAge = 0; else cutAge++;",
     "{ const e = diff / 192, quiet = sgOn() && e > 0.062 && e > 3.5 * (CLO.mv2 == null ? 1 : CLO.mv2); if (cutThumb && !accFresh && (e > 0.15 || quiet)) cutAge = 0; else { cutAge++; if (cutThumb) CLO.mv2 = CLO.mv2 == null ? e : CLO.mv2 + (e - CLO.mv2) * 0.25; } }")
swap("(!keep || i >= top * w || keep[i]) ? 1 : 0;", "(!keep || i >= top * w || keep[i] || st[i * 4 + 2] > 0.5 || st[i * 4 + 1] > 0.5) ? 1 : 0;")

i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>24 Dec 2026 · Raised arms stay on</b>. In Kasuritron and the liquid look, an arm held up beside the head could be taken for a lamp post and disappear into the background; arms now stay whole. After a cut between two shots of the same place, the outline of the shot before no longer lingers for a moment.</li>\n" + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
