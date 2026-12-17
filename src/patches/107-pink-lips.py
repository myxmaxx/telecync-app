"""107 · Caravaggio: lips keep their colour.
The user, after 7403 ("uncanny valley"): of the causes discussed, the user picked "Pink": her pink lips turned a
purplish brown in every Caravaggio version. Measured on 7350 at 7.3 s (your settings): lips 212 -> 111 in brightness
while the skin stayed level, and their blue (what makes pink pink) cut.
- The footage's own form (light against its surroundings, shadows deepened) is now judged by each point's strongest
  colour channel instead of its luma: a red or pink surface (lips, a red dress) is not darker in light, only in colour,
  so it is no longer deepened as if in shadow. Real shade lowers every channel and still counts.
- The warm varnish (blue down 10%) leaves pinks and magentas alone (hue 345 +- 50, saturation over 0.15-0.3).
Mocked on 7350 at 7.3 s: lips/skin red 0.88 (original 0.95, 106 0.69), blue/green 1.06 (original 1.08, 106 0.98).
The user: go (WIP and app).

usage: python3 107-pink-lips.py in.html out.html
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


# light and shade by the strongest channel (colour is not shade)
swap("  float LL(vec2 q){ return dot(texture2D(lowT, vec2(q.x, 1.0 - q.y)).rgb, vec3(0.299, 0.587, 0.114)); }   // the small soft copy (stored flipped)",
     "  float LL(vec2 q){ return dot(texture2D(lowT, vec2(q.x, 1.0 - q.y)).rgb, vec3(0.299, 0.587, 0.114)); }   // the small soft copy (stored flipped)\n"
     "  // light and shade without colour: the strongest channel (red lips are not darker in light, only in colour)\n"
     "  float LLV(vec2 q){ vec3 c = texture2D(lowT, vec2(q.x, 1.0 - q.y)).rgb; return max(c.r, max(c.g, c.b)); }\n"
     "  float LV(vec2 q){ vec3 c = texture2D(src, C(q)).rgb; return max(c.r, max(c.g, c.b)); }")
swap("    float l0 = L(q), sl = LL(q) * keep, sk = keep;",
     "    float l0 = LV(q), sl = LLV(q) * keep, sk = keep;")
swap("      float k = KP(q + o); sl += LL(q + o) * k; sk += k; }",
     "      float k = KP(q + o); sl += LLV(q + o) * k; sk += k; }")
# the varnish leaves pinks
swap("    vec3 alb = hsv2rgb(h) * vec3(1.06, 1.0, 0.9);",
     "    float pinkish = smoothstep(0.15, 0.3, h.y) * clamp(1.0 - abs(mod(h.x * 360.0 - 345.0 + 180.0, 360.0) - 180.0) / 50.0, 0.0, 1.0);   // pinks and magentas\n"
     "    vec3 alb = hsv2rgb(h) * vec3(1.06, 1.0, mix(0.9, 1.0, pinkish));")

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Caravaggio: the face’s own shape</b>",
     "      <li><b>18 Dec 2026 · Caravaggio: lips keep their colour</b>. Pink lips (and other reds and pinks) no longer turn "
     "a dark purplish brown: Caravaggio now tells colour from shadow, and its warm varnish leaves pinks alone.</li>\n"
     "      <li><b>18 Dec 2026 · Caravaggio: the face’s own shape</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
