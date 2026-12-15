"""079 · Rayograph: what lies on the paper is decided from the whole depth range, not from the nearest point.

In a close-up the nearest large thing (Depth of field's focus) is the tip of the nose, so with a fixed distance
behind it, parts of the face counted as off the paper and printed half-exposed: a grey band across the face with a
hard edge at the hairline, and dark holes under the chin (seen on 7246). Now the depth of each frame is split into
subject and background where it divides best (Otsu's method on the depth samples the model already keeps), eased
over frames, and the height above the paper runs from that split to the nearest point, so the subject's own depth
range decides how soft each part prints. A wide shot still separates the person from the room.

The grey band had a second cause: bright skin let a little light through (the faint trace of features), and the
print is so steep at low exposure that a little light already prints clearly grey, while dark hair stopped it all
and stayed cream, so the hairline printed as a hard edge. The trace is now about a third as strong.

usage: python3 079-rayograph-depth.py in.html out.html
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


swap("    return o * clamp(1.02 + 0.2 * (0.5 - L), 0.9, 1.0); }",
     "    return o * clamp(1.0 + 0.06 * (0.5 - L), 0.97, 1.0); } // the print is steep at low light: keep the trace faint")
swap("  uniform float foc, asp, hasDep, amt;\n  uniform vec2 ins;\n  float D(vec2 q)",
     "  uniform float foc, asp, hasDep, amt, thr;\n  uniform vec2 ins;\n  float D(vec2 q)")
swap("  float OBJ(float d){ return smoothstep(foc - 0.44, foc - 0.32, d); }",
     "  // on the paper: nearer than where this frame's depth splits into subject and background\n"
     "  float OBJ(float d){ return smoothstep(thr - 0.06, thr + 0.06, d); }")
swap("    // height above the paper: the nearest parts (near the focus, the nearest large thing) touch it\n"
     "    float hgt = pow(clamp((foc + 0.01 - d0) / 0.3, 0.0, 1.0), 1.5) * o0 + 0.1 * (1.0 - o0);",
     "    // height above the paper, across the subject's own depth: the nearest parts touch it, the back of the subject\n"
     "    // (at the split) is highest\n"
     "    float hgt = pow(clamp((foc + 0.01 - d0) / max(0.12, foc - thr), 0.0, 1.0), 1.5) * o0 + 0.1 * (1.0 - o0);")
swap("    URy = {}; ['src','dep','foc','asp','hasDep','amt','ins']",
     "    URy = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr']")
swap("  let progRay = null, URy = null, rayFB = null, rayW = 0, rayH = 0; // Rayograph",
     "  let progRay = null, URy = null, rayFB = null, rayW = 0, rayH = 0, raySS = null, rayThr = null; // Rayograph\n"
     "  // Rayograph: where this frame's depth divides best into subject and background (Otsu on the model's samples)\n"
     "  function rayOtsu(ss){\n"
     "    const n = 64, h = new Float64Array(n); for (const v of ss) h[Math.min(n - 1, Math.max(0, Math.floor(v * n)))]++;\n"
     "    let tot = 0, sum = 0; for (let i = 0; i < n; i++) { tot += h[i]; sum += i * h[i]; }\n"
     "    let wB = 0, sB = 0, best = -1, bi = n / 2;\n"
     "    for (let i = 0; i < n; i++) { wB += h[i]; if (!wB) continue; const wF = tot - wB; if (!wF) break; sB += i * h[i];\n"
     "      const mB = sB / wB, mF = (sum - sB) / wF, v = wB * wF * (mB - mF) * (mB - mF); if (v > best) { best = v; bi = i + 1; } }\n"
     "    return bi / n;\n"
     "  }")
swap("        gl.uniform1f(URy.foc, hd ? Math.max(0.5, DA.focus) : 0.86);",
     "        // the split, eased over frames (snapped on a fresh start, a cut or in an export, where each frame has its own depth)\n"
     "        if (hd && DA.ss && DA.ss !== raySS) { raySS = DA.ss; const o = Math.min(0.8, Math.max(0.2, rayOtsu(DA.ss)));\n"
     "          rayThr = (rayThr == null || accFresh || vf) ? o : rayThr * 0.75 + o * 0.25; }\n"
     "        const foc = hd ? Math.max(0.5, DA.focus) : 0.86, thr = hd && rayThr != null ? Math.min(rayThr, foc - 0.12) : 0.48;\n"
     "        gl.uniform1f(URy.foc, foc); gl.uniform1f(URy.thr, thr);")
swap("      <li><b>15 Dec 2026 · Rayograph</b>.",
     "      <li><b>15 Dec 2026 · Rayograph: close-ups</b>. In a close-up, the face printed with a grey band and a hard edge at the hairline, and sometimes dark holes. Bright skin let through too much light compared with dark hair, and the nearest point (the tip of the nose) decided what lay on the paper. Now skin and hair print alike, with only a faint trace of the face, and the whole depth of the picture decides what lies on the paper, so a face filling the frame stays solid while a wide shot still separates the person from the room.</li>\n"
     "      <li><b>15 Dec 2026 · Rayograph</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
