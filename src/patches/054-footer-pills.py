"""054 · Footer: Changelog, Log and Privacy on one line, as discreet pills with their own drawers.

- The three stacked sections at the bottom become one row of small, quiet pills in the app's own style (the round
  outlined buttons used for Crop and the preset groups, smaller and dimmer). Tap one and its drawer opens underneath,
  and the pill gets the green light, as a chosen crop does; tap it again to close; tap another to swap. One drawer at a
  time. The drawers hold the same content as before.
- The Log pill shows a red light, in the same place as the green one, when something worth a look has been logged
  since the Log was last opened: a page error, the graphics context lost, a shader failure, Depth of field failing, or
  the fast export giving up or stopping. Opening the Log clears it. Routine entries never light it. Remembered on the
  device until the Log is opened.

usage: python3 054-footer-pills.py in.html out.html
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


swap('  <details id="changelog">',
     '  <div id="fbar"><button class="seg fseg" type="button" data-d="changelog">Changelog</button>'
     '<button class="seg fseg" type="button" data-d="logBox" id="fLog">Log</button>'
     '<button class="seg fseg" type="button" data-d="about">Privacy</button></div>\n'
     '  <details id="changelog">')

swap("#changelog li{margin-bottom:6px}",
     "#changelog li{margin-bottom:6px}\n"
     "#fbar{display:flex;flex-wrap:wrap;gap:8px;margin-top:40px;padding-top:14px;border-top:1px solid var(--line);max-width:720px}\n"
     ".fseg{font-size:11px;padding:4px 11px;color:var(--dim);border-color:var(--line)}\n"
     ".fseg.on{color:var(--fg);border-color:var(--edge)}\n"
     ".fseg.err:not(.on)::before{content:\"\";width:5px;height:5px;border-radius:50%;background:#ff5a48;box-shadow:0 0 5px #ff5a48}\n"
     "#changelog,#logBox,#about{border-top:0!important;margin-top:10px!important;padding-top:0!important}\n"
     "#changelog>summary,#logBox>summary,#about>summary{display:none}\n"
     "#changelog:not([open]),#logBox:not([open]),#about:not([open]){display:none}")

# the Log remembers when something worth a look was added
swap("    save(); if (T.onadd) try { T.onadd(); } catch (e) {}",
     "    save(); if (T.onadd) try { T.onadd(); } catch (e) {}\n"
     "    const bad = k === 'error' || (k === 'gpu' && !/restored/.test(m)) || (k === 'depth' && /fail|could not/i.test(m))\n"
     "      || (k === 'export' && /gave up|stopped|Could not|No supported|cannot record|Playback/.test(m));\n"
     "    if (bad) { try { localStorage.setItem('tcLogErr', '1'); } catch (e) {} if (T.onerr) try { T.onerr(); } catch (e) {} }")

# pills: one drawer at a time; the red light until the Log is opened
swap("  TCL.onadd = () => { if ($('logBox').open) logShow(); };",
     """  TCL.onadd = () => { if ($('logBox').open) logShow(); };
  const fErr = () => { let e = false; try { e = localStorage.getItem('tcLogErr') === '1'; } catch (x) {} $('fLog').classList.toggle('err', e); };
  TCL.onerr = fErr; fErr();
  document.querySelectorAll('.fseg').forEach(b => b.onclick = () => {
    const d = $(b.dataset.d), was = d.open;
    document.querySelectorAll('.fseg').forEach(x => { x.classList.remove('on'); $(x.dataset.d).open = false; });
    if (was) return;
    d.open = true; b.classList.add('on');
    if (b.dataset.d === 'logBox') { try { localStorage.removeItem('tcLogErr'); } catch (x) {} fErr(); }
  });""")

swap("      <li><b>7 Dec 2026 · Start-up update: UPDATE or DISMISS</b>",
     "      <li><b>7 Dec 2026 · Footer</b>. Changelog, Log and Privacy now sit on one line as small pills; tap one to open its drawer underneath. The Log pill shows a red light when something worth a look has been logged, until you open it.</li>\n"
     "      <li><b>7 Dec 2026 · Start-up update: UPDATE or DISMISS</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
