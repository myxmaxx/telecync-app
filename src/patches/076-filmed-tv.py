"""076 · Filmed TV rebuilt from Skinamarink (a camera filming a CRT in a dark room, 7228).

- Camera beat (tvbeat, Tape tab): the beat between the camera and the TV, as measured on the reference. The whole
  screen flickers brighter and darker every other frame (about 13% typical); across each sharp band edge the flicker
  flips over, and the edges roll slowly up the screen (about 1.2 bands, a full height in about 8 s), with uneven
  strength. Timed by clip time at 30 frames a second, so preview and export match.
- Camera noise (camnz, Tape tab): coarse, coloured noise from a camera struggling in the dark, new every frame and
  strongest in the shadows; the blacks lift slightly towards plum.
- Filmed TV preset matched to the reference: a fairly flat screen (curve .12), no visible scanlines at camera
  resolution, soft, a little bloom and halation, Camera beat and Camera noise instead of the single rolling band of
  Shutter mis-sync (which stays for Cam Rip and VHS Archive).

usage: python3 076-filmed-tv.py in.html out.html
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


swap("      ['shutter',  'Shutter mis-sync',   0, 1,   0.01],\n",
     "      ['shutter',  'Shutter mis-sync',   0, 1,   0.01],\n"
     "      ['tvbeat',   'Camera beat',        0, 1,   0.01],\n"
     "      ['camnz',    'Camera noise',       0, 1,   0.01],\n")
swap(",shutter:0,", ",shutter:0,tvbeat:0,camnz:0,")
swap("    'Filmed TV':   {curve:.3,scan:1,lines:240,beam:.42,beamBloom:.6,hsoft:.35,bloom:.4,bright:1.4,vignette:.5,shutter:.7,dotcrawl:.35,chroma:.3,halation:.2,smear:.6},",
     "    'Filmed TV':   {curve:.12,bloom:.35,bright:1.15,vignette:.3,soft:.3,halation:.15,chroma:.2,tvbeat:1,camnz:.7},")
swap('"shutter": "A brighter band rolls through, as when a camera films a TV out of sync."',
     '"shutter": "A brighter band rolls through, as when a camera films a TV out of sync.", '
     '"tvbeat": "A camera filming a TV: the screen flickers brighter and darker every other frame, in bands whose edges roll slowly up the picture. <b>Measured from the TV scenes of Skinamarink.</b>", '
     '"camnz": "A camera filming in the dark: coarse, coloured noise that is strongest in the shadows, and blacks lifted slightly towards plum."')
swap("const UN = ['dline',", "const UN = ['tvbeat','camnz','dline',")
swap("  uniform float dotcrawl, tracking, dropout, shutter, bend, edgefocus, tube, cool, corner, split, echo;",
     "  uniform float dotcrawl, tracking, dropout, shutter, bend, edgefocus, tube, cool, corner, split, echo;\n"
     "  uniform float tvbeat, camnz; // Filmed TV: the camera/TV beat and the camera's noise in the dark")
swap("""      col *= mix(1.0, min(0.55 + 0.9 * exp(-sp * 2.5), 1.3), shutter);
    }
""", """      col *= mix(1.0, min(0.55 + 0.9 * exp(-sp * 2.5), 1.3), shutter);
    }
    // camera beat (a camera filming a CRT, measured on Skinamarink): every other frame the screen is brighter, then
    // darker; across each sharp band edge that flips over; the edges roll up a full height in about 8 s
    if (tvbeat > 0.0 || camnz > 0.0) {
      float tc = vt < 99.0 ? vt : time, fr = floor(tc * 30.0 + 0.5); // frames sit on multiples of 1/30 s, so round
      if (tvbeat > 0.0) {
        float sg = mod(fr, 2.0) < 0.5 ? 1.0 : -1.0;
        float ph = fract(t.y * 1.2 + tc * 0.15);
        float band = clamp(sin(ph * 6.2832) * 8.0, -1.0, 1.0) * (0.85 + 0.3 * sin(tc * 0.7 + t.y * 5.0));
        col *= 1.0 + sg * 0.15 * band * tvbeat; // 0.15 here measures ~13% on the picture, as on the reference
      }
      // camera noise: coarse and coloured, new every frame, strongest in the shadows; blacks lift towards plum
      if (camnz > 0.0) {
        float k = camnz / 0.7;
        vec2 np = vec2(t.x * res.x / res.y, t.y) * 640.0 / 3.0; // blotches about 3 px on a 640-high picture
        vec3 nz = (vec3(vnoise(np + vec2(fr * 17.3, fr * 5.1)), vnoise(np + vec2(fr * 7.7 + 31.0, fr * 13.9)), vnoise(np + vec2(fr * 11.1 + 57.0, fr * 3.3))) - 0.5) / 0.2;
        nz *= vec3(0.92, 0.64, 1.15);
        col = col * (1.0 - 0.04 * k) + 0.04 * k * vec3(1.1, 0.75, 1.05);
        float l = dot(col, vec3(0.333));
        col += nz * (0.012 + 0.06 * (1.0 - l) * (1.0 - l)) * k;
      }
    }
""")
swap('      <li><b>15 Dec 2026 · Memory</b> (Film).',
     '      <li><b>15 Dec 2026 · Filmed TV, rebuilt</b>. Filmed TV now matches a real camera filming a CRT in a dark room, measured from Skinamarink. Two new Tape controls: <b>Camera beat</b> (the screen flickers brighter and darker every other frame, in bands whose edges roll slowly up the picture) and <b>Camera noise</b> (coarse, coloured noise strongest in the shadows). They replace the single rolling band in Filmed TV; Shutter mis-sync stays for Cam Rip and VHS Archive.</li>\n      <li><b>15 Dec 2026 · Memory</b> (Film).')
open(dst, 'w', encoding='utf-8').write(s)
