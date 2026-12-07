"""043 · Phone speed for Depth of field exports, and a speed readout.

Depth of field was the slowest part of an export by far: the depth model ran on every frame. On a phone without
WebGPU it runs on the processor, single-threaded (GitHub Pages can't turn on the browser's multi-threading), which
can take hundreds of milliseconds a frame.

- Export: the model now runs only as often as it needs to. It times itself, and if one run takes longer than about
  60 ms it works out the depth for 1 frame in 2, 3 or 4 (never less than about 8 times a second at 30 fps) and the
  frames between reuse the latest depth. On a fast machine (WebGPU, desktop) it still runs on every frame, so
  desktop exports are unchanged. A cut always gets a fresh depth straight away: each frame is compared, at 24x24
  pixels, with the one the depth came from.
- When the depth is reused, each new depth counts for more (70% instead of 40%), so the blur doesn't lag behind
  movement any longer than before.
- On the processor (no WebGPU) the model works on a slightly smaller picture, 224 pixels on the long side instead of
  266: about 30% less work; the depth is blurred anyway, so the difference is hard to see.
- Readout: after an export with Depth of field, the line under the finished video says how long the depth took per
  run, whether it ran on the graphics chip or the processor, and how often it ran, e.g.
  "Depth: 180 ms (processor), 1 frame in 3". "Depth of field ready" also says which one it is using.
  Nothing is shown on the picture.

usage: python3 043-phone-speed.py in.html out.html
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


# which engine the model runs on
swap("""        DA.ort = ort; DA.sess = sess; DA.inName = sess.inputNames[0]; DA.outName = sess.outputNames[0];
        status('Depth of field ready'); DA.dirty = true;""",
     """        DA.ort = ort; DA.sess = sess; DA.inName = sess.inputNames[0]; DA.outName = sess.outputNames[0];
        DA.cpu = !gpuSess;
        status('Depth of field ready (' + (DA.cpu ? 'on the processor, slower' : 'on the graphics chip') + ')'); DA.dirty = true;""")
swap("""        if (gpu) { try { sess = await ort.InferenceSession.create(buf, {executionProviders: ['webgpu']}); } catch (e) { sess = null; } }""",
     """        let gpuSess = false;
        if (gpu) { try { sess = await ort.InferenceSession.create(buf, {executionProviders: ['webgpu']}); gpuSess = true; } catch (e) { sess = null; } }""")

# smaller picture for the model on the processor
swap("""        return a >= 1 ? [266, Math.max(140, Math.round(266 / a / 14) * 14)] : [Math.max(140, Math.round(266 * a / 14) * 14), 266];""",
     """        const L = DA.cpu ? 224 : 266;   // on the processor, a little smaller: about 30% less work
        return a >= 1 ? [L, Math.max(140, Math.round(L / a / 14) * 14)] : [Math.max(140, Math.round(L * a / 14) * 14), L];""")

# when depth is reused between frames, each new one counts for more, so the blur keeps up
swap("        if (df < 0.2) for (let i = 0; i < n; i++) d[i] = DA.prev[i] * 0.6 + d[i] * 0.4;",
     "        const kw = (DA.k || 1) > 1 ? 0.7 : 0.4;\n"
     "        if (df < 0.2) for (let i = 0; i < n; i++) d[i] = DA.prev[i] * (1 - kw) + d[i] * kw;")

# export: run the model only as often as needed, always on a cut, and time it
swap("""          if ((P.tdof || 0) > 0) { if (t === trimA) DA.snap = true; await daLoad(); while (DA.busy) await new Promise(r => setTimeout(r, 5)); await daRun(frame); DA.dirty = false; }""",
     """          if ((P.tdof || 0) > 0) {
            if (t === trimA) { DA.snap = true; DA.st = {f: 0, n: 0, ms: 0, last: -9}; DA.k = 1; DA.thumb = null; }
            await daLoad(); while (DA.busy) await new Promise(r => setTimeout(r, 5));
            const st = DA.st || (DA.st = {f: 0, n: 0, ms: 0, last: -9}); st.f++;
            // a cut? compare this frame with the one the depth came from, at 24x24
            let cut = false;
            try {
              const tc = DA.tc || (DA.tc = Object.assign(document.createElement('canvas'), {width: 24, height: 24})), tx = DA.tx || (DA.tx = tc.getContext('2d', {willReadFrequently: true}));
              tx.drawImage(frame, 0, 0, 24, 24); const td = tx.getImageData(0, 0, 24, 24).data;
              if (DA.thumb) { let df = 0; for (let i = 0; i < td.length; i += 4) df += Math.abs(td[i] - DA.thumb[i]) + Math.abs(td[i + 1] - DA.thumb[i + 1]); cut = df / (576 * 2 * 255) > 0.12; }
              DA.thumbNow = td;
            } catch (e) {}
            if (st.n === 0 || cut || st.f - st.last >= DA.k) {
              const t0 = performance.now(); await daRun(frame); const ms = performance.now() - t0;
              st.n++; st.ms += ms; st.last = st.f; DA.thumb = DA.thumbNow;
              // slow model: work out the depth for 1 frame in 2, 3 or 4, never less than about 8 times a second
              DA.k = Math.max(1, Math.min(4, Math.round((st.ms / st.n) / 60), Math.floor(fps / 7.5)));
            }
            DA.dirty = false;
          }""")

# readout under the finished video
swap("""      $('saveNote').textContent = `${(resultBlob.size / 1048576).toFixed(1)} MB · MP4 · ${W}×${H}`;""",
     """      $('saveNote').textContent = `${(resultBlob.size / 1048576).toFixed(1)} MB · MP4 · ${W}×${H}` +
        ((P.tdof || 0) > 0 && DA.st && DA.st.n ? ` · Depth: ${Math.round(DA.st.ms / DA.st.n)} ms (${DA.cpu ? 'processor' : 'graphics chip'}), ${DA.st.n >= DA.st.f ? 'every frame' : '1 frame in ' + Math.max(1, Math.round(DA.st.f / DA.st.n))}` : '');""")

# changelog
swap("      <li><b>7 Dec 2026 · VHS Archive and Tintype</b>",
     "      <li><b>7 Dec 2026 · Faster Depth of field exports on phones</b>. The depth model times itself during an export: where it is slow, it works out the depth for 1 frame in 2, 3 or 4 (never less than about 8 times a second) and reuses it in between, with a fresh one at every cut. Fast machines still work it out for every frame. Without WebGPU it also works on a slightly smaller picture. After an export, the line under the video says how long the depth took and how often it ran.</li>\n"
     "      <li><b>7 Dec 2026 · VHS Archive and Tintype</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
