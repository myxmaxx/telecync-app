"""018: Crop at the top of the panel; Pattern moves into Adjust > Phosphor.

- Crop is the first decision (the picture is cropped before the effects), so it now comes first. The shape buttons
  and Zoom are always there; Adjust position, Centre and the note appear only while cropping or zoomed in, when
  they do something.
- Pattern (the phosphor mask) only matters for CRT looks, so it leaves the top of the panel and sits at the top of
  the CRT group's Phosphor tab, next to the controls it affects. Presets still set it as before.

Run as: python3 018-crop-top-pattern-in-phosphor.py wip.html wip.html
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global html
    found = html.count(old)
    if found != count:
        raise SystemExit(f'expected {count} match(es), found {found}: {old[:90]!r}')
    html = html.replace(old, new)


def cut_section(label):
    """Remove the panel section with this heading and return its text."""
    global html
    head = f'      <section>\n        <button class="sh" aria-expanded="true"><span class="lbl">{label}</span>'
    if html.count(head) != 1:
        raise SystemExit(f'section {label!r} not found once')
    start = html.index(head)
    end = html.index('      </section>\n', start) + len('      </section>\n')
    text = html[start:end]
    html = html[:start] + html[end:]
    return text


# ---------- panel order ----------
pattern = cut_section('Pattern')
crop = cut_section('Crop')
panel = '    <aside class="panel">\n'
swap(panel, panel + crop)
# the mask chooser and its hidden select wait in a holder; the script moves the buttons into the Phosphor tab
pattern_inner = pattern.split('<i class="chev"></i></button>\n', 1)[1].rsplit('      </section>\n', 1)[0]
swap('    <aside class="panel">\n',
     '    <div id="patHold" hidden>\n' + pattern_inner + '    </div>\n    <aside class="panel">\n')

# ---------- styles ----------
swap('#cropRow{margin-top:8px}',
     '#cropRow{margin-top:8px}\n'
     '.patRow{padding:6px 0 10px}.patRow>.k{display:block;font-size:13px;color:var(--mid);margin-bottom:8px}')

# ---------- Pattern at the top of the Phosphor tab ----------
swap(
    "    ctlBox.appendChild(page);\n  });\n",
    "    ctlBox.appendChild(page);\n  });\n"
    "  // Pattern (the phosphor mask) sits at the top of the Phosphor tab, next to the controls it affects\n"
    "  { const gi = groups.findIndex(g => g[0] === 'Phosphors');\n"
    "    if (gi >= 0) { const r = document.createElement('div'); r.className = 'patRow'; r.innerHTML = '<span class=\"k\">Pattern</span>';\n"
    "      r.appendChild(document.getElementById('pattern')); pages[gi].insertBefore(r, pages[gi].firstChild); } }\n")

# ---------- crop extras only while cropping or zoomed ----------
swap(
    "    $('v_cropZ').value = crop.z.toFixed(2);\n"
    "    [...$('crops').children].forEach(b => b.classList.toggle('on', b.dataset.v === crop.ar));\n  }\n",
    "    $('v_cropZ').value = crop.z.toFixed(2);\n"
    "    [...$('crops').children].forEach(b => b.classList.toggle('on', b.dataset.v === crop.ar));\n"
    "    cropExtras();\n  }\n"
    "  // Adjust position, Centre and the note only show while cropping or zoomed in, when they do something\n"
    "  function cropExtras(){\n"
    "    const show = crop.ar !== '0' || crop.z > 1.0001 || cropAdj;\n"
    "    $('cropAdj').parentElement.hidden = !show; $('cropNote').hidden = !show;\n"
    "  }\n")
swap(
    "  $('v_cropZ').value = crop.z.toFixed(2);\n"
    "  [...$('crops').children].forEach(b => b.classList.toggle('on', b.dataset.v === crop.ar));\n\n",
    "  $('v_cropZ').value = crop.z.toFixed(2);\n"
    "  [...$('crops').children].forEach(b => b.classList.toggle('on', b.dataset.v === crop.ar));\n"
    "  cropExtras();\n\n")

swap("  $('cropAdj').onclick = () => {\n    cropAdj = !cropAdj; ",
     "  $('cropAdj').onclick = () => {\n    cropAdj = !cropAdj; cropExtras(); ")

# ---------- changelog ----------
anchor = "      <li><b>1 Dec 2026 · Sheet edges drift like dunes</b>"
swap(anchor,
     "      <li><b>2 Dec 2026 · Crop first, Pattern in Phosphor</b>. <b>Crop</b> now comes first in the panel, since the "
     "picture is cropped before the effects: the shapes and Zoom are always there, and Adjust position and Centre "
     "appear while cropping or zoomed in. <b>Pattern</b> (the phosphor mask) moves from the top of the panel to the "
     "top of Adjust &gt; Phosphor in the CRT group, next to the controls it affects; presets still set it.</li>\n" + anchor)

open(dst, 'w', encoding='utf-8').write(html)
print('018 applied')
