"""040 · Tape wobble no longer shows the edge of the picture.

The time-base wobble sways the picture up to 0.45% of its width; where it swayed left, a thin dark line showed down
the right edge (seen on the VHS preset, which has Tape wobble at 25). The picture is now zoomed in by just the
amount the wobble can move it, so the edges stay covered at any setting. At 25 that is about 0.25%, too little to see.

usage: python3 040-wobble-edge.py in.html out.html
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


swap("    if (wob > 0.0) t.x += wob * (0.0035 * sin(time * 1.3 + t.y * 2.5) + 0.002 * (vnoise(vec2(time * 3.0, t.y * 3.0)) - 0.5));",
     "    // zoomed in by as much as it can sway (plus a pixel or two), so no edge shows\n"
     "    if (wob > 0.0) t.x = 0.5 + (t.x - 0.5) * (1.0 - wob * 0.0055 * 2.0) + wob * (0.0035 * sin(time * 1.3 + t.y * 2.5) + 0.002 * (vnoise(vec2(time * 3.0, t.y * 3.0)) - 0.5));")

swap("      <li><b>7 Dec 2026 · Focus point and Focus pull</b>",
     "      <li><b>7 Dec 2026 · Tape wobble edge</b>. Tape wobble no longer shows a thin dark line down the edge of the picture: the picture is zoomed in by just the amount it can sway (at 25, about a quarter of a percent).</li>\n"
     "      <li><b>7 Dec 2026 · Focus point and Focus pull</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
