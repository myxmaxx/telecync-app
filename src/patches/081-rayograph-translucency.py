"""081 · Rayograph: Translucency (Film tab).

How much of the face shows through the printed shape. 0: smooth and solid, almost evenly cream (as 079 looked);
0.5 (the default): the trace as 078/080, where hair against bare skin shows; 1: much more see-through, bright skin
lets light through and the face is mapped out in greys, like an X-ray. Edges, softness and the depth split are
untouched. Strength a = 2t up to 0.5, then 1 + 4(t - 0.5) (so 1 at the default, 3 at full):
stop = shape * clamp(1 + 0.02a + 0.2a(0.5 - L), 1 - 0.1a, 1).

usage: python3 081-rayograph-translucency.py in.html out.html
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


swap("      ['ray',      'Rayograph',          0, 1,   0.01],\n",
     "      ['ray',      'Rayograph',          0, 1,   0.01],\n      ['rayt',     'Translucency',       0, 1,   0.01],\n")
swap("memdj:0,ray:0,", "memdj:0,ray:0,rayt:.5,")
swap("    'Rayograph':   {ray:1,grain:.06,gsize:.3},", "    'Rayograph':   {ray:1,rayt:.5,grain:.06,gsize:.3},")
swap('"ray": "', '"rayt": "With Rayograph: how much of the face shows through the printed shape. At 0 it is smooth and solid; in the middle hair and bare skin show faintly, as before; at full the face is mapped out in greys, like an X-ray.", "ray": "')
swap("  uniform float foc, asp, hasDep, amt, thr;", "  uniform float foc, asp, hasDep, amt, thr, tra;")
swap("    return o * clamp(1.02 + 0.2 * (0.5 - L), 0.9, 1.0); } // the trace: darker parts (hair) stop more light than bare skin",
     "    return o * clamp(1.0 + 0.02 * tra + 0.2 * tra * (0.5 - L), 1.0 - 0.1 * tra, 1.0); } // the trace (Translucency): darker parts (hair) stop more light than bare skin")
swap("    URy = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr']", "    URy = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr','tra']")
swap("        gl.uniform1f(URy.foc, foc); gl.uniform1f(URy.thr, thr);",
     "        gl.uniform1f(URy.foc, foc); gl.uniform1f(URy.thr, thr);\n"
     "        const rt = P.rayt == null ? 0.5 : P.rayt; gl.uniform1f(URy.tra, rt <= 0.5 ? rt * 2 : 1 + (rt - 0.5) * 4);")
swap("+ '|' + (P.tbok || 0) + '|' + (P.tswl || 0) + '|' + (P.ray || 0);", "+ '|' + (P.tbok || 0) + '|' + (P.tswl || 0) + '|' + (P.ray || 0) + '|' + (P.rayt || 0);")
swap("      <li><b>15 Dec 2026 · Rayograph: the face comes back</b>.",
     "      <li><b>15 Dec 2026 · Rayograph: Translucency</b>. A new Film control beside Rayograph: how much of the face shows through the printed shape. At 0 it is smooth and solid, in the middle (where it starts) hair and bare skin show faintly as before, and at full the face is mapped out in greys, like an X-ray.</li>\n"
     "      <li><b>15 Dec 2026 · Rayograph: the face comes back</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
