# Stage 9: faster dropout drawing (playback froze). Dark-clip tips removed at the user's request. python3 stage9.py in out
import sys
R = [
 # a blank buffer copied in, instead of filling the shift channel texel by texel
 ("    dlBuf.fill(0); for (let i = 3; i < dlBuf.length; i += 4) dlBuf[i] = 128;\n",
  "    dlBuf.set(DLBLANK);\n"),
 # cheap 1D noise from a table, instead of the 2D noise (four sines per call) in the per-pixel loops
 ("  const DLW = 384, dlBuf = new Uint8Array(DLW * 240 * 4);",
  "  const DLW = 384, dlBuf = new Uint8Array(DLW * 240 * 4), DLBLANK = new Uint8Array(DLW * 240 * 4);\n"
  "  for (let i = 3; i < DLBLANK.length; i += 4) DLBLANK[i] = 128;\n"
  "  const DNT = new Float32Array(8192); for (let i = 0; i < 8192; i++) { const s = Math.sin(i * 12.9898 + 0.5 * 78.233) * 43758.5453; DNT[i] = s - Math.floor(s); }\n"
  "  const dn1 = (x, s) => { const xi = Math.floor(x), f = x - xi, i = (xi + Math.floor(s * 977)) & 8191, a = DNT[i]; return a + (DNT[(i + 1) & 8191] - a) * f * f * (3 - 2 * f); };\n"
  "  const dr1 = (x, s) => DNT[(x * 7 + Math.floor(s * 613)) & 8191];"),
 # only walk the part of the row the line can touch
 ("      for (let x = 0; x < DLW; x++) {\n",
  "      for (let x = Math.max(0, Math.floor((x0 - 0.02) * DLW)), xb = Math.min(DLW, Math.ceil((x0 + ln + 0.16) * DLW)); x < xb; x++) {\n"),
 ("        const env = dvn(x / 45 + h1 * 9, L * 1.7 + cell * 3.3), rag = 0.6 * dvn(x / 13, L * 3.1 + cell * 7.7) + 0.4 * dvn(x / 2.5, L * 5.3 + cell * 2.9);",
  "        const env = dn1(x / 45 + h1 * 9, L * 1.7 + cell * 3.3), rag = 0.6 * dn1(x / 13, L * 3.1 + cell * 7.7) + 0.4 * dn1(x / 2.5, L * 5.3 + cell * 2.9);"),
 ("(0.62 + 0.5 * dhs(x, L + cell * 1.3));", "(0.62 + 0.5 * dr1(x, L + cell * 1.3));"),
 ("(2 * dvn(x / 3 + r * 5.1, L + cell * 2.3) - 0.6)", "(2 * dn1(x / 3 + r * 5.1, L + cell * 2.3) - 0.6)"),
]
s = open(sys.argv[1]).read()
for a, b in R:
    n = s.count(a)
    assert n >= 1, a[:70]
    s = s.replace(a, b, 1)
open(sys.argv[2], 'w').write(s)
