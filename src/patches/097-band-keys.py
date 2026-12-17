"""097 · Keys instead of pills.
The user: the rounded pill buttons look like generated web design, not like the rest of Telecync (segment display,
round transport buttons). Mocked three replacements (keys with a light, a band selector, text with a light); the band
selector was built first and crowded the rows; the user preferred keys, if they don't make the page taller.
- Every pill becomes a key: square-edged, small caps (11 px), the chosen key sunk in with a small green light on the
  panel just above it (the user: lights go above the key), in space the row already had, so the page stays the same
  height. The band selector was tried first and crowded the rows; a light set into the key and no light were mocked.
- Actions (Reset, Random, Undo, Adjust position, Centre) are flatter keys without a light; the footer keys are small and
  flat; the footer's error light is a red bar above Log.
- Reset to zero is now Reset, Randomise is Random (the user).
- Zoom (Crop) gets the same space above it as any control row (it sat jammed under the crop keys).
- Single keys (B&W, the trim buttons) look the same, standing alone; Export / Save is a wide pale key.
- Pro becomes a two-way Basic / Pro switch.
- Crop and Zoom get a ? with an explanation, like every other control (the user).
- A section's fold mark is a minus when open and a plus when folded, not an arrowhead (the user).
No values, defaults or behaviour change.

usage: python3 097-band-keys.py in.html out.html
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


swap("#changelog a{color:var(--mid)}\n</style>",
     """#changelog a{color:var(--mid)}
/* keys instead of pills (097): separate keys; the chosen one sunk in, with a green light on the panel just above it */
.seg{border:0;border-radius:3px;padding:8px 11px 9px;font:600 11px/1 Inter,system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#a3a7ae;
  background:linear-gradient(#2b2d31,#1c1d20);box-shadow:0 1px 0 rgba(255,255,255,.08) inset,0 -2px 0 rgba(0,0,0,.4) inset,0 2px 3px rgba(0,0,0,.7);position:relative;justify-content:center;gap:6px}
.seg.on{color:#f2f4f5;background:linear-gradient(#141516,#1d1f21);box-shadow:0 2px 4px rgba(0,0,0,.75) inset}
.seg.on::before{content:"";position:absolute;left:50%;top:-7px;width:14px;height:3px;margin-left:-7px;border-radius:1px;background:var(--osd);box-shadow:0 0 6px var(--osd)}
.seg b{text-transform:none;letter-spacing:.04em}
.pattern,.trim{gap:7px;padding-top:7px;margin-top:-6px}
#proRow{gap:6px;padding-top:7px;margin-top:-8px}
#cropRow{margin-top:10px}
/* actions (Reset, Random, Undo, Adjust position, Centre): flatter keys, no light; they do something, they don't choose */
.resetBtn{border:0;border-radius:3px;padding:8px 12px 9px;font:600 11px/1 Inter,system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#a3a7ae;position:relative;
  background:#1f2023;box-shadow:0 1px 0 rgba(255,255,255,.05) inset,0 1px 2px rgba(0,0,0,.6)}
.resetBtn:active,.resetBtn.on{color:#f2f4f5;background:#17181a;box-shadow:0 2px 3px rgba(0,0,0,.7) inset}
.btnRow{padding-top:7px}
.resetBtn.on::before{content:"";position:absolute;left:50%;top:-7px;width:14px;height:3px;margin-left:-7px;border-radius:1px;background:var(--osd);box-shadow:0 0 6px var(--osd)}
.exportBtn{border-radius:3px;padding:12px 16px 13px;font:600 11.5px/1 Inter,system-ui,sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#141516;
  background:linear-gradient(#ecede9,#cfd1cc);box-shadow:0 1px 0 rgba(255,255,255,.7) inset,0 -3px 0 rgba(0,0,0,.18) inset,0 2px 4px rgba(0,0,0,.7)}
.exportBtn:active:not(:disabled){background:linear-gradient(#cdcfca,#dcddd9);box-shadow:0 2px 4px rgba(0,0,0,.35) inset}
/* a section's fold mark: a minus when open, a plus when folded (was an arrowhead) */
.chev{width:11px;height:11px;border:0;position:relative;transform:none;transition:none;margin-right:2px}
.chev::before,.chev::after{content:"";position:absolute;left:0;top:5px;width:11px;height:1.5px;background:var(--mid);border-radius:1px}
.chev::after{display:none;transform:rotate(90deg)}
section.collapsed .chev{transform:none}
section.collapsed .chev::after{display:block}
/* the footer: small flat keys */
#fbar{gap:6px}
#fbar .fseg{font-size:9.5px;padding:6px 9px 7px;color:#7d8187;background:#18191b;box-shadow:0 1px 0 rgba(255,255,255,.04) inset}
#fbar .fseg.on{color:#e6e8ea;background:#141516;box-shadow:0 2px 3px rgba(0,0,0,.7) inset}
.fseg.err:not(.on)::before{content:"";position:absolute;left:50%;top:-7px;width:14px;height:3px;margin-left:-7px;border-radius:1px;background:#ff5a48;box-shadow:0 0 6px #ff5a48}
</style>""")
# Reset to zero -> Reset, Randomise -> Random (the user)
swap('<button class="resetBtn" id="resetAll">Reset to zero</button><button class="resetBtn" id="randomise">Randomise</button>',
     '<button class="resetBtn" id="resetAll">Reset</button><button class="resetBtn" id="randomise">Random</button>')
# Crop and Zoom get a ? like every other control (the user)
swap('<div class="row" id="cropRow"><span class="k">Zoom</span>',
     '<div class="row" id="cropRow"><span class="kw"><span class="k">Zoom</span><button class="pm hq" id="zoomQ" aria-label="What Zoom does" aria-expanded="false">?</button></span>')
swap("""    $('crops').appendChild(b);
  });""",
     """    $('crops').appendChild(b);
  });
  // a ? for Crop (at the end of its keys) and for Zoom, opening an explanation below, like every other control
  (() => {
    // Crop's ? sits on the heading line, lined up with Zoom's ? (its keys fill the row); outside the heading button, so
    // pressing it never folds the section
    const q = document.createElement('button'); q.className = 'pm hq'; q.id = 'cropQ'; q.textContent = '?';
    const qw = document.createElement('div'); qw.style.cssText = 'position:relative;height:0';
    q.style.cssText = 'position:absolute;right:188px;top:-33px;width:24px;height:24px;font-size:13px';
    qw.appendChild(q); $('crops').before(qw);
    // lined up with Zoom's ? below it
    const place = () => { const z = $('zoomQ').getBoundingClientRect(), w = qw.getBoundingClientRect(); if (z.width && w.width) { q.style.right = 'auto'; q.style.left = (z.left - w.left) + 'px'; } };
    requestAnimationFrame(place); addEventListener('resize', place); addEventListener('load', place);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(place);
    const wire = (btn, label, html, after) => {
      const dr = document.createElement('div'); dr.className = 'hdraw'; dr.hidden = true; dr.innerHTML = html; after.after(dr);
      const shut = () => { dr.hidden = true; btn.textContent = '?'; btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-label', `What ${label} does`); };
      btn.setAttribute('aria-label', `What ${label} does`); btn.setAttribute('aria-expanded', 'false');
      btn.onclick = () => {
        if (!dr.hidden) { shut(); helpOpen = null; return; }
        if (helpOpen) helpOpen();
        dr.hidden = false; btn.textContent = '×'; btn.setAttribute('aria-expanded', 'true'); btn.setAttribute('aria-label', 'Close'); helpOpen = shut;
      };
    };
    wire(q, 'Crop', 'Cuts the picture to a new shape <b>before</b> the effects, so the lines, mask and screen curve fit the new shape and the export comes out that shape. <b>Original</b> keeps the clip as it is. Most TVs were 4:3, so 4:3 looks most like a real set. With a shape chosen, <b>Adjust position</b> lets you drag the picture to choose what is kept.', $('crops'));
    wire($('zoomQ'), 'Zoom', 'Zooms into the picture before the effects: 1.00 is the whole picture, up to 4 times. <b>0</b> goes back to the whole picture. With a zoom or a crop, <b>Adjust position</b> lets you drag to choose what is kept, and pinch or scroll to zoom there too.', $('cropRow'));
  })();""")
# Pro: a two-way Basic / Pro switch
swap('<div id="proRow"><button class="seg" id="proBtn" type="button" aria-pressed="false">Pro</button></div>',
     '<div id="proRow" class="pattern"><button class="seg" id="basicBtn" type="button">Basic</button><button class="seg" id="proBtn" type="button" aria-pressed="false">Pro</button></div>')
swap("sec.classList.toggle('adj-basic', !on); $('proBtn').classList.toggle('on', on); $('proBtn').setAttribute('aria-pressed', String(on));",
     "sec.classList.toggle('adj-basic', !on); $('proBtn').classList.toggle('on', on); $('proBtn').setAttribute('aria-pressed', String(on)); $('basicBtn').classList.toggle('on', !on);")
swap("    $('proBtn').onclick = () => setPro(!$('proBtn').classList.contains('on'));",
     "    $('proBtn').onclick = () => setPro(true); $('basicBtn').onclick = () => setPro(false);")
swap("      <li><b>17 Dec 2026 · Caravaggio: a shadow side</b>.",
     "      <li><b>17 Dec 2026 · Keys</b>. The rounded buttons are gone. Every choice is now a key: the chosen one sits pressed in, with a small green light above it. Pro is a Basic / Pro switch, and the other buttons are keys too. Reset to zero is now <b>Reset</b> and Randomise is <b>Random</b>. Zoom has room to breathe under the crop shapes, and Crop and Zoom each have a ? explaining them. Sections fold with a minus and open with a plus. Nothing else changes.</li>\n"
     "      <li><b>17 Dec 2026 · Caravaggio: a shadow side</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
