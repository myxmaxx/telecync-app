"""075 · Memory (Film): Claude's own preset. The picture forgets a shot the longer it stays on screen.

- Three Film-tab controls: Memory (mem: how fast it forgets; 0 off), Voice holds (memv: speech keeps the picture),
  Deja vu (memdj: how often the picture slips back a few seconds).
- Forgetting: the age of the shot (time since the last cut, seek or load; time constant 20 s at 0 down to 6 s at 1)
  decides what is left. What goes first is decided by the picture itself: flat, light areas return to the paper first;
  outlines, contrast and the face (upper middle) are held longest; a slow drifting noise and a fine one fray the edges.
  The side of the print that faced the window (top right) fades more.
- Colour: a print fading in the light. The three dyes go at different speeds (cyan first, then yellow, magenta last),
  so the picture drifts to rose and coral, blacks to plum-brown, on warm cream paper.
- The gaps keep a faint stain of a moment 2-4 s earlier (two snapshots taken every 2 s, acc[4] and acc[5]; the older
  fades into the newer over the 2 s, so the stain never jumps when a snapshot is taken).
- Voice: the loudness of the sound (an analyser on the clip's audio; in a fast export, worked out from the audio
  track first) slows the forgetting, rising over 0.35 s and falling over 1.5 s, so it never pops.
- Deja vu: in each 7 s of clip, with a chance set by Deja vu, the picture slips back to the 2-4 s old moment for
  0.6 s, paler, while the sound carries on. Decided by clip time, so preview and export match.
- A cut brings everything back. Photos: a fixed amount of forgetting, no drift.
- Preset Memory in the Film group, after Bayard.

usage: python3 075-memory.py in.html out.html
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


# controls, defaults, preset, group, help
swap("      ['devf',     'Develop and fade',   0, 1,   0.01],\n",
     "      ['devf',     'Develop and fade',   0, 1,   0.01],\n"
     "      ['mem',      'Memory',             0, 1,   0.01],\n"
     "      ['memv',     'Voice holds',        0, 1,   0.01],\n"
     "      ['memdj',    'Déjà vu',            0, 1,   0.01],\n")
swap(",devf:0,", ",devf:0,mem:0,memv:0,memdj:0,")
swap("    'Telesync':    {haze:",
     "    // Memory (Claude's own): the picture forgets a long shot from the edges in, like a print fading in a window;\n"
     "    // the voice holds it, now and then it slips back a few seconds, and a cut brings it all back\n"
     "    'Memory':      {mem:.75,memv:.7,memdj:.5,grain:.06,gsize:.2},\n"
     "    'Telesync':    {haze:")
swap("    Film: ['Film', 'Art Film', 'Bourgeois', 'Tintype', 'Bayard'],", "    Film: ['Film', 'Art Film', 'Bourgeois', 'Tintype', 'Bayard', 'Memory'],")
swap('"devf": "On a clip: the picture develops out of the dark at the start and fades into bare paper at the end."',
     '"devf": "On a clip: the picture develops out of the dark at the start and fades into bare paper at the end.", '
     '"mem": "The picture forgets a shot the longer it stays on screen, like a colour print fading in a window: it drifts to rose and coral, and flat, light areas go back to bare paper first, while outlines and the face hold on longest. A cut brings it all back. Higher forgets faster.", '
     '"memv": "With Memory: while someone speaks, the picture holds on; in the silences it slips away faster.", '
     '"memdj": "With Memory: now and then the picture slips back a few seconds for a moment, paler, while the sound carries on. Higher happens more often."')

# shader uniforms and the effect, right after Rich print
swap("  uniform float grain, gsize, stock, rich, reds, rolloff, fcon, fhal, weave, dens, mono, rev, bwfilt;",
     "  uniform float grain, gsize, stock, rich, reds, rolloff, fcon, fhal, weave, dens, mono, rev, bwfilt;\n"
     "  uniform float memOn, memA, memE, memDJ, memT, memFlip, memMix; uniform sampler2D memTex, memTex2; // Memory: on, age of the shot, voice, deja vu, clip time; a moment 2-4 s back")
swap("""      col = mix(col, x, rich);
    }
""", """      col = mix(col, x, rich);
    }
    // Memory: the shot is forgotten as it goes on. The picture decides what goes first (flat, light areas back to
    // the paper; outlines and the face held longest), the colour fades like a print in a window (cyan dye first,
    // then yellow, magenta last), the gaps keep a stain of a moment a few seconds back; deja vu shows that moment
    if (memOn > 0.5) {
      vec3 Pp = vec3(0.93, 0.88, 0.80);
      float kp = exp(-(pow((t.x - 0.5) / 0.30, 2.0) + pow((t.y - 0.31) / 0.22, 2.0)));
      float sun = pow(clamp(t.x * 0.6 + (1.0 - t.y) * 0.7 - 0.3, 0.0, 1.0), 1.5);
      float a = clamp(memA * (1.0 - 0.55 * memE) + 0.25 * sun * memA, 0.0, 1.0);
      // the remembered moment: the older store fading into the newer over the 2 s between snapshots, so it never jumps
      vec2 mt = vec2(t.x, mix(t.y, 1.0 - t.y, memFlip));
      vec3 oldc = mix(texture2D(memTex, mt).rgb, texture2D(memTex2, mt).rgb, memMix);
      float ks = res.y / 640.0; // sizes were set on a 640-high picture
      vec3 mc = mix(col, oldc * 0.85 + Pp * 0.15, memDJ);
      float lm = dot(mix(blur(t, 2.0 * ks), oldc, memDJ), vec3(0.299, 0.587, 0.114));
      vec2 e3 = vec2(3.0 * ks) / res;
      float ed = abs(dot(blur(t + vec2(e3.x, 0.0), 2.0 * ks) - blur(t - vec2(e3.x, 0.0), 2.0 * ks), vec3(0.333)))
               + abs(dot(blur(t + vec2(0.0, e3.y), 2.0 * ks) - blur(t - vec2(0.0, e3.y), 2.0 * ks), vec3(0.333)));
      ed = clamp(ed * 1.33 / 0.25, 0.0, 1.0);
      vec2 nq = vec2(t.x * res.x / res.y, t.y) * 10.0 + vec2(sin(memT * 0.13) * 4.0, memT * 0.1);
      float big = vnoise(nq) + 0.55 * vnoise(nq * 2.0 + 7.1) + 0.3 * vnoise(nq * 4.0 + 3.3) + 0.17 * vnoise(nq * 8.0 + 1.9);
      big = (big - 1.01) / 0.24;
      float fine = (vnoise(vec2(t.x * res.x / res.y, t.y) * 640.0 / 6.0) - 0.5) / 0.2;
      float score = 0.9 * lm + 0.22 * big + 0.12 * fine - 1.1 * ed - 1.3 * kp;
      float m = clamp((score - (1.15 - 1.9 * a)) / 0.18 + 0.5, 0.0, 1.0);
      // softer away from the face as it ages
      float dsoft = clamp(a * (1.0 - kp) * 1.3, 0.0, 1.0);
      mc = mix(mc, mix(blur(t, (1.0 + 3.0 * memA) * ks), oldc, memDJ), dsoft * 0.7);
      // the print fading: dye density over the paper, each dye losing its own share
      vec3 D = max(-log(max(mc, vec3(0.001)) / Pp) / 2.302585, 0.0) * vec3(1.0 - 0.62 * a, 1.0 - 0.15 * a, 1.0 - 0.35 * a);
      mc = Pp * pow(vec3(10.0), -D);
      // the gap: bare paper with a faint stain where the earlier moment was dark
      float gl0 = dot(oldc, vec3(0.333));
      vec3 gap = Pp * (1.0 - 0.45 * clamp(1.0 - gl0 / 0.87, 0.0, 1.0));
      col = mix(mc, gap, m);
    }
""")
# JS: two more stores, snapshots, cut detection, voice, uniforms
swap("    acc = [0,1,2,3].map(() => ({t: mkTex(), f: gl.createFramebuffer()}));",
     "    acc = [0,1,2,3,4,5].map(() => ({t: mkTex(), f: gl.createFramebuffer()})); // acc[4], acc[5]: Memory's earlier moments")
swap("""    U = {}; ['tex','texPrev','res','time','orig','osdTex','avgTex','avgSTex','splitX','lite','vt','dlTex','dlOn','tdmg']""",
     """    U = {}; ['tex','texPrev','res','time','orig','osdTex','avgTex','avgSTex','splitX','lite','vt','dlTex','dlOn','tdmg','memOn','memA','memE','memDJ','memT','memTex','memFlip','memMix','memTex2']""")
swap("  let dblCur = 0, dblT = 0, dblReady = false;",
     "  let dblCur = 0, dblT = 0, dblReady = false;\n"
     "  // Memory: when the shot began (clip time), its two stored moments (taken every 2 s), the voice level\n"
     "  let memT0 = 0, memCur = 0, memSnapT = -99, memHave = false, memEnv = 0, memEnvT = 0, memAn = null, memBuf = null, memEnvArr = null;")
swap("      if (P.pcut > 0 && P.phone > 0 && up && hasVideo && !showOrig) {",
     "      if (((P.pcut > 0 && P.phone > 0) || P.mem > 0) && up && hasVideo && !showOrig) {")
swap("          if (cutThumb && !accFresh && diff / 192 > 0.15) cutAge = 0; else cutAge++;",
     "          if (cutThumb && !accFresh && diff / 192 > 0.15) cutAge = 0; else cutAge++;\n"
     "          if (cutAge === 0) { memT0 = vf ? vf.t : video.currentTime; memSnapT = -99; memHave = false; } // a cut: Memory starts again")
swap("""      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      accCur = 1 - accCur; accFresh = false;""",
"""      if (P.mem > 0 && hasVideo && !showOrig) {
        // Memory: a new shot on a fresh start or a jump back; every 2 s keep this moment in the older of the two stores
        if (accFresh || dct < memT0 - 0.05 || dct < memSnapT - 0.05) { memT0 = dct; memSnapT = -99; memHave = false; }
        if (dct - memSnapT >= 2) {
          gl.useProgram(progCopy); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, next.t); gl.uniform1i(UC.src, 0);
          const into = memHave ? [4 + memCur] : [4, 5];
          into.forEach(k => { gl.bindFramebuffer(gl.FRAMEBUFFER, acc[k].f); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); });
          if (memHave) memCur = 1 - memCur;
          memSnapT = dct; memHave = true;
        }
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      accCur = 1 - accCur; accFresh = false;""")
swap("""    gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, avgS[avgSCur].t); gl.uniform1i(U.avgSTex, 4);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    if (hasVideo) updateTime();""",
"""    gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, avgS[avgSCur].t); gl.uniform1i(U.avgSTex, 4);
    memUniforms(now);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    if (hasVideo) updateTime();""")
swap("""  requestAnimationFrame(frame);

  // ---------- Loading ----------""",
"""  // Memory's uniforms: the age of the shot, the voice level (analyser while playing, the worked-out level in a fast
  // export), deja vu decided by clip time (so preview and export match), and the older stored moment
  function memUniforms(now){
    const on = (P.mem || 0) > 0 && !showOrig;
    gl.uniform1f(U.memOn, on ? 1 : 0);
    if (!on) { gl.uniform1i(U.memTex, 6); gl.uniform1i(U.memTex2, 7); gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, acc[accCur].t); gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, acc[accCur].t); return; }
    const tc = hasVideo ? (vf ? vf.t : video.currentTime) : 0, tau = 20 - 14 * P.mem;
    const age = hasVideo ? 1 - Math.exp(-Math.max(0, tc - memT0) / tau) : 0.55 * P.mem;
    // the voice: loudness in dB mapped to 0..1, rising over 0.35 s and falling over 1.5 s
    let lv = 0;
    if (vf && memEnvArr) lv = memEnvArr[Math.max(0, Math.min(memEnvArr.length - 1, Math.round((vf.t - memEnvArr.t0) * 30)))] || 0;
    else if (memAn && hasVideo && !video.paused) {
      if (!memBuf) memBuf = new Float32Array(memAn.fftSize);
      memAn.getFloatTimeDomainData(memBuf); let q = 0; for (let i = 0; i < memBuf.length; i++) q += memBuf[i] * memBuf[i];
      lv = Math.min(1, Math.max(0, (20 * Math.log10(Math.sqrt(q / memBuf.length) + 1e-9) + 42) / 22));
    }
    if (vf && memEnvArr) memEnv = lv;
    else {
      const dt = Math.min(0.2, Math.max(0, (now - memEnvT) / 1000)); memEnvT = now;
      memEnv = lv > memEnv ? memEnv + (lv - memEnv) * (1 - Math.exp(-dt / 0.35)) : memEnv * Math.exp(-dt / 1.5);
    }
    // deja vu: in each 7 s of clip, with a chance set by the control, a 0.6 s slip back to the stored moment
    let dj = 0;
    if (hasVideo && memHave && (P.memdj || 0) > 0) {
      const sl = Math.floor(tc / 7), r1 = (Math.sin(sl * 12.9898 + 1.7) * 43758.5453) % 1, r2 = (Math.sin(sl * 78.233 + 4.1) * 12345.678) % 1;
      const st = sl * 7 + 1 + Math.abs(r1) * 5, u = tc - st;
      if (Math.abs(r2) < P.memdj && u >= 0 && u < 0.6 && st - memT0 > 2.5) dj = Math.min(1, u / 0.08, (0.6 - u) / 0.08);
    }
    gl.uniform1f(U.memA, age); gl.uniform1f(U.memE, memEnv * (P.memv || 0)); gl.uniform1f(U.memDJ, dj); gl.uniform1f(U.memT, hasVideo ? tc : 0);
    // the stored moments are copies (the right way up); with none yet, the current picture (stored flipped) stands in
    const useStore = memHave && hasVideo;
    gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, useStore ? acc[4 + memCur].t : acc[accCur].t); gl.uniform1i(U.memTex, 6);
    gl.activeTexture(gl.TEXTURE7); gl.bindTexture(gl.TEXTURE_2D, useStore ? acc[4 + (1 - memCur)].t : acc[accCur].t); gl.uniform1i(U.memTex2, 7);
    gl.uniform1f(U.memFlip, useStore ? 0 : 1); gl.uniform1f(U.memMix, useStore ? Math.min(1, Math.max(0, (tc - memSnapT) / 2)) : 0);
  }
  requestAnimationFrame(frame);

  // ---------- Loading ----------""")
# the analyser on the clip's sound
swap("      const A = AU = buildChain(srcNode);",
     "      const A = AU = buildChain(srcNode);\n"
     "      try { memAn = actx.createAnalyser(); memAn.fftSize = 1024; srcNode.connect(memAn); } catch (e) { memAn = null; } // Memory's voice level")
# fast export: work out the voice level from the audio track first
swap("""      const cr = cropRect();
      const target = new MB.BufferTarget();""",
"""      memEnvArr = null;
      if ((P.mem || 0) > 0 && (P.memv || 0) > 0 && at && await at.canDecode()) {
        // Memory: the voice level at 30 per second, rising over 0.35 s and falling over 1.5 s, as in the preview
        try {
          const lv = [], dur = Math.max(0, end - trimA); let bins = new Float64Array(Math.ceil(dur * 30) + 2), cnt = new Float64Array(bins.length);
          for await (const smp of new MB.AudioSampleSink(at).samples(trimA, end)) {
            const n = smp.numberOfFrames, L = new Float32Array(n); smp.copyTo(L, {planeIndex: 0, format: 'f32-planar'});
            const r = smp.sampleRate, t0 = smp.timestamp; smp.close();
            for (let i = 0; i < n; i++) { const b = Math.floor((t0 + i / r - trimA) * 30); if (b >= 0 && b < bins.length) { bins[b] += L[i] * L[i]; cnt[b]++; } }
          }
          let e = 0; const k1 = 1 - Math.exp(-1 / (0.35 * 30)), k2 = Math.exp(-1 / (1.5 * 30));
          for (let b = 0; b < bins.length; b++) {
            const v = Math.min(1, Math.max(0, (20 * Math.log10(Math.sqrt(cnt[b] ? bins[b] / cnt[b] : 0) + 1e-9) + 42) / 22));
            e = v > e ? e + (v - e) * k1 : e * k2; lv.push(e);
          }
          memEnvArr = Float32Array.from(lv); memEnvArr.t0 = trimA;
        } catch (e) { memEnvArr = null; }
      }
      const cr = cropRect();
      const target = new MB.BufferTarget();""")
swap("      wcBusy = false; vf = null; recording = false; exporting = false; fullRes = false; wcConv = null;",
     "      wcBusy = false; vf = null; recording = false; exporting = false; fullRes = false; wcConv = null; memEnvArr = null;")
# changelog
swap('      <li><b>15 Dec 2026 · Stronger film halation</b>.',
     '      <li><b>15 Dec 2026 · Memory</b> (Film). A new kind of preset: the picture forgets a shot the longer it stays on screen. Flat, light areas go back to bare paper first while outlines and the face hold on longest, and the colour fades like a print left in a window, drifting to rose and coral. While someone speaks the picture holds on; now and then it slips back a few seconds for a moment (Déjà vu); a cut brings everything back. Three new Film controls: Memory, Voice holds and Déjà vu.</li>\n      <li><b>15 Dec 2026 · Stronger film halation</b>.')
open(dst, 'w', encoding='utf-8').write(s)
