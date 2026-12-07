"""052 · Start-up screen alignment, corrected.

051 moved the copy up by half of (screen height - page height). On the user's phone that overshot: the gap between
screen and page includes the navigation bar at the bottom as well as the status bar at the top, and only the status
bar pushes the page's centre down. The earlier recording measured the true difference directly: 46 screen pixels at
2.625 pixels per dp, so 17.5 px up. The copy now moves up by exactly that, never by more than that gap allows.

The changelog title changes too, so the start-up check sees this as an update.

usage: python3 052-startup-align-fix.py in.html out.html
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


swap("  // Android centres its splash on the whole screen; this page starts below the status bar\n"
     "  const dy = Math.max(-40, Math.min(0, (innerHeight - screen.height) / 2));\n",
     "  // Android centres its splash on the whole screen; this page starts below the status bar. 17.5 px up, measured\n"
     "  // from a screen recording of the user's phone (the screen-minus-page gap also counts the navigation bar)\n"
     "  const dy = -Math.min(17.5, Math.max(0, (screen.height - innerHeight) / 2));\n")
swap("      <li><b>7 Dec 2026 · Start-up screen lined up</b>. The “24” no longer drops at the moment the app takes over from Android’s splash.</li>",
     "      <li><b>7 Dec 2026 · Start-up screen lined up again</b>. The “24” stays still at the moment the app takes over from Android’s splash (the first try moved it too high).</li>")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
