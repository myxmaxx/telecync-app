"""136 · Flood becomes Solid Metal Liquid (the user's name and picks: "Only want one preset", "use the original blue of the
flood preset", ref 7635, then C "bone, wide, light on the water", then "Go"; clip: solid-metal-liquid-bone.mp4).
The blue curtains and the person stay as they were. The orange is gone: the flood is black water with thin ripples of light,
and the metal is bone white, falling into black through deep blue on one side and rust on the other. All measured from 7635.
In glare the people model looks at a haze-reduced copy here too, as in Kasuritron. Keys are unchanged (flo, flh, flm, fls), so
looks saved with Flood open in the new colours.

usage: python3 136-solid-metal-liquid.py in.html out.html   (after 134; with or without 135)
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


# names and help
swap("      ['flo',      'Flood look',         0, 1,   0.01],\n", "      ['flo',      'Liquid look',        0, 1,   0.01],\n")
swap("    'Flood':       {flo", "    'Solid Metal Liquid': {flo")
s, n = re.subn(r"'Chronophotography', 'Flood',", "'Chronophotography', 'Solid Metal Liquid',", s)
assert n == 1, n
H = {
    'flo': 'The whole Solid Metal Liquid look: the room\u2019s light hangs in blue curtains, black water climbs from the bottom of every shot and catches the light in thin ripples, and clothes turn to liquid metal, bone white with edges of deep blue and rust. <b>Faces, hair and skin are never turned to metal. Best with one person, seen from the waist up or further away. Tells clothes from skin and hair with a small model of its own (about 17 MB the first time, then offline, on your device).</b>',
    'flh': 'With Solid Metal Liquid: how high the black water climbs. <b>At 60 it stops just under the shoulders; above that it goes over the head, and at 100 it swallows the picture.</b>',
    'flm': 'With Solid Metal Liquid: how much of the clothing turns to liquid metal. At 0 the clothes stay cloth, sunk in the blue dark.',
    'fls': 'With Solid Metal Liquid: how strongly the music pushes the water up. Bass counts most. At 0 it rises by itself.',
}
for k, v in H.items():
    s, n = re.subn('"%s": "(?:[^"\\\\]|\\\\.)*"' % k, lambda m: '"%s": "%s"' % (k, v), s)
    assert n == 1, (k, n)
swap("small model as Flood (about", "small model as Solid Metal Liquid (about")
swap("Only when you use Flood or Kasuritron:", "Only when you use Solid Metal Liquid or Kasuritron:")

# the water, from the curtain's blue down to ink; and the metal's colours: x how bright, r which side (0 blue, 1 rust)
s, n = re.subn(r'vec3 heat\(float v\)\{[^\n]*\n', lambda m: """vec3 heat(float v){ vec3 c = vec3(44.0, 56.0, 80.0) / 255.0; c = st(c, 24.0, 40.0, 54.0, 0.00, 0.22, v); c = st(c, 13.0, 24.0, 32.0, 0.22, 0.42, v); c = st(c, 11.0, 14.0, 16.0, 0.42, 0.60, v); c = st(c, 11.0, 11.0, 11.0, 0.60, 0.78, v); c = st(c, 10.0, 10.0, 10.0, 0.78, 1.00, v); return c; }
""" + """
  vec3 glass(float x, float r){ vec3 a = vec3(10.0, 10.0, 11.0), b = a;
    a = mix(a, vec3(9.0, 31.0, 40.0), ss(0.0, 0.14, x)); a = mix(a, vec3(13.0, 60.0, 78.0), ss(0.14, 0.32, x)); a = mix(a, vec3(46.0, 96.0, 110.0), ss(0.32, 0.50, x)); a = mix(a, vec3(124.0, 146.0, 148.0), ss(0.50, 0.66, x)); a = mix(a, vec3(216.0, 194.0, 181.0), ss(0.66, 0.84, x));
    b = mix(b, vec3(41.0, 25.0, 16.0), ss(0.0, 0.14, x)); b = mix(b, vec3(74.0, 42.0, 20.0), ss(0.14, 0.32, x)); b = mix(b, vec3(118.0, 72.0, 32.0), ss(0.32, 0.50, x)); b = mix(b, vec3(176.0, 126.0, 80.0), ss(0.50, 0.66, x)); b = mix(b, vec3(216.0, 194.0, 181.0), ss(0.66, 0.84, x));
    return mix(a, b, r) / 255.0; }
""".lstrip('\n'), s)
assert n == 1, n
swap('o = mix(o, vec3(222.0, 132.0, 34.0) / 255.0, clamp(wm * fg * 0.92, 0.0, 1.0));',
     'float gx = ss(0.20, 0.92, 0.5 + 0.5 * cos(ph)) * (0.18 + 0.82 * lit), gr0 = ss(0.05, 0.45, sin(ph)) * ss(0.05, 0.45, sin(1.7 * u.x - 1.2 * u.y + 0.25 * t + 1.3 * z)); gx = mix(gx, ss(0.30, 0.74, gx), 0.80); o = mix(o, glass(gx, gr0 * 0.9), wm);')
# no light from below any more; only a breath of blue above the surface
swap('o = mix(o, vec3(1.0, 0.588, 0.118) * clamp(0.35 + 0.9 * v, 0.0, 1.1), k); o += vec3(0.30, 0.12, 0.01)', 'o += vec3(0.0, 0.015, 0.025)')
# the curtains' light on the water: broken by ripples, close together near the surface, dimmer with depth and beside people
swap('o = mix(o, heat(h), hk);', 'o = mix(o, heat(h), hk);'
     ' float d1 = max(dp, 0.0), fl = max(0.0, mix(d1, q.y - top + 0.05, 0.78)), yy = 9.0 * log(1.0 + 16.0 * fl), w1 = nz(vec2(X * 3.1 + 0.25 * sin(t * 0.5), yy * 1.45 - t * 1.1)), w2 = nz(vec2(X * 7.3 + 9.0, yy * 3.3 + t * 1.5)); float rx = clamp(q.x + (0.045 * w1 + 0.018 * w2) * (0.5 + 1.6 * d1), 0.0, 1.0), rl = texture2D(cu, vec2(rx, clamp(lev - 0.08 - 0.7 * d1, 0.0, 1.0))).r; float near = texture2D(cu, q).g, wv = 0.62 * w1 + 0.38 * w2, gw = ss(0.62, 1.30, 0.80 * rl + 0.62 * wv + 0.10 * beat) * ss(0.015, 0.07, dp) * mix(1.0, 0.34, ss(0.02, 0.45, d1)) * (1.0 - 0.55 * ss(0.05, 0.5, near)); gw = min(gw, 0.86); o = mix(o, glass(clamp(gw, 0.0, 1.0), ss(0.25, 0.8, w2) * ss(0.1, 0.6, w1)), hk * ss(0.0, 0.10, gw));')
swap('vec3(0.843, 0.463, 0.157)', 'vec3(0.12, 0.16, 0.19)')
# glare: the haze-reduced copy for this look as well
swap("const alone = (P.bld || 0) > 0 && !((P.flo || 0) > 0), su", "const alone = true, su")

# changelog, first in the list
i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>24 Dec 2026 · Solid Metal Liquid</b>. Flood has a new name and new colours. The blue curtains stay; the orange is gone. Black water climbs instead, catching the light in thin ripples, and clothes turn to bone-white metal with edges of deep blue and rust. Against the sun, faces keep their outline better. The controls are the same, and looks you saved with Flood open in the new colours.</li>\n" + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
