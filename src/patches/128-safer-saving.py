"""128 · Safer saving. Faults found in the 22 Dec review, each reproduced in Chrome first. No look changes.
- Several photos at once: each photo waits for its own depth, face and people (it was given the previous photo's).
- Export: a second tap while it starts no longer makes a second export; presets and controls are locked while it works;
  holding the picture during a ZIP no longer saves the original.
- A photo opened while a clip is still being read is no longer replaced by the clip.
- A model that could not download is tried again when the connection returns or a setting changes.
- After the graphics chip resets, the depth and people pictures are made again.
- A photo or a paused clip runs each model once per picture instead of over and over (it never stopped: battery, heat).
  A still picture is not blended with the one before it, and the eased values settle at once.
- Chronophotography and Photodynamism on a photo start the plate again once the people are found.
- Caravaggio with Room at 0 no longer reads depth left over from another look or picture (Room 0 = no depth at all).
- Start is refused at the very end of a clip. Privacy text: Rayograph and Room use the depth model; logs are public.

usage: python3 128-safer-saving.py in.html out.html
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


# ---- several photos: every model looks at this photo before it is drawn ----
swap("  async function saveBatch(){\n",
     "  // photos: wait for the models the look needs, and let each look at this very photo before it is drawn\n"
     "  async function modelsFor(im){\n"
     "    const until = async f => { for (let i = 0; i < 6000 && f(); i++) await new Promise(r => setTimeout(r, 5)); };\n"
     "    const dep = (P.tdof || 0) > 0 || (P.ray || 0) > 0 || ((P.car || 0) > 0 && (P.carr || 0) > 0);\n"
     "    const cr = cropRect(); let up = im;\n"
     "    if (cr) { up = document.createElement('canvas'); up.width = canvas.width; up.height = canvas.height;\n"
     "      up.getContext('2d').drawImage(im, cr.x, cr.y, cr.w, cr.h, 0, 0, up.width, up.height); }\n"
     "    if ((P.tdof || 0) > 0 || (P.car || 0) > 0) { await faLoad(); await until(() => FA.busy); faRun(up); FA.lt = performance.now(); }\n"
     "    if ((P.chr || 0) > 0 || (P.pdy || 0) > 0) { await poLoad(); await until(() => PO.busy); poRun(up); PO.lt = performance.now(); }\n"
     "    if (dep) { await daLoad(); await until(() => DA.busy); DA.prev = null; DA.have = false; DA.snap = true; await daRun(up); }\n"
     "  }\n"
     "  async function saveBatch(){\n")
swap("        imgSrc = im; setCanvasSize(); accFresh = true; imgDirty = true; primeAvg = true;\n        draw();\n",
     "        imgSrc = im; setCanvasSize(); await modelsFor(im); accFresh = true; imgDirty = true; primeAvg = true;\n        draw();\n")

# ---- export: one at a time, controls locked, no peeking at the original half-way ----
swap("  $('export').onclick = async () => {\n",
     "  let expStarting = false;   // from the tap until the export has really begun\n"
     "  $('export').onclick = async () => {\n"
     "    if (expStarting || recording || exporting) return;\n"
     "    expStarting = true; try { await startExport(); } finally { expStarting = false; }\n"
     "  };\n"
     "  async function startExport(){\n")
swap("    video.play().catch(err => { status('Playback was blocked: ' + err.message); recorder.stop(); });\n  };\n",
     "    video.play().catch(err => { status('Playback was blocked: ' + err.message); recorder.stop(); });\n  }\n")
swap("batch.length > 1) saveBatch(); else saveStill(); return; }", "batch.length > 1) await saveBatch(); else saveStill(); return; }")
swap("  function setBusy(b){\n",
     "  function setBusy(b){\n"
     "    // the look can't change half-way through a file\n"
     "    document.querySelectorAll('.panel section').forEach(x => { if (!x.contains($('export'))) { x.inert = b; x.style.opacity = b ? '.45' : ''; } });\n")
swap("  function undo(){\n", "  function undo(){\n    if (recording || exporting) return;\n")
swap("    if (e.target.closest('button') || recording) return;\n", "    if (e.target.closest('button') || recording || exporting) return;\n")
swap("    if (recording || !fsl.length) return;\n", "    if (recording || exporting || !fsl.length) return;\n")

# ---- a photo opened after a clip wins ----
swap("  function loadImage(f, keepCrop){\n    const url = URL.createObjectURL(f);\n",
     "  function loadImage(f, keepCrop){\n    const url = URL.createObjectURL(f), tok = ++loadTok;\n")
swap("    im.onload = () => {\n      imgSrc = im; accFresh = true;",
     "    im.onload = () => {\n      if (tok !== loadTok) return;\n      imgSrc = im; accFresh = true;")

# ---- models: another try after a failed download ----
swap("    if (pk !== lastChroma) { lastChroma = pk; changed = true; accFresh = true; }\n",
     "    if (pk !== lastChroma) { lastChroma = pk; changed = true; accFresh = true; if (!vf && performance.now() - mdlT > 5000) modelsAgain(); }\n")
swap("  function draw(){\n",
     "  // a model that failed to download can be asked for again (a new setting, or the connection coming back)\n"
     "  let mdlT = -1e9;\n"
     "  function modelsAgain(){\n"
     "    [DA, PO, FA].forEach(m => { if (m && m.failed) { m.failed = false; m.loading = null; m.dirty = true; mdlT = performance.now(); } });\n"
     "  }\n"
     "  window.addEventListener('online', modelsAgain);\n"
     "  function draw(){\n")

# ---- graphics reset: these pictures died with the old context ----
swap("      initGL(); sizeAcc(canvas.width, canvas.height); initThumbs();",
     "      DA.tex = null; DA.have = false; DA.prev = null; PO.tex = null; PO.ltex = null; PO.have = false; PO.lt = 0;\n"
     "      initGL(); sizeAcc(canvas.width, canvas.height); initThumbs();")

# ---- models: once per picture when nothing moves ----
swap("    if (DA && DA.dirty) { DA.dirty = false;",
     "    // a new picture (or setting) is wanted from each model once; a redraw that only shows a model's result is not one\n"
     "    const calm = !wcBusy && (!hasVideo || video.paused);\n"
     "    if (changed || !calm) { DA.want = FA.want = PO.want = true; }\n"
     "    if (DA && DA.dirty) { DA.dirty = false;")
swap("|| (P.pdy || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }",
     "|| (P.pdy || 0) > 0) && (!hasVideo || video.paused) && !vf) { changed = true; if (PO.fresh) accFresh = true; } PO.fresh = false; }")
swap("      if (depOn && DA.sess && !vf && up && !DA.busy) daRun(up);\n",
     "      if (depOn && DA.sess && !vf && up && !DA.busy && DA.want) { DA.want = false; daRun(up); }\n")
swap("if (dofOn && FA && FA.lm && !vf && up && !FA.busy && performance.now() - FA.lt > 90) { FA.lt",
     "if (dofOn && FA && FA.lm && !vf && up && !FA.busy && FA.want && (calm || performance.now() - FA.lt > 90)) { FA.want = false; FA.lt")
swap("        if (FA && FA.lm && !vf && up && !FA.busy && performance.now() - FA.lt > 90) { FA.lt",
     "        if (FA && FA.lm && !vf && up && !FA.busy && FA.want && (calm || performance.now() - FA.lt > 90)) { FA.want = false; FA.lt")
swap("        if (PO.lm && !vf && up && !PO.busy && performance.now() - PO.lt > 90) { PO.lt",
     "        if (PO.lm && !vf && up && !PO.busy && PO.want && (calm || performance.now() - PO.lt > 90)) { PO.want = false; PO.fresh = calm; PO.lt", 2)
swap("setTimeout(() => { FA.lt = 0; FA.dirty = true; }, 300);", "setTimeout(() => { FA.lt = 0; FA.want = true; FA.dirty = true; }, 300);")
swap("    DA.busy = true;\n    try {\n", "    DA.busy = true;\n    const still = !wcBusy && (!hasVideo || video.paused);   // a still picture stands alone: nothing from the one before\n    try {\n")
swap("      if (DA.prev && DA.pw === ow && DA.ph === oh) {\n", "      if (!still && DA.prev && DA.pw === ow && DA.ph === oh) {\n")
swap("      DA.focus = DA.have ? DA.focus * 0.7 + f * 0.3 : f;\n", "      DA.focus = DA.have && !still ? DA.focus * 0.7 + f * 0.3 : f;\n")
swap("carThr = (carThr == null || accFresh || vf) ?", "carThr = (carThr == null || accFresh || vf || calm) ?")
swap("carFace = (accFresh || vf) ?", "carFace = (accFresh || vf || calm) ?")
swap("rayThr = (rayThr == null || accFresh || vf) ?", "rayThr = (rayThr == null || accFresh || vf || calm) ?")
swap("carExpoS = (carExpoS == null || accFresh) ?", "carExpoS = (carExpoS == null || accFresh || calm) ?")

# ---- Caravaggio, Room 0: no depth at all ----
swap("    if (DA && DA.prev) {\n      const d = DA.prev, w = DA.pw,", "    if (!((P.carr || 0) > 0)) carBox = [0.2, 0.8, 0.1, 0.95];\n    else if (DA && DA.prev) {\n      const d = DA.prev, w = DA.pw,")

# ---- trim ----
swap("  $('tIn').onclick = () => { trimA = nowT();",
     "  $('tIn').onclick = () => { if (nowT() > (video.duration || 0) - 0.2) { status('Start needs to come before the end of the clip.'); return; } trimA = nowT();")

# ---- words ----
swap("Only when you turn on Depth of field: ONNX Runtime Web", "Only when you turn on Depth of field, Rayograph or Caravaggio’s Room: ONNX Runtime Web")
swap("nothing is sent until you press Submit there.</p>", "nothing is sent until you press Submit there. Issues on GitHub are public: anyone can read them.</p>")
swap("      <li><b>20 Dec 2026 · VHS Archive: cuts and colour</b>.",
     "      <li><b>22 Dec 2026 · Safer saving</b>. Saving several photos at once with Rayograph, Depth of field or Room now gives each photo its own depth. The look is locked while a file is being made, and a double tap on Export makes one file. Effects that need a download try again when the connection returns, and come back properly after the phone resets its graphics. A photo or paused clip no longer keeps the depth, face and people models running, which saves battery.</li>\n"
     "      <li><b>20 Dec 2026 · VHS Archive: cuts and colour</b>.")

open(dst, 'w', encoding='utf-8').write(s)
