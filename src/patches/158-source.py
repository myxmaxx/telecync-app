r"""158 · Source in place of Split, in the live app (the user, 30 Dec 2026: "Replace split with source in the app. But keep the app design language").
A round key like its neighbours. Lit: your own clip, picture and sound, until you press it again or change something. Works after 155, with or
without 156. Not for the new design. usage: 158-source.py in.html out.html"""
import sys, re
s = open(sys.argv[1], encoding='utf-8').read(); assert 'id="adjK"' not in s, 'this is the new design'
def swap(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
def cut(a, b, new=''):   # from a up to b, which stays
    global s
    assert s.count(a) == 1, (s.count(a), a[:100]); i = s.index(a); s = s[:i] + new + s[s.index(b, i):]
# the key: an eye in the same thin line, the same green when lit
swap('<button class="key" id="splitK" aria-label="Before and after"><b></b><span>Split</span></button>', '<button class="key" id="srcK" aria-pressed="false" aria-label="Show your own clip" disabled><b><svg width="18" height="12" viewBox="0 0 18 12" fill="none" stroke="currentColor" aria-hidden="true"><path d="M.8 6C3.400 2.500 6 .9 9 .9S14.600 2.500 17.200 6C14.600 9.500 12 11.100 9 11.100S3.400 9.500.8 6z"/><circle cx="9" cy="6" r="2.300"/></svg></b><span>Source</span></button>')
cut('#splitK{order:0}', '.trim{display:flex', '#srcK{order:0}\n')
# Split goes
swap('        <div class="splitLine" id="splitLine" hidden></div>\n', '')
swap("    requestAnimationFrame(() => { try { placeSplit(); } catch (e) {} });\n", '')
swap("splitOn && !recording && !exporting ? splitPos : -1", "-1")
cut("  // hold the screen to see the original\n", "  // crop adjusting: drag moves", '''  // hold the picture to see your own clip; with Source lit it is the other way round
  let exporting = false;
  // Source: your own clip or the look, in picture and sound. It goes out by itself when you change something, so that you see the change
  function srcSet(on){ if (!!srcOn === on) return; srcOn = on; showOrig = on; stage.classList.toggle('orig', on); $('srcK').classList.toggle('on', on); $('srcK').setAttribute('aria-pressed', String(on)); }
  $('srcK').onclick = () => { if (!recording && !exporting) srcSet(!srcOn); };
  const endCmp = () => { showOrig = !!srcOn; stage.classList.toggle('orig', showOrig); };
''')
swap("    if (splitOn) { dragging = true; try { stage.setPointerCapture(e.pointerId); } catch (_) {} splitFrom(e); return; }\n", '')
swap("    showOrig = true; stage.classList.add('orig');\n  });\n", "    showOrig = !srcOn; stage.classList.toggle('orig', showOrig);\n  });\n")
swap("  stage.addEventListener('pointermove', e => { if (dragging && !cropAdj) splitFrom(e); });\n", '')
swap("imgDirty = false, showOrig = false;\n", "imgDirty = false, showOrig = false; var srcOn = false;\n")
# it goes out: a new look or a moved setting, a new file, every export
swap("  function clearPreset(stay){\n", "  function clearPreset(stay){\n    srcSet(false);\n")
swap("    if (recording || exporting || !fsl.length) return;\n", "    if (recording || exporting || !fsl.length) return;\n    srcSet(false);\n")
swap("    exporting = true; if (perfScale < 1)", "    srcSet(false); exporting = true; if (perfScale < 1)")
swap("    setBusy(true); exporting = true; fullRes = true;", "    srcSet(false); setBusy(true); exporting = true; fullRes = true;")
swap("    recording = true; exporting = true; fullRes = true; setCanvasSize();", "    srcSet(false); recording = true; exporting = true; fullRes = true; setCanvasSize();")
swap("    recording = true; setBusy(true);", "    srcSet(false); recording = true; setBusy(true);")
# and it can be pressed once there is something to show
swap("['play','seek','export','mute'].forEach(id => $(id).disabled = false);", "['play','seek','export','mute','srcK'].forEach(id => $(id).disabled = false);")
swap("      $('export').disabled = false; $('exportLbl')", "      $('export').disabled = $('srcK').disabled = false; $('exportLbl')")
assert not re.search(r"splitK|splitLine|splitOn|splitPos|placeSplit|splitFrom|splitting|dragging = |dragging &&", s), re.findall(r".{30}(?:splitK|splitLine|splitOn|splitPos|placeSplit|splitFrom|splitting|dragging = |dragging &&).{30}", s)
i = s.index('<details id="changelog">'); j = s.index('      <li><b>', i)
s = s[:j] + "      <li><b>30 Dec 2026 · Source</b>. The key takes the place of <b>Split</b>. Press it and you see and hear your own clip, without the look; press it again and the look is back. It goes off by itself when you change something or export. Holding the picture still shows the other one for as long as you hold it.</li>\n" + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
