"""080 · Rayograph: the original trace of features is back.

079 made the trace about a third as strong, taking the grey band and hard edge on 7246 for a fault. They were her
haircut: a shaved side under a blunt fringe, bare scalp printing grey against the dark hair. The trace is back to
078's strength, so a face keeps what makes it hers; 079's depth split (Otsu) stays.

usage: python3 080-rayograph-trace.py in.html out.html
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


swap("    return o * clamp(1.0 + 0.06 * (0.5 - L), 0.97, 1.0); } // the print is steep at low light: keep the trace faint",
     "    return o * clamp(1.02 + 0.2 * (0.5 - L), 0.9, 1.0); } // the trace: darker parts (hair) stop more light than bare skin")
swap("      <li><b>15 Dec 2026 · Rayograph: close-ups</b>.",
     "      <li><b>15 Dec 2026 · Rayograph: the face comes back</b>. The faint trace of the face inside the shape is back to its first strength, so hair against bare skin, such as a fringe or a shaved side, prints as it did. The way the whole depth decides what lies on the paper stays.</li>\n"
     "      <li><b>15 Dec 2026 · Rayograph: close-ups</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
