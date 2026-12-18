"""111 · Square lights.
The user: "Maybe the light above the buttons on the interface could be a square instead of rectangular. Same height.
Different width." The light above a chosen key (and the red one above Log on an error) was 14 x 3 px; now 3 x 3.

usage: python3 111-square-lights.py in.html out.html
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


swap("top:-7px;width:14px;height:3px;margin-left:-7px;border-radius:1px;",
     "top:-7px;width:3px;height:3px;margin-left:-1.5px;border-radius:0.5px;", count=3)

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · No crop note</b>",
     "      <li><b>18 Dec 2026 · Square lights</b>. The light above a chosen key is now a small square, the same height as "
     "before.</li>\n"
     "      <li><b>18 Dec 2026 · No crop note</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
