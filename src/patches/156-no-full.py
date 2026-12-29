r"""156 · Full is gone (the user, 30 Dec 2026, just after 155 went live: "I'd cut full"). The key, the full screen view and its way out all go.
One script for both apps: after 155 in the live app, after 154 in the new design. usage: 156-no-full.py in.html out.html"""
import sys, re
s = open(sys.argv[1], encoding='utf-8').read(); new = 'id="adjK"' in s
def swap(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
def cut(a, b):   # from a up to b, which stays
    global s
    assert s.count(a) == 1, (s.count(a), a[:100]); i = s.index(a); s = s[:i] + s[s.index(b, i):]
if new:
    i = s.index('<button class="ck lt" id="fs">'); s = s[:i] + s[s.index('</button>', i) + 9:]
    swap(" && !document.fullscreenElement && !stage.classList.contains('max')", '')
    swap(".panel>.deck .ck{height:42px;font-size:9.5px;letter-spacing:.03em;flex-direction:row;gap:7px}.panel>.deck svg{width:16px;height:10px}", ".panel>.deck .ck{height:42px;font-size:10.5px;letter-spacing:.04em;flex-direction:row;gap:10px}.panel>.deck svg{width:18px;height:11px}")
    swap(" <b>Adjust</b> sits beside Load, Sound and Full.</li>", " <b>Adjust</b> sits beside Load and Sound.</li>")
else:
    swap('        <button class="key" id="fs"><b></b><span>Full</span></button>\n', '')
    cut('#fs b::before{', '.row .k{cursor'); swap('#fs{order:1}', '')
    if 'placeSplit' in s: swap("  document.addEventListener('fullscreenchange', () => setTimeout(placeSplit, 50));\n", '')   # 158 takes Split out itself
swap('        <button class="fsx" id="fsx" aria-label="Exit full screen">&#10005;</button>\n', '')
i = s.index('.fsx{display:none'); j = s.index('.stage:fullscreen{border:0', i); s = s[:i] + s[s.index('\n', j) + 1:]
cut('  // fullscreen, with an in-page fallback where the browser refuses\n', '\n  // ---------- Audio routing')
assert not re.search(r"fsx|exitFs|\$\('fs'\)|fullscreen", s), re.findall(r".{30}(?:fsx|exitFs|\$\('fs'\)|fullscreen).{30}", s)
i = s.index('<details id="changelog">'); j = s.index('      <li><b>', i)
s = s[:j] + "      <li><b>30 Dec 2026 · Full is gone</b>. The key that filled the screen with the picture has been taken out.</li>\n" + s[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(s)
