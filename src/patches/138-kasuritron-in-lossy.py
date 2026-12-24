"""138 · Kasuritron moves from Film to Lossy, preset and sliders (the user, 24 Dec 2026: "Kasuritron should be in lossy").

usage: python3 138-kasuritron-in-lossy.py in.html out.html   (after 137)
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


swap("'Solid Metal Liquid', 'Kasuritron'],", "'Solid Metal Liquid'],")
swap("    Lossy: ['3G', 'Datamosh'],", "    Lossy: ['3G', 'Datamosh', 'Kasuritron'],")
rows = """      ['bld',      'Kasuritron look',    0, 1,   0.01],
      ['bls',      'Streaks',            0, 1,   0.01],
      ['blb',      'Bleed',              0, 1,   0.01],
      ['blo',      'Streak sound',       0, 1,   0.01],
"""
swap(rows, "")
last = "      ['pexp',     'Phone exposure',     0, 1,   0.01],\n"
swap(last, last + rows)

i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>24 Dec 2026 · Kasuritron is in Lossy</b>. The preset has moved from Film to Lossy, next to Datamosh, and its four sliders have moved to the Lossy tab with it. They work well together: with Kasuritron on, turn up Bloom and Mosh trail and the streaks fold like cloth.</li>\n" + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
