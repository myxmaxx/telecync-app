"""085 · Chronophotography: the plate no longer flips upside down every frame.
The shared vertex shader runs uv.y downwards (uv.y = 1 at the bottom of the target), so a pass that reads its own
target's texture at uv reads it upside down. The state pass read the old plate at uv, so the plate turned over on every
frame and every pose printed twice, once mirrored (the user's 7311). The plate is now read where the pixel itself sits
(q, which is the target's own texture coordinate), in the state pass and in the print.

usage: python3 085-chrono-flip.py in.html out.html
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


swap("  // the state, in its own coordinates (uv): r the plate,",
     "  // the state, read where the pixel sits (q: uv runs downwards, so reading a target at uv turns it over): r the plate,")
swap("    vec4 s = reset > 0.5 ? vec4(0.0) : texture2D(st, uv);", "    vec4 s = reset > 0.5 ? vec4(0.0) : texture2D(st, q);")
swap("    float v = LIVE(q, uv);", "    float v = LIVE(q, q);")
swap("      // light meets dark (q runs down, uv up)\n", "      // light meets dark\n")
swap("      float gx = LIVE(q + dx, uv + dx) - LIVE(q - dx, uv - dx), gy = LIVE(q + dy, uv - dy) - LIVE(q - dy, uv + dy);",
     "      float gx = LIVE(q + dx, q + dx) - LIVE(q - dx, q - dx), gy = LIVE(q + dy, q + dy) - LIVE(q - dy, q - dy);")
swap("      <li><b>16 Dec 2026 · Chronophotography</b>.",
     "      <li><b>16 Dec 2026 · Chronophotography: plate fix</b>. The plate no longer turns upside down every frame, which printed every pose twice, once mirrored.</li>\n"
     "      <li><b>16 Dec 2026 · Chronophotography</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
