"""090 · Print (2383): Kodak Vision3 250D negative printed on Kodak 2383.
The user asked how DaVinci Resolve makes film images; the core of it is a negative-and-print stage. Mocked on 7040,
6938, 6856 and 7302 beside the Film preset; the user chose 2383 and said go.
The look is baked from spektrafilm (Andrea Volpato), a spectral simulation of film from Kodak's published curves and
dye data: Vision3 250D on 2383, sRGB in and out, as a 17x17x17 table (8-bit; against the 33-cube about half a level
on average). The table is stored below as planar r/g/b deltas, LZMA-compressed (5.8 kB); the patch unpacks it and
writes it into the page as a 289x17 texture. Licence of the table: CC BY-SA 4.0 (the spektrafilm profiles licence,
with its preamble: free to use and share, no resale), credited in the app.
In the main pass, after the film grain (so the grain sits in the film, under the print curve, as in Resolve): the
picture is taken to linear light, set 1.5 stops under the simulator's default by default (phone footage is bright;
Print exposure moves it from 2.5 to 0.5 stops under), and looked up through the table.
Only when the device has at least 9 texture units (the main pass already uses 8); otherwise the control does nothing.
Controls (Film): Print (2383), Print exposure. Off by default; no preset changes yet.
Also fills in Privacy and credits for the pose model (086), missed then.

usage: python3 090-print-2383.py in.html out.html
"""
import base64, hashlib, lzma, sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'expected {count} of: {old[:80]!r}, found {n}')
    s = s.replace(old, new)


# ---- the table: planar deltas along r, g, b, LZMA2 raw ----
BLOB = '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'
d = lzma.decompress(base64.b64decode(BLOB), format=lzma.FORMAT_RAW, filters=[{'id': lzma.FILTER_LZMA2, 'preset': 9 | lzma.PRESET_EXTREME}])
N = 17; NN = N * N * N
v = [[[[0] * 3 for _ in range(N)] for _ in range(N)] for _ in range(N)]   # [b][g][r][c]
for c in range(3):
    pl = d[c * NN:(c + 1) * NN]
    for b in range(N):
        for g in range(N):
            for r in range(N):
                x = pl[(b * N + g) * N + r]
                if r: x += v[b][g][r - 1][c]
                v[b][g][r][c] = x
    for b in range(N):
        for g in range(1, N):
            for r in range(N): v[b][g][r][c] += v[b][g - 1][r][c]
    for b in range(1, N):
        for g in range(N):
            for r in range(N): v[b][g][r][c] += v[b - 1][g][r][c]
tex = bytearray()
for g in range(N):
    for b in range(N):
        for r in range(N):
            tex.extend(x % 256 for x in v[b][g][r])
if hashlib.sha256(bytes(tex)).hexdigest() != '33305b289307bb23090d2aec8fdcf1334e012feb5556e9cbce1e76fb1f644a11':
    raise SystemExit('the 2383 table did not unpack correctly')
TEXB64 = base64.b64encode(bytes(tex)).decode()

# ---- controls ----
swap("      ['rich',     'Rich print',         0, 1,   0.01],\n",
     "      ['rich',     'Rich print',         0, 1,   0.01],\n"
     "      ['prt',      'Print (2383)',       0, 1,   0.01],\n"
     "      ['prte',     'Print exposure',     0, 1,   0.01],\n")
swap("stock:0,rich:0,reds:0,", "stock:0,rich:0,prt:0,prte:.5,reds:0,")
swap("'grain','gsize','stock','rich',", "'grain','gsize','stock','rich','prt','prte',")
swap("'memD','memRes']", "'memD','memRes','prtLut']")
swap('"reds": "',
     '"prt": "Prints the picture on Kodak 2383, the print film most cinema films were shown on, as if it had been shot on Kodak Vision3 250D negative: denser middle tones, inked blacks, gold skin, olive greens, pale cyan skies, highlights that roll off instead of clipping. The grain sits in the film, under the print. <b>Simulated from Kodak\'s published data by spektrafilm.</b>", '
     '"prte": "With Print (2383): how the picture is exposed onto the film. 50 is the designed density; lower prints darker and richer, higher lighter and more open.", '
     '"reds": "')

# ---- the shader: the table after the grain ----
swap("  uniform sampler2D dlTex;", "  uniform sampler2D dlTex;\n  //PRT_D")
swap("      col += g * grain * 0.32 * (0.2 + 3.2 * lg * (1.0 - lg));\n    }\n",
     "      col += g * grain * 0.32 * (0.2 + 3.2 * lg * (1.0 - lg));\n    }\n    //PRT_A\n")
swap("  const UN = ['tvbeat',",
     """  // Print (2383): Vision3 250D on 2383, a 17x17x17 table from spektrafilm (CC BY-SA 4.0), rows g, columns b*17 + r
  const PRT_B64 = '""" + TEXB64 + """';
  const PRT = {ok: false, tex: null};
  const PRT_DECL = `uniform sampler2D prtLut; uniform float prt, prte;
  vec3 prtLook(vec3 c){
    vec3 e = pow(clamp(pow(max(c, 0.0), vec3(2.2)) * exp2(-2.5 + 2.0 * prte), 0.0, 1.0), vec3(1.0 / 2.2)) * 16.0;
    float bz = min(floor(e.b), 15.0), bf = e.b - bz;
    vec2 a = vec2((bz * 17.0 + e.r + 0.5) / 289.0, (e.g + 0.5) / 17.0);
    return mix(texture2D(prtLut, a).rgb, texture2D(prtLut, a + vec2(17.0 / 289.0, 0.0)).rgb, bf);
  }`;
  const PRT_APPLY = `// Print (2383): after the grain, so the grain sits in the film under the print
    if (prt > 0.0) col = mix(col, prtLook(clamp(col, 0.0, 1.0)), prt);`;
  function prtTex(){
    const b = atob(PRT_B64), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i);
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 289, 17, 0, gl.RGB, gl.UNSIGNED_BYTE, a); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return t;
  }
  const UN = ['tvbeat',""")
swap("    prog = mkProg(fs);",
     "    PRT.ok = gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS) >= 9;   // the main pass already uses 8\n"
     "    prog = mkProg(PRT.ok ? fs.replace('//PRT_D', PRT_DECL).replace('//PRT_A', PRT_APPLY) : fs); PRT.tex = PRT.ok ? prtTex() : null;")
swap("    UN.forEach(k => gl.uniform1f(U[k], P[k]));\n",
     "    UN.forEach(k => gl.uniform1f(U[k], P[k]));\n"
     "    if (PRT.tex) { gl.activeTexture(gl.TEXTURE8); gl.bindTexture(gl.TEXTURE_2D, PRT.tex); gl.uniform1i(U.prtLut, 8); gl.activeTexture(gl.TEXTURE0); }\n")
swap("    UN.forEach(k => gl.uniform1f(U[k], +S[k] || 0));\n",
     "    UN.forEach(k => gl.uniform1f(U[k], +S[k] || 0));\n"
     "    if (PRT.tex) { gl.activeTexture(gl.TEXTURE8); gl.bindTexture(gl.TEXTURE_2D, PRT.tex); gl.uniform1i(U.prtLut, 8); gl.activeTexture(gl.TEXTURE0); }\n")

# ---- privacy and credits ----
swap("      <li>Only when you turn on Depth of field: ONNX Runtime Web from jsDelivr, and the Depth Anything V2 Small model (about 30 to 50 MB) from Hugging Face (huggingface.co).</li>\n",
     "      <li>Only when you turn on Depth of field: ONNX Runtime Web from jsDelivr, and the Depth Anything V2 Small model (about 30 to 50 MB) from Hugging Face (huggingface.co).</li>\n"
     "      <li>Only when you use Chronophotography or Photodynamism: MediaPipe Tasks Vision from jsDelivr, and its pose model (about 6 MB) from Google (storage.googleapis.com). This version of MediaPipe sends nothing back.</li>\n")
swap("      <li><b>Fonts</b>: Inter and Inter Tight by Rasmus Andersson, Michroma by Vernon Adams, Share Tech Mono by Carrois Apostrophe, VT323 by Peter Hull.",
     "      <li><b>MediaPipe Tasks Vision</b> and its <b>Pose Landmarker</b> model, copyright © Google. <a href=\"https://www.apache.org/licenses/LICENSE-2.0\" target=\"_blank\" rel=\"noopener\">Apache License 2.0</a>, used unchanged. <a href=\"https://github.com/google-ai-edge/mediapipe\" target=\"_blank\" rel=\"noopener\">Project</a>.</li>\n"
     "      <li><b>Print (2383)</b>: film modeling powered by <b>spektrafilm</b>, by Andrea Volpato. The Vision3 250D and 2383 table is made from its film profiles and shared under <a href=\"https://creativecommons.org/licenses/by-sa/4.0/\" target=\"_blank\" rel=\"noopener\">CC BY-SA 4.0</a> (free to use and share, not for resale). <a href=\"https://github.com/andreavolpato/spektrafilm\" target=\"_blank\" rel=\"noopener\">Project</a>.</li>\n"
     "      <li><b>Fonts</b>: Inter and Inter Tight by Rasmus Andersson, Michroma by Vernon Adams, Share Tech Mono by Carrois Apostrophe, VT323 by Peter Hull.")

swap("      <li><b>17 Dec 2026 · Chronophotography: grain, not scratches</b>.",
     "      <li><b>17 Dec 2026 · Print (2383)</b>. A new Film control: the picture printed on Kodak 2383, the print film most cinema films were shown on, as if shot on Kodak Vision3 250D negative. Denser middle tones, inked blacks, gold skin, olive greens, pale cyan skies and highlights that roll off. The grain sits in the film, under the print. <b>Print exposure</b> sets how dense it prints. Simulated from Kodak's published data by spektrafilm.</li>\n"
     "      <li><b>17 Dec 2026 · Chronophotography: grain, not scratches</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
