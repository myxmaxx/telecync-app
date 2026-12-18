"""112 · No mesh light (Caravaggio).
The user (7435): "It's the mesh. It makes the face look like a plastic model". Chose option 3 of the mock
(mesh-options-talking.mp4): the face's light from the rounded head only.
- Gone: the mesh's own light across the face (106), the nose/socket/lip detail from it and the face-shape term.
- Kept from the face model: the cast shadows of nose, brow and lips, eyes and lips keeping their colour, the face
  always kept in the mask, the head lifted a little against the body.

usage: python3 112-no-mesh-light.py in.html out.html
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


swap("""      // the face's own detail (nose, sockets, lips) from the mesh: its light near here against its light further out
      vec2 fq = clamp(q, vec2(0.0), vec2(1.0)); vec4 f0 = texture2D(faceT, fq);
      float sn = 2.0 * f0.r, gn = 2.0 * f0.g, sw = 0.0, gw = 0.0;
      for (int i = 0; i < 16; i++) { float an = float(i) * 0.785398 + (i < 8 ? 0.3 : 0.7); vec4 f = texture2D(faceT, clamp(q + vec2(cos(an), sin(an) * asp) * (i < 8 ? 0.05 : 0.12) * fw, vec2(0.0), vec2(1.0)));
        if (i < 8) { sn += f.r; gn += f.g; } else { sw += f.r; gw += f.g; } }
      float fmk = smoothstep(0.3, 0.9, gn / 10.0);
      // the broad turn: inside the face from the mesh's own light averaged wide (it follows the real cheek and jaw as
      // she talks), the rounded head only round it
      float mlb = clamp(1.1 * (sn + sw) / max(gn + gw, 1e-3), 0.2, 1.0), fmw = smoothstep(0.35, 0.85, (gn + gw) / 18.0);
      float hlF = mix(hl, mlb, fmw);
      sh *= mix(1.0, hlF / 0.95, 1.0 - smoothstep(1.0, 2.0, hr));
      float det = clamp((sn / max(gn, 1e-3)) / max(0.05, (sn + sw) / max(gn + gw, 1e-3)), 0.55, 1.25);
      sh *= mix(1.0, det, fmk);
      // the face shape: the mesh's own light against the rounded head (nose, cheekbones, the far side of the face)
      sh *= mix(1.0, clamp(1.1 * sn / max(gn, 1e-3) / max(0.3, hlF), 0.45, 1.3), fmk * (0.2 + 0.3 * hrd));
""", """      // no light from the mesh itself (it turned the face into a plastic model): the rounded head only, the
      // footage's own shading does the rest; the mesh still gives the coverage for the cast shadows below
      vec4 f0 = texture2D(faceT, clamp(q, vec2(0.0), vec2(1.0)));
      sh *= mix(1.0, hl / 0.95, 1.0 - smoothstep(1.0, 2.0, hr));
""")

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Square lights</b>",
     "      <li><b>18 Dec 2026 · Caravaggio: no plastic face</b>. The face is no longer lit from the face model's mesh, "
     "which made it look like a plastic model. The light now turns across a rounded head and her own shading does the "
     "rest; the shadows of the nose, brow and lips, and the colour of the eyes and lips, stay.</li>\n"
     "      <li><b>18 Dec 2026 · Square lights</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
