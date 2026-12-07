"""039 · Focus point and Focus pull (Cinema tab, with Depth of field).

- Focus point: where the focus sits, from the nearest large thing (0, as before: the 85th percentile of depth) to
  the furthest (100: the 5th percentile). It still follows the scene, so at 50 it keeps whatever is mid-distance in
  focus as things move about.
- Focus pull: how the focus travels when the subject changes, as a lens would. It moves on a critically damped
  spring (eases out and in, never overshoots) timed in clip time, so live and export behave alike. 0 = quick
  (about a quarter of a second), 100 = a slow, deliberate pull of about two seconds. On a cut, a seek or a paused
  clip or photo it jumps straight there.
- The focus is now worked out at draw time from the latest depth, so moving Focus point on a paused clip or photo
  shows at once.

usage: python3 039-focus.py in.html out.html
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


# controls, defaults, help
swap("      ['tdof',     'Depth of field',     0, 1,   0.01],\n",
     "      ['tdof',     'Depth of field',     0, 1,   0.01],\n"
     "      ['tfoc',     'Focus point',        0, 1,   0.01],\n"
     "      ['tpull',    'Focus pull',         0, 1,   0.01],\n")
swap("vdep:0,tdof:0};", "vdep:0,tdof:0,tfoc:0,tpull:0};")
swap('const HELP = {"tdof":',
     'const HELP = {"tfoc": "With Depth of field: where the focus sits. <b>0 keeps the nearest thing sharp</b> (a face in a selfie); raise it to focus further back, so a figure behind a pillar stays sharp and the pillar goes soft. It still follows the scene as things move.", '
     '"tpull": "With Depth of field: how the focus travels when the subject changes, like a lens being turned. 0 is quick; 100 is a slow, deliberate pull of about two seconds. On a cut it jumps straight there.", "tdof":')

# keep the sorted depth, and flag cuts so the focus jumps
swap("""        if (df < 0.2) for (let i = 0; i < n; i++) d[i] = DA.prev[i] * 0.6 + d[i] * 0.4;
      }""", """        if (df < 0.2) for (let i = 0; i < n; i++) d[i] = DA.prev[i] * 0.6 + d[i] * 0.4;
        else DA.snap = true;
      }""")
swap("""      const f = ss[Math.floor(ss.length * 0.85)];
      DA.focus = DA.have ? DA.focus * 0.7 + f * 0.3 : f;""",
     """      const f = ss[Math.floor(ss.length * 0.85)];
      DA.focus = DA.have ? DA.focus * 0.7 + f * 0.3 : f;
      DA.ss = ss;""")

# focus at draw time: target from Focus point, travelling on a spring (Focus pull)
swap("""        gl.uniform1f(UDf.amt, 0.012 * P.tdof / 0.7); gl.uniform1f(UDf.foc, DA.focus);""",
     """        let foc = DA.focus;
        if (DA.ss && DA.ss.length) {
          const ss = DA.ss, tgt = ss[Math.min(ss.length - 1, Math.max(0, Math.floor(ss.length * (0.85 - 0.8 * (P.tfoc || 0)))))];
          const now = vf ? vf.t : performance.now() / 1000, still = !vf && (!hasVideo || video.paused);
          const dt = DA.ft == null ? -1 : now - DA.ft; DA.ft = now;
          if (still || DA.snap || DA.fp == null || !(dt > 0) || dt > 0.5) { DA.fp = tgt; DA.fv = 0; DA.snap = false; }
          else {
            // critically damped: settles in about 0.25 s at 0, about 2 s at 100
            const w = 4 / (0.25 + 1.75 * (P.tpull || 0)), steps = Math.ceil(dt / 0.01), h = dt / steps;
            for (let i = 0; i < steps; i++) { DA.fv += (w * w * (tgt - DA.fp) - 2 * w * DA.fv) * h; DA.fp += DA.fv * h; }
          }
          foc = DA.fp;
        }
        gl.uniform1f(UDf.amt, 0.012 * P.tdof / 0.7); gl.uniform1f(UDf.foc, foc);""")

# redraw a paused clip or photo when the focus controls move
swap("+ '|' + (P.tdof || 0);", "+ '|' + (P.tdof || 0) + '|' + (P.tfoc || 0) + '|' + (P.tpull || 0);")

# a fresh start for each export
swap("""          if ((P.tdof || 0) > 0) { await daLoad();""",
     """          if ((P.tdof || 0) > 0) { if (t === trimA) DA.snap = true; await daLoad();""")

# changelog
swap("      <li><b>7 Dec 2026 · Depth of field</b>",
     "      <li><b>7 Dec 2026 · Focus point and Focus pull</b> (Cinema tab, with Depth of field). <b>Focus point</b> sets where the focus sits, from the nearest thing (0, as before) to the furthest, and still follows the scene as things move. <b>Focus pull</b> sets how the focus travels when the subject changes: it eases off and settles like a lens being turned, from quick at 0 to a slow two-second pull at 100. On a cut it jumps straight there.</li>\n"
     "      <li><b>7 Dec 2026 · Depth of field</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
