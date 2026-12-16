"""094 · Depth of field: eye focus.
Depth of field focused on the nearest large thing (the 85th percentile of the depth), so in 7343 her hand and the
microphone, nearer than her face, were sharp and her face soft. Mocked on 7343 (focus read from the depth at the eyes:
face sharp, hand soft); the user: go.
MediaPipe Face Landmarker (tasks-vision 0.10.35 as for the pose model; face_landmarker.task, about 4 MB, from
storage.googleapis.com, cached in 'tc-models', CPU), started when Depth of field is on. With Focus point at 0 and a face
found, the focus target is the median depth at the largest face's eyes (iris centres and eye corners) instead of the
nearest thing; Focus pull eases to it as before. No face, or Focus point above 0: as before.
Live about ten times a second; an export runs it on every frame.

usage: python3 094-eye-focus.py in.html out.html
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


# ---- the face model ----
swap("""  // Marey's lines: the limbs as lines, the joints as dots""",
     """  // The face model (MediaPipe Face Landmarker): for Depth of field, where the eyes are (FA.faces: each face's 478 points,
  // [x, y] from the top left, 0..1), on the same whole-frame picture the depth model sees
  var FA = {lm: null, loading: null, failed: false, busy: false, faces: [], lt: 0, dirty: false,
            c: document.createElement('canvas'), x: null};
  FA.x = FA.c.getContext('2d', {willReadFrequently: true});
  const FA_URL = 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task';
  function faLoad(){
    if (FA.loading) return FA.loading;
    FA.loading = (async () => {
      try {
        status('Getting the face model ready…');
        const V = await import(MPV_URL + 'vision_bundle.mjs');
        const fs = await V.FilesetResolver.forVisionTasks(MPV_URL + 'wasm');
        const buf = new Uint8Array(await daFetch(FA_URL, 'Downloading the face model'));
        FA.lm = await V.FaceLandmarker.createFromOptions(fs, {baseOptions: {modelAssetBuffer: buf, delegate: 'CPU'}, runningMode: 'IMAGE', numFaces: 4,
                                                              minFaceDetectionConfidence: 0.4, minFacePresenceConfidence: 0.4});
        status('Face model ready'); FA.dirty = true;
      } catch (e) { FA.failed = true; status('The face model could not start: ' + (e && e.message ? e.message : e)); TCL.add('face', 'load failed: ' + (e && e.message || e)); }
    })();
    return FA.loading;
  }
  function faRun(img){
    if (!FA.lm || FA.busy) return;
    FA.busy = true;
    try {
      const iw = img.displayWidth || img.videoWidth || img.naturalWidth || img.width, ih = img.displayHeight || img.videoHeight || img.naturalHeight || img.height;
      if (!iw || !ih) return;
      const a = iw / ih, L = 640, W = a >= 1 ? L : Math.max(32, Math.round(L * a)), H = a >= 1 ? Math.max(32, Math.round(L / a)) : L;
      if (FA.c.width !== W || FA.c.height !== H) { FA.c.width = W; FA.c.height = H; }
      FA.x.drawImage(img, 0, 0, W, H);
      const r = FA.lm.detect(FA.c);
      FA.faces = ((r && r.faceLandmarks) || []).map(f => f.map(p => [p.x, p.y]));
      FA.dirty = true;
    } catch (e) { TCL.add('face', 'frame failed: ' + (e && e.message || e)); }
    finally { FA.busy = false; }
  }
  // the depth at the eyes of the largest face (median of the iris centres and eye corners), or null
  function faEyeDepth(){
    if (!FA || !FA.faces.length || !DA || !DA.prev) return null;
    let best = null, bw = 0;
    FA.faces.forEach(f => { let x0 = 1, x1 = 0; f.forEach(p => { if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; }); if (x1 - x0 > bw) { bw = x1 - x0; best = f; } });
    if (!best) return null;
    const v = [468, 473, 33, 133, 263, 362].filter(k => best[k]).map(k => {
      const x = Math.min(DA.pw - 1, Math.max(0, Math.round(best[k][0] * DA.pw - 0.5))), y = Math.min(DA.ph - 1, Math.max(0, Math.round(best[k][1] * DA.ph - 0.5)));
      return DA.prev[y * DA.pw + x];
    }).sort((p, q) => p - q);
    return v.length ? v[v.length >> 1] : null;
  }
  // Marey's lines: the limbs as lines, the joints as dots""")

# ---- Depth of field: start the model, run it live, focus on the eyes ----
swap("""      if (dofOn && DA.have) {
        if (!DA.fb || DA.fbW !== accW || DA.fbH !== accH) { DA.fb = mkFB(accW, accH); DA.fbW = accW; DA.fbH = accH; }""",
     """      // eye focus: the face model, started the first time; live about ten times a second (exports run it every frame)
      if (dofOn && FA && !FA.loading) faLoad();
      if (dofOn && FA && FA.lm && !vf && up && !FA.busy && performance.now() - FA.lt > 90) { FA.lt = performance.now(); faRun(up); }
      if (dofOn && DA.have) {
        if (!DA.fb || DA.fbW !== accW || DA.fbH !== accH) { DA.fb = mkFB(accW, accH); DA.fbW = accW; DA.fbH = accH; }""")
swap("          const ss = DA.ss, tgt = ss[Math.min(ss.length - 1, Math.max(0, Math.floor(ss.length * (0.85 - 0.8 * (P.tfoc || 0)))))];",
     "          const ss = DA.ss, eye = (P.tfoc || 0) > 0 ? null : faEyeDepth();   // Focus point 0: the eyes when there is a face\n"
     "          const tgt = eye != null ? eye : ss[Math.min(ss.length - 1, Math.max(0, Math.floor(ss.length * (0.85 - 0.8 * (P.tfoc || 0)))))];")
# a still picture redraws when the eyes are found
swap("    if (PO.dirty) { PO.dirty = false;",
     "    if (FA && FA.dirty) { FA.dirty = false; if ((P.tdof || 0) > 0 && (!hasVideo || video.paused) && !vf) changed = true; }\n    if (PO.dirty) { PO.dirty = false;")
# exports: the eyes in every frame
swap("          if ((P.chr || 0) > 0 || (P.pdy || 0) > 0) { await poLoad();",
     "          if ((P.tdof || 0) > 0) { await faLoad(); while (FA.busy) await new Promise(r => setTimeout(r, 5)); faRun(frame); FA.dirty = false; }   // the eyes in every exported frame\n"
     "          if ((P.chr || 0) > 0 || (P.pdy || 0) > 0) { await poLoad();")

# ---- help, privacy, credits, changelog ----
swap('"tfoc": "With Depth of field: where the focus sits. <b>0 keeps the nearest thing sharp</b> (a face in a selfie);',
     '"tfoc": "With Depth of field: where the focus sits. <b>At 0 it focuses on the eyes when there is a face</b> (found by a small face model, about 4 MB the first time), otherwise on the nearest thing;')
swap("      <li>Only when you use Chronophotography or Photodynamism: MediaPipe Tasks Vision from jsDelivr, and its pose model (about 6 MB) from Google (storage.googleapis.com). This version of MediaPipe sends nothing back.</li>\n",
     "      <li>Only when you use Chronophotography or Photodynamism: MediaPipe Tasks Vision from jsDelivr, and its pose model (about 6 MB) from Google (storage.googleapis.com). This version of MediaPipe sends nothing back.</li>\n"
     "      <li>Only when you turn on Depth of field: the same MediaPipe, and its face model (about 4 MB) from Google (storage.googleapis.com), to focus on the eyes.</li>\n")
swap("      <li><b>MediaPipe Tasks Vision</b> and its <b>Pose Landmarker</b> model,",
     "      <li><b>MediaPipe Tasks Vision</b> and its <b>Pose Landmarker</b> and <b>Face Landmarker</b> models,")
swap("      <li><b>17 Dec 2026 · Rayograph eyes removed</b>.",
     "      <li><b>17 Dec 2026 · Eye focus</b>. Depth of field focuses on the eyes when there is a face, the way a camera's eye autofocus does, instead of on the nearest thing (a hand or a microphone held up to the camera no longer takes the focus). Raise Focus point to choose it yourself, as before.</li>\n"
     "      <li><b>17 Dec 2026 · Rayograph eyes removed</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
