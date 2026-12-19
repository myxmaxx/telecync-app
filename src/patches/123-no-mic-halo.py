"""123 · Caravaggio: no halo on the mic.
7464 / 7466: the mic's grey fur went dark in the middle with a pale ring round it, like a cut-out on her hand.
Cause: an older eye fix darkened anything bluish by up to two thirds (alb *= 1 - 0.65 * smoothstep(0, 0.06, b - r)) to
stop pale eyes turning khaki; the blue-grey fur went nearly black and its paler tips did not, leaving the ring. It also
darkened the teal jumper. The eyes are now held by 121 (the irises keep the footage's colour), so the line goes.
Mock mic-halo.jpg; at the usual settings the frame differs by under one level in 255. The user: "Yes".

Isolation on 7350 (usual settings): removing the melt, the head shade, the wide edge, the hair rim or the footage
form all left the ring; removing this one line took it away. Pale eyes stay matched by 121, which holds the colour of
both irises from the face model's two iris points.

The jumper's teal and any blue-grey cloth keep their own darkness again; the varnish still holds cool hues down.

Checked on 7350 frame 7 (b07) at the usual settings and with the lamp on the right.

The ring showed most on a dark mic against skin; on a dark background it was hidden.

usage: python3 123-no-mic-halo.py in.html out.html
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


swap("    // the eyes keep their own colour (pale eyes otherwise turn khaki)\n"
     "    alb *= 1.0 - 0.65 * smoothstep(0.0, 0.06, pic.b - pic.r);\n", "")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: ears</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: no halo on the mic</b>. Blue-grey things (the mic's fur, a teal jumper) are no "
     "longer darkened, so the mic stays grey fluff instead of a dark disc with a pale ring.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: ears</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
