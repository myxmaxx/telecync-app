"""102 · Caravaggio: cast shadows.
The user, after 099: "The shadows just don't seem to fall right." Caravaggio shaded each point of the face by which
way it faces the lamp, but nothing threw a shadow: the nose didn't shade the cheek, nor the brow the eye. The first
try (098) marched over the face mesh's height and printed dark rings at the open eyes and mouth (holes in the mesh)
and a jagged edge; 100 closed the holes.
- The face mesh's pass also writes the face's height (B).
- A small pass marches from each point of the face towards the lamp over that height: where the nose, brow, cheekbone
  or lips rise above the ray, the point is in their shadow. Three rays fanned slightly sideways, and an edge that widens
  with distance from what casts it, give a soft penumbra like a real lamp's.
- The Caravaggio pass darkens the face by it (strength 0.7 x (0.7 + 0.6 x Chiaroscuro), at most 0.9).
- A turned face folds over itself at the far cheek: the height keeps the nearest surface (MAX blending), and is drawn
  framed on the face (320 texels across) so a small face isn't jagged. Steps offset per texel, marched to 0.58 face
  widths (from the jaw to the nose); read back with a small soft cross.
Mocked on 7350 (lamp 0.45 and 0.8) and 7342; the user: WIP and app.

usage: python3 102-cast-shadows.py in.html out.html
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


# ---- the mesh pass writes the height into B ----
swap("    const v = `attribute vec2 p; attribute vec3 nrm; varying vec3 n; void main(){ n = nrm; gl_Position = vec4(p, 0.0, 1.0); }`;\n"
     "    const f = `precision highp float; varying vec3 n; uniform vec3 ld; uniform vec2 e01; uniform float p80;",
     "    const v = `attribute vec2 p; attribute vec3 nrm; attribute float zz; uniform vec4 xf; varying vec3 n; varying float vz; void main(){ n = nrm; vz = zz; gl_Position = vec4(p * xf.xy + xf.zw, 0.0, 1.0); }`;\n"
     "    const f = `precision highp float; varying vec3 n; varying float vz; uniform vec3 ld; uniform vec2 e01; uniform float p80;")
swap("        gl_FragColor = vec4(clamp(shf / p80, 0.25, 1.1) / 1.1, 1.0, 0.0, 1.0); }`;",
     "        gl_FragColor = vec4(clamp(shf / p80, 0.25, 1.1) / 1.1, 1.0, clamp(0.5 + vz * 2.0, 0.0, 1.0), 1.0); }`;")
swap("    gl.bindAttribLocation(pr, 0, 'p'); gl.bindAttribLocation(pr, 1, 'nrm'); gl.linkProgram(pr);",
     "    gl.bindAttribLocation(pr, 0, 'p'); gl.bindAttribLocation(pr, 1, 'nrm'); gl.bindAttribLocation(pr, 2, 'zz'); gl.linkProgram(pr);")
swap("      for (let t = 0; t < TR.length; t++) { const i = TR[t]; data.push(2 * f[i][0] - 1, 2 * f[i][1] - 1, vn[i][0], vn[i][1], vn[i][2]); }",
     "      for (let t = 0; t < TR.length; t++) { const i = TR[t]; data.push(2 * f[i][0] - 1, 2 * f[i][1] - 1, vn[i][0], vn[i][1], vn[i][2], -(f[i][2] || 0)); }")
swap("    gl.enableVertexAttribArray(1);\n"
     "    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 20, 0); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 20, 8);\n"
     "    gl.drawArrays(gl.TRIANGLES, 0, data.length / 5);",
     "    gl.enableVertexAttribArray(1); gl.enableVertexAttribArray(2);\n"
     "    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 24, 0); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 8); gl.vertexAttribPointer(2, 1, gl.FLOAT, false, 24, 20);\n"
     "    gl.drawArrays(gl.TRIANGLES, 0, data.length / 6);")
swap("    gl.disableVertexAttribArray(1); gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);\n    return best;",
     "    gl.disableVertexAttribArray(1); gl.disableVertexAttribArray(2); gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);\n"
     "    // cast shadows: from each point of the face, towards the lamp over the face's height\n"
     "    // (the face's height is drawn again framed on the face, so a small face still gets 320 texels across)\n"
     "    if (progCast && fbox) {\n"
     "      const CW = 320, CH = Math.max(32, Math.min(480, Math.round(CW * fbox[3] / fbox[2] / asp)));\n"
     "      if (!castFB || castW !== CW || castH !== CH) { castFB = mkFB(CW, CH); hFB = mkFB(CW, CH); castW = CW; castH = CH; }\n"
     "      gl.useProgram(progFN); gl.bindFramebuffer(gl.FRAMEBUFFER, hFB.f); gl.viewport(0, 0, CW, CH); gl.clear(gl.COLOR_BUFFER_BIT);\n"
     "      gl.uniform4f(UFN.xf, 1 / fbox[2], 1 / fbox[3], -(2 * fbox[0] + fbox[2] - 1) / fbox[2], -(2 * fbox[1] + fbox[3] - 1) / fbox[3]);\n"
     "      gl.bindBuffer(gl.ARRAY_BUFFER, fnBuf); gl.enableVertexAttribArray(1); gl.enableVertexAttribArray(2);\n"
     "      gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 24, 0); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 24, 8); gl.vertexAttribPointer(2, 1, gl.FLOAT, false, 24, 20);\n"
     "      // a turned face folds over itself at the far cheek: keep the nearest surface (highest B), not the last drawn\n"
     "      const mm = gl.getExtension('EXT_blend_minmax'); if (mm) { gl.enable(gl.BLEND); gl.blendEquation(mm.MAX_EXT); gl.blendFunc(gl.ONE, gl.ONE); }\n"
     "      gl.drawArrays(gl.TRIANGLES, 0, data.length / 6);\n"
     "      if (mm) { gl.blendEquation(gl.FUNC_ADD); gl.disable(gl.BLEND); }\n"
     "      gl.disableVertexAttribArray(1); gl.disableVertexAttribArray(2); gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);\n"
     "      gl.useProgram(progCast); gl.bindFramebuffer(gl.FRAMEBUFFER, castFB.f); gl.viewport(0, 0, CW, CH);\n"
     "      gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, hFB.t); gl.uniform1i(UCc.faceT, 3);\n"
     "      gl.uniform3f(UCc.ld, ld[0], ld[1], ld[2]); gl.uniform2f(UCc.sc, 1 / fbox[2], asp / fbox[3]); gl.uniform1f(UCc.fw, best[2]);\n"
     "      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.activeTexture(gl.TEXTURE0); castBox = fbox;\n"
     "    } else castBox = null;\n"
     "    return best;")

swap("    UFN = {ld: gl.getUniformLocation(pr, 'ld'),", "    UFN = {xf: gl.getUniformLocation(pr, 'xf'), ld: gl.getUniformLocation(pr, 'ld'),")
swap("    gl.uniform3f(UFN.ld, ld[0], ld[1], ld[2]); gl.uniform2f(UFN.e01, e0, e1);", "    gl.uniform4f(UFN.xf, 1, 1, 0, 0); gl.uniform3f(UFN.ld, ld[0], ld[1], ld[2]); gl.uniform2f(UFN.e01, e0, e1);")
# the face box (largest face, padded), for the height drawn at its own size
swap("      if (w / asp > bw) { bw = w / asp; best = [cx / n / asp, -cy / n, w / asp]; }",
     "      if (w / asp > bw) { bw = w / asp; best = [cx / n / asp, -cy / n, w / asp]; let a0 = 1, a1 = 0, b0 = 1, b1 = 0; f.forEach(p => { if (p[0] < a0) a0 = p[0]; if (p[0] > a1) a1 = p[0]; if (p[1] < b0) b0 = p[1]; if (p[1] > b1) b1 = p[1]; });\n"
     "        const px = 0.12 * (a1 - a0), py = 0.12 * (b1 - b0); fbox = [a0 - px, b0 - py, Math.max(0.02, a1 - a0 + 2 * px), Math.max(0.02, b1 - b0 + 2 * py)]; }")
swap("    const data = [], shfAll = []; let best = null, bw = 0;", "    const data = [], shfAll = []; let best = null, bw = 0, fbox = null;")

# ---- the cast pass ----
swap("  let progFN = null, UFN = null, fnFB = null,",
     "  const fsCast = `\n"
     "  precision highp float;\n"
     "  varying vec2 uv;\n"
     "  uniform sampler2D faceT;\n"
     "  uniform vec3 ld;\n"
     "  uniform vec2 sc;\n  uniform float fw;\n"
     "  void main(){\n"
     "    vec2 q = vec2(uv.x, 1.0 - uv.y); vec4 f0 = texture2D(faceT, q);\n"
     "    if (f0.g < 0.02) { gl_FragColor = vec4(0.0, 0.0, 0.0, 1.0); return; }\n"
     "    // towards the lamp across the picture (y down), and how fast a ray towards it climbs out of the face\n"
     "    vec2 dir = normalize(vec2(ld.x, -ld.y) + 1e-5), side = vec2(-dir.y, dir.x);\n"
     "    float rise = ld.z / max(0.05, length(ld.xy)), z0 = (f0.b - 0.5) * 0.5, acc = 0.0;\n"
     "    // steps offset differently at each texel (fixed steps print streaks), far enough to reach the nose from the jaw\n"
     "    float jt = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715))));\n"
     "    for (int k = -1; k <= 1; k++) { float sh = 0.0;\n"
     "      for (int i = 0; i < 32; i++) { float t = (float(i) + 0.5 + jt) * 0.018 * fw;\n"
     "        vec2 o = dir * t + side * float(k) * t * 0.14; vec4 fs = texture2D(faceT, clamp(q + o * sc, vec2(0.0), vec2(1.0)));\n"
     "        // above the ray: shadow, its edge widening with the distance from what casts it\n"
     "        float dh = (fs.b - 0.5) * 0.5 - (z0 + t * rise);\n"
     "        sh = max(sh, fs.g * smoothstep(0.0, 0.004 + 0.12 * t, dh - 0.003)); }\n"
     "      acc += sh; }\n"
     "    gl_FragColor = vec4(acc / 3.0, 0.0, 0.0, 1.0);\n"
     "  }`;\n"
     "  let progCast = null, UCc = null, castFB = null, hFB = null, castW = 0, castH = 0, castBox = null;\n"
     "  let progFN = null, UFN = null, fnFB = null,")
swap("try { progFN = mkFaceProg(); } catch (e) { progFN = null; } fnFB = null; fnBuf = null;",
     "try { progFN = mkFaceProg(); } catch (e) { progFN = null; } fnFB = null; fnBuf = null;"
     " try { progCast = mkProg(fsCast); UCc = {}; ['faceT','ld','sc','fw'].forEach(n => UCc[n] = gl.getUniformLocation(progCast, n)); } catch (e) { progCast = null; } castFB = null;")

# ---- the Caravaggio pass reads it ----
swap("'faceT','lowT','ld','pool'].forEach(n => UCa[n] = gl.getUniformLocation(progCar, n));",
     "'faceT','lowT','ld','pool','castT','cstr','cbox'].forEach(n => UCa[n] = gl.getUniformLocation(progCar, n));")
swap("  uniform vec3 ld, pool;\n  uniform sampler2D faceT, lowT;",
     "  uniform vec3 ld, pool;\n  uniform sampler2D faceT, lowT, castT;\n  uniform float cstr;\n  uniform vec4 cbox;")
swap("      sh *= mix(1.0, clamp(1.1 * sn / max(gn, 1e-3) / max(0.3, hl), 0.45, 1.3), fmk * (0.2 + 0.3 * hrd));\n",
     "      sh *= mix(1.0, clamp(1.1 * sn / max(gn, 1e-3) / max(0.3, hl), 0.45, 1.3), fmk * (0.2 + 0.3 * hrd));\n"
     "      // shadows the nose, brow, cheekbones and lips throw\n"
     "      { vec2 cq = (q - cbox.xy) / cbox.zw; if (cq.x > 0.0 && cq.y > 0.0 && cq.x < 1.0 && cq.y < 1.0) { vec2 ct = vec2(2.0 / 320.0, 2.0 / 320.0 * cbox.z / cbox.w * asp);\n"
     "        float cs = 0.4 * texture2D(castT, cq).r + 0.15 * (texture2D(castT, cq + vec2(ct.x, 0.0)).r + texture2D(castT, cq - vec2(ct.x, 0.0)).r + texture2D(castT, cq + vec2(0.0, ct.y)).r + texture2D(castT, cq - vec2(0.0, ct.y)).r);\n"
     "        sh *= 1.0 - cstr * cs * smoothstep(0.2, 0.8, f0.g); } }\n")
swap("        if (fcInfo) { gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, fnFB.t); }",
     "        if (fcInfo) { gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, fnFB.t); }\n"
     "        if (fcInfo && castFB) { gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, castFB.t); }\n"
     "        { const cb = castBox || [0, 0, 1, 1]; gl.uniform4f(UCa.cbox, cb[0], cb[1], cb[2], cb[3]); }\n"
     "        gl.uniform1i(UCa.castT, 4);\n"
     "        { const hr = P.carh == null ? 0.3 : P.carh, cs = 0.7 * (0.7 + 0.6 * hr);\n"
     "          gl.uniform1f(UCa.cstr, fcInfo && castBox ? Math.min(0.9, cs) : 0); }")

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Trim without playing</b>",
     "      <li><b>18 Dec 2026 · Caravaggio: cast shadows</b>. The nose, brow, cheekbones and lips now throw shadows "
     "across the face away from the lamp, soft-edged and widening with distance like a real lamp's. They follow "
     "Light from and Light height, and deepen with Chiaroscuro. Shadows stay on the face (not yet the chin onto the neck).</li>\n"
     "      <li><b>18 Dec 2026 · Trim without playing</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
