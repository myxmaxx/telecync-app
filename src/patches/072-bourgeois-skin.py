"""072 · Bourgeois keeps skin natural, for every skin tone.

- Rich print was matched on a park, where its orange boost went into leaves and a jacket; on a face it pushed
  skin to orange-red. Skin of every shade shares one hue (a warm orange) and differs in how dark and how
  strong the colour is, so skin is now picked out by hue alone, across the whole range of brightness and up to
  strong colour, never by how light it is. There the grade holds back the colour boost and the warm print tone,
  and its curve darkens all three colours together instead of separately, so the balance of the skin is kept.
  Checked on pale skin under warm light and on deep skin in daylight; the park changes by about 1%.
- Very strong oranges (autumn leaves, a bright orange coat) still go rich; brown leather and wood go a little
  less rich than before.

usage: python3 072-bourgeois-skin.py in.html out.html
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


swap("""      float sv = hsv.y;
      hsv.x = fract(hsv.x - (g * 48.0 + b * 16.0) / 360.0);
      hsv.y = sv * (1.0 + 0.5 * (1.0 - b) + 0.4 * o);""",
"""      float sv = hsv.y;
      // skin, whatever its shade: picked out by hue alone (one warm orange for every skin tone), from very dark
      // to very light and up to strong colour, so pale and deep skin are treated the same
      float sk = hueNear(hsv.x, 20.0 / 360.0, 18.0 / 360.0) * smoothstep(0.08, 0.18, sv) * (1.0 - smoothstep(0.72, 0.88, sv)) * smoothstep(0.04, 0.12, hsv.z);
      hsv.x = fract(hsv.x - (g * 48.0 + b * 16.0) / 360.0);
      hsv.y = sv * (1.0 + (0.5 * (1.0 - b) + 0.4 * o) * (1.0 - 0.85 * sk));""")
swap("      x *= 1.0 + (1.0 - 0.8 * b) * (vec3(1.04, 0.98, 0.84) - 1.0);",
     "      x *= 1.0 + (1.0 - 0.8 * b) * (1.0 - 0.6 * sk) * (vec3(1.04, 0.98, 0.84) - 1.0);")
swap("""      x = pow(max((x - bp) / (1.0 - bp), 0.0), vec3(1.25 - 0.4 * dk));
      x = mix(x, 0.6 + 0.2 * (1.0 - exp(-(x - 0.6) / 0.2)), step(0.6, x));""",
"""      float gm = 1.25 - 0.4 * dk, l0 = max((x.r + x.g + x.b) / 3.0, 1e-4);
      float lc = pow(max((l0 - bp) / (1.0 - bp), 0.0), gm);
      float ls = lc < 0.6 ? lc : 0.6 + 0.2 * (1.0 - exp(-(lc - 0.6) / 0.2));
      vec3 xl = x * (ls / l0); // on skin the curve darkens the three colours together, keeping their balance
      x = pow(max((x - bp) / (1.0 - bp), 0.0), vec3(gm));
      x = mix(x, 0.6 + 0.2 * (1.0 - exp(-(x - 0.6) / 0.2)), step(0.6, x));
      x = mix(x, xl, 0.8 * sk);""")
swap('"rich": "The overly rich Kodak look: greens go olive-gold, blue skies a deeper, softer teal, every other colour richer, with deep blacks and creamy highlights that stop short of white.',
     '"rich": "The overly rich Kodak look: greens go olive-gold, blue skies a deeper, softer teal, every other colour richer, with deep blacks and creamy highlights that stop short of white. Skin of every shade keeps its natural colour.')
swap('      <li><b>10 Dec 2026 · Bourgeois on dark clips</b>.',
     '      <li><b>10 Dec 2026 · Bourgeois keeps skin natural</b>. Rich print was pushing faces orange-red. Skin is now picked out by its hue, the same for every skin tone from pale to deep, and there the grade holds back its colour boost and warm tone, so faces keep their natural colour while the rest of the picture still goes rich. Brown leather and wood go a little less rich than before.</li>\n      <li><b>10 Dec 2026 · Bourgeois on dark clips</b>.')
open(dst, 'w', encoding='utf-8').write(s)
