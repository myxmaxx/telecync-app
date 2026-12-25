"""141 · Film grain that survives the export ("Grain fix").
Measured: at the old data rate Film's file kept about a third of its light grain and next to none of its colour grain. An encoder
throws faint grain away first, colour before light. Three times the data rate alone brings back two thirds of the light grain and
hardly any of the colour, so: (1) looks with film grain get up to 2.8 times the data rate, by how much grain there is; (2) a few
frames of the clip are encoded on this phone and read back, and the grain goes in just strong enough to come out as in the
preview. The preview, photos and looks without film grain are unchanged.

usage: python3 141-export-grain.py in.html out.html   (after 140)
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


# the shader: light grain and colour grain, each with its own strength going into the encoder (1, 1 on screen)
swap("  uniform float lite; //", "  uniform vec2 gk;      // film grain on its way into an export: strength of the light grain, of the colour grain\n  uniform float lite; //")
swap("      vec3 g = mix(vec3(g1), vec3(g1) * 0.7 + gc * 0.5, 1.0 - mono);",
     "      float gy = dot(gc, vec3(0.299, 0.587, 0.114));\n      vec3 g = mix(vec3(g1) * gk.x, vec3(g1 * 0.7 + gy * 0.5) * gk.x + (gc - gy) * 0.5 * gk.y, 1.0 - mono);")
swap("'splitX','lite','vt','dlTex'", "'splitX','lite','gk','vt','dlTex'")
swap("    gl.uniform1f(U.lite, lite && !recording && !exporting ? 1 : 0);", "    gl.uniform1f(U.lite, lite && !recording && !exporting ? 1 : 0); gl.uniform2f(U.gk, GK[0], GK[1]);")
swap("gl.uniform1f(U.splitX, -1); gl.uniform1f(U.lite, 0);", "gl.uniform1f(U.splitX, -1); gl.uniform1f(U.lite, 0); gl.uniform2f(U.gk, 1, 1);")

swap("  let primeAvg = true; //", "  let GK = [1, 1];     // film grain on its way into an export (light, colour); 1, 1 on screen\n  let primeAvg = true; //")

# the check
swap("  let MB = null, wcConv = null, wcCancelled = false;\n", r'''  let MB = null, wcConv = null, wcCancelled = false;
  // Film grain in an export. The encoder drops the faintest detail first, and how much depends on the phone, so ten frames of
  // the clip are encoded and read back before the export starts. For each: the picture without grain, with the preview's
  // grain, and what came out of the encoder. The grain then goes in just strong enough to come out as in the preview
  const GK0 = [1.25, 1.7], GKN = 256;
  const grainRate = () => 0.13 + 0.23 * Math.min(1, Math.max(0, P.grain || 0) / 0.3);
  function grainRead(c, put){
    if (!grainRead.x) grainRead.x = Object.assign(document.createElement('canvas'), {width: GKN, height: GKN}).getContext('2d', {willReadFrequently: true});
    put(grainRead.x); const d = grainRead.x.getImageData(0, 0, GKN, GKN).data, n = GKN * GKN, y = new Float32Array(n), r = new Float32Array(n);
    for (let i = 0; i < n; i++) { const j = i * 4; y[i] = d[j] * 0.299 + d[j + 1] * 0.587 + d[j + 2] * 0.114; r[i] = (d[j] - y[i]) * 0.713; }
    return [y, r];
  }
  // what is finer than about nine pixels in a − b
  function grainFine(a, b){
    const N = GKN, n = N * N, d = new Float32Array(n), h = new Float32Array(n), o = new Float32Array(n), R = 4, w = 2 * R + 1; for (let i = 0; i < n; i++) d[i] = a[i] - b[i];
    for (let y = 0; y < N; y++) { let q = 0; for (let x = -R; x <= R; x++) q += d[y * N + Math.max(0, x)]; for (let x = 0; x < N; x++) { h[y * N + x] = q / w; q += d[y * N + Math.min(N - 1, x + R + 1)] - d[y * N + Math.max(0, x - R)]; } }
    for (let x = 0; x < N; x++) { let q = 0; for (let y = -R; y <= R; y++) q += h[Math.max(0, y) * N + x]; for (let y = 0; y < N; y++) { const i = y * N + x; o[i] = d[i] - q / w; q += h[Math.min(N - 1, y + R + 1) * N + x] - h[Math.max(0, y - R) * N + x]; } }
    return o;
  }
  function grainFit(shots){
    const T = 32, m = GKN / T, k = [1, 1], pairs = shots.filter(s => s.out);
    if (pairs.length < 3) return null;
    for (let c = 0; c < 2; c++) {
      const want = new Float64Array(m * m), got = new Float64Array(m * m), same = new Float64Array(m * m);
      for (const s of pairs) { const G = grainFine(s.one[c], s.none[c]), E = grainFine(s.out[c], s.none[c]); for (let i = 0; i < G.length; i++) { const j = ((i / GKN / T) | 0) * m + ((i % GKN / T) | 0); want[j] += G[i] * G[i]; got[j] += E[i] * E[i]; same[j] += G[i] * E[i]; } }
      const per = pairs.length * T * T, q = [], z = []; for (let j = 0; j < m * m; j++) if (want[j] / per > (c ? 0.02 : 0.12)) { q.push(Math.sqrt(want[j] / Math.max(1e-6, got[j]))); z.push(same[j] / want[j]); }
      if (q.length < 6) { if (c === 1 && (P.mono || 0) > 0.95) { k[1] = 1; continue; } return null; }
      q.sort((a, b) => a - b); z.sort((a, b) => a - b);
      // as much fine detail as the preview has; and, where the encoder's own noise stands in for a faint grain, enough of the grain itself
      k[c] = GK0[c] * Math.max(q[q.length >> 1], Math.min(1.6, (c ? 0 : 0.75) / Math.max(0.05, z[z.length >> 1])));
    }
    return [Math.min(2, Math.max(1, k[0])), Math.min(2.4, Math.max(1, k[1]))];
  }
''')
swap("lastSrcTime = -1; setBusy(false); showTrim();\n    };\n    video.pause();\n    recording = true;", "lastSrcTime = -1; setBusy(false); showTrim(); GK = [1, 1];\n    };\n    video.pause();\n    recording = true;")
swap("W * H * fps * 0.42)) : Math.min(20e6, Math.max(3e6, W * H * fps * 0.13)));", "W * H * fps * 0.42)) : (P.grain || 0) > 0 ? Math.min(40e6, Math.max(4e6, W * H * fps * grainRate())) : Math.min(20e6, Math.max(3e6, W * H * fps * 0.13)));")
swap("      let firstTs = null;\n      const process = async sample => {\n        if (firstTs === null) firstTs = sample.timestamp;\n        const t = trimA + (sample.timestamp - firstTs);",
     "      let firstTs = null, runAt = trimA, shots = null;   // shots: only while the grain is being checked\n      const process = async sample => {\n        if (firstTs === null) firstTs = sample.timestamp;\n        const t = runAt + (sample.timestamp - firstTs);")
swap("sgRun(frame, t, t === trimA);", "sgRun(frame, t, t === runAt);")
swap("            if (t === trimA) { DA.snap = true;", "            if (t === runAt) { DA.snap = true;")
swap("          vf = {src: frame, t, now: base + (t - trimA) * 1000}; draw();\n",
     r'''          vf = {src: frame, t, now: base + (t - trimA) * 1000};
          if (shots) { const one = k => { GK = k; draw(); return grainRead(canvas, x => x.drawImage(canvas, (W - GKN) >> 1, (H - GKN) >> 1, GKN, GKN, 0, 0, GKN, GKN)); };
            if (shots.length >= 4) shots.push({t: t - runAt, none: one([0, 0]), one: one([1, 1])}); else shots.push({}); GK = GK0; }
          draw();
''')
swap("      conv.onProgress = p => {", r'''      if ((P.grain || 0) > 0 && !sgOn()) GK = GK0;
      if ((P.grain || 0) >= 0.1 && !sgOn() && Math.min(W, H) >= GKN && end - trimA > 0.6) {
        // a third of the way in, where the clip is likely to be in full light
        status('Checking how this phone keeps the grain…'); const g0 = performance.now(); let k = null;
        try {
          const len = 10.5 / fps; runAt = Math.max(trimA, Math.min(end - len - 0.05, trimA + (end - trimA) * 0.35)); shots = [];
          const tg = new MB.BufferTarget(), small = wcConv = await MB.Conversion.init({
            input, output: new MB.Output({format: new MB.Mp4OutputFormat({fastStart: 'in-memory'}), target: tg}), tracks: 'primary', showWarnings: false,
            trim: {start: runAt, end: runAt + len},
            video: {codec: vcodec, bitrate, frameRate: fps, width: W, height: H, fit: 'fill',
              crop: cr ? {left: Math.round(cr.x), top: Math.round(cr.y), width: Math.round(cr.w), height: Math.round(cr.h)} : undefined,
              allowTransformationMetadata: false, forceTranscode: true, keyFrameInterval: 2, process, processedWidth: W, processedHeight: H},
            audio: {discard: true}});
          await small.execute();
          const back = new MB.Input({source: new MB.BufferSource(tg.buffer), formats: MB.ALL_FORMATS}), bt = await back.getPrimaryVideoTrack(); let b0 = null;
          for await (const f of new MB.VideoSampleSink(bt).samples()) { if (b0 === null) b0 = f.timestamp; const s = shots.find(q => q.none && Math.abs(q.t - (f.timestamp - b0)) < 0.4 / fps); if (s) s.out = grainRead(null, x => f.draw(x, (W - GKN) >> 1, (H - GKN) >> 1, GKN, GKN, 0, 0, GKN, GKN)); f.close(); }
          back.dispose(); k = grainFit(shots);
        } catch (e) { if (wcCancelled) throw e; TCL.add('export', 'grain check failed: ' + (e && e.message || e)); }
        GK = k || GK0; TCL.add('export', `grain · light ×${GK[0].toFixed(2)}, colour ×${GK[1].toFixed(2)}${k ? '' : ' (not measured)'} · ${Math.round(performance.now() - g0)} ms`);
        shots = null; firstTs = null; runAt = trimA; wcConv = conv; accFresh = true; primeAvg = true; lastSrcTime = -1; status('Exporting…');
      }
      conv.onProgress = p => {''')
swap("(canvas.width * canvas.height > 1.5e6 ? 12e6 : 8e6) * (sgOn() ? 2.2 : 1);", "(canvas.width * canvas.height > 1.5e6 ? 12e6 : 8e6) * (sgOn() ? 2.2 : 1 + 1.2 * Math.min(1, (P.grain || 0) / 0.3));")

i = s.index("      <li><b>2")
s = s[:i] + "      <li><b>26 Dec 2026 · Film grain in exports</b>. Saved videos now keep the grain you see in the preview. Until now most of it was lost on the way, above all its colour, and skin came out too smooth. Before each export the app encodes ten frames to see how your phone treats the grain, and sets its strength to match. Files with plenty of grain, such as Film and Art Film, are up to three times larger. Looks without film grain are as before.</li>\n" + s[i:]
open(dst, 'w', encoding='utf-8').write(s)
