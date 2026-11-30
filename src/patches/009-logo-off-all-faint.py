# Stage 13: logo off (and the start of the power-up) shows the lit bars at the same faint level as the unlit
# segments, like a switched-off display, instead of hiding them. python3 stage13.py in out
import sys
s = open(sys.argv[1]).read()
a, b = "p.style.opacity = '0'", "p.style.fillOpacity = '.11'"
c, d = "p.style.opacity = ''", "p.style.fillOpacity = ''"
assert s.count(a) == 2 and s.count(c) == 3, (s.count(a), s.count(c))
s = s.replace(a, b).replace(c, d)
open(sys.argv[2], 'w').write(s)
