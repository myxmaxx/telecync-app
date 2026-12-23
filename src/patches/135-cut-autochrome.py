"""135 · Autochrome is cut (the user, 24 Dec 2026: "Cut autochrome"): preset, both controls, help, shaders, starch and engine.
Its patches (129, 130) stay in the history. Saved looks that used it keep everything else. Works with or without 134.

usage: python3 135-cut-autochrome.py in.html out.html   (after 133 or 134)
"""
import re
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'expected {count} of: {old[:80]!r}, found {n}')
    s = s.replace(old, new)


def cut(a, b):
    """out goes everything from a up to b (b stays)"""
    global s
    if s.count(a) != 1:
        raise SystemExit(f'expected 1 of: {a[:80]!r}, found {s.count(a)}')
    i = s.index(a)
    s = s[:i] + s[s.index(b, i):]


# control rows, preset, group, defaults, help
swap("      ['aut',      'Autochrome',         0, 1,   0.01],\n      ['autg',     'Starch grain',       0, 1,   0.01],\n", "")
swap("    'Autochrome':  {aut:.7,autg:.5},\n", "")
swap(", 'Autochrome'],", "],")
s, n = re.subn(r'\baut:0,autg:[.\d]+,', '', s)
assert n == 1, n
s, n = re.subn(r'"autg?": "(?:[^"\\]|\\.)*", ', '', s)
assert n == 2, n
# shaders and the starch
cut("  // Autochrome. First the slow plate:", "  const fsDof = `")
# engine
swap("progAuT = mkProg(fsAuT); progAut = mkProg(fsAut); autFB = null; autTex = null; ", "")
swap("progChr, progAuT, progAut, progDofMix", "progChr, progDofMix")
s, n = re.subn(r"\n    UA[tu] = \{\};[^\n]*progAu[tT], n\)\);", "", s)
assert n == 2, n
cut("  let progAuT = null, progAut = null,", "  let progChrS = null")
cut("      if (!showOrig && (P.aut || 0) > 0) {\n        // Autochrome:", "      const vhOn = ")
s, n = re.subn(r" \+ '\|' \+ \(P\.autg? (?:\|\| 0|== null \? [.\d]+ : P\.autg?)\)", "", s)
assert n in (1, 2), n
swap("P.aut > 0 || ", "")
swap(" || (P.aut || 0) > 0 && (P.autg || 0) > 0 ?", " ?", 2)

# changelog, first in the list
i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>24 Dec 2026 · Autochrome is gone</b>. The Film preset and its two controls have been taken out. Looks you saved with it keep all their other settings.</li>\n" + s[i:]
left = re.findall(r"P\.autg?\b|fsAuT?\b|progAuT?\b|\bUA[tu]\b|\baut(?:FB|S|Tex|Px|Cur|W|H|T|Seed)\b", s)
if left:
    raise SystemExit('left over: ' + ', '.join(sorted(set(left))))
open(dst, 'w', encoding='utf-8').write(s)
