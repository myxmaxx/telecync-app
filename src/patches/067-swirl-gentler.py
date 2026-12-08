"""067 · Swirl: gentler, true to the Super-Takumar.

- From the user's grapes shot on the lens (an ordinary day): the background is smooth and creamy; the only trace of
  swirl is a faint lean and a slight doubling on lines near the edges. The fern shot was the lens at its most
  extreme. Swirl now follows the square of the slider, so about 50 is the grapes (a quarter of 066's strength: a
  whisper) and 100 is the fern (as 066 at 100).
- Help text for Bokeh and Swirl now leads with what the lens mostly does: a smooth, creamy background.
- Outlines now only on bright points that stand out from their surroundings (and aren't blown out), so ordinary
  foliage stays creamy.

usage: python3 067-swirl-gentler.py in.html out.html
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


swap("      amt = amtU * (1.0 + 0.5 * sw * rq * rq); c0 = coc(d0);",
     "      float se = sw * sw;   // gentle through the middle of the slider: about 50 is a whisper, 100 the lens at its most\n      amt = amtU * (1.0 + 0.4 * se * rq * rq); c0 = coc(d0);")
swap("        vec2 os = rd * (dot(o, rd) * (1.0 - 0.3 * sw * rq)) + tg * (dot(o, tg) * (1.0 + 0.35 * sw * rq));",
     "        vec2 os = rd * (dot(o, rd) * (1.0 - 0.3 * se * rq)) + tg * (dot(o, tg) * (1.0 + 0.35 * se * rq));")
swap('''        float lp = dot(c, vec3(0.2126, 0.7152, 0.0722));
        float rim = 1.0 + (0.4 + 2.0 * sw * (1.0 - smoothstep(0.9, 0.99, lp))) * smoothstep(mix(0.72, 0.6, sw), 1.0, u);''', '''        // only on bright points that stand out from their surroundings (the soft copy, stored flipped), so foliage stays
        // creamy
        float lp = dot(c, vec3(0.2126, 0.7152, 0.0722)), so = 0.0;
        if (se > 0.0 && lp > 0.45) so = smoothstep(0.06, 0.25, lp - dot(texture2D(low, vec2(p.x, 1.0 - p.y)).rgb, vec3(0.2126, 0.7152, 0.0722)));
        float rim = 1.0 + (0.4 + 2.0 * se * so * (1.0 - smoothstep(0.9, 0.99, lp))) * smoothstep(mix(0.72, 0.6, se), 1.0, u);''')
swap('''"tswl": "With Depth of field and Bokeh: the blurred background seems to spin round the picture. Out-of-focus discs lean into ovals along circles round the middle, the corners blur a little more, and discs that aren't blown out get bright outlines. <b>About 50 is a Super-Takumar wide open on film; 100 is a strong, dizzy spin.</b>"''',
     '''"tswl": "With Depth of field and Bokeh: the creamy background leans gently round the picture, as on a Super-Takumar wide open. Towards the edges, out-of-focus shapes stretch a little along circles round the middle and lines pick up a faint doubled edge; bright points that stand out get soft outlines. <b>About 50 is the lens on an ordinary day, a whisper; 100 is the lens at its most swirly.</b>"''')
swap('"tbok": "With Depth of field: small bright points in the blur, such as lights, sparkles on water or sun through leaves, become soft discs with brighter rims, squashed into cat\'s eyes towards the edges. <b>After a Super-Takumar 50mm f/1.4 wide open.</b> Needs bright points behind the subject; on a plain background it changes little."',
     '"tbok": "With Depth of field: the background falls away smooth and creamy, the way an old fast lens draws it wide open. Bright points behind the subject, such as lights, sparkles on water or sun through leaves, become soft glowing discs, and a big bright light hazes the picture round it. <b>Matched to a real Super-Takumar 50mm f/1.4.</b>"')
swap('      <li><b>8 Dec 2026 · Swirl</b>.',
     '      <li><b>8 Dec 2026 · Swirl, gentler</b>. Bokeh and Swirl are now described as what they mostly are: a smooth, creamy background. Swirl is true to the Super-Takumar: about 50 is a faint lean in a smooth, creamy background, as on an ordinary day with the lens; 100 is the lens at its most swirly. Outlines only on bright points that stand out, so foliage stays creamy.</li>\n      <li><b>8 Dec 2026 · Swirl</b>.')
open(dst, 'w', encoding='utf-8').write(s)
