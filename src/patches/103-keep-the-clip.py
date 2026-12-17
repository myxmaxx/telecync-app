"""103 · Keep the clip.
The user's log (Android Chrome, 17-18 Dec): fast export often "didn't start: TypeError: network error", then the
real-time fallback recorded an empty file (0x0, 0.0 MB, "The element has no supported sources") or a canvas
"tainted by cross-origin data". That is Chrome on Android no longer letting the page read the picked file: the app kept
only a link to it and read it again at each export, and Android can take that access away (gallery or cloud clips, the
tab paused, a graphics reset). Opening the clip again always fixed it.
- On opening, a clip is copied into the page's own memory (up to deviceMemory x 64 MB: 512 MB on an 8 GB phone; larger
  clips keep the link as before) and both the picture and the fast export read the copy, so the phone can't take it
  away mid-session.
- Before an export the clip is test-read; if it can't be read, or the fast export failed because it couldn't read it,
  the app says so ("open it again") and does not fall back to recording an empty file.

usage: python3 103-keep-the-clip.py in.html out.html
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


# ---- open: copy the clip into memory, then load the copy ----
swap("  let fileName = 'video', objURL = null, srcFile = null;",
     "  let fileName = 'video', objURL = null, srcFile = null, loadTok = 0;\n"
     "  const CANT_READ = 'Could not read the clip any more: the phone has taken away the app’s access to it. Open it again, then export.';")
swap("    if (objURL) URL.revokeObjectURL(objURL);\n"
     "    objURL = URL.createObjectURL(f); srcFile = f;\n"
     "    fileName = f.name.replace(/\\.[^.]+$/, '') || 'video';\n"
     "    video.src = objURL; video.load();\n"
     "    status('Loading…');",
     "    fileName = f.name.replace(/\\.[^.]+$/, '') || 'video';\n"
     "    status('Loading…');\n"
     "    // a copy in the page's own memory: Android can take away access to a picked file part-way through a session\n"
     "    const tok = ++loadTok, cap = (navigator.deviceMemory || 4) * 64 * 1048576;\n"
     "    const go = g => { if (tok !== loadTok) return; if (objURL) URL.revokeObjectURL(objURL); objURL = URL.createObjectURL(g); srcFile = g; video.src = objURL; video.load(); };\n"
     "    if (f.size > cap) { go(f); return; }\n"
     "    f.arrayBuffer().then(b => go(new File([b], f.name, {type: f.type, lastModified: f.lastModified})),\n"
     "      e => { if (tok !== loadTok) return; status('Could not read that clip: the phone didn’t let the app open it. Try opening it again.'); });")

# ---- export: check the clip can still be read; never record an empty file from a lost one ----
swap("    if (!hasVideo || recording) return;\n    if (await wcExport()) return;\n"
     "    TCL.add('export', 'fast export gave up: ' + (wcWhy || 'no reason recorded') + ' · switching to real-time recording');",
     "    if (!hasVideo || recording) return;\n"
     "    let readable = !video.error;\n"
     "    if (srcFile) { try { await srcFile.slice(0, 64).arrayBuffer(); } catch (e) { readable = false; } }\n"
     "    if (!readable) { status(CANT_READ); return; }\n"
     "    if (await wcExport()) return;\n"
     "    if (/network error|NotReadable|NotFound/i.test(wcWhy || '')) { TCL.add('export', 'fast export gave up: ' + wcWhy); status(CANT_READ); return; }\n"
     "    TCL.add('export', 'fast export gave up: ' + (wcWhy || 'no reason recorded') + ' · switching to real-time recording');")

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Caravaggio: cast shadows</b>",
     "      <li><b>18 Dec 2026 · Keep the clip</b>. A clip is now copied into the app when you open it, so the phone can’t "
     "take away access to it part-way through (the cause of fast export’s “network error” and empty real-time "
     "recordings). If a clip can’t be read, the app says so instead of recording an empty file.</li>\n"
     "      <li><b>18 Dec 2026 · Caravaggio: cast shadows</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
