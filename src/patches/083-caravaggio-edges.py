"""083 · Caravaggio: lost and found edges, the light aims at the face, hair melts into the dark.

From the user's export 7290 ("it just looks like a cutout"): the figure was cut out by one hard outline all round,
its shadow side lifted, so every edge showed. In the paintings the outline is lost and found: crisp where the light
strikes, gone on the shadow side, where the body is as dark as the room (David's far shoulder, Jerome's robe).
- Lost edges: towards the outline, the shadow side sinks to the room's black, so its edge vanishes; the middle of a
  shadowed face keeps Judith's warm brown.
- A blend at the line: the outline is feathered into the dark (a mask feather; the picture stays sharp): ~1% of the
  width where lit, ~2.5% on the shadow side.
- Hair: the outermost pixels held the old bright background (a pale rim); near the outline the colour is taken from
  just inside (the darkest nearby), and dark parts near the outline (dark hair) melt into the black, as in the paintings.
- The light aims at the face: the nearest part of the subject (nose, chin) lies on the side the face is turned to, so
  Light from is now measured from that side: low is from the side the face turns towards, the middle from above, high
  from behind. (7290, a profile facing right, was lit from behind.) Eased over frames, so it never flips.
- Violet held down with greens and blues (dark hair went plum); the depth samples spread wider (less mesh on smooth skin).

usage: python3 083-caravaggio-edges.py in.html out.html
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


# wider, calmer depth samples
swap("  float DS(vec2 q){ vec2 e = vec2(0.02, 0.02 * asp) * (0.85 + 0.3 * jr); float s = D(q) * 0.2;",
     "  float DS(vec2 q){ vec2 e = vec2(0.028, 0.028 * asp) * (0.85 + 0.3 * jr); float s = D(q) * 0.2;")
swap("    vec2 e = vec2(0.03, 0.03 * asp);\n    float z = DS(q);", "    vec2 e = vec2(0.04, 0.04 * asp);\n    float z = DS(q);")
# the subject mask as a function
swap("  vec3 rgb2hsv(vec3 c){ vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);",
     "  // the subject mask, from the depth averaged over a small cross (the raw depth would print its texel steps)\n"
     "  float KP(vec2 q){ vec2 o = vec2(0.006, 0.006 * asp); float d = 0.4 * D(q) + 0.15 * (D(q + vec2(o.x, 0.0)) + D(q - vec2(o.x, 0.0)) + D(q + vec2(0.0, o.y)) + D(q - vec2(0.0, o.y)));\n"
     "    return smoothstep(thr - 0.12, thr + 0.06, d); }\n"
     "  vec3 rgb2hsv(vec3 c){ vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);")
# edges, blend, hair
swap("""    // what is behind the subject sinks to black
    float keep = smoothstep(thr - 0.12, thr + 0.06, D(q));""",
     """    // what is behind the subject sinks to black
    float keep = KP(q);
    // the mask near here at several sizes: a narrow and a wide feather for the line, and how deep inside the figure
    // this point is (0 deep inside, about 0.5 on the outline, 1 well outside)
    float kf1 = 0.2 * keep, kf2 = 0.2 * keep, kav = 0.0;
    for (int i = 0; i < 8; i++) {
      float an = float(i) * 0.785398 + 0.2; vec2 dr = vec2(cos(an), sin(an) * asp); // steady: a scattered mask speckles the outline
      kf1 += 0.1 * KP(q + dr * 0.009); kf2 += 0.1 * KP(q + dr * 0.035);
      kav += KP(q + dr * 0.05) + KP(q + dr * 0.1);
    }
    float ed = 1.0 - kav / 16.0;
    // hair: near the outline take the colour from just inside (the darkest nearby), so the old bright background
    // leaves no pale rim
    float band = smoothstep(0.12, 0.4, ed);
    if (band > 0.0) {
      vec3 mn = pic;
      for (int i = 0; i < 6; i++) { float an = float(i) * 1.0472; mn = min(mn, texture2D(src, C(q + vec2(cos(an), sin(an) * asp) * 0.004)).rgb); }
      // only where this pixel is lighter than its surroundings (the rim itself), so nothing else doubles
      float over = clamp((dot(pic - mn, vec3(0.333)) - 0.03) / 0.12, 0.0, 1.0);
      pic = mix(pic, mn, band * over);
    }""")
# violet held down too
swap("    float cool = clamp(1.0 - abs(mod(h.x * 360.0 - 160.0 + 180.0, 360.0) - 180.0) / 80.0, 0.0, 1.0);",
     "    float cool = clamp(1.0 - abs(mod(h.x * 360.0 - 190.0 + 180.0, 360.0) - 180.0) / 110.0, 0.0, 1.0); // greens, blues and violets")
# lost edges and the feathered line
swap("    vec3 col = alb * sh * keep * 1.05 * tint;",
     """    // lost and found: on the shadow side, towards the outline, the figure sinks to the room's black; dark parts near
    // the outline (dark hair) melt too. The line is feathered, narrow where lit, wide in shadow
    float la = dot(alb, vec3(0.299, 0.587, 0.114));
    float melt = clamp((1.0 - lit) * 1.4, 0.0, 1.0) * smoothstep(0.0, 0.35, ed);
    melt = max(melt, clamp((0.32 - la) / 0.2, 0.0, 1.0) * smoothstep(0.05, 0.35, ed));
    float km = mix(kf2, kf1, lit);
    vec3 col = alb * sh * km * (1.0 - 0.97 * melt) * 1.05 * tint;""")
swap("    col += (1.0 - keep) * near * side * 0.07 * vec3(1.15, 0.9, 0.8);",
     "    col += (1.0 - km) * near * side * 0.07 * vec3(1.15, 0.9, 0.8);")
# the shader's pic must be writable (it is a local already); the light aims at the face: JS works out which way it turns
swap("  let progCar = null, UCa = null, carFB = null, carW = 0, carH = 0, carSS = null, carThr = null; // Caravaggio",
     "  let progCar = null, UCa = null, carFB = null, carW = 0, carH = 0, carSS = null, carThr = null, carFace = 0, carPrev = null; // Caravaggio\n"
     "  // which way the subject faces: the nearest part (nose, chin) lies on the side the face is turned to, so compare its\n"
     "  // position with the middle of the subject (-1 left .. 1 right)\n"
     "  function carFacing(d, w, h, thr){\n"
     "    let sx = 0, sn = 0, best = [];\n"
     "    for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) { const v = d[y * w + x]; if (v > thr) { sx += x; sn++; best.push(v); } }\n"
     "    if (sn < 20) return 0;\n"
     "    best.sort((a, b) => a - b); const top = best[Math.floor(best.length * 0.93)];\n"
     "    let nx = 0, nn = 0; for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) { if (d[y * w + x] >= top) { nx += x; nn++; } }\n"
     "    let x0 = w, x1 = 0; for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) if (d[y * w + x] > thr) { if (x < x0) x0 = x; if (x > x1) x1 = x; }\n"
     "    return Math.max(-1, Math.min(1, (nx / Math.max(1, nn) - sx / sn) / Math.max(4, (x1 - x0) * 0.25)));\n"
     "  }")
swap("        gl.uniform1f(UCa.amt, Math.min(1, P.car)); gl.uniform1f(UCa.hrd, P.carh == null ? 0.3 : P.carh); gl.uniform1f(UCa.lfrom, P.carl == null ? 0.15 : P.carl);",
     "        // Light from is measured from the side the face turns towards (eased, so it never flips)\n"
     "        if (hd && DA.prev && DA.prev !== carPrev) { carPrev = DA.prev; const fc = carFacing(DA.prev, DA.pw, DA.ph, thr);\n"
     "          carFace = (accFresh || vf) ? fc : carFace * 0.85 + fc * 0.15; }\n"
     "        const cl = P.carl == null ? 0.15 : P.carl, mir = hd ? Math.min(1, Math.max(0, (carFace + 0.15) / 0.3)) : 0;\n"
     "        gl.uniform1f(UCa.amt, Math.min(1, P.car)); gl.uniform1f(UCa.hrd, P.carh == null ? 0.3 : P.carh); gl.uniform1f(UCa.lfrom, cl * (1 - mir) + (1 - cl) * mir);")
swap('"carl": "With Caravaggio: where the light comes from. Low is from the left, the middle from above, high from the right. Swing it until the face turns into the light."',
     '"carl": "With Caravaggio: where the light comes from, measured from the side the face is turned to. Low lights the face from the side it looks towards, the middle from above, high from behind."')
swap("      <li><b>16 Dec 2026 · Caravaggio</b>.",
     "      <li><b>16 Dec 2026 · Caravaggio: lost edges</b>. Caravaggio no longer looks cut out. The shadow side of a figure now sinks into the dark at its outline, as in his paintings, while the lit side stays crisp; the line is softly blended; dark hair melts into the black without a pale rim; and the light now finds the face, wherever it turns: Light from is measured from the side the face looks towards. Violet hair no longer turns plum.</li>\n"
     "      <li><b>16 Dec 2026 · Caravaggio</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
