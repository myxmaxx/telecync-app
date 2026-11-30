# Stage 11: the word mark powers up when the app opens (unlit segments at once, then after a second each lit bar
# snaps on, left to right, finishing at 10 s), and a small round power button after the Standby light turns the logo off and on.
# Turning it on lights the first bar at once. Not remembered: the logo is on whenever the app opens.
# Skipped (lit straight away) for people who ask for reduced motion. python3 stage11.py in out
import sys
R = [
 ("    segSet(b, t, [...t].every(c => c === ' ' || LOGO[c]) ? 'logo' : '14', 26); b.setAttribute('role', 'img'); })();\n",
  "    segSet(b, t, [...t].every(c => c === ' ' || LOGO[c]) ? 'logo' : '14', 26); b.setAttribute('role', 'img'); })();\n"
  """  // logo power: off leaves only the faint unlit segments; on snaps the lit bars on one by one
  (() => { try {
    const lit = [...document.querySelectorAll('h1.brand svg polygon:not(.u)')], btn = document.getElementById('logoPw');
    if (lit.length < 2) { if (btn) btn.hidden = true; return; }
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches, step = 9000 / (lit.length - 1);
    let timers = [], on = true;
    const set = v => { on = v; btn.classList.toggle('on', v); btn.setAttribute('aria-pressed', v ? 'true' : 'false'); };
    const power = (v, wait) => {
      timers.forEach(clearTimeout); timers = []; set(v);
      if (v && still) { lit.forEach(p => p.style.opacity = ''); return; }
      lit.forEach(p => p.style.opacity = '0'); if (!v) return;
      lit.forEach((p, i) => { const t = wait + step * i; if (t <= 0) p.style.opacity = ''; else timers.push(setTimeout(() => { p.style.opacity = ''; }, t)); });
    };
    btn.onclick = () => power(!on, 0);
    if (still) return;
    lit.forEach(p => p.style.opacity = '0');
    // on opening, the clock starts once the page has finished setting up, so a slow start doesn't bunch the bars
    const go = () => requestAnimationFrame(() => { if (on) power(true, 1000); });
    if (document.readyState === 'complete') go(); else addEventListener('load', go, {once: true});
  } catch (e) {} })();
"""),
 ('<div class="led" id="led"><i></i><span>Standby</span></div>',
  '<div class="led" id="led"><i></i><span>Standby</span></div><button class="lpw on" id="logoPw" aria-label="Logo light" aria-pressed="true">'
  '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 3v8"/><path d="M6.3 6.8a8 8 0 1 0 11.4 0"/></svg></button>'),
 ("#myPresets .note{grid-column:1/-1;margin:0}\n",
  "#myPresets .note{grid-column:1/-1;margin:0}\n"
  ".lpw{width:26px;height:26px;border-radius:50%;border:1px solid var(--edge);background:none;color:var(--dim);padding:0;display:grid;place-items:center;flex:0 0 auto;margin-left:12px;cursor:pointer;-webkit-tap-highlight-color:transparent}\n"
  "header .led{margin-left:auto}.lpw.on{color:var(--mid)}.lpw:active{border-color:var(--osd);color:var(--osd)}\n"),
]
s = open(sys.argv[1]).read()
for a, b in R:
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
open(sys.argv[2], 'w').write(s)
