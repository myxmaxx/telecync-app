"""126 · VHS Archive: a tape, not a cinema recording; Light smear.
The user (with ref 7424, "AKIRA light trails in Jakarta", for VHS): fill in what clean VHS has and Archive lacks, then
push Archive towards the ref; "archive shouldn't have the cinema look. I like the smeared lights of the ref video";
tape wear: "Tone it down". Mock archive-mock.jpg on 7275 (night street). The user: "Yes" (with the sideways smear); then "Is it tasteful and subtle" → Light smear halved to .35 in Archive.
- New control Light smear (vsmr, after Bright streaks): bright lights spread sideways, evenly to both sides and much
  wider than tall (about 20-30 px each side at 720 lines), in their own colour.
- VHS Archive: the cinema look out (haze, hot spot, highlight clip, auto exposure, camcorder drift, keystone, judder,
  shutter mis-sync, cinema room sound to 0); clean VHS's own traits kept as they were (tape softness, bright streaks,
  dull whites, depth, chroma noise, wobble); visible lines (strength .4, 260 lines) with a slight line wobble; glow and
  brightness up a little, colour a little muted with a touch of teal in the shadows; the wear toned down (dropouts,
  tracking, streak noise, generation loss, flagging, head clog, dropout lines, tracking loss, worn start, compression).

20 Dec, rebuilt: Line smear, Chroma bleed and Colour offset each rebuild the picture (or its colour) from the untouched
footage, so in the old Archive everything clean VHS does (vres, vbrt, vwht, vdep) was thrown away. Archive now is clean
VHS exactly (vres .7, vbrt .7, vwht .7, vdep .35, vchroma .35, wob .25) plus time, all faint: gen .2, noise .03, lines
.12 at 260 with jitter .15, Light smear .3, bloom .15, colour .95, tracking .04, dropout .03, dropout lines .03, worn
start .3, tracking loss .04, flagging .06, streak noise .04, tape sound .5. Mock archive-subtle.jpg. The user: "Go".

usage: python3 126-archive-like-a-tape.py in.html out.html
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


# ---- the control ----
swap("      ['vbrt',     'Bright streaks',     0, 1,   0.01],\n",
     "      ['vbrt',     'Bright streaks',     0, 1,   0.01],\n"
     "      ['vsmr',     'Light smear',        0, 1,   0.01],\n")
swap("vbrt:0,vwht:0", "vbrt:0,vsmr:0,vwht:0")
swap('"vbrt": "', '"vsmr": "Bright lights smear sideways, evenly to both sides and much wider than they are tall, in their own '
     'colour, as on a played-back tape.", "vbrt": "')
swap("'vres','vbrt','vwht','vdep'", "'vres','vbrt','vwht','vdep','vsmr'")
swap("uniform float vres, vbrt, vwht, vdep;", "uniform float vres, vbrt, vwht, vdep, vsmr;")
swap("      gl.uniform1f(UA.vwht, showOrig ? 0 : (P.vwht || 0) / 0.7); gl.uniform1f(UA.vdep, showOrig ? 0 : (P.vdep || 0) / 0.7);",
     "      gl.uniform1f(UA.vwht, showOrig ? 0 : (P.vwht || 0) / 0.7); gl.uniform1f(UA.vdep, showOrig ? 0 : (P.vdep || 0) / 0.7);\n"
     "      gl.uniform1f(UA.vsmr, showOrig ? 0 : (P.vsmr || 0));")
swap("const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;", "const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) + (P.vsmr || 0) > 0;")
swap("'|' + (P.vbrt || 0) + '|' + (P.vwht || 0) + '|'", "'|' + (P.vbrt || 0) + '|' + (P.vsmr || 0) + '|' + (P.vwht || 0) + '|'")
swap("    if (vres + vbrt + vwht + vdep > 0.0) {", "    if (vres + vbrt + vwht + vdep + vsmr > 0.0) {")
swap("      if (vdep > 0.0) {\n        // depth: contrast between large areas",
     """      if (vsmr > 0.0) {
        // light smear: bright lights spread sideways, both ways, wide and low, in their own colour
        vec3 gs = vec3(0.0); float ws = 0.0;
        for (int k = -10; k <= 10; k++) { float x = float(k) * 0.004; vec3 cc = srcT(uv + vec2(x, 0.0)).rgb;
          float b = clamp((dot(cc, vec3(0.299, 0.587, 0.114)) - 0.55) / 0.4, 0.0, 1.0), w = exp(-abs(float(k)) / 4.0);
          gs += cc * b * w; ws += w; }
        a += toYIQ(gs / ws) * 3.0 * vsmr;
      }
      if (vdep > 0.0) {
        // depth: contrast between large areas""")

# ---- the preset ----
swap("    'VHS Archive': {haze:.7,tone:.65,clip:.35,hotspot:.5,expo:.4,drift:.5,keystone:.35,judder:.5,comp:.45,soft:.3,smear:.75,noise:.07,sat:.85,vignette:.3,bloom:.2,shutter:.1,sRoom:.5,bright:1.05,sharpen:.3,chroma:.65,tracking:.35,dropout:.3,sTape:.7,vchroma:.5,vcol:.6,vstreak:.25,gen:.45,flag:.25,wob:.35,clog:.15,dline:.5,tstart:1,tloss:.3,vres:.7,vbrt:.7,vwht:.7,vdep:.35},",
     "    'VHS Archive': {vres:.7,vbrt:.7,vwht:.7,vdep:.35,vchroma:.35,wob:.25,sTape:.5,gen:.2,noise:.03,scan:.12,lines:260,jitter:.15,vsmr:.3,bloom:.15,tracking:.04,dropout:.03,dline:.03,tstart:.3,tloss:.04,flag:.06,vstreak:.04,sat:.95},")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: a broader lamp</b>",
     "      <li><b>20 Dec 2026 · VHS Archive: clean VHS, older</b>. Archive is now clean VHS with time on it: one copy older, faint lines, "
     "gentle light smear (new: Light smear), rare dropouts and a worn start. No cinema look, no heavy wear.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: a broader lamp</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
