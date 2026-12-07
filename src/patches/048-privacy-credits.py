"""048 · Privacy and credits section at the bottom of the app.

- Privacy: clips and photos never leave the device; no accounts, analytics, cookies or adverts. Lists every download
  and where it comes from (GitHub Pages, Google Fonts, jsDelivr, and Hugging Face only with Depth of field on), what is
  kept on the device and how to remove it, and how Send log works. Inside Claude (the WIP), one extra line says that
  Curate and preset sync use the person's Claude account; the app doesn't show it, as neither runs there.
- Credits and licences: Depth Anything V2 Small (Apache 2.0, with its authors and the DINOv2 encoder's notice),
  Mediabunny (MPL-2.0), ONNX Runtime Web (MIT), the five fonts (SIL OFL 1.1), and the CRT shader community whose
  published ideas the screen effects draw on.
- A details section like Changelog and Log, so it costs nothing until opened.

usage: python3 048-privacy-credits.py in.html out.html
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


swap("""    <pre id="logText"></pre>
  </details>
</div>""", """    <pre id="logText"></pre>
  </details>
  <details id="about">
    <summary>Privacy and credits</summary>
    <h3>Privacy</h3>
    <p><b>Your clips and photos never leave your device.</b> Every effect, the depth model and the export run on your phone or computer. There are no accounts, analytics, cookies or adverts.</p>
    <p>What the app downloads, and from where. Like any website, these services see your device’s internet address when it asks them for something:</p>
    <ul>
      <li>The app itself, from GitHub Pages (myxmaxx.github.io).</li>
      <li>Its fonts, from Google Fonts (fonts.googleapis.com and fonts.gstatic.com).</li>
      <li>The export library, Mediabunny, from jsDelivr (cdn.jsdelivr.net).</li>
      <li>Only when you turn on Depth of field: ONNX Runtime Web from jsDelivr, and the Depth Anything V2 Small model (about 30 to 50 MB) from Hugging Face (huggingface.co).</li>
    </ul>
    <p>Each is downloaded once and kept on your device, so the app works offline afterwards.</p>
    <p><b>Kept on your device:</b> your settings, My presets, crop shapes, the Log, and the saved copies of the app, fonts, libraries and depth model. Clearing this site’s data in your browser’s settings removes all of them. Files you share to the app from another app stay on your device too.</p>
    <p><b>The Log</b> stays on your device. <b>Send log</b> opens a new issue on GitHub with it filled in; nothing is sent until you press Submit there, and the issue is posted under your GitHub account where others can see it. It includes your browser, screen, settings and the clip’s size and length, never its name or any picture.</p>
    <p id="aboutClaude" hidden>Opened inside Claude, as here, <b>Curate</b> and keeping My presets in step across devices use your Claude account.</p>
    <h3>Credits and licences</h3>
    <ul>
      <li><b>Depth Anything V2 Small</b>, by Lihe Yang, Bingyi Kang, Zilong Huang, Zhen Zhao, Xiaogang Xu, Jiashi Feng and Hengshuang Zhao (HKU and TikTok). Copyright © 2024 the Depth Anything V2 authors. <a href="https://www.apache.org/licenses/LICENSE-2.0" target="_blank" rel="noopener">Apache License 2.0</a>. Used unchanged, as converted to ONNX by onnx-community. Its image encoder is DINOv2 Small, copyright © Meta Platforms, Inc. and affiliates, also Apache License 2.0. <a href="https://github.com/DepthAnything/Depth-Anything-V2" target="_blank" rel="noopener">Project</a>.</li>
      <li><b>Mediabunny</b>, by Vanilagy. <a href="https://www.mozilla.org/MPL/2.0/" target="_blank" rel="noopener">Mozilla Public License 2.0</a>, used unchanged. <a href="https://github.com/Vanilagy/mediabunny" target="_blank" rel="noopener">Project</a>.</li>
      <li><b>ONNX Runtime Web</b>, copyright © Microsoft Corporation. <a href="https://opensource.org/license/mit" target="_blank" rel="noopener">MIT License</a>. <a href="https://github.com/microsoft/onnxruntime" target="_blank" rel="noopener">Project</a>.</li>
      <li><b>Fonts</b>: Inter and Inter Tight by Rasmus Andersson, Michroma by Vernon Adams, Share Tech Mono by Carrois Apostrophe, VT323 by Peter Hull. All under the <a href="https://openfontlicense.org" target="_blank" rel="noopener">SIL Open Font License 1.1</a>.</li>
      <li><b>Screen and signal effects</b> are written for this app. They draw on ideas shared openly by the CRT shader community, especially guest’s <a href="https://forums.libretro.com/t/new-crt-shader-from-guest-crt-guest-advanced-updates/25444" target="_blank" rel="noopener">crt-guest-advanced</a> and cgwg’s <a href="https://docs.libretro.com/shader/crt_royale/" target="_blank" rel="noopener">crt-royale</a>, and on the published research credited in the Changelog.</li>
    </ul>
  </details>
</div>""")

swap("#logBox{margin-top:16px;",
     "#about{margin-top:16px;padding-top:12px;border-top:1px solid var(--line);font-size:11px;color:var(--dim);line-height:1.6;max-width:720px}\n"
     "#about summary{cursor:pointer;color:var(--mid);font-size:11px}\n"
     "#about h3{font-size:11px;font-weight:500;color:var(--mid);margin:14px 0 4px}\n"
     "#about ul{margin:4px 0 8px;padding-left:16px}\n"
     "#about li{margin-bottom:4px}\n"
     "#about p{margin:4px 0 8px}\n"
     "#about a{color:var(--mid)}\n"
     "#logBox{margin-top:16px;")

# the Claude-only line shows only inside Claude
swap("  // ---------- Log section ----------",
     "  if (window.claude && window.claude.use) $('aboutClaude').hidden = false;\n  // ---------- Log section ----------")

swap("      <li><b>7 Dec 2026 · Log: fast export reason</b>",
     "      <li><b>7 Dec 2026 · Privacy and credits</b>. A new section at the bottom: your clips and photos never leave your device; exactly what the app downloads and from where; what is kept on your device and how to remove it; how Send log works. Credits and licences for the depth model, the export library, ONNX Runtime, the fonts and the CRT shader community.</li>\n"
     "      <li><b>7 Dec 2026 · Log: fast export reason</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
