r"""155 · For the live app: a new green, and the presets window as a fluorescent display (the user, 29 Dec 2026: "Right now the only thing I'd add
to the app is the change of the colour green and the presets window."; 144 and 145: "They should go too"). Goes on after 145, in the app chain only:
146 to 154, the new design, belong to the new app and already have both. The app keeps its layout and its keys.
usage: 155-green-and-window.py in.html out.html"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
def swap(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)

# ---------------------------------------------------------------- the window: number and name behind one glass, all of its width; the small picture goes (the user, 30 Dec 2026: "You can remove the picture from the preset window")
swap('<div class="win pdisp" id="chDisp"><span class="n" id="chNum">01</span><span class="nm" id="chName">CRT Lines</span><img class="chth" id="chThumb" alt=""></div><button class="arrow" id="chPrev"', '<div class="win pdisp" id="chDisp" role="img"><canvas id="chTube" aria-hidden="true"></canvas><span class="nm" id="chName" hidden></span></div><button class="arrow" id="chPrev"')
swap("  // which map and grid draw a character:", r"""  function segPts(k){
    const [x1, y1, x2, y2] = SP[k], q = (SDIAG[k] ? 15 : ST) / 2, L = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / L, uy = (y2 - y1) / L, nx = -uy, ny = ux;
    return [[x1,y1],[x1+ux*q+nx*q,y1+uy*q+ny*q],[x2-ux*q+nx*q,y2-uy*q+ny*q],[x2,y2],[x2-ux*q-nx*q,y2-uy*q-ny*q],[x1+ux*q-nx*q,y1+uy*q-ny*q]];
  }
  let tubeSeed = 7; const tubeRnd = () => (tubeSeed = (tubeSeed * 16807) % 2147483647) / 2147483647;
  const tubeDigits = (tag, n, x, y, h, adv, grid, lean, hide) => {
    const k = h / SH, t = Math.tan(lean * Math.PI / 180), o = [];
    for (let q = 0; q < n; q++) for (const g of grid) o.push({key: tag + q + g, hide, p: [segPts(g).map(([a, b]) => [a*k + x + q*adv + (h/2 - b*k)*t, b*k + y])]});
    return o;
  };
  class Tube {
    constructor(cv){ this.cv = cv; this.c = cv.getContext('2d'); this.lv = {}; }
    mk(w, h){ const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); return [c, c.getContext('2d')]; }
    fill(g, i){
      if (!i.t) { g.fill(i.path); return; }
      g.font = `600 ${i.s}px Inter,sans-serif`; g.fillText(i.t, i.x, i.y);
      if (i.box) { const w = g.measureText(i.t).width; g.lineWidth = .9; g.strokeStyle = g.fillStyle; g.strokeRect(i.x - 3, i.y - i.s*.73 - 2.6, w + 6, i.s*.73 + 5.2); }
    }
    lay(L, w){
      if (this.L) this.L.items.forEach(i => { this.lv[i.key] = i.v; });   // keeps what is lit when the layout changes
      this.L = L; const d = Math.min(3, devicePixelRatio || 1), k = this.k = w / L.W * d, cv = this.cv;
      cv.width = Math.round(w * d); cv.height = Math.round(L.H * k); cv.style.height = (L.H * w / L.W) + 'px'; tubeSeed = 7;
      for (const i of L.items) {
        if (i.p) { i.path = new Path2D(); for (const q of i.p) { q.forEach(([x, y], n) => n ? i.path.lineTo(x, y) : i.path.moveTo(x, y)); i.path.closePath(); } }
        i.wear = 1 - .16 * tubeRnd()**2;
      }
      const W = cv.width, H = cv.height, rnd = tubeRnd; [this.E, this.e] = this.mk(W, H); this.G = [2, 4, 8, 20].map(q => this.mk(W / q, H / q));
      // the honeycomb mesh
      const [M, m] = this.mk(W, H); m.scale(k, k); m.beginPath(); for (const [a, b, c, e] of L.groups) m.rect(a, b, c - a, e - b); m.clip(); m.lineWidth = .42; m.strokeStyle = '#000'; m.beginPath();
      const r = 2.05, hx = r * Math.sqrt(3);
      for (let y = 0, n = 0; y < L.H + 4; y += r * 1.5, n++) for (let x = n % 2 ? hx / 2 : 0; x < L.W + 4; x += hx) for (let q = 0; q < 4; q++) { const a = Math.PI / 6 + q * Math.PI / 3; m[q ? 'lineTo' : 'moveTo'](x + r * Math.cos(a), y + r * Math.sin(a)); }
      m.stroke(); this.M = M;
      // everything that is there when nothing is lit
      const [B, b] = this.mk(W, H); b.scale(k, k); b.fillStyle = '#0d0b0a'; b.fillRect(0, 0, L.W, L.H);
      b.lineWidth = 1.3; b.strokeStyle = 'rgba(150,105,75,.10)';
      for (let n = 0; n < 22; n++) { let x = rnd() * L.W, y = rnd() * L.H; b.beginPath(); b.moveTo(x, y); for (let q = 0; q < 3; q++) { if (q % 2) y += (rnd() - .5) * 50; else x += (rnd() - .5) * 120; b.lineTo(x, y); } b.stroke(); }
      for (const i of L.items) if (!i.hide) { b.fillStyle = i.red ? '#40281f' : i.t ? '#3b3f3c' : '#2f3331'; this.fill(b, i); }
      const [N, nn] = this.mk(W / 2, H / 2), im = nn.createImageData(N.width, N.height);
      for (let q = 0; q < im.data.length; q += 4) { im.data[q] = im.data[q+1] = im.data[q+2] = rnd() * 255; im.data[q+3] = 26; }
      nn.putImageData(im, 0, 0); b.globalCompositeOperation = 'overlay'; b.drawImage(N, 0, 0, L.W, L.H); b.globalCompositeOperation = 'source-over';
      b.globalAlpha = .42; b.drawImage(M, 0, 0, L.W, L.H); b.globalAlpha = 1;
      if (!L.bare) {
        for (const [a, c, e, f] of L.groups) { b.lineWidth = .8; b.strokeStyle = 'rgba(165,118,82,.42)'; b.strokeRect(a, c, e - a, f - c); b.lineWidth = .35; b.strokeStyle = 'rgba(255,225,190,.10)'; b.strokeRect(a - .5, c - .5, e - a, f - c); }
        b.fillStyle = 'rgba(150,165,160,.20)'; for (let x = 26; x < L.W - 20; x += 36 + rnd() * 46) { b.beginPath(); b.ellipse(x, L.H - 3.4, 4 + rnd() * 3, 1.5, 0, 0, 7); b.fill(); }
      }
      b.strokeStyle = 'rgba(190,180,160,.17)'; b.lineWidth = .5; for (const y of L.wires) { b.beginPath(); b.moveTo(3, y); b.lineTo(L.W - 3, y + .3); b.stroke(); }
      b.fillStyle = 'rgba(235,240,230,.20)'; for (let n = 0; n < (L.bare ? 5 : 14); n++) { b.beginPath(); b.arc(rnd() * L.W, rnd() * L.H, .18 + rnd() * .3, 0, 7); b.fill(); }
      let g = b.createLinearGradient(0, 0, 0, L.H); g.addColorStop(0, 'rgba(255,240,220,.075)'); g.addColorStop(.45, 'rgba(255,240,220,.012)'); g.addColorStop(1, 'rgba(0,0,0,.25)'); b.fillStyle = g; b.fillRect(0, 0, L.W, L.H);
      const sd = L.bare ? 6 : 13; for (const [x0, x1] of [[0, sd], [L.W, L.W - sd]]) { g = b.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, 'rgba(0,0,0,.7)'); g.addColorStop(1, 'rgba(0,0,0,0)'); b.fillStyle = g; b.fillRect(0, 0, L.W, L.H); }
      this.B = B;
    }
    // on: key → brightness 0..1 (negative: orange); heat: the wires glowing red. True while anything is still changing
    draw(on, heat, snap){
      const {L, k, c, e, E} = this, W = E.width, H = E.height; let live = false;
      const now = performance.now(), look = 1 - Math.exp(-Math.min(40, now - (this.at || 0)) / 55); this.at = now;   // the look's name, number and dash fade by the clock
      e.setTransform(1, 0, 0, 1, 0, 0); e.globalCompositeOperation = 'source-over'; e.globalAlpha = 1; e.clearRect(0, 0, W, H); e.setTransform(k, 0, 0, k, 0, 0);
      for (const i of L.items) {
        const z = on[i.key] || 0, t = Math.abs(z); if (i.v === undefined) i.v = this.lv[i.key] || 0;
        let n = snap ? t : i.v + (t - i.v) * (t > i.v ? .72 : (this.quick || /^t\d/).test(i.key) ? .93 : /^[ndk]\d/.test(i.key) ? look : .17);   // lights quickly, fades slowly; the clock faster, so frames don't smear
        if (Math.abs(n - t) < .012) n = t; else live = true;
        i.v = n; if (n <= .012) continue;
        if (z) i.o = z < 0; e.globalAlpha = Math.min(1, n * i.wear); e.fillStyle = i.red || i.o ? '#ff6428' : '#98fb76'; this.fill(e, i);
      }
      e.setTransform(1, 0, 0, 1, 0, 0); e.globalAlpha = .40; e.globalCompositeOperation = 'destination-out'; e.drawImage(this.M, 0, 0);
      let s = E; for (const [g, x] of this.G) { x.clearRect(0, 0, g.width, g.height); x.imageSmoothingQuality = 'high'; x.drawImage(s, 0, 0, g.width, g.height); s = g; }
      c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.imageSmoothingQuality = 'high'; c.drawImage(this.B, 0, 0);
      c.globalCompositeOperation = 'lighter'; for (const [n, a] of [[1, .26], [2, .34], [3, .46]]) { c.globalAlpha = a; c.drawImage(this.G[n][0], 0, 0, W, H); }
      c.globalAlpha = 1; c.drawImage(E, 0, 0); c.globalAlpha = .10; c.drawImage(E, 0, 0);
      const wires = () => { for (const y of L.wires) { c.beginPath(); c.moveTo(3, y); c.lineTo(L.W - 3, y + .3); c.stroke(); } };
      c.setTransform(k, 0, 0, k, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.lineWidth = .45; c.strokeStyle = 'rgba(30,34,20,.55)'; wires();
      if (heat > .01) { c.globalCompositeOperation = 'lighter'; for (const [w, a] of [[5, .07], [2, .16], [.6, .95]]) { c.lineWidth = w; c.strokeStyle = `rgba(255,112,34,${a * heat})`; wires(); } }
      return live;
    }
  }
  const CALM = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // the warm-up: the wires glow, then the bars come up with a flicker. t in seconds since it began; null once it is over
  function tubeWarm(t){ return CALM || t > 1.9 ? null : {heat: Math.max(0, Math.min(1, t / .5) * (1 - Math.max(0, Math.min(1, t - .9)))), dark: t < .45, half: t < .95 ? (t - .45) * .5 : 0}; }
  const tubeFlick = (w, q, t) => w.half * (.4 + .6 * Math.abs(Math.sin(q * 7.3 + Math.floor(t * 14))));
  // which map and grid draw a character:""")
swap("  function showChan(n, name, dim){ segSet($('chNum'), n, '7', 24); segSet($('chName'), name, '14', 14); $('chan').classList.toggle('dim', !!dim); }\n", r"""  // ---------- The presets window: a fluorescent display ----------
  // Unlit bars, mesh and wires are always there; what is lit has a nearly white core and a green glow. Eighteen letters fit;
  // a longer name runs through once. A name in letters it can't make (Bengali, say) is written in ordinary ones
  const CHW = {num: '00', name: '', dim: false, at: 0};
  function showChan(n, name, dim){
    if (name !== CHW.name) CHW.at = performance.now();
    CHW.num = n; CHW.name = name; CHW.dim = !!dim; $('chan').classList.toggle('dim', !!dim); $('chDisp').setAttribute('aria-label', n + ' ' + name); if (CHW.wake) CHW.wake();
  }
  (() => {
    const box = $('chDisp'), T = new Tube($('chTube')), txt = $('chName'); let W = 0, cells = 0, warm = 0, raf = 0;
    const lay = () => {
      const w = box.clientWidth; if (w < 120) return; const c = 18; if (Math.abs(w - W) < .5 && c === cells) return;
      const H = 61, x0 = 71, x1 = w - 11, adv = (x1 - x0) / c, h = Math.min(18, adv * 1.36); W = w; cells = c;
      T.lay({W: w, H, items: [
        ...tubeDigits('d', 2, 13, 13.5, 34, 24, GRID7, 6), ...tubeDigits('d', 2, 13, 13.5, 34, 24, [...GRID14.slice(6), 'nd'], 6, true),
        ...tubeDigits('n', c, x0, 30.5 - h / 2, h, adv, [...GRID14, 'nd'], 5),
      ], groups: [[5, 5, 63, H - 5], [65, 5, w - 5, H - 5]], wires: [14, 25, 36, 47]}, w); if (!warm) warm = performance.now();
    };
    const lit = (o, tag, t, map, v) => [...t].forEach((ch, q) => { if (map[ch]) map[ch].split(' ').forEach(k => { o[tag + q + k] = v; }); });
    const tick = () => {
      raf = 0; const boot = $('boot'); if (boot && !boot.hidden && !boot.classList.contains('out')) { warm = 0; W = 0; raf = requestAnimationFrame(tick); return; }
      lay(); if (!T.L) return; const now = performance.now(), nm = CHW.name.toUpperCase().replace(/[‘’]/g, "'"), ok = segOK(nm, '14'), over = nm.length - cells, o = {};
      const run = ok && over > 0 && !CALM ? Math.floor((now - CHW.at - 1400) / 220) : 0, w = tubeWarm((now - warm) / 1000);
      lit(o, 'd', CHW.num, /^[\d-]+$/.test(CHW.num) ? D7 : NAMES, CHW.dim ? .5 : 1); if (ok) lit(o, 'n', nm.slice(run > 0 && run <= over + 5 ? Math.min(over, run) : 0).slice(0, cells), NAMES, CHW.dim ? .45 : 1);
      txt.hidden = ok; if (!ok) txt.textContent = CHW.name;
      if (w && w.dark) for (const k in o) delete o[k]; else if (w && w.half) { for (const k in o) delete o[k]; T.L.items.forEach((i, q) => { o[i.key] = tubeFlick(w, q, now / 1000); }); }
      if (T.draw(o, w ? w.heat : 0, CALM) || w || (over > 0 && run <= over + 5 && !CALM)) raf = requestAnimationFrame(tick);
    };
    CHW.wake = () => { if (!raf) raf = requestAnimationFrame(tick); };
    new ResizeObserver(CHW.wake).observe(box); CHW.wake();
  })();
""")

i = s.index("  // preset tile: a magnified swatch drawn once per preset"); j = s.index("  const pBox = $('presets'),", i); s = s[:i] + '  let thumbReady = false;   // small pictures of a look, for Curate (see Preset thumbnails below)\n' + s[j:]
swap("    setThumb('p:' + L[chan]);\n", ''); swap(" setThumb('p:' + L[hit]);", ''); swap(" setThumb('m:' + name, Object.assign({}, BASE, clean(mine[name])));", ''); swap("    setThumb('c:' + name, Object.assign({}, BASE, r));\n", '')
swap(" delete thumbs['m:' + name];", '', 3); swap('  setThumb(thumbKey);\n', ''); swap(' setThumb(thumbKey);', '')
i = s.index("    // built-in tiles are drawn once; your own presets"); j = s.index("  }\n", s.index("    } catch (e) {}\n", i)); s = s[:i] + "    try { makeThumb(Object.assign({}, Z)); thumbReady = true; } catch (e) {}\n" + s[j:]
i = s.index(".chth{margin-left:auto"); j = s.index("\n", s.index(".chan.dim .chth{opacity", i)) + 1; s = s[:i] + s[j:]
assert 'chThumb' not in s and 'setThumb' not in s and 'thumbs[' not in s

# ---------------------------------------------------------------- the green
swap("</style>\n</head>", r"""/* the green (155): a nearly white core, with the green only in its glow, as in a fluorescent display */
:root{--core:#dcffc6;--glow:0 0 6px rgba(156,255,122,.6)}
.brand{color:var(--core)}.brand .segd{overflow:visible;filter:drop-shadow(0 0 1.5px rgba(156,255,122,.9)) drop-shadow(0 0 5px rgba(156,255,122,.55))}
.win,.row input.win,.trim b,.cmp,.drop span,.pi.on .num,.mp button.n.active,#pCopy.done{color:var(--core);text-shadow:var(--glow)}
.time .segd{overflow:visible;filter:drop-shadow(0 0 1.2px rgba(156,255,122,.9)) drop-shadow(0 0 4px rgba(156,255,122,.5))}
.led.on i,.dot.on::before,.phbar i{background:var(--core);box-shadow:0 0 5px 1px var(--osd),0 0 13px 3px rgba(156,255,122,.35)}
.seg.on::before,.resetBtn.on::before{background:var(--core);box-shadow:0 0 4px 1px var(--osd),0 0 11px 2px rgba(156,255,122,.4)}
.resetBtn.on,.resetBtn:active,.arrow:active,.pm:active,.lpw:active,.key.on b{color:var(--core)}
.bar i{background:var(--core);box-shadow:0 0 5px var(--osd)}
#seek:not(:disabled)::-webkit-slider-runnable-track{background:linear-gradient(90deg,var(--core) var(--p,0%),var(--edge) var(--p,0%))}
#seek:not(:disabled)::-webkit-slider-thumb{background:var(--core);box-shadow:0 0 5px 1px var(--osd),0 0 12px 3px rgba(156,255,122,.35)}
#seek:not(:disabled)::-moz-range-progress{background:var(--core)}#seek:not(:disabled)::-moz-range-thumb{background:var(--core);box-shadow:0 0 5px 1px var(--osd)}
/* the presets window */
#chDisp{position:relative;height:63px;padding:0;overflow:hidden;box-shadow:0 0 0 1px #000,0 1px 0 1px rgba(255,255,255,.05)}
#chTube{position:absolute;left:0;top:0;width:100%;display:block}
.chan.dim .pdisp{color:var(--core);text-shadow:none}
#chDisp .nm{position:absolute;left:72px;right:12px;top:21px;font:15px/1.2 "Share Tech Mono",monospace;letter-spacing:.06em}#chDisp .nm[hidden]{display:none}
</style>
</head>""")
i = s.index('<details id="changelog">'); j = s.index('      <li><b>', i)
s = s[:j] + """      <li><b>30 Dec 2026 · A new green, and a new presets window</b>. The green is now as on a real fluorescent display: the lines and lights themselves are nearly white and only their glow is green. The <b>presets window</b> is such a display: a bigger number and name, with the unlit bars, the fine mesh and the wires of the tube behind them. It sits where it was, with the same arrows and dots. The small picture in it is gone, which gives long names their room.</li>
""" + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
