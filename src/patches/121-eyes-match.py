"""121 · Caravaggio: both eyes their own colour.
7456: "Colour of eyes mismatched" — one eye pale grey-blue, the other olive (the original: pale grey-green, both alike).
The lamp's warmth and the varnish shift the lit iris towards khaki and leave the shaded one cool; 108 held them with the
face mesh's eye strips, which went with the mesh (113).
- No mesh: the face model's two iris centres (points 468 and 473) are passed to the shader, and in a small soft circle
  round each the picture keeps the footage's own colour at Caravaggio's brightness. Both eyes match the original and
  each other; their light and shade stay as lit.

usage: python3 121-eyes-match.py in.html out.html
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


# ---- the iris centres with the face's centre ----
swap("        if (x1 - x0 > bw) { bw = x1 - x0; best = [cx / f.length, cy / f.length, x1 - x0]; } });",
     "        if (x1 - x0 > bw) { bw = x1 - x0; best = [cx / f.length, cy / f.length, x1 - x0];\n"
     "          if (f.length >= 478 && f[468] && f[473]) best.push(f[468][0], f[468][1], f[473][0], f[473][1]); } });")
swap("'expo','fcen','bb'", "'expo','fcen','eyes','bb'")
swap("  uniform vec2 ins, fcen;", "  uniform vec2 ins, fcen;\n  uniform vec4 eyes;")
swap("        gl.uniform2f(UCa.fcen, fcInfo ? fcInfo[0] : 0.5, fcInfo ? fcInfo[1] : 0.3); gl.uniform1f(UCa.fw, fcInfo ? fcInfo[2] : 0.3);",
     "        gl.uniform2f(UCa.fcen, fcInfo ? fcInfo[0] : 0.5, fcInfo ? fcInfo[1] : 0.3); gl.uniform1f(UCa.fw, fcInfo ? fcInfo[2] : 0.3);\n"
     "        gl.uniform4f(UCa.eyes, fcInfo && fcInfo.length >= 7 ? fcInfo[3] : -9, fcInfo && fcInfo.length >= 7 ? fcInfo[4] : -9, fcInfo && fcInfo.length >= 7 ? fcInfo[5] : -9, fcInfo && fcInfo.length >= 7 ? fcInfo[6] : -9);")

# ---- in the shader: the footage's own colour round each iris, at Caravaggio's brightness ----
swap("    // shadows on her stay warm (Caravaggio's half-tones are brown, not grey-green)\n",
     """    // both eyes their own colour: round each iris the footage's colour, at the brightness Caravaggio gave it
    if (hasFace > 0.5 && eyes.x > -1.0) {
      float er = 0.07 * fw;
      vec2 d1 = vec2(q.x - eyes.x, (q.y - eyes.y) / asp), d2 = vec2(q.x - eyes.z, (q.y - eyes.w) / asp);
      float em = 1.0 - smoothstep(0.6 * er, er, min(length(d1), length(d2)));
      if (em > 0.0) { float lc = dot(col, vec3(0.299, 0.587, 0.114)), lp = dot(pic, vec3(0.299, 0.587, 0.114));
        col = mix(col, pic * (lc / max(lp, 0.02)), em); }
    }
    // shadows on her stay warm (Caravaggio's half-tones are brown, not grey-green)
""")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · No ghosting</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: matching eyes</b>. Both eyes keep their own colour again, so they match each "
     "other and the original instead of one turning olive in the lamp.</li>\n"
     "      <li><b>19 Dec 2026 · No ghosting</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
