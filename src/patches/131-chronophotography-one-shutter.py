"""131 · Chronophotography and Photodynamism become one.
The user: "Photodyn and chrono should be folded into one. I think chrono should get photodyns colour. We have other
browns." Shutter (chrd) runs from separate flashes (0, Marey) to a shutter that never closes (100, Bragaglia); Trail
(chrt) sets how long either stays. Silver gelatin instead of sepia. Photodynamism's preset and controls (pdy, pdyw) go;
saved looks that used them become Chronophotography with the shutter open. Two faults measured on refs 7546 and 7545 go
with it: a person who stood still burnt out (a pose now adds light only where they have moved), and dark clips sank
into the black (the people are exposed by their own brightness). Poses fade instead of the plate being wiped every
1.44 s.

usage: python3 131-chronophotography-one-shutter.py in.html out.html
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


def between(a, b, new):
    """replace from a up to (not including) b"""
    global s
    if s.count(a) != 1:
        raise SystemExit(f'expected 1 of: {a[:80]!r}, found {s.count(a)}')
    i = s.index(a)
    j = s.index(b, i)
    s = s[:i] + new + s[j:]


# controls, presets
swap("      ['chrd',     'Shutter drag',       0, 1,   0.01],\n",
     "      ['chrd',     'Shutter',            0, 1,   0.01],\n      ['chrt',     'Trail',              0, 1,   0.01],\n")
swap("      ['pdy',      'Photodynamism',      0, 1,   0.01],\n      ['pdyw',     'Wake',               0, 1,   0.01],\n", "")
swap("chrl:0,pdy:0,pdyw:.5,", "chrl:0,chrt:.5,")
swap("carr:0,rayt:0,pdyw:0", "carr:0,rayt:0")
swap("    'Chronophotography': {chr:1,chrd:0,chrs:0,grain:.2,gsize:.35},\n    'Photodynamism': {pdy:1,pdyw:.5,grain:.05,gsize:.3},\n",
     "    'Chronophotography': {chr:1,chrd:.3,chrt:.5,chrs:0,grain:.1,gsize:.3},\n")
swap("'Chronophotography', 'Photodynamism', ", "'Chronophotography', ")

# help
def helptext(k, new):
    global s
    s, n = re.subn(r'"%s": "[^"]*"' % k, lambda m: '"%s": "%s"' % (k, new), s)
    if n != 1:
        raise SystemExit(f'help {k}: {n}')


helptext('chr', "Photographs of movement: the room goes dark and only the people print, pale, in silver on black. <b>Shutter</b> decides how: in separate flashes, as Etienne-Jules Marey did it in the 1880s, so a movement fans out into a row of poses; or left open, as the Bragaglia brothers did it in Rome in 1911 to 1913 (they called it photodynamism), so a gesture becomes one long streak. Whoever stands still stays solid. <b>Needs movement: someone walking, dancing or jumping. Finds the people with a small pose model: the first time it downloads (about 20 MB), then works offline, on your device.</b>")
helptext('chrd', "With Chronophotography: how long the shutter stays open. <b>0 is separate flashes, a sharp pose every quarter of a second (Marey); 100 never closes, so movement becomes a continuous streak (Bragaglia).</b> In between, smears join the poses.")
s, n = re.subn(r'"pdy": "[^"]*", ?', '', s)
if n != 1:
    raise SystemExit(f'help pdy: {n}')
helptext('pdyw', "With Chronophotography: how long the earlier poses and streaks stay before they fade. Low keeps only the last moment; high keeps several seconds of movement, until the next cut.")
swap('"pdyw": "', '"chrt": "')
swap("Only when you use Chronophotography or Photodynamism:", "Only when you use Chronophotography:")

# saved looks and shared codes from before
swap("  function clean(s){ const o = {}; if (s && typeof s === 'object') KEYS",
     "  // looks saved before 23 Dec 2026 could use Photodynamism (pdy, pdyw): now Chronophotography with the shutter open\n"
     "  function oldPd(s){ return s && typeof s === 'object' && +s.pdy > 0 ? Object.assign({}, s, {chr: Math.max(+s.chr || 0, +s.pdy), chrd: 1, chrt: s.pdyw == null ? 0.5 : +s.pdyw}) : s; }\n"
     "  function clean(s){ s = oldPd(s); const o = {}; if (s && typeof s === 'object') KEYS")
swap("    if (!s || typeof s !== 'object') return r;\n    Object.keys(s).forEach(k => {\n      const v = +s[k];\n",
     "    if (!s || typeof s !== 'object') return r;\n    s = oldPd(s);\n    Object.keys(s).forEach(k => {\n      const v = +s[k];\n")

# shaders
between("  // Chronophotography. The figure:", "  // the print: the plate with this moment on it", r'''  // Chronophotography. The figure: the pose model's person mask (bound as dep); until it is ready, the picture's
  // brightest parts. hi: how bright these people are, so a dark clip is exposed longer. FIG for the flashes (pale, as
  // Marey dressed them), PF for the open shutter (their own tones)
  const chrFig = `
  uniform float hi;
  vec2 C(vec2 q){ return clamp(q, ins, 1.0 - ins); }
  float LU(vec2 q){ return dot(texture2D(src, C(q)).rgb, vec3(0.299, 0.587, 0.114)); }
  float KEY(vec2 q, float L){ return hasDep > 0.5 ? smoothstep(0.3, 0.7, texture2D(dep, C(q)).r) : smoothstep(0.55, 0.85, L); }
  float TN(float L){ float t = max(0.0, (L - 0.04) / max(0.12, hi - 0.04)); return t < 0.6 ? t : 0.6 + 0.4 * (1.0 - exp((0.6 - t) / 0.4)); }   // bright faces keep their features
  float FIG(vec2 q){ float L = LU(q); return (0.26 + 0.74 * TN(L)) * KEY(q, L); }`;
  // the state, read where the pixel sits (q: uv runs downwards, so reading a target at uv turns it over): r the plate
  // of flashes, g the open shutter (frames averaged), b the wake (the brightest lately, fading), a the figure at the
  // last flash. A flash adds light only where the figure has moved since the one before, so whoever stands still
  // doesn't burn out. The fades are dithered: eight bits would otherwise stop them short and leave a ghost
  const fsChrS = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, dep, st;
  uniform float hasDep, expo, reset, est, kp, ka, dth, fr;
  uniform vec2 ins;
  ` + chrFig + `
  float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y);
    vec4 s = texture2D(st, q);
    float L = LU(q), k = KEY(q, L), t = TN(L), f = (0.26 + 0.74 * t) * k, p = (0.16 + 0.84 * t) * k;
    if (reset > 0.5) { gl_FragColor = vec4(est * f, p, 0.8 * p, f); return; }
    float d = dth * (hash(gl_FragCoord.xy + vec2(fr * 5.17, fr * 2.39)) - 0.6) / 255.0;
    float r = max(s.r * kp + d, 0.0), a = s.a;
    if (expo > 0.5) { float e = est * f, mv = smoothstep(0.06, 0.30, abs(f - s.a)); r = max(r, e) + 0.45 * mv * min(r, e) * (1.0 - max(r, e)); a = f; }
    gl_FragColor = vec4(r, mix(s.g, p, ka) + d, max(s.b * kp + d, 0.8 * p), a);
  }`;
''')
between("  // the print: the plate with this moment on it", "  const fsChr = `", r'''  // the print: the flashes with this moment on them, or the open shutter with its wake, or both joined; a soft glow round
  // the brightest streaks, solarised if asked, in silver gelatin. Read and written like fsDof
''')
swap("  uniform sampler2D src, dep, rmd, st;\n  uniform sampler2D lns;\n  uniform float hasDep, amt, drg, sol, seed, fr, lin;\n",
     "  uniform sampler2D src, dep, st;\n  uniform sampler2D lns;\n  uniform float hasDep, amt, shu, sol, fr, lin;\n")
between("  float LIVE(vec2 q, vec2 u){", "  float hash(vec2 p){", r'''  // two lights on one plate: the stronger, and a little of the weaker, so nothing burns out
  float two(float a, float b, float k){ float h = max(a, b); return h + k * min(a, b) * (1.0 - h); }
  float OPEN(vec4 s){ return 1.0 - (1.0 - 0.95 * s.g) * (1.0 - 0.72 * s.b); }
  float LIVE(vec2 q){
    vec4 s = texture2D(st, clamp(q, vec2(0.0), vec2(1.0)));
    float f = FIG(q), a = two(0.88 * f, s.r, 0.3 * smoothstep(0.06, 0.30, abs(f - s.a))) * (1.0 - smoothstep(0.45, 0.95, shu)), b = OPEN(s) * smoothstep(0.0, 0.6, shu);
    return two(a, b, 0.35); }
''')
swap("    float v = LIVE(q, q);\n", '''    float v = LIVE(q);
    if (shu > 0.02) { float glow = 0.0; vec2 r = vec2(0.018, 0.018 * px.y / px.x);
      for (int i = 0; i < 8; i++) { float an = float(i) * 0.785398 + 0.3; vec2 o = vec2(cos(an), sin(an)) * r;
        glow += max(OPEN(texture2D(st, clamp(q + o, 0.0, 1.0))) - 0.72, 0.0) + max(OPEN(texture2D(st, clamp(q + o * 2.0, 0.0, 1.0))) - 0.72, 0.0); }
      v = clamp(v + glow / 16.0 * 0.6 * shu * (1.0 - v), 0.0, 1.0); }
''')
swap("float gx = LIVE(q + dx, q + dx) - LIVE(q - dx, q - dx), gy = LIVE(q + dy, q + dy) - LIVE(q - dy, q - dy);",
     "float gx = LIVE(q + dx) - LIVE(q - dx), gy = LIVE(q + dy) - LIVE(q - dy);")
between("    // albumen print: a dark brown shed", "    gl_FragColor = vec4(mix(pic, clamp(col, 0.0, 1.0), amt), 1.0);\n",
        "    v = pow(clamp(1.12 * v * (1.0 - 0.1 * v * v * v * v), 0.0, 1.0), 1.3);\n    vec3 col = vec3(0.97 * v + 0.035, 0.96 * v + 0.03, 0.94 * v + 0.03);   // silver gelatin\n")
between("  // Photodynamism. The state, read where", "  // Autochrome", "")

# programs
swap("progChrS, progChr, progPdS, progPd, ", "progChrS, progChr, ")
s, n = re.subn(r"progPdS = mkProg\(fsPdS\);.*?(?=prog(?!Pd))", "", s)
if n != 1:
    raise SystemExit(f'pd programs: {n}')
s, n = re.subn(r"    UP[sd] = \{\}; .*\n", "", s)
if n != 2:
    raise SystemExit(f'pd uniforms: {n}')
s, n = re.subn(r"  let progPdS = null.*\n", "", s)
if n != 1:
    raise SystemExit(f'pd state: {n}')
swap("['src','dep','rmd','st','hasDep','expo','reset','dk','est','ins']", "['src','dep','st','hasDep','expo','reset','est','kp','ka','dth','fr','hi','ins']")
swap("['src','dep','rmd','st','lns','hasDep','amt','drg','sol','seed','fr','lin','ins','px']", "['src','dep','st','lns','hasDep','amt','shu','sol','fr','lin','hi','ins','px']")
swap("chrPrev = null, chrT = -1, chrEb = -1, chrPb = -1, chrSeed = 0, chrN = 0;", "chrPrev = null, chrT = -1, chrEb = -1, chrHi = 0.75, chrN = 0;")
swap(" + '|' + (P.pdy || 0) + '|' + (P.pdyw || 0)", " + '|' + (P.chrt == null ? 0.5 : P.chrt)")
swap("((P.chr || 0) > 0 || (P.pdy || 0) > 0)", "((P.chr || 0) > 0)", 3)
swap("P.chr > 0 || P.pdy > 0 || ", "P.chr > 0 || ")

# how bright the people are (the 97th percentile of their own tones), on a small copy
swap("        if (!PO.tex) PO.tex = mkTex();\n", '''        try {   // how bright they are, on a small copy: dark clips get a longer exposure
          if (!PO.kx) { PO.k = document.createElement('canvas'); PO.k.width = PO.k.height = 48; PO.kx = PO.k.getContext('2d', {willReadFrequently: true}); }
          PO.kx.drawImage(PO.c, 0, 0, 48, 48); const d = PO.kx.getImageData(0, 0, 48, 48).data, l = [];
          for (let y = 0; y < 48; y++) for (let x = 0; x < 48; x++) if (mk[Math.floor((y + 0.5) * mh / 48) * mw + Math.floor((x + 0.5) * mw / 48)] > 160) { const i = (y * 48 + x) * 4; l.push(d[i] * 0.299 + d[i + 1] * 0.587 + d[i + 2] * 0.114); }
          PO.hi = l.length > 5 ? l.sort((p, q) => p - q)[Math.floor(l.length * 0.97)] / 255 : null;
        } catch (e) {}
        if (!PO.tex) PO.tex = mkTex();
''')

# the run
swap("        // Chronophotography: the state (plate, plate with drag, smear) ping-pongs; the print replaces the frame\n",
     "        // Chronophotography: the state (flashes, open shutter, wake) ping-pongs; the print replaces the frame\n")
between("        // an exposure every 0.24 s of the clip's own time;", "        // Lines: every exposure's lines stay", '''        // a flash every 0.24 s of the clip's own time; a fresh plate at a cut, on a seek or a restart
        const t = hasVideo ? (vf ? vf.t : video.currentTime) : 0, eb = Math.floor(t / 0.24);
        const reset = chrT < 0 || accFresh || t < chrT - 0.05 || t > chrT + 1 || cutAge === 0;
        const expo = reset || eb !== chrEb;
        const dt = reset ? 0 : Math.max(0, Math.min(0.25, t - chrT)), tr = 0.35 * Math.exp(2.6 * (P.chrt == null ? 0.5 : P.chrt)), shu = Math.min(1, P.chrd || 0);
        { const h = hd && PO.hi != null ? Math.min(0.88, Math.max(0.26, PO.hi)) : 0.75; chrHi = reset ? h : chrHi + (h - chrHi) * (1 - Math.exp(-dt / 0.5)); }
        chrEb = eb; chrT = t; chrN++;
''')
swap("          if (reset) PO.px.clearRect(0, 0, LW, LH);\n",
     "          if (reset) PO.px.clearRect(0, 0, LW, LH);\n"
     "          else if (expo) { PO.px.globalCompositeOperation = 'destination-out'; PO.px.globalAlpha = 1 - Math.exp(-0.24 / tr); PO.px.fillRect(0, 0, LW, LH); PO.px.globalCompositeOperation = 'source-over'; PO.px.globalAlpha = 1; }\n")
swap("        const rmdT = chrRow || srcNow;\n        gl.useProgram(progChrS);", "        gl.useProgram(progChrS);")
swap("        gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, rmdT);\n", "")
swap(" gl.uniform1i(UCs.rmd, 4);", "")
swap(" gl.uniform1i(UCh.rmd, 4);", "")
swap("hd ? 0.6 * Math.min(1, Math.max(0.25, 0.2 / Math.max(0.001, PO.cov || 0))) : 0.6", "hd ? 0.78 * Math.min(1, Math.max(0.4, 0.25 / Math.max(0.001, PO.cov || 0))) : 0.6")
swap("gl.uniform1f(UCs.dk, dk);", "gl.uniform1f(UCs.kp, Math.exp(-dt / tr)); gl.uniform1f(UCs.ka, 1 - Math.exp(-dt / (0.18 + 0.14 * shu))); gl.uniform1f(UCs.dth, dt > 0 ? 1 : 0); gl.uniform1f(UCs.fr, chrN % 997); gl.uniform1f(UCs.hi, chrHi);")
swap("gl.uniform1f(UCh.drg, P.chrd || 0);", "gl.uniform1f(UCh.shu, shu); gl.uniform1f(UCh.hi, chrHi);")
swap("gl.uniform1f(UCh.seed, chrSeed); ", "")
between("      if (!showOrig && (P.pdy || 0) > 0) {", "      if (!showOrig && (P.aut || 0) > 0) {", "")

# changelog
swap("      <li><b>22 Dec 2026 · Autochrome: pale skies</b>.",
     "      <li><b>23 Dec 2026 · Chronophotography: one shutter</b>. Chronophotography and Photodynamism are now one preset. <b>Shutter</b> goes from separate flashes to a shutter that never closes, with the poses joined by smears in between; <b>Trail</b> sets how long they stay. The print is silver on black instead of sepia. Someone standing still no longer burns out, dark clips no longer sink into the black, and earlier poses fade instead of vanishing all at once. Saved looks that used Photodynamism open with the shutter fully open.</li>\n"
     "      <li><b>22 Dec 2026 · Autochrome: pale skies</b>.")

left = [w for w in ('pdyw', 'progPd', 'pdFB', 'UPd', 'fsPd', 'pdFig', 'chrSeed', 'chrPb') if w in s and w != 'pdyw']
if left:
    raise SystemExit(f'left behind: {left}')
open(dst, 'w', encoding='utf-8').write(s)
