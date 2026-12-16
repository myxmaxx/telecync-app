"""092 · Rayograph eyes.
The user's 7339 (from 7343: blue eyes, soft light) printed the eyes as pale smudges, where 7342 (brown eyes, bright
whites) prints them as a pale iris against grey whites. The trace goes by brightness, and in 7343 the whites are
darker than the skin and the blue iris nearly as light as the whites, so the whole eye prints solid. Mocked on 7343
with face landmarks (whites grey, iris solid, edges soft); the user: try it, roll back if it doesn't work.
MediaPipe Face Landmarker (same tasks-vision 0.10.35 as the pose model; face_landmarker.task, about 4 MB, from
storage.googleapis.com, cached in 'tc-models', CPU) finds each eye opening and iris. They are drawn on a small canvas
(R = eye opening, G = iris inside it, softened by about 0.2% of the width) and read in fsRay's STOP: inside the eye
the trace becomes 1 - 0.06*min(tra, 1) for the whites (7342's grey; solid when Translucency is 0) and 1 for the iris.
Everything outside the eyes is unchanged. Live about ten times a second; an export runs it on every frame.
Texture unit 3 in the Rayograph pass (every pass that uses unit 3 binds it itself).

usage: python3 092-rayograph-eyes.py in.html out.html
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


# ---- the shader: inside the eyes, the whites grey and the iris solid ----
swap("""  uniform sampler2D src, dep;
  uniform float foc, asp, hasDep, amt, thr, tra;
  uniform vec2 ins;
  float D(vec2 q){ return hasDep > 0.5 ? texture2D(dep, q).r : mix(0.25, 0.95, dot(texture2D(src, q).rgb, vec3(0.299, 0.587, 0.114))); }""",
     """  uniform sampler2D src, dep, eyeT;
  uniform float foc, asp, hasDep, amt, thr, tra, hasEye;
  uniform vec2 ins;
  float D(vec2 q){ return hasDep > 0.5 ? texture2D(dep, q).r : mix(0.25, 0.95, dot(texture2D(src, q).rgb, vec3(0.299, 0.587, 0.114))); }""")
swap("""    return o * clamp(1.0 + 0.02 * tra + 0.2 * tra * (0.5 - L), 1.0 - 0.1 * tra, 1.0); } // the trace (Translucency): darker parts (hair) stop more light than bare skin""",
     """    float tr = clamp(1.0 + 0.02 * tra + 0.2 * tra * (0.5 - L), 1.0 - 0.1 * tra, 1.0);   // the trace (Translucency): darker parts (hair) stop more light than bare skin
    // the eyes (face landmarks): the whites let a little light through, the iris none, whatever its colour
    if (hasEye > 0.5) { vec2 e = texture2D(eyeT, q).rg; tr = mix(tr, mix(1.0 - 0.06 * min(tra, 1.0), 1.0, e.g), e.r); }
    return o * tr; }""")
swap("URy = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr','tra'].forEach(",
     "URy = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr','tra','eyeT','hasEye'].forEach(")

# ---- the face model ----
swap("""  // Marey's lines: the limbs as lines, the joints as dots""",
     """  // The face model (MediaPipe Face Landmarker): for Rayograph, each eye opening and iris, drawn on FA.c
  // (R = the eye opening, G = the iris inside it), the right way round for the depth's convention (top row first)
  var FA = {lm: null, loading: null, failed: false, busy: false, n: 0, lt: 0, dirty: false, have: false, tex: null,
            ic: document.createElement('canvas'), ix: null, c: document.createElement('canvas'), x: null,
            m: document.createElement('canvas'), mx: null};
  FA.ix = FA.ic.getContext('2d', {willReadFrequently: true}); FA.x = FA.c.getContext('2d'); FA.mx = FA.m.getContext('2d');
  const FA_URL = 'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task';
  const FA_EYES = [[[249,390,373,374,380,381,382,362,398,384,385,386,387,388,466,263], 473, [474,475,476,477]],
                   [[7,163,144,145,153,154,155,133,173,157,158,159,160,161,246,33], 468, [469,470,471,472]]];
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
  // finds the faces in one picture and draws their eyes
  function faRun(img){
    if (!FA.lm || FA.busy) return;
    FA.busy = true;
    try {
      const iw = img.displayWidth || img.videoWidth || img.naturalWidth || img.width, ih = img.displayHeight || img.videoHeight || img.naturalHeight || img.height;
      if (!iw || !ih) return;
      const a = iw / ih, L = 640; let W = a >= 1 ? L : Math.max(32, Math.round(L * a));
      let H = a >= 1 ? Math.max(32, Math.round(L / a)) : L;
      if (FA.ic.width !== W || FA.ic.height !== H) { FA.ic.width = W; FA.ic.height = H; }
      FA.ix.drawImage(img, 0, 0, W, H);
      const r = FA.lm.detect(FA.ic), faces = (r && r.faceLandmarks) || [];
      // the eyes are drawn larger than the model's picture (long side 1280), so they keep their shape
      const k = 1280 / L; W = Math.round(W * k); H = Math.round(H * k);
      if (FA.c.width !== W || FA.c.height !== H) { FA.c.width = W; FA.c.height = H; FA.m.width = W; FA.m.height = H; }
      const m = FA.mx; m.globalCompositeOperation = 'source-over'; m.fillStyle = '#000'; m.fillRect(0, 0, W, H);
      faces.forEach(f => FA_EYES.forEach(([ring, ci, ir]) => {
        if (!f[ci]) return;
        m.save(); m.beginPath(); ring.forEach((k, i) => { const p = f[k]; if (i) m.lineTo(p.x * W, p.y * H); else m.moveTo(p.x * W, p.y * H); }); m.closePath();
        m.fillStyle = '#f00'; m.fill(); m.clip();
        const c = f[ci]; let rr = 0; ir.forEach(k => { rr += Math.hypot((f[k].x - c.x) * W, (f[k].y - c.y) * H); }); rr /= ir.length;
        m.globalCompositeOperation = 'lighter'; m.fillStyle = '#0f0'; m.beginPath(); m.arc(c.x * W, c.y * H, rr, 0, 6.2832); m.fill();
        m.restore(); m.globalCompositeOperation = 'source-over';
      }));
      // softened, so the eyes sit in the face rather than being cut out
      const x = FA.x; x.fillStyle = '#000'; x.fillRect(0, 0, W, H);
      x.filter = 'blur(' + (0.0021 * Math.max(W, H)).toFixed(2) + 'px)'; x.drawImage(FA.m, 0, 0); x.filter = 'none';
      if (!FA.tex) FA.tex = mkTex();
      gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, FA.tex);
      const fl = gl.getParameter(gl.UNPACK_FLIP_Y_WEBGL), pm = gl.getParameter(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, FA.c);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, fl); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, pm);
      gl.activeTexture(gl.TEXTURE0);
      FA.n = faces.length; FA.have = true; FA.dirty = true;
    } catch (e) { TCL.add('face', 'frame failed: ' + (e && e.message || e)); }
    finally { FA.busy = false; }
  }
  // Marey's lines: the limbs as lines, the joints as dots""")

# ---- the Rayograph pass: start the model, run it live, bind the eyes ----
swap("""        const hd = !!(DA && DA.have && DA.tex);
        gl.useProgram(progRay); gl.bindFramebuffer(gl.FRAMEBUFFER, rayFB.f); gl.viewport(0, 0, rw, rh);""",
     """        const hd = !!(DA && DA.have && DA.tex);
        // the eyes: the face model, started the first time; live about ten times a second (exports run it every frame)
        if (FA && !FA.loading) faLoad();
        if (FA && FA.lm && !vf && up && !FA.busy && performance.now() - FA.lt > 90) { FA.lt = performance.now(); faRun(up); }
        const he = !!(FA && FA.have && FA.tex && FA.n > 0);
        gl.useProgram(progRay); gl.bindFramebuffer(gl.FRAMEBUFFER, rayFB.f); gl.viewport(0, 0, rw, rh);
        if (he) { gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, FA.tex); }
        gl.uniform1i(URy.eyeT, 3); gl.uniform1f(URy.hasEye, he ? 1 : 0);""")
# a still picture redraws when the eyes arrive
swap("    if (PO.dirty) { PO.dirty = false;",
     "    if (FA && FA.dirty) { FA.dirty = false; if ((P.ray || 0) > 0 && (!hasVideo || video.paused) && !vf) changed = true; }\n    if (PO.dirty) { PO.dirty = false;")
# exports: the eyes in every frame
swap("          if ((P.chr || 0) > 0 || (P.pdy || 0) > 0) { await poLoad();",
     "          if ((P.ray || 0) > 0) { await faLoad(); while (FA.busy) await new Promise(r => setTimeout(r, 5)); faRun(frame); FA.dirty = false; }   // the eyes in every exported frame\n"
     "          if ((P.chr || 0) > 0 || (P.pdy || 0) > 0) { await poLoad();")

# ---- help, privacy, credits, changelog ----
swap("then works offline, on your device.</b> Until the depth is ready, the picture's brightness stands in.\"",
     "then works offline, on your device.</b> Until the depth is ready, the picture's brightness stands in. The eyes are found by a small face model (about 4 MB the first time): the whites print grey and the iris solid, whatever the eye colour.\"")
swap("      <li>Only when you use Chronophotography or Photodynamism: MediaPipe Tasks Vision from jsDelivr, and its pose model (about 6 MB) from Google (storage.googleapis.com). This version of MediaPipe sends nothing back.</li>\n",
     "      <li>Only when you use Chronophotography or Photodynamism: MediaPipe Tasks Vision from jsDelivr, and its pose model (about 6 MB) from Google (storage.googleapis.com). This version of MediaPipe sends nothing back.</li>\n"
     "      <li>Only when you use Rayograph: the same MediaPipe, and its face model (about 4 MB) from Google (storage.googleapis.com), to find the eyes.</li>\n")
swap("      <li><b>MediaPipe Tasks Vision</b> and its <b>Pose Landmarker</b> model,",
     "      <li><b>MediaPipe Tasks Vision</b> and its <b>Pose Landmarker</b> and <b>Face Landmarker</b> models,")
swap("      <li><b>17 Dec 2026 · Title removed</b>.",
     "      <li><b>17 Dec 2026 · Rayograph eyes</b>. Rayograph finds the eyes with a small face model: the whites print grey and the iris solid, so the eyes read in the print whatever their colour or the light. The rest of the print is unchanged.</li>\n"
     "      <li><b>17 Dec 2026 · Title removed</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
