#!/usr/bin/env python3
"""Build the installable app from the CRT Video WIP page.

    python3 build.py wip.html app/

Every change to the WIP page is applied by a named patch below, and each
patch must match exactly once, so a later WIP that moves things around
fails loudly instead of building a broken app.
"""
import json, re, sys, pathlib, hashlib

# ---- The app's name lives here and nowhere else. ----
APP_NAME = "Telecync"
APP_SHORT = "Telecync"
APP_DESC = "CRT, camcorder and film looks for everyday videos and photos. Works offline; nothing leaves your phone."
BG = "#0b0c0a"   # matches --bg in the page


def patch(src, name, old, new, count=1):
    n = src.count(old)
    if n != count:
        sys.exit(f"patch '{name}': expected {count} match(es), found {n}")
    return src.replace(old, new)


def build(wip_path, out_dir):
    src = pathlib.Path(wip_path).read_text(encoding="utf-8")
    out = pathlib.Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    # 1. Drop the claude.ai viewer wrapper around the real document.
    i = src.find("<!DOCTYPE html>")
    if i < 0:
        sys.exit("no inner <!DOCTYPE html> found")
    src = src[i:]
    src = re.sub(r"</html>\s*</body></html>\s*$", "</html>\n", src)

    # 2. Name, manifest, theme colour, icons.
    src = re.sub(r"<title>[^<]*</title>",
                 f"<title>{APP_NAME}</title>\n"
                 f'<meta name="description" content="{APP_DESC}">\n'
                 f'<meta name="theme-color" content="{BG}">\n'
                 '<link rel="manifest" href="manifest.webmanifest">\n'
                 '<link rel="icon" href="icon.svg" type="image/svg+xml">\n'
                 '<link rel="apple-touch-icon" href="icon-192.png">',
                 src, count=1)
    src = patch(src, "brand", '<h1 class="brand">CRT VIDEO</h1>',
                f'<h1 class="brand">{APP_NAME.upper()}</h1>')

    # 3. Open files shared from the Android share menu (the service worker parks them in a cache).
    src = patch(src, "share-receive",
        "  $('file').addEventListener('change', e => { handleFiles(e.target.files); e.target.value = ''; });\n",
        "  $('file').addEventListener('change', e => { handleFiles(e.target.files); e.target.value = ''; });\n"
        "  // app: files sent here from another app's Share menu\n"
        "  if (/[?&]share=/.test(location.search) && 'caches' in window) (async () => {\n"
        "    try {\n"
        "      const c = await caches.open('tc-share'), files = [];\n"
        "      for (const k of await c.keys()) {\n"
        "        const r = await c.match(k), b = await r.blob();\n"
        "        files.push(new File([b], decodeURIComponent(r.headers.get('x-name') || 'shared'), {type: b.type}));\n"
        "        await c.delete(k);\n"
        "      }\n"
        "      history.replaceState(null, '', location.pathname);\n"
        "      if (files.length) handleFiles(files); else status('The shared file did not arrive. Try Load instead.');\n"
        "    } catch (e) { status('Could not open the shared file. Try Load instead.'); }\n"
        "  })();\n")

    # 4. Saving outside claude.ai: Save downloads the file (on Android it lands in Downloads and shows in the
    #    Gallery); a separate Share button sends it to another app.
    src = patch(src, "save-fallback",
        "    if (!downloads) {\n",
        "    if (!downloads) {\n"
        "      const file = new File([resultBlob], name, {type: resultBlob.type || 'application/octet-stream'});\n"
        "      const a = document.createElement('a'); a.href = URL.createObjectURL(file); a.download = name;\n"
        "      document.body.appendChild(a); a.click(); a.remove();\n"
        "      setTimeout(() => URL.revokeObjectURL(a.href), 60000);\n"
        "      closeResult(); status('Saved as ' + name); return;\n")

    src = patch(src, "share-button", '<button id="save">Save file</button>',
        '<button id="save">Save file</button><button id="shareBtn" class="cancel" style="margin-top:0" hidden>Share</button>')
    src = patch(src, "share-handler", "  $('dismiss').onclick = closeResult;\n",
        "  $('dismiss').onclick = closeResult;\n"
        "  // app: Share sends the file to another app (messages, Drive…); Save keeps it on the device\n"
        "  if (navigator.canShare) {\n"
        "    $('shareBtn').hidden = false;\n"
        "    $('shareBtn').onclick = async () => {\n"
        "      if (!resultBlob) return;\n"
        "      const name = `${fileName}_crt.${resultExt}`;\n"
        "      const file = new File([resultBlob], name, {type: resultBlob.type || 'application/octet-stream'});\n"
        "      if (!navigator.canShare({files: [file]})) { $('saveNote').textContent = 'This file can\\'t be shared from here. Use Save instead.'; return; }\n"
        "      try { await navigator.share({files: [file]}); } catch (e) {}\n"
        "    };\n"
        "  }\n")

    # 5. Service worker (offline + share target).
    src = patch(src, "sw-register", "</body>\n</html>",
        "<script>\n"
        "if ('serviceWorker' in navigator && isSecureContext)\n"
        "  addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));\n"
        "</script>\n</body>\n</html>")

    (out / "index.html").write_text(src, encoding="utf-8")

    # 6. Memory's plates (Library of Congress daguerreotypes, src/plates/*.jpg): copied next to the page, which
    #    loads them as plates/<name>.jpg, and kept by the service worker so Memory works offline. If none are there
    #    yet, the app still builds; Memory then waits for them.
    plates = sorted(pathlib.Path(__file__).with_name("plates").glob("*.jpg"))
    if plates:
        (out / "plates").mkdir(exist_ok=True)
        for p in plates:
            (out / "plates" / p.name).write_bytes(p.read_bytes())

    manifest = {
        "id": "./",
        "name": APP_NAME,
        "short_name": APP_SHORT,
        "description": APP_DESC,
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "orientation": "any",
        "background_color": BG,
        "theme_color": BG,
        "categories": ["photo", "video", "entertainment"],
        "icons": [
            {"src": "icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
            {"src": "icon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"},
        ],
        "share_target": {
            "action": "./share-target",
            "method": "POST",
            "enctype": "multipart/form-data",
            "params": {"files": [{"name": "media", "accept": ["video/*", "image/*"]}]},
        },
    }
    (out / "manifest.webmanifest").write_text(json.dumps(manifest, indent=2) + "\n")

    # Cache version follows the content, so every deploy refreshes installed copies.
    h = hashlib.sha256()
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.name != "sw.js":
            h.update(p.read_bytes())
    sw = pathlib.Path(__file__).with_name("sw.template.js").read_text()
    sw = sw.replace("__VERSION__", h.hexdigest()[:12]).replace("__PLATES__", json.dumps(["plates/" + p.name for p in plates]))
    (out / "sw.js").write_text(sw)
    (out / ".nojekyll").write_text("")
    print(f"built {out}/ ({len(src)//1024} KB page, {len(plates)} plates)")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "wip.html",
          sys.argv[2] if len(sys.argv) > 2 else "app")
