"""098 · Window keys.
The user wanted the keys (097) to have more in common with the counter, without its green text. Mocked: window keys
(black like the counter, mono labels) and the same with segment lettering on the group keys; the user: keep the same
font, the window should recess like a button, and do away with the ? for Crop and Zoom.
- Every key's face is the counter's black window, standing slightly proud of the panel; the chosen key sinks in (a
  deeper inner shadow, one pixel down) and its label lights warm white with a soft glow. The green light above stays.
  Labels keep 097's font (small caps).
- Actions (Reset, Random, Undo, Adjust position, Centre) and the footer keys use the same window, sinking in while
  pressed. Export / Save stays the wide pale key.
- Crop's and Zoom's ? (097) are removed.
No values, defaults or behaviour change.

usage: python3 098-window-keys.py in.html out.html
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


# ---- the window keys ----
swap("""/* the footer: small flat keys */""",
     """/* window keys (098): the counter's black window, standing slightly proud; the chosen one sinks in and lights */
.seg,.resetBtn,#fbar .fseg{background:#060607;color:#7a7e85;border-radius:4px;
  box-shadow:0 0 0 1px #1d1e21,0 1px 0 1px rgba(255,255,255,.04),0 2px 3px rgba(0,0,0,.75),inset 0 1px 2px rgba(0,0,0,.6);transition:box-shadow .08s,transform .08s}
.seg.on,.resetBtn:active,.resetBtn.on,#fbar .fseg.on,#fbar .fseg:active{background:#040405;color:#f3eee0;transform:translateY(1px);
  text-shadow:0 0 7px rgba(255,238,205,.5),0 0 1px rgba(255,238,205,.85);
  box-shadow:0 0 0 1px #232528,inset 0 3px 6px rgba(0,0,0,.95),inset 0 -1px 0 rgba(255,255,255,.03)}
.resetBtn{color:#8b8f96}
.resetBtn:disabled{opacity:.4;transform:none}
/* the footer: small flat keys */""")
swap("#fbar .fseg{font-size:9.5px;padding:6px 9px 7px;color:#7d8187;background:#18191b;box-shadow:0 1px 0 rgba(255,255,255,.04) inset}\n"
     "#fbar .fseg.on{color:#e6e8ea;background:#141516;box-shadow:0 2px 3px rgba(0,0,0,.7) inset}",
     "#fbar .fseg{font-size:9.5px;padding:6px 9px 7px}")
# 097's key faces are replaced by the window above (its rules come first, so the window's win; these go)
swap(""".seg{border:0;border-radius:3px;padding:8px 11px 9px;font:600 11px/1 Inter,system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#a3a7ae;
  background:linear-gradient(#2b2d31,#1c1d20);box-shadow:0 1px 0 rgba(255,255,255,.08) inset,0 -2px 0 rgba(0,0,0,.4) inset,0 2px 3px rgba(0,0,0,.7);position:relative;justify-content:center;gap:6px}
.seg.on{color:#f2f4f5;background:linear-gradient(#141516,#1d1f21);box-shadow:0 2px 4px rgba(0,0,0,.75) inset}""",
     """.seg{border:0;border-radius:3px;padding:8px 11px 9px;font:600 11px/1 Inter,system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;position:relative;justify-content:center;gap:6px}""")
swap(""".resetBtn{border:0;border-radius:3px;padding:8px 12px 9px;font:600 11px/1 Inter,system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#a3a7ae;position:relative;
  background:#1f2023;box-shadow:0 1px 0 rgba(255,255,255,.05) inset,0 1px 2px rgba(0,0,0,.6)}
.resetBtn:active,.resetBtn.on{color:#f2f4f5;background:#17181a;box-shadow:0 2px 3px rgba(0,0,0,.7) inset}""",
     """.resetBtn{border:0;border-radius:3px;padding:8px 12px 9px;font:600 11px/1 Inter,system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;position:relative}""")

# ---- Crop's and Zoom's ? removed ----
swap('<div class="row" id="cropRow"><span class="kw"><span class="k">Zoom</span><button class="pm hq" id="zoomQ" aria-label="What Zoom does" aria-expanded="false">?</button></span>',
     '<div class="row" id="cropRow"><span class="k">Zoom</span>')
a = s.index("  // a ? for Crop (at the end of its keys) and for Zoom, opening an explanation below, like every other control\n")
b = s.index("  })();\n", a) + len("  })();\n")
if "wire($('zoomQ'), 'Zoom'" not in s[a:b]:
    raise SystemExit('the Crop/Zoom help block was not where expected')
s = s[:a] + s[b:]

swap("      <li><b>17 Dec 2026 · Keys</b>.",
     "      <li><b>17 Dec 2026 · Window keys</b>. The keys now have the counter's black window for a face. They stand slightly proud; the chosen one sinks in and its label lights warm white, with the green light above it as before. The ? for Crop and Zoom are gone.</li>\n"
     "      <li><b>17 Dec 2026 · Keys</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
