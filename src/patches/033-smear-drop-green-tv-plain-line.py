"""033 · Smeared cut residue, Green TV dropped, and no lit section on the photo line.

- Cut residue smears: at a cut, the blocks of the last shot are dragged along the way the new picture moves
  (measured each frame from a 32x24 copy against the last, shifts of up to 3 pixels), and stretched and blurred
  that way, so they run in streaks several blocks long rather than sitting as squares. On a still shot they sag
  downwards like wet paint. Only Cut residue smears; Pixel residue is unchanged.
- The Green TV preset is dropped from the CRT group (its controls stay in Adjust).
- With several photos loaded, the line under the buttons no longer has the green lit section; the line stays.

usage: python3 033-smear-drop-green-tv-plain-line.py in.html out.html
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


# ---------- Green TV goes ----------
swap("'Old TV', 'Console TV', 'Green', 'Shadow Mask',", "'Old TV', 'Console TV', 'Shadow Mask',")
i = s.index("    'Green':     {"); j = s.index("\n", i) + 1
s = s[:i] + s[j:]

# ---------- the photo line keeps no lit section ----------
swap(".viewer.multi .phbar{display:block}\n", ".viewer.multi .phbar{display:block}\n.phbar i{display:none}\n")

# ---------- smear ----------
swap("  uniform float phone, pblur, pbrk, pcut;",
     "  uniform vec2 cutMv; // Cut residue smear: how far the new picture moves each frame (uv), or a downward sag\n"
     "  uniform float phone, pblur, pbrk, pcut;")
swap("""      float stay = step(hashA(pr + fr * vec2(7.1, 3.3) + 200.0), min(0.62, 0.42 * pcut));
      // about a third of the pairs clear a quarter at a time
      float quarter = step(hashA(pr + 300.0), 0.33);
      stay *= mix(1.0, step(hashA(floor(uv / cbs) + fr * vec2(2.3, 5.9) + 400.0), 0.5), quarter);
      float amt = 0.6 + 0.25 * hashA(floor(uv / cbs) + 500.0);""",
"""      // smeared: a pixel counts as held if a held block sits a little way back along the movement, so the
      // blocks stretch into streaks; about a third of the pairs clear a quarter at a time
      float stay = 0.0, amt = 0.0;
      for (int j = 0; j < 8; j++) {
        vec2 ux = uv - cutMv * float(j) * 1.5;
        vec2 prj = floor(ux / cbs / 2.0);
        float st = step(hashA(prj + fr * vec2(7.1, 3.3) + 200.0), min(0.62, 0.42 * pcut));
        float qt = step(hashA(prj + 300.0), 0.33);
        st *= mix(1.0, step(hashA(floor(ux / cbs) + fr * vec2(2.3, 5.9) + 400.0), 0.5), qt);
        float w = st * (1.0 - float(j) * 0.1);
        if (w > stay) { stay = w; amt = 0.6 + 0.25 * hashA(floor(ux / cbs) + 500.0); }
      }""")
swap("""      vec3 grime = p + (vec3(hashA(nq), hashA(nq + 3.7), hashA(nq + 9.1)) - 0.5) * 0.08;""",
"""      // what it holds is the old picture dragged along the movement and blurred that way
      vec3 dr = vec3(0.0);
      for (int k = 1; k <= 8; k++) { vec2 q = uv - cutMv * float(k) * 1.5; dr += texture2D(prev, vec2(q.x, 1.0 - q.y)).rgb; }
      vec3 grime = dr / 8.0 + (vec3(hashA(nq), hashA(nq + 3.7), hashA(nq + 9.1)) - 0.5) * 0.08;""")
swap("lastDrop = -9, phKv = 1, phKt = -1, cutAge = 99, cutThumb = null;",
     "lastDrop = -9, phKv = 1, phKt = -1, cutAge = 99, cutThumb = null, mvThumb = null, cutMvX = 0, cutMvY = 0;\n"
     "  // Cut residue smear: a 32x24 copy of each new frame, to see which way the picture moves\n"
     "  const mvC = document.createElement('canvas'); mvC.width = 32; mvC.height = 24; const mvX = mvC.getContext('2d', {willReadFrequently: true});")
swap("""          cutThumb = th;
        } catch (e) { cutAge = 99; }""",
"""          cutThumb = th;
          // which way the picture moves: try shifts of up to 3 pixels against the last copy, keep the best
          mvX.drawImage(up, 0, 0, 32, 24);
          const md = mvX.getImageData(0, 0, 32, 24).data, mt = new Float32Array(768);
          for (let i = 0; i < 768; i++) mt[i] = 0.299 * md[i * 4] + 0.587 * md[i * 4 + 1] + 0.114 * md[i * 4 + 2];
          if (mvThumb && cutAge > 0) {
            let best = 1e9, bx = 0, by = 0;
            for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) {
              let e = 0;
              for (let y = 4; y < 20; y++) for (let x = 4; x < 28; x++) e += Math.abs(mt[y * 32 + x] - mvThumb[(y - dy) * 32 + (x - dx)]);
              if (e < best) { best = e; bx = dx; by = dy; }
            }
            cutMvX = cutMvX * 0.5 + bx / 32 * 0.5; cutMvY = cutMvY * 0.5 + by / 24 * 0.5;
          } else if (cutAge === 0) { cutMvX = 0; cutMvY = 0; }
          mvThumb = mt;
        } catch (e) { cutAge = 99; }""")
swap("gl.uniform1f(UA.pcut, showOrig || cutAge > 12 ? 0 : (P.pcut || 0) / 0.7);\n",
     "gl.uniform1f(UA.pcut, showOrig || cutAge > 12 ? 0 : (P.pcut || 0) / 0.7);\n"
     "      { const m = Math.hypot(cutMvX, cutMvY), k = 1.8; gl.uniform2f(UA.cutMv, m > 0.004 ? cutMvX * k : 0, m > 0.004 ? cutMvY * k : 0.018); }\n")
swap("'phone','pblur','pbrk','phK','pcut'].forEach", "'phone','pblur','pbrk','phK','pcut','cutMv'].forEach")

# ---------- changelog ----------
swap("      <li><b>4 Dec 2026 · Cut residue only at cuts</b>",
     "      <li><b>4 Dec 2026 · Smeared cut residue; Green TV dropped</b>. At a cut, the blocks of the last shot now smear: "
     "they are dragged the way the new picture moves and run in streaks, or sag downwards on a still shot, like wet "
     "paint. The Green TV preset is gone (its controls are still in Adjust). With several photos loaded, the line under "
     "the buttons no longer shows a lit section.</li>\n"
     "      <li><b>4 Dec 2026 · Cut residue only at cuts</b>")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
