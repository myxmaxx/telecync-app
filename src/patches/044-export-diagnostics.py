"""044 · Export diagnostics: why an export fell back to real time, and a readout that survives saving.

The user saw an export finish with "Done. Preview below, then save." (the real-time recorder's message, not the
fast export's "Done in N s"), and found that a clip that hadn't been played through once wouldn't export. The fast
export had quietly given up and the real-time recorder had taken over, which needs the clip to play.

- Every way the fast export can give up now leaves a short reason: no WebCodecs, Mediabunny didn't load, the video
  can't be decoded, no encoder for this size, the conversion wasn't valid, or the error it stopped on.
- When the real-time recorder finishes, the message says so and gives that reason, e.g.
  "Done (recorded in real time; fast export: can't decode this video). Preview below, then save."
- The line under a finished export (size, time, Depth readout) is kept and added to "Saved as …", so it's still
  there after saving. The fast export's "Done in N s" also goes into that line.

usage: python3 044-export-diagnostics.py in.html out.html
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


# the last export's summary, added to "Saved as …"
swap("  function status(t){ $('status').textContent = t;",
     "  let lastInfo = '', wcWhy = '';   // the last export's summary; why the fast export gave up, if it did\n"
     "  function status(t){ if (lastInfo && /^Saved as /.test(t)) t += ' · ' + lastInfo; $('status').textContent = t;")

# reasons
swap("    if (!srcFile || !window.VideoEncoder || !window.VideoDecoder || !window.VideoFrame || !window.OfflineAudioContext) return false;\n"
     "    try { MB = MB || await import(MB_URL); } catch (e) { return false; }",
     "    wcWhy = '';\n"
     "    if (!srcFile || !window.VideoEncoder || !window.VideoDecoder || !window.VideoFrame || !window.OfflineAudioContext) { wcWhy = !srcFile ? 'no source file' : 'no WebCodecs in this browser'; return false; }\n"
     "    try { MB = MB || await import(MB_URL); } catch (e) { wcWhy = 'Mediabunny didn’t load'; return false; }")
swap("      if (!vt || !(await vt.canDecode())) { restore(); return false; }",
     "      if (!vt || !(await vt.canDecode())) { wcWhy = vt ? 'can’t decode this video' : 'no video track found'; restore(); return false; }")
swap("      if (!vcodec) { restore(); return false; }",
     "      if (!vcodec) { wcWhy = 'no encoder for ' + W + '×' + H; restore(); return false; }")
swap("      if (!conv.isValid) { restore(); return false; }",
     "      if (!conv.isValid) { wcWhy = 'conversion not valid' + (conv.discardedTracks && conv.discardedTracks.length ? ' (' + conv.discardedTracks.map(d => d.reason).join(', ') + ')' : ''); restore(); return false; }")
swap("      if (started) status('Fast export stopped (' + (e && e.message || e) + '). Recording in real time instead…');",
     "      wcWhy = (started ? 'stopped: ' : 'didn’t start: ') + (e && e.message || e);\n"
     "      if (started) status('Fast export stopped (' + (e && e.message || e) + '). Recording in real time instead…');")

# fast export: keep the summary
swap("      status(`Done in ${Math.max(1, Math.round((performance.now() - tStart) / 1000))} s. Preview below, then save.`);",
     "      const secs = Math.max(1, Math.round((performance.now() - tStart) / 1000));\n"
     "      lastInfo = `done in ${secs} s · ` + $('saveNote').textContent;\n"
     "      status(`Done in ${secs} s. Preview below, then save.`);")

# real-time recorder: say so, with the reason
swap("      status('Done. Preview below, then save.');\n    };",
     "      lastInfo = 'recorded in real time' + (wcWhy ? ' (fast export: ' + wcWhy + ')' : '') + ' · ' + $('saveNote').textContent;\n"
     "      status('Done (recorded in real time' + (wcWhy ? '; fast export: ' + wcWhy : '') + '). Preview below, then save.');\n    };")

# changelog
swap("      <li><b>7 Dec 2026 · Faster Depth of field exports on phones</b>",
     "      <li><b>7 Dec 2026 · Export diagnostics</b>. If the fast export gives up and the clip is recorded in real time instead, the finished message now says so and why. The export summary (size, time, Depth of field speed) is kept after saving, next to “Saved as”.</li>\n"
     "      <li><b>7 Dec 2026 · Faster Depth of field exports on phones</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
