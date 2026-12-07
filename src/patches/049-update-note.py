"""049 · "Update ready" note in the installed app.

The user's phone kept showing an old copy of the app after updates, and exports failed in ways already fixed. Now,
in the installed app only (where a service worker controls the page), the page checks for a newer version a few
seconds after it opens, whenever it comes back to the front, and every 30 minutes. It fetches the page fresh from the
network (the service worker, from this update, lets a no-store request through) and compares the newest Changelog
entry with its own. If they differ, a slim bar appears under the header, not over the picture:
"Update ready · tap to reload". Tapping reloads; during an export it waits until the export is done. Each check is
written to the Log. In claude.ai (the WIP) nothing changes.

Goes with a service worker change (src/sw.template.js): page loads now ask the network to revalidate instead of
taking the browser's 10-minute copy, and no-store requests pass straight through.

usage: python3 049-update-note.py in.html out.html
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


swap("\n  <div class=\"layout\">",
     "\n  <button id=\"updBar\" type=\"button\" hidden>Update ready · tap to reload</button>\n  <div class=\"layout\">")
swap("#logBox{margin-top:16px;",
     "#updBar{display:block;width:100%;margin:0 0 10px;padding:9px 12px;border:1px solid var(--osd);border-radius:10px;background:transparent;color:var(--osd);font:inherit;font-size:13px;letter-spacing:.02em;text-align:center;cursor:pointer}\n"
     "#logBox{margin-top:16px;")

swap("  // ---------- Log section ----------",
     """  // ---------- Update check (installed app only: a service worker controls the page) ----------
  (() => {
    if (!('serviceWorker' in navigator) || !navigator.serviceWorker.controller) return;
    const mine = ((document.querySelector('#changelog li b') || {}).textContent || '').trim();
    let ready = false, last = 0;
    async function check(){
      if (ready || Date.now() - last < 60000) return;
      last = Date.now();
      try {
        const r = await fetch('./?check=' + Date.now(), {cache: 'no-store'});
        if (!r.ok) return;
        const m = (await r.text()).match(/<details id="changelog">[\\s\\S]*?<li><b>([^<]*)<\\/b>/);
        const theirs = m ? m[1].replace(/&amp;/g, '&').trim() : '';
        if (theirs && mine && theirs !== mine) { ready = true; $('updBar').hidden = false; TCL.add('update', 'update ready: ' + theirs + ' (this copy: ' + mine + ')'); }
      } catch (e) {}
    }
    $('updBar').onclick = () => {
      if (recording || wcBusy) { $('updBar').textContent = 'Update ready · it will reload when the export is done'; const t = setInterval(() => { if (!recording && !wcBusy) { clearInterval(t); location.reload(); } }, 1000); return; }
      location.reload();
    };
    setTimeout(check, 4000);
    setInterval(check, 30 * 60000);
    document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible') check(); });
  })();
  // ---------- Log section ----------""")

swap("      <li><b>7 Dec 2026 · Privacy and credits</b>",
     "      <li><b>7 Dec 2026 · Update ready</b>. In the installed app, a slim bar under the header says when a newer version is out: tap it to reload. It checks a few seconds after opening, whenever the app comes back to the front, and every half hour. Page loads also now ask for the newest copy instead of one the browser kept for up to ten minutes.</li>\n"
     "      <li><b>7 Dec 2026 · Privacy and credits</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
