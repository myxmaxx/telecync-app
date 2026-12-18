"""119 · Caravaggio: no second jaw, warm shadows.
7447 / 7448-9 (118 in the WIP): with the lamp high, a second, fainter jawline under the chin, pale wisps and a
grey-green, muddy lower face. The user: "Got something to do with moving the lamp up and down."
Cause: since 118 the rounded head alone shapes the light; the higher the lamp, the more its lower half faces away and
darkens, and just under the chin (its edge) the darkening stopped and the light came back: a second jaw. Skin that dark
also lost its warmth. Mock chin-fix.jpg (Light height 1 and 0.5). The user: "Go".
- The rounded head's shade carries on down past the chin onto the neck (its reach is measured sideways only below
  its middle), so there is no edge under the chin.
- Shadows on her stay warm: brown, not grey-green.

usage: python3 119-chin-and-warm-shadows.py in.html out.html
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


swap("      sh *= mix(1.0, hl / 0.95, (1.0 - smoothstep(1.0, 2.0, hr)) * (1.0 - DEPW));\n",
     "      // (below its middle the shade reaches straight down onto the neck: no edge, no second jaw under the chin)\n"
     "      sh *= mix(1.0, hl / 0.95, (1.0 - smoothstep(1.0, 2.0, length(vec2(hp.x, min(hp.y, 0.0))))) * (1.0 - DEPW));\n")
swap("    vec3 col = alb * sh * km * (1.0 - melt) * expo * tint;\n",
     "    vec3 col = alb * sh * km * (1.0 - melt) * expo * tint;\n"
     "    // shadows on her stay warm (Caravaggio's half-tones are brown, not grey-green)\n"
     "    col *= mix(vec3(1.0), vec3(1.12, 0.98, 0.84), (1.0 - smoothstep(0.15, 0.75, lit)) * keep);\n")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: her own face</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: no second jaw</b>. With the lamp high, a faint second jawline showed under "
     "her chin and the lower face went grey-green. The shade now carries on down onto the neck, and her shadows stay "
     "warm brown.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: her own face</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
