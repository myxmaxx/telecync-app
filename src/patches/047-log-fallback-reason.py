"""047 · Log the reason the fast export gave up, the moment it gives up.

The first phone log showed the fast export giving up at once ("start" and "Recording…" in the same second), but the
reason only reached the screen when the real-time recording finished, and that recording was cancelled. Now the
reason goes into the log straight away, with the error's name and where it was thrown when there is one.

usage: python3 047-log-fallback-reason.py in.html out.html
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


swap("      wcWhy = (started ? 'stopped: ' : 'didn’t start: ') + (e && e.message || e);",
     "      wcWhy = (started ? 'stopped: ' : 'didn’t start: ') + (e && e.name && e.name !== 'Error' ? e.name + ': ' : '') + (e && e.message || e)\n"
     "        + (e && e.stack ? ' @ ' + String(e.stack).split('\\n').slice(1, 3).map(l => l.trim().replace(/https?:\\/\\/[^ )]*\\//g, '')).join(' < ') : '');")
swap("    try { MB = MB || await import(MB_URL); } catch (e) { wcWhy = 'Mediabunny didn’t load'; return false; }",
     "    try { MB = MB || await import(MB_URL); } catch (e) { wcWhy = 'Mediabunny didn’t load (' + (e && e.message || e) + ')'; return false; }")
swap("    if (await wcExport()) return;\n",
     "    if (await wcExport()) return;\n"
     "    TCL.add('export', 'fast export gave up: ' + (wcWhy || 'no reason recorded') + ' · switching to real-time recording');\n")
swap("      <li><b>7 Dec 2026 · Log</b>",
     "      <li><b>7 Dec 2026 · Log: fast export reason</b>. When the fast export gives up, the Log now records why straight away, with where the error came from.</li>\n"
     "      <li><b>7 Dec 2026 · Log</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
