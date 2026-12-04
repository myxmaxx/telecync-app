"""023 · Lossy group, with its first preset: 3GP.

The early camera-phone look, built from the user's own clip (filmed on a phone in the mid-2000s, re-uploaded):
measured at about 176 pixels across, 12–15 frames a second at an uneven rhythm, the sky burnt out to a pale
cream-green (233, 243, 215) that never reaches white, few mid-tones (28% dark, 22% burnt), murky warm blacks
around 10, and colour at about half strength. Its compression blocks have melted into smear in the upscale.

New tab, Lossy (shown with the Lossy group):
- Phone sensor: records the picture at about 176 pixels across and scales it back up smoothly, so edges smear
  rather than show blocks. Exposed for the shadows: darks crush, mids steepen, and bright parts fade toward the
  burnt cream-green as they get brighter (a deep blue sky stays a washed pale blue, the brightest parts burn).
  Lifted warm blacks, colour at about half with greens holding on, coloured noise in the darks.
  Runs in pass 1; while it is on, it reads the source itself, so Line smear, Chroma bleed, Colour offset and PAL
  (pass-1 effects before it) are not combined with it.
- Dropped frames: about 15 frames a second at full, with some frames held for two or three, so motion stutters
  unevenly the way a phone dropping frames does. Picture timing only, so it costs nothing on the graphics card.

usage: python3 023-lossy-3gp.py in.html out.html
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} of {old[:70]!r}, found {n}')
    s = s.replace(old, new)


# ---------- controls: a Lossy tab ----------
swap("    ['Sound', [\n",
     "    ['Lossy', [\n"
     "      ['phone',    'Phone sensor',       0, 1,   0.01],\n"
     "      ['pdrop',    'Dropped frames',     0, 1,   0.01],\n"
     "    ]],\n"
     "    ['Sound', [\n")
swap("pedge:0,devf:0}", "pedge:0,devf:0,phone:0,pdrop:0}")
swap("'Film':'Film','Motion & B&W':'Film','Sound':'*'};",
     "'Film':'Film','Motion & B&W':'Film','Lossy':'Lossy','Sound':'*'};")
swap('const HELP = {"paper"',
     'const HELP = {'
     '"phone": "An early camera phone: about 176 pixels across, scaled up soft. Exposed for the shadows, so darks go murky '
     'and bright skies burn out to a pale cream-green. Colour at about half. <b>From a real mid-2000s phone clip.</b>", '
     '"pdrop": "About 15 frames a second, with some frames held longer than others, so movement stutters unevenly, as '
     'when a phone drops frames. Clips only.", '
     '"paper"')

# ---------- preset and group ----------
swap("    'Tintype':     {",
     "    // early camera phone (mid-2000s 3GP video): tiny sensor, burnt cream-green sky, murky blacks, uneven frames\n"
     "    '3GP':         {phone:1,pdrop:1},\n"
     "    'Tintype':     {")
swap("    Film: ['Film', 'Art Film', 'Tintype', 'Bayard'],\n  };",
     "    Film: ['Film', 'Art Film', 'Tintype', 'Bayard'],\n    Lossy: ['3GP'],\n  };")

# ---------- pass 1 shader ----------
swap("  uniform float paper, ptex, pedge, devf, vtime, vdur; // Bayard paper; clip time and length for Develop and fade\n",
     "  uniform float paper, ptex, pedge, devf, vtime, vdur; // Bayard paper; clip time and length for Develop and fade\n"
     "  uniform float phone; // Phone sensor (3GP)\n")
swap("""  void main(){
    vec3 c = srcT(uv).rgb;
    if (tvs > 0.0) {""", """  vec3 phCell(vec2 cc, vec2 cs){
    // one sensor pixel: the picture averaged over a little more than its cell (soft optics), so the
    // straight-line scaling between pixels comes out smooth, with no stair-steps
    return 0.25 * (srcT(cc + cs * vec2(-0.45, -0.45)).rgb + srcT(cc + cs * vec2(0.45, -0.45)).rgb
                 + srcT(cc + cs * vec2(-0.45, 0.45)).rgb + srcT(cc + cs * vec2(0.45, 0.45)).rgb);
  }
  void main(){
    vec3 c = srcT(uv).rgb;
    if (phone > 0.0) {
      // phone sensor (3GP): about 176 pixels across at full, scaled back up smoothly, so detail smears
      float nx = mix(accRes.x, 150.0, phone); // 176 recorded, softened again by the upscale
      vec2 cells = vec2(nx, nx * accRes.y / accRes.x), cs = 1.0 / cells;
      vec2 q = uv * cells - 0.5, i = floor(q), f = fract(q);
      vec3 p00 = phCell((i + 0.5) * cs, cs), p10 = phCell((i + vec2(1.5, 0.5)) * cs, cs);
      vec3 p01 = phCell((i + vec2(0.5, 1.5)) * cs, cs), p11 = phCell((i + 1.5) * cs, cs);
      vec3 lo = mix(mix(p00, p10, f.x), mix(p01, p11, f.x), f.y);
      // exposed for the shadows: crushed darks, steep mids, over-exposed tops
      vec3 a = pow(max((lo - 0.04) * 1.3, 0.0), vec3(1.25)) * 1.15;
      // bright parts fade toward the burnt cream-green as they get brighter (233, 243, 215), never white
      vec3 cream = vec3(0.915, 0.955, 0.845);
      float yb = dot(a, vec3(0.299, 0.587, 0.114));
      float burn = smoothstep(0.58, 1.0, yb);
      a = min(mix(a, cream * min(1.0, yb / 0.8), burn), cream);
      // murky warm blacks
      a = a * 0.97 + vec3(0.03, 0.03, 0.018);
      // colour at about half; greens hold on a little longer
      float y = dot(a, vec3(0.299, 0.587, 0.114));
      a = y + (a - y) * (0.55 + 0.25 * clamp((a.g - a.r) * 4.0, 0.0, 1.0));
      // sensor noise, coloured, mostly in the darks; a new pattern on each frame, soft, at sensor-pixel size
      vec2 np = uv * cells * 1.3 + floor(vtime * 15.0) * vec2(17.0, 31.0);
      a += (vec3(vnA(np), vnA(np + 7.3), vnA(np + 13.1)) - 0.5) * 0.11 * (1.0 - y);
      c = clamp(mix(srcT(uv).rgb, a, phone), 0.0, 1.0);
    }
    if (tvs > 0.0) {""")

# ---------- JS: uniform, pass key, values ----------
swap("'paper','ptex','pedge','devf','vtime','vdur'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));",
     "'paper','ptex','pedge','devf','vtime','vdur','phone'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));")
swap("    const passKey = chroma + '|' + smear + '|' + palv + '|' + compv + '|' + vcolv + '|' + platev + '|' + dexpv + '|' + paperv + '|' + ptexv + '|' + pedgev + '|' + devfv;\n",
     "    const phonev = showOrig ? 0 : (P.phone || 0);\n"
     "    const passKey = chroma + '|' + smear + '|' + palv + '|' + compv + '|' + vcolv + '|' + platev + '|' + dexpv + '|' + paperv + '|' + ptexv + '|' + pedgev + '|' + devfv + '|' + phonev;\n")
swap("      gl.uniform1f(UA.paper, paperv); gl.uniform1f(UA.ptex, ptexv); gl.uniform1f(UA.pedge, pedgev); gl.uniform1f(UA.devf, devfv);\n",
     "      gl.uniform1f(UA.paper, paperv); gl.uniform1f(UA.ptex, ptexv); gl.uniform1f(UA.pedge, pedgev); gl.uniform1f(UA.devf, devfv);\n"
     "      gl.uniform1f(UA.phone, phonev);\n")
# the frame kept for a double exposure stays untouched
swap("          gl.uniform1f(UA.paper, 0); gl.uniform1f(UA.ptex, 0); gl.uniform1f(UA.pedge, 0); gl.uniform1f(UA.devf, 0);\n",
     "          gl.uniform1f(UA.paper, 0); gl.uniform1f(UA.ptex, 0); gl.uniform1f(UA.pedge, 0); gl.uniform1f(UA.devf, 0); gl.uniform1f(UA.phone, 0);\n")
# preset tiles
swap("gl.uniform1f(UA.devf, 0); gl.uniform1f(UA.vdur, 0);",
     "gl.uniform1f(UA.devf, 0); gl.uniform1f(UA.vdur, 0); gl.uniform1f(UA.phone, S.phone || 0); gl.uniform1f(UA.vtime, 0);")

# ---------- dropped frames ----------
swap("""          if (fi === lastJud) changed = false; else lastJud = fi;
        }
""", """          if (fi === lastJud) changed = false; else lastJud = fi;
        }
        // dropped frames: a phone records about 15 frames a second but misses some, so a frame is now and then
        // held for two; the pattern comes from the clip's time, so playback and export match
        if (changed && P.pdrop > 0 && !showOrig && !accFresh) {
          const fi = Math.floor(ct * (30 - P.pdrop * 15));
          const h = x => { x = Math.sin(x * 12.9898) * 43758.5453; return x - Math.floor(x); };
          if (fi === lastDrop || (fi - lastDrop < 2 && h(fi) < P.pdrop * 0.35)) changed = false; else lastDrop = fi;
        }
""")
swap("avgCur = 0, avgSCur = 0, lastAvgT = 0, lastJud = -1;",
     "avgCur = 0, avgSCur = 0, lastAvgT = 0, lastJud = -1, lastDrop = -9;")

# ---------- changelog ----------
swap("      <li><b>3 Dec 2026 · Photo skipping tidy-up, and loading after an export</b>.",
     "      <li><b>3 Dec 2026 · 3GP, and a new Lossy group</b>. The early camera-phone look, built from a real "
     "mid-2000s phone clip. <b>Phone sensor</b> (new Lossy tab): the picture is recorded at about 176 pixels across "
     "and scaled up soft, exposed for the shadows so darks go murky and bright skies fade to a burnt pale cream-green "
     "that never reaches white; colour at about half, with noise in the darks. <b>Dropped frames</b>: about 15 frames a "
     "second, some held longer than others, so movement stutters unevenly. The <b>3GP</b> preset is both at full. "
     "More Lossy looks to follow.</li>\n"
     "      <li><b>3 Dec 2026 · Photo skipping tidy-up, and loading after an export</b>.")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
