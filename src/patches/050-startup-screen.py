"""050 · Start-up screen with the update check; the green "Update ready" bar goes.

In the installed app, Android shows its own splash (the "24" icon on near-black) while the app starts. The app's first
screen is now an exact copy of it, so the switch can't be seen, and the check for a newer version happens there:

- No update (almost always): every segment lights up to "88" for a moment, a power-up, and the screen fades into the
  app.
- Update found: the display reads "UP" and the light under it blinks for about two seconds. Press the display to
  update: it sinks while pressed, the phone gives a short double tap like a real button on release (silent; Android
  only), and the app reloads into the new version. Don't press it, and the app opens on this version; the next start
  asks again.
- The check gives up after one second, and is skipped when offline, so start-up is never held up. Not after a file
  was shared to the app (a reload would lose it).
- The green bar under the header (049) is removed, with its half-hourly check, as the user asked.
- Shown only in the installed app (display-mode standalone); the check only where the service worker runs.
- Each step goes into the Log.

usage: python3 050-startup-screen.py in.html out.html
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


POLYS = """159.4,159.1 167.9,150.5 223.1,150.5 231.6,159.1 223.1,167.6 167.9,167.6
234.4,161.9 243.0,170.4 243.0,224.6 234.4,233.1 225.9,224.6 225.9,170.4
234.4,238.8 243.0,247.4 243.0,301.5 234.4,310.1 225.9,301.5 225.9,247.4
159.4,312.9 167.9,304.4 223.1,304.4 231.6,312.9 223.1,321.5 167.9,321.5
156.6,238.8 165.1,247.4 165.1,301.5 156.6,310.1 148.0,301.5 148.0,247.4
156.6,161.9 165.1,170.4 165.1,224.6 156.6,233.1 148.0,224.6 148.0,170.4
159.4,236.0 167.9,227.4 223.1,227.4 231.6,236.0 223.1,244.6 167.9,244.6
280.4,159.1 288.9,150.5 344.1,150.5 352.6,159.1 344.1,167.6 288.9,167.6
355.4,161.9 364.0,170.4 364.0,224.6 355.4,233.1 346.9,224.6 346.9,170.4
355.4,238.8 364.0,247.4 364.0,301.5 355.4,310.1 346.9,301.5 346.9,247.4
280.4,312.9 288.9,304.4 344.1,304.4 352.6,312.9 344.1,321.5 288.9,321.5
277.6,238.8 286.1,247.4 286.1,301.5 277.6,310.1 269.0,301.5 269.0,247.4
277.6,161.9 286.1,170.4 286.1,224.6 277.6,233.1 269.0,224.6 269.0,170.4
280.4,236.0 288.9,227.4 344.1,227.4 352.6,236.0 344.1,244.6 288.9,244.6""".split('\n')
LIT24 = 'abdeg' + '|' + 'bcfg'
segs = []
for i, p in enumerate(POLYS):
    d, k = divmod(i, 7)
    on = 'abcdefg'[k] in LIT24.split('|')[d]
    segs.append(f'<polygon points="{p}" fill="{"#9cff7a" if on else "#17200f"}"/>')
SVG = ('<svg viewBox="0 0 512 512" aria-hidden="true"><defs><filter id="bootGlow" x="-30%" y="-30%" width="160%" height="160%">'
       '<feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
       '<linearGradient id="bootGlass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0e09"/><stop offset="1" stop-color="#040503"/></linearGradient></defs>'
       '<rect x="96" y="112" width="320" height="248" rx="34" fill="url(#bootGlass)" stroke="#262a22" stroke-width="3"/>'
       '<g id="bootSegs" filter="url(#bootGlow)">' + ''.join(segs) + '</g>'
       '<circle id="bootDot" cx="384" cy="404" r="11" fill="#9cff7a" opacity=".9"/>'
       '<rect x="112" y="398" width="132" height="12" rx="6" fill="#2a2d27"/></svg>')

# the screen itself, first thing in the page, shown at once in the installed app
swap('<body>\n<div class="wrap">',
     '<body>\n<div id="boot" hidden><button id="bootBtn" type="button" aria-label="Start-up">' + SVG + '</button></div>\n'
     "<script>try { if (matchMedia('(display-mode: standalone)').matches || window.__forceBoot) document.getElementById('boot').hidden = false; } catch (e) {}</script>\n"
     '<div class="wrap">')
swap("#updBar{display:block;width:100%;margin:0 0 10px;padding:9px 12px;border:1px solid var(--osd);border-radius:10px;background:transparent;color:var(--osd);font:inherit;font-size:13px;letter-spacing:.02em;text-align:center;cursor:pointer}\n",
     "#boot{position:fixed;inset:0;z-index:9999;background:#0b0c0a;display:flex;align-items:center;justify-content:center;transition:opacity .25s}\n"
     "#boot.out{opacity:0;pointer-events:none}\n"
     "#bootBtn{width:240px;height:240px;border-radius:50%;background:#0e0f0d;border:0;padding:0;display:flex;align-items:center;justify-content:center;cursor:default;-webkit-tap-highlight-color:transparent;transition:transform .08s}\n"
     "#bootBtn svg{width:232px;height:232px;transition:filter .08s}\n"
     "#boot.ask #bootBtn{cursor:pointer}\n"
     "#boot.ask.down #bootBtn{transform:scale(.95)}\n"
     "#boot.ask.down #bootBtn svg{filter:brightness(.6)}\n"
     "#boot.ask #bootDot{animation:bootBlink .5s steps(1) infinite}\n"
     "@keyframes bootBlink{50%{opacity:.12}}\n")
swap('\n  <button id="updBar" type="button" hidden>Update ready · tap to reload</button>\n  <div class="layout">',
     '\n  <div class="layout">')

# the start-up sequence replaces the old bar and its checks
old = s[s.index("  // ---------- Update check (installed app only"):s.index("  // ---------- Log section ----------")]
swap(old, """  // ---------- Start-up screen: a copy of Android's splash, with the update check ----------
  (() => {
    const boot = $('boot');
    if (boot.hidden) return;
    const segs = [...$('bootSegs').children], CH = {'2': 'abdeg', '4': 'bcfg', '8': 'abcdefg', 'U': 'bcdef', 'P': 'abefg'};
    const show = t => segs.forEach((p, i) => p.setAttribute('fill', (CH[t[Math.floor(i / 7)]] || '').includes('abcdefg'[i % 7]) ? '#9cff7a' : '#17200f'));
    const wait = ms => new Promise(r => setTimeout(r, ms));
    const done = () => { boot.classList.add('out'); setTimeout(() => boot.remove(), 300); };
    async function newer(){
      if (window.__bootNewer) return window.__bootNewer;
      if (!navigator.onLine || !('serviceWorker' in navigator) || !navigator.serviceWorker.controller || /[?&]share=/.test(location.search)) return null;
      const mine = ((document.querySelector('#changelog li b') || {}).textContent || '').trim();
      try {
        const r = await fetch('./?check=' + Date.now(), {cache: 'no-store'});
        if (!r.ok) return null;
        const m = (await r.text()).match(/<details id="changelog">[\\s\\S]*?<li><b>([^<]*)<\\/b>/);
        const theirs = m ? m[1].replace(/&amp;/g, '&').trim() : '';
        return theirs && mine && theirs !== mine ? theirs : null;
      } catch (e) { return null; }
    }
    (async () => {
      const t0 = performance.now();
      const upd = await Promise.race([newer(), wait(1000).then(() => null)]);
      await wait(Math.max(0, 350 - (performance.now() - t0)));   // the "24" stays at least as long as a blink of Android's own
      if (!upd) {
        show('88'); await wait(110); show('24'); await wait(70); show('88'); await wait(260);   // power-up
        return done();
      }
      TCL.add('update', 'start-up: update ready: ' + upd);
      show('UP'); boot.classList.add('ask');
      const btn = $('bootBtn');
      let pressed = false;
      btn.addEventListener('pointerdown', () => { boot.classList.add('down'); try { navigator.vibrate(8); } catch (e) {} });
      btn.addEventListener('pointerleave', () => boot.classList.remove('down'));
      btn.addEventListener('pointercancel', () => boot.classList.remove('down'));
      btn.addEventListener('click', () => {
        if (pressed) return; pressed = true;
        try { navigator.vibrate([10, 45, 18]); } catch (e) {}   // press and release, like a real button
        TCL.add('update', 'start-up: pressed, reloading');
        show('88'); setTimeout(() => location.reload(), 160);
      });
      await wait(2200);
      if (pressed) return;
      TCL.add('update', 'start-up: not pressed, opened this version');
      boot.classList.remove('ask', 'down'); show('24'); await wait(120);
      done();
    })();
  })();
""")

swap("      <li><b>7 Dec 2026 · Update ready</b>. In the installed app, a slim bar under the header says when a newer version is out: tap it to reload. It checks a few seconds after opening, whenever the app comes back to the front, and every half hour. Page loads also now ask for the newest copy instead of one the browser kept for up to ten minutes.</li>",
     "      <li><b>7 Dec 2026 · Start-up screen</b>. In the installed app, the first screen is an exact copy of Android’s “24” splash, and it checks for a newer version while it shows. Usually the segments light up to 88 and it opens into the app. If there is an update, the display reads <b>UP</b> and the light blinks for two seconds: press the display to update (it clicks under your thumb like a real button), or leave it and the app opens as it is. The check gives up after a second and is skipped offline. The green update bar is gone.</li>\n"
     "      <li><b>7 Dec 2026 · Update ready</b>. Page loads now ask for the newest copy instead of one the browser kept for up to ten minutes.</li>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
