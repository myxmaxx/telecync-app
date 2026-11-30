# Stage 12: the logo is 38.2% of the picture's width (golden ratio: picture ÷ φ²), following the picture as it resizes.
# python3 stage12.py in out
import sys
R = [
 ("#myPresets .note{grid-column:1/-1;margin:0}\n",
  "#myPresets .note{grid-column:1/-1;margin:0}\n"
  "h1.brand{flex:0 0 auto;line-height:0}h1.brand svg.segd{width:var(--logoW,auto);height:auto;display:block}\n"),
 ("  // logo power: off leaves only the faint unlit segments",
  "  // logo width: 38.2% of the picture's width\n"
  "  (() => { try { const st = document.getElementById('stage'), b = document.querySelector('h1.brand'); if (!st || !b) return;\n"
  "    const fit = () => { const w = st.getBoundingClientRect().width; if (w > 0) b.style.setProperty('--logoW', (w * 0.382).toFixed(1) + 'px'); };\n"
  "    fit(); new ResizeObserver(fit).observe(st); } catch (e) {} })();\n"
  "  // logo power: off leaves only the faint unlit segments"),
]
s = open(sys.argv[1]).read()
for a, b in R:
    assert s.count(a) == 1, a[:50]
    s = s.replace(a, b)
open(sys.argv[2], 'w').write(s)
