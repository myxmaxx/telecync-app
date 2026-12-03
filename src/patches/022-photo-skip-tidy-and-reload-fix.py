"""022 · Photo skipping tidy-up, and a fix for loading after an export.

- ◀ ▶ wrap round like the Preset arrows: ▶ on the last photo goes to the first, ◀ on the first to the last
- the save preview after Save gets the same ◀ ▶ arrows to look through every finished photo; it opens on the
  photo that was on screen, with that file's name beside the arrows
- one photo reads 00:01 / 00:01
- "3 photos · Save does all" removed: the row holds just the arrows (status messages such as "Rendering…" still show)
- the note under Export now fits what's loaded: clip, one photo or several photos
- the "Original" label shown while holding the picture is removed
- fix: the finished export's preview kept its video (and its decoder and memory) after Save or Close and when a
  new clip was loaded; on phones that could leave the next clip unable to play. The preview is now emptied on
  Save, Close, any new load and the start of each export
- fix: after saving several photos, Play was left enabled

usage: python3 022-photo-skip-tidy-and-reload-fix.py in.html out.html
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


# ---- the "Original" label goes
swap('        <div class="cmp">Original</div>\n', '')

# ---- styles: the arrows on the save preview
swap(".viewer.multi .pskip{display:flex}\n",
     ".viewer.multi .pskip{display:flex}\n"
     ".viewer.multi .pskip{margin-left:auto}\n"
     ".rskip{display:none;align-items:center;gap:8px;margin-top:10px}\n"
     ".rskip.on{display:flex}\n"
     ".rskip .nm{flex:1;font-size:11px;color:var(--mid);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}\n")

# ---- markup: arrows under the preview image; an id on the Export note
swap('          <img id="resultImg" alt="Processed photo" style="display:none;width:100%;border-radius:4px">\n',
     '          <img id="resultImg" alt="Processed photo" style="display:none;width:100%;border-radius:4px">\n'
     '          <div class="rskip" id="rskip"><span class="nm" id="rName"></span>'
     '<button class="arrow" id="rPrev" aria-label="Previous finished photo">&#9664;</button>'
     '<button class="arrow" id="rNext" aria-label="Next finished photo">&#9654;</button></div>\n')
CLIP_NOTE = ('Export runs through the clip as fast as this device can, usually quicker than real time, and keeps the sound. '
             'In browsers without fast export it records in real time instead: keep the tab open and in front until it finishes.')
swap(f'        <p class="note">{CLIP_NOTE}</p>\n',
     f'        <p class="note" id="expNote">{CLIP_NOTE}</p>\n')

# ---- loading a photo: counter, status, Export note
swap("      if (batch) photoUI(); else segSet($('time'), '00:00 / 00:00', 'time', 16); // a photo: loaded, but it doesn't run\n",
     "      if (batch) photoUI(); else segSet($('time'), '00:01 / 00:01', 'time', 16); // one photo: photo 1 of 1\n"
     "      expNote(batch ? 'many' : 'photo');\n")
swap("      status(batch ? `${batch.length} photos · Save does all` : `${fileName}: ${im.naturalWidth}×${im.naturalHeight} photo`);\n",
     "      status(batch ? '' : `${fileName}: ${im.naturalWidth}×${im.naturalHeight} photo`);\n")
# a clip: the clip note
swap("    hasVideo = true; crop.z = 1; crop.cx = crop.cy = 0.5; cropChanged(false); setCanvasSize();\n",
     "    hasVideo = true; crop.z = 1; crop.cx = crop.cy = 0.5; cropChanged(false); setCanvasSize(); expNote('clip');\n")

# ---- wrap round; the Export note; emptying the preview; new loads empty it
swap("""    $('phPrev').disabled = bIdx === 0; $('phNext').disabled = bIdx === n - 1;
""", "")
swap("""  function showPhoto(i){
    if (!batch || recording || exporting) return;
    i = Math.max(0, Math.min(batch.length - 1, i));
    if (i === bIdx) return;
""", """  function showPhoto(i){
    if (!batch || recording || exporting) return;
    const n = batch.length;
    i = ((i % n) + n) % n; // round and round, like the Preset arrows
    if (i === bIdx) return;
""")
swap("""  function handleFiles(list){
    const fsl = [...(list || [])], imgs = fsl.filter(f => f.type.startsWith('image'));
    if (recording || !fsl.length) return;
    bIdx = 0;
""", """  const EXPNOTES = {
    clip: $('expNote').textContent,
    photo: 'Saves the photo as a PNG with the current look and crop.',
    many: 'Renders every photo with the current look and the same crop, and saves them as PNGs in one ZIP.',
  };
  function expNote(k){ $('expNote').textContent = EXPNOTES[k] || EXPNOTES.clip; }
  // the finished file's preview: empty it, so its video lets go of the decoder and the memory
  let rList = [], rIdx = 0;
  function releaseResult(){
    $('result').style.display = 'none';
    const rv = $('resultVid'); rv.pause();
    if (rv.getAttribute('src')) { URL.revokeObjectURL(rv.src); rv.removeAttribute('src'); try { rv.load(); } catch (e) {} }
    const ri = $('resultImg');
    if (ri.getAttribute('src')) { if (!rList.some(r => r.url === ri.src)) URL.revokeObjectURL(ri.src); ri.removeAttribute('src'); }
    rList.forEach(r => URL.revokeObjectURL(r.url)); rList = [];
    $('rskip').classList.remove('on');
  }
  function showResult(i){
    if (!rList.length) return;
    rIdx = ((i % rList.length) + rList.length) % rList.length;
    $('resultImg').src = rList[rIdx].url; $('rName').textContent = rList[rIdx].name;
  }
  $('rPrev').addEventListener('click', () => showResult(rIdx - 1));
  $('rNext').addEventListener('click', () => showResult(rIdx + 1));
  function handleFiles(list){
    const fsl = [...(list || [])], imgs = fsl.filter(f => f.type.startsWith('image'));
    if (recording || !fsl.length) return;
    releaseResult(); resultBlob = null;
    bIdx = 0;
""")

# ---- Save of several photos: keep every finished photo for the preview; Play stays off for photos
swap("""        if (!first) first = blob;
        let base = (list[i].name.replace(/\\.[^.]+$/, '') || 'photo') + '_crt', nm = base, k = 2;
        while (used[nm]) nm = base + '_' + (k++);
        used[nm] = 1;
        files.push({name: nm + '.png', data: new Uint8Array(await blob.arrayBuffer())});
""", """        if (!first) first = blob;
        let base = (list[i].name.replace(/\\.[^.]+$/, '') || 'photo') + '_crt', nm = base, k = 2;
        while (used[nm]) nm = base + '_' + (k++);
        used[nm] = 1;
        files.push({name: nm + '.png', data: new Uint8Array(await blob.arrayBuffer())});
        shots.push({url: URL.createObjectURL(blob), name: nm + '.png', i});
""")
swap("""    const list = batch.slice(), files = [], used = {};
    let first = null;
    setBusy(true); exporting = true; fullRes = true;
""", """    const list = batch.slice(), files = [], used = {}, shots = [];
    let first = null;
    releaseResult();
    setBusy(true); exporting = true; fullRes = true;
""")
swap("""    } finally { exporting = false; fullRes = false; setBusy(false); }
    try { imgSrc = await loadImg(list[bIdx] || list[0]); setCanvasSize(); accFresh = true; imgDirty = true; } catch (e) {}
    if (!files.length) { status('Could not render those photos.'); return; }
    resultBlob = makeZip(files); resultExt = 'zip'; fileName = 'crt-photos';
    const ri = $('resultImg'); if (ri.src) URL.revokeObjectURL(ri.src);
    ri.src = URL.createObjectURL(first); ri.style.display = 'block'; $('resultVid').style.display = 'none';
""", """    } finally { exporting = false; fullRes = false; setBusy(false); ['play', 'seek', 'mute'].forEach(id => $(id).disabled = true); }
    try { imgSrc = await loadImg(list[bIdx] || list[0]); setCanvasSize(); accFresh = true; imgDirty = true; } catch (e) {}
    if (!files.length) { shots.forEach(r => URL.revokeObjectURL(r.url)); status('Could not render those photos.'); return; }
    resultBlob = makeZip(files); resultExt = 'zip'; fileName = 'crt-photos';
    const ri = $('resultImg'); ri.style.display = 'block'; $('resultVid').style.display = 'none';
    rList = shots; const at = shots.findIndex(r => r.i === bIdx);
    showResult(at < 0 ? 0 : at); $('rskip').classList.toggle('on', shots.length > 1);
""")

# ---- one photo saved, a clip exported: empty the old preview first
swap("    exporting = true; if (perfScale < 1) { fullRes = true; setCanvasSize(); } try { draw(); } catch (e) {}\n",
     "    releaseResult();\n"
     "    exporting = true; if (perfScale < 1) { fullRes = true; setCanvasSize(); } try { draw(); } catch (e) {}\n")
swap("      setBusy(true); $('result').style.display = 'none';\n      status('Exporting…');\n",
     "      setBusy(true); releaseResult();\n      status('Exporting…');\n")
swap("    resultExt = ext; chunks = []; cancelled = false;\n    $('result').style.display = 'none';\n",
     "    resultExt = ext; chunks = []; cancelled = false;\n    releaseResult();\n")

# ---- Save and Close empty the preview too
swap("""  function closeResult(){
    $('result').style.display = 'none'; $('saveNote').textContent = '';
    const rv = $('resultVid'); rv.pause();
  }
""", """  function closeResult(){
    $('saveNote').textContent = '';
    releaseResult();
  }
""")

# ---- changelog
swap("      <li><b>3 Dec 2026 · Skip through photos</b>.",
     "      <li><b>3 Dec 2026 · Photo skipping tidy-up, and loading after an export</b>. The ◀ ▶ buttons now go round "
     "like the Preset arrows (from the last photo back to the first). After saving several photos, the preview has the "
     "same arrows, so you can look through every finished photo before saving the ZIP; it opens on the photo you were on. "
     "One photo reads 00:01 / 00:01. The photo count beside the arrows is gone (the counter and the Save button already "
     "show it), the note under Export now describes what's loaded (a clip, one photo or several), and holding the picture "
     "shows the original without the “Original” label. Fix: the preview of a finished export kept hold of its video after "
     "saving, closing or loading something new; on phones that could stop the next clip from playing. It is now let go "
     "each time. Fix: Play no longer lights up after saving several photos.</li>\n"
     "      <li><b>3 Dec 2026 · Skip through photos</b>.")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
