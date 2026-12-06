"""035 · Phone mic (Sound tab), in the 3G preset at 70.

A sample-for-sample port of the approved mock-up, the clean version (version 2 of the second mock-up), so it
sounds the same. It runs as one audio processor in the sound chain, live and in exports:
1. mono, at the clip's own rate: input level x0.555; 2nd-order high-pass at 60 Hz; the lows under 250 Hz
   (2nd-order low-pass) added back at 0.8; wind on the mic (noise low-passed at 180 Hz, in gusts from a 0.4 Hz
   swell, x40 then x0.04); the odd handling bump (about 0.4 a second, 80 ms each);
2. down to 8,000 samples a second (windowed-sinc), the phone's own rate;
3. at 8 kHz: the 6th-order elliptic low-pass at 3.4 kHz (0.5 dB ripple, 50 dB stop) with the mock-up's exact
   coefficients; level x0.25; the codec noise (band-passed 400-3300 Hz) riding on the sound's 30 Hz envelope at
   0.35; the phone's automatic gain (envelope decay 0.9993 a sample, target 0.12, up to x4, ducking at 0.02 and
   rising at 0.00025 a sample); soft clip tanh(1.5y)/1.5; level x2.30 (the mock-up's final level);
4. back up to the clip's rate (windowed-sinc).
- Wind and handling bumps sound only while the clip plays; the wind is added after the automatic gain, at the level
  it has under speech, so pauses and silence don't pump it up into loud low gusts (the user's "sticky static").
- Any setting above 0 is all phone (never mixed with the original): the phone band is always there.
- 70 (3G preset): exactly the approved sound. Lower settings ease off the low lift, wind, bumps, codec noise and
  pumping; 100 pushes them 30% further.

usage: python3 035-phone-mic.py in.html out.html
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit(f'expected {count} of {old[:70]!r}, found {n}')
    s = s.replace(old, new)


# ---------- control, help, preset ----------
swap("      ['sTube',    'Tube whine and hum', 0, 1,   0.01],\n",
     "      ['sTube',    'Tube whine and hum', 0, 1,   0.01],\n"
     "      ['pmic',     'Phone mic',          0, 1,   0.01],\n")
swap("phone:0,pdrop:0,pblur:0,pbrk:0,pexp:0,pcut:0}", "phone:0,pdrop:0,pblur:0,pbrk:0,pexp:0,pcut:0,pmic:0}")
swap('const HELP = {"pcut"',
     'const HELP = {'
     '"pmic": "The sound of an early camera phone: the narrow phone band, its codec, wind and handling on the tiny mic, '
     'and its automatic gain pumping the level. In mono. 70 is the designed sound; 100 is rougher.", '
     '"pcut"')
swap("    '3G':          {phone:.7,pdrop:.7,pblur:.7,pbrk:.7,pexp:.7,pcut:.7,soft:.15},\n",
     "    '3G':          {phone:.7,pdrop:.7,pblur:.7,pbrk:.7,pexp:.7,pcut:.7,pmic:.7,soft:.15},\n")

# ---------- the processor ----------
swap("  function noiseBuf(sec, fill){",
     """  // Phone mic: a sample-for-sample port of the approved mock-up (see the changelog entry for the steps)
  function phoneMicNode(ctx){
    const R = ctx.sampleRate, node = ctx.createScriptProcessor(512, 1, 1);
    // noise from a ready-made table (much lighter than working out each value)
    const GN = new Float32Array(65536); for (let i = 0; i < GN.length; i++) { let u = 0; while (!u) u = Math.random(); GN[i] = Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * Math.random()); }
    let gx = (Math.random() * 4294967295) >>> 0 || 1; const gauss = () => { gx ^= gx << 13; gx >>>= 0; gx ^= gx >>> 17; gx ^= gx << 5; gx >>>= 0; return GN[gx >>> 16]; };
    const bw2 = (type, f) => { const k = Math.tan(Math.PI * f / R), q = Math.SQRT2, n = 1 / (1 + q * k + k * k);
      const c = type === 'lp' ? [k * k * n, 2 * k * k * n, k * k * n] : [n, -2 * n, n];
      return {b: c, a: [2 * (k * k - 1) * n, (1 - q * k + k * k) * n], z1: 0, z2: 0}; };
    const bw1 = f => { const k = Math.tan(Math.PI * f / R); return {b0: k / (1 + k), a1: (k - 1) / (k + 1), x1: 0, y1: 0}; };
    const run2 = (f, x) => { const y = f.b[0] * x + f.z1; f.z1 = f.b[1] * x - f.a[0] * y + f.z2; f.z2 = f.b[2] * x - f.a[1] * y; return y; };
    const run1 = (f, x) => { const y = f.b0 * x + f.b0 * f.x1 - f.a1 * f.y1; f.x1 = x; f.y1 = y; return y; };
    const sosRun = (S, x) => { for (const f of S) { const y = f[0] * x + f[6]; f[6] = f[1] * x - f[4] * y + f[7]; f[7] = f[2] * x - f[5] * y; x = y; } return x; };
    // at the clip's rate
    const hp = bw2('hp', 60), lo = bw2('lp', 250), wnd = bw2('lp', 180), gst = bw1(0.4);
    let bumpLeft = 0, bumpN = 0;
    // at 8 kHz (the mock-up's exact filters)
    const ELL = [[0.41482512585733594, 0.8231359086676749, 0.4148251258579235, 1, 0.8223514160481683, 0.29723282287588526, 0, 0],
                 [1, 1.9081389230785502, 0.9999999999963591, 1, 1.5471509712422191, 0.8099498939096128, 0, 0],
                 [1, 1.8612240237998368, 1.0000000000022238, 1, 1.7511637599939476, 0.9615937826834589, 0, 0]];
    const BAND = {b: [0.5363402127066719, 0, -1.0726804254133437, 0, 0.5363402127066719], a: [-0.3243448386983234, -0.8087698959659999, 0.06833363695204236, 0.3006537871856835], x: [0, 0, 0, 0], y: [0, 0, 0, 0]};
    const band = x => { const B = BAND, y = B.b[0] * x + B.b[1] * B.x[0] + B.b[2] * B.x[1] + B.b[3] * B.x[2] + B.b[4] * B.x[3] - B.a[0] * B.y[0] - B.a[1] * B.y[1] - B.a[2] * B.y[2] - B.a[3] * B.y[3];
      B.x.unshift(x); B.x.pop(); B.y.unshift(y); B.y.pop(); return y; };
    let envF = 0, envF1 = 0, agcEnv = 0, g = 1;
    // windowed-sinc resampling between the clip's rate and 8 kHz
    const step = R / 8000, HW = 16, fc = 3900;
    const sinc = x => x === 0 ? 1 : Math.sin(Math.PI * x) / (Math.PI * x);
    const win = (x, w) => Math.abs(x) >= w ? 0 : 0.5 + 0.5 * Math.cos(Math.PI * x / w);
    // the resampling kernels, worked out once in advance at 256 steps between samples
    const PH = 256;
    const mkK = (half, scale) => { const n = 2 * Math.ceil(half) + 2, K = new Float32Array((PH + 1) * n);
      for (let p = 0; p <= PH; p++) for (let j = 0; j < n; j++) { const d = j - Math.ceil(half) - p / PH; K[p * n + j] = scale * sinc(d * scale) * win(d, half); } return {K, n, h: Math.ceil(half)}; };
    let inB = [], inBase = 0, t8 = 0, b8 = [], b8Base = 0, outIdx = 0, windB = [], windBase = 0;
    const KIN = Math.ceil(HW * step), LAT = KIN + Math.ceil(HW * step) + 4;
    const KD = mkK(HW * step, fc / (R / 2)), KU = mkK(HW, fc / 4000);
    node.amt = 1; node.play = 0; node.lat = 2 * 512 + LAT; // samples it runs behind (the processor's buffering plus the resampling)
    node.onaudioprocess = e => {
      const X = e.inputBuffer.getChannelData(0), Y = e.outputBuffer.getChannelData(0), amt = node.amt;
      for (let i = 0; i < X.length; i++) {
        // 1 at the clip's rate
        let x = run2(hp, X[i] * 0.5545626855479315);
        x += run2(lo, x) * 0.8 * amt;
        const wv = run2(wnd, gauss()) * Math.max(0, run1(gst, gauss()) * 40) * 0.04 * amt * node.play;
        windB.push(wv);
        if (node.play && bumpLeft <= 0 && Math.random() < 0.4 / R) { bumpN = Math.floor(0.08 * R); bumpLeft = bumpN; }
        if (bumpLeft > 0) { const u = (bumpN - bumpLeft) / (bumpN - 1); x += Math.sin(u * Math.PI * 3) * Math.exp(-u * 5) * 0.25 * amt; bumpLeft--; }
        inB.push(x);
      }
      // 2 down to 8 kHz, 3 the phone at 8 kHz
      while (t8 + KIN < inBase + inB.length - 1) {
        const c0 = Math.floor(t8), pf = (t8 - c0) * PH, ph = Math.floor(pf), fr = pf - ph, off = ph * KD.n, off2 = off + KD.n; let acc = 0;
        for (let j = 0; j < KD.n; j++) { const idx = c0 - KD.h + j - inBase; if (idx >= 0) acc += inB[idx] * (KD.K[off + j] + fr * (KD.K[off2 + j] - KD.K[off + j])); }
        let v = sosRun(ELL, acc);
        v *= 1 - 0.75 * Math.min(1, amt);                       // the mock-up's level step (x0.25)
        envF = 0.011644329639845014 * Math.abs(v) + 0.011644329639845014 * envF1 + 0.9767113407203099 * envF; envF1 = Math.abs(v);
        v += band(gauss()) * envF * 0.35 * amt;                  // codec noise riding on the sound
        agcEnv = Math.max(Math.abs(v), agcEnv * 0.9993);
        const tg = Math.min(4, 0.12 / Math.max(agcEnv, 0.001)); g += (tg - g) * (tg < g ? 0.02 : 0.00025);
        v *= 1 + (g - 1) * amt;
        b8.push(Math.tanh(v * 1.5) / 1.5 * 2.302780201458194);
        t8 += step;
      }
      // 4 back up to the clip's rate
      for (let i = 0; i < Y.length; i++, outIdx++) {
        const tt = (outIdx - LAT) / step; let acc = 0;
        if (tt >= 0) { const k0 = Math.floor(tt), pf = (tt - k0) * PH, ph = Math.floor(pf), fr = pf - ph, off = ph * KU.n, off2 = off + KU.n;
          for (let j = 0; j < KU.n; j++) { const idx = k0 - KU.h + j - b8Base; if (idx >= 0 && idx < b8.length) acc += b8[idx] * (KU.K[off + j] + fr * (KU.K[off2 + j] - KU.K[off + j])); } }
        // the wind, after the gain: about what it is under speech in the approved version (x0.555 in, x0.25, x4 pump, x2.30 out, band-limited by its own 180 Hz low-pass)
        const wi = outIdx - LAT; Y[i] = acc + (wi >= 0 && wi - windBase < windB.length ? windB[wi - windBase] * 0.555 * 0.25 * 2.3 : 0);
      }
      { const k = outIdx - LAT - windBase - 8; if (k > 4096) { windB = windB.slice(k); windBase += k; } }
      // drop what is no longer needed
      const keepIn = Math.floor(t8 - KIN) - 2 - inBase; if (keepIn > 4096) { inB = inB.slice(keepIn); inBase += keepIn; }
      const keep8 = Math.floor((outIdx - LAT) / step - HW) - 2 - b8Base; if (keep8 > 4096) { b8 = b8.slice(keep8); b8Base += keep8; }
    };
    return node;
  }
  function noiseBuf(sec, fill){""")

# ---------- in the chain: plain and phone, crossfaded, before the dry/room split ----------
swap("    A.lp.connect(A.dry); A.dry.connect(A.bus); A.lp.connect(A.verb); A.verb.connect(A.wet); A.wet.connect(A.bus);\n",
     "    // phone mic: the plain sound and the phone sound, crossfaded; the result goes on to the dry and room paths\n"
     "    A.pOut = actx.createGain(); A.pPlain = actx.createGain(); A.pWet = actx.createGain(); A.pWet.gain.value = 0;\n"
     "    A.pProc = phoneMicNode(actx);\n"
     "    A.lp.connect(A.pPlain); A.pPlain.connect(A.pOut); A.pWet.connect(A.pOut); A.pOn = false;\n"
     "    A.pOut.connect(A.dry); A.dry.connect(A.bus); A.pOut.connect(A.verb); A.verb.connect(A.wet); A.wet.connect(A.bus);\n")

# ---------- settings ----------
swap("    const key = [tp, rm, fm, tb, play, showOrig].join('|');\n",
     "    const pm = (P.pmic || 0) / 0.7; // 70 on the slider = the approved sound, 100 = 30% more\n"
     "    const key = [tp, rm, fm, tb, play, showOrig, pm].join('|');\n")
swap("    set(A.whineG.gain, 0.006 * tb); set(A.humG.gain, 0.012 * tb);\n",
     "    set(A.whineG.gain, 0.006 * tb); set(A.humG.gain, 0.012 * tb);\n"
     "    // phone mic: never a blend with the original; any setting is all phone, lower settings just ease off\n"
     "    // (rumble, wind, bumps, codec noise and pumping scale with the setting; the phone band is always there)\n"
     "    const pw = o && pm > 0 ? 1 : 0;\n"
     "    set(A.pWet.gain, pw); set(A.pPlain.gain, 1 - pw); A.pProc.amt = pm; A.pProc.play = play;\n"
     "    // the processor only runs while Phone mic is on (connected), so other sounds and exports cost nothing extra\n"
     "    if (pw && !A.pOn) { A.lp.connect(A.pProc); A.pProc.connect(A.pWet); A.pOn = true; }\n"
     "    else if (!pw && A.pOn) { try { A.lp.disconnect(A.pProc); A.pProc.disconnect(); } catch (e) {} A.pOn = false; }\n")

# ---------- export: use the sound path when Phone mic is on, and take out its delay so sound stays in sync ----------
swap("      const off = new OfflineAudioContext(2, Math.max(1, len), SR);\n",
     "      const pmLat = P.pmic > 0 ? 2 * 512 + Math.ceil(16 * SR / 8000) * 2 + 4 : 0; // Phone mic runs this many samples behind\n"
     "      const off = new OfflineAudioContext(2, Math.max(1, len + pmLat), SR);\n")
swap("      const res = await off.startRendering(), skip = Math.round((segS - from) * SR), main = Math.round((segE - segS) * SR);",
     "      const res = await off.startRendering(), skip = Math.round((segS - from) * SR) + pmLat, main = Math.round((segE - segS) * SR);")
swap("      const fxOn = (P.sTape || 0) + (P.sRoom || 0) + (P.sFilm || 0) + (P.sTube || 0) > 0;",
     "      const fxOn = (P.sTape || 0) + (P.sRoom || 0) + (P.sFilm || 0) + (P.sTube || 0) + (P.pmic || 0) > 0;")

swap("      <li><b>4 Dec 2026 · Cuts smear like movement</b>",
     "      <li><b>4 Dec 2026 · Phone mic</b> (Sound tab). The sound of an early camera phone, made to match the approved "
     "version exactly: the narrow phone band, the codec, wind and handling on the tiny mic, and the automatic gain pumping "
     "the level, in mono. 70 in the 3G preset; 100 is rougher.</li>\n"
     "      <li><b>4 Dec 2026 · Cuts smear like movement</b>")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
