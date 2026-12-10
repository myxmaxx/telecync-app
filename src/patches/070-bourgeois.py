"""070 · Bourgeois (Film): the overly rich Kodak look of a graded fashion short in a park.

- New Film-tab control Rich print (rich): greens pushed to olive-gold, blue skies to a deeper, softer teal,
  everything else richer (oranges most), a warm print tone kept off the sky, deep blacks, a creamy shoulder
  that stops short of white, brown shadows and cream highlights. Matched to reference clips 7038 / 7039 using
  the ungraded phone still 7042 of the same park (mock-up 8).
- New preset Bourgeois in the Film group, after Art Film: Rich print with a light film halation and fine grain.

usage: python3 070-bourgeois.py in.html out.html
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


# control, after Film colour
swap("      ['stock',    'Film colour',        0, 1,   0.01],\n",
     "      ['stock',    'Film colour',        0, 1,   0.01],\n      ['rich',     'Rich print',         0, 1,   0.01],\n")
# default off
swap(",stock:0,reds:0,", ",stock:0,rich:0,reds:0,")
# preset
swap("    // wet-plate tintype: blue-sensitive plate tones,",
     "    // Bourgeois: the overly rich Kodak look of a graded fashion short; olive-gold greens, a soft teal sky, deep\n"
     "    // blacks, creamy highlights, a light orange halation and fine grain\n"
     "    'Bourgeois':   {rich:1,fhal:.12,grain:.12,gsize:.25},\n"
     "    // wet-plate tintype: blue-sensitive plate tones,")
swap("    Film: ['Film', 'Art Film', 'Tintype', 'Bayard'],", "    Film: ['Film', 'Art Film', 'Bourgeois', 'Tintype', 'Bayard'],")
# help
swap('"stock": "A drained film palette: steel blues, olive greens, cool shadows, cream highlights.",',
     '"stock": "A drained film palette: steel blues, olive greens, cool shadows, cream highlights.", '
     '"rich": "The overly rich Kodak look: greens go olive-gold, blue skies a deeper, softer teal, every other colour richer, with deep blacks and creamy highlights that stop short of white. <b>Matched to a graded fashion short filmed in a park.</b>",')
# uniform
swap("  uniform float grain, gsize, stock, reds, rolloff, fcon, fhal, weave, dens, mono, rev, bwfilt;",
     "  uniform float grain, gsize, stock, rich, reds, rolloff, fcon, fhal, weave, dens, mono, rev, bwfilt;")
swap("'grain','gsize','stock',", "'grain','gsize','stock','rich',")
# shader, after Film colour
swap("""    // black and white: film turns colour to grey with its own balance""",
"""    // rich print (Bourgeois): greens to olive-gold, skies to a deeper soft teal, other colours richer, a warm print
    // tone kept off the sky, deep blacks, a creamy shoulder topping out near 0.8, brown shadows, cream highlights
    if (rich > 0.0) {
      vec3 c0 = clamp(col, 0.0, 1.0), hsv = rgb2hsv(c0);
      float g = hueNear(hsv.x, 100.0 / 360.0, 40.0 / 360.0), b = hueNear(hsv.x, 212.0 / 360.0, 35.0 / 360.0);
      float o = hueNear(hsv.x, 30.0 / 360.0, 30.0 / 360.0), bs = b * clamp(hsv.y * 2.0, 0.0, 1.0);
      float sv = hsv.y;
      hsv.x = fract(hsv.x - (g * 48.0 + b * 16.0) / 360.0);
      hsv.y = sv * (1.0 + 0.5 * (1.0 - b) + 0.4 * o);
      if (b > 0.3) hsv.y *= 1.0 - 0.6 * b;
      hsv.y = clamp(hsv.y, 0.0, 1.0);
      hsv.z *= 1.0 - 0.22 * bs;
      vec3 x = hsv2rgb(hsv);
      x *= 1.0 + (1.0 - 0.8 * b) * (vec3(1.04, 0.98, 0.84) - 1.0);
      x += bs * vec3(-0.02, 0.006, -0.004);
      x = pow(max((x - 0.04) / 0.96, 0.0), vec3(1.25));
      x = mix(x, 0.6 + 0.2 * (1.0 - exp(-(x - 0.6) / 0.2)), step(0.6, x));
      float l = (x.r + x.g + x.b) / 3.0;
      x += clamp(0.3 - l, 0.0, 0.3) * vec3(0.05, 0.01, -0.03) + clamp(l - 0.5, 0.0, 1.0) * vec3(0.05, 0.01, -0.06);
      col = mix(col, x, rich);
    }
    // black and white: film turns colour to grey with its own balance""")
# changelog: new first entry
swap('      <li><b>8 Dec 2026 · Footer line</b>.',
     '      <li><b>10 Dec 2026 · Bourgeois</b> (Film). The overly rich Kodak look of a graded fashion short filmed in a park, matched by grading an ungraded phone photo of the same park until it lined up. <b>Rich print</b> (Film tab): greens go olive-gold, blue skies a deeper, softer teal, every other colour richer (oranges most), with a warm print tone kept off the sky, deep blacks, brown shadows and creamy highlights that stop short of white. The preset adds a light film halation and fine grain. Depth of field and Bokeh in the Lens tab complete the look.</li>\n      <li><b>8 Dec 2026 · Footer line</b>.')
open(dst, 'w', encoding='utf-8').write(s)
