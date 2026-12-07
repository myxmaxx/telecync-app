"""046 · Log: a record of what happened, kept on the device, sent to GitHub with one tap.

- What it records (last 150 entries, kept in this browser only):
  - JavaScript errors and failed promises anywhere on the page, with file and line.
  - The graphics context being lost and restored (a phone running out of graphics memory), and shader compile or
    link failures.
  - Depth of field: getting ready, which chip it runs on, could not start, and errors while working out a frame.
  - Exports: the start (size and frame rate), the finish (fast with its time and Depth readout, or real time with
    the reason), stops, cancels and recording problems; saving.
  - The page being opened.
- A "Log" section under the Changelog shows the latest lines, with three buttons:
  - Send log: opens a new issue on github.com/myxmaxx/telecync-app with the log filled in, plus the app version,
    browser, screen, cores, memory, WebGPU/WebCodecs, whether it's installed, the loaded clip's size and length (not
    its name) and the settings that aren't at zero. Nothing is sent until the user presses Submit on GitHub. The
    oldest lines are dropped if it's too long for a link.
  - Copy: the same text to the clipboard.
  - Clear.
- Nothing is shown on the picture.

usage: python3 046-error-log.py in.html out.html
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


# the log itself, first thing in the script, so it catches errors from the start
swap("<script>\n", """<script>
// ---------- Log: kept in this browser only; sent to GitHub only when the user presses Send log and then Submit ----------
const TCL = (() => {
  let a = [];
  try { a = JSON.parse(localStorage.getItem('tcLog') || '[]'); if (!Array.isArray(a)) a = []; } catch (e) { a = []; }
  const save = () => { try { localStorage.setItem('tcLog', JSON.stringify(a)); } catch (e) {} };
  const T = {onadd: null, all: () => a.slice(), clear: () => { a = []; save(); if (T.onadd) T.onadd(); }};
  T.add = (k, m) => {
    const d = new Date(), p = n => String(n).padStart(2, '0');
    a.push(`${p(d.getDate())}/${p(d.getMonth() + 1)} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())} [${k}] ` + String(m).replace(/\\s+/g, ' ').slice(0, 300));
    if (a.length > 150) a.splice(0, a.length - 150);
    save(); if (T.onadd) try { T.onadd(); } catch (e) {}
  };
  window.addEventListener('error', e => T.add('error', (e.message || 'error') + (e.filename ? ' @' + String(e.filename).split('/').pop() + ':' + e.lineno + ':' + e.colno : '')));
  window.addEventListener('unhandledrejection', e => T.add('error', 'promise: ' + (e.reason && (e.reason.message || e.reason.name) || e.reason)));
  return T;
})();
TCL.add('open', 'page opened');
""", count=1)

# status messages worth keeping
swap("  function status(t){ if (lastInfo && /^Saved as /.test(t)) t += ' · ' + lastInfo; $('status').textContent = t;",
     "  function status(t){ if (lastInfo && /^Saved as /.test(t)) t += ' · ' + lastInfo; $('status').textContent = t;\n"
     "    if (/^(Depth of field|Done|Fast export|Could not|Export cancelled|Playback was blocked|No supported|This browser|Saved as|Recording)/.test(t) && !/downloading the depth model \\d{1,2}%/.test(t)) TCL.add(/^Depth/.test(t) ? 'depth' : 'export', t + (/^Done/.test(t) && lastInfo ? ' · ' + lastInfo : ''));")

# graphics: context lost and restored, shader failures
swap("  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); glLost = true; });",
     "  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); glLost = true; TCL.add('gpu', 'graphics context lost' + (typeof recording !== 'undefined' && recording ? ' during export' : '')); });")
swap("  canvas.addEventListener('webglcontextrestored', () => {",
     "  canvas.addEventListener('webglcontextrestored', () => {\n    TCL.add('gpu', 'graphics context restored');")
swap("if(!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s)); return s; }",
     "if(!gl.getShaderParameter(s, gl.COMPILE_STATUS)) { const m = gl.getShaderInfoLog(s); TCL.add('gpu', 'shader failed: ' + m); throw new Error(m); } return s; }")
swap("if(!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); return p; }",
     "if(!gl.getProgramParameter(p, gl.LINK_STATUS)) { const m = gl.getProgramInfoLog(p); TCL.add('gpu', 'link failed: ' + m); throw new Error(m); } return p; }")

# depth of field errors on a frame
swap("    } catch (e) { console.warn('Depth of field:', e); }",
     "    } catch (e) { console.warn('Depth of field:', e); TCL.add('depth', 'frame failed: ' + (e && e.message || e)); }")

# export start
swap("  $('export').onclick = async () => {\n",
     "  $('export').onclick = async () => {\n"
     "    if (hasVideo && !recording) TCL.add('export', 'start · ' + (+$('outSize').value ? $('outSize').value + 'p' : 'original size') + ' · ' + ($('fpsSel').value || 30) + ' fps' + ((P.tdof || 0) > 0 ? ' · depth of field ' + (+P.tdof).toFixed(2) : ''));\n")

# the Log section under the changelog
swap("""    </ul>
  </details>
</div>""", """    </ul>
  </details>
  <details id="logBox">
    <summary>Log</summary>
    <p>What the app did and any errors, kept on this device only. <b>Send log</b> opens a new issue on GitHub with it filled in, plus the app version, browser, screen and settings (not the clip’s name); nothing is sent until you press Submit there.</p>
    <div class="btnRow"><button class="resetBtn" id="logSend">Send log</button><button class="resetBtn" id="logCopy">Copy</button><button class="resetBtn" id="logClear">Clear</button></div>
    <p id="logNote"></p>
    <pre id="logText"></pre>
  </details>
</div>""")
swap("#changelog li{margin-bottom:6px}",
     "#changelog li{margin-bottom:6px}\n"
     "#logBox{margin-top:16px;padding-top:12px;border-top:1px solid var(--line);font-size:11px;color:var(--dim);line-height:1.6;max-width:720px}\n"
     "#logBox summary{cursor:pointer;color:var(--mid);font-size:11px}\n"
     "#logBox .btnRow{margin:8px 0}\n"
     "#logText{white-space:pre-wrap;word-break:break-word;font:10px/1.5 ui-monospace,Menlo,Consolas,monospace;color:var(--mid);max-height:260px;overflow:auto;margin:8px 0 0}")

# wiring: report text, send to GitHub, copy, clear
swap("  let lastInfo = '', wcWhy = '';",
     """  // ---------- Log section ----------
  function logReport(){
    const ver = ((document.querySelector('#changelog li b') || {}).textContent || '').trim();
    const nz = Object.keys(Z).filter(k => Math.abs((+P[k]) - (+Z[k])) > 1e-6).map(k => k + ' ' + (+P[k]).toFixed(2)).join(', ');
    const dev = [navigator.userAgent, `screen ${screen.width}×${screen.height} @${window.devicePixelRatio || 1}x`, `cores ${navigator.hardwareConcurrency || '?'}, memory ${navigator.deviceMemory || '?'} GB`,
      `WebGPU ${navigator.gpu ? 'yes' : 'no'}, WebCodecs ${window.VideoEncoder ? 'yes' : 'no'}, installed ${matchMedia('(display-mode: standalone)').matches ? 'yes' : 'no'}`].join('\\n');
    const clip = hasVideo ? `clip ${video.videoWidth}×${video.videoHeight}, ${(video.duration || 0).toFixed(1)} s` + (srcFile ? `, ${(srcFile.size / 1048576).toFixed(1)} MB, ${srcFile.type || 'unknown type'}` : '')
      : (imgSrc ? 'photo loaded' : 'nothing loaded');
    return {head: `Version: ${ver}\\n${dev}\\n${clip}\\nSettings: ${nz || 'all at zero'}\\nDepth of field: ${DA && DA.sess ? (DA.cpu ? 'processor' : 'graphics chip') : (DA && DA.failed ? 'failed' : 'not started')}`, lines: TCL.all()};
  }
  const logText = (r, lines) => '```\\n' + r.head + '\\n\\nLog:\\n' + lines.join('\\n') + '\\n```';
  function logShow(){ const L = TCL.all(); $('logText').textContent = L.length ? L.slice(-40).reverse().join('\\n') : 'Nothing logged yet.'; }
  TCL.onadd = () => { if ($('logBox').open) logShow(); };
  $('logBox').addEventListener('toggle', () => { if ($('logBox').open) logShow(); });
  $('logSend').onclick = () => {
    const r = logReport(); let lines = r.lines, body = logText(r, lines);
    while (encodeURIComponent(body).length > 7000 && lines.length > 5) { lines = lines.slice(Math.ceil(lines.length / 6)); body = logText(r, ['(older lines left out)'].concat(lines)); }
    const d = new Date(), title = 'Log ' + d.toISOString().slice(0, 16).replace('T', ' ');
    const url = 'https://github.com/myxmaxx/telecync-app/issues/new?title=' + encodeURIComponent(title) + '&body=' + encodeURIComponent(body);
    const w = window.open(url, '_blank', 'noopener');
    $('logNote').textContent = w === null ? 'Couldn’t open GitHub here. Use Copy and paste it instead.' : 'Opened GitHub: press Submit there to send it.';
  };
  $('logCopy').onclick = async () => {
    try { await navigator.clipboard.writeText(logText(logReport(), TCL.all())); $('logNote').textContent = 'Copied.'; }
    catch (e) { $('logNote').textContent = 'Couldn’t copy here.'; }
  };
  $('logClear').onclick = () => { TCL.clear(); $('logNote').textContent = 'Cleared.'; };
  let lastInfo = '', wcWhy = '';""")

# changelog
swap("      <li><b>7 Dec 2026 · 3G sound</b>",
     "      <li><b>7 Dec 2026 · Log</b>. A new <b>Log</b> section at the bottom keeps a record, on this device only, of exports (fast or real time, and why), Depth of field, graphics problems and any errors. <b>Send log</b> opens a new GitHub issue with it filled in, plus the app version, browser, screen and settings; nothing is sent until you press Submit there. <b>Copy</b> puts the same text on the clipboard.</li>\n"
     "      <li><b>7 Dec 2026 · 3G sound</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
