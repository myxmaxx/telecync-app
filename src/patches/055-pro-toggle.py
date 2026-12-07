"""055 · Adjust: regular and Pro controls.

- Every Adjust control is now either regular or Pro. With Pro off, each tab shows only its regular controls; with
  Pro on, the Pro controls appear in the same lists, in their usual places. Switching never changes any value:
  hidden controls keep working at whatever they are set to (presets still set them).
- The Pro pill sits at the top right of Adjust, under its heading, in the app's pill style, with the green light when
  on. Off by default; remembered on the device.
- Regular, by tab: Picture: Brightness, Saturation, Softness, Vignette. Lines: Line strength, Line count. Phosphor:
  Pattern, Triad size, Fine pattern strength. Screen: Screen curve, Corner rounding, Edge defocus. Glow: Glow,
  Halation, Afterglow. Signal: Colour fringing, Chroma bleed, Ghost trails. Tape: Tape softness, Bright streaks,
  Dull whites, Depth, VHS tracking, Chroma noise. Cam Sync: Veiling glare, Split tone, Camcorder drift,
  Compression. Film: Film grain, Film colour, Film contrast. Lossy: Phone sensor, Dropped frames, Bloom, Mosh trail.
  Lens: Depth of field. Sound: all five. Motion & B&W: Long exposure, Black and white. Everything else is Pro.

usage: python3 055-pro-toggle.py in.html out.html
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


PRO = ['sepia', 'noise',
       'beam', 'beamBloom', 'hsoft', 'nbeam', 'interlace', 'twitter', 'crawl',
       'gap', 'dotGlow', 'mbloom',
       'cyl', 'tilt', 'overscan', 'rbloom', 'purity', 'frame',
       'tube', 'abl', 'cool',
       'split', 'echo', 'sharpen', 'smear', 'converge',
       'dotcrawl', 'pal', 'dropout', 'jitter', 'roll', 'flicker', 'shutter', 'bend', 'vcol', 'vstreak', 'gen', 'flag',
       'wob', 'clog', 'dline', 'tstart', 'tloss',
       'clip', 'hotspot', 'expo', 'keystone', 'judder',
       'gsize', 'reds', 'rolloff', 'fhal', 'plate', 'dexp', 'pdmg', 'paper', 'ptex', 'pedge', 'devf',
       'pblur', 'pbrk', 'pcut', 'pexp',
       'tfoc', 'tpull',
       'weave', 'dens', 'rev', 'bwfilt']

swap("""        <button class="sh" aria-expanded="true"><span class="lbl">Adjust</span><i class="chev"></i></button>
        <div class="pattern pgroups" id="pgroups2"></div>""",
     """        <button class="sh" aria-expanded="true"><span class="lbl">Adjust</span><i class="chev"></i></button>
        <div id="proRow"><button class="seg" id="proBtn" type="button" aria-pressed="false">Pro</button></div>
        <div class="pattern pgroups" id="pgroups2"></div>""")
swap("#logBox{margin-top:16px;",
     "#proRow{display:flex;justify-content:flex-end;margin:-4px 0 8px}\n"
     ".adj-basic .row.pro,.adj-basic .row.pro+.hdraw{display:none!important}\n"
     "#logBox{margin-top:16px;")

# mark the Pro rows as they are built
swap("      const d = document.createElement('div'); d.className = 'row';",
     "      const d = document.createElement('div'); d.className = 'row' + (PRO_KEYS.has(k) ? ' pro' : '');")
swap("  const ctlBox = $('controls'),",
     "  // Adjust: these controls show only with Pro on; the rest are the regular ones\n"
     "  const PRO_KEYS = new Set(" + repr(PRO).replace("'", '"') + ");\n"
     "  const ctlBox = $('controls'),")

swap("  // ---------- Log section ----------",
     """  // ---------- Adjust: Pro shows every control; off shows the regular ones. Values never change ----------
  (() => {
    const sec = $('proBtn').closest('section');
    const setPro = on => {
      sec.classList.toggle('adj-basic', !on); $('proBtn').classList.toggle('on', on); $('proBtn').setAttribute('aria-pressed', String(on));
      try { localStorage.setItem('tcPro', on ? '1' : '0'); } catch (e) {}
    };
    let on = false; try { on = localStorage.getItem('tcPro') === '1'; } catch (e) {}
    setPro(on);
    $('proBtn').onclick = () => setPro(!$('proBtn').classList.contains('on'));
  })();
  // ---------- Log section ----------""")

swap("      <li><b>7 Dec 2026 · Footer</b>",
     "      <li><b>7 Dec 2026 · Pro</b>. Adjust now shows the main controls in each tab; tap <b>Pro</b> at the top of Adjust and the finer ones appear alongside them. Nothing changes value either way. Pro stays on until you switch it off.</li>\n"
     "      <li><b>7 Dec 2026 · Footer</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
