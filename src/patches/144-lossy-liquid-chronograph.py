"""144 · Solid Metal Liquid moves from Film to Lossy, preset and sliders; Chronophotography is now called Chronograph
(the user, 28 Dec 2026: "Solid metal liquid should be in lossy", "Chronophotography should be Chronograph").
Names and places only: no look changes.

usage: python3 144-lossy-liquid-chronograph.py in.html out.html   (after 143)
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


# ---- Solid Metal Liquid in Lossy, after Kasuritron; its sliders after Kasuritron's
swap("'Caravaggio', 'Chronophotography', 'Solid Metal Liquid'],", "'Caravaggio', 'Chronograph'],")
swap("    Lossy: ['3G', 'Datamosh', 'Kasuritron'],", "    Lossy: ['3G', 'Datamosh', 'Kasuritron', 'Solid Metal Liquid'],")
rows = """      ['flo',      'Liquid look',        0, 1,   0.01],
      ['flh',      'Flood',              0, 1,   0.01],
      ['flm',      'Metal',              0, 1,   0.01],
      ['flg',      'Glow',               0, 1,   0.01],
      ['flv',      'Violet',             0, 1,   0.01],
      ['fls',      'Sound',              0, 1,   0.01],
"""
swap(rows, "")
last = "      ['blo',      'Streak sound',       0, 1,   0.01],\n"
swap(last, last + rows)
# the Violet button goes wherever the look is on, not only in Film
swap("b.hidden = grp !== 'Film' || !(P.flo > 0);", "b.hidden = !(P.flo > 0);")
swap("The Violet button beside B&amp;W does the same.", "The Violet button in the row of preset groups does the same.")

# ---- Chronograph
swap("    'Chronophotography': {chr:1,", "    'Chronograph': {chr:1,")
swap("      ['chr',      'Chronophotography',  0, 1,   0.01],", "      ['chr',      'Chronograph',        0, 1,   0.01],")
swap("With Chronophotography:", "With Chronograph:", s.count("With Chronophotography:"))
swap("Only when you use Chronophotography:", "Only when you use Chronograph:")

i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>28 Dec 2026 · Solid Metal Liquid is in Lossy; Chronograph</b>. Solid Metal Liquid has moved from Film to Lossy, next to Kasuritron, and its sliders have moved to the Lossy tab with it; <b>Violet</b> appears in the same row as before. Chronophotography is now called <b>Chronograph</b>. Nothing about how they look has changed, and looks you saved with them still work.</li>\n" + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
