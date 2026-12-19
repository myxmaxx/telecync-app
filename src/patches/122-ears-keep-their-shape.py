"""122 · Caravaggio: the ears keep their shape.
7456 / 7458: on the shadow side the ear lost its rim and shape and sank into the dark as a flat, pale smudge. Since 118
the rounded head alone shapes the light, and at its sides it turns from the lamp and darkens everything there, the ear
too, though an ear stands out from the head and catches the light. Reproduced on 7350 with the lamp on the other side
(Light from 0.25); mock ear-mock.jpg. The user: "Go".
- The head's turn into shade eases by three quarters where the ears are (its sides, about eye to jaw height). At the
  usual settings the picture differs by under one level in 255.

Isolation on 7350 (Light from 0.25): removing the melt, the narrow edge or the hair rim left the ear as it was;
only the rounded head's shade made it a smudge. The ear zone sits at the head's sides (|x| 0.75-1 of its half-width)
from a little above the eyes to the jaw.

usage: python3 122-ears-keep-their-shape.py in.html out.html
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


swap("      sh *= mix(1.0, hl / 0.95, (1.0 - smoothstep(1.0, 2.0, length(vec2(hp.x, min(hp.y, 0.0))))) * (1.0 - DEPW));\n",
     "      // the ears stand out from the head and catch the light: the head's turn into shade eases where they are\n"
     "      float earZ = smoothstep(0.75, 1.0, abs(hp.x)) * (1.0 - smoothstep(0.25, 0.6, abs(hp.y - 0.1)));\n"
     "      sh *= mix(1.0, hl / 0.95, (1.0 - smoothstep(1.0, 2.0, length(vec2(hp.x, min(hp.y, 0.0))))) * (1.0 - DEPW) * (1.0 - 0.75 * earZ));\n")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: matching eyes</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: ears</b>. The ear on the shadow side keeps its rim and shape instead of "
     "sinking into the dark as a flat smudge.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: matching eyes</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
