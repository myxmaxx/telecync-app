"""142 · Cut melt: Datamosh carries the old shot over a cut; the new one pushes it about and arrives block by block.

The user, 26 Dec 2026, on the trial clip: "Go". New slider pmelt 'Cut melt' after Mosh trail, 70 in the Datamosh preset.

After Supermosh's "Break" (idea only, no code taken: it is GPL). usage: python3 142-cut-melt.py in.html out.html   (after 141)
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


swap("      ['pmosh',    'Mosh trail',         0, 1,   0.01],\n", "      ['pmosh',    'Mosh trail',         0, 1,   0.01],\n      ['pmelt',    'Cut melt',           0, 1,   0.01],\n")
# the block search also says how well the block was found: a codec draws a block afresh when moving an old one is no better than a flat patch
swap("float b = best - 0.03 * length(bm);", "float b = best - 0.03 * length(bm), mean = 0.0, dev = 0.0; for (int k = 0; k < 16; k++) mean += c[k] / 16.0; for (int k = 0; k < 16; k++) dev += abs(c[k] - mean);")
swap("clamp(bm + clamp(fr, -0.5, 0.5), -10.0, 10.0) / 24.0 + 0.5, 0.0, 1.0);", "clamp(bm + clamp(fr, -0.5, 0.5), -10.0, 10.0) / 24.0 + 0.5, clamp(0.5 + (b - dev) * 0.6, 0.0, 1.0), 1.0);")
swap("uniform float bloomOn, moshX;", "uniform vec4 melt; float mH(vec2 p){ vec3 h = fract(vec3(p.xyx + melt.w) * 0.1031); h += dot(h, h.yzx + 33.33); return fract((h.x + h.y) * h.z); } float mN(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mH(i), mH(i + vec2(1.0, 0.0)), f.x), mix(mH(i + vec2(0.0, 1.0)), mH(i + vec2(1.0, 1.0)), f.x), f.y); }\n  uniform float bloomOn, moshX;")
swap("      o = clamp(texture2D(prev, vec2(q.x, 1.0 - q.y)).rgb + r, 0.0, 1.0);\n",
     """      vec3 nw = o; o = clamp(texture2D(prev, vec2(q.x, 1.0 - q.y)).rgb + r, 0.0, 1.0);
      if (melt.x > 0.5) {
        // across a cut: blocks the codec would draw afresh come in as they are, the rest a block at a time by the end
        // (in patches and sideways runs, as a codec refreshes, not in single blocks)
        vec2 cb = floor(g), n1 = cb / vec2(9.0, 3.0), n2 = cb / vec2(3.5, 1.0) + 40.0; float h = clamp((0.72 * mN(n1) + 0.28 * mN(n2) - 0.18) / 0.64, 0.0, 1.0);
        float bad = texture2D(mvTex, vec2((cb.x + 0.5) / mvGrid.x, 1.0 - (cb.y + 0.5) / mvGrid.y)).z, due = 0.25 + 0.75 * h;
        if (bad > 0.52 || (melt.y >= due && melt.y - 6.0 * melt.z < due)) o = nw;
      }
""")
swap("blThumb = null, blCharge = 0;", "blThumb = null, blCharge = 0, blMelt = 0, blMe = null, blSeed = 0, blMT = 0, blPh = 0, blDp = 0, blT = -1, blCutT = 0;")
swap("blSm = null; blRaw = null; blMv = null; blHave = false; blLeft = 0; blTrail = 0;", "blSm = null; blRaw = null; blMv = null; blMe = null; blMelt = 0; blHave = false; blLeft = 0; blTrail = 0;")
swap("if (P.pbloom > 0 && up && hasVideo && !showOrig && accW > 0) {", "if ((P.pbloom > 0 || P.pmelt > 0) && up && hasVideo && !showOrig && accW > 0) {")
swap("const bv = P.pbloom / 0.7,", "const bv = Math.max(1e-6, (P.pbloom || 0) / 0.7), meltS = P.pmelt > 0 ? 0.6 + 2.6 * P.pmelt : 0,")
swap("blSW = sw; blSH = sh; blGW = gw;", "{ const mh = Math.max(4, Math.round(45 * accH / accW)); blMe = mkFB(45, mh); blMe.w = 45; blMe.h = mh; } blMelt = 0;\n          blSW = sw; blSH = sh; blGW = gw;")
swap("if (accFresh || ctb < blNext - 3) {", """// the clip was moved to another place (or started again): no melt over that, and the shot counts as a long one
        const jump = accFresh || blT < 0 || ctb < blT - 0.05 || ctb > blT + 1, stepT = jump ? 1 / 30 : Math.max(1 / 60, ctb - blT); blT = ctb;
        if (jump) { if (blMelt > 0) blSnap = true; blMelt = 0; blCutT = !vf && ctb > 0.3 ? ctb - 1.7 : ctb; }
        if (accFresh || ctb < blNext - 3) {""")
swap("const motion = () => {\n          gl.useProgram(progMv); gl.bindFramebuffer(gl.FRAMEBUFFER, blMv.f); gl.viewport(0, 0, gw, gh);",
     "const motion = me => {\n          const T = me || blMv, gw = me ? me.w : blGW, gh = me ? me.h : blGH;\n          gl.useProgram(progMv); gl.bindFramebuffer(gl.FRAMEBUFFER, T.f); gl.viewport(0, 0, gw, gh);")
swap("        if (blLeft > 0) {\n          // bloom:", """        if (meltS && cut && blHave && !jump) {
          // a cut, with Cut melt up: the last picture stays, and from the next frame the new shot's movement works on it
          blLeft = 0; blTrail = 0; keep(); blCur = bNew; motion(blMe); blRA = blRB = bNew; blOn = 2;
          // no longer than the clip's own pace allows: with quick cuts each shot must still get through
          const shot = ctb - blCutT, q = Math.max(0, Math.min(1, (shot - 0.8) / 0.9)); blCutT = ctb;
          blMelt = Math.max(0.4, Math.min(meltS, shot * (0.75 + 0.55 * q * q * (3 - 2 * q)))); blMT = ctb; blPh = 0; blDp = 1 / 30 / blMelt; blSeed = Math.round(ctb * 1.5) % 97; blNext = ctb + blMelt + 0.5;
        } else if (blMelt > 0) {
          keep(); motion(blMe); blRA = bNew; blRB = blCur; blCur = bNew; blOn = 2; blPh = (ctb - blMT) / blMelt; blDp = stepT / blMelt;
          if (blPh >= 1) { blMelt = 0; blSnap = true; blOn = 0; }
        } else if (blLeft > 0) {
          // bloom:""")
swap("if (blHave && !accFresh && !cut && ctb >= blNext) {", "if (P.pbloom > 0 && blHave && !accFresh && !cut && ctb >= blNext) {")
swap("gl.uniform1f(UA.bloomOn, blOn);", "gl.uniform1f(UA.bloomOn, blOn ? 1 : 0); gl.uniform4f(UA.melt, blOn === 2 ? 1 : 0, blPh, blDp, blSeed);")
swap("'bloomOn','moshX',", "'bloomOn','melt','moshX',")
swap("gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, blMv.t);", "gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, blOn === 2 ? blMe.t : blMv.t);")
swap("gl.uniform2f(UA.mvGrid, Math.max(1, blGW), Math.max(1, blGH));", "gl.uniform2f(UA.mvGrid, blOn === 2 ? blMe.w : Math.max(1, blGW), blOn === 2 ? blMe.h : Math.max(1, blGH));")
swap("} else { blLeft = 0; blTrail = 0; blHave = false; blThumb = null; }", "} else { blLeft = 0; blTrail = 0; blMelt = 0; blT = -1; blHave = false; blThumb = null; }")
swap("pbloom:0,pmosh:0,", "pbloom:0,pmosh:0,pmelt:0,")
swap("'Datamosh':    {pdrop:.1,pbloom:.1,pmosh:.4},", "'Datamosh':    {pdrop:.1,pbloom:.1,pmosh:.4,pmelt:.7},")
swap("(P.pmosh || 0) + '|' + (P.vres", "(P.pmosh || 0) + '|' + (P.pmelt || 0) + '|' + (P.vres")
swap('"pmosh": "With Bloom:', '"pmelt": "At a cut the old shot stays on screen and the new one tears its way through it: its movement drags the old picture about, and its own picture arrives in blocks and patches. 70 takes about two and a half seconds, 100 about three; quick cuts make it shorter by themselves. Works without Bloom. Clips only.", "pmosh": "With Bloom:')

i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>26 Dec 2026 · Datamosh melts through cuts</b>. A new control in the Lossy tab, <b>Cut melt</b>: at a cut the old shot stays, and the new one tears its way through it, block by block, as when a damaged video loses the frame that starts a new scene. It is at 70 in the Datamosh preset, where cuts used to snap clean; set it to 0 to have that back. Quick cuts make it shorter. Clips without cuts look as before.</li>\n" + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
