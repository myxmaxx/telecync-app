"""017: Sheet edges stains drift like dunes; 60% of their old strength.

On a clip, the soft stains at the edges of the sheet now live in two sets that take turns, each about 14 s: fine
grains gather into the soft blob, it holds while creeping downwind, then it breaks back into grain that is carried
off and thins out, while the other set forms somewhere new. It runs on the clip's own time, so exports match
playback. On a photo the stains stay still as blobs. The band round the sheet is unchanged.

Run as: python3 017-drifting-stains.py wip.html wip.html
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global html
    found = html.count(old)
    if found != count:
        raise SystemExit(f'expected {count} match(es), found {found}: {old[:90]!r}')
    html = html.replace(old, new)


swap(
    "      float cw = pow(clamp((length((uv - 0.5) * vec2(2.0, 2.2)) - 0.55) / 0.6, 0.0, 1.0), 1.5);\n"
    "      float n = ((vnA(uv * 4.0 + 21.0) + 0.5 * vnA(uv * 9.0 + 5.0)) / 1.5 - 0.5) / 0.14;\n"
    "      c = mix(c, vec3(200.0, 196.0, 194.0) / 255.0, clamp(n * 0.8 - 0.3, 0.0, 1.5) * cw * 0.5 * pedge);\n"
    "      c = mix(c, vec3(0.42, 0.30, 0.21), clamp(-n * 0.8 - 0.5, 0.0, 1.5) * cw * 0.35 * pedge);\n",
    "      float cw = pow(clamp((length((uv - 0.5) * vec2(2.0, 2.2)) - 0.55) / 0.6, 0.0, 1.0), 1.5);\n"
    "      // the stains drift like dunes: two sets take turns, each living 14 s of the clip. Fine grains gather into\n"
    "      // the soft blob, it holds while creeping downwind, then breaks back into grain that is carried off and\n"
    "      // thins out, while the other set forms somewhere new. On a photo they stay still as blobs\n"
    "      vec2 wind = vec2(0.0013, 0.0007);\n"
    "      for (int si = 0; si < 2; si++) {\n"
    "        float s = float(si) * 0.5;\n"
    "        float tt = vtime / 14.0 + s, k = floor(tt), u = tt - k;\n"
    "        if (vdur <= 0.0) { if (si == 1) break; k = 0.0; u = 0.45; }\n"
    "        float coh = smoothstep(0.0, 0.3, u) * (1.0 - smoothstep(0.6, 0.95, u));\n"
    "        float env = smoothstep(0.0, 0.08, u) * (1.0 - smoothstep(0.88, 1.0, u));\n"
    "        vec2 off = vdur <= 0.0 ? vec2(0.0) : vec2(hashA(vec2(k, s * 13.0 + 1.0)), hashA(vec2(k + 3.1, s * 7.0 + 2.0))) * 9.0;\n"
    "        vec2 q = uv - wind * u * 14.0 + off;\n"
    "        float n = ((vnA(q * 4.0 + 21.0) + 0.5 * vnA(q * 9.0 + 5.0)) / 1.5 - 0.5) / 0.14;\n"
    "        vec2 blow = wind * 21.0 * smoothstep(0.6, 1.0, u);\n"
    "        float gr = hashA(floor((uv - blow) * accRes / max(1.0, accRes.y / 540.0)) + vec2(k * 17.0, s * 5.0));\n"
    "        float m = env * (coh + (1.0 - coh) * smoothstep(0.78, 0.95, gr));\n"
    "        c = mix(c, vec3(200.0, 196.0, 194.0) / 255.0, clamp(n * 0.8 - 0.3, 0.0, 1.5) * cw * 0.3 * m * pedge);\n"
    "        c = mix(c, vec3(0.42, 0.30, 0.21), clamp(-n * 0.8 - 0.5, 0.0, 1.5) * cw * 0.21 * m * pedge);\n"
    "      }\n")

swap('"pedge": "A darker band round the sheet and soft stains towards the corners; the middle stays clean.", ',
     '"pedge": "A darker band round the sheet and soft stains towards the corners; the middle stays clean. On a clip '
     'the stains drift like dunes: they gather from fine grain, hold, then blow away while others form.", ')

anchor = "      <li><b>1 Dec 2026 · Bayard</b>"
swap(anchor,
     "      <li><b>1 Dec 2026 · Sheet edges drift like dunes</b> (Film tab). On a clip the stains at the edges of the "
     "sheet now come and go: fine grains gather into a soft blob, it holds while creeping downwind, then breaks back "
     "into grain and blows away, while another forms somewhere new, about every 14 seconds. They are also gentler, "
     "at 60% of their earlier strength. On a photo they stay still.</li>\n" + anchor)

open(dst, 'w', encoding='utf-8').write(html)
print('017 applied')
