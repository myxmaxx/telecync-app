"""024 · 3GP in motion: motion blur, breakup, and cyan at the top of a burnt sky.

From the user's phone clip in motion: moving arms and bodies streak (the shutter stays open most of each frame),
and wherever the picture changes a lot it breaks into soft-edged blocks, about 1/60 of the width, that sharpen
back over the next frames, while still parts stay clean and even their noise holds still (the phone only sends
the parts that changed). The burnt sky keeps pale cyan patches where the blue held on.

New controls (Lossy tab), both used with Phone sensor:
- Motion blur: each new picture is blended with the one before, so movement streaks and turns see-through.
- Breakup: blocks whose picture hardly changed are not updated (they hold the old picture, noise and all);
  blocks that changed a lot arrive as soft flat blocks part-way to the old picture and sharpen over later frames.
Phone sensor: where the burnt sky still leaned blue, it now burns to a pale cyan rather than cream.
3GP preset: Motion blur and Breakup at full, and a touch of Softness to melt the block edges.
All in pass 1, which already holds the previous frame; the main shader is unchanged.

usage: python3 024-3gp-motion.py in.html out.html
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


# ---------- controls ----------
swap("      ['pdrop',    'Dropped frames',     0, 1,   0.01],\n",
     "      ['pdrop',    'Dropped frames',     0, 1,   0.01],\n"
     "      ['pblur',    'Motion blur',        0, 1,   0.01],\n"
     "      ['pbrk',     'Breakup',            0, 1,   0.01],\n")
swap("phone:0,pdrop:0}", "phone:0,pdrop:0,pblur:0,pbrk:0}")
swap('const HELP = {"phone"',
     'const HELP = {'
     '"pblur": "With Phone sensor: moving things streak and turn see-through, as when a phone keeps its shutter open '
     'for most of each frame. Clips only.", '
     '"pbrk": "With Phone sensor: where the picture changes a lot it breaks into soft blocks that sharpen back over the '
     'next frames; parts that barely change are not updated at all, so they hold still. Clips only.", '
     '"phone"')
swap("    '3GP':         {phone:1,pdrop:1},\n",
     "    '3GP':         {phone:1,pdrop:1,pblur:1,pbrk:1,soft:.15},\n")

# ---------- pass 1 shader ----------
swap("  uniform float phone; // Phone sensor (3GP)\n",
     "  uniform float phone, pblur, pbrk; // Phone sensor (3GP), its motion blur and breakup\n")
swap("  void main(){\n    vec3 c = srcT(uv).rgb;\n    if (phone > 0.0) {",
     """  vec3 phTone(vec3 lo){
    // exposed for the shadows: crushed darks, steep mids, over-exposed tops
    vec3 a = pow(max((lo - 0.04) * 1.3, 0.0), vec3(1.25)) * 1.15;
    // bright parts fade toward the burnt cream-green as they get brighter (233, 243, 215), never white;
    // where the sky still leaned blue, a pale cyan instead
    float yb = dot(a, vec3(0.299, 0.587, 0.114));
    float burn = smoothstep(0.58, 1.0, yb);
    vec3 cream = mix(vec3(0.915, 0.955, 0.845), vec3(0.80, 0.95, 0.93), 0.35 * step(a.r, a.b));
    a = min(mix(a, cream * min(1.0, yb / 0.8), burn), max(cream, vec3(0.915, 0.955, 0.93)));
    // murky warm blacks
    a = a * 0.97 + vec3(0.03, 0.03, 0.018);
    // colour at about half; greens hold on a little longer
    float y = dot(a, vec3(0.299, 0.587, 0.114));
    return y + (a - y) * (0.55 + 0.25 * clamp((a.g - a.r) * 4.0, 0.0, 1.0));
  }
  void main(){
    vec3 c = srcT(uv).rgb;
    if (phone > 0.0) {""")
swap("""      // exposed for the shadows: crushed darks, steep mids, over-exposed tops
      vec3 a = pow(max((lo - 0.04) * 1.3, 0.0), vec3(1.25)) * 1.15;
      // bright parts fade toward the burnt cream-green as they get brighter (233, 243, 215), never white
      vec3 cream = vec3(0.915, 0.955, 0.845);
      float yb = dot(a, vec3(0.299, 0.587, 0.114));
      float burn = smoothstep(0.58, 1.0, yb);
      a = min(mix(a, cream * min(1.0, yb / 0.8), burn), cream);
      // murky warm blacks
      a = a * 0.97 + vec3(0.03, 0.03, 0.018);
      // colour at about half; greens hold on a little longer
      float y = dot(a, vec3(0.299, 0.587, 0.114));
      a = y + (a - y) * (0.55 + 0.25 * clamp((a.g - a.r) * 4.0, 0.0, 1.0));
""", """      vec3 a = phTone(lo);
      float y = dot(a, vec3(0.299, 0.587, 0.114));
""")
swap("""    vec3 p = texture2D(prev, vec2(uv.x, 1.0 - uv.y)).rgb;
    vec3 o = first > 0.5 ? c : mix(c, p, ghost * 0.8);
""", """    vec3 p = texture2D(prev, vec2(uv.x, 1.0 - uv.y)).rgb;
    if (first < 0.5 && phone > 0.0 && pbrk > 0.0) {
      // breakup: the phone sends only the blocks that changed (4 sensor pixels, about 1/60 of the width).
      // A block that hardly changed keeps the old picture, noise and all; one that changed a lot arrives flat
      // and part-way to the old picture, and sharpens over the next frames
      float nx = mix(accRes.x, 150.0, phone);
      vec2 bs = 4.0 / vec2(nx, nx * accRes.y / accRes.x);
      vec2 bc = (floor(uv / bs) + 0.5) * bs;
      vec3 cm = phTone(phCell(bc, bs * 0.6));
      vec3 pm = 0.25 * (texture2D(prev, vec2(bc.x - bs.x * 0.25, 1.0 - bc.y + bs.y * 0.25)).rgb + texture2D(prev, vec2(bc.x + bs.x * 0.25, 1.0 - bc.y + bs.y * 0.25)).rgb
                      + texture2D(prev, vec2(bc.x - bs.x * 0.25, 1.0 - bc.y - bs.y * 0.25)).rgb + texture2D(prev, vec2(bc.x + bs.x * 0.25, 1.0 - bc.y - bs.y * 0.25)).rgb);
      float d = dot(abs(cm - pm), vec3(1.0 / 3.0));
      // block edges are soft in the real clip (the decoder smooths them and the upscale melts them),
      // so each block's effect fades out towards its edges
      vec2 eb = min(fract(uv / bs), 1.0 - fract(uv / bs));
      float fe = smoothstep(0.0, 0.3, min(eb.x, eb.y));
      // a block that hardly changed mostly keeps the old picture, but creeps towards the new one so nothing sticks
      if (d < 0.025 * pbrk) c = mix(c, p, 0.7 * fe * pbrk);
      else c = mix(c, mix(mix(cm, c, 0.35), p, 0.2), clamp((d - 0.06) / 0.14, 0.0, 1.0) * 0.6 * pbrk * (0.35 + 0.65 * fe));
    }
    // motion blur: the shutter stays open most of the frame, so movement streaks
    if (first < 0.5 && phone > 0.0 && pblur > 0.0) c = mix(c, p, 0.4 * pblur);
    vec3 o = first > 0.5 ? c : mix(c, p, ghost * 0.8);
""")

# ---------- JS ----------
swap("'vtime','vdur','phone'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));",
     "'vtime','vdur','phone','pblur','pbrk'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));")
swap("    const phonev = showOrig ? 0 : (P.phone || 0);\n",
     "    const phonev = showOrig ? 0 : (P.phone || 0), pblurv = showOrig ? 0 : (P.pblur || 0), pbrkv = showOrig ? 0 : (P.pbrk || 0);\n")
swap("'|' + devfv + '|' + phonev;\n", "'|' + devfv + '|' + phonev + '|' + pblurv + '|' + pbrkv;\n")
swap("      gl.uniform1f(UA.phone, phonev);\n",
     "      gl.uniform1f(UA.phone, phonev); gl.uniform1f(UA.pblur, pblurv); gl.uniform1f(UA.pbrk, pbrkv);\n")
swap("gl.uniform1f(UA.devf, 0); gl.uniform1f(UA.phone, 0);\n",
     "gl.uniform1f(UA.devf, 0); gl.uniform1f(UA.phone, 0); gl.uniform1f(UA.pblur, 0); gl.uniform1f(UA.pbrk, 0);\n")
swap("gl.uniform1f(UA.phone, S.phone || 0); gl.uniform1f(UA.vtime, 0);",
     "gl.uniform1f(UA.phone, S.phone || 0); gl.uniform1f(UA.vtime, 0); gl.uniform1f(UA.pblur, 0); gl.uniform1f(UA.pbrk, 0);")

# ---------- changelog ----------
swap("      <li><b>3 Dec 2026 · 3GP, and a new Lossy group</b>.",
     "      <li><b>4 Dec 2026 · 3GP in motion</b>. From the phone clip in motion. <b>Motion blur</b> (Lossy tab): moving "
     "things streak and turn see-through. <b>Breakup</b>: where the picture changes a lot it breaks into soft blocks "
     "that sharpen back over the next frames, while parts that barely change are not updated at all and hold still, "
     "noise included. Phone sensor now burns a sky that still leaned blue to a pale cyan. All three are on in the 3GP "
     "preset.</li>\n"
     "      <li><b>3 Dec 2026 · 3GP, and a new Lossy group</b>.")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
