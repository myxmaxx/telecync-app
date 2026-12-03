"""021 · Skip through several photos.

With more than one photo loaded:
- the position slider becomes one line with a lit section (a third of it for three photos) that slides
  along to show which photo is on screen; tapping the line jumps to that photo
- the counter reads 00:01 / 00:03, 00:02 / 00:03 …
- the status line is shortened to "3 photos · Save does all", with the preset-style ◀ ▶ buttons on the right
- skipping keeps the crop, so what you see is the framing every photo is saved with
- after Save, the photo you were on stays on screen
One photo or a clip: everything as before.

usage: python3 021-skip-through-photos.py in.html out.html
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


# ---- styles: the photo line and the row of buttons (only shown with several photos)
swap(".arrow:active{border-color:var(--osd);color:var(--osd)}\n",
     ".arrow:active{border-color:var(--osd);color:var(--osd)}\n"
     ".phbar{display:none;position:relative;height:14px;margin:2px 0 0;cursor:pointer}\n"
     ".phbar::before{content:'';position:absolute;left:0;right:0;top:6px;height:2px;background:#2a2b30}\n"
     ".phbar i{position:absolute;top:5.5px;height:3px;left:0;background:var(--osd);box-shadow:0 0 5px var(--osd);transition:left .25s ease,width .25s ease}\n"
     ".pskip{display:none;gap:8px;flex:0 0 auto}\n"
     ".pskip .arrow:disabled{opacity:.35;cursor:default}\n"
     ".viewer.multi #seek{display:none}\n"
     ".viewer.multi .phbar{display:block}\n"
     ".viewer.multi .srow{display:flex;align-items:center;gap:8px;margin-top:8px}\n"
     ".viewer.multi .srow .status{flex:1;margin:0}\n"
     ".viewer.multi .pskip{display:flex}\n")

# ---- markup: the line under the slider, and the buttons beside the status
swap('      <input type="range" id="seek" min="0" max="1000" value="0" disabled aria-label="Position">\n',
     '      <input type="range" id="seek" min="0" max="1000" value="0" disabled aria-label="Position">\n'
     '      <div class="phbar" id="phbar" aria-label="Which photo"><i></i></div>\n')
swap('      <div class="status" id="status"></div>\n    </div>\n',
     '      <div class="srow"><div class="status" id="status"></div>'
     '<span class="pskip"><button class="arrow" id="phPrev" aria-label="Previous photo">&#9664;</button>'
     '<button class="arrow" id="phNext" aria-label="Next photo">&#9654;</button></span></div>\n    </div>\n')

# ---- loading: skipping keeps the crop; the counter and status show which photo
swap("  function loadImage(f){\n    const url = URL.createObjectURL(f);",
     "  function loadImage(f, keepCrop){\n    const url = URL.createObjectURL(f);")
swap("      imgSrc = im; accFresh = true; primeAvg = true; crop.z = 1; crop.cx = crop.cy = 0.5;\n",
     "      imgSrc = im; accFresh = true; primeAvg = true; if (!keepCrop) { crop.z = 1; crop.cx = crop.cy = 0.5; }\n")
swap("      segSet($('time'), '00:00 / 00:00', 'time', 16); // a photo: loaded, but it doesn't run\n",
     "      if (batch) photoUI(); else segSet($('time'), '00:00 / 00:00', 'time', 16); // a photo: loaded, but it doesn't run\n")
swap("      status(batch ? `${batch.length} photos loaded. Showing the first; Save applies the look to all of them.` : `${fileName}: ${im.naturalWidth}×${im.naturalHeight} photo`);\n",
     "      status(batch ? `${batch.length} photos · Save does all` : `${fileName}: ${im.naturalWidth}×${im.naturalHeight} photo`);\n")

# ---- the batch itself: which photo is showing, and stepping through them
swap("""  let batch = null;
  function handleFiles(list){
    const fsl = [...(list || [])], imgs = fsl.filter(f => f.type.startsWith('image'));
    if (recording || !fsl.length) return;
    if (imgs.length > 1) { batch = imgs; loadImage(imgs[0]); }
    else { batch = null; loadFile(fsl[0]); }
  }
""", """  let batch = null, bIdx = 0;
  const pad2 = n => String(n).padStart(2, '0');
  function photoUI(){
    const v = document.querySelector('.viewer'), n = batch ? batch.length : 0;
    v.classList.toggle('multi', n > 1);
    if (n < 2) return;
    const seg = $('phbar').firstElementChild;
    seg.style.width = (100 / n) + '%'; seg.style.left = (bIdx * 100 / n) + '%';
    $('phPrev').disabled = bIdx === 0; $('phNext').disabled = bIdx === n - 1;
    segSet($('time'), `00:${pad2(bIdx + 1)} / 00:${pad2(n)}`, 'time', 16);
  }
  function showPhoto(i){
    if (!batch || recording || exporting) return;
    i = Math.max(0, Math.min(batch.length - 1, i));
    if (i === bIdx) return;
    bIdx = i; photoUI(); loadImage(batch[i], true);
  }
  $('phPrev').addEventListener('click', () => showPhoto(bIdx - 1));
  $('phNext').addEventListener('click', () => showPhoto(bIdx + 1));
  $('phbar').addEventListener('click', e => {
    if (!batch) return;
    const r = $('phbar').getBoundingClientRect();
    showPhoto(Math.floor((e.clientX - r.left) / r.width * batch.length));
  });
  function handleFiles(list){
    const fsl = [...(list || [])], imgs = fsl.filter(f => f.type.startsWith('image'));
    if (recording || !fsl.length) return;
    bIdx = 0;
    if (imgs.length > 1) { batch = imgs; loadImage(imgs[0]); }
    else { batch = null; photoUI(); loadFile(fsl[0]); }
  }
""")

# ---- after Save, stay on the photo that was showing
swap("    try { imgSrc = await loadImg(list[0]); setCanvasSize(); accFresh = true; imgDirty = true; } catch (e) {}\n",
     "    try { imgSrc = await loadImg(list[bIdx] || list[0]); setCanvasSize(); accFresh = true; imgDirty = true; } catch (e) {}\n")
swap("    status('Done. The first photo is shown; Save gives you all of them in one ZIP.');\n",
     "    status(`Done · ${files.length} photos in one ZIP`);\n")

# ---- changelog
swap("      <li><b>3 Dec 2026 · Photo counter</b>.",
     "      <li><b>3 Dec 2026 · Skip through photos</b>. Load several photos and you can now step through them: "
     "the ◀ ▶ buttons beside the status move to the previous and next photo, the counter reads 00:01 / 00:03 and so on, "
     "and the line under the buttons shows a lit section that slides along to the photo on screen (tap the line to jump). "
     "Skipping keeps the crop, so each photo is shown with the framing it will be saved with, and Save still renders them all into one ZIP.</li>\n"
     "      <li><b>3 Dec 2026 · Photo counter</b>.")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
