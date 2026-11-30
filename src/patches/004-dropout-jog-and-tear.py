# Stage 8: strong dropouts jog the rest of their line sideways, and tear the next line or two. python3 stage8.py in out
import sys
R = [
 # the alpha channel now carries a sideways shift for the picture (128 = none), separate from the line itself
 ("    dlBuf.fill(0);\n",
  "    dlBuf.fill(0); for (let i = 3; i < dlBuf.length; i += 4) dlBuf[i] = 128;\n"),
 ("dlBuf[i + 2] = th; dlBuf[i + 3] = 255; any = true; }",
  "dlBuf[i + 2] = th; any = true; }"),
 ("        if (pair) put(L + stp + 2, x, a * 0.55, col, th);\n      }\n",
  "        if (pair) put(L + stp + 2, x, a * 0.55, col, th);\n      }\n"
  "      if (fat && str > 0.5) {\n"
  "        // a strong dropout upsets the line's timing: the picture after it jogs a few pixels sideways,\n"
  "        // and the next line or two tear raggedly while the VCR recovers\n"
  "        const j = (h5 > 0.5 ? 1 : -1) * (30 + 50 * h1) * (1 - 0.55 * age), xs = Math.floor(x0 * DLW), xe = Math.floor((x0 + ln) * DLW);\n"
  "        const sh = (R, x, v) => { if (R < 0 || R > 239 || x < 0 || x >= DLW) return; const i = (R * DLW + x) * 4 + 3, c = dlBuf[i] - 128;\n"
  "          if (Math.abs(v) > Math.abs(c)) { dlBuf[i] = Math.max(1, Math.min(255, Math.round(128 + v))); any = true; } };\n"
  "        for (let x = xe; x < DLW; x++) { const k = j * Math.min(1, (x - xe + 1) / 4); sh(L, x, k); sh(L + 1, x, k); }\n"
  "        const te = Math.min(DLW, xs + Math.floor((ln + 0.2) * DLW));\n"
  "        for (let r = 1; r <= 2; r++) for (let x = xs; x < te; x++)\n"
  "          sh(L + 1 + r, x, j * (r === 1 ? 0.8 : 0.4) * (2 * dvn(x / 3 + r * 5.1, L + cell * 2.3) - 0.6) * (1 - (x - xs) / (te - xs)));\n"
  "      }\n"),
 # shader: one lookup per pixel for the shift, applied with the other sideways line effects
 ("    t.x += bandMask * roll * 0.004;\n",
  "    t.x += bandMask * roll * 0.004;\n"
  "    // dropout jog and tear: a sideways shift of the picture written by the dropout generator (128 = none)\n"
  "    if (dlOn > 0.5 && t.y >= 0.0 && t.y <= 1.0) t.x += (texture2D(dlTex, vec2(t.x, (floor(t.y * 240.0) + 0.5) / 240.0)).a * 255.0 - 128.0) / 127.0 * 0.01;\n"),
]
s = open(sys.argv[1]).read()
for a, b in R:
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
open(sys.argv[2], 'w').write(s)
