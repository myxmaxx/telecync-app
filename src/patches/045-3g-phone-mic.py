"""045 · 3G preset: Phone mic down from 70 to 5.

usage: python3 045-3g-phone-mic.py in.html out.html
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


swap("pcut:.7,pmic:.7,soft:.15},", "pcut:.7,pmic:.05,soft:.15},")
swap("      <li><b>7 Dec 2026 · Export diagnostics</b>",
     "      <li><b>7 Dec 2026 · 3G sound</b>. The 3G preset’s Phone mic comes down from 70 to 5.</li>\n"
     "      <li><b>7 Dec 2026 · Export diagnostics</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
