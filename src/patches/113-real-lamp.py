"""113 · Caravaggio: a real lamp, no mesh.
The user: "The mesh is terrible" … picked "Real lamp no mesh" (mock no-mesh-talking.mp4, right-hand panels), after
"Depth light" (depth-light-talking.mp4) and "Yes, mock it" for a real lamp; background "Warm brown-black".
- The light is a small lamp up and to the side of her face (Light from / Light height), as far away as Spread says
  (close: only the face catches it; far: the whole figure). It fades with distance over the body, falls on the shape
  the depth model gives (one shape over head, hair, neck and shoulders), and the depth throws its shadows.
- The painted pool and the ramp across the body are gone (the lamp's distance does both).
- No light from the face model's mesh: no mesh cast shadows, no face lift, no eye strips, no face kept in the mask.
  The face model only says where her face is, so the lamp is placed by it.
- The black floor is a little warmer: (10, 8, 8) → (13, 9, 6).

usage: python3 113-real-lamp.py in.html out.html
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


# ---- the lamp ----
swap("""    float bu = (q.x - bb.x) / max(0.05, bb.y - bb.x), bv = (q.y - bb.z) / max(0.05, bb.w - bb.z);
    float tt = mix(bu, 1.0 - bu, lfrom) * 0.8 + bv * 0.6;
    float sh = (1.0 - 0.75 * smoothstep(0.25, 1.05, tt)) * (1.0 - 0.55 * smoothstep(0.6, 1.05, bv));
    // Spread: a pool of light round the face, a little towards the lamp; narrow lets everything else fall to dark
    vec2 pd = vec2(q.x - pool.x, (q.y - pool.y) / asp); sh *= mix(0.1, 1.0, exp(-dot(pd, pd) / (2.0 * pool.z * pool.z)));
""", """    // a real lamp: a small source up and to the side of her face (ld), as far away as Spread says; its light fades
    // with distance over the body and the figure's own depth throws its shadows
    vec2 fc = hasFace > 0.5 ? fcen : pool.xy;
    float fbu = (fc.x - bb.x) / max(0.05, bb.y - bb.x), fbv = (fc.y - bb.z) / max(0.05, bb.w - bb.z);
    float ftt = mix(fbu, 1.0 - fbu, lfrom) * 0.8 + fbv * 0.6;
    float rampF = (1.0 - 0.75 * smoothstep(0.25, 1.05, ftt)) * (1.0 - 0.55 * smoothstep(0.6, 1.05, fbv));   // the old light at the face: exposure stays
    float HZ = 0.45;
    vec2 eh = vec2(0.012, 0.012 * asp);
    float hq = 0.4 * D(q) + 0.15 * (D(q + vec2(eh.x, 0.0)) + D(q - vec2(eh.x, 0.0)) + D(q + vec2(0.0, eh.y)) + D(q - vec2(0.0, eh.y)));
    vec3 S = vec3(q.x, q.y / asp, HZ * hq), SF = vec3(fc.x, fc.y / asp, HZ * D(fc));
    float R = 0.12 + 0.7 * pool.z;
    vec3 Lp = SF + vec3(ld.x, -ld.y, ld.z) * R;
    vec3 V = Lp - S; float dd = length(V);
    float fall = (R * R + 0.03) / (dd * dd + 0.03);
    // shadow: walk from here towards the lamp over the depth; anything of hers standing above the ray blocks it
    float occ = 0.0;
    if (hasDep > 0.5) for (int i = 1; i <= 20; i++) { float t = float(i) / 20.0 * 0.55; t = t * t / 0.55;
      vec3 r = S + V * t; vec2 rq = vec2(r.x, r.y * asp); if (rq.x < 0.0 || rq.y < 0.0 || rq.x > 1.0 || rq.y > 1.0) break;
      float hs = HZ * D(rq); occ = max(occ, smoothstep(0.006, 0.04, hs - r.z) * (1.0 - t)); }
    vec3 Ldir = normalize(vec3(V.x, -V.y, V.z));
    float sh = rampF * fall * (1.0 - 0.8 * occ * keep);
""")

# ---- the lamp falls on the depth's shape (Rayograph's model), over the whole figure ----
swap("    // the face from its real shape (the face model's mesh, drawn into faceT: R = light, G = coverage)\n",
     """    // the broad light from the depth (as Rayograph reads it): one smooth shape over head, hair, neck and shoulders
    float DEPW = hasDep > 0.5 ? 1.0 : 0.0;
    if (DEPW > 0.0) {
      vec2 e2 = vec2(0.016, 0.016 * asp);
      float gx = DS(q + vec2(e2.x, 0.0)) - DS(q - vec2(e2.x, 0.0)), gy = DS(q + vec2(0.0, e2.y)) - DS(q - vec2(0.0, e2.y));
      vec3 dn = normalize(vec3(-gx, gy, 0.0) * (0.8 / (2.0 * e2.x)) + vec3(0.0, 0.0, 1.0));
      float dl = mix(0.28, 0.18, hrd) + mix(0.72, 0.82, hrd) * smoothstep(mix(-0.45, -0.1, hrd), mix(0.8, 0.45, hrd), dot(dn, Ldir));
      sh *= mix(1.0, dl / 0.95, DEPW * keep);
    }
    // the face from its real shape (the face model's mesh, drawn into faceT: R = light, G = coverage)
""")
# the rounded head only stands in until the depth is ready
swap("      sh *= mix(1.0, hl / 0.95, 1.0 - smoothstep(1.0, 2.0, hr));\n",
     "      sh *= mix(1.0, hl / 0.95, (1.0 - smoothstep(1.0, 2.0, hr)) * (1.0 - DEPW));\n")

# ---- no mesh in the look ----
swap("        sh *= 1.0 - cstr * cs * smoothstep(0.2, 0.8, f0.g); } }", "        } }")
swap("      sh *= 0.85 + 0.25 * exp(-dot(dd, dd) / (2.0 * 1.44 * fw * fw));\n", "")
swap("    if (hasFace > 0.5) alb = mix(alb, pic, 1.0 - texture2D(faceT, clamp(q, vec2(0.0), vec2(1.0))).a);\n", "")
swap("    if (hasFace > 0.5) m = max(m, texture2D(faceT, clamp(q, vec2(0.0), vec2(1.0))).g);\n", "")

# ---- warm brown-black ----
swap("    vec3 fl = vec3(10.0, 8.0, 8.0) / 255.0;", "    vec3 fl = vec3(13.0, 9.0, 6.0) / 255.0;")

# ---- help ----
swap('"cars": "With Caravaggio: how wide the pool of light is. Low is a narrow shaft, as in The Calling of St Matthew: only the face catches it and everything else falls to dark. High is a broad light over the whole figure."',
     '"cars": "With Caravaggio: how far away the lamp is. Low is close: only the face catches it and the light dies quickly down the body, as in The Calling of St Matthew. High is further back: the light reaches the whole figure."')

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Caravaggio: no plastic face</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: a real lamp</b>. The light now comes from a small lamp up and to the side of "
     "her face. It falls on her whole shape (head, hair, neck and shoulders as one, from the depth model), fades with "
     "distance down the body, and her own shape throws its shadows. Spread is now how far away the lamp is. The face "
     "model's mesh no longer touches the picture. The dark is a little warmer.</li>\n"
     "      <li><b>18 Dec 2026 · Caravaggio: no plastic face</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
