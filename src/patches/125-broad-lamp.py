"""125 · Caravaggio: the lamp lower and broader (not placed by the face).
7472 (WIP, neither model loaded) against 7473 / 7478 (app, face model on): the user preferred the WIP. With the face
model the lamp sat at her brow, so the forehead was the brightest thing and the mouth, chin and jaw sank into shade;
without it the lamp sat lower and broader and lit the whole face. The user: "so the light sits a little lower and
broader on her face — That's what it is", then "Yes" to building it (mock lamp-face-or-not.mp4, right-hand side,
brightened).
- The face model no longer places the lamp or shapes the light: the lamp sits by Light from, Light height and Spread
  over her figure (a quarter in from the lamp's side, a quarter down), as when no face is found.
- The face model still keeps both eyes their own colour (121); nothing else.
- Exposure is set from the light where the lamp's pool lands (as it was from the face), so the face is as bright as
  in the WIP screenshot rather than the cautious no-face level.

usage: python3 125-broad-lamp.py in.html out.html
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


swap("        const fcInfo = carFaceDraw(accW / Math.max(1, accH), lfe, P.carh == null ? 0.3 : P.carh);",
     "        // the face model only keeps the eyes their colour; the lamp and the light are placed without it (lower and broader)\n"
     "        const fcEyes = carFaceDraw(accW / Math.max(1, accH), lfe, P.carh == null ? 0.3 : P.carh), fcInfo = null;")
swap("        gl.uniform4f(UCa.eyes, fcInfo && fcInfo.length >= 7 ? fcInfo[3] : -9, fcInfo && fcInfo.length >= 7 ? fcInfo[4] : -9, fcInfo && fcInfo.length >= 7 ? fcInfo[5] : -9, fcInfo && fcInfo.length >= 7 ? fcInfo[6] : -9);",
     "        gl.uniform4f(UCa.eyes, fcEyes && fcEyes.length >= 7 ? fcEyes[3] : -9, fcEyes && fcEyes.length >= 7 ? fcEyes[4] : -9, fcEyes && fcEyes.length >= 7 ? fcEyes[5] : -9, fcEyes && fcEyes.length >= 7 ? fcEyes[6] : -9);\n"
     "        gl.uniform1f(UCa.ew, fcEyes ? fcEyes[2] : 0.3);")
# exposure from where the lamp's pool lands
swap("        let shF = 1;\n        if (fcInfo) { const ss",
     "        let shF = 1;\n        { const pc = [carBox[0] + (lfe < 0.5 ? 0.25 : 0.75) * (carBox[1] - carBox[0]), carBox[2] + 0.25 * (carBox[3] - carBox[2])];\n"
     "          const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };\n"
     "          const bu = (pc[0] - carBox[0]) / Math.max(0.05, carBox[1] - carBox[0]), bv = (pc[1] - carBox[2]) / Math.max(0.05, carBox[3] - carBox[2]);\n"
     "          const tt = (bu * (1 - lfe) + (1 - bu) * lfe) * 0.8 + bv * 0.6;\n"
     "          shF = (1 - 0.75 * ss(0.25, 1.05, tt)) * (1 - 0.55 * ss(0.6, 1.05, bv)) * 0.75; }\n"
     "        if (fcInfo) { const ss")
# the eye circles no longer depend on the face lighting the picture
swap("'expo','fcen','eyes',", "'expo','fcen','eyes','ew',")
swap("  uniform vec4 eyes;", "  uniform vec4 eyes;\n  uniform float ew;")
swap("    if (hasFace > 0.5 && eyes.x > -1.0) {\n      float er = 0.07 * fw;",
     "    if (eyes.x > -1.0) {\n      float er = 0.07 * ew;")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: Room</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: a broader lamp</b>. The lamp no longer homes in on her brow: it sits lower and "
     "broader, so the light falls over her whole face (mouth and chin too) instead of a bright patch on the forehead. "
     "The face model now only keeps the eyes their colour.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: Room</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
