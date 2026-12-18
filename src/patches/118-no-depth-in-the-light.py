"""118 · Caravaggio: no depth in the light.
7446 (117 in the WIP): the forehead burnt out and her shadow side dropped to a hard cut against the black. The user:
"I think it proves that the depth model is the problem. Not the mesh. It's the depth mod that pushes it into uncanny
valley." Mock depth-or-not.mp4 (12 frames of 7350, usual settings and lamp on the right): without depth in the light
the face reads as her own face under a lamp; with it, a hard line down the nose, a dark cut on the far cheek and a
balloon-like shape. The user: "Yes".
- The depth only cuts her out of the room now (the subject mask, the glow beside her).
- The light: the lamp's place (at the brow, 117) and its distance across the picture, the rounded head, and the
  footage's own shading. No depth slope, no shadows walked over the depth, no depth in the lamp's distance.
  (The rounded head was already the stand-in until the depth was ready.)

usage: python3 118-no-depth-in-the-light.py in.html out.html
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


# the lamp's distance across the picture only, no shadows over the depth
swap("""    float HZ = 0.45;
    vec2 eh = vec2(0.012, 0.012 * asp);
    float hq = 0.4 * D(q) + 0.15 * (D(q + vec2(eh.x, 0.0)) + D(q - vec2(eh.x, 0.0)) + D(q + vec2(0.0, eh.y)) + D(q - vec2(0.0, eh.y)));
    vec3 S = vec3(q.x, q.y / asp, HZ * hq), SF = vec3(fc.x, fc.y / asp, HZ * D(fc));
""", """    // (no depth in the light: a guessed shape painted over real skin is what made it uncanny)
    vec3 S = vec3(q.x, q.y / asp, 0.0), SF = vec3(fc.x, fc.y / asp, 0.0);
""")
swap("""    // shadow: walk from here towards the lamp over the depth; anything of hers standing above the ray blocks it
    float occ = 0.0;
    if (hasDep > 0.5) for (int i = 1; i <= 20; i++) { float t = float(i) / 20.0 * 0.55; t = t * t / 0.55;
      vec3 r = S + V * t; vec2 rq = vec2(r.x, r.y * asp); if (rq.x < 0.0 || rq.y < 0.0 || rq.x > 1.0 || rq.y > 1.0) break;
      float hs = HZ * D(rq); occ = max(occ, smoothstep(0.006, 0.04, hs - r.z) * (1.0 - t)); }
""", "")
swap("    float sh = rampF * fall * (1.0 - 0.8 * occ * keep);", "    float sh = rampF * fall;")
# no light from the depth's shape: the rounded head does it
i = s.index("    // the broad light from the depth (as Rayograph reads it)")
j = s.index("    // the face from its real shape (the face model's mesh", i)
s = s[:i] + "    float DEPW = 0.0;   // (no depth in the light: the rounded head below gives the shape)\n" + s[j:]

# ---- help ----
swap("Uses the depth model from Depth of field (about 30 to 50 MB the first time) and a small face model (about 4 MB), then works offline, on your device.",
     "Uses the depth model from Depth of field (about 30 to 50 MB the first time) to find the room behind the person, and a small face model (about 4 MB) to place the lamp, then works offline, on your device.")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: the lamp at the brow</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: her own face</b>. The depth model no longer shapes the light on her: it only "
     "finds the room behind her. The lamp, a soft rounded head and her own shading make the light, so the face reads "
     "as hers under a lamp, without the sculpted, mannequin look, the hard line down the nose or the cut on the far "
     "cheek.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: the lamp at the brow</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
