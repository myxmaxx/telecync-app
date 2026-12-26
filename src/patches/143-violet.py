"""143 · Solid Metal Liquid in violet, and its grain in exports ("Go violet").
The violet, teal and cream of the first glow mock (7679), as a choice inside the one preset. Tone first, colour last: curtains,
metal, face, halo and grain are added up as one tone and only then coloured, so the grain breaks the borders between the colours
into dots. Blue is untouched on screen. In exports both now keep their grain: 141's check covers this look too.

usage: python3 143-violet.py in.html out.html   (after 142)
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


# ---- the print
swap("beat, metal, fr, glo, hum; uniform vec4 lv; uniform vec2 ms, ce;\n", "beat, metal, fr, glo, hum, vio, gk, ex; uniform vec4 lv; uniform vec2 ms, ce;\n")
swap("  void main(){\n    vec2 q = vec2(uv.x, 1.0 - uv.y); vec3 pic = texture2D(src, C(q)).rgb;\n    vec2 g = gl_FragCoord.xy +", """  // Violet: charcoal, violet, teal and cream, measured from a printed poster
  vec3 four(float v){ vec3 c = vec3(30.0, 30.0, 33.0) / 255.0; c = st(c, 34.0, 33.0, 37.0, 0.0, 0.10, v); c = st(c, 78.0, 48.0, 108.0, 0.10, 0.26, v); c = st(c, 72.0, 84.0, 128.0, 0.26, 0.38, v); c = st(c, 62.0, 124.0, 142.0, 0.38, 0.50, v); c = st(c, 82.0, 138.0, 146.0, 0.50, 0.56, v); c = st(c, 196.0, 176.0, 142.0, 0.56, 0.66, v); c = st(c, 216.0, 196.0, 158.0, 0.66, 0.80, v); return st(c, 238.0, 222.0, 190.0, 0.80, 1.0, v); }
  float ln1(float x, float a, float z){ return clamp((x - a) / (z - a), 0.0, 1.0); }
  // the metal's own light, spread over the four colours
  float mtl(float m){ return 0.06 * ln1(m, 0.0, 0.05) + 0.20 * ln1(m, 0.05, 0.16) + 0.20 * ln1(m, 0.16, 0.34) + 0.10 * ln1(m, 0.34, 0.60) + 0.26 * ln1(m, 0.60, 0.86) + 0.13 * ln1(m, 0.86, 1.0); }
  // grain with a size of its own, the same on every size of picture: soft specks, about 720 to the short side
  float speck(vec2 p){ vec2 i = floor(p); float a = 0.0, n = 0.0; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = i + vec2(float(x), float(y)), d = c + 0.5 - p; float w = exp(-1.02 * dot(d, d)); a += w * (hash(c) - 0.5); n += w * w; } return 3.464 * a / sqrt(n); }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y); vec3 pic = texture2D(src, C(q)).rgb;
    vec2 g = gl_FragCoord.xy +""")
swap("hash(g + 41.7) - 2.0, gn = gr * 1.73;\n", "hash(g + 41.7) - 2.0, f2 = floor(fr * 0.5), sp = vio + ex > 0.0 ? speck(q / u1 + vec2(mod(f2 * 37.0, 211.0), mod(f2 * 53.0, 197.0))) * gk : 0.0, gn = ex > 0.5 ? 0.6 * sp : gr * 1.73, ft = 0.0;   // single-pixel grain never gets through an encoder: in an export blue has soft specks instead, fainter because they show more\n")
swap("- 0.11 * ss(0.6, 1.0, v), min(glo, 1.0));", "- 0.11 * ss(0.6, 1.0, v), min(glo, 1.0) * (1.0 - vio));")
swap("f = clamp(f + 0.6 * (f - TONE(lv.x + b / w * 1.1 * r)), 0.0, 1.0);\n", "f = clamp(f + 0.6 * (f - TONE(lv.x + b / w * 1.1 * r)), 0.0, 1.0); ft = (f + 0.07 * ss(0.35, 0.62, f)) * (1.0 - 0.45 * sub);\n")
swap("    // the halo, in the look's own blue, on everything behind them\n    vec2 hs = texture2D(ga, q).rg; float ha = clamp((0.55 * hs.r + 0.85 * hs.g) * hum * (1.0 - 0.7 * sub) * glo, 0.0, 1.0); ha =",
     """    // the halo, in the look's own blue, on everything behind them
    vec2 hs = texture2D(ga, q).rg; float ha = clamp((0.55 * hs.r + 0.85 * hs.g) * hum * (1.0 - 0.7 * sub) * glo, 0.0, 1.0), k4 = 0.0;
    // Violet: everything so far, the face, the halo and the grain added up as one tone, and coloured last of all
    if (vio > 0.0) { float m4 = max(o.r, max(o.g, o.b)); k4 = mix(mix(m4 * mix(0.64, 0.40, min(glo, 1.0)) + 0.02, mtl(m4), P), ft, pk); k4 = 1.0 - (1.0 - k4) * (1.0 - ha * (1.0 - 0.85 * P));
      k4 += sp * (0.025 + 0.055 * ss(0.1, 0.5, k4) * (1.0 - 0.45 * P * (1.0 - pk))); }
    ha =""")
swap("    gl_FragColor = vec4(mix(pic, clamp(o, 0.0, 1.0), amt), 1.0); }`;\n  // Bleed.", "    if (vio > 0.0) o = mix(o, four(clamp(k4, 0.0, 1.0)), vio);\n    gl_FragColor = vec4(mix(pic, clamp(o, 0.0, 1.0), amt), 1.0); }`;\n  // Bleed.")

# ---- drawing it. The same picture drawn again (to check the grain) keeps its grain
swap("FL.t = t; FL.fr++; FL.vfOn = !!vf;", "FL.t = t; if (!vf || FL.last !== vf) FL.fr++; FL.last = vf; FL.vfOn = !!vf; const vio = Math.min(1, P.flv || 0);")
swap("gl.uniform1f(u.metal, met ? Math.min(1, P.flm) : 0); }); go('B', B.g1,", "gl.uniform1f(u.metal, met ? Math.min(1, P.flm) * (1 + 0.4 * vio) : 0); }); go('B', B.g1,")
swap("gl.uniform1f(u.fr, FL.fr % 997);", "gl.uniform1f(u.fr, FL.fr % 997); gl.uniform1f(u.vio, vio); gl.uniform1f(u.gk, GK[0]); gl.uniform1f(u.ex, vf ? 1 : 0);")

# ---- the control: a slider like the others, and a button beside B&W while the look is on
swap("      ['flg',      'Glow',               0, 1,   0.01],\n", "      ['flg',      'Glow',               0, 1,   0.01],\n      ['flv',      'Violet',             0, 1,   0.01],\n")
swap("flg:.6,fls:.5,bld:0,", "flg:.6,flv:0,fls:.5,bld:0,")
swap("(P.flg == null ? 0.6 : P.flg) + '|'", "(P.flg == null ? 0.6 : P.flg) + '|' + (P.flv || 0) + '|'")
swap("      box.appendChild(bw);\n    });\n  }\n", """      box.appendChild(bw);
      // Solid Metal Liquid's other colours, there while the look is on
      const vb = document.createElement('button'); vb.className = 'seg vik'; vb.textContent = 'Violet'; vb.onclick = () => setP('flv', P.flv > 0.5 ? 0 : 1);
      box.insertBefore(vb, bw);
    });
    violetBtn();
  }
""")
swap("  function buildGroups(){\n", "  function violetBtn(){ document.querySelectorAll('.vik').forEach(b => { b.hidden = grp !== 'Film' || !(P.flo > 0); b.classList.toggle('on', P.flv > 0.5); b.parentElement.classList.toggle('six', !b.hidden); }); }\n  function buildGroups(){\n")
swap("document.querySelectorAll('.bwk').forEach(b => b.classList.toggle('on', P.mono > 0.5)); }\n", "document.querySelectorAll('.bwk').forEach(b => b.classList.toggle('on', P.mono > 0.5)); violetBtn(); }\n")
swap("    document.querySelectorAll('.bwk').forEach(b => b.classList.toggle('on', P.mono > 0.5));\n    commitSoon();", "    document.querySelectorAll('.bwk').forEach(b => b.classList.toggle('on', P.mono > 0.5)); violetBtn();\n    commitSoon();")
swap("if (bwOnly && !(q.mono > 0.5)) q.mono = P.mono; return", "if (bwOnly && !(q.mono > 0.5)) q.mono = P.mono; if (q.flo > 0) q.flv = P.flv; return")
swap("\n.bwk{margin-left:auto}\n", "\n.bwk,.vik{margin-left:auto}\n.vik + .bwk{margin-left:0}\n.vik[hidden] + .bwk{margin-left:auto}\n@media (max-width:395px){.pgroups.six{gap:5px}.pgroups.six .seg{padding-left:8px;padding-right:8px}}\n")
swap('"flg": "With Solid Metal Liquid: a blue halo round', '"flv": "Solid Metal Liquid’s other colours: charcoal, violet, teal and cream instead of blue, bone and rust, with a wider light round the person and a grain that breaks the borders between the colours into dots. <b>0 is blue, 100 is violet, and anything between mixes the two. The Violet button beside B&amp;W does the same.</b>", "flg": "With Solid Metal Liquid: a halo round')

# ---- its grain in an export, by 141's check
swap("if (c === 1 && (P.mono || 0) > 0.95) { k[1] = 1; continue; }", "if (c === 1 && ((P.mono || 0) > 0.95 || !(P.grain > 0))) { k[1] = 1; continue; }")
swap("const one = k => { GK = k; draw(); return", "const one = k => { GK = k; if (P.flo > 0) lastSrcTime = -1; draw(); return")
swap("one: one([1, 1])}); else shots.push({}); GK = GK0; }", "one: one([1, 1])}); else shots.push({}); GK = GK0; if (P.flo > 0) lastSrcTime = -1; }")
swap("      if ((P.grain || 0) > 0 && !sgOn()) GK = GK0;\n      if ((P.grain || 0) >= 0.1 && !sgOn() && Math.min(W, H) >= GKN && end - trimA > 0.6) {",
     "      const ownGrain = (P.flo || 0) > 0.2, cm = [CLO.mv, CLO.mv2];   // Solid Metal Liquid's print has a grain of its own\n      if (ownGrain || (P.grain || 0) > 0 && !sgOn()) GK = GK0;\n      if ((ownGrain || (P.grain || 0) >= 0.1 && !sgOn()) && Math.min(W, H) >= GKN && end - trimA > 0.6) {")
swap("        shots = null; firstTs = null; runAt = trimA;", "        FL.vfOn = false; CLO.mv = cm[0]; CLO.mv2 = cm[1];   // the look starts again at the first frame\n        shots = null; firstTs = null; runAt = trimA;")

i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>26 Dec 2026 · Solid Metal Liquid in violet</b>. A second set of colours for the same look: charcoal, violet, teal and cream, with a wider light round the person and a grain that breaks the colours into dots. With the preset on, tap <b>Violet</b> beside B&amp;W; blue is as it was. Saved videos now keep the look’s grain in both colours, so an export starts with a short check, as Film’s does.</li>\n" + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
