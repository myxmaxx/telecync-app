r"""160 · A dial for the look, in the live app, between Lossy and B&W (the user, 30 Dec 2026, a loop on a screenshot: "Adjust lever could go here", "Mock", "Go").
How much of the look there is: 0 your own clip, 100 the whole look. The engine is the lever's of 151 (P.lev). Not for the new design, which has the lever.
Needs 158 (Source) before it. usage: 160-dial.py in.html out.html"""
import sys
s = open(sys.argv[1], encoding='utf-8').read(); assert 'id="adjK"' not in s, 'this is the new design'
def swap(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
# ---------------------------------------------------------------- the strength, as in 151
swap('''    memUniforms(now);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    if (hasVideo) updateTime();
''', '''    memUniforms(now);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    if (P.lev < .999 && !showOrig && (hasVideo || imgSrc)) {   // the untouched clip laid over the finished picture, as thick as the dial says
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform1f(U.orig, 2); gl.uniform1f(U.splitX, -1);
      gl.enable(gl.BLEND); gl.blendColor(0, 0, 0, 1 - P.lev); gl.blendFunc(gl.CONSTANT_ALPHA, gl.ONE_MINUS_CONSTANT_ALPHA);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); gl.disable(gl.BLEND);
    }
    if (hasVideo) updateTime();
''')
swap("    if (orig > 0.5 || uv.x < splitX) {", "    if ((orig > 0.5 && orig < 1.5) || uv.x < splitX) {")
swap("    vec2 tm0 = t;\n", "    if (orig > 1.5) { gl_FragColor = vec4(texture2D(tex, t).rgb * edge, 1.0); return; }   // the untouched picture for the dial: bent like the look, nothing else\n    vec2 tm0 = t;\n")
swap("    UN.forEach(k => gl.uniform1f(U[k], P[k]));\n", "    UN.forEach(k => gl.uniform1f(U[k], P.lev < .999 && !showOrig && LEV_BEND.has(k) ? P[k] * P.lev : P[k]));\n")
swap("  const Z = {curve:0,", "  const LEV_BEND = new Set(['curve', 'corner', 'overscan', 'rbloom', 'tilt', 'keystone', 'drift', 'weave']);\n  const Z = {lev:1,curve:0,")
swap("  const LENS = ['tdof', 'tfoc', 'tpull', 'tbok', 'tswl'];\n", "  const LENS = ['tdof', 'tfoc', 'tpull', 'tbok', 'tswl', 'lev'];   // and the dial\n")
swap("LENS.forEach(k => l[k] = P[k] || 0); return Object.assign({}, o, l); };", "LENS.forEach(k => l[k] = P[k] || 0); if (l.lev < .08) l.lev = 1; return Object.assign({}, o, l); };   // a new look with the dial all the way down would seem to do nothing")
swap("LENS.forEach(k => P[k] = 0); setChan(0, true); };", "LENS.forEach(k => P[k] = k === 'lev' ? 1 : 0); setChan(0, true); };")
swap("b.onclick = () => { Object.assign(P, BASE, withLens(clean(mine[name]))); syncUI();", "b.onclick = () => { const q = clean(mine[name]); Object.assign(P, BASE, withLens(q)); P.lev = q.lev == null ? 1 : Math.min(1, Math.max(0, q.lev)); syncUI();")
# ---------------------------------------------------------------- the dial: a thin ring like the round keys', filling with the same green
swap("#srcK{order:0}\n", '''#srcK{order:0}
.dial{position:relative;width:32px;height:32px;margin:-2px auto;flex:none;touch-action:none;cursor:ns-resize;user-select:none;-webkit-user-select:none;-webkit-tap-highlight-color:transparent;border-radius:50%}
.dial::after{content:"";position:absolute;inset:-9px -14px}
.dial svg{position:absolute;inset:0;overflow:visible}.dial circle{fill:none;stroke-width:1;stroke:var(--edge)}
.dial .go{stroke:var(--osd);stroke-width:1.5;stroke-linecap:round;transform:rotate(-90deg);transform-origin:50% 50%;filter:drop-shadow(0 0 2.5px var(--osd))}
.dial span{position:absolute;inset:0;display:grid;place-items:center;font:500 10px/1 Inter,system-ui,sans-serif;font-variant-numeric:tabular-nums;color:var(--mid)}
.dial.on span{color:var(--core)}.dial.idle{opacity:.35}.dial:focus-visible{outline:1px solid var(--osd);outline-offset:3px}
.dial ~ .bwk,.dial ~ .vik{margin-left:0}
#pgroups.both{gap:5px}#pgroups.both .seg{padding-left:8px;padding-right:8px}
@media (max-width:395px){#pgroups{gap:5px}#pgroups .seg{padding-left:8px;padding-right:8px}#pgroups.both{gap:4px}#pgroups.both .seg{padding-left:5px;padding-right:5px;letter-spacing:.06em}}
''')
swap("      bw.hidden = grp !== 'Film';\n", "      if (bi) bw.hidden = grp !== 'Film'; else bw.style.visibility = grp === 'Film' ? '' : 'hidden';   // its place is kept, so the dial never moves\n")
swap("      box.insertBefore(vb, bw);\n", "      box.insertBefore(vb, bw); if (!bi) { box.insertBefore(DIAL.el, vb); }\n")
swap("b.parentElement.classList.toggle('six', !b.hidden); }); }", "b.parentElement.classList.toggle('six', !b.hidden); const w = b.parentElement.querySelector('.dial ~ .bwk'); if (w) { w.hidden = !b.hidden && grp !== 'Film'; b.parentElement.classList.toggle('both', !b.hidden && grp === 'Film'); } }); dialShow(); }")
swap("  function violetBtn(){", r'''  // ---------- The dial: how much of the look ----------
  // Touch it and slide up (or right) for more, down (or left) for less; the finger may travel far past it. Two taps: all of it. While it is held the presets window says LOOK and the number
  const DIAL = {el: document.createElement('div'), t: -9e9, held: false, on: () => DIAL.held || performance.now() - DIAL.t < 900};
  function dialShow(){
    const v = P.lev == null ? 1 : P.lev, n = Math.round(v * 100), e = DIAL.el; e.querySelector('.go').style.strokeDashoffset = String(100 * (1 - v)); e.querySelector('.go').style.visibility = v < .004 ? 'hidden' : '';
    e.querySelector('span').textContent = n; e.setAttribute('aria-valuenow', n); try { e.classList.toggle('idle', CHW.num === '00'); if (DIAL.on() && CHW.wake) CHW.wake(); } catch (_) {}   // the window is made a little later than the row
  }
  function dialSet(v){
    v = Math.min(1, Math.max(0, v)); const end = v > .978 ? 1 : v < .012 ? 0 : null; if (end !== null) { v = end; if (DIAL.end !== end) try { navigator.vibrate && navigator.vibrate(12); } catch (_) {} } DIAL.end = end;
    srcSet(false); DIAL.t = performance.now(); P.lev = v; dialShow(); if (!DIAL.held) commitSoon();   // one slide is one step for Undo
  }
  (() => {
    const e = DIAL.el; e.className = 'dial'; e.id = 'dial'; e.tabIndex = 0; e.setAttribute('role', 'slider'); e.setAttribute('aria-label', 'How much of the look'); e.setAttribute('aria-valuemin', 0); e.setAttribute('aria-valuemax', 100);
    e.innerHTML = '<svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="16" r="15.250"/><circle class="go" cx="16" cy="16" r="15.250" pathLength="100" stroke-dasharray="100 100"/></svg><span></span>';
    let g = null, tap = 0;
    e.addEventListener('pointerdown', ev => {
      if (recording || exporting) return; ev.preventDefault(); try { e.setPointerCapture(ev.pointerId); } catch (_) {}
      const now = performance.now(); if (now - tap < 360) { tap = 0; dialSet(1); return; } tap = now;
      g = {id: ev.pointerId, x: ev.clientX, y: ev.clientY, v: P.lev}; DIAL.held = true; DIAL.t = now; DIAL.end = P.lev > .978 ? 1 : P.lev < .012 ? 0 : null; e.classList.add('on'); dialShow();
    });
    e.addEventListener('pointermove', ev => { if (!g || ev.pointerId !== g.id) return; const d = (ev.clientX - g.x) + (g.y - ev.clientY); if (Math.abs(d) < 3 && !g.go) return; if (!g.go) { g.go = 1; tap = 0; } dialSet(g.v + d / 170); });
    ['pointerup', 'pointercancel'].forEach(k => e.addEventListener(k, () => { if (g && g.go) commitSoon(); g = null; DIAL.held = false; DIAL.t = performance.now(); e.classList.remove('on'); setTimeout(() => { if (CHW.wake) CHW.wake(); }, 920); }));
    e.addEventListener('keydown', ev => { const n = {ArrowLeft: -.01, ArrowDown: -.01, ArrowRight: .01, ArrowUp: .01, PageUp: .1, PageDown: -.1}[ev.key]; if (n) { ev.preventDefault(); dialSet(P.lev + n); setTimeout(() => { if (CHW.wake) CHW.wake(); }, 920); } });
  })();
  function violetBtn(){''')
swap("const now = performance.now(), nm = CHW.name.toUpperCase().replace(/[‘’]/g, \"'\"),", "const now = performance.now(), say = DIAL.on(), nm = say ? 'LOOK ' + Math.round(P.lev * 100) : CHW.name.toUpperCase().replace(/[‘’]/g, \"'\"),")
swap("CHW.dim ? .45 : 1);\n", "CHW.dim && !say ? .45 : 1); T.quick = say ? /^[tn]\\d/ : null;\n")
swap("if (CHW.wake) CHW.wake();\n  }\n  (() => {\n    const box = $('chDisp')", "if (CHW.wake) CHW.wake(); dialShow();\n  }\n  (() => {\n    const box = $('chDisp')")
i = s.index('<details id="changelog">'); j = s.index('      <li><b>', i)
s = s[:j] + "      <li><b>30 Dec 2026 · A dial for the look</b>. The ring between <b>Lossy</b> and <b>B&amp;W</b> says how much of the look there is: 100 is all of it, 0 is your own picture. Touch it and slide up or down; your finger can go well past it. Two taps bring it back to 100. While you hold it, the presets window shows the number. The look keeps its name, exports follow the dial, and your own looks remember it.</li>\n" + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
