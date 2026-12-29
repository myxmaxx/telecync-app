r"""161 · The counter and the play bar as one glowing display, in the live app (the user, 30 Dec 2026: "There's a little space to do something with
the design of the counter now", "We've got the bar and those buttons", "Mock a", "Go"). Drawn by the presets window's own code (class Tube).
Works before or after 158 (Source) and 160 (the dial). Not for the new design. usage: 161-counter-and-bar.py in.html out.html"""
import sys, re
s = open(sys.argv[1], encoding='utf-8').read(); assert 'id="adjK"' not in s, 'this is the new design'
def swap(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100]); s = s.replace(a, b)
# ---------------------------------------------------------------- the look: the old small window goes, the old line lies unseen over the new bar
i = s.index('.time .segd{overflow:visible;'); s = s[:i] + '''.transport .time{position:relative;flex:1;min-width:0;max-width:190px;margin:0 auto 0 0;padding:0;align-self:stretch;overflow:hidden}
.time canvas,.gbar canvas{position:absolute;left:0;top:0;display:block}
@media(max-width:380px){.transport{gap:10px}}
.gbar{position:relative;height:22px;margin-top:10px;border:1px solid var(--line);border-radius:3px;background:#0d0b0a}
.gbar #seek,.gbar .phbar{position:absolute;left:4px;width:calc(100% - 8px);top:-6px;height:34px;margin:0;opacity:0;cursor:pointer;touch-action:pan-y}
.gbar:has(#seek:focus-visible){outline:1px solid var(--osd);outline-offset:3px}
''' + s[s.index('\n', i) + 1:]
swap('        <div class="win time" id="time" aria-label="--:-- / --:--"></div>\n', '        <div class="win time" id="time" role="img" aria-label="Nothing loaded"><canvas aria-hidden="true"></canvas></div>\n')
i = s.index('      <input type="range" id="seek"'); j = s.index('<div class="phbar" id="phbar"', i); j = s.index('\n', j) + 1
s = s[:i] + '      <div class="gbar" id="gbar"><canvas aria-hidden="true"></canvas>\n' + s[i:j] + '      </div>\n' + s[j:]
# ---------------------------------------------------------------- the display
swap("  // collapsible sections (open/closed remembered on this device)\n", r'''  // ---------- The counter and the play bar: the same fluorescent glass as the presets window ----------
  // left: the time, large; right: the frame within the second, and the clip's length. The bar: lit up to where you are, trimmed ends dark with an orange mark
  const CTR = {ct: 0, du: 0, ph: null, fps: 30, wake: null};
  (() => {
    const box = $('time'), gb = $('gbar'), T = new Tube(box.firstElementChild), B = new Tube(gb.firstElementChild); T.quick = B.quick = /./;
    let W = 0, BW = 0, N = 0, raf = 0, warm = 0, was = '', wasB = '';
    const lay = () => {
      const w = box.clientWidth, H = box.clientHeight; if (w > 60 && H > 30 && Math.abs(w - W) > .5) {
        W = w; was = ''; const x1 = w - 5, items = [], right = Math.max(38, w * .29), m = x1 - right, bw = m - 5, c = bw * .1, a0 = (bw - 12 - c) / 4;
        const dots = (key, x, y, h) => { const r = h * .075, t = Math.tan(6 * Math.PI / 180) * h * .2; return {key, p: [[.31, t], [.69, -t]].map(([q, e]) => { const X = x + e, Y = y + h * q; return [[X-r,Y-r],[X+r,Y-r],[X+r,Y+r],[X-r,Y+r]]; })}; };
        const clock = (g, x, y, h, a, c) => items.push(...tubeDigits(g + 'A', 2, x, y, h, a, GRID7, 6), dots(g + 'C', x + 2*a + c*.32, y, h), ...tubeDigits(g + 'B', 2, x + 2*a + c, y, h, a, GRID7, 6));
        const h = Math.min(H - 21, a0 * 1.62), a = Math.min(a0, h / 1.36), y0 = (H - h) / 2, q0 = (right - 13) / 4.35, hh = Math.min(q0 * 1.5, (h - 5) / 2), q = Math.min(q0, hh / 1.36), lx = x1 - 7 - 4.2 * q;
        clock('T', m - 7 - (3.8 * a + c), y0, h, a, c); clock('L', lx, y0 + h - hh, hh, q, q * .4);
        items.push(...tubeDigits('F', 2, lx + 2.4 * q, y0, hh, q, GRID7, 6), {key: 'fr', t: 'FR', s: 6, x: lx - 1, y: y0 + hh});
        T.lay({W: w, H, items, groups: [[5, 5, m, H - 5], [m + 2, 5, x1, H - 5]], wires: [.24, .42, .6, .78].map(q => H * q)}, w);
      }
      const v = gb.clientWidth; if (v > 60 && Math.abs(v - BW) > .5) {
        BW = v; wasB = ''; N = Math.floor((v - 18) / 4.6); const p = (v - 18) / N;
        B.lay({W: v, H: 20, items: Array.from({length: N}, (_, i) => { const x = 9 + i * p; return {key: 'b' + i, p: [[[x + .7, 6], [x + p - .7, 6], [x + p - .7, 14], [x + .7, 14]]]}; }), groups: [[4, 3, v - 4, 17]], wires: [10], bare: true}, v);
      }
    };
    const num = (o, g, t, v) => [...t].forEach((ch, q) => { if (D7[ch]) D7[ch].split(' ').forEach(k => { o[g + q + k] = v; }); });
    const ms = t => { t = Math.floor(t + 1e-3); return [String(Math.min(99, Math.floor(t / 60))).padStart(2, ' '), pad2(t % 60)]; };
    const face = () => {
      const o = {}, L = .62; let say = 'Nothing loaded';
      if (CTR.ph) { const [i, n] = CTR.ph; num(o, 'TB', pad2(i + 1), 1); num(o, 'LB', pad2(n), L); say = 'Photo ' + (i + 1) + ' of ' + n; }
      else if (CTR.du) {
        const [a, b] = ms(CTR.ct), [c, d] = ms(CTR.du); num(o, 'TA', a, 1); num(o, 'TB', b, 1); o.TC = 1; num(o, 'LA', c, L); num(o, 'LB', d, L); o.LC = L;
        num(o, 'F', pad2(Math.min(99, Math.floor((CTR.ct + 1e-3) % 1 * CTR.fps))), .85); o.fr = .7; say = a.trim() + ':' + b + ' of ' + c.trim() + ':' + d;
      } else for (const g of ['TA', 'TB', 'LA', 'LB']) num(o, g, '--', .5);
      return [o, say];
    };
    const line = () => {
      const o = {}; if (CTR.ph) { const [i, n] = CTR.ph; for (let q = Math.floor(i / n * N), e = Math.floor((i + 1) / n * N) - (n > 1 ? 1 : 0); q < e; q++) o['b' + q] = 1; return o; }
      if (!CTR.du) return o;
      const at = t => Math.min(N - 1, Math.max(0, Math.floor(t / CTR.du * N))), h = at(CTR.ct), a = trimA > 0 ? at(trimA) : -1, z = trimB !== null ? at(trimB) : N;
      for (let q = Math.max(0, a); q <= Math.min(h, z); q++) o['b' + q] = q === h - 1 ? .75 : .5;
      if (a >= 0) o['b' + a] = -1; if (z < N) o['b' + z] = -1; o['b' + h] = 1; return o;
    };
    const tick = () => {
      raf = 0; const boot = $('boot'); if (boot && !boot.hidden && !boot.classList.contains('out')) { warm = 0; raf = requestAnimationFrame(tick); return; }
      lay(); if (!T.L || !B.L) return; const now = performance.now(); if (!warm) warm = now;
      const w = tubeWarm((now - warm) / 1000), heat = w ? w.heat : 0; let [o, say] = face(), b = line();
      if (w) { const f = q => w.dark ? 0 : tubeFlick(w, q, now / 1000); if (w.dark || w.half) { o = {}; b = {}; if (!w.dark) { T.L.items.forEach((i, q) => { o[i.key] = f(q); }); B.L.items.forEach((i, q) => { b[i.key] = f(q); }); } } was = wasB = ''; }
      if (box.getAttribute('aria-label') !== say) box.setAttribute('aria-label', say);
      const k = JSON.stringify(o), kb = JSON.stringify(b); let live = !!w;   // each is drawn only when something on it changes
      if (k !== was) { if (T.draw(o, heat, CALM)) live = true; else if (!w) was = k; }
      if (kb !== wasB) { if (B.draw(b, heat, CALM)) live = true; else if (!w) wasB = kb; }
      if (live) CTR.wake();
    };
    CTR.wake = () => { if (!raf) raf = requestAnimationFrame(tick); };
    new ResizeObserver(CTR.wake).observe(box); new ResizeObserver(CTR.wake).observe(gb); CTR.wake();
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { W = 0; CTR.wake(); });
    // the clip's own frame rate, read off its frames while it plays; 30 until then
    if (video.requestVideoFrameCallback) {
      let p = null, d = [];
      const on = (_, m) => {
        if (p && m.presentedFrames > p.presentedFrames && m.mediaTime > p.mediaTime && !video.seeking) {
          d.push((m.mediaTime - p.mediaTime) / (m.presentedFrames - p.presentedFrames)); if (d.length > 24) d.shift();
          if (d.length >= 8) { const f = 1 / [...d].sort((a, b) => a - b)[d.length >> 1] * (video.playbackRate ? 1 : 1), n = [24, 25, 30, 48, 50, 60].find(q => Math.abs(f / q - 1) < .03); if (f > 4 && f < 130) CTR.fps = n || Math.round(f); }
        }
        p = m; video.requestVideoFrameCallback(on);
      };
      video.requestVideoFrameCallback(on); video.addEventListener('loadstart', () => { p = null; d = []; CTR.fps = 30; });
    }
  })();
  // collapsible sections (open/closed remembered on this device)
''')
s = s.replace(" * (video.playbackRate ? 1 : 1)", "")
swap("  // the counter shows dashes before anything is loaded, rather than an empty box\n", '')
swap("  segSet($('time'), '--:-- / --:--', 'time', 16);\n", '')
swap("    segSet($('time'), `${fmt(ct)} / ${fmt(video.duration)}`, 'time', 16);", "    CTR.ph = null; CTR.ct = ct; CTR.du = video.duration; CTR.wake();")
swap("if (batch) photoUI(); else segSet($('time'), '00:01 / 00:01', 'time', 16);", "if (batch) photoUI(); else { CTR.ph = [0, 1]; CTR.wake(); }")
swap("    segSet($('time'), `00:${pad2(bIdx + 1)} / 00:${pad2(n)}`, 'time', 16);", "    CTR.ph = [bIdx, n]; CTR.wake();")
swap("  function showTrim(){\n", "  function showTrim(){\n    CTR.wake();\n")
assert "segSet($('time')" not in s
i = s.index('<details id="changelog">'); j = s.index('      <li><b>', i)
s = s[:j] + "      <li><b>30 Dec 2026 · A bigger counter, and the play bar to match</b>. Both are now the same glowing display as the presets window. The counter shows the time large, with the frame within the second and the clip’s length beside it. The bar lights up to where you are; tap or drag it as before. Parts you’ve trimmed off stay dark, with an orange mark at each end. With several photos, the lit part is the one on screen.</li>\n" + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
