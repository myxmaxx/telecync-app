"""056 · The Preset drawer is now called Presets.

usage: python3 056-presets-name.py in.html out.html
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


swap('<span class="lbl">Preset</span>', '<span class="lbl">Presets</span>')
swap('      <li><b>7 Dec 2026 · Pro</b>.',
     '      <li><b>7 Dec 2026 · Presets</b>. The Preset drawer is now called Presets.</li>\n      <li><b>7 Dec 2026 · Pro</b>.')
open(dst, 'w', encoding='utf-8').write(s)
