"""025 · 3GP: caught pixels in the smear, and no grid in the noise.

Caught pixels: in the phone clip the smear is irregular. Here and there a sensor pixel or two, or a whole block,
fails to update and stays behind for a moment as a speck or chip of the old picture inside the moving part.
Breakup now does that: where the picture has changed, each sensor pixel has a small chance (about 1 in 18 at full)
of staying behind for the frame, and each block a smaller one (about 1 in 30), chosen afresh on every new frame,
so the specks flicker about the moving parts and clear once things are still.

No grid: on flat grey areas a faint square grid showed through (seen by the user on a grey picture). It came from
two places, both lined up with the picture's edges: the sensor noise was built on a square lattice, and blocks
that held still faded towards the new picture at their edges, leaving lines between blocks. The noise now mixes
two lattices turned at different angles and sizes, so it has no rows or columns, and still blocks hold evenly.

usage: python3 025-3gp-caught-pixels-no-grid.py in.html out.html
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


# ---- noise without a grid: two value-noise lattices, turned and scaled differently
swap("""      vec2 np = uv * cells * 1.3 + floor(vtime * 15.0) * vec2(17.0, 31.0);
      a += (vec3(vnA(np), vnA(np + 7.3), vnA(np + 13.1)) - 0.5) * 0.11 * (1.0 - y);""",
     """      // two lattices turned about 31 and 74 degrees and scaled apart, so the noise has no rows or columns
      vec2 np = uv * cells * 1.3, sd = floor(vtime * 15.0) * vec2(17.0, 31.0);
      vec2 n1 = mat2(0.857, 0.515, -0.515, 0.857) * np + sd, n2 = mat2(0.276, 0.961, -0.961, 0.276) * np * 0.79 + sd.yx;
      vec3 nz = vec3(vnA(n1) + vnA(n2), vnA(n1 + 7.3) + vnA(n2 + 5.1), vnA(n1 + 13.1) + vnA(n2 + 9.7)) * 0.5;
      a += (nz - 0.5) * 0.15 * (1.0 - y);""")

# ---- still blocks hold evenly (the edge fade only for blocks that broke up)
swap("      if (d < 0.025 * pbrk) c = mix(c, p, 0.7 * fe * pbrk);\n",
     "      if (d < 0.025 * pbrk) c = mix(c, p, 0.7 * pbrk);\n")

# ---- caught pixels
swap("""      else c = mix(c, mix(mix(cm, c, 0.35), p, 0.2), clamp((d - 0.06) / 0.14, 0.0, 1.0) * 0.6 * pbrk * (0.35 + 0.65 * fe));
""", """      else {
        c = mix(c, mix(mix(cm, c, 0.35), p, 0.2), clamp((d - 0.06) / 0.14, 0.0, 1.0) * 0.6 * pbrk * (0.35 + 0.65 * fe));
        // caught pixels: now and then a sensor pixel or two, or a whole block, misses the update and stays
        // behind as a speck of the old picture inside the moving part; chosen afresh on each new frame
        float fr = floor(vtime * 15.0);
        vec2 cl = floor(uv / bs * 4.0);
        float catchP = step(hashA(cl + fr * vec2(3.1, 7.7)), 0.055 * pbrk) * step(hashA(floor(cl / 2.0) + fr * vec2(5.3, 1.9) + 40.0), 0.6);
        float catchB = step(hashA(floor(uv / bs) + fr * vec2(11.3, 2.7) + 90.0), 0.033 * pbrk);
        c = mix(c, p, max(catchP, catchB * fe) * smoothstep(0.03, 0.08, d));
      }
""")
swap("      <li><b>4 Dec 2026 · 3GP in motion</b>.",
     "      <li><b>4 Dec 2026 · Caught pixels, and no grid</b>. The smear in 3GP is now irregular, as in the phone clip: here "
     "and there a pixel or two, or a whole block, misses the update and stays behind for a moment as a speck of the old "
     "picture inside the moving part (Breakup, Lossy tab). Fix: a faint square grid could show through flat grey areas; "
     "the sensor noise no longer sits on a square grid, and still parts hold evenly.</li>\n"
     "      <li><b>4 Dec 2026 · 3GP in motion</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
