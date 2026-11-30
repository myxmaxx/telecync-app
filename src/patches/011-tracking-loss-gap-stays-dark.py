# Patch 011: the gap a tracking loss leaves at the edge (the picture comes back shifted, usually to the right) was set
# to black early on, but veiling glare, auto exposure and highlight clip were added afterwards, so in a bright scene
# the gap turned into a white strip down the left. It's the screen's black: now only a little glare reaches it.
# python3 patch.py in out
import sys
A = "    if (clip > 0.0) col = min(col * (1.0 + clip * 0.45), vec3(1.0));\n"
B = A + "    if (tGap > 0.5) col *= 0.12;   // the gap a tracking loss leaves stays the screen's black, with only a trace of glare\n"
s = open(sys.argv[1]).read()
assert s.count(A) == 1
open(sys.argv[2], 'w').write(s.replace(A, B))
