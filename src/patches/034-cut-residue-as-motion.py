"""034 · Cut residue smears the same way movement does.

The cut smear was its own system (whole blocks of the last shot held and dragged one way across the frame), so it
looked stiffer and streakier than the smear on movement. Now a cut is treated like very fast movement for the few
frames after it: the same Motion blur and Pixel residue processing runs, at whichever is stronger, your own setting
or the Cut residue setting, easing back over the next frames (about 6 frames at 70, 8 at 100). The last shot
smears out through the new one with the same soft blocks, blending and specks as movement. Cut residue stays its
own control: at 0 cuts are clean whatever the other two are set to, and it works with both of them at 0.
The whole-frame cut detector stays; the block-dragging code and its motion measuring are removed.

usage: python3 034-cut-residue-as-motion.py in.html out.html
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


# ---------- shader ----------
swap("  uniform vec2 cutMv; // Cut residue smear: how far the new picture moves each frame (uv), or a downward sag\n",
     "  uniform float cutB; // Cut residue: just after a cut, how hard to smear (eases back to 0 over a few frames)\n")
# the old cut block goes
a = s.index("    if (first < 0.5 && phone > 0.0 && pcut > 0.0) {")
b = s.index("    // motion blur: the shutter stays open most of the frame, so movement streaks")
s = s[:a] + s[b:]
# pixel residue and motion blur run at the stronger of the setting and the cut boost
a = s.index("    if (first < 0.5 && phone > 0.0 && pbrk > 0.0) {")
b = s.index("    // motion blur: the shutter stays open most of the frame, so movement streaks")
blk = s[a:b].replace("pbrk", "pbrkE")
blk = blk.replace("    if (first < 0.5 && phone > 0.0 && pbrkE > 0.0) {",
                  "    // after a cut, Pixel residue and Motion blur run at least as hard as Cut residue asks\n"
                  "    float pbrkE = max(pbrk, cutB), pblurE = max(pblur, cutB);\n"
                  "    if (first < 0.5 && phone > 0.0 && pbrkE > 0.0) {", 1)
s = s[:a] + blk + s[b:]
swap("    if (first < 0.5 && phone > 0.0 && pblur > 0.0) c = mix(c, p, 0.4 * pblur);\n",
     "    if (first < 0.5 && phone > 0.0 && pblurE > 0.0) c = mix(c, p, min(0.75, 0.4 * pblurE));\n")

# ---------- JS: drop the motion measuring, send the boost ----------
a = s.index("          // which way the picture moves: try shifts of up to 3 pixels against the last copy, keep the best\n")
b = s.index("          mvThumb = mt;\n") + len("          mvThumb = mt;\n")
s = s[:a] + s[b:]
swap(", mvThumb = null, cutMvX = 0, cutMvY = 0;\n"
     "  // Cut residue smear: a 32x24 copy of each new frame, to see which way the picture moves\n"
     "  const mvC = document.createElement('canvas'); mvC.width = 32; mvC.height = 24; const mvX = mvC.getContext('2d', {willReadFrequently: true});",
     ";")
swap("gl.uniform1f(UA.pcut, showOrig || cutAge > 12 ? 0 : (P.pcut || 0) / 0.7);\n"
     "      { const m = Math.hypot(cutMvX, cutMvY), k = 1.8; gl.uniform2f(UA.cutMv, m > 0.004 ? cutMvX * k : 0, m > 0.004 ? cutMvY * k : 0.018); }\n",
     "gl.uniform1f(UA.pcut, 0);\n"
     "      // Cut residue: full strength on the cut, easing back over about 6 frames at 70 (8 at 100)\n"
     "      { const cv = showOrig ? 0 : (P.pcut || 0) / 0.7, n = 3 + 3 * cv; gl.uniform1f(UA.cutB, cv * Math.max(0, 1 - cutAge / n)); }\n")
swap("'phone','pblur','pbrk','phK','pcut','cutMv'].forEach", "'phone','pblur','pbrk','phK','pcut','cutB'].forEach")
swap("gl.uniform1f(UA.pcut, 0); gl.uniform1f(UA.tvs,", "gl.uniform1f(UA.pcut, 0); gl.uniform1f(UA.cutB, 0); gl.uniform1f(UA.tvs,")
swap("gl.uniform1f(UA.pbrk, 0); gl.uniform1f(UA.pcut, 0);\n", "gl.uniform1f(UA.pbrk, 0); gl.uniform1f(UA.pcut, 0); gl.uniform1f(UA.cutB, 0);\n")
swap("""      '"pcut": "With Phone sensor: at a cut, blocks of the last shot hang on and are replaced in patches over the next '
     'few frames, so the new shot builds up through a breaking grid. Clips only.", '""" if False else
     '"pcut": "With Phone sensor: at a cut, blocks of the last shot hang on and are replaced in patches over the next few frames, so the new shot builds up through a breaking grid. Clips only."',
     '"pcut": "With Phone sensor: at a cut, the last shot smears out through the new one for a few frames, in the same way movement smears. Works on its own, whatever Motion blur and Pixel residue are set to. Clips only."')

swap("      <li><b>4 Dec 2026 · Smeared cut residue; Green TV dropped</b>",
     "      <li><b>4 Dec 2026 · Cuts smear like movement</b>. Cut residue now smears the last shot out through the new one in "
     "the same way movement smears (the same soft blocks, blending and specks), easing off over a few frames, instead of "
     "dragging stiff block streaks. It is still its own control and works even with Motion blur and Pixel residue at 0.</li>\n"
     "      <li><b>4 Dec 2026 · Smeared cut residue; Green TV dropped</b>")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
