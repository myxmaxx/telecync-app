"""091 · Title removed.
The user: titles need to be cut. Every change made by 088 (Title behind the person) is undone, in reverse order: the
Title tab and its text box, the lettering pass, the extra Google fonts and the pose model's use for titles. The saved
title text (localStorage 'tcTitle') is cleared.

usage: python3 091-remove-title.py in.html out.html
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


swap('      <li><b>16 Dec 2026 · Title behind the person</b>. A new Adjust tab, <b>Title</b>: type a title and the person stands in front of it, their head and shoulders passing over the letters, like a magazine cover, through a whole clip. Choose the height, size, typeface and colour, and how much the person covers it. The title takes the grain and colour of the look, and stays when you change preset.</li>\n      <li><b>16 Dec 2026 · Photodynamism</b>.',
     '      <li><b>16 Dec 2026 · Photodynamism</b>.')
swap('      if (!showOrig && (P.ttl || 0) > 0 && TT.text.trim()) {\n        // Title: the lettering, the person back over it (under the film effects, so it takes the grain and grade)\n        const beh = P.ttlb == null ? 1 : P.ttlb;\n        if (beh > 0) { if (!PO.loading) poLoad(); if (PO.lm && !vf && up && !PO.busy && performance.now() - PO.lt > 90) { PO.lt = performance.now(); poRun(up); } }\n        ttlDraw(srcW, srcH);\n        if (!ttlFB || ttlFB.w !== accW || ttlFB.h !== accH) { ttlFB = mkFB(accW, accH); ttlFB.w = accW; ttlFB.h = accH; }\n        const hm = beh > 0 && !!(PO.have && PO.tex);\n        gl.useProgram(progTtl); gl.bindFramebuffer(gl.FRAMEBUFFER, ttlFB.f); gl.viewport(0, 0, accW, accH);\n        gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, TT.tex);\n        gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, hm ? PO.tex : TT.tex);\n        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);\n        gl.uniform1i(UTt.src, 0); gl.uniform1i(UTt.txt, 7); gl.uniform1i(UTt.msk, 5);\n        gl.uniform1f(UTt.amt, Math.min(1, P.ttl)); gl.uniform1f(UTt.beh, beh); gl.uniform1f(UTt.hasM, hm ? 1 : 0);\n        gl.uniform2f(UTt.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH)); gl.uniform2f(UTt.px, 1 / Math.max(1, accW), 1 / Math.max(1, accH));\n        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);\n        srcNow = ttlFB.t;\n        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);\n      }\n      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;\n      if (vhOn) vhsLow(srcNow, accW, accH);',
     '      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;\n      if (vhOn) vhsLow(srcNow, accW, accH);')
swap("+ '|' + (P.pdy || 0) + '|' + (P.pdyw || 0) + '|' + (P.ttl || 0) + '|' + (P.ttly || 0) + '|' + (P.ttls || 0) + '|' + (P.ttlb || 0) + '|' + (P.ttlf || 0) + '|' + (P.ttlc || 0) + '|' + TT.ver;",
     "+ '|' + (P.pdy || 0) + '|' + (P.pdyw || 0);")
swap('          if ((P.chr || 0) > 0 || (P.pdy || 0) > 0 || ((P.ttl || 0) > 0 && (P.ttlb || 0) > 0 && TT.text.trim())) { await poLoad();',
     '          if ((P.chr || 0) > 0 || (P.pdy || 0) > 0) { await poLoad();')
swap('    if (PO.dirty) { PO.dirty = false; if (((P.chr || 0) > 0 || (P.pdy || 0) > 0 || ((P.ttl || 0) > 0 && (P.ttlb || 0) > 0)) && (!hasVideo || video.paused) && !vf) changed = true; }',
     '    if (PO.dirty) { PO.dirty = false; if (((P.chr || 0) > 0 || (P.pdy || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }')
swap('  let progTtl = null, UTt = null, ttlFB = null; // Title\n  const TT_FONTS = [[\'400\', \'Anton\'], [\'700\', \'Playfair Display\'], [\'600\', \'Cormorant Garamond\'], [\'400\', \'Michroma\'], [\'400\', \'VT323\']];\n  const TT_COLS = [\'#f5ecdc\', \'#ffffff\', \'#141210\', \'#c81e1e\', \'#d4af5a\'];\n  // draws the title on its canvas, only when something about it changed\n  function ttlDraw(w, h){\n    const L = Math.max(w, h), k = L > 1920 ? 1920 / L : 1, cw = Math.max(16, Math.round(w * k)), ch = Math.max(16, Math.round(h * k));\n    const fi = Math.min(4, Math.floor((P.ttlf || 0) * 5 + 1e-6)), ci = Math.min(4, Math.floor((P.ttlc || 0) * 5 + 1e-6));\n    const [wt, fam] = TT_FONTS[fi], f100 = wt + \' 100px "\' + fam + \'"\';\n    const ok = !document.fonts || document.fonts.check(f100);\n    const key = [TT.text, fi, ci, P.ttly, P.ttls, cw, ch, ok].join(\'|\');\n    if (key === TT.key) return;\n    TT.key = key;\n    if (!ok && document.fonts) document.fonts.load(f100).then(() => { TT.key = \'\'; imgDirty = true; }).catch(() => {});\n    if (TT.c.width !== cw || TT.c.height !== ch) { TT.c.width = cw; TT.c.height = ch; }\n    const x = TT.x, t = TT.text.trim();\n    x.clearRect(0, 0, cw, ch);\n    if (t) {\n      x.font = f100; const m = x.measureText(t), tw = Math.max(1, m.width);\n      const frac = 0.4 + 0.58 * (P.ttls == null ? 0.8 : P.ttls);\n      const sz = Math.min(100 * cw * frac / tw, ch * 0.42);\n      x.font = wt + \' \' + sz.toFixed(1) + \'px "\' + fam + \'"\';\n      x.textAlign = \'center\'; x.textBaseline = \'middle\'; x.fillStyle = TT_COLS[ci];\n      x.fillText(t, cw / 2, ch * (0.08 + 0.84 * (P.ttly == null ? 0.3 : P.ttly)));\n    }\n    if (!TT.tex) TT.tex = mkTex();\n    gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, TT.tex);\n    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, TT.c);\n    gl.activeTexture(gl.TEXTURE0);\n  }\n  let progPdS = null, progPd = null,',
     '  let progPdS = null, progPd = null,')
swap("    UTt = {}; ['src','txt','msk','amt','beh','hasM','ins','px'].forEach(n => UTt[n] = gl.getUniformLocation(progTtl, n));\n    UPs = {}; ['src','dep','st','hasDep','reset','ka','kg','ins'].forEach(",
     "    UPs = {}; ['src','dep','st','hasDep','reset','ka','kg','ins'].forEach(")
swap('progChrS, progChr, progPdS, progPd, progTtl,',
     'progChrS, progChr, progPdS, progPd,')
swap("progPdS = mkProg(fsPdS); progPd = mkProg(fsPd); pdFB = null; progTtl = mkProg(fsTtl); ttlFB = null; TT.key = '';",
     'progPdS = mkProg(fsPdS); progPd = mkProg(fsPd); pdFB = null;')
swap("  // Title: the lettering (TT.tex, drawn on a canvas) over the picture, and the person (the pose model's mask) back over\n  // the lettering, with their faint shadow on it. Read and written like fsDof\n  const fsTtl = `\n  precision highp float;\n  varying vec2 uv;\n  uniform sampler2D src, txt, msk;\n  uniform float amt, beh, hasM;\n  uniform vec2 ins, px;\n  vec2 C(vec2 q){ return clamp(q, ins, 1.0 - ins); }\n  float MK(vec2 q){ return hasM > 0.5 ? smoothstep(0.35, 0.65, texture2D(msk, clamp(q, vec2(0.0), vec2(1.0))).r) : 0.0; }\n  void main(){\n    vec2 q = vec2(uv.x, 1.0 - uv.y);\n    vec3 pic = texture2D(src, C(q)).rgb;\n    vec4 t = texture2D(txt, q);\n    float a = t.a * amt;\n    if (a > 0.001 && beh > 0.0) {\n      float sh = 0.0; vec2 r = vec2(0.012, 0.012 * px.y / px.x), o = vec2(-0.008, 0.0);   // the shadow falls to the right\n      for (int i = 0; i < 8; i++) { float an = float(i) * 0.785398; sh += MK(q + o + vec2(cos(an), sin(an)) * r); }\n      t.rgb *= 1.0 - 0.35 * beh * sh / 8.0;\n      a *= 1.0 - beh * MK(q);\n    }\n    gl_FragColor = vec4(mix(pic, t.rgb, a), 1.0);\n  }`;\n  const fsDof = `",
     '  const fsDof = `')
swap('  // Title: the text box at the top of its tab\n  var TT = {text: \'\', ver: 0, c: document.createElement(\'canvas\'), x: null, tex: null, key: \'\'};\n  TT.x = TT.c.getContext(\'2d\');\n  try { TT.text = localStorage.getItem(\'tcTitle\') || \'\'; } catch (e) {}\n  { const gi = groups.findIndex(g => g[0] === \'Title\');\n    if (gi >= 0) { const r = document.createElement(\'div\'); r.className = \'row ttlRow\';\n      r.innerHTML = \'<input id="ttlText" type="text" maxlength="60" placeholder="Type a title" autocomplete="off" enterkeyhint="done" aria-label="Title text" style="flex:1;min-width:0;font:inherit;padding:8px 10px;border-radius:8px;border:1px solid rgba(255,255,255,.22);background:rgba(0,0,0,.3);color:inherit">\';\n      pages[gi].insertBefore(r, pages[gi].firstChild);\n      const ti = r.querySelector(\'input\'); ti.value = TT.text;\n      ti.addEventListener(\'input\', () => { TT.text = ti.value; TT.ver++; try { localStorage.setItem(\'tcTitle\', TT.text); } catch (e) {}\n        if (TT.text.trim() && !(P.ttl > 0)) setP(\'ttl\', 1); imgDirty = true; });\n      ti.addEventListener(\'keydown\', e => { if (e.key === \'Enter\') ti.blur(); }); } }\n  // Adjust tabs follow the preset group: Picture plus that group\'s tabs',
     "  // Adjust tabs follow the preset group: Picture plus that group's tabs")
swap('"ttl": "A title behind the person, like a magazine cover: type it in the box above, and the person stands in front of the letters, their head and shoulders passing over them. It follows them through a clip. <b>Finds the person with the same small pose model as Chronophotography (about 20 MB the first time, then offline, on your device).</b> The title takes the grain and colour of the look. It stays when you change preset.", "ttly": "Where the title sits: 0 at the top, 100 at the bottom. Put it where the head overlaps only part of it, so it still reads.", "ttls": "How much of the width the title spans.", "ttlb": "How much the person covers the title: 100 stands them fully in front of it, 0 puts the title over them.", "ttlf": "The typeface: 0 Anton, a tall heavy cover type; 20 Playfair Display; 40 Cormorant Garamond, a classic serif; 60 Michroma; 80 and up VT323, a screen type.", "ttlc": "The colour: 0 cream, 20 white, 40 black, 60 red, 80 and up gold.", "chrl": "',
     '"chrl": "')
swap('    const ks = Object.keys(Z).filter(k => !LENS.includes(k) && !TITLE.includes(k)),',
     '    const ks = Object.keys(Z).filter(k => !LENS.includes(k)),')
swap("  $('resetAll').onclick = () => { LENS.forEach(k => P[k] = 0); P.ttl = 0; setChan(0, true); };",
     "  $('resetAll').onclick = () => { LENS.forEach(k => P[k] = 0); setChan(0, true); };")
swap("  const TITLE = ['ttl', 'ttly', 'ttls', 'ttlb', 'ttlf', 'ttlc'];\n  const withLens = o => { const l = {}; LENS.forEach(k => l[k] = P[k] || 0); TITLE.forEach(k => l[k] = P[k] == null ? Z[k] : P[k]); return Object.assign({}, o, l); };",
     '  const withLens = o => { const l = {}; LENS.forEach(k => l[k] = P[k] || 0); return Object.assign({}, o, l); };')
swap("'Lossy':'Lossy','Lens':'*','Title':'*','Sound':'*'};",
     "'Lossy':'Lossy','Lens':'*','Sound':'*'};")
swap("'Sound':'Sound','Film':'Film','Motion & B&W':'Motion & B&W','Lens':'Lens','Title':'Title'};",
     "'Sound':'Sound','Film':'Film','Motion & B&W':'Motion & B&W','Lens':'Lens'};")
swap('tdof:0,tfoc:0,tpull:0,tbok:0,tswl:0,ttl:0,ttly:.3,ttls:.8,ttlb:1,ttlf:0,ttlc:0};',
     'tdof:0,tfoc:0,tpull:0,tbok:0,tswl:0};')
swap("    ['Title', [\n      ['ttl',      'Title',              0, 1,   0.01],\n      ['ttly',     'Height',             0, 1,   0.01],\n      ['ttls',     'Size',               0, 1,   0.01],\n      ['ttlb',     'Behind the person',  0, 1,   0.01],\n      ['ttlf',     'Typeface',           0, 1,   0.2],\n      ['ttlc',     'Colour',             0, 1,   0.2],\n    ]],\n    ['Lens', [\n      ['tdof',     'Depth of field',     0, 1,   0.01],",
     "    ['Lens', [\n      ['tdof',     'Depth of field',     0, 1,   0.01],")
swap('family=Inter+Tight:wght@400;500&family=Inter:wght@400;500&family=Anton&family=Playfair+Display:wght@700&family=Cormorant+Garamond:wght@600&display=swap',
     'family=Inter+Tight:wght@400;500&family=Inter:wght@400;500&display=swap')
# the saved title text goes too
swap("  // Adjust tabs follow the preset group: Picture plus that group's tabs",
     "  try { localStorage.removeItem('tcTitle'); } catch (e) {}   // the Title tab is gone (091)\n  // Adjust tabs follow the preset group: Picture plus that group's tabs")
swap("      <li><b>17 Dec 2026 · Print (2383)</b>.",
     "      <li><b>17 Dec 2026 · Title removed</b>. The Title tab is gone.</li>\n      <li><b>17 Dec 2026 · Print (2383)</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
