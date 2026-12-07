"""042 · Preset tweaks.

- VHS Archive gets the new tape look from 037: Tape softness, Bright streaks and Dull whites at 70, and Depth at 35.
- VHS: Depth down from 70 to 35.
- Tintype: Long exposure down from 45 to 35.

usage: python3 042-preset-tweaks.py in.html out.html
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


swap("dline:.5,tstart:1,tloss:.3},", "dline:.5,tstart:1,tloss:.3,vres:.7,vbrt:.7,vwht:.7,vdep:.35},")
swap("'VHS':         {vres:.7,vbrt:.7,vwht:.7,vdep:.7,", "'VHS':         {vres:.7,vbrt:.7,vwht:.7,vdep:.35,")
swap("'Tintype':     {plate:1,lexp:.45,", "'Tintype':     {plate:1,lexp:.35,")

swap("      <li><b>7 Dec 2026 · Lens tab</b>",
     "      <li><b>7 Dec 2026 · VHS Archive and Tintype</b>. VHS Archive gets the new tape look: Tape softness, Bright streaks and Dull whites at 70, Depth at 35. VHS’s Depth comes down from 70 to 35 too. Tintype’s Long exposure comes down from 45 to 35.</li>\n"
     "      <li><b>7 Dec 2026 · Lens tab</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
