"""057 · Copy settings: share or back up a look.

- A Copy pill beside Save in My presets copies the look on screen as a short code (TC1: …), with the name typed in
  "Name this look" (or "Shared look"). Only settings that differ from the plain picture go in it.
- Paste a code into "Name this look" and it is added to My presets straight away under its own name (with a number
  added if that name is taken), and the look is applied. Pressing Save with a code in the box does the same.
- If the clipboard can't be written, the code is put in the box, selected, to copy by hand.
- The name box no longer limits typing to 40 characters (a code is longer); names are still cut to 40 on saving.

usage: python3 057-copy-settings.py in.html out.html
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


swap('<input id="pName" placeholder="Name this look" maxlength="40"><button id="pSave">Save</button></div>',
     '<input id="pName" placeholder="Name this look" autocomplete="off" spellcheck="false"><button id="pSave">Save</button><button id="pCopy" type="button">Copy</button></div>')
swap('#pSave{background:none;border:1px solid var(--edge);border-radius:999px;padding:6px 14px;font-size:12px;cursor:pointer}',
     '#pSave,#pCopy{background:none;border:1px solid var(--edge);border-radius:999px;padding:6px 14px;font-size:12px;cursor:pointer}\n#pCopy.done{border-color:var(--osd);color:var(--osd)}')
swap('''  $('pSave').onclick = () => {
    const name = $('pName').value.trim().slice(0, 40);''', '''  // ---------- copy settings: a look as a short code, to share or back up ----------
  const CODE = 'TC1:';
  function lookCode(name){
    const o = {};
    KEYS.forEach(k => { const v = P[k]; if (typeof v === 'number' && isFinite(v) && v !== BASE[k]) o[k] = Math.round(v * 1000) / 1000; });
    const json = JSON.stringify({n: name, s: o});
    return CODE + btoa(unescape(encodeURIComponent(json))).replace(/\\+/g, '-').replace(/\\//g, '_').replace(/=+$/, '');
  }
  function readCode(t){
    t = (t || '').trim().replace(/\\s+/g, '');
    if (t.slice(0, CODE.length).toUpperCase() !== CODE) return null;
    try {
      let b = t.slice(CODE.length).replace(/-/g, '+').replace(/_/g, '/'); while (b.length % 4) b += '=';
      const d = JSON.parse(decodeURIComponent(escape(atob(b))));
      const st = clean(d && d.s);
      let name = String((d && d.n) || 'Shared look').replace(/[\\u0000-\\u001f]/g, '').trim().slice(0, 40) || 'Shared look';
      return {name, st};
    } catch (e) { return false; }
  }
  function importCode(t){
    const r = readCode(t);
    if (r === null) return false;
    if (r === false) { note('That code didn’t work: check it was copied whole.'); return true; }
    let name = r.name, i = 2;
    while (name in mine) name = (r.name.slice(0, 36) + ' ' + i++);
    mine[name] = Object.assign({}, BASE, r.st); delete thumbs['m:' + name]; persist(); renderMine();
    $('pName').value = '';
    const b = [...document.querySelectorAll('#myPresets .mp .n')].find(x => x.textContent === name);
    if (b) b.click();
    note(`Added “${name}” from a code.`);
    return true;
  }
  $('pName').addEventListener('input', () => { if (readCode($('pName').value)) importCode($('pName').value); });
  $('pCopy').onclick = async () => {
    const typed = $('pName').value.trim();
    const name = (typed && !readCode(typed) ? typed : 'Shared look').slice(0, 40);
    const code = lookCode(name);
    let ok = false;
    try { await navigator.clipboard.writeText(code); ok = true; } catch (e) {}
    if (ok) {
      const c = $('pCopy'); c.classList.add('done'); c.textContent = 'Copied'; setTimeout(() => { c.classList.remove('done'); c.textContent = 'Copy'; }, 1500);
      note(`Copied “${name}”. Paste the code into Name this look on another phone to add it.`);
    } else {
      const inp = $('pName'); inp.value = code; inp.focus(); inp.select();
      note('Copy the code in the box by hand.');
    }
  };
  $('pSave').onclick = () => {
    if (importCode($('pName').value)) return;
    const name = $('pName').value.trim().slice(0, 40);''')
swap('      <li><b>7 Dec 2026 · Presets</b>.',
     '      <li><b>7 Dec 2026 · Copy settings</b>. In My presets, <b>Copy</b> copies the look on screen as a short code, named from the box. Paste a code into <b>Name this look</b> on any phone and the look is added to My presets and applied. Handy to share a look or keep a backup.</li>\n      <li><b>7 Dec 2026 · Presets</b>.')
open(dst, 'w', encoding='utf-8').write(s)
