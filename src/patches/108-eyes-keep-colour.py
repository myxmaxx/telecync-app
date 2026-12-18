"""108 · Caravaggio: eyes keep their colour.
The user, on the method mocks: "Eyes are different shades compared to original" (and 7408, the original: pale
grey-green, both alike). Measured on 7350 at 7.3 s: the irises went from grey (saturation 22) to olive-khaki
(saturation 53-58). Caravaggio's colours hold cool hues down by 45% and add a warm varnish (blue x0.9): on pale
grey-blue eyes that leaves khaki, as it did to her lips (107). The eye on the far side of the lamp is also darker
(it is in the nose's shadow): that is the light, not the colour, and stays.
- The face model's eye openings (the strips 100 added) are marked in the face texture's alpha (0 there, 1 elsewhere).
- Inside them, Caravaggio keeps the footage's own colour: no cool hold, no varnish. The light still falls on them as
  on the rest of the face.

usage: python3 108-eyes-keep-colour.py in.html out.html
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


# the face pass can mark the eyes (alpha 0)
swap("    const f = `precision highp float; varying vec3 n; varying float vz; uniform vec3 ld; uniform vec2 e01; uniform float p80;",
     "    const f = `precision highp float; varying vec3 n; varying float vz; uniform vec3 ld; uniform vec2 e01; uniform float p80, eye;")
swap("        gl_FragColor = vec4(clamp(shf / p80, 0.25, 1.1) / 1.1, 1.0, clamp(0.5 + vz * 2.0, 0.0, 1.0), 1.0); }`;",
     "        gl_FragColor = vec4(clamp(shf / p80, 0.25, 1.1) / 1.1, 1.0, clamp(0.5 + vz * 2.0, 0.0, 1.0), 1.0 - eye); }`;")
swap("e01: gl.getUniformLocation(pr, 'e01'), p80: gl.getUniformLocation(pr, 'p80')};",
     "e01: gl.getUniformLocation(pr, 'e01'), p80: gl.getUniformLocation(pr, 'p80'), eye: gl.getUniformLocation(pr, 'eye')};")
swap("    gl.uniform4f(UFN.xf, 1, 1, 0, 0); gl.uniform3f(UFN.ld, ld[0], ld[1], ld[2]); gl.uniform2f(UFN.e01, e0, e1); gl.uniform1f(UFN.p80, p80);",
     "    gl.uniform4f(UFN.xf, 1, 1, 0, 0); gl.uniform3f(UFN.ld, ld[0], ld[1], ld[2]); gl.uniform2f(UFN.e01, e0, e1); gl.uniform1f(UFN.p80, p80); gl.uniform1f(UFN.eye, 0);")
swap("    gl.drawArrays(gl.TRIANGLES, 0, data.length / 6);\n    // back to the full-screen quad every other pass draws with",
     "    gl.drawArrays(gl.TRIANGLES, 0, data.length / 6);\n"
     "    // the eye openings again, marked (alpha 0): Caravaggio's colours leave the eyes alone (the two eye strips follow CAR_TRI in each face)\n"
     "    gl.uniform1f(UFN.eye, 1);\n"
     "    for (let k = 0; k < data.length / 6 / CAR_FILL.length; k++) gl.drawArrays(gl.TRIANGLES, k * CAR_FILL.length + CAR_TRI.length, 84);\n"
     "    gl.uniform1f(UFN.eye, 0);\n"
     "    // back to the full-screen quad every other pass draws with")
# Caravaggio keeps the footage's colour in the eyes
swap("    vec3 alb = hsv2rgb(h) * vec3(1.06, 1.0, mix(0.9, 1.0, pinkish));",
     "    vec3 alb = hsv2rgb(h) * vec3(1.06, 1.0, mix(0.9, 1.0, pinkish));\n"
     "    // the eyes keep their own colour (pale eyes otherwise turn khaki)\n"
     "    if (hasFace > 0.5) alb = mix(alb, pic, 1.0 - texture2D(faceT, clamp(q, vec2(0.0), vec2(1.0))).a);")

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Caravaggio: lips keep their colour</b>",
     "      <li><b>18 Dec 2026 · Caravaggio: eyes keep their colour</b>. Pale eyes no longer turn khaki: the eyes keep the "
     "footage’s own colour, while the lamp still lights them like the rest of the face.</li>\n"
     "      <li><b>18 Dec 2026 · Caravaggio: lips keep their colour</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
