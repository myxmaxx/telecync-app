"""026 · 3GP: caught pixels are soft specks.

Caught pixels (025) were hard little squares, like dead pixels, on top of a soft smeared picture. A caught sensor
pixel is scaled up with the rest of the picture, so it is now drawn the same way: the catch is worked out for the
four nearest sensor pixels and blended smoothly between them, making a soft speck. Same rate as before.

usage: python3 026-soft-caught-pixels.py in.html out.html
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


swap("""        vec2 cl = floor(uv / bs * 4.0);
        float catchP = step(hashA(cl + fr * vec2(3.1, 7.7)), 0.055 * pbrk) * step(hashA(floor(cl / 2.0) + fr * vec2(5.3, 1.9) + 40.0), 0.6);""",
     """        // a caught sensor pixel is scaled up with the rest, so it is a soft speck, not a hard square
        vec2 qc = uv / bs * 4.0 - 0.5, ci = floor(qc), cf = fract(qc);
        vec4 ck;
        for (int k = 0; k < 4; k++) {
          vec2 cl = ci + vec2(mod(float(k), 2.0), floor(float(k) / 2.0));
          ck[k] = step(hashA(cl + fr * vec2(3.1, 7.7)), 0.055 * pbrk) * step(hashA(floor(cl / 2.0) + fr * vec2(5.3, 1.9) + 40.0), 0.6);
        }
        float catchP = mix(mix(ck.x, ck.y, cf.x), mix(ck.z, ck.w, cf.x), cf.y);""")
swap("      <li><b>4 Dec 2026 · Caught pixels, and no grid</b>.",
     "      <li><b>4 Dec 2026 · Soft caught pixels</b>. The pixels left behind in the 3GP smear were hard little squares; "
     "they are now scaled up with the rest of the picture, so they are soft specks.</li>\n"
     "      <li><b>4 Dec 2026 · Caught pixels, and no grid</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
