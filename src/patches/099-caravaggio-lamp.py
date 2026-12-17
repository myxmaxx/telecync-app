"""099 · Caravaggio: the lamp.
The user wanted to direct Caravaggio's light (how it falls and spreads) and Hard light renamed Chiaroscuro. Mocked on
7350 and 7342 (lamp height, spread, a lamp fixed in the room); the user: go. For flat, frontally lit footage (7350) the
face model's own shading now carries some of the form; 80% was too strong, 30% chosen. Cast shadows from the nose and
brow were tried and left out (the mesh's open eyes and mouth printed dark rings).
The user, for the record: the shadows still don't fall quite right (an approximation: a rounded head plus the face
mesh, no real cast shadows yet).
- Hard light is renamed Chiaroscuro (same values).
- Light height (carv, 0.45): level with the face (0) to high above (1): a higher lamp lights the brow and nose ridge and
  throws the shade down under them.
- Spread (cars, 0.6): narrow (0), a tight pool of light round the face, the rest falling to dark (The Calling of
  St Matthew), to broad (1). The pool sits on the face, a little towards the lamp.
- Follow face (carf, 1): at 1 the light swaps to the side the face turns towards (as before); at 0 the lamp stays
  where Light from sets it, so light moves across the face as it turns.
- The face shape: the mesh's light against the rounded head, blended in at 0.2 + 0.3 x Chiaroscuro (0.29 by default).
New controls in the Film tab after Light from; the Caravaggio preset gains them at their defaults. Part of the redraw
key, so photos update.

usage: python3 099-caravaggio-lamp.py in.html out.html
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


# ---- controls ----
swap("      ['carh',     'Hard light',         0, 1,   0.01],\n      ['carl',     'Light from',         0, 1,   0.01],\n",
     "      ['carh',     'Chiaroscuro',        0, 1,   0.01],\n      ['carl',     'Light from',         0, 1,   0.01],\n"
     "      ['carv',     'Light height',       0, 1,   0.01],\n      ['cars',     'Spread',             0, 1,   0.01],\n"
     "      ['carf',     'Follow face',        0, 1,   1],\n")
swap("car:0,carh:.3,carl:.15", "car:0,carh:.3,carl:.15,carv:.45,cars:.6,carf:1")
swap("'Caravaggio':  {car:1,carh:.3,carl:.15,", "'Caravaggio':  {car:1,carh:.3,carl:.15,carv:.45,cars:.6,carf:1,")
swap("(P.carl || 0) + '|'", "(P.carl || 0) + '|' + (P.carv || 0) + '|' + (P.cars || 0) + '|' + (P.carf == null ? 1 : P.carf) + '|'")
swap('"carh": "With Caravaggio: how hard the light is.',
     '"carv": "With Caravaggio: how high the lamp is. Low sits level with the face, lighting it evenly with long shadows to the side; high is above, lighting the brow and the ridge of the nose and throwing the shade down under them, as in most of his paintings.", '
     '"cars": "With Caravaggio: how wide the pool of light is. Low is a narrow shaft, as in The Calling of St Matthew: only the face catches it and everything else falls to dark. High is a broad light over the whole figure.", '
     '"carf": "With Caravaggio: at 1 the light follows the face, coming from the side it turns towards. At 0 the lamp stays where Light from puts it, so as the head turns the light moves across the face, from lit to half-lit to dark.", '
     '"carh": "With Caravaggio: chiaroscuro, how sharply light gives way to dark.')
# ---- the lamp: its height, and whether it follows the face ----
swap("const ldx = (2 * lfromEff - 1) * 0.85, ln = Math.hypot(ldx, 0.5, 0.35), ld = [ldx / ln, 0.5 / ln, 0.35 / ln]; carLD = ld;",
     "const hv = P.carv == null ? 0.45 : P.carv;   // Light height: level (0) to high above (1)\n"
     "    const ldx = (2 * lfromEff - 1) * 0.9 * (1 - 0.45 * hv), ldy = 0.1 + 0.8 * hv, ln = Math.hypot(ldx, ldy, 0.35), ld = [ldx / ln, ldy / ln, 0.35 / ln]; carLD = ld;")
swap("lfe = cl0 * (1 - mir0) + (1 - cl0) * mir0;",
     "lfe = (P.carf == null ? 1 : P.carf) < 0.5 ? cl0 : cl0 * (1 - mir0) + (1 - cl0) * mir0;   // Follow face off: the lamp stays put")
# ---- the shader: the pool of light (Spread), the face shape ----
swap("  uniform vec4 bb;\n  uniform vec3 ld;", "  uniform vec4 bb;\n  uniform vec3 ld, pool;")
swap("    float sh = (1.0 - 0.75 * smoothstep(0.25, 1.05, tt)) * (1.0 - 0.55 * smoothstep(0.6, 1.05, bv));",
     "    float sh = (1.0 - 0.75 * smoothstep(0.25, 1.05, tt)) * (1.0 - 0.55 * smoothstep(0.6, 1.05, bv));\n"
     "    // Spread: a pool of light round the face, a little towards the lamp; narrow lets everything else fall to dark\n"
     "    vec2 pd = vec2(q.x - pool.x, (q.y - pool.y) / asp); sh *= mix(0.1, 1.0, exp(-dot(pd, pd) / (2.0 * pool.z * pool.z)));")
swap("      sh *= mix(1.0, det, fmk);",
     "      sh *= mix(1.0, det, fmk);\n"
     "      // the face shape: the mesh's own light against the rounded head (nose, cheekbones, the far side of the face)\n"
     "      sh *= mix(1.0, clamp(1.1 * sn / max(gn, 1e-3) / max(0.3, hl), 0.45, 1.3), fmk * (0.2 + 0.3 * hrd));")
swap("'hasFace','fw','expo','fcen','bb','faceT','lowT','ld'].forEach(", "'hasFace','fw','expo','fcen','bb','faceT','lowT','ld','pool'].forEach(")
swap("gl.uniform3f(UCa.ld, carLD[0], carLD[1], carLD[2]);",
     "gl.uniform3f(UCa.ld, carLD[0], carLD[1], carLD[2]);\n"
     "        { const sp = P.cars == null ? 0.6 : P.cars, a0 = accW / Math.max(1, accH), bh = (carBox[3] - carBox[2]) / a0;   // Spread\n"
     "          const cx = fcInfo ? fcInfo[0] + 0.3 * fcInfo[2] * Math.sign(carLD[0]) : (lfe < 0.5 ? carBox[0] + 0.25 * (carBox[1] - carBox[0]) : carBox[1] - 0.25 * (carBox[1] - carBox[0]));\n"
     "          const cy = fcInfo ? fcInfo[1] - 0.25 * fcInfo[2] * a0 * carLD[1] : carBox[2] + 0.25 * (carBox[3] - carBox[2]);\n"
     "          gl.uniform3f(UCa.pool, cx, cy, (0.18 + 0.75 * sp) * bh); }")
# ---- changelog ----
swap("      <li><b>17 Dec 2026 · Window keys</b>.",
     "      <li><b>17 Dec 2026 · Caravaggio: the lamp</b>. Hard light is now <b>Chiaroscuro</b>. New: <b>Light height</b> (level with the face to high above), <b>Spread</b> (a narrow shaft on the face, as in The Calling of St Matthew, to a broad light) and <b>Follow face</b> (off keeps the lamp in one place, so the light moves across the face as it turns). On flat, front-lit footage the face's own shape now adds a little modelling.</li>\n"
     "      <li><b>17 Dec 2026 · Window keys</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
