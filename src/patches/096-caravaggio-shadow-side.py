"""096 · Caravaggio: a shadow side.
On the user's 7352 (from 7350, a face turned to the camera) Caravaggio lit the face from the front: Light from is
measured from the way the face turns, and a frontal face fell halfway, so the lamp sat above; the face also clipped in
motion (about 18% of it white). A raking light along the mesh's own edge cut a hard wedge (mocked on 7354 and 7342);
mocked again on 7350 with the head as a soft ellipsoid (the user chose the softer of two, with Hard light towards the
harder: "sounds good").
- The side of the light: from the face model's own reading of the head's turn (nose against the middle of the cheeks);
  a face turned less than about 0.1 of its width keeps Light from as set, turned further it swaps to the side it looks
  towards (without a face, the depth's facing as before, now with the same dead zone).
- A lower, raking light (x 0.85, y 0.5, z 0.35) on the face mesh and on the head.
- The broad turn from light to shadow comes from the head as a soft ellipsoid round the face (0.62 x 0.8 face widths),
  fading out between 1 and 2 of its radii, so no mesh edge shows; Hard light sets the terminator (soft, Judith, to hard,
  David) and how dark the shadow side goes. The mesh adds only its detail (its light near a point against its light
  further out: nose, sockets, lips).
- Exposure aims at 0.78 for the lit face (was 0.85), eased over time (0.9/0.1 per frame, snapped on a fresh start),
  and highlights above 0.8 roll off instead of clipping.

usage: python3 096-caravaggio-shadow-side.py in.html out.html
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


# ---- the side of the light: from the face's own turn ----
swap("const cl0 = P.carl == null ? 0.15 : P.carl, mir0 = hd ? Math.min(1, Math.max(0, (carFace + 0.15) / 0.3)) : 0,",
     "const cl0 = P.carl == null ? 0.15 : P.carl, yw = faYaw(), mir0 = yw != null ? (t => t * t * (3 - 2 * t))(Math.min(1, Math.max(0, (yw - 0.08) / 0.12))) : hd ? (t => t * t * (3 - 2 * t))(Math.min(1, Math.max(0, (carFace - 0.15) / 0.2))) : 0,")
swap("  function carMeasure(thr){",
     """  // how far the largest face is turned: + towards the picture's right (the nose past the middle of the cheeks), - left
  function faYaw(){
    if (!FA || !FA.faces.length) return null;
    let best = null, bw = 0; FA.faces.forEach(f => { if (!f[454] || !f[234] || !f[1]) return; const w = Math.abs(f[454][0] - f[234][0]); if (w > bw) { bw = w; best = f; } });
    if (!best || bw < 1e-3) return null;
    return (best[1][0] - (best[234][0] + best[454][0]) / 2) / bw;
  }
  let carLD = [0, 0.5, 0.8], carExpoS = null;
  function carMeasure(thr){""")
# ---- a lower, raking light, shared with the shader ----
swap("const ldx = (2 * lfromEff - 1) * 0.6, ln = Math.hypot(ldx, 0.55, 0.58), ld = [ldx / ln, 0.55 / ln, 0.58 / ln];",
     "const ldx = (2 * lfromEff - 1) * 0.85, ln = Math.hypot(ldx, 0.5, 0.35), ld = [ldx / ln, 0.5 / ln, 0.35 / ln]; carLD = ld;")
# ---- the shader: the head as a soft ellipsoid for the shadow side, the mesh only for detail ----
swap("  uniform vec4 bb;\n  uniform sampler2D faceT, lowT;",
     "  uniform vec4 bb;\n  uniform vec3 ld;\n  uniform sampler2D faceT, lowT;")
swap("""      // the face's light carried a little past the mesh (temples, hairline), so its edge never shows
      vec2 fq = clamp(q, vec2(0.0), vec2(1.0)); vec4 f0 = texture2D(faceT, fq); float sr = 2.0 * f0.r, sg = 2.0 * f0.g;
      for (int i = 0; i < 16; i++) { float an = float(i) * 0.785398 + (i < 8 ? 0.3 : 0.7); vec4 f = texture2D(faceT, clamp(q + vec2(cos(an), sin(an) * asp) * (i < 8 ? 0.05 : 0.12) * fw, vec2(0.0), vec2(1.0))); sr += f.r; sg += f.g; }
      float fmk = smoothstep(0.0, 0.7, sg / 18.0), rel = 1.1 * sr / max(sg, 1e-3);
      sh *= 1.0 + (clamp(rel, 0.25, 1.1) - 1.0) * fmk;""",
     """      // the broad turn from light to shadow: the head as a soft ellipsoid round the face, fading out past it (no mesh
      // edge can show); Hard light sets the terminator, soft (Judith) to hard (David), and the depth of the shadow side
      vec2 hp = vec2((q.x - fcen.x) / (0.62 * fw), (q.y - fcen.y + 0.08 * fw * asp) / asp / (0.8 * fw));
      float hr = length(hp);
      vec3 hn = normalize(vec3(hp.x, -hp.y, sqrt(max(0.0, 1.0 - min(hr * hr, 1.0))) + 0.05));
      float hl = mix(0.28, 0.18, hrd) + mix(0.72, 0.82, hrd) * smoothstep(mix(-0.45, -0.1, hrd), mix(0.8, 0.45, hrd), dot(hn, ld));
      sh *= mix(1.0, hl / 0.95, 1.0 - smoothstep(1.0, 2.0, hr));
      // the face's own detail (nose, sockets, lips) from the mesh: its light near here against its light further out
      vec2 fq = clamp(q, vec2(0.0), vec2(1.0)); vec4 f0 = texture2D(faceT, fq);
      float sn = 2.0 * f0.r, gn = 2.0 * f0.g, sw = 0.0, gw = 0.0;
      for (int i = 0; i < 16; i++) { float an = float(i) * 0.785398 + (i < 8 ? 0.3 : 0.7); vec4 f = texture2D(faceT, clamp(q + vec2(cos(an), sin(an) * asp) * (i < 8 ? 0.05 : 0.12) * fw, vec2(0.0), vec2(1.0)));
        if (i < 8) { sn += f.r; gn += f.g; } else { sw += f.r; gw += f.g; } }
      float fmk = smoothstep(0.3, 0.9, gn / 10.0);
      float det = clamp((sn / max(gn, 1e-3)) / max(0.05, (sn + sw) / max(gn + gw, 1e-3)), 0.55, 1.25);
      sh *= mix(1.0, det, fmk);""")
swap("'hasFace','fw','expo','fcen','bb','faceT','lowT'].forEach(",
     "'hasFace','fw','expo','fcen','bb','faceT','lowT','ld'].forEach(")
swap("gl.uniform4f(UCa.bb, carBox[0], carBox[1], carBox[2], carBox[3]);",
     "gl.uniform4f(UCa.bb, carBox[0], carBox[1], carBox[2], carBox[3]); gl.uniform3f(UCa.ld, carLD[0], carLD[1], carLD[2]);")
# ---- exposure: lower, eased over time, highlights roll off ----
swap("carExpo = 0.85 / Math.max(0.1,", "carExpo = 0.78 / Math.max(0.1,")
swap("gl.uniform1f(UCa.expo, Math.min(2.2, Math.max(0.9, carExpo / Math.max(0.3, shF))));",
     "const ex = Math.min(2.2, Math.max(0.9, carExpo / Math.max(0.3, shF)));\n"
     "        carExpoS = (carExpoS == null || accFresh) ? ex : carExpoS * 0.9 + ex * 0.1;   // eased, so it never jumps between frames\n"
     "        gl.uniform1f(UCa.expo, carExpoS);")
swap("""    vec3 o = fl + l * (1.0 - fl) * 1.12;""",
     """    l *= 1.12;
    l = mix(l, 0.8 + 0.2 * (1.0 - exp(-(l - 0.8) / 0.2)), step(0.8, l));   // highlights roll off: skin keeps its tone
    vec3 o = fl + l * (1.0 - fl);""")

# ---- help, changelog ----
swap('"carl": "With Caravaggio: where the light comes from, measured from the side the face is turned to.',
     '"carl": "With Caravaggio: where the light comes from, measured from the side the face is turned to (a face looking at the camera keeps it as set).')
swap("      <li><b>17 Dec 2026 · Caravaggio, from the face</b>.",
     "      <li><b>17 Dec 2026 · Caravaggio: a shadow side</b>. The light now comes low from the side, so the face has a lit side and a shadow side, softening into the dark round the head. A face looking at the camera is lit from the side Light from sets; a turned face from the side it looks towards. Hard light runs from Judith's soft fall-off to David's sharp one. Highlights roll off instead of turning white.</li>\n"
     "      <li><b>17 Dec 2026 · Caravaggio, from the face</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
