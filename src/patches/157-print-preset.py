r"""157 · 2383, a preset for Print (2383) (the user, 30 Dec 2026: "I'm thinking 2383 should have a preset", then "Just push").
A clean cinema print: Print at full, exposure a little open (.65: at .5 dark clips sank and faces came out darker), light fine grain under the print, a faint halation. Beside Bourgeois in Film.
One script for both apps: works with or without 156. usage: 157-print-preset.py in.html out.html"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100]); s = s.replace(a, b)
swap("    'Bourgeois':   {rich:1,fhal:.12,grain:.12,gsize:.25},\n",
     "    'Bourgeois':   {rich:1,fhal:.12,grain:.12,gsize:.25},\n"
     "    // 2383: a clean cinema print, Vision3 250D negative on 2383 print stock; no damage, no other grade\n"
     "    '2383':        {prt:1,prte:.65,fhal:.1,grain:.12,gsize:.2},\n")
swap("'Art Film', 'Bourgeois', 'Tintype'", "'Art Film', 'Bourgeois', '2383', 'Tintype'")
i = s.index('<details id="changelog">'); j = s.index('      <li><b>', i)
s = s[:j] + "      <li><b>30 Dec 2026 · 2383</b> (Film). <b>Print (2383)</b> now has its own preset, next to Bourgeois: the picture as if shot on cinema negative and printed on 2383, the stock most cinema films were shown on, with light, fine grain and a faint glow round bright lights. No scratches or flicker. <b>Print exposure</b> (Film tab) makes it darker and richer, or lighter.</li>\n" + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
