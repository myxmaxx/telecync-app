"""089 · Chronophotography: no scratches, no dust; film grain instead.
The user: the old-timey lines should go, then the dust too ("use grain"). The four vertical scratches and the dust
specks on each plate are removed; the plate's texture now comes from the app's own film grain, raised in the preset
(grain .05 -> .2, size .3 -> .35). The vignette stays.

usage: python3 089-chrono-no-scratches.py in.html out.html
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


swap("    // the plate: a soft vignette, dust and a few scratches that change with each plate, a little grain\n",
     "    // the plate: a soft vignette and a little grain (its texture comes from the film grain)\n")
swap("""    float w = step(0.9975, hash(floor(gl_FragCoord.xy / 2.0) + seed)) * (0.3 + 0.7 * hash(floor(gl_FragCoord.xy / 2.0) - seed));
    for (int i = 0; i < 4; i++) { float fi = float(i); float sx = hash(vec2(seed, fi)), sl = (hash(vec2(fi, seed)) - 0.5) * 0.08;
      w += (1.0 - smoothstep(0.0, px.x * 1.2, abs(q.x - sx - sl * q.y))) * (0.15 + 0.25 * hash(vec2(seed + fi, 3.0))); }
    v = clamp(v + 0.5 * w + (hash(""", """    v = clamp(v + (hash(""")
swap("    'Chronophotography': {chr:1,chrd:0,chrs:0,grain:.05,gsize:.3},", "    'Chronophotography': {chr:1,chrd:0,chrs:0,grain:.2,gsize:.35},")
swap("Albumen sepia, dust and scratches.", "Albumen sepia and film grain.")
swap("in albumen sepia with dust and scratches.", "in albumen sepia.")
swap("      <li><b>16 Dec 2026 · Title behind the person</b>.",
     "      <li><b>17 Dec 2026 · Chronophotography: grain, not scratches</b>. The scratch lines and dust specks on Chronophotography's plates are gone; the plate's texture now comes from film grain.</li>\n"
     "      <li><b>16 Dec 2026 · Title behind the person</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
