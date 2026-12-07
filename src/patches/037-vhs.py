"""037 · The new VHS: a clean home-video tape, no lines. Replaces the old VHS preset.

Studied from three real camcorder tapes (swans 1993, the main reference; Taiwan 1999; New Orleans 2002). What they
share: soft detail (about 170 points across on the swans), colour far softer than the detail and sitting to the
right with a loose red ghost, a dark outline on edges from the VCR's sharpening, whites that never reach white (they
top out at about 78%), darker middle tones with deep blacks, and very bright spots trailing to the right. The colour
cast differs on every tape, so there is none. Four new controls in the Tape tab, all in pass 1 (70 = the designed
look, 100 is 30% more):
- Tape softness (vres): detail at the tape's resolution, sideways (400 points across at 0, 170 at 70, about 120 at
  100) and a little down (to 240 lines), with a dark outline on edges and a faint light one; colour taken from a
  96-wide copy of the frame, softened further (blue softest), shifted right, with a red ghost; fine moving noise.
- Bright streaks (vbrt): the brightest spots trail to the right in short soft streaks.
- Dull whites (vwht): darker middle tones and whites that top out at about 78% (about 70% at 100).
- Depth (vdep): undoes the phone's flat, evenly lit look. Contrast between large areas (not fine detail) is raised,
  areas in shade fall further and bright areas glow a little, so a single exposure's depth comes back. Uses the
  96-wide copy, so it costs little.
- The VHS preset is now: Tape softness, Bright streaks, Dull whites and Depth at 70, Chroma noise .35, Time-base
  wobble .25, tape hiss .4. No scan lines, tracking, dropouts or dropout lines (those controls stay in Adjust).

usage: python3 037-vhs.py in.html out.html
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


# controls (top of the Tape tab), defaults, help
swap("    ['Tape', [\n      ['dotcrawl', 'Dot crawl',          0, 1,   0.01],\n",
     "    ['Tape', [\n"
     "      ['vres',     'Tape softness',      0, 1,   0.01],\n"
     "      ['vbrt',     'Bright streaks',     0, 1,   0.01],\n"
     "      ['vwht',     'Dull whites',        0, 1,   0.01],\n"
     "      ['vdep',     'Depth',              0, 1,   0.01],\n"
     "      ['dotcrawl', 'Dot crawl',          0, 1,   0.01],\n")
swap("pbloom:0,pmosh:0};", "pbloom:0,pmosh:0,vres:0,vbrt:0,vwht:0,vdep:0};")
swap('const HELP = {"pbloom":',
     'const HELP = {'
     '"vres": "Detail at the resolution of a home video tape: soft, with a dark outline on edges, and colour softer still, sitting a little to the right of the detail. <b>70 is the designed look.</b>", '
     '"vbrt": "The brightest spots, like light on water, trail to the right in short soft streaks, as on tape.", '
     '"vwht": "Whites never quite reach white and the middle tones sit lower, as on a played-back tape.", '
     '"vdep": "Undoes the flat, evenly lit look of a phone: areas in shade fall away and lit areas stand forward, so the picture has the depth of a single exposure.", '
     '"pbloom":')

# the new VHS preset replaces the old one
swap("    'VHS':         {scan:.4,lines:240,beam:.5,beamBloom:.5,hsoft:.5,bloom:.25,bright:1.15,soft:.2,sharpen:.35,chroma:.6,noise:.02,tracking:.3,dropout:.25,dotcrawl:.1,vignette:.2,smear:.87,sTape:.6,vchroma:.45,vcol:.5,vstreak:.3,gen:.15,flag:.2,wob:.3,clog:.12,dline:.35,tstart:.7},\n",
     "    'VHS':         {vres:.7,vbrt:.7,vwht:.7,vdep:.7,vchroma:.35,wob:.25,sTape:.4},\n")

# changelog
swap("      <li><b>5 Dec 2026 · Datamosh</b>",
     "      <li><b>7 Dec 2026 · New VHS</b>. The VHS preset is now a clean home-video tape with no lines, studied from three real camcorder tapes (swans in 1993, Taiwan in 1999, New Orleans in 2002): soft detail with a dark outline on edges, colour softer still and sitting to the right, whites that never reach white, darker middle tones, short trails off the brightest spots, a little colour noise and a gentle sway. No colour cast, as every tape had its own. Four new controls at the top of the Tape tab: <b>Tape softness</b>, <b>Bright streaks</b>, <b>Dull whites</b> and <b>Depth</b>, which brings back the depth of a single exposure that phones flatten out. The old tracking, dropout and line controls are still in Adjust.</li>\n"
     "      <li><b>5 Dec 2026 · Datamosh</b>")

# shader: a small soft copy of the frame (96 across), used for the tape's colour and for depth
swap("  // Datamosh: a plain copy of the new frame, kept for working out movement and corrections\n",
     """  // VHS: a small soft copy of the frame (each pixel the average of 4x4 points over its cell), for the tape's colour
  // and for depth. Stored flipped, as everything drawn here is
  const fsLow = `
  precision mediump float;
  varying vec2 uv;
  uniform sampler2D src;
  uniform vec2 lres;
  void main(){
    vec3 a = vec3(0.0);
    for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) a += texture2D(src, uv + (vec2(float(i), float(j)) - 1.5) * 0.25 / lres).rgb;
    gl_FragColor = vec4(a / 16.0, 1.0);
  }`;
  // Datamosh: a plain copy of the new frame, kept for working out movement and corrections
""")
swap("  uniform sampler2D mvTex, rawA, rawB;",
     "  uniform sampler2D lowTex; uniform float vres, vbrt, vwht, vdep; // VHS: the small soft copy; tape softness, bright streaks, dull whites, depth (1 = 70 on the slider)\n"
     "  vec3 LT(vec2 p){ return texture2D(lowTex, vec2(p.x, 1.0 - p.y)).rgb; }\n"
     "  uniform sampler2D mvTex, rawA, rawB;")
swap("      c = clamp(mix(srcT(uv).rgb, a, min(phone, 1.0)), 0.0, 1.0);\n    }\n    if (tvs > 0.0) {",
     """      c = clamp(mix(srcT(uv).rgb, a, min(phone, 1.0)), 0.0, 1.0);
    }
    if (vres + vbrt + vwht + vdep > 0.0) {
      // the new VHS, from three real camcorder tapes (see the changelog)
      vec3 a = toYIQ(c);
      if (vres > 0.0) {
        // detail at the tape's resolution: soft sideways (points across: 400 at 0, 170 at 70, ~120 at 100) and a
        // little down (towards 240 lines); the VCR's sharpening leaves a dark outline on edges and a faint light one
        float N = 400.0 * pow(0.425, vres), sx = 0.6 / N, sy = 0.5 / mix(1000.0, 240.0, min(1.0, vres));
        float g1 = 0.0, g2 = 0.0, w1 = 0.0, w2 = 0.0;
        for (int j = -1; j <= 1; j++) for (int k = -4; k <= 4; k++) {
          float x = float(k) * 0.75, wy = j == 0 ? 0.5 : 0.25;
          float l = dot(srcT(uv + vec2(x * sx, float(j) * sy)).rgb, vec3(0.299, 0.587, 0.114));
          float e1 = exp(-0.5 * x * x) * wy, e2 = exp(-0.125 * x * x) * wy;
          g1 += l * e1; w1 += e1; g2 += l * e2; w2 += e2;
        }
        g1 /= w1; g2 /= w2;
        float d = g1 - g2, kk = min(1.0, vres);
        a.x = mix(a.x, g1 + min(d, 0.0) * 0.8 + max(d, 0.0) * 0.12, kk);
        // colour from the small soft copy: softer still (blue softest), late so it sits to the right, a loose red ghost
        float cw = 0.006 * min(1.4, vres);
        vec2 sh = vec2(0.008 * kk, 0.0);
        vec3 i0 = toYIQ(LT(uv - sh)), iL = toYIQ(LT(uv - sh - vec2(cw, 0.0))), iR = toYIQ(LT(uv - sh + vec2(cw, 0.0)));
        vec3 qL = toYIQ(LT(uv - sh - vec2(cw * 2.0, 0.0))), qR = toYIQ(LT(uv - sh + vec2(cw * 2.0, 0.0)));
        float I = (i0.y * 2.0 + iL.y + iR.y) * 0.25, Q = (i0.z * 2.0 + qL.z + qR.z) * 0.25;
        I = mix(I, toYIQ(LT(uv - sh * 2.75)).y, 0.2);
        a.yz = mix(a.yz, vec2(I, Q) * 0.92, min(1.0, vres * 1.5));
        // fine moving noise along the lines
        a.x += (hashA(floor(uv * vec2(accRes.x / 3.0, accRes.y / 2.0)) + floor(vtime * 30.0) * vec2(13.0, 7.0)) - 0.5) * 0.03 * kk;
      }
      if (vbrt > 0.0) {
        // the brightest spots trail to the right in short soft streaks
        float hi0 = clamp((dot(srcT(uv).rgb, vec3(0.299, 0.587, 0.114)) - 0.9) / 0.1, 0.0, 1.0), tr = 0.0, f = 1.0;
        for (int k = 1; k <= 9; k++) {
          f *= 0.8;
          tr = max(tr, clamp((dot(srcT(uv - vec2(float(k) * 0.004, 0.0)).rgb, vec3(0.299, 0.587, 0.114)) - 0.9) / 0.1, 0.0, 1.0) * f);
        }
        a.x += max(tr - hi0, 0.0) * 0.3 * vbrt;
      }
      if (vdep > 0.0) {
        // depth: contrast between large areas, from the small soft copy; shade falls away, bright areas glow a little
        float dd = 0.5 * vdep, Lb = 0.0, Lh = 0.0;
        for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
          vec2 o = vec2(float(i), float(j) * accRes.x / accRes.y);
          Lb += dot(LT(uv + o / 24.0), vec3(0.299, 0.587, 0.114));
          Lh += dot(LT(uv + o / 6.0), vec3(0.299, 0.587, 0.114));
        }
        Lb /= 9.0; Lh /= 9.0;
        a.x += (Lb - Lh) * 1.1 * dd;
        a.x *= 1.0 - 0.35 * dd * clamp((0.45 - Lb) / 0.45, 0.0, 1.0);
        a.x += max(dot(LT(uv), vec3(0.299, 0.587, 0.114)) - 0.6, 0.0) * 0.35 * dd;
      }
      if (vwht > 0.0) {
        // dull whites: middle tones lower, whites topping out at about 78% at 70
        float y = pow(clamp(a.x, 0.0, 1.0), 1.0 + 0.18 * vwht), cap = 1.0 - 0.22 * vwht;
        float y2 = cap * tanh(y / cap * 1.15) / tanh(1.15);
        float ny = mix(a.x, y2, min(1.0, vwht));
        a.yz *= ny / max(a.x, 0.02) * 0.5 + 0.5;   // colour follows the tone, part way
        a.x = ny;
      }
      c = clamp(toRGB(a), 0.0, 1.0);
    }
    if (tvs > 0.0) {""")

# tanh is not in WebGL 1's GLSL: a small stand-in for the accumulation shader
swap("  vec3 LT(vec2 p){ return texture2D(lowTex, vec2(p.x, 1.0 - p.y)).rgb; }\n",
     "  vec3 LT(vec2 p){ return texture2D(lowTex, vec2(p.x, 1.0 - p.y)).rgb; }\n"
     "  float tanh(float x){ float e = exp(2.0 * clamp(x, -9.0, 9.0)); return (e - 1.0) / (e + 1.0); }\n")

# GL objects
swap("  let progCopy, progMv, UC, UM,", "  let progLow, ULo, vhLow = null, vhLW = 0, vhLH = 0;\n  let progCopy, progMv, UC, UM,")
swap("progCopy = mkProg(fsCopy); progMv = mkProg(fsMv);", "progCopy = mkProg(fsCopy); progMv = mkProg(fsMv); progLow = mkProg(fsLow); vhLow = null;")
swap("    [prog, progAcc, progAvg, progCopy, progMv].forEach(pr =>", "    [prog, progAcc, progAvg, progCopy, progMv, progLow].forEach(pr =>")
swap("'bloomOn','moshX','mvScale','mvGrid'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));\n",
     "'bloomOn','moshX','mvScale','mvGrid','lowTex','vres','vbrt','vwht','vdep'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));\n"
     "    ULo = {src: gl.getUniformLocation(progLow, 'src'), lres: gl.getUniformLocation(progLow, 'lres')};\n")


# VHS uniforms: off in the draws that don't use them, set from the settings for frames and preset pictures
swap("gl.uniform1f(UA.cutB, 0); gl.uniform1f(UA.bloomOn, 0);",
     "gl.uniform1f(UA.cutB, 0); gl.uniform1f(UA.bloomOn, 0); gl.uniform1f(UA.vres, 0); gl.uniform1f(UA.vbrt, 0); gl.uniform1f(UA.vwht, 0); gl.uniform1f(UA.vdep, 0);", count=2)
# the preset picture: its own small copy, made from the picture it shows
swap("    gl.uniform1i(UA.src, 0); gl.uniform1i(UA.prev, 1);\n    gl.uniform1f(UA.ghost, 0); gl.uniform1f(UA.chroma, S.chroma || 0);",
     "    gl.uniform1i(UA.src, 0); gl.uniform1i(UA.prev, 1);\n"
     "    if ((S.vres || 0) + (S.vdep || 0) > 0) { vhsLow(v.src, SWW, SWH); gl.useProgram(progAcc); gl.bindFramebuffer(gl.FRAMEBUFFER, thMid.f); gl.viewport(0, 0, SWW, SWH); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, v.src); }\n"
     "    gl.uniform1f(UA.ghost, 0); gl.uniform1f(UA.chroma, S.chroma || 0);")
swap("gl.uniform1f(UA.cutB, 0); gl.uniform1f(UA.bloomOn, 0); gl.uniform1f(UA.vres, 0); gl.uniform1f(UA.vbrt, 0); gl.uniform1f(UA.vwht, 0); gl.uniform1f(UA.vdep, 0); gl.uniform1f(UA.tvs, tvSigma(S.smear || 0",
     "gl.uniform1f(UA.cutB, 0); gl.uniform1f(UA.bloomOn, 0); gl.uniform1f(UA.vres, (S.vres || 0) / 0.7); gl.uniform1f(UA.vbrt, (S.vbrt || 0) / 0.7); gl.uniform1f(UA.vwht, (S.vwht || 0) / 0.7); gl.uniform1f(UA.vdep, (S.vdep || 0) / 0.7); if (vhLow) { gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, vhLow.t); gl.activeTexture(gl.TEXTURE0); } gl.uniform1i(UA.lowTex, 5); gl.uniform1f(UA.tvs, tvSigma(S.smear || 0")

# the small soft copy, made from whatever picture pass 1 is about to read (source on unit 0)
swap("  function makeThumb(S){",
     """  function vhsLow(srcTex, w, h){
    const lw = 96, lh = Math.max(8, Math.round(96 * h / Math.max(1, w)));
    if (!vhLow || lw !== vhLW || lh !== vhLH) { vhLow = mkFB(lw, lh); vhLW = lw; vhLH = lh; }
    gl.useProgram(progLow); gl.bindFramebuffer(gl.FRAMEBUFFER, vhLow.f); gl.viewport(0, 0, lw, lh);
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcTex); gl.uniform1i(ULo.src, 0); gl.uniform2f(ULo.lres, lw, lh);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
  function makeThumb(S){""")

# frames: make the small copy for each new frame, then set the uniforms for pass 1
swap("      const prev = acc[accCur], next = acc[1 - accCur];\n",
     "      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;\n"
     "      if (vhOn) vhsLow(tex, accW, accH);\n"
     "      const prev = acc[accCur], next = acc[1 - accCur];\n")
swap("      gl.uniform1i(UA.mvTex, 2); gl.uniform1i(UA.rawA, 3); gl.uniform1i(UA.rawB, 4);\n",
     "      gl.uniform1i(UA.mvTex, 2); gl.uniform1i(UA.rawA, 3); gl.uniform1i(UA.rawB, 4);\n"
     "      gl.uniform1f(UA.vres, showOrig ? 0 : (P.vres || 0) / 0.7); gl.uniform1f(UA.vbrt, showOrig ? 0 : (P.vbrt || 0) / 0.7);\n"
     "      gl.uniform1f(UA.vwht, showOrig ? 0 : (P.vwht || 0) / 0.7); gl.uniform1f(UA.vdep, showOrig ? 0 : (P.vdep || 0) / 0.7);\n"
     "      if (vhOn && vhLow) { gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, vhLow.t); } gl.uniform1i(UA.lowTex, 5);\n")

# changing a setting starts afresh
swap("'|' + (P.pbloom || 0) + '|' + (P.pmosh || 0);",
     "'|' + (P.pbloom || 0) + '|' + (P.pmosh || 0) + '|' + (P.vres || 0) + '|' + (P.vbrt || 0) + '|' + (P.vwht || 0) + '|' + (P.vdep || 0);")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
