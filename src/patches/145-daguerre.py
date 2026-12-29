"""145 · Memory is now called Daguerre, and the clip's own colours come through as pale metal (the user, 28 Dec 2026: "Daguerre. The
original colour of the video should come through as a pale metallic instead of the effect being just silver").
The colour sits in the metal: it tints what the silver reflects, brightest in the lights, and goes where the tarnish takes over.
Tarnish gets the thin blue, rose and gold rims real plates have. Without the plate pictures the look now works on a clean plate
instead of not at all. Goes on after 144.

usage: python3 145-daguerre.py in.html out.html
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


# ---- the name
swap("'Bayard', 'Memory', 'Rayograph',", "'Bayard', 'Daguerre', 'Rayograph',")
swap("    'Memory':      {mem:.75,memv:.7,memdj:.5,lexp:.35},", "    'Daguerre':    {mem:.75,memc:.7,memv:.7,memdj:.5,lexp:.35},")
swap("      ['mem',      'Memory',             0, 1,   0.01],\n", "      ['mem',      'Daguerre',           0, 1,   0.01],\n      ['memc',     'Metal colour',       0, 1,   0.01],\n")
swap("With Memory:", "With Daguerre:", s.count("With Memory:"))
swap("the silver bends the picture like dented metal and catches the light.", "the metal bends the picture like a dented sheet and catches the light.")
swap('"memv": "', '"memc": "With Daguerre: how much of the clip’s own colour is in the metal. The colours come through pale, as if they were part of the silver, and fade where the tarnish creeps in. <b>At 0 it is plain silver.</b>", "memv": "')
swap("mem:0,memv:0,memdj:0,", "mem:0,memc:0,memv:0,memdj:0,")

# ---- the metal
swap("  uniform float memOn, memA,", "  uniform float memC, memOn, memA,")
swap("vec3 wB = vec3(0.08, 0.27, 0.65); // the plate sees mostly blue", "vec3 wB = mix(vec3(0.08, 0.27, 0.65), vec3(0.24, 0.48, 0.28), memC); // the plate sees mostly blue; in colour it sees evenly, so skin stays pale")
swap("      float img = 0.03 + 0.74 * pow(clamp((L - 0.03) / 0.9, 0.0, 1.0), 1.1);\n", "      float img = 0.03 + (0.74 + 0.13 * memC) * pow(clamp((L - 0.03) / 0.9, 0.0, 1.0), 1.1 - 0.22 * memC);\n")
swap("      o = mix(o, o * 0.88 + 0.04, memDJ);\n      col = vec3(clamp(o, 0.0, 1.0));\n", """      o = mix(o, o * 0.88 + 0.04, memDJ);
      if (memC > 0.0) {
        // the clip's own colours, in the metal: a loose tint of what the silver reflects, not paint on top of it
        vec3 cl = mix(mix(col, oldc, memDJ), blur(t, 4.0 * ks), 0.55);
        const vec3 wY = vec3(0.30, 0.59, 0.11);
        vec3 F = (cl + 0.035) / (dot(cl, wY) + 0.035); F = clamp(mix(vec3(1.0), F, 0.66 * memC), 0.3, 1.9); F /= dot(F, wY);
        F = mix(F, vec3(1.0), 0.85 * m);
        // skin, in shade too: warm, whatever its shade. It keeps less of the plate's texture, relief and satin
        float sk = max(face * 0.8, smoothstep(0.18, 0.42, (cl.r - cl.b) / (cl.r + 0.06)) * smoothstep(-0.02, 0.04, cl.r - cl.g) * smoothstep(0.05, 0.16, cl.r));
        o -= memC * 0.75 * sk * (1.0 - m) * (o - img);
        // pale: polished plate has no real black, its darks are pewter
        float p = mix(o, 0.075 + 0.90 * pow(clamp(o, 0.0, 1.0), 0.70), memC);
        // shape: the picture lies on the plate like a low relief, lit along the same light as the dents
        vec2 le = ld * vec2(res.y / res.x, 1.0) * 3.0 / 640.0;
        float em = dot(blur(clamp(t - le, 0.004, 0.996), 2.3 * ks) - blur(clamp(t + le, 0.004, 0.996), 2.3 * ks), wB);
        p += memC * clamp(em * 2.1, -0.15, 0.20) * (1.0 - 0.72 * sk) * (1.0 - m) * smoothstep(0.02, 0.22, p);
        p += memC * 0.20 * sk * p * (1.0 - p);
        // satin: the tones roll over gently as the light slides across the plate, less on the face
        float ro = 6.2832 * (1.5 * p + 0.34 * t.x + 0.20 * t.y - memT * 0.05) + dot(gMemG, vec2(200.0, 130.0)) * (1.0 - sk);
        p += memC * sin(ro) * 0.060 * (1.0 - 0.85 * sk) * smoothstep(0.12, 0.45, p);
        float la = pow(0.5 + 0.5 * sin(3.4 * t.x + 1.9 * t.y - memT * 0.32), 4.0);
        p += memC * 0.17 * la * p * (1.0 - 0.35 * face);
        p = clamp(p, 0.0, 1.0);
        // what shines keeps its tint and only the very brightest goes white; the darks stay cool, like polished plate in shade
        vec3 mt3 = p * mix(F, vec3(1.0), 0.70 * smoothstep(0.82, 1.0, p));
        mt3 += memC * vec3(-0.012, 0.0, 0.020) * (1.0 - p) * (1.0 - sk);
        // tarnish: a thin film, blue then rose then gold where it begins
        float rm = clamp((st.r + 0.35 * hi - 0.38) / 0.30, 0.0, 1.0) * (1.0 - 0.9 * face), th = rm * 3.0;
        vec3 film = vec3(0.5) + 0.5 * cos(6.2832 * (vec3(0.62, 0.38, 0.10) + th * vec3(0.42, 0.50, 0.62)));
        mt3 = mix(mt3, mt3 * (0.62 + 0.76 * film), 0.45 * memC * rm * (1.0 - rm) * 4.0);
        col = clamp(mix(vec3(o), mt3, min(1.0, memC * 4.0)), 0.0, 1.0);
      } else
      col = vec3(clamp(o, 0.0, 1.0));
""")
swap("'memOn','memA',", "'memC','memOn','memA',")
swap("gl.uniform1f(U.memA, age);", "gl.uniform1f(U.memC, P.memc || 0); gl.uniform1f(U.memA, age);")

# ---- a clean plate when the plate pictures aren't there
swap("  function dgLoad(){\n    if (dgReq) return; dgReq = true;\n", "  let dgTry = 0;\n  function dgLoad(){\n    if (dgReq) return; dgReq = true;\n")
swap(".then(ims => { if (ims.some(im => !im)) { setTimeout(() => { dgReq = false; }, 5000); return; } dgPl = ims.map(dgPrep);",
     """.then(ims => {
        if (ims.some(im => !im)) {
          if (++dgTry < 4) setTimeout(() => { dgReq = false; }, 5000);
          if (dgPl) return;
          // no plates yet: a clean one, polished silver without tarnish or dents
          const d = new Uint8Array(8 * 8 * 4); for (let i = 0; i < 64; i++) { d[i * 4] = d[i * 4 + 1] = d[i * 4 + 2] = 77; d[i * 4 + 3] = 0; }
          const pl = {w: 8, h: 8, data: d, ml: 0.3, sw: 2, sh: 2, ds: new Float32Array(4), tex: null};
          dgPl = DG_NAMES.map(() => pl); dgPl.clean = true; accFresh = true; imgDirty = true; return;
        }
        dgPl = ims.map(dgPrep);""")
swap("gl.uniform1f(UD.rate, dt * (1 - 0.6 * voice)", "gl.uniform1f(UD.rate, dgPl.clean ? 0 : dt * (1 - 0.6 * voice)")

i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>28 Dec 2026 · Memory is now Daguerre, in pale metal colours</b>. Named after Louis Daguerre, whose process it copies. The clip’s own colours now come through as pale metal instead of plain silver, a soft light slides over the plate, and tarnish begins with thin rims of blue, rose and gold. <b>Metal colour</b> sets how much; at 0 it is plain silver, as before. Looks you saved with Memory stay silver.</li>\n" + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
