"""036 · Datamosh: Bloom and Mosh trail (Lossy tab), and the Datamosh preset (Lossy group: Dropped frames 10, Bloom 10, Mosh trail 40, from the user's Mosh1).

Matched to real datamoshes made with an actual MPEG-4 codec, where a P-frame was repeated and the clip then played
on with no fresh keyframe. A real decoder builds each frame as: the last picture, moved block by block by the frame's
movement, plus the frame's own corrections. Here the same is done on the GPU:
- 480-wide copies of recent frames are kept, for working out movement and corrections (soft, as a codec drops fine
  detail). Movement is found block by block (30 blocks across, 16 pixels of the 480-wide copy, as a codec's macroblocks; search +/-10 steps, matched on
  brightness at 4x4 points, a small bias towards no movement so flat areas hold still), then refined to a fraction of
  a step as a codec's half-pel search does, and applied with smooth resampling, so repeated moves streak softly.
- Bloom (the repeated P-frame): at random moments while something moves, that moment's movement and corrections are
  applied again and again to the last picture, so moving parts drag on in the same direction, stretch, and pieces
  catch and hang where the movement stops. The clip's new frames are not used.
- Mosh trail (the clip playing on with no keyframe): after the bloom, each new frame's own movement and corrections
  are applied to the damaged picture instead of the clean one. New movement drags the damage further and new
  changes paint themselves onto it, so eyes opening or a mouth moving appear on the smeared face, and colours run
  further as corrections pile up on the wrong base. Then it snaps clean.
- Corrections smaller than 0.012 are dropped, as a codec's quantiser drops them (no grain building up).
- When: whole-picture change on a 16x12 copy builds up a charge; a bloom goes off when it passes a threshold picked
  afresh each time, so clear movement nearly always blooms; never in the half second after a cut. A cut (whole-picture
  change over 15%) ends a mosh. Decided from the clip's time, so playback and export match.
- Bloom at 70: about 1 s of bloom, at least 1.5 s after a mosh ends before the next. 100: longer, more often.
- Mosh trail at 70: about 3 s after the bloom; 0 snaps clean straight after the bloom. Above 70 it is pushed: longer
  (about 4.5 s at 100), and corrections overshoot (brightness x1.15, colour x1.9 at 100; only the clearer ones,
  over 0.018, so noise doesn't sparkle), so the colour runs away towards neon frame after frame, as in the real file.
- Clips only. Works on its own, with or without Phone sensor.

usage: python3 036-datamosh.py in.html out.html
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
swap("      ['pcut',     'Cut residue',        0, 1,   0.01],\n",
     "      ['pcut',     'Cut residue',        0, 1,   0.01],\n      ['pbloom',   'Bloom',              0, 1,   0.01],\n      ['pmosh',    'Mosh trail',         0, 1,   0.01],\n")
swap("pcut:0,pmic:0};", "pcut:0,pmic:0,pbloom:0,pmosh:0};")
swap('const HELP = {"pmic":',
     'const HELP = {"pbloom": "Datamosh bloom: now and then, while something moves, that one moment\'s movement repeats over and over, so moving parts drag on, stretch and catch in pieces. <b>Matched to real datamoshed video.</b> Clips only.", '
     '"pmosh": "With Bloom: after a bloom the clip plays on over the damaged picture instead of the clean one, as when a video has no fresh keyframe. New movement drags the damage further, and new changes, such as eyes opening, paint themselves onto it while the colours run. Then it snaps clean. <b>Above 70 the colours run wild. Turn it down for a shorter, tamer mosh; 0 snaps clean straight after the bloom.</b>", "pmic":')

# changelog
swap("      <li><b>4 Dec 2026 · Phone mic</b>",
     "      <li><b>5 Dec 2026 · Datamosh</b> (Lossy tab), matched to real datamoshes made with an MPEG-4 codec. <b>Bloom</b>: now and then, while something moves, the movement of that moment is applied again and again to the last picture, so faces and moving parts drag on and stretch, pieces catch and hang, and still parts stay sharp. <b>Mosh trail</b>: after the bloom the clip plays on over the damaged picture, as when a video has no fresh keyframe, so new movement drags the damage further and new changes, like eyes opening, paint themselves onto it while the colours run; then it snaps clean. Above 70 the colours run away towards neon. New <b>Datamosh</b> preset in the Lossy group: Dropped frames 10, Bloom 10 and Mosh trail 40, so moshes are rarer and ripple through the dropped frames. Clips only.</li>\n      <li><b>4 Dec 2026 · Phone mic</b>")

# shaders: plain copy, and block motion
swap("  const fsAcc = `",
     """  // Datamosh: a plain copy of the new frame, kept for working out movement and corrections
  const fsCopy = `
  precision mediump float;
  varying vec2 uv;
  uniform sampler2D src;
  void main(){ gl_FragColor = texture2D(src, uv); }`;
  // Datamosh: block motion between two small copies (both stored flipped, as everything drawn here is). Each block finds
  // where it came from in the earlier copy, within +/-10 steps, matched on brightness at 4x4 points; a small bias
  // towards no movement keeps flat areas still. Stored as (step / 24 + 0.5)
  const fsMv = `
  precision highp float;
  varying vec2 uv;
  uniform sampler2D cur, prv;
  uniform vec2 sres, grid;
  float L(sampler2D t, vec2 p){ return dot(texture2D(t, vec2(p.x, 1.0 - p.y)).rgb, vec3(0.299, 0.587, 0.114)); }
  void main(){
    vec2 bs = 1.0 / grid, b0 = floor(uv * grid) * bs;
    float c[16];
    for (int k = 0; k < 16; k++) c[k] = L(cur, b0 + (vec2(mod(float(k), 4.0), floor(float(k) / 4.0)) + 0.5) * bs * 0.25);
    float best = 1e9; vec2 bm = vec2(0.0);
    for (int j = -10; j <= 10; j++) for (int i = -10; i <= 10; i++) {
      vec2 o = vec2(float(i), float(j)) / sres; float e = 0.0;
      for (int k = 0; k < 16; k++) e += abs(c[k] - L(prv, b0 + (vec2(mod(float(k), 4.0), floor(float(k) / 4.0)) + 0.5) * bs * 0.25 + o));
      e += 0.03 * length(vec2(float(i), float(j)));
      if (e < best) { best = e; bm = vec2(float(i), float(j)); }
    }
    // refine to a fraction of a step, as a codec's half-pel search does: fit a curve through the errors either side
    float eL = 0.0, eR = 0.0, eU = 0.0, eD = 0.0;
    for (int k = 0; k < 16; k++) {
      vec2 pk = b0 + (vec2(mod(float(k), 4.0), floor(float(k) / 4.0)) + 0.5) * bs * 0.25 + bm / sres;
      eL += abs(c[k] - L(prv, pk - vec2(1.0, 0.0) / sres)); eR += abs(c[k] - L(prv, pk + vec2(1.0, 0.0) / sres));
      eU += abs(c[k] - L(prv, pk - vec2(0.0, 1.0) / sres)); eD += abs(c[k] - L(prv, pk + vec2(0.0, 1.0) / sres));
    }
    float b = best - 0.03 * length(bm);
    vec2 fr = vec2((eL - eR) / max(1e-4, 2.0 * (eL - 2.0 * b + eR)), (eU - eD) / max(1e-4, 2.0 * (eU - 2.0 * b + eD)));
    gl_FragColor = vec4(clamp(bm + clamp(fr, -0.5, 0.5), -10.0, 10.0) / 24.0 + 0.5, 0.0, 1.0);
  }`;
  const fsAcc = `""")

# accumulation pass: last picture moved by the blocks, plus the corrections
swap("  uniform float phK; // Phone exposure: the metered exposure for this scene (1 = fixed)\n",
     "  uniform float phK; // Phone exposure: the metered exposure for this scene (1 = fixed)\n"
     "  uniform sampler2D mvTex, rawA, rawB; uniform float bloomOn, moshX; uniform vec2 mvScale, mvGrid; // Datamosh: block movement, the frame and the one before, on/off, push above 70 (0..1), uv per step\n")
swap("    gl_FragColor = vec4(o, 1.0);\n  }`;\n",
     """    if (first < 0.5 && bloomOn > 0.5) {
      // datamosh, as a decoder builds a frame: the last picture moved block by block, plus the frame's corrections
      // (the frame minus the earlier frame moved the same way). In a bloom the same movement and corrections are
      // used again and again; in the trail each new frame brings its own. Small corrections are dropped
      // each block keeps its own movement in the middle and blends with its neighbours only near its edges, so
      // block edges show but streaks still flow
      vec2 g = uv * mvGrid, gq = (floor(g) + 0.5 + clamp((fract(g) - 0.5) * 2.5, -0.5, 0.5)) / mvGrid;
      vec2 m = (texture2D(mvTex, vec2(gq.x, 1.0 - gq.y)).xy - 0.5) * 24.0;
      vec2 q = uv + m * mvScale;
      vec3 r = texture2D(rawA, vec2(uv.x, 1.0 - uv.y)).rgb - texture2D(rawB, vec2(q.x, 1.0 - q.y)).rgb;
      r = sign(r) * max(abs(r) - 0.012 - 0.006 * moshX, 0.0);
      // above 70 the corrections overshoot, colour most: piled on the wrong base frame after frame, the colour runs
      // away towards neon, as in the real file
      float ry = dot(r, vec3(0.299, 0.587, 0.114));
      r = ry * (1.0 + 0.15 * moshX) + (r - ry) * (1.0 + 0.9 * moshX);
      o = clamp(texture2D(prev, vec2(q.x, 1.0 - q.y)).rgb + r, 0.0, 1.0);
    }
    gl_FragColor = vec4(o, 1.0);
  }`;
""")

# GL objects
swap("cutAge = 99, cutThumb = null;\n",
     "cutAge = 99, cutThumb = null;\n"
     "  // Datamosh: programs, copies of recent frames (small for movement, full size for corrections), the block\n"
     "  // movement, and the state of the current mosh (bloom frames left, trail frames left)\n"
     "  let progCopy, progMv, UC, UM, blSm = null, blRaw = null, blMv = null, blSW = 0, blSH = 0, blGW = 0, blGH = 0, blRW = 0, blRH = 0, blCur = 0, blRA = 0, blRB = 1, blHave = false, blLeft = 0, blTrail = 0, blSnap = false, blNext = -1, blThumb = null, blCharge = 0;\n")
swap("    prog = mkProg(fs); progAcc = mkProg(fsAcc); progAvg = mkProg(fsAvg);\n",
     "    prog = mkProg(fs); progAcc = mkProg(fsAcc); progAvg = mkProg(fsAvg); progCopy = mkProg(fsCopy); progMv = mkProg(fsMv);\n"
     "    blSm = null; blRaw = null; blMv = null; blHave = false; blLeft = 0; blTrail = 0;\n")
swap("    [prog, progAcc, progAvg].forEach(pr =>", "    [prog, progAcc, progAvg, progCopy, progMv].forEach(pr =>")
swap("'phone','pblur','pbrk','phK','pcut','cutB'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));\n",
     "'phone','pblur','pbrk','phK','pcut','cutB','mvTex','rawA','rawB','bloomOn','moshX','mvScale','mvGrid'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));\n"
     "    UC = {src: gl.getUniformLocation(progCopy, 'src')};\n"
     "    UM = {}; ['cur','prv','sres','grid'].forEach(n => UM[n] = gl.getUniformLocation(progMv, n));\n")
# other draws with the accumulation program never mosh
swap("gl.uniform1f(UA.cutB, 0);", "gl.uniform1f(UA.cutB, 0); gl.uniform1f(UA.bloomOn, 0);", count=2)

# per new frame
swap("      } else { cutAge = 99; cutThumb = null; }\n      const prev = acc[accCur], next = acc[1 - accCur];\n",
     """      } else { cutAge = 99; cutThumb = null; }
      // Datamosh: a bloom holds one moment's movement and corrections and keeps applying them (the copies are frozen);
      // the trail then applies each new frame's own to the damaged picture; then it snaps clean.
      // Decided on new frames from the clip's time, so playback and export match
      let blOn = 0;
      if (P.pbloom > 0 && up && hasVideo && !showOrig && accW > 0) {
        const bv = P.pbloom / 0.7, tv = (P.pmosh || 0) / 0.7, ctb = vf ? vf.t : video.currentTime;
        const sw = 480, sh = Math.max(16, Math.round(480 * accH / accW)), gw = 30, gh = Math.max(4, Math.round(30 * accH / accW));
        if (!blSm || sw !== blSW || sh !== blSH || gw !== blGW || gh !== blGH || accW !== blRW || accH !== blRH) {
          blSm = [mkFB(sw, sh), mkFB(sw, sh), mkFB(sw, sh)]; blMv = mkFB(gw, gh);
          gl.bindTexture(gl.TEXTURE_2D, blMv.t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
          blSW = sw; blSH = sh; blGW = gw; blGH = gh; blRW = accW; blRH = accH; blHave = false; blLeft = 0; blTrail = 0;
        }
        // movement over the whole picture, on a 16x12 copy
        let diff = -1;
        try {
          phMx.drawImage(up, 0, 0, 16, 12);
          const d = phMx.getImageData(0, 0, 16, 12).data, th = new Float32Array(192); let df = 0;
          for (let i = 0; i < 192; i++) { th[i] = (0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2]) / 255; if (blThumb) df += Math.abs(th[i] - blThumb[i]); }
          if (blThumb) diff = df / 192;
          blThumb = th;
        } catch (e) {}
        const cut = diff > 0.15;
        if (accFresh || ctb < blNext - 3) { blLeft = 0; blTrail = 0; blNext = ctb + 0.5; blCharge = 0; }
        // keep copies of this frame (the source is on unit 0), and work out the block movement since the last one
        // three copies: during a bloom two stay frozen on the moment it started (blRA, blRB) and the third keeps
        // following the clip, so the trail carries on from the frame just before it, not from the bloom's start
        const bNew = blLeft > 0 ? 3 - blRA - blRB : (blCur + 1) % 3;
        const keep = () => {
          gl.useProgram(progCopy); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform1i(UC.src, 0);
          gl.bindFramebuffer(gl.FRAMEBUFFER, blSm[bNew].f); gl.viewport(0, 0, sw, sh); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        };
        const motion = () => {
          gl.useProgram(progMv); gl.bindFramebuffer(gl.FRAMEBUFFER, blMv.f); gl.viewport(0, 0, gw, gh);
          gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, blSm[bNew].t);
          gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, blSm[blCur].t);
          gl.uniform1i(UM.cur, 2); gl.uniform1i(UM.prv, 3); gl.uniform2f(UM.sres, sw, sh); gl.uniform2f(UM.grid, gw, gh);
          gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        };
        if (blLeft > 0) {
          // bloom: copies stay frozen on the moment it started, so the same movement and corrections repeat
          blLeft--; blOn = 1; keep(); blCur = bNew;
          if (cut) { blLeft = 0; blTrail = 0; blSnap = true; blOn = 0; }
          else if (blLeft === 0) {
            blTrail = Math.round(30 * 3 * Math.pow(tv, 1.15));
            if (blTrail === 0) { blSnap = true; blNext = ctb + 1.5 / bv; }
          }
        } else if (blTrail > 0) {
          // trail: each new frame's own movement and corrections, applied to the damaged picture
          keep(); motion(); blRA = bNew; blRB = blCur; blCur = bNew; blOn = 1; blTrail--;
          if (cut || blTrail === 0) { blTrail = 0; blSnap = true; blOn = 0; blNext = ctb + 1.5 / bv; }
        } else {
          keep();
          if (cut) blNext = Math.max(blNext, ctb + 0.5);   // not straight after a cut
          if (blHave && !accFresh && !cut && ctb >= blNext) {
            // movement builds up a charge; a bloom goes off when it passes a threshold that is picked afresh each
            // time, so a clear movement nearly always blooms and small fidgets only sometimes
            const hb = x => { x = Math.sin(x * 78.233 + 1.7) * 43758.5453; return x - Math.floor(x); };
            blCharge = blCharge * 0.97 + Math.max(0, diff - 0.006) * bv;
            if (blCharge > 0.008 + 0.022 * hb(Math.floor(blNext * 30))) {
              blCharge = 0; motion(); blRA = bNew; blRB = blCur;
              blLeft = Math.round(18 + 12 * bv); blOn = 1;
            }
          }
          blCur = bNew; blHave = true;
        }
        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex);
      } else { blLeft = 0; blTrail = 0; blHave = false; blThumb = null; }
      const prev = acc[accCur], next = acc[1 - accCur];
""")
swap("gl.uniform1f(UA.first, accFresh ? 1 : 0); gl.uniform1f(UA.tvs, tvSigma(smear, canvas.width / canvas.height));",
     "gl.uniform1f(UA.first, accFresh || blSnap ? 1 : 0); blSnap = false; gl.uniform1f(UA.tvs, tvSigma(smear, canvas.width / canvas.height));")
swap("      gl.uniform1f(UA.vtime, hasVideo ? (vf ? vf.t : video.currentTime) : 0);\n",
     "      gl.uniform1f(UA.vtime, hasVideo ? (vf ? vf.t : video.currentTime) : 0);\n"
     "      gl.uniform1f(UA.bloomOn, blOn); gl.uniform1f(UA.moshX, Math.min(1, Math.max(0, ((P.pmosh || 0) - 0.7) / 0.3))); gl.uniform2f(UA.mvScale, 1 / Math.max(1, blSW), 1 / Math.max(1, blSH)); gl.uniform2f(UA.mvGrid, Math.max(1, blGW), Math.max(1, blGH));\n"
     "      if (blMv) {\n"
     "        gl.activeTexture(gl.TEXTURE2); gl.bindTexture(gl.TEXTURE_2D, blMv.t);\n"
     "        gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, blSm[blRA].t);\n"
     "        gl.activeTexture(gl.TEXTURE4); gl.bindTexture(gl.TEXTURE_2D, blSm[blRB].t);\n"
     "      }\n"
     "      gl.uniform1i(UA.mvTex, 2); gl.uniform1i(UA.rawA, 3); gl.uniform1i(UA.rawB, 4);\n")
# the Datamosh preset (Lossy group): the user's own Mosh1 settings (Dropped frames 10, Bloom 10, Mosh trail 40)
swap("    '3G':          {phone:.7,pdrop:.7,pblur:.7,pbrk:.7,pexp:.7,pcut:.7,pmic:.7,soft:.15},\n",
     "    '3G':          {phone:.7,pdrop:.7,pblur:.7,pbrk:.7,pexp:.7,pcut:.7,pmic:.7,soft:.15},\n    'Datamosh':    {pdrop:.1,pbloom:.1,pmosh:.4},\n")
swap("    Lossy: ['3G'],", "    Lossy: ['3G', 'Datamosh'],")

# changing a setting starts afresh
swap("'|' + (P.pexp || 0) + '|' + (P.pcut || 0);", "'|' + (P.pexp || 0) + '|' + (P.pcut || 0) + '|' + (P.pbloom || 0) + '|' + (P.pmosh || 0);")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
