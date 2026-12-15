"""074 · Film halation goes stronger at the top of the slider (the Cinestill red ring).

- Film halation was a gentle daytime haze that only spread a few pixels, so even near full it never gave the
  clear red ring round each light that Cinestill (cinema film with its backing removed) is known for.
- Up to 0.50 nothing changes (every preset sits at or below 0.35). From 0.50 to 1.00 a second glow fades in:
  a tight red ring hugging lights and near-white highlights, plus a wider, softer red-orange glow. It only
  starts on near-white, so walls and skin stay clean. At 1.00 it is the full Cinestill night look.
- No new preset: dial it up on any look (with Cool white and Cool shadows, warm highlights for a night stock).

usage: python3 074-strong-halation.py in.html out.html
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


swap("""  vec3 lineCol(float x, float y){""",
"""  // strong film halation (Film halation above 0.5): light from near-white points only, gathered on rings round
  // the pixel, turned at random per pixel so the rings leave no star pattern; a tight red ring and a wide red-orange glow
  float halSrc(vec2 t){ float l = dot(SC(t).rgb, vec3(0.299, 0.587, 0.114)); return pow(max(l - 0.8, 0.0) * 5.0, 1.5); }
  vec3 filmHalo(vec2 t){
    float ax = res.y / res.x, a0 = hash(floor(t * res)) * 6.2832, nr = 0.0, fr = 0.0, n = 0.0;
    for (int i = 0; i < 12; i++) {
      if (lite > 0.5 && mod(float(i), 2.0) > 0.5) continue;
      float ang = a0 + float(i) * 0.5235988;
      vec2 d = vec2(cos(ang) * ax, sin(ang));
      nr += halSrc(t + d * 0.005) + halSrc(t + d * 0.011);
      fr += halSrc(t + d * 0.022) + halSrc(t + d * 0.042);
      n += 2.0;
    }
    return (nr / n) * vec3(1.0, 0.15, 0.05) * 3.2 + (fr / n) * vec3(1.0, 0.3, 0.12) * 1.5;
  }
  vec3 lineCol(float x, float y){""")
swap("""      col += hb * vec3(1.0, 0.38, 0.16) * fhal * 1.4;
    }""",
"""      col += hb * vec3(1.0, 0.38, 0.16) * fhal * 1.4;
      // above 0.5 the strong Cinestill-style glow fades in on top
      if (fhal > 0.5) col += filmHalo(t) * smoothstep(0.5, 1.0, fhal);
    }""")
swap('      <li><b>10 Dec 2026 · Bourgeois: summer greens, deeper skin</b>.',
     '      <li><b>15 Dec 2026 · Stronger film halation</b>. Film halation now goes much further at the top of the slider. Up to 0.50 it is the same gentle glow as before; above that, a tight red ring and a wider red-orange glow grow round lights and near-white highlights, up to the full Cinestill night look at 1.00. Walls and skin stay clean. Pair it with Cool white for a night film stock.</li>\n      <li><b>10 Dec 2026 · Bourgeois: summer greens, deeper skin</b>.')
open(dst, 'w', encoding='utf-8').write(s)
