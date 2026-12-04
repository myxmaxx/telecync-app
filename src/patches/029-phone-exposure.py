"""029 · Phone exposure: 3GP adjusts its exposure to the scene.

3GP always over-exposed by the same amount: right for the user's dusk clip, where the phone exposed for the dark
ground and burnt the sky, but a bright, evenly lit close-up burnt out almost completely. A real phone metered each
scene. New control (Lossy tab), Phone exposure:
- 0: fixed exposure, the burnt look as before.
- 70 (in the 3GP preset): the phone meters the picture, weighted to the middle, and turns the exposure down for
  bright scenes and up a little for dark ones (a bright face about a third down, a dusk scene almost unchanged),
  so faces get their tone back while skies and white things still burn.
- 100: adapts 30% more.
Like the phone's meter it lags: about a quarter of a second to settle, so a cut from dark to bright arrives burnt
and settles. The meter reads a 16x12 copy of each new frame, so it costs almost nothing; it follows the clip's
own time, so playback and export match.

usage: python3 029-phone-exposure.py in.html out.html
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
swap("      ['pbrk',     'Breakup',            0, 1,   0.01],\n",
     "      ['pbrk',     'Breakup',            0, 1,   0.01],\n"
     "      ['pexp',     'Phone exposure',     0, 1,   0.01],\n")
swap("phone:0,pdrop:0,pblur:0,pbrk:0}", "phone:0,pdrop:0,pblur:0,pbrk:0,pexp:0}")
swap('const HELP = {"pblur"',
     'const HELP = {'
     '"pexp": "With Phone sensor: the phone meters each scene, so bright scenes are turned down and faces keep their '
     'tone, while skies and white things still burn. At 0 the exposure is fixed and bright scenes burn out. It takes '
     'a moment to catch up after a cut.", '
     '"pblur"')
swap("    '3GP':         {phone:.7,pdrop:.7,pblur:.7,pbrk:.7,soft:.15},\n",
     "    '3GP':         {phone:.7,pdrop:.7,pblur:.7,pbrk:.7,pexp:.7,soft:.15},\n")

# ---------- pass 1: the exposure is applied before the phone's tone ----------
swap("  uniform float phone, pblur, pbrk; // Phone sensor (3GP), its motion blur and breakup\n",
     "  uniform float phone, pblur, pbrk; // Phone sensor (3GP), its motion blur and breakup\n"
     "  uniform float phK; // Phone exposure: the metered exposure for this scene (1 = fixed)\n")
swap("    vec3 a = pow(max((lo - 0.04) * 1.3, 0.0), vec3(1.25)) * 1.15;\n",
     "    vec3 a = pow(max((lo * phK - 0.04) * 1.3, 0.0), vec3(1.25)) * 1.15;\n")

# ---------- JS: the meter ----------
swap("avgCur = 0, avgSCur = 0, lastAvgT = 0, lastJud = -1, lastDrop = -9;",
     "avgCur = 0, avgSCur = 0, lastAvgT = 0, lastJud = -1, lastDrop = -9, phKv = 1, phKt = -1;\n"
     "  // phone exposure meter: a 16x12 copy of each new frame, its brightness weighted to the middle\n"
     "  const phM = document.createElement('canvas'); phM.width = 16; phM.height = 12;\n"
     "  const phMx = phM.getContext('2d', {willReadFrequently: true});\n"
     "  const phW = (() => { const w = []; for (let y = 0; y < 12; y++) for (let x = 0; x < 16; x++) w.push(Math.exp(-(((x - 7.5) / 6.5) ** 2 + ((y - 5.5) / 5) ** 2))); return w; })();\n"
     "  function phMeter(img){\n"
     "    try {\n"
     "      phMx.drawImage(img, 0, 0, 16, 12);\n"
     "      const d = phMx.getImageData(0, 0, 16, 12).data; let sL = 0, sW = 0;\n"
     "      for (let i = 0; i < 192; i++) { const L = (0.299 * d[i * 4] + 0.587 * d[i * 4 + 1] + 0.114 * d[i * 4 + 2]) / 255; sL += L * phW[i]; sW += phW[i]; }\n"
     "      return sL / sW;\n"
     "    } catch (e) { return -1; }\n"
     "  }")
swap("""        srcH = up.videoHeight || up.naturalHeight || up.displayHeight || up.height || canvas.height;
      }
      const prev = acc[accCur], next = acc[1 - accCur];""",
     """        srcH = up.videoHeight || up.naturalHeight || up.displayHeight || up.height || canvas.height;
      }
      // phone exposure: meter the new picture; the exposure eases towards it over about a quarter of a second
      // of the clip's own time (photos and fresh starts take it at once). 70 on the slider = (0.30 / brightness)^0.5
      if (P.pexp > 0 && P.phone > 0 && up && !showOrig) {
        const m = phMeter(up);
        if (m >= 0) {
          const target = Math.min(1.3, Math.max(0.6, Math.pow(0.30 / Math.max(m, 0.02), 0.5 * P.pexp / 0.7)));
          const tn = hasVideo ? (vf ? vf.t : video.currentTime) : -1;
          if (accFresh || !hasVideo || phKt < 0 || tn < phKt || tn - phKt > 1) phKv = target;
          else phKv += (target - phKv) * (1 - Math.exp(-(tn - phKt) / 0.25));
          phKt = tn;
        }
      } else { phKv = 1; phKt = -1; }
      const prev = acc[accCur], next = acc[1 - accCur];""")
swap("'vtime','vdur','phone','pblur','pbrk'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));",
     "'vtime','vdur','phone','pblur','pbrk','phK'].forEach(n => UA[n] = gl.getUniformLocation(progAcc, n));")
swap("      gl.uniform1f(UA.phone, phonev); gl.uniform1f(UA.pblur, pblurv); gl.uniform1f(UA.pbrk, pbrkv);\n",
     "      gl.uniform1f(UA.phone, phonev); gl.uniform1f(UA.pblur, pblurv); gl.uniform1f(UA.pbrk, pbrkv); gl.uniform1f(UA.phK, phKv);\n")
swap("'|' + phonev + '|' + pblurv + '|' + pbrkv;\n", "'|' + phonev + '|' + pblurv + '|' + pbrkv + '|' + (P.pexp || 0);\n")
# preset tiles: fixed exposure (no meter for the thumbnail)
swap("gl.uniform1f(UA.pblur, 0); gl.uniform1f(UA.pbrk, 0); gl.uniform1f(UA.tvs,",
     "gl.uniform1f(UA.pblur, 0); gl.uniform1f(UA.pbrk, 0); gl.uniform1f(UA.phK, 1); gl.uniform1f(UA.tvs,")

# ---------- changelog ----------
swap("      <li><b>4 Dec 2026 · Room to push the Lossy controls</b>.",
     "      <li><b>4 Dec 2026 · Phone exposure</b> (Lossy tab). 3GP now meters each scene the way the phone did: bright "
     "scenes are turned down so faces keep their tone, while skies and white things still burn; dark scenes barely "
     "change. It takes a moment to settle after a cut, so a bright shot arrives burnt and settles. At 0 the exposure is "
     "fixed, as before. 70 in the 3GP preset.</li>\n"
     "      <li><b>4 Dec 2026 · Room to push the Lossy controls</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
