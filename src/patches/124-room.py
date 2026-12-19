"""124 · Caravaggio: Room.
7472 (WIP, the depth model failed to load) against 7473 (app, depth loaded): the user: "The WIP looks is better than
the app" — without the depth the room stays as a dim warm brown murk, the light spreads over her whole figure, and
nothing is cut out; with it the room goes black and she floats. Offered (1) no depth at all or (2) a Room control;
the user: "2".
- Room (carr, Film tab after Follow face), 0 to 1, starts at 0. At 0 Caravaggio uses no depth at all: the frame's own
  brightness stands in for distance (the WIP look), nothing is downloaded for it, nothing can fail to load. Turned up,
  the depth model is loaded and the room is cut away by it towards black, mixed in by the amount.
- (Depth of field and Rayograph still load the depth for themselves when they are on.)

usage: python3 124-room.py in.html out.html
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


# ---- the control, its default, the preset ----
swap("      ['carf',     'Follow face',        0, 1,   1],\n",
     "      ['carf',     'Follow face',        0, 1,   1],\n"
     "      ['carr',     'Room',               0, 1,   0.01],\n")
swap(",cars:.6,carf:1,", ",cars:.6,carf:1,carr:0,")
swap("    'Caravaggio':  {car:1,carh:.3,carl:.15,carv:.45,cars:.6,carf:0,",
     "    'Caravaggio':  {car:1,carh:.3,carl:.15,carv:.45,cars:.6,carf:0,carr:0,")
swap("'|' + (P.carf == null ? 1 : P.carf) + '|'", "'|' + (P.carf == null ? 1 : P.carf) + '|' + (P.carr || 0) + '|'")
swap('"cars": "With Caravaggio:',
     '"carr": "With Caravaggio: how much of the room behind the person is cut away. At 0 the room stays as a dim, warm '
     'murk and the lamp falls over the whole picture; turned up, the depth model (about 30 to 50 MB the first time) finds '
     'the room and sends it towards black.", "cars": "With Caravaggio:')

# ---- the depth only when Room is up (or Depth of field / Rayograph are on) ----
swap("const depOn = !showOrig && ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) && !!DA;",
     "const depOn = !showOrig && ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || ((P.car || 0) > 0 && (P.carr || 0) > 0)) && !!DA;")
swap("          if ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || (P.car || 0) > 0) {\n            if (t === trimA) { DA.snap = true;",
     "          if ((P.tdof || 0) > 0 || (P.ray || 0) > 0 || ((P.car || 0) > 0 && (P.carr || 0) > 0)) {\n            if (t === trimA) { DA.snap = true;")
swap("        if (!carFB || carW !== accW || carH !== accH) { carFB = mkFB(accW, accH); carW = accW; carH = accH; }\n"
     "        const hd = !!(DA && DA.have && DA.tex);",
     "        if (!carFB || carW !== accW || carH !== accH) { carFB = mkFB(accW, accH); carW = accW; carH = accH; }\n"
     "        const hd = !!(DA && DA.have && DA.tex) && (P.carr || 0) > 0;   // Room at 0: no depth at all")
swap("'expo','fcen','eyes','bb'", "'expo','fcen','eyes','room','bb'")
swap("  uniform vec4 eyes;", "  uniform vec4 eyes;\n  uniform float room;")
swap("        gl.uniform1i(UCa.src, 0); gl.uniform1i(UCa.dep, 2); gl.uniform1f(UCa.hasDep, hd ? 1 : 0);",
     "        gl.uniform1i(UCa.src, 0); gl.uniform1i(UCa.dep, 2); gl.uniform1f(UCa.hasDep, hd ? 1 : 0); gl.uniform1f(UCa.room, Math.min(1, P.carr || 0));")
# in the shader: the frame's brightness for distance, the depth mixed in by Room
swap("  float D(vec2 q){ return hasDep > 0.5 ? texture2D(dep, C(q)).r : mix(0.25, 0.95, L(q)); }",
     "  float D(vec2 q){ float b = mix(0.25, 0.95, L(q)); return hasDep > 0.5 ? mix(b, texture2D(dep, C(q)).r, room) : b; }")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: no halo on the mic</b>",
     "      <li><b>19 Dec 2026 · Caravaggio: Room</b>. A new control. At 0 (the start) the room behind her stays as a dim, "
     "warm murk and the lamp falls over the whole picture, with nothing to download. Turn it up to cut the room away "
     "towards black.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: no halo on the mic</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
