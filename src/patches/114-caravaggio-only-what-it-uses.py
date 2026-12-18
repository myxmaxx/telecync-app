"""114 · Caravaggio: only what it uses.
The user: "Think about the adjusts for Caravaggio. Why is translucency at 5. Switch off what doesn't need to be on."
- Translucency is Rayograph's control; Caravaggio never read it. Like Photodynamism's Wake, it sat at 50 in every
  preset. The Caravaggio preset now sets both to 0 (Rayograph and Photodynamism still set their own 50).
- Follow face is off in the Caravaggio preset: the lamp is a real lamp now and stays where it is put.
- The face mesh is no longer drawn for Caravaggio, nor its cast-shadow pass (113 stopped using both): the face model
  only says where the largest face is.

usage: python3 114-caravaggio-only-what-it-uses.py in.html out.html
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


# ---- the preset ----
swap("    'Caravaggio':  {car:1,carh:.3,carl:.15,carv:.45,cars:.6,carf:1,",
     "    'Caravaggio':  {car:1,carh:.3,carl:.15,carv:.45,cars:.6,carf:0,rayt:0,pdyw:0,")

# ---- no mesh drawing: where the largest face is, nothing else ----
swap("""    const ldx = (2 * lfromEff - 1) * 0.9 * (1 - 0.45 * hv), ldy = 0.1 + 0.8 * hv, ln = Math.hypot(ldx, ldy, 0.35), ld = [ldx / ln, ldy / ln, 0.35 / ln]; carLD = ld;
""", """    const ldx = (2 * lfromEff - 1) * 0.9 * (1 - 0.45 * hv), ldy = 0.1 + 0.8 * hv, ln = Math.hypot(ldx, ldy, 0.35), ld = [ldx / ln, ldy / ln, 0.35 / ln]; carLD = ld;
    // the mesh no longer touches the picture: only where the largest face is (centre, width)
    { let bw = 0, best = null;
      FA.faces.forEach(f => { if (!f[0] || f.length < 468) return; let x0 = 9, x1 = -9, cx = 0, cy = 0;
        f.forEach(p => { if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; cx += p[0]; cy += p[1]; });
        if (x1 - x0 > bw) { bw = x1 - x0; best = [cx / f.length, cy / f.length, x1 - x0]; } });
      castBox = null; return best; }
""")
swap("        if (fcInfo) { gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, fnFB.t); }",
     "        if (fcInfo && fnFB) { gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, fnFB.t); }")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: a real lamp</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: only what it uses</b>. Translucency and Wake belong to Rayograph and "
     "Photodynamism; Caravaggio now sets them to 0 instead of leaving them at 50. Follow face starts off, so the lamp "
     "stays where you put it. The face is no longer traced for Caravaggio, so it runs lighter.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: a real lamp</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
