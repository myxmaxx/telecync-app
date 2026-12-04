"""030 · 3G: renamed, Pixel residue, and a coarser Phone sensor.

- The 3GP preset is now called 3G.
- Breakup is now called Pixel residue: what it leaves is residue of the old picture, caught specks and blocks
  that have not caught up.
- Phone sensor: what 100 gave is now the 70 in the preset (about 115 sensor pixels across, 30% more noise);
  100 goes 30% further again (about 88 across). Tone, colour and exposure are unchanged.

usage: python3 030-3g-pixel-residue-coarser.py in.html out.html
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} of {old[:70]!r}, found {n}')
    s = s.replace(old, new)


# names
swap("      ['pbrk',     'Breakup',            0, 1,   0.01],\n", "      ['pbrk',     'Pixel residue',      0, 1,   0.01],\n")
swap("    '3GP':         {", "    '3G':          {")
swap("    Lossy: ['3GP'],", "    Lossy: ['3G'],")
swap("    // early camera phone (mid-2000s 3GP video)", "    // early camera phone (mid-2000s 3G phone video)")

# coarser sensor: the slider reaches the sensor size and noise 1/0.7 further than before
swap("    float phX = phone <= 1.0 ? mix(accRes.x, 150.0, phone) : 150.0 / (1.0 + 0.7 * (phone - 1.0));",
     "    // 70 on the slider now gives what 100 did (about 115 across); 100 is about 88\n"
     "    float phE = phone / 0.7;\n"
     "    float phX = phE <= 1.0 ? mix(accRes.x, 150.0, phE) : 150.0 / (1.0 + 0.7 * (phE - 1.0));")
swap("      a += (nz - 0.5) * 0.15 * (1.0 + 0.7 * max(0.0, phone - 1.0)) * (1.0 - y);",
     "      a += (nz - 0.5) * 0.15 * (1.0 + 0.7 * max(0.0, phE - 1.0)) * (1.0 - y);")

swap("      <li><b>4 Dec 2026 · Phone exposure</b>",
     "      <li><b>4 Dec 2026 · 3G and Pixel residue</b>. The 3GP preset is now called <b>3G</b>, and Breakup is now "
     "<b>Pixel residue</b>. Phone sensor is coarser: 70 now gives what 100 did (a rougher, noisier sensor), and 100 goes "
     "30% further again.</li>\n"
     "      <li><b>4 Dec 2026 · Phone exposure</b>")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
