"""027 · 3GP: caught pixels take the picture's colour.

Seen by the user on a close-up: the caught pixels showed as near-black or near-white specks unrelated to the
colours round them, because a caught pixel showed the old picture exactly, which is often a very different tone
(hair where there is now skin, or the last shot after a cut). The phone's leftovers are stale versions of the same
area, close in colour. So a caught pixel now keeps only a limited difference from the new picture: it shows up as
a slightly darker or lighter speck in the same colour. After a cut (the whole block changed completely) far fewer
pixels are caught, so a new shot doesn't open in a spray of specks from the last one.

usage: python3 027-caught-pixels-in-colour.py in.html out.html
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} of {old[:70]!r}, found {n}')
    s = s.replace(old, new)


swap("        c = mix(c, mix(mix(cm, c, 0.35), p, 0.2), clamp((d - 0.06) / 0.14, 0.0, 1.0) * 0.6 * pbrk * (0.35 + 0.65 * fe));\n",
     "        // the old picture shows through only as a limited difference, so blocks keep the picture's colour\n"
     "        c = mix(c, mix(mix(cm, c, 0.4), c + clamp(p - c, -0.12, 0.12), 0.2), clamp((d - 0.06) / 0.14, 0.0, 1.0) * 0.55 * pbrk * (0.6 + 0.4 * fe));\n")
swap("0.055 * pbrk) * step(hashA(floor(cl / 2.0)", "0.03 * pbrk) * step(hashA(floor(cl / 2.0)")
swap("fr * vec2(11.3, 2.7) + 90.0), 0.033 * pbrk);", "fr * vec2(11.3, 2.7) + 90.0), 0.015 * pbrk);")
swap("        c = mix(c, p, max(catchP, catchB * fe) * smoothstep(0.03, 0.08, d));\n",
     "        // a caught pixel is a stale version of the same area: it keeps only a limited difference from the new\n"
     "        // picture, so it reads as a darker or lighter speck in the picture's own colour; after a cut, few are caught\n"
     "        vec3 stale = c + clamp(p - c, -0.16, 0.16);\n"
     "        c = mix(c, stale, max(catchP, catchB * fe) * smoothstep(0.03, 0.08, d) * (1.0 - smoothstep(0.25, 0.45, d) * 0.85));\n")
swap("      <li><b>4 Dec 2026 · Soft caught pixels</b>.",
     "      <li><b>4 Dec 2026 · Caught pixels in colour</b>. The pixels left behind in the 3GP smear could show as black or "
     "white specks; they now stay close to the colour round them, as slightly darker or lighter specks, and a cut no "
     "longer opens in a spray of specks from the last shot.</li>\n"
     "      <li><b>4 Dec 2026 · Soft caught pixels</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
