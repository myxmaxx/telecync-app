"""130 · Autochrome: pale skies, strong clothes.
The user, on refs 7565, 7564, 7560, 7563: "the strong colours of the clothes but the paleness of the sky. Maybe
background as well." Measured (Lab chroma): skies 2-5, bright walls and water 5-7, hills 6, sea and sand 10-11; clothes,
all in darker tones, 11-41. By lightness: median 7-13 at L 25-40, 3-9 above L 70. So colour now fades as the plate gets
brighter (all three starches let light through there) and is a little fuller in the darker tones; warm bright things (skin, sand)
keep more than skies. A saturated blue sky first went dark violet: bright blue light now over-exposes the plate, as it
did (the emulsion was over-sensitive to blue), so it burns out pale while dark blue cloth stays blue.

usage: python3 130-autochrome-pale-lights.py in.html out.html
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


swap("  void main(){\n    vec2 q = vec2(uv.x, 1.0 - uv.y), d = px * 0.75;\n",
     "  float BR(vec2 q){ q = clamp(q, 0.01, 0.99); vec3 c = lin(texture2D(lowT, vec2(q.x, 1.0 - q.y)).rgb); return c.b - c.r; }   // how blue it is around here\n"
     "  void main(){\n    vec2 q = vec2(uv.x, 1.0 - uv.y), d = px * 0.75;\n")
swap("    float Y = max(dot(L, LW), 1e-4);\n",
     "    // the emulsion was over-sensitive to blue light, so a blue sky burned out pale; dark blue cloth gives back too\n"
     "    // little light for that and stays blue\n"
     "    // (judged on the small soft copy around the point, so a compressed sky doesn't break into blocks or fringes)\n"
     "    float sky = max(max(BR(q), 0.8 * (L.b - L.r)), max(max(BR(q + g1), BR(q - g1)), max(BR(q + vec2(g1.x, -g1.y)), BR(q + vec2(-g1.x, g1.y)))));\n"
     "    L += vec3(0.73, 0.72, 0.48) * L.b * smoothstep(0.14, 0.42, sky) * smoothstep(0.0, 0.10, L.b - L.r);\n"
     "    float Y = max(dot(L, LW), 1e-4);\n")
swap("    float m = clamp((T - 0.35) / 0.45, 0.0, 1.0) * 0.35; L = max(mix(L, vec3(T), m), 0.0);\n",
     "    // the brighter the plate, the paler the colour: skies, walls and water go nearly grey, darker clothes stay full\n"
     "    float pale = smoothstep(0.10, 0.52, T);\n"
     "    L = max(T + (L - T) * mix(1.12, mix(0.60, 0.32, cool), pale), 0.0);\n")
swap("      <li><b>22 Dec 2026 · Autochrome</b>.",
     "      <li><b>22 Dec 2026 · Autochrome: pale skies</b>. As on the real plates, colour now fades where the picture is bright, so skies, walls and water go pale while clothes and other darker things keep their full, strong colour.</li>\n"
     "      <li><b>22 Dec 2026 · Autochrome</b>.")

open(dst, 'w', encoding='utf-8').write(s)
