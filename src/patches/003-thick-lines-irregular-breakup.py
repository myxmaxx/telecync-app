# Stage 7: a third of the lines thick and strong; irregular breakup. python3 stage7.py in.html out.html
import sys
R = [
 ("      const str = (hs < 0.25 ? 0.12 + 0.8 * hs : 0.4 + (hs - 0.25)) * (1 - 0.55 * age);\n",
  "      const fat = (h4 * 3.7) % 1 > 0.65;   // about 35% of lines: thick, near full white\n"
  "      const str = (fat ? 0.95 + 0.25 * hs : (hs < 0.25 ? 0.12 + 0.8 * hs : 0.4 + (hs - 0.25))) * (1 - 0.55 * age);\n"),
 ("(str > 0.8 ? 0.25 : 0)) * 255);   // strong lines a little thicker",
  "(fat ? 0.5 : 0)) * 255);   // the strong third is thicker"),
 ("        const rag = dvn(x / (3 + 5 * h4), L * 3.1 + cell * 7.7), gp = frac ? 0.42 : 0.2;\n"
  "        piece *= (rag < gp ? 0.08 : 1) * (0.6 + 0.55 * dhs(x, L + cell * 1.3));\n",
  "        // irregular: long unbroken runs, then stretches where gaps of every size appear (coarse and fine noise mixed)\n"
  "        const env = dvn(x / 45 + h1 * 9, L * 1.7 + cell * 3.3), rag = 0.6 * dvn(x / 13, L * 3.1 + cell * 7.7) + 0.4 * dvn(x / 2.5, L * 5.3 + cell * 2.9);\n"
  "        const gp = (frac ? 0.5 : 0.3) * dss(0.3, 0.6, env);\n"
  "        piece *= (rag < gp ? 0.06 : 1) * (0.62 + 0.5 * dhs(x, L + cell * 1.3));\n"),
 ("        if ((h4 * 3.7) % 1 > 0.5) put(L + stp + 1, x, a * 0.75, col, th);",
  "        if (fat) put(L + stp + 1, x, a * 0.9, col, th);"),
]
s = open(sys.argv[1]).read()
for a, b in R:
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
open(sys.argv[2], 'w').write(s)
