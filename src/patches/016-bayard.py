"""016: Bayard preset; Bayard paper, Paper texture, Sheet edges, Develop and fade.

Hippolyte Bayard's direct positives (1839-40): writing paper darkened in the sun to chocolate brown, then bleached
back by the light in the camera, towards slate blue-grey and a pale lavender-grey. Colours measured from his own
test sheet of papers: dark (86,69,60), slate (121,126,132), pale (185,179,178). Exposures took many minutes.

New controls (Film tab)
- Bayard paper: blue-sensitive, with the test sheet's colours; never reaches black.
- Paper texture: cloudy mottling from uneven fibres (kept subtle), short fibres in every direction, both stronger
  in the darks, where the image sits in the paper.
- Sheet edges: a darker grey band round the sheet and soft discolouration, worst in the corners; the middle stays
  clean, like Colour blotches on Old TV.
- Develop and fade: with the clip's own time, the picture emerges from dark over the first seconds and dissolves
  into bare paper over the last. Off in the preset. Clips only.
Long exposure now reaches about 7.7 s at full setting (unchanged up to 0.7), so in Bayard moving things fade out.

All of it runs in pass 1 with the Tintype plate: it is fixed to the sheet or changes slowly, so it can share the
long-exposure feedback, and the main shader stays the size it was.

Run as: python3 016-bayard.py wip.html wip.html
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
    "      ['pdmg',     'Plate damage',       0, 1,   0.01],\n",
    "      ['pdmg',     'Plate damage',       0, 1,   0.01],\n"
    "      ['paper',    'Bayard paper',       0, 1,   0.01],\n"
    "      ['ptex',     'Paper texture',      0, 1,   0.01],\n"
    "      ['pedge',    'Sheet edges',        0, 1,   0.01],\n"
    "      ['devf',     'Develop and fade',   0, 1,   0.01],\n")
swap("plate:0,dexp:0,pdmg:0,lexp:0}", "plate:0,dexp:0,pdmg:0,lexp:0,paper:0,ptex:0,pedge:0,devf:0}")
swap(
    'const HELP = {"plate"',
    'const HELP = {'
    '"paper": "Bayard\'s direct positive paper: chocolate-brown shadows turning slate blue-grey, pale lavender-grey '
    'lights, never black. <b>Colours from his own test sheet.</b>", '
    '"ptex": "The writing paper the picture sits in: faint cloudy unevenness and fibres, most visible in the darks.", '
    '"pedge": "A darker band round the sheet and soft stains towards the corners; the middle stays clean.", '
    '"devf": "On a clip: the picture develops out of the dark at the start and fades into bare paper at the end.", '
    '"plate"')
swap(
    '"lexp": "Long exposure: anything that moves smears and doubles, as when a plate takes seconds to expose. '
    'Still parts stay sharp.", ',
    '"lexp": "Long exposure: anything that moves smears and doubles, as when a plate takes seconds to expose. '
    'Still parts stay sharp. <b>Near full, moving things fade out altogether.</b>", ')

# ---------- preset ----------
swap(
    "    'Tintype':     {plate:1,lexp:.45,dexp:.15,vignette:.55,edgefocus:.5,soft:.15,grain:.08,gsize:.2},\n",
    "    'Tintype':     {plate:1,lexp:.45,dexp:.15,vignette:.55,edgefocus:.5,soft:.15,grain:.08,gsize:.2},\n"
    "    // Bayard direct positive: brown-to-slate paper, misty, an exposure so long that moving things fade out,\n"
    "    // paper fibres and stained edges; Develop and fade is left to Adjust\n"
    "    'Bayard':      {paper:1,lexp:.95,ptex:.5,pedge:.7,soft:.35,vignette:.15,grain:.05,gsize:.2},\n")
swap("Film: ['Film', 'Art Film', 'Tintype'],", "Film: ['Film', 'Art Film', 'Tintype', 'Bayard'],")

# ---------- pass 1 shader ----------
swap(
    "  uniform sampler2D dblA, dblB; // two earlier frames of the clip for the double exposure, cross-faded by dmix\n",
    "  uniform sampler2D dblA, dblB; // two earlier frames of the clip for the double exposure, cross-faded by dmix\n"
    "  uniform float paper, ptex, pedge, devf, vtime, vdur; // Bayard paper; clip time and length for Develop and fade\n"
    "  // no sin(): phone GPUs lose precision on sin() of large values\n"
    "  float hashA(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }\n"
    "  float vnA(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);\n"
    "    return mix(mix(hashA(i), hashA(i + vec2(1.0, 0.0)), f.x), mix(hashA(i + vec2(0.0, 1.0)), hashA(i + vec2(1.0, 1.0)), f.x), f.y); }\n")

swap("    if (dexp > 0.0 || plate > 0.0) {\n", "    if (dexp > 0.0 || plate > 0.0 || paper > 0.0) {\n")
swap(
    "        c = mix(both, r / 255.0, plate);\n      } else c = both;\n    }\n",
    "        c = mix(both, r / 255.0, plate);\n      } else c = both;\n"
    "      if (paper > 0.0) {\n"
    "        // Bayard: silver iodide also sees mostly blue. The sun-darkened paper is chocolate brown, and light\n"
    "        // bleaches it towards slate blue-grey, then a pale lavender-grey; it never reaches black or white\n"
    "        float e = min(1.0, dot(a, vec3(0.05, 0.25, 0.70)) * 1.6);\n"
    "        if (dexp > 0.0) e = 1.0 - (1.0 - e) * (1.0 - min(1.0, dot(b, vec3(0.05, 0.25, 0.70)) * 1.6));\n"
    "        float g = clamp((pow(e, 1.0 / 2.2) - 0.04) / 0.9, 0.0, 1.0);\n"
    "        vec3 r = mix(vec3(86.0, 69.0, 60.0), vec3(121.0, 126.0, 132.0), clamp(g / 0.45, 0.0, 1.0));\n"
    "        r = mix(r, vec3(185.0, 179.0, 178.0), clamp((g - 0.45) / 0.55, 0.0, 1.0));\n"
    "        c = mix(c, r / 255.0, paper);\n"
    "      }\n"
    "    }\n"
    "    if (ptex > 0.0) {\n"
    "      // paper texture: cloudy mottling from uneven fibre clumping at three sizes (kept subtle) and short fibres\n"
    "      // in every direction; stronger in the darks, where the silver sits in the fibres. Fixed to the sheet\n"
    "      vec2 sp = uv * accRes / max(1.0, accRes.y / 540.0);\n"
    "      float mo = (vnA(sp / 3.0 + 1.3) - 0.5) * 0.5 + (vnA(sp / 9.0 + 7.7) - 0.5) * 0.35 + (vnA(sp / 24.0 + 3.1) - 0.5) * 0.25;\n"
    "      float fb = vnA(vec2(sp.x * 0.35, sp.y * 1.6) + 5.0) + vnA(vec2((sp.x + sp.y) * 0.9, (sp.y - sp.x) * 0.2) + 9.0)\n"
    "               + vnA(vec2((sp.x - sp.y) * 0.9, (sp.x + sp.y) * 0.2) + 13.0) - 1.5;\n"
    "      float dk = 1.0 - clamp(dot(c, vec3(0.299, 0.587, 0.114)) / 0.6, 0.0, 1.0);\n"
    "      c *= 1.0 + (mo * 0.25 + fb * 0.1) * ptex * (0.6 + 0.8 * dk);\n"
    "    }\n"
    "    if (pedge > 0.0) {\n"
    "      // sheet edges: a darker grey band round the sheet, wavering, and soft stains that are worst in the\n"
    "      // corners, some bleached pale and some browned; the middle of the sheet stays clean\n"
    "      vec2 e2 = min(uv, 1.0 - uv) * accRes / accRes.y;\n"
    "      float band = clamp(1.0 - (min(e2.x, e2.y) + (vnA(uv * vec2(9.0, 7.0) + 11.0) - 0.5) * 0.06) / 0.065, 0.0, 1.0) * 0.7;\n"
    "      c = mix(c, vec3(91.0, 89.0, 88.0) / 255.0, band * pedge);\n"
    "      float cw = pow(clamp((length((uv - 0.5) * vec2(2.0, 2.2)) - 0.55) / 0.6, 0.0, 1.0), 1.5);\n"
    "      float n = ((vnA(uv * 4.0 + 21.0) + 0.5 * vnA(uv * 9.0 + 5.0)) / 1.5 - 0.5) / 0.14;\n"
    "      c = mix(c, vec3(200.0, 196.0, 194.0) / 255.0, clamp(n * 0.8 - 0.3, 0.0, 1.5) * cw * 0.5 * pedge);\n"
    "      c = mix(c, vec3(0.42, 0.30, 0.21), clamp(-n * 0.8 - 0.5, 0.0, 1.5) * cw * 0.35 * pedge);\n"
    "    }\n"
    "    if (devf > 0.0 && vdur > 0.0) {\n"
    "      // develop and fade, on the clip's own time: out of the dark over the first 3 s, into bare paper over the\n"
    "      // last 6 s (shorter clips scale both down)\n"
    "      float tin = min(3.0, vdur * 0.2), tout = min(6.0, vdur * 0.4);\n"
    "      float dv = 1.0 - smoothstep(0.0, tin, vtime), fd = smoothstep(vdur - tout, vdur, vtime);\n"
    "      vec3 bare = paper > 0.0 ? vec3(185.0, 179.0, 178.0) / 255.0 : vec3(0.86, 0.82, 0.74);\n"
    "      c = mix(c, c * 0.12, dv * devf);\n"
    "      c = mix(c, bare, fd * devf);\n"
    "    }\n")

# ---------- JS ----------
swap(
    "'plate','dexp','lexpK','dzoom','dmix','dblA','dblB'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));",
    "'plate','dexp','lexpK','dzoom','dmix','dblA','dblB','paper','ptex','pedge','devf','vtime','vdur'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));")
swap(
    "    const platev = showOrig ? 0 : (P.plate || 0), dexpv = showOrig ? 0 : (P.dexp || 0), lexpv = showOrig ? 0 : (P.lexp || 0);\n"
    "    const passKey = chroma + '|' + smear + '|' + palv + '|' + compv + '|' + vcolv + '|' + platev + '|' + dexpv;\n",
    "    const platev = showOrig ? 0 : (P.plate || 0), dexpv = showOrig ? 0 : (P.dexp || 0), lexpv = showOrig ? 0 : (P.lexp || 0);\n"
    "    const paperv = showOrig ? 0 : (P.paper || 0), ptexv = showOrig ? 0 : (P.ptex || 0), pedgev = showOrig ? 0 : (P.pedge || 0), devfv = showOrig ? 0 : (P.devf || 0);\n"
    "    const passKey = chroma + '|' + smear + '|' + palv + '|' + compv + '|' + vcolv + '|' + platev + '|' + dexpv + '|' + paperv + '|' + ptexv + '|' + pedgev + '|' + devfv;\n")
swap(
    "    if (changed) glowLeft = lexpv > 0 ? 150 : 45;",
    "    if (changed) glowLeft = lexpv > 0 ? (lexpv > 0.7 ? 420 : 150) : 45;")
swap(
    "      const lt = lexpv > 0 ? 0.08 + 1.6 * lexpv * lexpv : 0;\n",
    "      // above 0.7 it stretches to about 7.7 s, long enough for moving things to fade out (Bayard)\n"
    "      const lt = lexpv > 0 ? 0.08 + 1.6 * lexpv * lexpv + 6 * Math.max(0, lexpv - 0.7) ** 2 / 0.09 : 0;\n")
swap(
    "      gl.uniform1f(UA.plate, platev); gl.uniform1f(UA.dexp, dexpv);\n",
    "      gl.uniform1f(UA.plate, platev); gl.uniform1f(UA.dexp, dexpv);\n"
    "      gl.uniform1f(UA.paper, paperv); gl.uniform1f(UA.ptex, ptexv); gl.uniform1f(UA.pedge, pedgev); gl.uniform1f(UA.devf, devfv);\n"
    "      gl.uniform1f(UA.vtime, hasVideo ? (vf ? vf.t : video.currentTime) : 0);\n"
    "      gl.uniform1f(UA.vdur, hasVideo && isFinite(video.duration) ? video.duration : 0);\n")
# the frame kept for a double exposure stays untouched
swap(
    "          gl.uniform1f(UA.plate, 0); gl.uniform1f(UA.dexp, 0); gl.uniform1f(UA.lexpK, 0);\n",
    "          gl.uniform1f(UA.plate, 0); gl.uniform1f(UA.dexp, 0); gl.uniform1f(UA.lexpK, 0);\n"
    "          gl.uniform1f(UA.paper, 0); gl.uniform1f(UA.ptex, 0); gl.uniform1f(UA.pedge, 0); gl.uniform1f(UA.devf, 0);\n")
# preset tiles: paper tone, texture and edges show; no time, so no develop and fade
swap(
    "gl.uniform1f(UA.dexp, 0); gl.uniform1f(UA.lexpK, 0); gl.uniform1f(UA.dzoom, 1); gl.uniform1f(UA.dmix, 0);",
    "gl.uniform1f(UA.dexp, 0); gl.uniform1f(UA.lexpK, 0); gl.uniform1f(UA.dzoom, 1); gl.uniform1f(UA.dmix, 0); "
    "gl.uniform1f(UA.paper, S.paper || 0); gl.uniform1f(UA.ptex, S.ptex || 0); gl.uniform1f(UA.pedge, S.pedge || 0); "
    "gl.uniform1f(UA.devf, 0); gl.uniform1f(UA.vdur, 0);")

# ---------- changelog ----------
anchor = "      <li><b>1 Dec 2026 · Fix: − and + in Adjust</b>"
swap(anchor,
     "      <li><b>1 Dec 2026 · Bayard</b> (Film). Hippolyte Bayard's direct positives of 1839–40: writing paper "
     "darkened in the sun to chocolate brown, then bleached by the light in the camera. <b>Bayard paper</b> (Film "
     "tab): the colours of his own test sheet, from brown shadows to slate blue-grey and a pale lavender-grey, never "
     "black. <b>Paper texture</b>: faint cloudy unevenness and fibres, most visible in the darks. <b>Sheet edges</b>: a "
     "darker band round the sheet and soft stains towards the corners. His exposures took minutes, so the preset "
     "uses a very long exposure: moving things fade out and only what stays still remains (<b>Long exposure</b> now "
     "reaches about 8 s at full). <b>Develop and fade</b> (off in the preset): on a clip, the picture develops out of "
     "the dark at the start and fades into bare paper at the end.</li>\n" + anchor)

open(dst, 'w', encoding='utf-8').write(html)
print('016 applied')
