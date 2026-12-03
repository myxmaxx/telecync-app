"""019: the counter shows dashes before anything is loaded.

The time counter only drew its digits once a clip or photo was loaded; before that it was a small empty box.
It now shows --:-- / --:-- from the start, like a display that is on and waiting.

Run as: python3 019-counter-before-load.py wip.html wip.html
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


swap("  [...$('crops').children].forEach(b => b.classList.toggle('on', b.dataset.v === crop.ar));\n  cropExtras();\n\n",
     "  [...$('crops').children].forEach(b => b.classList.toggle('on', b.dataset.v === crop.ar));\n  cropExtras();\n"
     "  // the counter shows dashes before anything is loaded, rather than an empty box\n"
     "  segSet($('time'), '--:-- / --:--', 'time', 16);\n\n")

anchor = "      <li><b>2 Dec 2026 · Crop first, Pattern in Phosphor</b>"
swap(anchor,
     "      <li><b>3 Dec 2026 · Counter before loading</b>. With nothing loaded, the time counter now shows "
     "--:-- / --:-- instead of a small empty box.</li>\n" + anchor)

open(dst, 'w', encoding='utf-8').write(html)
print('019 applied')
