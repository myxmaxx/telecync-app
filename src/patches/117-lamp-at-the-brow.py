"""117 · Caravaggio: the lamp at the brow, and higher.
The user: "Placement of the lamp seems to be the chin?" The lamp was placed from the centre of the face (the mean of
the face model's points), which lies about a quarter of the face's width below the brow (measured: 0.23-0.26 on three
frames of 7350), near the tip of the nose; with Light height low (the user's 0.10) it sat level with the nose and lit
under the chin and jaw as well as the brow.
- The lamp is now set from the brow (the point between the eyebrows: the face centre raised by 0.24 of its width).
- Light height starts higher: 0 is just above the eyes, 0.5 clearly above (his usual), 1 high overhead
  (ldy 0.1 + 0.8h → 0.35 + 0.65h), so the nose and chin always throw their shade down.
The user: "Push to WIP and app".

usage: python3 117-lamp-at-the-brow.py in.html out.html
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


swap("    vec2 fc = hasFace > 0.5 ? fcen : pool.xy;",
     "    vec2 fc = hasFace > 0.5 ? fcen - vec2(0.0, 0.24 * fw * asp) : pool.xy;   // the brow (the face's centre is near the nose)")
swap("    const hv = P.carv == null ? 0.45 : P.carv;   // Light height: level (0) to high above (1)\n"
     "    const ldx = (2 * lfromEff - 1) * 0.9 * (1 - 0.45 * hv), ldy = 0.1 + 0.8 * hv,",
     "    const hv = P.carv == null ? 0.45 : P.carv;   // Light height: just above the eyes (0) to high overhead (1)\n"
     "    const ldx = (2 * lfromEff - 1) * 0.9 * (1 - 0.45 * hv), ldy = 0.35 + 0.65 * hv,")
swap('"carv": "With Caravaggio: how high the lamp is. Low sits level with the face, lighting it evenly with long shadows to the side; high is above, lighting the brow and the ridge of the nose and throwing the shade down under them, as in most of his paintings."',
     '"carv": "With Caravaggio: how high the lamp is. Low is just above her eyes, lighting the face across with long shadows to the side; high is well above, lighting the brow and the ridge of the nose and throwing the shade down under them and under the chin, as in most of his paintings."')

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: no hot ear</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: the lamp at the brow</b>. The lamp is now placed from her brow instead of the "
     "middle of her face (which is down by the nose), and Light height starts just above her eyes, so the nose and chin "
     "throw their shade down at every setting.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: no hot ear</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
