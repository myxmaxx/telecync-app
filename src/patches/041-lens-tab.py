"""041 · Lens tab: Depth of field, Focus point and Focus pull move to a tab of their own, shown in every group.

- The three controls move out of Cam Sync (Cam group only) into a new Lens tab, between the group's own tabs and
  Sound, so depth of field works with every look: CRT, Cam, Film and Lossy.
- The lens stays on when you change preset: choosing a preset, a curated look, one of My presets or Randomise keeps
  Lens as it is, like a lens staying on the camera while the look changes. A preset still counts as that preset
  (its name shows, not CUSTOM) whatever Lens is set to. Reset (every effect off) turns Lens off too.
- Vignette, Aberration, Edge defocus and Bloom stay where they are for now (they are tuned as parts of the screen
  and film looks). Room for later Lens controls: focus hunting, bokeh character, diffusion, barrel distortion.

usage: python3 041-lens-tab.py in.html out.html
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


# move the controls into their own tab, just before Sound
swap("""      ['comp',     'Compression',        0, 1,   0.01],
      ['tdof',     'Depth of field',     0, 1,   0.01],
      ['tfoc',     'Focus point',        0, 1,   0.01],
      ['tpull',    'Focus pull',         0, 1,   0.01],
    ]],""", """      ['comp',     'Compression',        0, 1,   0.01],
    ]],""")
swap("""    ['Sound', [
      ['sTape',""", """    ['Lens', [
      ['tdof',     'Depth of field',     0, 1,   0.01],
      ['tfoc',     'Focus point',        0, 1,   0.01],
      ['tpull',    'Focus pull',         0, 1,   0.01],
    ]],
    ['Sound', [
      ['sTape',""")
swap("'Motion & B&W':'Motion & B&W'};", "'Motion & B&W':'Motion & B&W','Lens':'Lens'};")
swap("'Lossy':'Lossy','Sound':'*'};", "'Lossy':'Lossy','Lens':'*','Sound':'*'};")
# keep Lens just before Sound in the tab strip
swap("  groups.push(groups.splice(groups.findIndex(g => g[0] === 'Sound'), 1)[0]);",
     "  groups.push(groups.splice(groups.findIndex(g => g[0] === 'Lens'), 1)[0]);\n"
     "  groups.push(groups.splice(groups.findIndex(g => g[0] === 'Sound'), 1)[0]);")

# the lens stays on the camera when the look changes
swap("  const shortLbl = {",
     "  // Lens settings are kept when a preset, a look or Randomise is chosen (Reset turns them off)\n"
     "  const LENS = ['tdof', 'tfoc', 'tpull'];\n"
     "  const withLens = o => { const l = {}; LENS.forEach(k => l[k] = P[k] || 0); return Object.assign({}, o, l); };\n"
     "  const shortLbl = {")
swap("    if (apply) { Object.assign(P, BASE, presets[L[chan]]); syncUI(); clearPreset(); }",
     "    if (apply) { Object.assign(P, BASE, withLens(presets[L[chan]])); syncUI(); clearPreset(); }")
swap("    Object.assign(P, BASE, r); syncUI(); clearPreset(); baseP = Object.assign({}, P);\n  };",
     "    Object.assign(P, BASE, withLens(r)); syncUI(); clearPreset(); baseP = Object.assign({}, P);\n  };")
swap("b.onclick = () => { Object.assign(P, BASE, clean(mine[name])); syncUI();",
     "b.onclick = () => { Object.assign(P, BASE, withLens(clean(mine[name]))); syncUI();")
swap("    const r = cleanLook(lk.settings);\n    Object.assign(P, BASE, r);",
     "    const r = cleanLook(lk.settings);\n    Object.assign(P, BASE, withLens(r));")
swap("  $('resetAll').onclick = () => setChan(0, true);",
     "  $('resetAll').onclick = () => { LENS.forEach(k => P[k] = 0); setChan(0, true); };")
# a preset is still that preset whatever the lens is doing
swap("    const ks = Object.keys(Z), bwOnly = P.mono > 0.5;",
     "    const ks = Object.keys(Z).filter(k => !LENS.includes(k)), bwOnly = P.mono > 0.5;")

# help
swap("<b>The first time, it downloads the depth model (about 30 to 50 MB), then works offline. It runs on your device; nothing is sent anywhere.</b> Exports with it are slower.",
     "<b>The first time, it downloads the depth model (about 30 to 50 MB), then works offline. It runs on your device; nothing is sent anywhere.</b> Works with every look and stays on when you change preset. Exports with it are slower.")

# changelog
swap("      <li><b>7 Dec 2026 · Tape wobble edge</b>",
     "      <li><b>7 Dec 2026 · Lens tab</b>. Depth of field, Focus point and Focus pull move from Cam Sync to a new <b>Lens</b> tab, shown in every group, so depth of field works with every look. Lens stays as it is when you change preset, like a lens staying on the camera; Reset turns it off.</li>\n"
     "      <li><b>7 Dec 2026 · Tape wobble edge</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
