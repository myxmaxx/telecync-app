"""014: Tintype preset, with long exposure and double exposure; Plate damage in the Film tab.

New controls
- Film tab: Tintype plate (blue-sensitive collodion and the plate's tones), Double exposure, Plate damage.
- Motion & B&W tab: Long exposure.

Where they run
- Plate tone, double exposure and long exposure run in pass 1 (the accumulation pass), which sees the clip's
  own colours and already keeps the previous frame. The main shader is near the size phones will compile.
- Plate damage runs in the main shader after the grain, so it never feeds back into trails.
- Double exposure keeps two extra frames, sized with the accumulation buffers (acc[2], acc[3]).

Tones are measured from two wet-plate portraits: deepest black about (6,5,4), darks red-brown (46,36,33),
mids (74,64,60), highlights capped at a dull warm grey near (150,135,123). Damage is measured from a damaged
plate: blotches about twice the fine texture, pale and dark specks on about 1.6% of the picture.

Run as: python3 014-tintype.py wip.html wip.html
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global html
    found = html.count(old)
    if found != count:
        raise SystemExit(f'expected {count} match(es), found {found}: {old[:90]!r}')
    html = html.replace(old, new)


# ---------- controls ----------
swap(
    "      ['fhal',     'Film halation',      0, 1,   0.01],\n",
    "      ['fhal',     'Film halation',      0, 1,   0.01],\n"
    "      ['plate',    'Tintype plate',      0, 1,   0.01],\n"
    "      ['dexp',     'Double exposure',    0, 1,   0.01],\n"
    "      ['pdmg',     'Plate damage',       0, 1,   0.01],\n")
swap(
    "      ['dens',     'Density flicker',    0, 1,   0.01],\n",
    "      ['dens',     'Density flicker',    0, 1,   0.01],\n"
    "      ['lexp',     'Long exposure',      0, 1,   0.01],\n")
swap("dline:0,tstart:0,tloss:0}", "dline:0,tstart:0,tloss:0,plate:0,dexp:0,pdmg:0,lexp:0}")

swap(
    'const HELP = {"bright"',
    'const HELP = {'
    '"plate": "A wet-plate tintype: the plate only sees blue light, so reds go dark and blues go pale, '
    'with brown shadows and highlights that stay a dull warm grey. <b>Tones taken from real plates.</b>", '
    '"dexp": "A second exposure on the same plate: a moment from a few seconds earlier in the clip shows '
    'through the darks (on a photo, a closer view of it). <b>Raise it for a stronger ghost.</b>", '
    '"pdmg": "The surface of a hand-poured plate: uneven blotches, dust and pale specks, fine scratches.", '
    '"lexp": "Long exposure: anything that moves smears and doubles, as when a plate takes seconds to expose. '
    'Still parts stay sharp.", '
    '"bright"')

# ---------- preset ----------
swap(
    "    'Art Film':    {grain:.6,gsize:.6,stock:.6,reds:.8,rolloff:.5,fcon:.25,fhal:.35,weave:.5,dens:.3,rev:.75,"
    "bwfilt:.5,soft:.45,vignette:.35,cool:.25,bloom:.1,judder:.5,sFilm:.7},\n",
    "    'Art Film':    {grain:.6,gsize:.6,stock:.6,reds:.8,rolloff:.5,fcon:.25,fhal:.35,weave:.5,dens:.3,rev:.75,"
    "bwfilt:.5,soft:.45,vignette:.35,cool:.25,bloom:.1,judder:.5,sFilm:.7},\n"
    "    // wet-plate tintype: blue-sensitive plate tones, sharp centre melting to the edges, a long exposure that\n"
    "    // smears movement, and a faint second exposure from earlier in the clip; damage is left to Adjust\n"
    "    'Tintype':     {plate:1,lexp:.45,dexp:.15,vignette:.55,edgefocus:.5,soft:.15,grain:.08,gsize:.2},\n")
swap("Film: ['Film', 'Art Film'],", "Film: ['Film', 'Art Film', 'Tintype'],")

# ---------- pass 1 shader ----------
swap(
    "  uniform sampler2D src, prev;\n  uniform float ghost, first, chroma;\n",
    "  uniform sampler2D src, prev;\n  uniform float ghost, first, chroma;\n"
    "  uniform float plate, dexp, lexpK, dzoom, dmix; // tintype plate, double exposure, long exposure\n"
    "  uniform sampler2D dblA, dblB; // two earlier frames of the clip for the double exposure, cross-faded by dmix\n")

swap(
    "    vec3 p = texture2D(prev, vec2(uv.x, 1.0 - uv.y)).rgb;\n"
    "    vec3 o = first > 0.5 ? c : mix(c, p, ghost * 0.8);\n",
    "    if (dexp > 0.0 || plate > 0.0) {\n"
    "      // double exposure: a second exposure on the same plate. Light adds, so either picture shows where the\n"
    "      // other is dark. On a clip the second picture is a moment from earlier; on a photo, a closer view of it\n"
    "      vec3 c2 = vec3(0.0);\n"
    "      if (dexp > 0.0) c2 = dzoom > 1.0 ? srcT((uv - 0.5) / dzoom + 0.5).rgb\n"
    "        : mix(texture2D(dblA, vec2(uv.x, 1.0 - uv.y)).rgb, texture2D(dblB, vec2(uv.x, 1.0 - uv.y)).rgb, dmix);\n"
    "      vec3 a = pow(max(c, 0.0), vec3(2.2)), b = pow(max(c2, 0.0), vec3(2.2)) * dexp;\n"
    "      vec3 both = pow(1.0 - (1.0 - a) * (1.0 - b), vec3(1.0 / 2.2));\n"
    "      if (plate > 0.0) {\n"
    "        // tintype: collodion records only blue and ultraviolet light, so reds go dark and blues go pale.\n"
    "        // The plate is silver on dark metal: true black, red-brown shadows, highlights that never pass a dull\n"
    "        // warm grey. Tones sampled from two wet-plate portraits\n"
    "        float e = min(1.0, dot(a, vec3(0.05, 0.25, 0.70)) * 1.5);\n"
    "        if (dexp > 0.0) e = 1.0 - (1.0 - e) * (1.0 - min(1.0, dot(b, vec3(0.05, 0.25, 0.70)) * 1.5));\n"
    "        float g = pow(clamp((pow(e, 1.0 / 2.2) - 0.06) / 0.9, 0.0, 1.0), 1.3);\n"
    "        vec3 r = mix(vec3(6.0, 5.0, 4.0), vec3(12.0, 8.0, 5.0), clamp(g / 0.10, 0.0, 1.0));\n"
    "        r = mix(r, vec3(46.0, 36.0, 33.0), clamp((g - 0.10) / 0.10, 0.0, 1.0));\n"
    "        r = mix(r, vec3(74.0, 64.0, 60.0), clamp((g - 0.20) / 0.13, 0.0, 1.0));\n"
    "        r = mix(r, vec3(117.0, 105.0, 98.0), clamp((g - 0.33) / 0.13, 0.0, 1.0));\n"
    "        r = mix(r, vec3(150.0, 135.0, 123.0), clamp((g - 0.46) / 0.16, 0.0, 1.0));\n"
    "        r = mix(r, vec3(160.0, 145.0, 132.0), clamp((g - 0.62) / 0.38, 0.0, 1.0));\n"
    "        c = mix(both, r / 255.0, plate);\n"
    "      } else c = both;\n"
    "    }\n"
    "    vec3 p = texture2D(prev, vec2(uv.x, 1.0 - uv.y)).rgb;\n"
    "    vec3 o = first > 0.5 ? c : mix(c, p, ghost * 0.8);\n"
    "    if (first < 0.5 && lexpK > 0.0) {\n"
    "      // long exposure: the plate gathers light for seconds, so the picture is the average of that time and\n"
    "      // anything that moves smears and doubles. Each frame moves a share of the way towards the new picture;\n"
    "      // the 1/255 step stops 8-bit rounding from leaving a faint trail that never clears\n"
    "      vec3 d = o - p, st = d * (1.0 - lexpK);\n"
    "      o = p + sign(d) * min(abs(d), max(abs(st), vec3(1.0 / 255.0)));\n"
    "    }\n")

# ---------- main shader: plate damage ----------
swap(
    "  uniform float grain, gsize, stock, reds, rolloff, fcon, fhal, weave, dens, mono, rev, bwfilt;\n",
    "  uniform float grain, gsize, stock, reds, rolloff, fcon, fhal, weave, dens, mono, rev, bwfilt;\n"
    "  uniform float pdmg; // plate damage\n")
swap(
    "      col += g * grain * 0.32 * (0.2 + 3.2 * lg * (1.0 - lg));\n    }\n",
    "      col += g * grain * 0.32 * (0.2 + 3.2 * lg * (1.0 - lg));\n    }\n"
    "    // plate damage: the surface of a hand-poured wet plate. Uneven coating leaves soft blotches of density,\n"
    "    // dust and bubbles leave dark and pale specks, handling leaves fine scratches. The blotches belong to the\n"
    "    // plate and stay put; specks change 12 times a second and scratches about once a second. Measured from a\n"
    "    // damaged plate: blotches about twice the strength of the fine texture, specks on about 1.6% of it\n"
    "    if (pdmg > 0.0) {\n"
    "      float m = vnoise(t * 3.0 + 0.7) * 0.6 + vnoise(t * 9.0 + 3.1) * 0.4 - 0.5;\n"
    "      m += (vnoise(t * 70.0 + 5.3) - 0.5) * 0.35;\n"
    "      col *= max(1.0 + m * pdmg * 0.6, 0.0);\n"
    "      // specks: round, of varied size, about 40% pale (bubbles, pinholes) and the rest dark (dust)\n"
    "      float fr = floor(time * 12.0);\n"
    "      vec2 cs = gl_FragCoord.xy / (6.0 * max(1.0, res.y / 540.0)), ci = floor(cs) + fr * vec2(7.13, 3.31);\n"
    "      if (hash(ci) < 0.3 * pdmg) {\n"
    "        vec2 c0 = vec2(hash(ci + 1.7), hash(ci + 4.1)) * 0.6 + 0.2;\n"
    "        float r = 0.07 + 0.16 * hash(ci + 9.3) * hash(ci + 2.9);\n"
    "        float sa = smoothstep(r, r * 0.45, length(fract(cs) - c0));\n"
    "        col = mix(col, hash(ci + 6.6) < 0.4 ? vec3(0.80, 0.77, 0.72) : vec3(0.02), sa * 0.85);\n"
    "      }\n"
    "      if (lite < 0.5) {\n"
    "        float sf = floor(time);\n"
    "        for (int i = 0; i < 2; i++) {\n"
    "          float fi = float(i);\n"
    "          float on = step(0.45, hash(vec2(sf, fi * 5.3 + 1.0)));\n"
    "          float xl = hash(vec2(sf, fi * 13.7)) + (t.y - 0.5) * (hash(vec2(sf, fi + 9.0)) - 0.5) * 0.08;\n"
    "          float brk = step(hash(vec2(floor(t.y * 40.0), sf + fi * 3.0)), 0.75);\n"
    "          col = mix(col, col * 0.5 + 0.25, on * brk * pdmg * 0.6 * smoothstep(1.2, 0.0, abs(t.x - xl) * res.x));\n"
    "        }\n"
    "      }\n"
    "    }\n")
swap("'interlace','soft','sharpen','frame','sepia'];", "'interlace','soft','sharpen','frame','sepia','pdmg'];")

# ---------- JS: buffers, uniforms, pass 1 ----------
swap(
    "    acc = [0,1].map(() => ({t: mkTex(), f: gl.createFramebuffer()}));\n",
    "    // acc[0] and acc[1] ping-pong; acc[2] and acc[3] hold earlier frames for the double exposure\n"
    "    acc = [0,1,2,3].map(() => ({t: mkTex(), f: gl.createFramebuffer()}));\n"
    "    dblReady = false;\n")
swap(
    "['src','prev','ghost','first','chroma','glowK','tvs','pal','comp','accRes','vcol','srcIn'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));",
    "['src','prev','ghost','first','chroma','glowK','tvs','pal','comp','accRes','vcol','srcIn','plate','dexp','lexpK','dzoom','dmix','dblA','dblB'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));")
swap(
    "  let accW = 0, accH = 0, accCur = 0, accFresh = true;\n",
    "  let accW = 0, accH = 0, accCur = 0, accFresh = true;\n"
    "  // double exposure: two earlier frames of the clip (acc[2], acc[3]); a new one is kept every 5 s and faded in\n"
    "  // over 1.5 s once it is 2 s old, so the second picture is always a moment from a few seconds before\n"
    "  let dblCur = 0, dblT = 0, dblReady = false;\n")

swap(
    "    const passKey = chroma + '|' + smear + '|' + palv + '|' + compv + '|' + vcolv;\n",
    "    const platev = showOrig ? 0 : (P.plate || 0), dexpv = showOrig ? 0 : (P.dexp || 0), lexpv = showOrig ? 0 : (P.lexp || 0);\n"
    "    const passKey = chroma + '|' + smear + '|' + palv + '|' + compv + '|' + vcolv + '|' + platev + '|' + dexpv;\n")
swap(
    "    if (changed) glowLeft = 45; else if (glow > 0 && hasVideo && video.paused && glowLeft > 0) { glowLeft--; changed = true; }\n",
    "    // a long exposure also keeps settling after the picture stops, so it gets the same extra frames, more of them\n"
    "    if (changed) glowLeft = lexpv > 0 ? 150 : 45; else if ((glow > 0 || lexpv > 0) && hasVideo && video.paused && glowLeft > 0) { glowLeft--; changed = true; }\n")

swap(
    "      gl.uniform3f(UA.glowK, gk(0.15), gk(0.07), gk(0.04));\n      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);\n",
    "      gl.uniform3f(UA.glowK, gk(0.15), gk(0.07), gk(0.04));\n"
    "      // long exposure: time constant up to about 1.7 s at full setting, over the real time since the last frame\n"
    "      const lt = lexpv > 0 ? 0.08 + 1.6 * lexpv * lexpv : 0;\n"
    "      gl.uniform1f(UA.lexpK, lt > 0 ? Math.exp(-dt / lt) : 0);\n"
    "      gl.uniform1f(UA.plate, platev); gl.uniform1f(UA.dexp, dexpv);\n"
    "      const dct = hasVideo ? (vf ? vf.t : video.currentTime) : 0;\n"
    "      gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, acc[2 + (1 - dblCur)].t);\n"
    "      gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, acc[2 + dblCur].t);\n"
    "      gl.uniform1i(UA.dblA, 6); gl.uniform1i(UA.dblB, 7);\n"
    "      gl.uniform1f(UA.dmix, hasVideo && dblReady ? Math.min(1, Math.max(0, (dct - dblT - 2) / 1.5)) : 0);\n"
    "      gl.uniform1f(UA.dzoom, hasVideo ? 1 : 1.35);\n"
    "      gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, prev.t);\n"
    "      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);\n")

swap(
    "      gl.bindFramebuffer(gl.FRAMEBUFFER, null);\n      accCur = 1 - accCur; accFresh = false;\n",
    "      if (dexpv > 0 && hasVideo) {\n"
    "        // keep this frame, untouched, for a later double exposure: on a fresh start both stores, else every 5 s\n"
    "        const fresh = !dblReady || accFresh || dct < dblT - 0.05;\n"
    "        if (fresh || dct - dblT >= 5) {\n"
    "          gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, null);\n"
    "          gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, null);\n"
    "          gl.uniform1f(UA.first, 1); gl.uniform1f(UA.ghost, 0); gl.uniform1f(UA.chroma, 0); gl.uniform1f(UA.tvs, 0);\n"
    "          gl.uniform1f(UA.pal, 0); gl.uniform1f(UA.vcol, 0); gl.uniform1f(UA.comp, 0); gl.uniform3f(UA.glowK, 0, 0, 0);\n"
    "          gl.uniform1f(UA.plate, 0); gl.uniform1f(UA.dexp, 0); gl.uniform1f(UA.lexpK, 0);\n"
    "          const into = fresh ? [2, 3] : [2 + (1 - dblCur)];\n"
    "          into.forEach(k => {\n"
    "            gl.bindFramebuffer(gl.FRAMEBUFFER, acc[k].f);\n"
    "            gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, acc[k].t, 0);\n"
    "            gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);\n"
    "          });\n"
    "          if (!fresh) dblCur = 1 - dblCur;\n"
    "          dblT = dct; dblReady = true;\n"
    "        }\n"
    "      }\n"
    "      gl.bindFramebuffer(gl.FRAMEBUFFER, null);\n      accCur = 1 - accCur; accFresh = false;\n")

# preset tiles: the plate tone shows in the tile (no history there, so no double or long exposure)
swap(
    "gl.uniform2f(UA.accRes, SWW, SWH); gl.uniform2f(UA.srcIn, 0, 0);",
    "gl.uniform2f(UA.accRes, SWW, SWH); gl.uniform2f(UA.srcIn, 0, 0); gl.uniform1f(UA.plate, S.plate || 0); "
    "gl.uniform1f(UA.dexp, 0); gl.uniform1f(UA.lexpK, 0); gl.uniform1f(UA.dzoom, 1); gl.uniform1f(UA.dmix, 0);")

# ---------- changelog ----------
anchor = "      <li><b>1 Dec 2026 · Fewer presets</b>"
swap(anchor,
     "      <li><b>1 Dec 2026 · Tintype</b> (Film). A wet-plate tintype, built from real plates. <b>Tintype plate</b> "
     "(Film tab): collodion only records blue and ultraviolet light, so reds go dark and blues go pale; the tones "
     "come from two wet-plate portraits, with true black, red-brown shadows and highlights that stop at a dull warm "
     "grey. <b>Long exposure</b> (Motion tab): a plate takes seconds to expose, so anything that moves smears and "
     "doubles while still parts stay sharp. <b>Double exposure</b> (Film tab): a moment from a few seconds earlier in "
     "the clip shows through the darks, as two exposures on one plate (on a photo, a closer view of it). The preset "
     "adds a sharp centre melting to soft, dark edges. <b>Plate damage</b> (Film tab, off in the preset): blotches "
     "from uneven coating, dust and pale specks, and fine scratches, measured from a damaged plate.</li>\n" + anchor)

open(dst, 'w', encoding='utf-8').write(html)
print('014 applied')
