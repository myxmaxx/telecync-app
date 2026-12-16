"""086 · Chronophotography finds people with a pose model, and draws Marey's lines.
From 7312 / 6856 (a handheld party clip): the depth-based figure also printed the ceiling lamps, sliced close-ups flat
and depended on the big depth model. Now Chronophotography uses MediaPipe's pose model (Pose Landmarker lite, about
6 MB, plus its runtime from jsDelivr, cached by the service worker; the model is kept in 'tc-models' like the depth
model; tasks-vision 0.10.35, the last release without usage logging to Google). Up to four people: their combined person mask is the figure (nothing else prints: not lamps, not dunes), and
their 33 body points give a new adjustment:
- Lines: Marey's geometric chronophotograph (the user's 7304): a dark figure, with white lines down the limbs and dots
  at the joints; every exposure stays on the plate, the current pose is drawn full.
The depth model is no longer started for Chronophotography. Until the pose model is ready, the picture's brightest
parts stand in. Preview runs the pose model about ten times a second; an export runs it on every frame.
Control (Film): Lines (0 the figures .. 1 the lines). Changelog '16 Dec 2026 · Chronophotography: people, and Lines'.

usage: python3 086-pose-chrono.py in.html out.html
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


# ---- control, default, help ----
swap("      ['chrs',     'Solarisation',       0, 1,   0.01],\n",
     "      ['chrs',     'Solarisation',       0, 1,   0.01],\n"
     "      ['chrl',     'Lines',              0, 1,   0.01],\n")
swap("chr:0,chrd:0,chrs:0,", "chr:0,chrd:0,chrs:0,chrl:0,")
swap("Needs movement: someone walking, dancing or jumping across a wide shot. Uses the depth model from Depth of field: the first time it downloads (about 30 to 50 MB), then works offline, on your device.</b>",
     "Needs movement: someone walking, dancing or jumping across a wide shot. Finds the people with a small pose model: the first time it downloads (about 20 MB), then works offline, on your device. Only people print.</b>")
swap('"chrs": "',
     '"chrl": "With Chronophotography: Marey\'s geometric photographs. The people go dark and white lines run down their limbs, with dots at the joints; every pose stays on the plate, so a movement becomes a fan of lines. In between, the figures and the lines mix.", "chrs": "')

# ---- the figure comes from the pose model's person mask (bound as dep), not the depth ----
swap("    float k = hasDep > 0.5 ? smoothstep(0.08, 0.2, texture2D(dep, C(q)).r - texture2D(rmd, vec2(0.5, C(q).y)).r) : smoothstep(0.55, 0.85, L);",
     "    float k = hasDep > 0.5 ? smoothstep(0.3, 0.7, texture2D(dep, C(q)).r) : smoothstep(0.55, 0.85, L);")
swap("  // Chronophotography. The figure: depth above the usual depth of its row (rmd: one texel per row), so a person\n  // stands out from a floor or a beach; without depth, the picture's brightest parts\n",
     "  // Chronophotography. The figure: the pose model's person mask (bound as dep); until it is ready, the picture's\n  // brightest parts\n")
# the lines: drawn on a canvas in JS, mixed in by Lines
swap("  uniform float hasDep, amt, drg, sol, seed, fr;\n  uniform vec2 ins, px;",
     "  uniform sampler2D lns;\n  uniform float hasDep, amt, drg, sol, seed, fr, lin;\n  uniform vec2 ins, px;")
swap("    // the plate: a soft vignette, dust and a few scratches that change with each plate, a little grain\n",
     "    // Lines: the dark figures with the lines and joints of every exposure (Marey's geometric chronophotograph)\n"
     "    if (lin > 0.0) v = mix(v, clamp(texture2D(lns, C(q)).r + 0.07 * FIG(q), 0.0, 1.0), lin);\n"
     "    // the plate: a soft vignette, dust and a few scratches that change with each plate, a little grain\n")
swap("    UCh = {}; ['src','dep','rmd','st','hasDep','amt','drg','sol','seed','fr','ins','px'].forEach(",
     "    UCh = {}; ['src','dep','rmd','st','lns','hasDep','amt','drg','sol','seed','fr','lin','ins','px'].forEach(")

# ---- the pose model ----
swap("  async function daFetch(url){", "  async function daFetch(url, label){")
swap("      status('Depth of field: downloading the depth model' + (total ? ' ' + Math.round(got / total * 100) + '%' : '…') + ' (once only)');",
     "      status((label || 'Depth of field: downloading the depth model') + (total ? ' ' + Math.round(got / total * 100) + '%' : '…') + ' (once only)');")
swap("  function daLoad(){",
     """  // The pose model (MediaPipe Pose Landmarker, lite): people's 33 body points and a mask of each person.
  // Run on a small copy of the whole frame (the same picture the depth model sees)
  var PO = {lm: null, loading: null, failed: false, busy: false, cpu: false, c: document.createElement('canvas'), x: null,
            tex: null, have: false, dirty: false, poses: [], lt: 0,
            lc: document.createElement('canvas'), lx: null, pc: document.createElement('canvas'), px: null, ltex: null};
  PO.x = PO.c.getContext('2d', {willReadFrequently: true}); PO.lx = PO.lc.getContext('2d'); PO.px = PO.pc.getContext('2d');
  // 0.10.35: the last release that sends nothing anywhere (from 1.0 the library posts usage logs to Google)
  const MPV_URL = 'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@0.10.35/';
  const PO_URL = 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task';
  function poLoad(){
    if (PO.loading) return PO.loading;
    PO.loading = (async () => {
      try {
        status('Chronophotography: getting the pose model ready…');
        const V = await import(MPV_URL + 'vision_bundle.mjs');
        const fs = await V.FilesetResolver.forVisionTasks(MPV_URL + 'wasm');
        const buf = new Uint8Array(await daFetch(PO_URL, 'Chronophotography: downloading the pose model'));
        const opts = d => ({baseOptions: {modelAssetBuffer: buf.slice(), delegate: d}, runningMode: 'IMAGE', numPoses: 4,
                            minPoseDetectionConfidence: 0.4, minPosePresenceConfidence: 0.4, outputSegmentationMasks: true});
        // on the processor: on the graphics chip the person masks come back as textures of the library's own WebGL,
        // and reading them back can give empty masks; the lite model on a 256-pixel picture is quick on the processor
        PO.lm = await V.PoseLandmarker.createFromOptions(fs, opts('CPU')); PO.cpu = true;
        status('Pose model ready'); PO.dirty = true;
      } catch (e) { PO.failed = true; status('The pose model could not start: ' + (e && e.message ? e.message : e)); TCL.add('pose', 'load failed: ' + (e && e.message || e)); }
    })();
    return PO.loading;
  }
  // finds the people in one picture: their points (PO.poses: [x, y, visibility] from the top left, 0..1) and their
  // combined mask (PO.tex, 1 = a person)
  function poRun(img){
    if (!PO.lm || PO.busy) return;
    PO.busy = true;
    try {
      const iw = img.displayWidth || img.videoWidth || img.naturalWidth || img.width, ih = img.displayHeight || img.videoHeight || img.naturalHeight || img.height;
      if (!iw || !ih) return;
      const a = iw / ih, L = 256, W = a >= 1 ? L : Math.max(32, Math.round(L * a)), H = a >= 1 ? Math.max(32, Math.round(L / a)) : L;
      if (PO.c.width !== W || PO.c.height !== H) { PO.c.width = W; PO.c.height = H; }
      PO.x.drawImage(img, 0, 0, W, H);
      PO.lm.detect(PO.c, r => {
        PO.poses = (r.landmarks || []).map(p => p.map(l => [l.x, l.y, l.visibility == null ? 1 : l.visibility]));
        let mw = 1, mh = 1, mk = null;
        (r.segmentationMasks || []).forEach(m => {
          const f = m.getAsFloat32Array();
          if (!mk) { mw = m.width; mh = m.height; mk = new Uint8Array(mw * mh); }
          if (m.width === mw && m.height === mh) for (let i = 0; i < f.length; i++) { const v = f[i] * 255; if (v > mk[i]) mk[i] = v; }
        });
        if (!mk) mk = new Uint8Array(1);
        if (!PO.tex) PO.tex = mkTex();
        gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, PO.tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, mw, mh, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, mk);
        gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.activeTexture(gl.TEXTURE0);
        PO.have = true; PO.dirty = true;
      });
    } catch (e) { TCL.add('pose', 'frame failed: ' + (e && e.message || e)); }
    finally { PO.busy = false; }
  }
  // Marey's lines: the limbs as lines, the joints as dots
  const PO_BONES = [[11,13],[13,15],[12,14],[14,16],[11,12],[23,24],[11,23],[12,24],[23,25],[25,27],[24,26],[26,28],[27,31],[28,32],[0,11],[0,12]];
  const PO_JOINTS = [0,11,12,13,14,15,16,23,24,25,26,27,28];
  function poDraw(ctx, w, h){
    ctx.strokeStyle = '#fff'; ctx.fillStyle = '#fff'; ctx.lineWidth = Math.max(1, Math.max(w, h) / 420); ctx.lineCap = 'round';
    const r = Math.max(1.5, Math.max(w, h) / 230);
    PO.poses.forEach(p => {
      ctx.beginPath();
      PO_BONES.forEach(([a, b]) => { if (p[a] && p[b] && p[a][2] > 0.4 && p[b][2] > 0.4) { ctx.moveTo(p[a][0] * w, p[a][1] * h); ctx.lineTo(p[b][0] * w, p[b][1] * h); } });
      ctx.stroke();
      PO_JOINTS.forEach(j => { if (p[j] && p[j][2] > 0.4) { ctx.beginPath(); ctx.arc(p[j][0] * w, p[j][1] * h, r, 0, 6.2832); ctx.fill(); } });
    });
  }
  function daLoad(){""")

# ---- Chronophotography no longer needs the depth model ----
swap("if (DA && DA.dirty) { DA.dirty = false; if (((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0 || (P.chr || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }",
     "if (DA && DA.dirty) { DA.dirty = false; if (((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }\n"
     "    if (PO.dirty) { PO.dirty = false; if ((P.chr || 0) > 0 && (!hasVideo || video.paused) && !vf) changed = true; }")
swap("      const depOn = !showOrig && ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0 || (P.chr || 0) > 0) && !!DA;   // Rayograph, Caravaggio and Chronophotography need the depth too",
     "      const depOn = !showOrig && ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) && !!DA;   // Rayograph and Caravaggio need the depth too")
swap("          if ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0 || (P.chr || 0) > 0) {\n            if (t === trimA) { DA.snap = true;",
     "          if ((P.chr || 0) > 0) { await poLoad(); while (PO.busy) await new Promise(r => setTimeout(r, 5)); poRun(frame); PO.dirty = false; }   // the people in every exported frame\n"
     "          if ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) {\n            if (t === trimA) { DA.snap = true;")
swap("+ '|' + (P.chr || 0) + '|' + (P.chrd || 0) + '|' + (P.chrs || 0);",
     "+ '|' + (P.chr || 0) + '|' + (P.chrd || 0) + '|' + (P.chrs || 0) + '|' + (P.chrl || 0);")

# ---- the pass: the person mask in place of the depth; the pose model runs in preview; the lines canvas ----
swap("""        const hd = !!(DA && DA.have && DA.tex);
        if (hd && DA.prev && DA.prev !== chrPrev) {
          // the usual depth of each row (its median), one texel per row
          chrPrev = DA.prev; const pw = DA.pw, ph = DA.ph, rm = new Uint8Array(ph), row = new Float32Array(Math.ceil(pw / 2));
          for (let y = 0; y < ph; y++) { let k = 0; for (let x = 0; x < pw; x += 2) row[k++] = DA.prev[y * pw + x]; const r = row.subarray(0, k).sort(); rm[y] = Math.round(r[k >> 1] * 255); }
          if (!chrRow) chrRow = mkTex();
          gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, chrRow); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, 1, ph, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, rm);
          gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.activeTexture(gl.TEXTURE0);
        }
""",
     """        // the people: the pose model, started the first time; live, about ten times a second (an export runs it on
        // every frame before drawing)
        if (!PO.loading) poLoad();
        if (PO.lm && !vf && up && !PO.busy && performance.now() - PO.lt > 90) { PO.lt = performance.now(); poRun(up); }
        const hd = !!(PO.have && PO.tex);
""")
swap("""        if (reset) chrSeed = (Math.abs(pb) * 7.31 + (cutAge === 0 ? 3.7 : 0)) % 97;
        chrPb = pb; chrEb = eb; chrT = t; chrN++;""",
     """        if (reset) chrSeed = (Math.abs(pb) * 7.31 + (cutAge === 0 ? 3.7 : 0)) % 97;
        chrPb = pb; chrEb = eb; chrT = t; chrN++;
        // Lines: every exposure's lines stay on a plate canvas; the current pose is drawn over it
        const linOn = (P.chrl || 0) > 0 && PO.have;
        if (linOn) {
          const LW = accW >= accH ? 720 : Math.max(64, Math.round(720 * accW / Math.max(1, accH))), LH = accW >= accH ? Math.max(64, Math.round(720 * accH / Math.max(1, accW))) : 720;
          if (PO.lc.width !== LW || PO.lc.height !== LH) { PO.lc.width = PO.pc.width = LW; PO.lc.height = PO.pc.height = LH; }
          if (reset) PO.px.clearRect(0, 0, LW, LH);
          if (expo) { PO.px.globalAlpha = 0.9; poDraw(PO.px, LW, LH); PO.px.globalAlpha = 1; }
          PO.lx.fillStyle = '#000'; PO.lx.fillRect(0, 0, LW, LH); PO.lx.drawImage(PO.pc, 0, 0); poDraw(PO.lx, LW, LH);
          if (!PO.ltex) PO.ltex = mkTex();
          gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, PO.ltex);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, PO.lc);
          gl.activeTexture(gl.TEXTURE0);
        }""")
swap("        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, hd ? DA.tex : srcNow);\n        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);\n        gl.uniform1i(UCs.src, 0);",
     "        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, hd ? PO.tex : srcNow);\n        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);\n        gl.uniform1i(UCs.src, 0);")
swap("        gl.uniform1f(UCs.hasDep, hd && chrRow ? 1 : 0);", "        gl.uniform1f(UCs.hasDep, hd ? 1 : 0);")
swap("        gl.uniform1i(UCh.src, 0); gl.uniform1i(UCh.dep, 2); gl.uniform1i(UCh.st, 3); gl.uniform1i(UCh.rmd, 4);\n        gl.uniform1f(UCh.hasDep, hd && chrRow ? 1 : 0);",
     "        if (linOn) { gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, PO.ltex); gl.activeTexture(gl.TEXTURE0); }\n"
     "        gl.uniform1i(UCh.src, 0); gl.uniform1i(UCh.dep, 2); gl.uniform1i(UCh.st, 3); gl.uniform1i(UCh.rmd, 4); gl.uniform1i(UCh.lns, 6); gl.uniform1f(UCh.lin, linOn ? Math.min(1, P.chrl) : 0);\n"
     "        gl.uniform1f(UCh.hasDep, hd ? 1 : 0);")

swap("      <li><b>16 Dec 2026 · Chronophotography: plate fix</b>.",
     "      <li><b>16 Dec 2026 · Chronophotography: people, and Lines</b>. Chronophotography now finds the people with a small pose model (about 20 MB the first time, then offline), so only people print: no more lamps, dunes or sliced close-ups, and it no longer needs the depth model. New adjustment, <b>Lines</b>: Marey's geometric photographs, white lines down the limbs and dots at the joints, every pose kept on the plate.</li>\n"
     "      <li><b>16 Dec 2026 · Chronophotography: plate fix</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
