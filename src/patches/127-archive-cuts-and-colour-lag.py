"""127 · VHS Archive: cuts that settle, colour that lags.
The user, on what else Archive could have ("be ambitious in your subtlety"): picked the first two of six ideas ("Go").
- Cut settle (vcut): at each cut the tape's tracking jumps up for a moment (bottom lines tear and skew, a torn band,
  colour lock lost in it) and settles over about a fifth of a second, as an edited or re-recorded tape does. Uses the
  existing VHS tracking at tracking + 0.6 x amount, fading with the frames since the cut; the cut detector now also runs
  for it.
- Colour lag (vlag): VHS records colour at far lower detail than brightness, so on movement colour trails behind: the
  colour of each frame is drawn part way towards the last frame's colour (brightness untouched), so a waving hand
  leaves a faint coloured ghost and still things are unchanged.
- VHS Archive: Cut settle .6, Colour lag .5. Other presets: off.

usage: python3 127-archive-cuts-and-colour-lag.py in.html out.html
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


# ---- the controls ----
swap("      ['vsmr',     'Light smear',        0, 1,   0.01],\n",
     "      ['vsmr',     'Light smear',        0, 1,   0.01],\n"
     "      ['vcut',     'Cut settle',         0, 1,   0.01],\n"
     "      ['vlag',     'Colour lag',         0, 1,   0.01],\n")
swap("vbrt:0,vsmr:0,", "vbrt:0,vsmr:0,vcut:0,vlag:0,")
swap('"vsmr": "', '"vcut": "At each cut the tape loses its tracking for a moment: the bottom lines tear and a torn band passes, '
     'then it settles, as on an edited or re-recorded tape.", "vlag": "Colour trails a little behind movement, as VHS records '
     'colour at far less detail than brightness: a faint coloured ghost on a moving hand, nothing on still things.", "vsmr": "')
swap("vsmr:.3,bloom:.15,tracking:.04,", "vsmr:.3,vcut:.6,vlag:.5,bloom:.15,tracking:.04,")
swap("'|' + (P.vsmr || 0) + '|'", "'|' + (P.vsmr || 0) + '|' + (P.vlag || 0) + '|'")

# ---- cut settle: tracking jumps at a cut and settles ----
swap("      if (((P.pcut > 0 && P.phone > 0) || P.mem > 0 || P.chr > 0 || P.pdy > 0) && up && hasVideo && !showOrig) {",
     "      if (((P.pcut > 0 && P.phone > 0) || P.mem > 0 || P.chr > 0 || P.pdy > 0 || P.vcut > 0) && up && hasVideo && !showOrig) {")
swap("    UN.forEach(k => gl.uniform1f(U[k], P[k]));\n",
     "    UN.forEach(k => gl.uniform1f(U[k], P[k]));\n"
     "    if ((P.vcut || 0) > 0 && !showOrig && cutAge < 40) gl.uniform1f(U.tracking, (P.tracking || 0) + P.vcut * 0.6 * Math.exp(-cutAge / 5));   // Cut settle\n")

# ---- colour lag: colour drawn part way towards the last frame's ----
swap("'vres','vbrt','vwht','vdep','vsmr'", "'vres','vbrt','vwht','vdep','vsmr','vlag'")
swap("uniform float vres, vbrt, vwht, vdep, vsmr;", "uniform float vres, vbrt, vwht, vdep, vsmr, vlag;")
swap("      gl.uniform1f(UA.vsmr, showOrig ? 0 : (P.vsmr || 0));",
     "      gl.uniform1f(UA.vsmr, showOrig ? 0 : (P.vsmr || 0)); gl.uniform1f(UA.vlag, showOrig ? 0 : (P.vlag || 0));")
swap("    if (vres + vbrt + vwht + vdep + vsmr > 0.0) {", "    if (vres + vbrt + vwht + vdep + vsmr + vlag > 0.0) {")
swap("      if (vwht > 0.0) {\n        // dull whites",
     """      if (vlag > 0.0 && first < 0.5) {
        // colour lag: the colour trails part way behind, from the last frame (brightness untouched)
        vec2 pq = toYIQ(texture2D(prev, vec2(uv.x, 1.0 - uv.y)).rgb).yz;
        a.yz = mix(a.yz, pq, 0.55 * vlag);
      }
      if (vwht > 0.0) {
        // dull whites""")

# ---- changelog ----
swap("      <li><b>20 Dec 2026 · VHS Archive: clean VHS, older</b>",
     "      <li><b>20 Dec 2026 · VHS Archive: cuts and colour</b>. Two new touches, on in Archive: <b>Cut settle</b> (the "
     "tape loses tracking for a moment at each cut, then settles) and <b>Colour lag</b> (colour trails faintly behind "
     "movement).</li>\n"
     "      <li><b>20 Dec 2026 · VHS Archive: clean VHS, older</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
