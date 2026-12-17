"""106 · Caravaggio: the face's own shape.
The user's 7397 (7350, Light from 0.45, Light height 0, Chiaroscuro 0, Spread 0.6, Follow face off): the shade line on
the cheek still there after 105; "it's unable to pick up the contours of the face as she's talking". Matched the export
frame by frame to 7350 (it starts at 0; crop x 0, y 35, 720 square) and switched each term off in turn: the rounded
head (096), a generic oval set by the landmarks' centre and width. Its shade falls where the oval turns away, not where
her cheek does; as she talks the jaw moves the centre and the band slides across the cheek.
- Inside the face, the broad turn now comes from the face mesh's own light (its Lambert, already in faceT.r), averaged
  wide (the near and far rings, about 0.12 face widths), so it follows the real cheek and jaw and moves with them. The
  rounded head is kept round the face (hair, ears, neck), blended in as the mesh's coverage falls away (wide, so no
  mesh edge shows).
- The fine features (nose, sockets, lips) are unchanged in strength: the detail term as before, the face-shape term
  now measured against the new broad light.
Mocked on 7350 at 1.0 s and 13.5 s; the user: go. Trade-off told: where the face model is unsure (a hand over the
face, a cut) the broad light follows its wobble.

usage: python3 106-face-shape-from-mesh.py in.html out.html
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


# the rounded head no longer multiplies straight in: it waits for the mesh
swap("      sh *= mix(1.0, hl / 0.95, 1.0 - smoothstep(1.0, 2.0, hr));\n", "")
swap("      float fmk = smoothstep(0.3, 0.9, gn / 10.0);\n",
     "      float fmk = smoothstep(0.3, 0.9, gn / 10.0);\n"
     "      // the broad turn: inside the face from the mesh's own light averaged wide (it follows the real cheek and jaw as\n"
     "      // she talks), the rounded head only round it\n"
     "      float mlb = clamp(1.1 * (sn + sw) / max(gn + gw, 1e-3), 0.2, 1.0), fmw = smoothstep(0.35, 0.85, (gn + gw) / 18.0);\n"
     "      float hlF = mix(hl, mlb, fmw);\n"
     "      sh *= mix(1.0, hlF / 0.95, 1.0 - smoothstep(1.0, 2.0, hr));\n")
swap("      sh *= mix(1.0, clamp(1.1 * sn / max(gn, 1e-3) / max(0.3, hl), 0.45, 1.3), fmk * (0.2 + 0.3 * hrd));",
     "      sh *= mix(1.0, clamp(1.1 * sn / max(gn, 1e-3) / max(0.3, hlF), 0.45, 1.3), fmk * (0.2 + 0.3 * hrd));")

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Caravaggio: no line on the cheek</b>",
     "      <li><b>18 Dec 2026 · Caravaggio: the face’s own shape</b>. Inside the face, the light now turns with her real "
     "cheeks and jaw (from the face model), so the shade follows the face as she talks instead of sliding across the "
     "cheek. The rounded head is kept for the hair, ears and neck around it.</li>\n"
     "      <li><b>18 Dec 2026 · Caravaggio: no line on the cheek</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
