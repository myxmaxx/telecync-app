r"""159 · The preset 2383 is called Print 2383 (the user, 30 Dec 2026: "keep the name as Print 2383"). The slider stays Print (2383).
One script for both apps, any time after 157. usage: 159-print-2383-name.py in.html out.html"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100]); s = s.replace(a, b)
swap("    '2383':        {prt:1,", "    'Print 2383':  {prt:1,")
swap("'Bourgeois', '2383', 'Tintype'", "'Bourgeois', 'Print 2383', 'Tintype'")
swap("    // 2383: a clean cinema print,", "    // Print 2383: a clean cinema print,")
swap("<b>30 Dec 2026 · 2383</b> (Film).", "<b>30 Dec 2026 · Print 2383</b> (Film).")
open(sys.argv[2], 'w', encoding='utf-8').write(s)
