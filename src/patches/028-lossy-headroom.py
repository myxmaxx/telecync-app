"""028 · Lossy controls: the 3GP look sits at 70, with 30 more to push.

The user asked for the 3GP preset to set its Lossy controls to 70 rather than 100, so each can be pushed further.
The scale is shifted so 70 gives exactly what 100 gave before, and 100 is 30% stronger:
- Phone sensor: at 70, the recorded look as before; above it, fewer sensor pixels (down to about 115 across at
  100, against 150) and more noise. The tone and colour stay as they are at 70.
- Dropped frames: at 100, about 9 frames a second with more held frames (15 a second at 70, as before).
- Motion blur and Breakup: 30% stronger at 100 (longer streaks; more blocks, held parts and caught pixels).
The 3GP preset sets all four to 70.

usage: python3 028-lossy-headroom.py in.html out.html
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


# the preset sits at 70
swap("    '3GP':         {phone:1,pdrop:1,pblur:1,pbrk:1,soft:.15},\n",
     "    '3GP':         {phone:.7,pdrop:.7,pblur:.7,pbrk:.7,soft:.15},\n")

# values reach the shader scaled so 0.7 = 1 (the old full setting); above 1 is the extra
swap("    const phonev = showOrig ? 0 : (P.phone || 0), pblurv = showOrig ? 0 : (P.pblur || 0), pbrkv = showOrig ? 0 : (P.pbrk || 0);\n",
     "    // Lossy controls: 70 on the slider gives the measured look, 100 is 30% more\n"
     "    const phonev = showOrig ? 0 : (P.phone || 0) / 0.7, pblurv = showOrig ? 0 : (P.pblur || 0) / 0.7, pbrkv = showOrig ? 0 : (P.pbrk || 0) / 0.7;\n")
swap("gl.uniform1f(UA.phone, S.phone || 0); gl.uniform1f(UA.vtime, 0);",
     "gl.uniform1f(UA.phone, (S.phone || 0) / 0.7); gl.uniform1f(UA.vtime, 0);")
swap("""          const fi = Math.floor(ct * (30 - P.pdrop * 15));
          const h = x => { x = Math.sin(x * 12.9898) * 43758.5453; return x - Math.floor(x); };
          if (fi === lastDrop || (fi - lastDrop < 2 && h(fi) < P.pdrop * 0.35)) changed = false; else lastDrop = fi;""",
     """          const dv = P.pdrop / 0.7; // 70 = 15 frames a second, 100 = about 9
          const fi = Math.floor(ct * Math.max(8, 30 - dv * 15));
          const h = x => { x = Math.sin(x * 12.9898) * 43758.5453; return x - Math.floor(x); };
          if (fi === lastDrop || (fi - lastDrop < 2 && h(fi) < dv * 0.35)) changed = false; else lastDrop = fi;""")

# shader: the sensor size goes on shrinking above 1; tone and colour stop at 1; noise grows
swap("    vec3 c = srcT(uv).rgb;\n    if (phone > 0.0) {",
     "    vec3 c = srcT(uv).rgb;\n    // sensor pixels across: the picture's own width at 0, 150 at 1 (70 on the slider), about 115 at 1.43 (100)\n"
     "    float phX = phone <= 1.0 ? mix(accRes.x, 150.0, phone) : 150.0 / (1.0 + 0.7 * (phone - 1.0));\n"
     "    if (phone > 0.0) {")
swap("      float nx = mix(accRes.x, 150.0, phone); // 176 recorded, softened again by the upscale\n",
     "      float nx = phX; // 176 recorded, softened again by the upscale\n")
swap("      a += (nz - 0.5) * 0.15 * (1.0 - y);",
     "      a += (nz - 0.5) * 0.15 * (1.0 + 0.7 * max(0.0, phone - 1.0)) * (1.0 - y);")
swap("      c = clamp(mix(srcT(uv).rgb, a, phone), 0.0, 1.0);", "      c = clamp(mix(srcT(uv).rgb, a, min(phone, 1.0)), 0.0, 1.0);")
swap("      float nx = mix(accRes.x, 150.0, phone);\n      vec2 bs", "      float nx = phX;\n      vec2 bs")
# held blocks: stay below a full hold at the extra end
swap("      if (d < 0.025 * pbrk) c = mix(c, p, 0.7 * pbrk);\n", "      if (d < 0.025 * pbrk) c = mix(c, p, min(0.9, 0.7 * pbrk));\n")

swap("      <li><b>4 Dec 2026 · Caught pixels in colour</b>.",
     "      <li><b>4 Dec 2026 · Room to push the Lossy controls</b>. The 3GP preset now sets Phone sensor, Dropped frames, "
     "Motion blur and Breakup to 70, which looks exactly as 100 did; turning them up to 100 pushes each about 30% further "
     "(a coarser, noisier sensor, about 9 frames a second, longer streaks, more breakup).</li>\n"
     "      <li><b>4 Dec 2026 · Caught pixels in colour</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
