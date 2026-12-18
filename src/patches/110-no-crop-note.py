"""110 · No crop note.
The user: "Cropped before the effects, so lines, mask and curvature fit the new shape and the export is that shape.
Would like that text removed".
- The note under Crop is empty and hidden by default; it still shows the instructions while Adjust position is on
  ("Drag the picture to choose what's kept...").

usage: python3 110-no-crop-note.py in.html out.html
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


swap('        <div class="note" id="cropNote">Cropped before the effects, so lines, mask and curvature fit the new shape and the export is that shape.</div>',
     '        <div class="note" id="cropNote" hidden></div>')
swap("    $('cropNote').textContent = cropAdj ? 'Drag the picture to choose what’s kept; pinch or scroll to zoom. Press Adjust position again when done.' : 'Cropped before the effects, so lines, mask and curvature fit the new shape and the export is that shape.';",
     "    $('cropNote').textContent = cropAdj ? 'Drag the picture to choose what’s kept; pinch or scroll to zoom. Press Adjust position again when done.' : '';\n"
     "    $('cropNote').hidden = !cropAdj;")

swap("    $('cropAdj').parentElement.hidden = !show; $('cropNote').hidden = !show;",
     "    $('cropAdj').parentElement.hidden = !show; $('cropNote').hidden = !cropAdj;")

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Caravaggio: eyes keep their colour</b>",
     "      <li><b>18 Dec 2026 · No crop note</b>. The line of text under Crop is gone; the instructions still appear while "
     "you adjust the position.</li>\n"
     "      <li><b>18 Dec 2026 · Caravaggio: eyes keep their colour</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
