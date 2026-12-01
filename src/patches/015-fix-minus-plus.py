"""015: fix − and + in Adjust.

Each control's − and + were found as the first two round buttons in its row. Since the help buttons ("?",
30 Nov) share the round-button style, on every control with a help text "?" was taken for −, − acted as +,
and + did nothing. The help button is now left out when − and + are looked up.

Run as: python3 015-fix-minus-plus.py wip.html wip.html
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global html
    found = html.count(old)
    if found != count:
        raise SystemExit(f'expected {count} match(es), found {found}: {old[:90]!r}')
    html = html.replace(old, new)


swap("const [minus, plus] = d.querySelectorAll('.pm:not(.zb)'), inp = d.querySelector('input');",
     "const [minus, plus] = d.querySelectorAll('.pm:not(.zb):not(.hq)'), inp = d.querySelector('input'); "
     "// not the help button, which shares the style")

anchor = "      <li><b>1 Dec 2026 · Tintype</b>"
swap(anchor,
     "      <li><b>1 Dec 2026 · Fix: − and + in Adjust</b>. Since the help buttons arrived, − raised a setting and "
     "+ did nothing on every control with a help text, because the \"?\" button was taken for −. Both work again."
     "</li>\n" + anchor)

open(dst, 'w', encoding='utf-8').write(html)
print('015 applied')
