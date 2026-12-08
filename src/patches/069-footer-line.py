"""069 · Footer: the line above Changelog · Log · Privacy runs the full width.

- On desktop the line was a fixed 720 px (left over from the old changelog), so it stopped partway: past the end of
  the picture's scrub line but short of the panel's edge. It now runs the full width of the layout, one clean divider
  under everything. The drawers already have no line of their own; their text keeps a comfortable reading width.
  On the phone (one column) nothing changes.

usage: python3 069-footer-line.py in.html out.html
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


swap("#fbar{display:flex;flex-wrap:wrap;gap:8px;margin-top:40px;padding-top:14px;border-top:1px solid var(--line);max-width:720px}",
     "#fbar{display:flex;flex-wrap:wrap;gap:8px;margin-top:40px;padding-top:14px;border-top:1px solid var(--line)}")
swap('      <li><b>8 Dec 2026 · Hold to compare, fixed</b>.',
     '      <li><b>8 Dec 2026 · Footer line</b>. On a computer, the line above Changelog · Log · Privacy now runs the full width instead of stopping partway.</li>\n      <li><b>8 Dec 2026 · Hold to compare, fixed</b>.')
open(dst, 'w', encoding='utf-8').write(s)
