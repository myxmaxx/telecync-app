"""031 · 3G: Cut residue.

On a cut, a 3G phone could not send a whole new picture at once, so whole blocks of the last shot hung on and were
replaced in patches over the next few frames; the new shot assembles itself through a breaking grid. Until now a
cut came in whole with only a few specks. New control (Lossy tab), Cut residue:
- 0: cuts as before.
- 70 (in the 3G preset): pairs of blocks from the last shot hang on, each with about a 40% chance a frame of
  staying, so the last ones clear after about five frames.
- 100: about 60% a frame, around eight frames.
A block counts as cut when it changed far more than movement does. Separate from Pixel residue, so either can be
used alone. With Phone exposure on, blocks from the frames where the exposure is still settling can hang on too.

usage: python3 031-cut-residue.py in.html out.html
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


swap("      ['pbrk',     'Pixel residue',      0, 1,   0.01],\n",
     "      ['pbrk',     'Pixel residue',      0, 1,   0.01],\n"
     "      ['pcut',     'Cut residue',        0, 1,   0.01],\n")
swap("phone:0,pdrop:0,pblur:0,pbrk:0,pexp:0}", "phone:0,pdrop:0,pblur:0,pbrk:0,pexp:0,pcut:0}")
swap('const HELP = {"pexp"',
     'const HELP = {'
     '"pcut": "With Phone sensor: at a cut, blocks of the last shot hang on and are replaced in patches over the next '
     'few frames, so the new shot builds up through a breaking grid. Clips only.", '
     '"pexp"')
swap("    '3G':          {phone:.7,pdrop:.7,pblur:.7,pbrk:.7,pexp:.7,soft:.15},\n",
     "    '3G':          {phone:.7,pdrop:.7,pblur:.7,pbrk:.7,pexp:.7,pcut:.7,soft:.15},\n")

# shader
swap("  uniform float phone, pblur, pbrk; // Phone sensor (3GP), its motion blur and breakup\n",
     "  uniform float phone, pblur, pbrk, pcut; // Phone sensor (3G), its motion blur, pixel residue and cut residue\n")
swap("    // motion blur: the shutter stays open most of the frame, so movement streaks\n",
     """    if (first < 0.5 && phone > 0.0 && pcut > 0.0) {
      // cut residue: a block that changed far more than movement does is a cut. The phone can't send the whole
      // new picture at once, so whole blocks of the last shot hang on (in pairs) and clear in patches; each frame
      // a pair has about a 40% chance of staying at 70 on the slider, 60% at 100
      vec2 cbs = 4.0 / vec2(phX, phX * accRes.y / accRes.x);
      float cd = blkD(floor(uv / cbs), cbs);
      float stay = step(hashA(floor(uv / cbs / 2.0) + floor(vtime * 15.0) * vec2(7.1, 3.3) + 200.0), min(0.62, 0.42 * pcut));
      c = mix(c, p, smoothstep(0.2, 0.32, cd) * stay);
    }
    // motion blur: the shutter stays open most of the frame, so movement streaks
""")
# blkD must exist before main (030's soft-held version was not kept): add it if missing
if 'float blkD(' not in s:
    swap("  void main(){\n    vec3 c = srcT(uv).rgb;\n",
         """  float blkD(vec2 bi, vec2 bs){
    // how much one block changed since the last frame: its new picture against the old, block means
    vec2 bc = (bi + 0.5) * bs;
    vec3 cm = phTone(phCell(bc, bs * 0.6));
    vec3 pm = 0.25 * (texture2D(prev, vec2(bc.x - bs.x * 0.25, 1.0 - bc.y + bs.y * 0.25)).rgb + texture2D(prev, vec2(bc.x + bs.x * 0.25, 1.0 - bc.y + bs.y * 0.25)).rgb
                    + texture2D(prev, vec2(bc.x - bs.x * 0.25, 1.0 - bc.y - bs.y * 0.25)).rgb + texture2D(prev, vec2(bc.x + bs.x * 0.25, 1.0 - bc.y - bs.y * 0.25)).rgb);
    return dot(abs(cm - pm), vec3(1.0 / 3.0));
  }
  void main(){
    vec3 c = srcT(uv).rgb;
""")

# JS
swap("'phone','pblur','pbrk','phK'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));",
     "'phone','pblur','pbrk','phK','pcut'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));")
swap("pbrkv = showOrig ? 0 : (P.pbrk || 0) / 0.7;\n",
     "pbrkv = showOrig ? 0 : (P.pbrk || 0) / 0.7, pcutv = showOrig ? 0 : (P.pcut || 0) / 0.7;\n")
swap("'|' + pbrkv + '|' + (P.pexp || 0);\n", "'|' + pbrkv + '|' + (P.pexp || 0) + '|' + pcutv;\n")
swap("gl.uniform1f(UA.pbrk, pbrkv); gl.uniform1f(UA.phK, phKv);\n",
     "gl.uniform1f(UA.pbrk, pbrkv); gl.uniform1f(UA.phK, phKv); gl.uniform1f(UA.pcut, pcutv);\n")
swap("gl.uniform1f(UA.phone, 0); gl.uniform1f(UA.pblur, 0); gl.uniform1f(UA.pbrk, 0);\n",
     "gl.uniform1f(UA.phone, 0); gl.uniform1f(UA.pblur, 0); gl.uniform1f(UA.pbrk, 0); gl.uniform1f(UA.pcut, 0);\n")
swap("gl.uniform1f(UA.phK, 1); gl.uniform1f(UA.tvs,", "gl.uniform1f(UA.phK, 1); gl.uniform1f(UA.pcut, 0); gl.uniform1f(UA.tvs,")

swap("      <li><b>4 Dec 2026 · 3G and Pixel residue</b>.",
     "      <li><b>4 Dec 2026 · Cut residue</b> (Lossy tab). At a cut, blocks of the last shot now hang on and are replaced "
     "in patches over the next few frames, so the new shot builds up through a breaking grid, as on a 3G phone. 70 in "
     "the 3G preset; 0 for clean cuts, 100 for longer.</li>\n"
     "      <li><b>4 Dec 2026 · 3G and Pixel residue</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
