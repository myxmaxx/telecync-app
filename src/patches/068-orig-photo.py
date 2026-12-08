"""068 · Holding a photo to see the original works both ways with Depth of field.

- Seen on the user's phone, on a photo with Depth of field and Bokeh on: holding the picture changed it, but letting
  go didn't bring the effect back. Cause: Depth of field is worked out in pass 1, which on a photo only runs when
  something in its key changes, and holding to compare wasn't in the key. So holding didn't redo it (the blur
  stayed), until the depth model finished a run during the hold and pass 1 ran without the blur; letting go then
  didn't redo it again, and the original stuck. Comparing is now part of the key, so pass 1 runs on press and on
  release: the original while held (no blur), the full look again when let go.

usage: python3 068-orig-photo.py in.html out.html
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


swap("    if (passKey !== lastChroma) { lastChroma = passKey; changed = true; accFresh = true; }",
     "    // holding to see the original is part of the key, so pass 1 (Depth of field included) is redone on press and release\n    const pk = passKey + '|' + (showOrig ? 1 : 0);\n    if (pk !== lastChroma) { lastChroma = pk; changed = true; accFresh = true; }")
swap('      <li><b>8 Dec 2026 · Swirl, gentler</b>.',
     '      <li><b>8 Dec 2026 · Hold to compare, fixed</b>. On a photo with Depth of field on, holding the picture shows the original properly, and letting go brings the full look back.</li>\n      <li><b>8 Dec 2026 · Swirl, gentler</b>.')
open(dst, 'w', encoding='utf-8').write(s)
