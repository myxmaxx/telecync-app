"""038 · Depth of field (Cinema tab): real depth of field, from an AI depth model that runs on the device.

- The model is Depth Anything V2 Small (Apache 2.0, (c) the Depth Anything V2 authors), the converted copy published
  by onnx-community on Hugging Face. It is downloaded the first time Depth of field is turned on (about 50 MB for
  the half-precision copy used with WebGPU, 27 MB for the compressed copy used otherwise), kept in the browser's
  cache for offline use, and run with ONNX Runtime Web (loaded from jsDelivr, like Mediabunny). No picture ever
  leaves the device.
- Each frame is guessed at about 266 pixels on its long side (a multiple of 14, as the model needs). The depth is
  scaled between its 2nd and 98th percentiles (1 = near), smoothed over frames (each new guess is 40% of what is
  used) so the blur doesn't breathe, and the smoothing restarts on a cut.
- Focus: the nearest large thing (the 85th percentile of depth), eased between frames, so faces close to the camera
  are picked out.
- The blur is its own pass before pass 1, so every other effect (VHS softness, colour, depth, film) treats the
  blurred picture as its source. It gathers 32 points in a disc; a point counts if its own blur reaches this far,
  and a point further away than this one only counts if this one is blurred enough to reach it, so a sharp face
  doesn't spread over the blurred background and the background doesn't creep over the face. 70 = up to 1.2% of
  the picture width (the designed look); 100 is 30% more.
- Live: the depth is worked out as fast as the device manages and the latest one is used, so on a phone it can trail
  behind movement. Export: worked out for every frame, so exports are right but slower (much slower on a phone).
- Photos work too. Preset pictures don't use it.

usage: python3 038-depth-of-field.py in.html out.html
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


# control, default, help
swap("      ['comp',     'Compression',        0, 1,   0.01],\n",
     "      ['comp',     'Compression',        0, 1,   0.01],\n      ['tdof',     'Depth of field',     0, 1,   0.01],\n")
swap("vres:0,vbrt:0,vwht:0,vdep:0};", "vres:0,vbrt:0,vwht:0,vdep:0,tdof:0};")
swap('const HELP = {"vres":',
     'const HELP = {"tdof": "Real depth of field: an AI model works out how far away each part of the picture is, keeps the nearest subject sharp and blurs what is behind. <b>The first time, it downloads the depth model (about 30 to 50 MB), then works offline. It runs on your device; nothing is sent anywhere.</b> Exports with it are slower.", "vres":')

# changelog
swap("      <li><b>7 Dec 2026 · New VHS</b>",
     "      <li><b>7 Dec 2026 · Depth of field</b> (Cinema tab). Real depth of field: an AI model (Depth Anything V2 Small, Apache 2.0, by the Depth Anything V2 authors) works out how far away each part of the picture is, on your device, and the nearest subject stays sharp while what is behind blurs. The model downloads the first time (about 30 to 50 MB) and then works offline. Exports work out the depth for every frame, so they take longer, much longer on a phone.</li>\n"
     "      <li><b>7 Dec 2026 · New VHS</b>")

# the blur pass
swap("  // VHS: a small soft copy of the frame",
     """  // Depth of field: blurs the new frame by its distance from the focus, from the AI depth map (dep: 1 = near).
  // Written the right way up, so pass 1 reads it exactly as it reads the frame itself
  const fsDof = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D src, dep;
  uniform float amt, foc, asp;
  uniform vec2 ins; // stay 2 source pixels inside the picture, as pass 1 does, so a stray edge line isn't spread
  float coc(float d){ return clamp(abs(d - foc) / 0.35, 0.0, 1.0) * amt; }
  void main(){
    vec2 q = clamp(vec2(uv.x, 1.0 - uv.y), ins, 1.0 - ins);
    float d0 = texture2D(dep, q).r, c0 = coc(d0);
    vec3 a = texture2D(src, q).rgb; float w = 1.0;
    for (int i = 0; i < 32; i++) {
      float fi = float(i) + 0.5, r = sqrt(fi / 32.0) * amt, an = fi * 2.39996;
      vec2 p = clamp(q + vec2(cos(an), sin(an) * asp) * r, ins, 1.0 - ins);
      float ds = texture2D(dep, p).r, cs = coc(ds);
      // counts if its blur reaches here; if it lies further back, only if this point is blurred enough to reach it
      float k = step(r, cs) * (ds >= d0 - 0.03 ? 1.0 : step(r, c0));
      a += texture2D(src, p).rgb * k; w += k;
    }
    gl_FragColor = vec4(a / w, 1.0);
  }`;
  // VHS: a small soft copy of the frame""")

# the depth model: loading, running, and the depth texture
swap("  function vhsLow(srcTex, w, h){",
     """  // Depth of field: the AI depth model (Depth Anything V2 Small, Apache 2.0) on ONNX Runtime Web
  // var, not const: the first frames are drawn before this part of the script has run
  var DA = {ort: null, sess: null, loading: null, failed: false, busy: false, fixed: 0, inName: '', outName: '',
              c: document.createElement('canvas'), x: null, tex: null, fb: null, fbW: 0, fbH: 0, prev: null, pw: 0, ph: 0,
              focus: 0.8, have: false, dirty: false, f16in: false};
  DA.x = DA.c.getContext('2d', {willReadFrequently: true});
  const ORT_URL = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.31.1/dist/';
  const DA_URL = 'https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/';
  async function daFetch(url){
    let cache = null;
    try { cache = await caches.open('tc-models'); const hit = await cache.match(url); if (hit) return await hit.arrayBuffer(); } catch (e) { cache = null; }
    const r = await fetch(url); if (!r.ok) throw new Error('download ' + r.status);
    const total = +r.headers.get('content-length') || 0, rd = r.body.getReader(), parts = []; let got = 0;
    for (;;) {
      const {done, value} = await rd.read(); if (done) break;
      parts.push(value); got += value.length;
      status('Depth of field: downloading the depth model' + (total ? ' ' + Math.round(got / total * 100) + '%' : '…') + ' (once only)');
    }
    const buf = new Uint8Array(got); let o = 0; for (const p of parts) { buf.set(p, o); o += p.length; }
    try { if (cache) await cache.put(url, new Response(buf.slice().buffer)); } catch (e) {}
    return buf.buffer;
  }
  function daLoad(){
    if (DA.loading) return DA.loading;
    DA.loading = (async () => {
      try {
        status('Depth of field: getting ready…');
        const ort = await import(ORT_URL + 'ort.webgpu.min.mjs');
        ort.env.wasm.wasmPaths = ORT_URL;
        let gpu = false;
        try { gpu = !!(navigator.gpu && await navigator.gpu.requestAdapter()); } catch (e) {}
        const buf = await daFetch(DA_URL + (gpu ? 'model_fp16.onnx' : 'model_quantized.onnx'));
        status('Depth of field: starting the depth model…');
        let sess = null;
        if (gpu) { try { sess = await ort.InferenceSession.create(buf, {executionProviders: ['webgpu']}); } catch (e) { sess = null; } }
        if (!sess) sess = await ort.InferenceSession.create(gpu ? await daFetch(DA_URL + 'model_quantized.onnx') : buf, {executionProviders: ['wasm']});
        DA.ort = ort; DA.sess = sess; DA.inName = sess.inputNames[0]; DA.outName = sess.outputNames[0];
        status('Depth of field ready'); DA.dirty = true;   // redraw, so a paused clip or a photo gets its depth
      } catch (e) { DA.failed = true; status('Depth of field could not start: ' + (e && e.message ? e.message : e)); }
    })();
    return DA.loading;
  }
  const f16to32 = h => { const s = h & 0x8000 ? -1 : 1, e = (h >> 10) & 31, m = h & 1023;
    return e === 0 ? s * m * 5.960464477539063e-8 : e === 31 ? (m ? NaN : s * Infinity) : s * Math.pow(2, e - 15) * (1 + m / 1024); };
  const f32to16 = v => { const f = new Float32Array([v]), u = new Uint32Array(f.buffer)[0], s = (u >> 16) & 0x8000, e = ((u >> 23) & 255) - 112, m = u & 0x7fffff;
    return e <= 0 ? s : e >= 31 ? s | 0x7c00 : s | (e << 10) | (m >> 13); };
  // works out the depth of one picture and keeps it in DA.tex (1 = near), smoothed over frames
  async function daRun(img){
    if (!DA.sess || DA.busy) return;
    DA.busy = true;
    try {
      const iw = img.displayWidth || img.videoWidth || img.naturalWidth || img.width, ih = img.displayHeight || img.videoHeight || img.naturalHeight || img.height;
      if (!iw || !ih) return;
      const size = () => {
        if (DA.fixed) return [DA.fixed, DA.fixed];
        const a = iw / ih;
        return a >= 1 ? [266, Math.max(140, Math.round(266 / a / 14) * 14)] : [Math.max(140, Math.round(266 * a / 14) * 14), 266];
      };
      let [W, H] = size();
      if (DA.c.width !== W || DA.c.height !== H) { DA.c.width = W; DA.c.height = H; }
      DA.x.drawImage(img, 0, 0, W, H);
      let px = DA.x.getImageData(0, 0, W, H).data;
      const tensor = () => {
        const n = W * H, f = new Float32Array(3 * n), m = [0.485, 0.456, 0.406], sd = [0.229, 0.224, 0.225];
        for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) f[c * n + i] = (px[i * 4 + c] / 255 - m[c]) / sd[c];
        if (!DA.f16in) return new DA.ort.Tensor('float32', f, [1, 3, H, W]);
        const h = new Uint16Array(f.length); for (let i = 0; i < f.length; i++) h[i] = f32to16(f[i]);
        return new DA.ort.Tensor('float16', h, [1, 3, H, W]);
      };
      let out = null;
      for (let tries = 0; tries < 3 && !out; tries++) {
        try { out = (await DA.sess.run({[DA.inName]: tensor()}))[DA.outName]; }
        catch (e) {
          // some copies of the model take half-precision input, some a fixed 518x518 picture
          if (tries === 0 && !DA.f16in) DA.f16in = true;
          else if (!DA.fixed) { DA.f16in = false; DA.fixed = 518; [W, H] = size(); DA.c.width = W; DA.c.height = H; DA.x.drawImage(img, 0, 0, W, H); px = DA.x.getImageData(0, 0, W, H).data; }
          else throw e;
        }
      }
      const dims = out.dims, ow = dims[dims.length - 1], oh = dims[dims.length - 2], n = ow * oh;
      let v = out.data;
      if (out.type === 'float16' && !(v instanceof Float32Array)) { const u = v; v = new Float32Array(n); for (let i = 0; i < n; i++) v[i] = f16to32(u[i]); }
      // scale between the 2nd and 98th percentiles
      const smp = []; for (let i = 0; i < n; i += Math.max(1, Math.floor(n / 3000))) smp.push(v[i]);
      smp.sort((a, b) => a - b);
      const lo = smp[Math.floor(smp.length * 0.02)], hi = smp[Math.floor(smp.length * 0.98)], sc = 1 / Math.max(1e-6, hi - lo);
      const d = new Float32Array(n); for (let i = 0; i < n; i++) d[i] = Math.min(1, Math.max(0, (v[i] - lo) * sc));
      // smooth over frames, restarting on a cut
      if (DA.prev && DA.pw === ow && DA.ph === oh) {
        let df = 0; for (let i = 0; i < n; i += 7) df += Math.abs(d[i] - DA.prev[i]); df /= n / 7;
        if (df < 0.2) for (let i = 0; i < n; i++) d[i] = DA.prev[i] * 0.6 + d[i] * 0.4;
      }
      DA.prev = d; DA.pw = ow; DA.ph = oh;
      // focus: the nearest large thing
      const ss = []; for (let i = 0; i < n; i += Math.max(1, Math.floor(n / 3000))) ss.push(d[i]);
      ss.sort((a, b) => a - b);
      const f = ss[Math.floor(ss.length * 0.85)];
      DA.focus = DA.have ? DA.focus * 0.7 + f * 0.3 : f;
      const b = new Uint8Array(n); for (let i = 0; i < n; i++) b[i] = d[i] * 255;
      if (!DA.tex) DA.tex = mkTex();
      gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, DA.tex);
      gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, ow, oh, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, b);
      gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
      gl.activeTexture(gl.TEXTURE0);
      DA.have = true; DA.dirty = true;
    } catch (e) { console.warn('Depth of field:', e); }
    finally { DA.busy = false; }
  }
  function vhsLow(srcTex, w, h){""")

# programs
swap("progLow = mkProg(fsLow); vhLow = null;", "progLow = mkProg(fsLow); vhLow = null; progDof = mkProg(fsDof); if (DA) DA.fb = null;")
swap("  let progLow, ULo,", "  let progDof, UDf;\n  let progLow, ULo,")
swap("[prog, progAcc, progAvg, progCopy, progMv, progLow].forEach(pr =>", "[prog, progAcc, progAvg, progCopy, progMv, progLow, progDof].forEach(pr =>")
swap("    ULo = {src: gl.getUniformLocation(progLow, 'src'), lres: gl.getUniformLocation(progLow, 'lres')};\n",
     "    ULo = {src: gl.getUniformLocation(progLow, 'src'), lres: gl.getUniformLocation(progLow, 'lres')};\n"
     "    UDf = {}; ['src','dep','amt','foc','asp','ins'].forEach(n => UDf[n] = gl.getUniformLocation(progDof, n));\n")

# frames: the blur pass, then pass 1 reads the blurred picture
swap("      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;\n      if (vhOn) vhsLow(tex, accW, accH);\n",
     """      // depth of field: start the model the first time; live, work out the depth of this frame in the background
      // (the latest result is used); exports have worked it out for this frame already
      let srcNow = tex;
      const dofOn = !showOrig && (P.tdof || 0) > 0 && !!DA;
      if (dofOn && !DA.loading) daLoad();
      if (dofOn && DA.sess && !vf && up && !DA.busy) daRun(up);
      if (dofOn && DA.have) {
        if (!DA.fb || DA.fbW !== accW || DA.fbH !== accH) { DA.fb = mkFB(accW, accH); DA.fbW = accW; DA.fbH = accH; }
        gl.useProgram(progDof); gl.bindFramebuffer(gl.FRAMEBUFFER, DA.fb.f); gl.viewport(0, 0, accW, accH);
        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, DA.tex);
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex);
        gl.uniform1i(UDf.src, 0); gl.uniform1i(UDf.dep, 2);
        gl.uniform1f(UDf.amt, 0.012 * P.tdof / 0.7); gl.uniform1f(UDf.foc, DA.focus); gl.uniform1f(UDf.asp, accW / Math.max(1, accH)); gl.uniform2f(UDf.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH));
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        srcNow = DA.fb.t;
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);
      }
      const vhOn = !showOrig && (P.vres || 0) + (P.vdep || 0) > 0;
      if (vhOn) vhsLow(srcNow, accW, accH);
""")
# a new depth for a paused clip or a photo shows straight away
swap("    if (passKey !== lastChroma) { lastChroma = passKey; changed = true; accFresh = true; }\n",
     "    if (passKey !== lastChroma) { lastChroma = passKey; changed = true; accFresh = true; }\n"
     "    if (DA && DA.dirty) { DA.dirty = false; if ((P.tdof || 0) > 0 && (!hasVideo || video.paused) && !vf) changed = true; }\n")
swap("'|' + (P.vres || 0) + '|' + (P.vbrt || 0) + '|' + (P.vwht || 0) + '|' + (P.vdep || 0);",
     "'|' + (P.vres || 0) + '|' + (P.vbrt || 0) + '|' + (P.vwht || 0) + '|' + (P.vdep || 0) + '|' + (P.tdof || 0);")

# export: work out the depth of each frame before it is drawn
swap("""      const process = sample => {
        if (firstTs === null) firstTs = sample.timestamp;
        const t = trimA + (sample.timestamp - firstTs);
        const frame = sample.toVideoFrame();
        try { vf = {src: frame, t, now: base + (t - trimA) * 1000}; draw(); }""",
     """      const process = async sample => {
        if (firstTs === null) firstTs = sample.timestamp;
        const t = trimA + (sample.timestamp - firstTs);
        const frame = sample.toVideoFrame();
        try {
          if ((P.tdof || 0) > 0) { await daLoad(); while (DA.busy) await new Promise(r => setTimeout(r, 5)); await daRun(frame); DA.dirty = false; }
          vf = {src: frame, t, now: base + (t - trimA) * 1000}; draw();
        }""")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
