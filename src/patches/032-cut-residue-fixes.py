"""032 · Cut residue: only at real cuts, and grubbier blocks.

Seen by the user on a moving close-up:
- It caught in movement: blocks were judged one at a time, so dark hair sweeping over pale skin counted as a cut.
  A cut is now detected from the whole frame: a 16x12 copy of each new frame is compared with the last, and only
  when the whole picture has changed (a cut) can blocks hang on, for the next twelve frames or so. Moving heads
  get Pixel residue only.
- The blocks were too clean, flat old tiles with crisp edges. A held block is now 60–85% old picture (varying
  block to block) with the sensor noise on top, and about a third of them clear in quarters rather than whole.

usage: python3 032-cut-residue-fixes.py in.html out.html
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


swap("""      // cut residue: a block that changed far more than movement does is a cut. The phone can't send the whole
      // new picture at once, so whole blocks of the last shot hang on (in pairs) and clear in patches; each frame
      // a pair has about a 40% chance of staying at 70 on the slider, 60% at 100
      vec2 cbs = 4.0 / vec2(phX, phX * accRes.y / accRes.x);
      float cd = blkD(floor(uv / cbs), cbs);
      float stay = step(hashA(floor(uv / cbs / 2.0) + floor(vtime * 15.0) * vec2(7.1, 3.3) + 200.0), min(0.62, 0.42 * pcut));
      c = mix(c, p, smoothstep(0.2, 0.32, cd) * stay);
""", """      // cut residue: only just after a cut (detected from the whole frame, so movement never counts). The phone
      // can't send the whole new picture at once, so blocks of the last shot hang on (in pairs) and clear in
      // patches. A held block is grubby: 60-85% old, with sensor noise on it, and some clear in quarters
      vec2 cbs = 4.0 / vec2(phX, phX * accRes.y / accRes.x);
      float cd = blkD(floor(uv / cbs), cbs);
      float fr = floor(vtime * 15.0);
      vec2 pr = floor(uv / cbs / 2.0);
      float stay = step(hashA(pr + fr * vec2(7.1, 3.3) + 200.0), min(0.62, 0.42 * pcut));
      // about a third of the pairs clear a quarter at a time
      float quarter = step(hashA(pr + 300.0), 0.33);
      stay *= mix(1.0, step(hashA(floor(uv / cbs) + fr * vec2(2.3, 5.9) + 400.0), 0.5), quarter);
      float amt = 0.6 + 0.25 * hashA(floor(uv / cbs) + 500.0);
      vec2 nq = uv * accRes / 3.0 + fr * vec2(13.0, 7.0);
      vec3 grime = p + (vec3(hashA(nq), hashA(nq + 3.7), hashA(nq + 9.1)) - 0.5) * 0.08;
      c = mix(c, grime, smoothstep(0.12, 0.25, cd) * stay * amt);
""")
# JS: whole-frame cut detector; the uniform is live only for ~12 frames after a cut
# the pass key follows the setting, not whether a cut is live (a change there would restart the picture and wipe the residue)
swap("'|' + (P.pexp || 0) + '|' + pcutv;\n", "'|' + (P.pexp || 0) + '|' + (P.pcut || 0);\n")
swap("""      const prev = acc[accCur], next = acc[1 - accCur];""",
     """      // cut detector for Cut residue: compare a 16x12 copy of the new frame with the last; a big change over the
      // whole picture is a cut. Counted in new frames, so playback and export match
      if (P.pcut > 0 && P.phone > 0 && up && hasVideo && !showOrig) {
        try {
          phMx.drawImage(up, 0, 0, 16, 12);
          const d = phMx.getImageData(0, 0, 16, 12).data, th = new Float32Array(192); let diff = 0;
          for (let i = 0; i < 192; i++) { th[i] = (0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2]) / 255; if (cutThumb) diff += Math.abs(th[i] - cutThumb[i]); }
          if (cutThumb && !accFresh && diff / 192 > 0.15) cutAge = 0; else cutAge++;
          cutThumb = th;
        } catch (e) { cutAge = 99; }
      } else { cutAge = 99; cutThumb = null; }
      const prev = acc[accCur], next = acc[1 - accCur];""", 1)
swap("gl.uniform1f(UA.pcut, pcutv);\n", "gl.uniform1f(UA.pcut, showOrig || cutAge > 12 ? 0 : (P.pcut || 0) / 0.7);\n")
swap("lastDrop = -9, phKv = 1, phKt = -1;", "lastDrop = -9, phKv = 1, phKt = -1, cutAge = 99, cutThumb = null;")

swap("      <li><b>4 Dec 2026 · Cut residue</b>",
     "      <li><b>4 Dec 2026 · Cut residue only at cuts</b>. It caught on moving heads; a cut is now judged from the whole "
     "picture changing, so movement never triggers it. The held blocks are "
     "grubbier: partly updated, noisy, and some clear a quarter at a time.</li>\n"
     "      <li><b>4 Dec 2026 · Cut residue</b>")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
