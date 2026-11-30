# Tuning of the dropout-line generator to match the reference measurements. Applied to dl.js (sim) and the WIP.
import sys
R = [
 # about half the lines spill into the next TV line, as the reference's do
 ("        put(L + stp, x, a, col, th);\n", "        put(L + stp, x, a, col, th);\n        if ((h4 * 3.7) % 1 > 0.5) put(L + stp + 1, x, a * 0.75, col, th);\n"),
 # the worn start is heaviest in the first seconds and eases off (same total)
 ("if (vt < t1) extra = ts * 4 * wv;", "if (vt < t1) extra = ts * 4 * wv * (1.35 - 0.7 * vt / t1);"),
 # finer texture across the line, so it can break up into ragged dashes
 ("const DLW = 128,", "const DLW = 384,"),
 ("""        const m = Math.min(1, Math.max(0, u / ln)) * 2 - 1;""",
  """        // ragged: short gaps every few pixels and a grainy brightness along the line
        const rag = dvn(x / (3 + 5 * h4), L * 3.1 + cell * 7.7), gp = frac ? 0.42 : 0.2;
        piece *= (rag < gp ? 0.08 : 1) * (0.6 + 0.55 * dhs(x, L + cell * 1.3));
        const m = Math.min(1, Math.max(0, u / ln)) * 2 - 1;"""),
 # after the clear point: bursts about every 15 s, 1–6 s long, up to start strength, over a faint trickle
 ("""      else { const cl = Math.floor(vt / 0.7), f = vt / 0.7 - cl;
        base = (dhs(cl, 3.3) >= 0.8 ? 1 : 0) * dss(0, 0.15, f) * (1 - dss(0.55, 1, f)) * (0.3 + 1.4 * dhs(cl, 8.1)); }""",
  """      else { const cl = Math.floor(vt / 1.6), f = vt / 1.6 - cl, run = 0;
        let b = 0;   // a burst starts in about one 1.6 s cell in seven and lasts 1–3 cells, mostly 1
        for (let k = 0; k < 3; k++) { const c0 = cl - k; if (dhs(c0, 3.3) >= 0.86 && k < 1 + Math.floor(Math.pow(dhs(c0, 5.9), 2) * 3)) {
          const len = 1 + Math.floor(Math.pow(dhs(c0, 5.9), 2) * 3), u = (k + f) / len; b = Math.max(b, dss(0, 0.12, u) * (1 - dss(0.6, 1, u)) * (0.6 + 3.4 * dhs(c0, 8.1))); } }
        base = 0.2 + b; extra = ts * b * 0.5; }"""),
 # most lines broken up, with more of each line missing
 ("const frac = h3 > 0.65,", "const frac = h3 > 0.22,"),
 ("piece = (dhs(pi, L + cell * 3) >= 0.32 + 0.25 * h4 ? 1 : 0)", "piece = (dhs(pi, L + cell * 3) >= 0.45 + 0.25 * h4 ? 1 : 0)"),
 # a share of short scraps, and spread wider across the picture
 ("const long = h2 > 0.92, ln = long ? 0.82 + 0.14 * ((h2 * 13.7) % 1) : 0.28 + 0.52 * (h2 / 0.92);",
  "const long = h2 > 0.84, scrap = h2 < 0.3, ln = long ? 0.82 + 0.15 * ((h2 * 13.7) % 1) : scrap ? 0.04 + 0.11 * ((h2 * 17.3) % 1) : 0.2 + 0.6 * ((h2 - 0.3) / 0.54);"),
 ("const x0 = Math.min(Math.max(0.5 + (h1 - 0.5) * 0.28 - ln / 2, 0.03), 0.97 - ln);",
  "const x0 = Math.min(Math.max(0.5 + (h1 - 0.5) * (scrap ? 0.85 : 0.65) - ln / 2, 0.02), 0.98 - ln);"),
]
src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()
for a, b in R:
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
open(dst, 'w').write(s)
