"""088 · Title: text behind the person.
A title set large across the frame, with the person laid back over it, so the letters pass behind their head and
shoulders, like a magazine cover (mocked on 7040, 6938 and 6378). The person comes from the pose model's mask (as
Chronophotography); a faint shadow of the person falls on the letters, so they sit behind rather than look cut out.
The title goes in under the film effects (after Rayograph, Caravaggio, Chronophotography and Photodynamism, before
pass 1), so it takes the grain and grade with the picture. It follows the person every frame of a clip.
A new Adjust tab, Title, shown with every preset group, kept when a preset, a look or Randomise is chosen (as Lens):
- a text box (kept on the device), then Title (strength; typing turns it on), Height (top .. bottom), Size (how much
  of the width it spans), Behind the person (0 in front .. 1 fully behind), Typeface (Anton, Playfair Display,
  Cormorant Garamond, Michroma, VT323), Colour (cream, white, black, red, gold).
Fonts from Google Fonts, as the app's own.

usage: python3 088-title.py in.html out.html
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


# ---- fonts ----
swap("family=Inter+Tight:wght@400;500&family=Inter:wght@400;500&display=swap",
     "family=Inter+Tight:wght@400;500&family=Inter:wght@400;500&family=Anton&family=Playfair+Display:wght@700&family=Cormorant+Garamond:wght@600&display=swap")

# ---- the tab and its controls ----
swap("""    ['Lens', [
      ['tdof',     'Depth of field',     0, 1,   0.01],""",
     """    ['Title', [
      ['ttl',      'Title',              0, 1,   0.01],
      ['ttly',     'Height',             0, 1,   0.01],
      ['ttls',     'Size',               0, 1,   0.01],
      ['ttlb',     'Behind the person',  0, 1,   0.01],
      ['ttlf',     'Typeface',           0, 1,   0.2],
      ['ttlc',     'Colour',             0, 1,   0.2],
    ]],
    ['Lens', [
      ['tdof',     'Depth of field',     0, 1,   0.01],""")
swap("tdof:0,tfoc:0,tpull:0,tbok:0,tswl:0};", "tdof:0,tfoc:0,tpull:0,tbok:0,tswl:0,ttl:0,ttly:.3,ttls:.8,ttlb:1,ttlf:0,ttlc:0};")
swap("'Sound':'Sound','Film':'Film','Motion & B&W':'Motion & B&W','Lens':'Lens'};", "'Sound':'Sound','Film':'Film','Motion & B&W':'Motion & B&W','Lens':'Lens','Title':'Title'};")
swap("'Lossy':'Lossy','Lens':'*','Sound':'*'};", "'Lossy':'Lossy','Lens':'*','Title':'*','Sound':'*'};")
# kept across presets, looks and Randomise, like Lens; Reset turns the title off
swap("  const withLens = o => { const l = {}; LENS.forEach(k => l[k] = P[k] || 0); return Object.assign({}, o, l); };",
     "  const TITLE = ['ttl', 'ttly', 'ttls', 'ttlb', 'ttlf', 'ttlc'];\n"
     "  const withLens = o => { const l = {}; LENS.forEach(k => l[k] = P[k] || 0); TITLE.forEach(k => l[k] = P[k] == null ? Z[k] : P[k]); return Object.assign({}, o, l); };")
swap("  $('resetAll').onclick = () => { LENS.forEach(k => P[k] = 0); setChan(0, true); };",
     "  $('resetAll').onclick = () => { LENS.forEach(k => P[k] = 0); P.ttl = 0; setChan(0, true); };")
swap("    const ks = Object.keys(Z).filter(k => !LENS.includes(k)),", "    const ks = Object.keys(Z).filter(k => !LENS.includes(k) && !TITLE.includes(k)),")
swap('"chrl": "',
     '"ttl": "A title behind the person, like a magazine cover: type it in the box above, and the person stands in front of the letters, their head and shoulders passing over them. It follows them through a clip. <b>Finds the person with the same small pose model as Chronophotography (about 20 MB the first time, then offline, on your device).</b> The title takes the grain and colour of the look. It stays when you change preset.", '
     '"ttly": "Where the title sits: 0 at the top, 100 at the bottom. Put it where the head overlaps only part of it, so it still reads.", '
     '"ttls": "How much of the width the title spans.", '
     '"ttlb": "How much the person covers the title: 100 stands them fully in front of it, 0 puts the title over them.", '
     '"ttlf": "The typeface: 0 Anton, a tall heavy cover type; 20 Playfair Display; 40 Cormorant Garamond, a classic serif; 60 Michroma; 80 and up VT323, a screen type.", '
     '"ttlc": "The colour: 0 cream, 20 white, 40 black, 60 red, 80 and up gold.", '
     '"chrl": "')
# the text box, at the top of the Title tab (kept on the device)
swap("  // Adjust tabs follow the preset group: Picture plus that group's tabs",
     """  // Title: the text box at the top of its tab
  var TT = {text: '', ver: 0, c: document.createElement('canvas'), x: null, tex: null, key: ''};
  TT.x = TT.c.getContext('2d');
  try { TT.text = localStorage.getItem('tcTitle') || ''; } catch (e) {}
  { const gi = groups.findIndex(g => g[0] === 'Title');
    if (gi >= 0) { const r = document.createElement('div'); r.className = 'row ttlRow';
      r.innerHTML = '<input id="ttlText" type="text" maxlength="60" placeholder="Type a title" autocomplete="off" enterkeyhint="done" aria-label="Title text" style="flex:1;min-width:0;font:inherit;padding:8px 10px;border-radius:8px;border:1px solid rgba(255,255,255,.22);background:rgba(0,0,0,.3);color:inherit">';
      pages[gi].insertBefore(r, pages[gi].firstChild);
      const ti = r.querySelector('input'); ti.value = TT.text;
      ti.addEventListener('input', () => { TT.text = ti.value; TT.ver++; try { localStorage.setItem('tcTitle', TT.text); } catch (e) {}
        if (TT.text.trim() && !(P.ttl > 0)) setP('ttl', 1); imgDirty = true; });
      ti.addEventListener('keydown', e => { if (e.key === 'Enter') ti.blur(); }); } }
  // Adjust tabs follow the preset group: Picture plus that group's tabs""")

# ---- the pass ----
swap("  const fsDof = `",
     """  // Title: the lettering (TT.tex, drawn on a canvas) over the picture, and the person (the pose model's mask) back over
  // the lettering, with their faint shadow on it. Read and written like fsDof
  const fsTtl = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, txt, msk;
  uniform float amt, beh, hasM;
  uniform vec2 ins, px;
  vec2 C(vec2 q){ return clamp(q, ins, 1.0 - ins); }
  float MK(vec2 q){ return hasM > 0.5 ? smoothstep(0.35, 0.65, texture2D(msk, clamp(q, vec2(0.0), vec2(1.0))).r) : 0.0; }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y);
    vec3 pic = texture2D(src, C(q)).rgb;
    vec4 t = texture2D(txt, q);
    float a = t.a * amt;
    if (a > 0.001 && beh > 0.0) {
      float sh = 0.0; vec2 r = vec2(0.012, 0.012 * px.y / px.x), o = vec2(-0.008, 0.0);   // the shadow falls to the right
      for (int i = 0; i < 8; i++) { float an = float(i) * 0.785398; sh += MK(q + o + vec2(cos(an), sin(an)) * r); }
      t.rgb *= 1.0 - 0.35 * beh * sh / 8.0;
      a *= 1.0 - beh * MK(q);
    }
    gl_FragColor = vec4(mix(pic, t.rgb, a), 1.0);
  }`;
  const fsDof = `""")
swap("progPdS = mkProg(fsPdS); progPd = mkProg(fsPd); pdFB = null;", "progPdS = mkProg(fsPdS); progPd = mkProg(fsPd); pdFB = null; progTtl = mkProg(fsTtl); ttlFB = null; TT.key = '';")
swap("progChrS, progChr, progPdS, progPd,", "progChrS, progChr, progPdS, progPd, progTtl,")
swap("    UPs = {}; ['src','dep','st','hasDep','reset','ka','kg','ins'].forEach(",
     "    UTt = {}; ['src','txt','msk','amt','beh','hasM','ins','px'].forEach(n => UTt[n] = gl.getUniformLocation(progTtl, n));\n"
     "    UPs = {}; ['src','dep','st','hasDep','reset','ka','kg','ins'].forEach(")
swap("  let progPdS = null, progPd = null,",
     """  let progTtl = null, UTt = null, ttlFB = null; // Title
  const TT_FONTS = [['400', 'Anton'], ['700', 'Playfair Display'], ['600', 'Cormorant Garamond'], ['400', 'Michroma'], ['400', 'VT323']];
  const TT_COLS = ['#f5ecdc', '#ffffff', '#141210', '#c81e1e', '#d4af5a'];
  // draws the title on its canvas, only when something about it changed
  function ttlDraw(w, h){
    const L = Math.max(w, h), k = L > 1920 ? 1920 / L : 1, cw = Math.max(16, Math.round(w * k)), ch = Math.max(16, Math.round(h * k));
    const fi = Math.min(4, Math.floor((P.ttlf || 0) * 5 + 1e-6)), ci = Math.min(4, Math.floor((P.ttlc || 0) * 5 + 1e-6));
    const [wt, fam] = TT_FONTS[fi], f100 = wt + ' 100px "' + fam + '"';
    const ok = !document.fonts || document.fonts.check(f100);
    const key = [TT.text, fi, ci, P.ttly, P.ttls, cw, ch, ok].join('|');
    if (key === TT.key) return;
    TT.key = key;
    if (!ok && document.fonts) document.fonts.load(f100).then(() => { TT.key = ''; imgDirty = true; }).catch(() => {});
    if (TT.c.width !== cw || TT.c.height !== ch) { TT.c.width = cw; TT.c.height = ch; }
    const x = TT.x, t = TT.text.trim();
    x.clearRect(0, 0, cw, ch);
    if (t) {
      x.font = f100; const m = x.measureText(t), tw = Math.max(1, m.width);
      const frac = 0.4 + 0.58 * (P.ttls == null ? 0.8 : P.ttls);
      const sz = Math.min(100 * cw * frac / tw, ch * 0.42);
      x.font = wt + ' ' + sz.toFixed(1) + 'px "' + fam + '"';
      x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = TT_COLS[ci];
      x.fillText(t, cw / 2, ch * (0.08 + 0.84 * (P.ttly == null ? 0.3 : P.ttly)));
    }
    if (!TT.tex) TT.tex = mkTex();
    gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, TT.tex);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, TT.c);
    gl.activeTexture(gl.TEXTURE0);
  }
  let progPdS = null, progPd = null,""")

# ---- the pose model runs for the title too; redraws; exports; the pass key ----
swap("    if (PO.dirty) { PO.dirty = false; if (((P.chr || 0) > 0 || (P.pdy || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }",
     "    if (PO.dirty) { PO.dirty = false; if (((P.chr || 0) > 0 || (P.pdy || 0) > 0 || ((P.ttl || 0) > 0 && (P.ttlb || 0) > 0)) && (!hasVideo || video.paused) && !vf) changed = true; }")
swap("          if ((P.chr || 0) > 0 || (P.pdy || 0) > 0) { await poLoad();",
     "          if ((P.chr || 0) > 0 || (P.pdy || 0) > 0 || ((P.ttl || 0) > 0 && (P.ttlb || 0) > 0 && TT.text.trim())) { await poLoad();")
swap("+ '|' + (P.pdy || 0) + '|' + (P.pdyw || 0);",
     "+ '|' + (P.pdy || 0) + '|' + (P.pdyw || 0) + '|' + (P.ttl || 0) + '|' + (P.ttly || 0) + '|' + (P.ttls || 0) + '|' + (P.ttlb || 0) + '|' + (P.ttlf || 0) + '|' + (P.ttlc || 0) + '|' + TT.ver;")
swap("""      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;
      if (vhOn) vhsLow(srcNow, accW, accH);""",
     """      if (!showOrig && (P.ttl || 0) > 0 && TT.text.trim()) {
        // Title: the lettering, the person back over it (under the film effects, so it takes the grain and grade)
        const beh = P.ttlb == null ? 1 : P.ttlb;
        if (beh > 0) { if (!PO.loading) poLoad(); if (PO.lm && !vf && up && !PO.busy && performance.now() - PO.lt > 90) { PO.lt = performance.now(); poRun(up); } }
        ttlDraw(srcW, srcH);
        if (!ttlFB || ttlFB.w !== accW || ttlFB.h !== accH) { ttlFB = mkFB(accW, accH); ttlFB.w = accW; ttlFB.h = accH; }
        const hm = beh > 0 && !!(PO.have && PO.tex);
        gl.useProgram(progTtl); gl.bindFramebuffer(gl.FRAMEBUFFER, ttlFB.f); gl.viewport(0, 0, accW, accH);
        gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, TT.tex);
        gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, hm ? PO.tex : TT.tex);
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
        gl.uniform1i(UTt.src, 0); gl.uniform1i(UTt.txt, 7); gl.uniform1i(UTt.msk, 5);
        gl.uniform1f(UTt.amt, Math.min(1, P.ttl)); gl.uniform1f(UTt.beh, beh); gl.uniform1f(UTt.hasM, hm ? 1 : 0);
        gl.uniform2f(UTt.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH)); gl.uniform2f(UTt.px, 1 / Math.max(1, accW), 1 / Math.max(1, accH));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        srcNow = ttlFB.t;
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
      }
      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;
      if (vhOn) vhsLow(srcNow, accW, accH);""")

swap("      <li><b>16 Dec 2026 · Photodynamism</b>.",
     "      <li><b>16 Dec 2026 · Title behind the person</b>. A new Adjust tab, <b>Title</b>: type a title and the person stands in front of it, their head and shoulders passing over the letters, like a magazine cover, through a whole clip. Choose the height, size, typeface and colour, and how much the person covers it. The title takes the grain and colour of the look, and stays when you change preset.</li>\n"
     "      <li><b>16 Dec 2026 · Photodynamism</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
