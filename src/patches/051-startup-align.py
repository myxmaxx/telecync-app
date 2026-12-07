"""051 · Start-up screen lines up with Android's splash.

The user's screen recording showed the copy of the splash sitting about 46 screen pixels (17.5 dp) lower than
Android's own, though the same size, so the "24" dropped at the hand-over. Android centres its splash on the whole
screen; the installed app's page starts below the status bar, so its centre is lower by half the status bar. The copy
now moves up by half the difference between the screen's height and the page's ((innerHeight - screen.height) / 2,
kept between 0 and 40 px), which is the 17.5 dp measured on the user's phone.

usage: python3 051-startup-align.py in.html out.html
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


swap("<script>try { if (matchMedia('(display-mode: standalone)').matches || window.__forceBoot) document.getElementById('boot').hidden = false; } catch (e) {}</script>",
     "<script>try { if (matchMedia('(display-mode: standalone)').matches || window.__forceBoot) {\n"
     "  document.getElementById('boot').hidden = false;\n"
     "  // Android centres its splash on the whole screen; this page starts below the status bar\n"
     "  const dy = Math.max(-40, Math.min(0, (innerHeight - screen.height) / 2));\n"
     "  document.getElementById('bootBtn').style.top = dy + 'px';\n"
     "} } catch (e) {}</script>")
swap("#bootBtn{width:240px;", "#bootBtn{position:relative;width:240px;")
swap("      <li><b>7 Dec 2026 · Start-up screen</b>",
     "      <li><b>7 Dec 2026 · Start-up screen lined up</b>. The “24” no longer drops at the moment the app takes over from Android’s splash.</li>\n"
     "      <li><b>7 Dec 2026 · Start-up screen</b>")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
