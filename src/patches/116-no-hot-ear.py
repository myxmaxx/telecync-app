"""116 · Caravaggio: no hot ear.
7439: the ear nearest the lamp burnt out almost white (182 against the face's 119). Reproduced on the same frame of
7350 with the lamp on the right (Light from 0.85, height 0.3): the ear's rim peaked at 230 against the face's 212.
Isolated: the footage's own form lifts anything brighter than its surroundings (pow(fm, 0.6), up to 1.33x), and a
pale ear against dark hair is exactly that; the lamp's nearness adds the rest. The lift is now held to 1.1x: the ear
comes down to the face's level (217 against 216) and the face itself is unchanged (at the usual settings the whole
frame differs by about 1 level in 255).
The user: "Just the ear".

usage: python3 116-no-hot-ear.py in.html out.html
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


swap("    sh *= fm < 1.0 ? pow(fm, 2.2) : pow(fm, 0.6);",
     "    // (the lift is held to 1.1: a pale ear against dark hair burnt out on the lamp's side)\n"
     "    sh *= fm < 1.0 ? pow(fm, 2.2) : min(pow(fm, 0.6), 1.1);")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: no lines on the skin</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: no hot ear</b>. The ear on the lamp's side no longer burns out white; it "
     "stays at the face's brightness. Nothing else changes.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: no lines on the skin</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
