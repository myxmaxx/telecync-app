"""100 · Caravaggio: no echo on the eyes.
The user sent 7381 (Caravaggio on 7350): "Looks like some sort of echo on the face?" On a blink the outline of the open
eye stayed printed on the lid. The face model's mesh has holes at the eyes and mouth; inside them there was no face
shading, so the edge of each hole showed. A small bright spot between the brows came from the sharp bend of the mesh
at the bridge of the nose.
- The eye and mouth holes are closed with strips of triangles joining the upper and lower lid (lip) outlines, so the
  shading runs smoothly across them, open or shut.
- The mesh's normals are smoothed once over their neighbours, so a sharp bend can't light a single spot.

usage: python3 100-caravaggio-closed-eyes.py in.html out.html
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


# ---- the fill strips (upper and lower outline of each eye and of the inner lips, corner to corner) ----
swap("  let progFN = null, UFN = null, fnFB = null,",
     "  const CAR_FILL = (() => { const o = [], strip = (c0, up, lo, c1) => { const u = [c0, ...up, c1], l = [c0, ...lo, c1];\n"
     "      o.push(c0, u[1], l[1]); for (let i = 1; i < u.length - 2; i++) o.push(u[i], u[i + 1], l[i], u[i + 1], l[i + 1], l[i]); o.push(u[u.length - 2], c1, l[l.length - 2]); };\n"
     "    strip(33, [246, 161, 160, 159, 158, 157, 173], [7, 163, 144, 145, 153, 154, 155], 133);\n"
     "    strip(263, [466, 388, 387, 386, 385, 384, 398], [249, 390, 373, 374, 380, 381, 382], 362);\n"
     "    strip(78, [191, 80, 81, 82, 13, 312, 311, 310, 415], [95, 88, 178, 87, 14, 317, 402, 318, 324], 308);\n"
     "    return CAR_TRI.concat(o); })();\n"
     "  let progFN = null, UFN = null, fnFB = null,")

# the face draw uses the closed mesh
swap("      for (let t = 0; t < CAR_TRI.length; t += 3) {\n        const a = P[CAR_TRI[t]], b = P[CAR_TRI[t + 1]], c = P[CAR_TRI[t + 2]];",
     "      const TR = CAR_FILL;\n      for (let t = 0; t < TR.length; t += 3) {\n        const a = P[TR[t]], b = P[TR[t + 1]], c = P[TR[t + 2]];")
swap("        for (let k = 0; k < 3; k++) { const q = vn[CAR_TRI[t + k]]; q[0] += tn[0]; q[1] += tn[1]; q[2] += tn[2]; }",
     "        for (let k = 0; k < 3; k++) { const q = vn[TR[t + k]]; q[0] += tn[0]; q[1] += tn[1]; q[2] += tn[2]; }")
# one pass of smoothing over neighbouring normals
swap("      vn.forEach(q => { const l = Math.hypot(q[0], q[1], q[2]) || 1; q[0] /= l; q[1] /= l; q[2] /= l; shfAll.push(",
     "      vn.forEach(q => { const l = Math.hypot(q[0], q[1], q[2]) || 1; q[0] /= l; q[1] /= l; q[2] /= l; });\n"
     "      { const vs = vn.map(q => [q[0], q[1], q[2]]);\n"
     "        for (let t = 0; t < TR.length; t += 3) { const A = vn[TR[t]], B = vn[TR[t + 1]], C = vn[TR[t + 2]];\n"
     "          for (let k = 0; k < 3; k++) { const q = vs[TR[t + k]]; q[0] += A[0] + B[0] + C[0]; q[1] += A[1] + B[1] + C[1]; q[2] += A[2] + B[2] + C[2]; } }\n"
     "        vs.forEach((q, i) => { vn[i] = q; }); }\n"
     "      vn.forEach(q => { const l = Math.hypot(q[0], q[1], q[2]) || 1; q[0] /= l; q[1] /= l; q[2] /= l; shfAll.push(")
swap("      for (let t = 0; t < CAR_TRI.length; t++) { const i = CAR_TRI[t]; data.push(",
     "      for (let t = 0; t < TR.length; t++) { const i = TR[t]; data.push(")

# ---- changelog ----
swap("      <li><b>17 Dec 2026 · Caravaggio: the lamp</b>",
     "      <li><b>18 Dec 2026 · Caravaggio: no echo on the eyes</b>. On a blink the outline of the open eye no longer stays "
     "printed on the lid: the face model's eye and mouth openings are now filled, so the light runs smoothly across them. "
     "The small bright spot between the brows is gone too.</li>\n"
     "      <li><b>17 Dec 2026 · Caravaggio: the lamp</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
