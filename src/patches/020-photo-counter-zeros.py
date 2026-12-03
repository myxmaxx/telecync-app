"""020: with a photo loaded, the counter reads all zeros.

A photo has no time, so the counter showed the same dashes as an empty player. It now reads 00:00 / 00:00:
something is loaded, it just doesn't run. Same width as the dashes, so the box doesn't move.

Run as: python3 020-photo-counter-zeros.py wip.html wip.html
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


swap("      showTrim();\n      segSet($('time'), '--:-- / --:--', 'time', 16);\n",
     "      showTrim();\n      segSet($('time'), '00:00 / 00:00', 'time', 16); // a photo: loaded, but it doesn't run\n")

anchor = "      <li><b>3 Dec 2026 · Counter before loading</b>"
swap(anchor,
     "      <li><b>3 Dec 2026 · Photo counter</b>. With a photo loaded, the counter reads 00:00 / 00:00 rather than "
     "the dashes of an empty player.</li>\n" + anchor)

open(dst, 'w', encoding='utf-8').write(html)
print('020 applied')
