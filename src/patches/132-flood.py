"""132 · Flood: a new Film preset (from the user's ref 7529, mocked on 7518: liquid-flood.mp4, flood-rising.mp4).
The room's light hangs in blue curtains, an orange flood climbs from the bottom of each shot and surges with the music,
and clothes turn to liquid metal, never skin, face or hair. Controls: Flood (how high: 60 = just under the shoulders,
above that it goes over the head), Metal, Sound. Clothes, skin, hair and face come from MediaPipe's selfie multiclass
segmenter (16 MB), with the small selfie segmenter (0.25 MB) filling in where glare hides somebody. (The pose model found
her in only 25 of 102 frames of the profile shot.)

usage: python3 132-flood.py in.html out.html   (after 131)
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


# controls, preset, help
swap("      ['aut',      'Autochrome',         0, 1,   0.01],\n",
     "      ['flo',      'Flood look',         0, 1,   0.01],\n      ['flh',      'Flood',              0, 1,   0.01],\n"
     "      ['flm',      'Metal',              0, 1,   0.01],\n      ['fls',      'Sound',              0, 1,   0.01],\n"
     "      ['aut',      'Autochrome',         0, 1,   0.01],\n")
swap("chrl:0,chrt:.5,", "chrl:0,chrt:.5,flo:0,flh:.6,flm:1,fls:.5,")
swap("    'Autochrome':  {aut:.7,autg:.5},\n", "    'Flood':       {flo:1,flh:.6,flm:1,fls:.5},\n    'Autochrome':  {aut:.7,autg:.5},\n")
swap("'Chronophotography', 'Autochrome'],", "'Chronophotography', 'Flood', 'Autochrome'],")
swap('"chrt": "With Chronophotography:',
     '"flo": "The whole Flood look: the room\\u2019s light hangs in blue curtains, an orange flood climbs from the bottom of every shot and drops again at a cut, and clothes turn to liquid metal. <b>Faces, hair and skin are never turned to metal. Best with one person, seen from the waist up or further away. Tells clothes from skin and hair with a small model of its own (about 17 MB the first time, then offline, on your device).</b>", '
     '"flh": "With Flood: how high the orange climbs. <b>At 60 it stops just under the shoulders; above that it goes over the head, and at 100 it swallows the picture.</b>", '
     '"flm": "With Flood: how much of the clothing turns to liquid metal. At 0 the clothes stay cloth, sunk in the blue dark.", '
     '"fls": "With Flood: how strongly the music pushes the flood up. Bass counts most. At 0 it rises by itself.", '
     '"chrt": "With Chronophotography:')
swap("      <li>Only when you use Chronophotography:",
     "      <li>Only when you use Flood: the same MediaPipe, and two models (about 17 MB together) from Google (storage.googleapis.com), to tell clothes from skin and hair.</li>\n      <li>Only when you use Chronophotography:")

# shaders (before the Autochrome ones)
swap("  // Autochrome. First the slow plate:", r'''  // Flood. Everything is measured in the picture's own directions: q runs right and down, u1 is one 720th of the short
  // side. seg: r a person, g clothes, b bare skin, a head (hair and face)
  const flHead = `
  precision highp float;
  varying vec2 uv;
  uniform vec2 u1, ins;
  uniform float asp;
  float ss(float a, float b, float x){ float t = clamp((x - a) / (b - a), 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }
  float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
  vec2 C(vec2 q){ return clamp(q, ins, 1.0 - ins); }
  vec4 soft(sampler2D s, vec2 q, float r){ vec2 o = u1 * r; return (2.0 * texture2D(s, C(q)) + texture2D(s, C(q + o)) + texture2D(s, C(q - o)) + texture2D(s, C(q + vec2(o.x, -o.y))) + texture2D(s, C(q + vec2(-o.x, o.y)))) / 6.0; }
  float person(sampler2D s, vec2 q, float have){ return have < 0.5 ? 0.0 : ss(0.32, 0.68, soft(s, q, 2.5).r); }
  `;
  // small copy: r the picture's light, evened (N), g the people, b its warm light
  const fsFlA = flHead + `
  uniform sampler2D src, dep; uniform float hasDep; uniform vec4 lv;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y), o = u1 * 1.5; vec3 c = vec3(0.0);
    c += texture2D(src, C(q + o)).rgb + texture2D(src, C(q - o)).rgb + texture2D(src, C(q + vec2(o.x, -o.y))).rgb + texture2D(src, C(q + vec2(-o.x, o.y))).rgb; c *= 0.25;
    float N = clamp((dot(c, vec3(0.299, 0.587, 0.114)) - lv.x) / max(0.12, lv.y - lv.x), 0.0, 1.1);
    gl_FragColor = vec4(N / 1.1, person(dep, q, hasDep), clamp((c.r - c.b) * 1.6, 0.0, 1.0) * clamp(N * 1.2, 0.0, 1.0), 1.0); }`;
  // the room's light let down like curtains: smeared from top to bottom, the people left out. r curtains, g the people
  // softened, b warm light softened
  const fsFlV = flHead + `
  uniform sampler2D a;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y); float r1 = 0.0, c1 = 0.0, r2 = 0.0, c2 = 0.0, p = 0.0, wp = 0.0, w = 0.0, ww = 0.0, t1 = 0.0, t2 = 0.0, j = (hash(gl_FragCoord.xy) - 0.5) * 0.028;
    for (int i = -16; i <= 16; i++) { float y = float(i) * 0.03, Y = q.y + y + j; if (Y < 0.0) Y = -Y; if (Y > 1.0) Y = 2.0 - Y; vec4 s = texture2D(a, vec2(q.x, Y)); float g = exp(-y * y / 0.0648), h = exp(-y * y / 0.0288);
      r1 += g * s.r * 1.1 * (1.0 - s.g); c1 += g * (1.0 - s.g); t1 += g; w += h * s.b * (1.0 - 0.7 * s.g); ww += h; }
    for (int i = -12; i <= 12; i++) { float y = float(i) * 0.014, Y = q.y + y; if (Y < 0.0) Y = -Y; if (Y > 1.0) Y = 2.0 - Y; vec4 s = texture2D(a, vec2(q.x, Y)); float g = exp(-y * y / 0.0098), h = exp(-y * y / 0.0044);
      r2 += g * s.r * 1.1 * (1.0 - s.g); c2 += g * (1.0 - s.g); t2 += g; p += h * s.g; wp += h; }
    gl_FragColor = vec4(0.65 * (r1 / t1) / (c1 / t1 + 0.12) + 0.35 * (r2 / t2) / (c2 / t2 + 0.12), p / wp, w / ww, 1.0); }`;
  // their contrast drawn out across the picture
  const fsFlH = flHead + `
  uniform sampler2D a;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y); float m = 0.0, c = 0.0, tc = 0.0, p = 0.0, w = 0.0, tp = 0.0;
    for (int i = 0; i < 24; i++) m += texture2D(a, vec2((float(i) + 0.5) / 24.0, q.y)).r; m /= 24.0;
    for (int i = -3; i <= 3; i++) { float x = float(i), g = exp(-x * x / 4.5); c += g * texture2D(a, q + vec2(x * 4.0 * u1.x, 0.0)).r; tc += g; }
    for (int i = -6; i <= 6; i++) { float x = float(i), g = exp(-x * x / 12.0); vec4 s = texture2D(a, q + vec2(x * 11.0 * u1.x, 0.0)); p += g * s.g; w += g * s.b; tp += g; }
    c /= tc; gl_FragColor = vec4(clamp(0.40 + (c - m) * 2.3 + (m - 0.45) * 0.35, 0.0, 1.1) / 1.1, p / tp, w / tp, 1.0); }`;
  // one line: how the flood's surface answers the light above it (r) and the bodies in it (g)
  const fsFlL = flHead + `
  uniform sampler2D a;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y); float c = 0.0, p = 0.0;
    for (int i = 0; i < 12; i++) for (int k = -2; k <= 2; k++) { vec2 o = vec2(q.x + float(k) * 16.0 * u1.x, 0.0); c += texture2D(a, vec2(o.x, (float(i) + 0.5) / 12.0)).r * 1.1; p += texture2D(a, vec2(o.x, 0.62 + 0.18 * (float(i) + 0.5) / 12.0)).g; }
    gl_FragColor = vec4(c / 60.0, p / 60.0, 0.0, 1.0); }`;
  // the clothes: r their own light (square root, to keep the darks), g cloth, b bare skin
  const fsFlC = flHead + `
  uniform sampler2D a, dep; uniform vec4 lv;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y); float h = 0.0, t = 0.0, g1 = 1.0, sk = 0.0;
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { vec2 o = vec2(float(x), float(y)); float g = exp(-dot(o, o) / 4.0); h += g * texture2D(a, q + o * 6.0 * u1).r * 1.1; t += g; vec4 s = texture2D(dep, C(q + o * 2.5 * u1)); g1 = min(g1, s.g); sk = max(sk, max(s.b, s.a)); }
    float her = clamp((h / t - lv.z) / max(0.10, lv.w - lv.z), 0.0, 1.15); vec4 s = texture2D(dep, C(q));
    gl_FragColor = vec4(sqrt(her / 1.15) + (hash(gl_FragCoord.xy) - 0.5) / 255.0, ss(0.25, 0.60, g1) * (1.0 - ss(0.35, 0.65, sk)), ss(0.3, 0.7, s.b), 1.0); }`;
  // the clothes' own middle tone and spread, over a wide patch
  const fsFlM = flHead + `
  uniform sampler2D a;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y); float m = 0.0, v = 0.0, t = 0.0;
    for (int y = -4; y <= 4; y++) for (int x = -4; x <= 4; x++) { vec2 o = vec2(float(x), float(y)); vec4 s = texture2D(a, q + o * 24.0 * u1); float g = exp(-dot(o, o) / 7.0) * s.g; m += g * s.r; v += g * s.r * s.r; t += g; }
    m /= t + 1e-3; v = sqrt(max(v / (t + 1e-3) - m * m, 0.0)); gl_FragColor = vec4(m, min(1.0, v * 4.0), 1.0, 1.0); }`;
  // the folds, evened out so black leather speaks as loudly as denim
  const fsFlZ0 = flHead + `
  uniform sampler2D a, b;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y); vec4 s = texture2D(a, q), m = texture2D(b, q); float x = 0.8 * (s.r - m.r) / (m.g * 0.25 + 0.022), e = exp(-2.0 * x); gl_FragColor = vec4(0.5 + 0.5 * (1.0 - e) / (1.0 + e), s.g, s.b, 1.0); }`;
  // which way the folds run (twice the angle, so opposite directions agree)
  const fsFlT = flHead + `
  uniform sampler2D a;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y), J = vec2(0.0); float E = 1e-4;
    for (int y = -2; y <= 2; y++) for (int x = -2; x <= 2; x++) { vec2 o = vec2(float(x), float(y)), p = q + o * 16.0 * u1; float g = exp(-dot(o, o) / 3.8);
      float gx = texture2D(a, p + vec2(5.0 * u1.x, 0.0)).r - texture2D(a, p - vec2(5.0 * u1.x, 0.0)).r, gy = texture2D(a, p + vec2(0.0, 5.0 * u1.y)).r - texture2D(a, p - vec2(0.0, 5.0 * u1.y)).r;
      J += g * vec2(gx * gx - gy * gy, 2.0 * gx * gy); E += g * (gx * gx + gy * gy); }
    gl_FragColor = vec4(0.5 + 0.5 * J / E, 0.0, 1.0); }`;
  // the metal's surface (r), run along the folds so it pools and streams, carried and stretched by the movement; g cloth, b skin
  const fsFlS = flHead + `
  uniform sampler2D a, b, st; uniform float keep, dt; uniform vec2 vel;
  void main(){ vec2 q = vec2(uv.x, 1.0 - uv.y), j = texture2D(b, q).rg * 2.0 - 1.0; float th = 0.5 * atan(j.y, j.x + 1e-5) + 1.5708; vec2 e = vec2(cos(th), sin(th)) * u1; float z = 0.0, t = 1e-3;
    for (int i = -12; i <= 12; i++) { float x = float(i), g = exp(-x * x / 50.0); for (int k = -1; k <= 1; k++) { vec4 s = texture2D(a, q + e * x * 4.0 + vec2(-e.y / u1.y * u1.x, e.x / u1.x * u1.y) * float(k) * 4.0); float w = g * (k == 0 ? 1.0 : 0.6) * (0.02 + s.g); z += w * (s.r * 2.0 - 1.0); t += w; } }
    z = clamp(z / t * 1.6, -1.4, 1.4); vec4 n = texture2D(a, q); vec3 o = vec3(0.5 + z / 2.8, n.g, n.b);
    if (keep > 0.0) { vec2 v = vel, p = q - v * dt;
      float old = (texture2D(st, p).r + 0.8 * texture2D(st, p - v * 0.02).r + 0.6 * texture2D(st, p - v * 0.05).r) / 2.4; o.r = mix(o.r, old, keep); o.gb = mix(o.gb, texture2D(st, p).gb, keep * 0.7); }
    gl_FragColor = vec4(o.r + (hash(gl_FragCoord.xy + q) - 0.5) / 255.0, o.gb, 1.0); }`;
  // the print
  const fsFl = flHead + `
  uniform sampler2D src, dep, cu, ln, mt; uniform float hasDep, amt, t, rise, top, sub, beat, metal, fr; uniform vec4 lv; uniform vec2 ms, ce;
  vec3 st(vec3 c, float r, float g, float b, float a, float z, float v){ return mix(c, vec3(r, g, b) / 255.0, clamp((v - a) / (z - a), 0.0, 1.0)); }
  // colours measured from the reference: navy to steel blue to pale rose, and the flood's edge from blue through olive to orange
  vec3 ramp(float v){ vec3 c = vec3(12.0, 11.0, 20.0) / 255.0; c = st(c, 23.0, 22.0, 36.0, 0.0, 0.10, v); c = st(c, 31.0, 33.0, 49.0, 0.10, 0.24, v); c = st(c, 44.0, 56.0, 80.0, 0.24, 0.38, v); c = st(c, 66.0, 98.0, 124.0, 0.38, 0.50, v); c = st(c, 92.0, 126.0, 146.0, 0.50, 0.62, v); c = st(c, 140.0, 150.0, 160.0, 0.62, 0.74, v); c = st(c, 186.0, 176.0, 178.0, 0.74, 0.86, v); return st(c, 214.0, 200.0, 198.0, 0.86, 1.0, v); }
  vec3 heat(float v){ vec3 c = vec3(44.0, 56.0, 80.0) / 255.0; c = st(c, 86.0, 110.0, 128.0, 0.0, 0.22, v); c = st(c, 122.0, 122.0, 70.0, 0.22, 0.42, v); c = st(c, 186.0, 128.0, 24.0, 0.42, 0.60, v); c = st(c, 208.0, 112.0, 8.0, 0.60, 0.78, v); return st(c, 198.0, 92.0, 10.0, 0.78, 1.0, v); }
  float nz(vec2 p){ return 0.6 * (sin(p.x * 1.7 + 1.5 * sin(p.y * 1.3)) + sin(p.y * 1.9 + p.x * 0.8 + 1.7) + sin(p.y * 0.9 - p.x * 1.3 + 4.0)); }
  // smooth between the small copy's points, so the metal's lines don't show its squares
  vec4 cub(sampler2D s, vec2 q){ vec2 p = q * ms - 0.5, f = fract(p), i = p - f; vec2 w0 = (1.0 - f) * (1.0 - f) * (1.0 - f) / 6.0, w1 = (4.0 - 6.0 * f * f + 3.0 * f * f * f) / 6.0, w3 = f * f * f / 6.0, w2 = 1.0 - w0 - w1 - w3, g0 = w0 + w1, g1 = w2 + w3, h0 = (i - 0.5 + w1 / g0) / ms, h1 = (i + 1.5 + w3 / g1) / ms;
    return g0.y * (g0.x * texture2D(s, vec2(h0.x, h0.y)) + g1.x * texture2D(s, vec2(h1.x, h0.y))) + g1.y * (g0.x * texture2D(s, vec2(h0.x, h1.y)) + g1.x * texture2D(s, vec2(h1.x, h1.y))); }
  float wrap(float a){ return mod(a + 3.14159, 6.28318) - 3.14159; }
  void main(){
    vec2 q = vec2(uv.x, 1.0 - uv.y); vec3 pic = texture2D(src, C(q)).rgb;
    float P = person(dep, q, hasDep), N = clamp((dot(pic, vec3(0.299, 0.587, 0.114)) - lv.x) / max(0.12, lv.y - lv.x), 0.0, 1.1);
    // curtains, swaying slowly
    vec4 cs = texture2D(cu, q), cw = texture2D(cu, vec2(q.x + 26.0 * u1.x * nz(vec2(q.x * 4.0, q.y * 3.2 + t * 0.055)), q.y));
    float v = cw.r * 1.1 * (1.0 - 0.80 * ss(0.05, 0.8, cs.g));
    // the person sunk in the dark, kept as filmed, only dim
    float her = clamp((N - lv.z) / max(0.10, lv.w - lv.z), 0.0, 1.15); v = mix(v, 0.045 + 0.42 * pow(her, 1.15), P);
    // liquid metal: the folds mirror a bright room that drifts past
    vec4 m = cub(mt, q); float face = hasDep > 0.5 ? ss(0.2, 0.7, soft(dep, q, 5.0).a) : 0.0, wm = clamp(ss(0.25, 0.75, m.g) * 1.05, 0.0, 1.0) * metal * P, z = (m.r - 0.5) * 2.8, gy = ((texture2D(mt, q + vec2(0.0, 9.0 * u1.y)).r - texture2D(mt, q - vec2(0.0, 9.0 * u1.y)).r)) * 9.0; gy = clamp(gy, -1.0, 1.0);
    vec2 u = (q - ce) / u1 / 360.0; float slow = 0.55 * sin(1.9 * u.x + 1.3 * sin(1.4 * u.y + 0.5 * t) + 0.35 * t) + 0.45 * sin(2.3 * u.y - 1.1 * u.x - 0.4 * t);
    float ph = 6.28318 * (0.78 * z + 0.50 * slow + 0.10 * u.x * u.x + 0.06 * t), lit = ss(-0.35, 0.55, 0.6 * z + 0.54 * slow + 0.25), ch = pow(ss(0.42, 1.0, 0.5 + 0.5 * cos(ph)), 1.25) * (0.25 + 0.75 * lit);
    float e1 = wrap(ph - 1.22) / 0.36, e2 = wrap(ph + 1.35) / 0.22, fg = (exp(-e1 * e1) + 0.35 * exp(-e2 * e2)) * lit;
    v = mix(v, 0.03 + 0.97 * ch, wm); vec3 o = ramp(clamp(v, 0.0, 1.0)); o = mix(o, vec3(222.0, 132.0, 34.0) / 255.0, clamp(wm * fg * 0.92, 0.0, 1.0));
    // the flood: higher under light, lower round a dark body; its surface moves, more so with the music
    vec4 l = texture2D(ln, vec2(q.x, 0.5)); float X = q.x * min(asp, 1.8) / 0.5625;
    float lev = top - 0.13 * (l.r - 0.4) * rise + 0.09 * l.g * rise * (1.0 - sub) + (0.012 * sin(5.1 * X + 2.3 * t) + 0.008 * sin(9.6 * X - 3.1 * t + 1.0) + 0.005 * sin(17.0 * X + 4.7 * t)) * (0.6 + 2.2 * beat) + 0.018 * nz(vec2(X * 2.8, t * 0.12 + 7.0));
    float dp = q.y - lev, h = ss(-0.085, 0.13, dp); h = clamp(h + 0.55 * rise * ss(0.45, 0.9, cs.b) * (1.0 - P) * ss(-0.42, -0.05, dp), 0.0, 1.0);
    float bare = m.b * P * (1.0 - face), over = (1.0 - 0.97 * wm) * (1.0 - 0.55 * P * (1.0 - ss(0.0, 0.22, dp)) * (1.0 - sub)) * (1.0 - face * (1.0 - 0.8 * sub)) * (1.0 - 0.88 * bare * (1.0 - 0.7 * sub));
    // its light from below: caught by the metal, faint on the dark above the surface, warm on bare skin
    float up = exp(-max(-dp, 0.0) / 0.16) * rise * (1.0 + 0.5 * beat), k = clamp(wm * (0.25 + 0.75 * ss(-0.25, 0.6, -gy)) * up * 1.25, 0.0, 1.0) * ss(0.10, 0.55, v);
    o = mix(o, vec3(1.0, 0.588, 0.118) * clamp(0.35 + 0.9 * v, 0.0, 1.1), k); o += vec3(0.30, 0.12, 0.01) * up * (1.0 - wm) * (1.0 - face) * 0.35 * exp(-max(-dp, 0.0) / 0.10);
    float hk = ss(0.0, 0.16, h) * clamp(over, 0.0, 1.0); o = mix(o, heat(h), hk);
    o = mix(o, vec3(0.843, 0.463, 0.157) * (0.35 + 0.9 * v), clamp(bare, 0.0, 1.0) * ss(-0.12, 0.10, dp) * 0.42 * rise * (1.0 - hk));
    // printed on soft cloth: fine grain, stronger in the darks
    vec2 g = gl_FragCoord.xy + vec2(fr * 7.13, fr * 3.71); float gr = hash(g) + hash(g + 17.3) + hash(g * 1.13 + 5.1) + hash(g + 41.7) - 2.0; o += gr * 1.73 * (0.036 - 0.012 * clamp(dot(o, vec3(0.467)), 0.0, 1.0));
    gl_FragColor = vec4(mix(pic, clamp(o, 0.0, 1.0), amt), 1.0); }`;
  // Autochrome. First the slow plate:''')

# programs, made when first needed (nine small ones), dropped after a graphics reset
swap("progAuT = mkProg(fsAuT);", "FL.pr = null; FL.fb = null; FL.t = -1; FL.met = false; CLO.tex = null; CLO.have = false; CLO.st = null; CLO.want = true; progAuT = mkProg(fsAuT);")
swap("  let progAuT = null, progAut = null,", r'''  // Flood: its programs, small pictures, people and sound
  var FL = {pr: null, fb: null, cur: 0, w: 0, h: 0, t: -1, t0: -99, n: -1, lv: [0.03, 0.9, 0.05, 0.9], have: false, body: null, vel: [0, 0], top: null, ce: null, fr: 0, mn: 0, pk: 0.02, b: 0, bt: -1, buf: null, arr: null};
  function flProgs(){
    FL.pr = {};
    Object.entries({A: fsFlA, V: fsFlV, H: fsFlH, L: fsFlL, C: fsFlC, M: fsFlM, Z: fsFlZ0, T: fsFlT, S: fsFlS, F: fsFl}).forEach(([k, f]) => {
      const p = mkProg(f), l = gl.getAttribLocation(p, 'p'), u = {}; gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
      for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i).name; u[a.replace('[0]', '')] = gl.getUniformLocation(p, a); }
      FL.pr[k] = {p, u};
    });
  }
  // the two models: which points are clothes, bare skin, hair and face; and who is a person at all
  const SG_URL = 'https://storage.googleapis.com/mediapipe-models/image_segmenter/';
  var CLO = {a: null, b: null, ready: false, loading: null, failed: false, c: document.createElement('canvas'), x: null, tex: null, have: false, dirty: false, fresh: false, want: true, lt: 0, cost: 60, n: 0, st: null, w: 0, h: 0, rt: -1};
  CLO.x = CLO.c.getContext('2d', {willReadFrequently: true});
  function sgLoad(){
    if (CLO.loading) return CLO.loading;
    CLO.failed = false;
    CLO.loading = (async () => {
      try {
        status('Getting the clothes model ready\u2026');
        const V = await import(MPV_URL + 'vision_bundle.mjs'), fs = await V.FilesetResolver.forVisionTasks(MPV_URL + 'wasm');
        const mk = async (u, l) => V.ImageSegmenter.createFromOptions(fs, {baseOptions: {modelAssetBuffer: new Uint8Array(await daFetch(SG_URL + u, l)), delegate: 'CPU'}, runningMode: 'IMAGE', outputConfidenceMasks: true, outputCategoryMask: false});
        CLO.a = await mk('selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite', 'Downloading the clothes model');
        try { CLO.b = await mk('selfie_segmenter/float16/latest/selfie_segmenter.tflite', 'Downloading the clothes model'); } catch (e) { CLO.b = null; }
        CLO.ready = true; status('Clothes model ready'); CLO.dirty = true;
      } catch (e) { CLO.failed = true; CLO.loading = null; CLO.retry = performance.now() + 15000; status('The clothes model could not start: ' + (e && e.message ? e.message : e)); TCL.add('flood', 'load failed: ' + (e && e.message || e)); }
    })();
    return CLO.loading;
  }
  function sgRun(img, t, fresh){
    if (!CLO.ready) return;
    const t1 = performance.now();
    try {
      const iw = img.displayWidth || img.videoWidth || img.naturalWidth || img.width, ih = img.displayHeight || img.videoHeight || img.naturalHeight || img.height; if (!iw || !ih) return;
      const a = iw / ih, W = a >= 1 ? 256 : Math.max(32, Math.round(256 * a)), H = a >= 1 ? Math.max(32, Math.round(256 / a)) : 256;
      if (CLO.c.width !== W || CLO.c.height !== H) { CLO.c.width = W; CLO.c.height = H; }
      CLO.x.drawImage(img, 0, 0, W, H);
      try {   // a cut since the last run? then nothing carries over
        if (!CLO.tx) CLO.tx = Object.assign(document.createElement('canvas'), {width: 16, height: 12}).getContext('2d', {willReadFrequently: true});
        CLO.tx.drawImage(CLO.c, 0, 0, 16, 12); const d = CLO.tx.getImageData(0, 0, 16, 12).data; let e = 0; if (CLO.th) for (let i = 0; i < 768; i += 4) e += Math.abs((d[i] - CLO.th[i]) * 0.299 + (d[i + 1] - CLO.th[i + 1]) * 0.587 + (d[i + 2] - CLO.th[i + 2]) * 0.114); if (!CLO.th || e / 192 / 255 > 0.13) fresh = true; CLO.th = d;
      } catch (e) {}
      let w = 0, h = 0, M = null, G = null;
      CLO.a.segment(CLO.c, r => { const m = r.confidenceMasks || []; if (m.length > 4) { w = m[0].width; h = m[0].height; M = m.slice(0, 6).map(k => Float32Array.from(k.getAsFloat32Array())); } });
      if (!M) return;
      if (CLO.b) CLO.b.segment(CLO.c, r => { const m = r.confidenceMasks || [], k = m[m.length - 1]; if (k && k.width === w && k.height === h) G = Float32Array.from(k.getAsFloat32Array()); });
      const n = w * h, same = CLO.st && CLO.w === w && CLO.h === h && !fresh && t >= CLO.rt && t - CLO.rt < 0.6, k = same ? 1 - Math.exp(-Math.max(0.008, t - CLO.rt) / 0.06) : 1, st = same ? CLO.st : new Float32Array(n * 4);
      // the shoulders: where the clothes first come near their full width
      let mxw = 0; const row = new Float32Array(h); for (let y = 0; y < h; y++) { let c = 0; for (let x = 0; x < w; x++) if (M[4][y * w + x] > 0.5) c++; row[y] = c / w; mxw = Math.max(mxw, row[y]); }
      let sy = -1; if (mxw > 0.08) for (let y = 0; y < h; y++) if (row[y] >= 0.7 * mxw) { sy = y / h; break; }
      // in a glare the model can take a whole jacket for hair for a moment: when clothes shrink and hair grows by as much,
      // keep the clothes of a moment ago (a second and a half at most)
      let ca = 0, ha = 0; for (let i = 0; i < n; i++) { if (M[4][i] > 0.5) ca++; if (M[1][i] > 0.5) ha++; } ca /= n; ha /= n;
      const slip = same && CLO.ca > 0.03 && ca < 0.85 * CLO.ca && ha - CLO.ha > 0.35 * (CLO.ca - ca) && ha > CLO.ha * 1.5 + 0.004 && t - CLO.ok < 1.5;
      if (!slip) { const q = same ? 0.3 : 1; CLO.ca = q === 1 ? ca : CLO.ca + (ca - CLO.ca) * q; CLO.ha = q === 1 ? ha : CLO.ha + (ha - CLO.ha) * q; CLO.ok = t; if (same && CLO.sy >= 0 && sy >= 0) sy = CLO.sy + (sy - CLO.sy) * 0.4; CLO.sy = sy; } else sy = CLO.sy;
      for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x, bg = M[0][i], g = G ? G[i] : 0, p = Math.max(1 - bg, g), sk = M[2][i], hd = Math.min(1, M[1][i] + M[3][i]);
        // below the shoulders, a part of the person the first model lost in the dark is clothes
        const lost = sy >= 0 && y / h > sy + 0.06 ? Math.min(g, bg) : 0, v = [p, Math.min(1, M[4][i] + lost), sk, hd];
        for (let c = 0; c < 4; c++) { const j = i * 4 + c; if (slip && (c === 1 || c === 3) && sk < 0.5) continue; st[j] += (v[c] - st[j]) * k; } }
      // leave out small strays (lamps, bags, posters): anything under an eighth of the largest figure
      const lab = new Int32Array(n), size = [0], q = new Int32Array(n); let L = 0;
      for (let s = 0; s < n; s++) if (!lab[s] && st[s * 4] > 0.35) { L++; let a0 = 0, a1 = 1; q[0] = s; lab[s] = L; while (a0 < a1) { const i = q[a0++], x = i % w; if (x > 0 && !lab[i - 1] && st[(i - 1) * 4] > 0.35) { lab[i - 1] = L; q[a1++] = i - 1; } if (x < w - 1 && !lab[i + 1] && st[(i + 1) * 4] > 0.35) { lab[i + 1] = L; q[a1++] = i + 1; } if (i >= w && !lab[i - w] && st[(i - w) * 4] > 0.35) { lab[i - w] = L; q[a1++] = i - w; } if (i < n - w && !lab[i + w] && st[(i + w) * 4] > 0.35) { lab[i + w] = L; q[a1++] = i + w; } } size.push(a1); }
      // above the shoulders, leave out thin things that stick to the head (a lamp post or a branch behind it): worn away and
      // grown back, a sixth of the head's width at a time
      let hw = 0; const top = sy >= 0 ? Math.min(h, Math.round((sy + 0.02) * h)) : 0; for (let y = 0; y < top; y++) { let c = 0; for (let x = 0; x < w; x++) if (st[(y * w + x) * 4] > 0.5) c++; hw = Math.max(hw, y < top * 0.94 ? c : 0); }
      const rad = Math.min(16, Math.round(hw / 5)); let keep = null;
      if (rad > 1) { const H2 = Math.min(h, top + rad * 2), N2 = w * H2;
        // how far each point is from the nearest one that isn't set (in thirds of a point), so the wearing is round
        const far = A => { const D = new Int32Array(N2), at = (x, y) => x < 0 || y < 0 || x >= w || y >= H2 ? 9999 : D[y * w + x]; for (let i = 0; i < N2; i++) D[i] = A[i] ? 9999 : 0;
          for (let y = 0; y < H2; y++) for (let x = 0; x < w; x++) { const i = y * w + x; if (D[i]) D[i] = Math.min(D[i], at(x - 1, y) + 3, at(x, y - 1) + 3, at(x - 1, y - 1) + 4, at(x + 1, y - 1) + 4); }
          for (let y = H2 - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--) { const i = y * w + x; if (D[i]) D[i] = Math.min(D[i], at(x + 1, y) + 3, at(x, y + 1) + 3, at(x + 1, y + 1) + 4, at(x - 1, y + 1) + 4); } return D; };
        const A = new Uint8Array(N2); for (let i = 0; i < N2; i++) A[i] = st[i * 4] > 0.5 ? 1 : 0;
        const D = far(A), E = new Uint8Array(N2); for (let i = 0; i < N2; i++) E[i] = D[i] > rad * 3 ? 0 : 1; const G2 = far(E); keep = new Uint8Array(N2); for (let i = 0; i < N2; i++) keep[i] = G2[i] <= (rad + 1.7) * 3 ? 1 : 0; }
      const big = Math.max(...size), px = new Uint8Array(n * 4); let area = 0, cx = 0, cy = 0;
      for (let i = 0; i < n; i++) { const o = size[lab[i]] * 8 >= big && big > n * 0.004 && lab[i] && (!keep || i >= top * w || keep[i]) ? 1 : 0; for (let c = 0; c < 4; c++) px[i * 4 + c] = 255 * st[i * 4 + c] * o; if (o && st[i * 4 + 1] > 0.5) { area++; cx += i % w; cy += (i / w) | 0; } }
      if (!CLO.tex) CLO.tex = mkTex();
      gl.activeTexture(gl.TEXTURE5); gl.bindTexture(gl.TEXTURE_2D, CLO.tex); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, px); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.activeTexture(gl.TEXTURE0);
      flLight(px, w, h, !same);
      const b = area > n * 0.01 ? {x: cx / area / w, y: cy / area / h, s: sy >= 0 ? sy : cy / area / h - 0.1} : null, dt = t - CLO.rt, o = FL.body, cap = v => Math.max(-1.2, Math.min(1.2, v));
      FL.vel = b && o && same && dt > 0.005 ? [FL.vel[0] * 0.6 + 0.4 * cap((b.x - o.x) / dt), FL.vel[1] * 0.6 + 0.4 * cap((b.y - o.y) / dt)] : [0, 0];
      FL.body = b; CLO.st = st; CLO.w = w; CLO.h = h; CLO.rt = t; CLO.have = true; CLO.dirty = true; CLO.n++;
    } catch (e) { TCL.add('flood', 'frame failed: ' + (e && e.message || e)); }
    finally { CLO.cost = CLO.cost * 0.7 + 0.3 * (performance.now() - t1); }
  }
  // the light levels: the whole picture's, and the people's own within it
  function flLight(px, w, h, fresh){
    const W = CLO.c.width, H = CLO.c.height, d = CLO.x.getImageData(0, 0, W, H).data, all = [], own = [];
    for (let i = 0; i < W * H; i += 7) { const j = i * 4, L = (d[j] * 0.299 + d[j + 1] * 0.587 + d[j + 2] * 0.114) / 255; all.push(L); if (px[(Math.floor(((i / W | 0) + 0.5) * h / H) * w + Math.floor((i % W + 0.5) * w / W)) * 4] > 160) own.push(L); }
    const pc = (a, q) => a.sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * q))], lo = pc(all, 0.02), hi = pc(all, 0.97), nn = v => Math.min(1.1, Math.max(0, (v - lo) / Math.max(0.12, hi - lo)));
    const lv = [lo, hi, own.length > 40 ? nn(pc(own, 0.05)) : 0, own.length > 40 ? nn(pc(own, 0.97)) : 1], k = fresh || !FL.have ? 1 : 0.2;
    FL.lv = FL.lv.map((v, i) => v + (lv[i] - v) * k); FL.have = true;
  }
  // the push from the music: how far the bass jumps above where it was, with a little of the loudness
  function flPush(bass, loud, dt){
    FL.mn = bass < FL.mn ? bass : FL.mn + (bass - FL.mn) * (1 - Math.exp(-dt / 0.35)); const on = Math.max(0, bass - FL.mn); FL.pk = Math.max(on, 0.012, FL.pk * Math.exp(-dt / 6));
    return FL.b = Math.max(0.8 * Math.min(1, on / FL.pk) + 0.2 * Math.min(1, loud / 0.2), FL.b * Math.exp(-dt / 0.23));
  }
  function flBeat(t, dt){
    if (!((P.fls || 0) > 0) || !hasVideo) return 0;
    if (vf) return FL.arr ? FL.arr[Math.max(0, Math.min(FL.arr.length - 1, Math.round((t - FL.arr.t0) * 30)))] || 0 : 0;
    if (!memAn || video.paused || !(dt > 0)) return FL.b;
    if (!FL.buf) FL.buf = new Float32Array(memAn.fftSize); memAn.getFloatTimeDomainData(FL.buf);
    const n = FL.buf.length, a = 1 - Math.exp(-6.2832 * 170 / actx.sampleRate); let lp = FL.buf[0], b = 0, l = 0; for (let i = 0; i < n; i++) { const v = FL.buf[i]; lp += (v - lp) * a; b += lp * lp; l += v * v; }
    return flPush(Math.sqrt(b / n), Math.sqrt(l / n), dt);
  }
  // export: the same push at 30 a second, read alongside the picture and just ahead of it (every export frame waits for its own)
  async function flSound(MB, at, from, to){
    const out = FL.arr = []; out.t0 = from; out.done = false; FL.mn = 0; FL.pk = 0.02; FL.b = 0; let lp = 0, b = 0, B = 0, A = 0, K = 0;
    try {
      for await (const smp of new MB.AudioSampleSink(at).samples(from, to)) {
        if (FL.arr !== out) { smp.close(); return; }
        const c = smp.numberOfFrames, L = new Float32Array(c); smp.copyTo(L, {planeIndex: 0, format: 'f32-planar'}); const r = smp.sampleRate, t0 = smp.timestamp, a = 1 - Math.exp(-6.2832 * 170 / r); smp.close();
        for (let i = 0; i < c; i++) { const n = Math.floor((t0 + i / r - from) * 30); while (n > b) { out.push(flPush(Math.sqrt(B / Math.max(1, K)), Math.sqrt(A / Math.max(1, K)), 1 / 30)); b++; B = A = K = 0; } lp += (L[i] - lp) * a; B += lp * lp; A += L[i] * L[i]; K++; }
      }
    } catch (e) { TCL.add('flood', 'sound: ' + (e && e.message || e)); }
    out.done = true;
  }
  function flDraw(srcT, W, H, calm){
    if (!FL.pr) flProgs();
    if (!FL.fb || FL.w !== W || FL.h !== H) {
      const k = Math.min(1, 450 / Math.max(W, H)), aw = Math.max(16, Math.round(W * k)), ah = Math.max(16, Math.round(H * k)), sm = Math.min(W, H), cw = Math.max(64, Math.min(320, Math.round(180 * W / sm))), mw = Math.max(12, Math.round(aw / 5)), mh = Math.max(12, Math.round(ah / 5)), tw = Math.max(16, aw >> 1), th = Math.max(16, ah >> 1), F = (w, h) => Object.assign(mkFB(w, h), {w, h});
      if (FL.fb) Object.values(FL.fb).forEach(f => { gl.deleteFramebuffer(f.f); gl.deleteTexture(f.t); });
      FL.fb = {a: F(aw, ah), v: F(cw, 72), h: F(cw, 72), l: F(cw, 2), c: F(aw, ah), m: F(mw, mh), z: F(aw, ah), t: F(tw, th), s0: F(aw, ah), s1: F(aw, ah), out: F(W, H)}; FL.w = W; FL.h = H; FL.t = -1;
    }
    const t = hasVideo ? (vf ? vf.t : video.currentTime) : 0, still = !vf && (!hasVideo || video.paused), fresh = FL.t < 0 || accFresh || t < FL.t - 0.05 || t > FL.t + 1 || cutAge === 0, dt = fresh ? 0 : Math.min(0.25, Math.max(0, t - FL.t));
    if (fresh) { FL.t0 = still ? -99 : t; FL.top = null; if (cutAge === 0 && !vf && CLO.rt < t - 0.02) CLO.old = CLO.n; }
    const hd = !!(CLO.have && CLO.tex && CLO.old !== CLO.n), big = hd ? FL.body : null;   // after a cut, wait for the new shot's people
    FL.t = t; FL.fr++;
    const beat = Math.min(1, flBeat(t, dt)) * 2 * (P.fls || 0), F = P.flh == null ? 0.6 : P.flh, rise = 0.10 + 0.90 * (1 - Math.pow(1 - Math.min(1, Math.max(0, t - FL.t0 + 0.04) / 2.6), 1.9));
    const sh = big ? Math.min(0.80, Math.max(0.3, big.s + 0.035)) : 0.64; FL.top = FL.top == null ? sh : FL.top + (sh - FL.top) * (1 - Math.exp(-dt / 0.4));
    const goal = F <= 0.6 ? 1.12 + (FL.top - 1.12) * F / 0.6 : FL.top + (-0.16 - FL.top) * (F - 0.6) / 0.4, on = F > 0 ? 1 : 0, top = 1.12 + (goal - 1.12) * rise - 0.055 * beat * rise * on + (on ? 0 : 0.2), sub = Math.max(0, Math.min(1, (F - 0.6) / 0.35));
    const cx = big ? big.x : 0.5, cy = big ? big.y : 0.5, kc = fresh || !FL.ce ? 1 : 1 - Math.exp(-dt / 0.18); FL.ce = FL.ce ? [FL.ce[0] + (cx - FL.ce[0]) * kc, FL.ce[1] + (cy - FL.ce[1]) * kc] : [cx, cy];
    const sm = Math.min(W, H) / 720;
    const go = (k, fb, tx, x) => { const {p, u} = FL.pr[k]; gl.useProgram(p); gl.bindFramebuffer(gl.FRAMEBUFFER, fb.f); gl.viewport(0, 0, fb.w, fb.h);
      Object.entries(tx).forEach(([n, T], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, T); if (u[n]) gl.uniform1i(u[n], i); });
      if (u.u1) gl.uniform2f(u.u1, sm / W, sm / H); if (u.ins) gl.uniform2f(u.ins, 2.5 / Math.max(8, srcW), 2.5 / Math.max(8, srcH)); if (u.asp) gl.uniform1f(u.asp, W / H); if (u.hasDep) gl.uniform1f(u.hasDep, hd ? 1 : 0); if (u.lv) gl.uniform4fv(u.lv, FL.lv);
      if (x) x(u); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); };
    const B = FL.fb, dep = hd ? CLO.tex : srcT, met = (P.flm || 0) > 0 && !!big;
    go('A', B.a, {src: srcT, dep}); go('V', B.v, {a: B.a.t}); go('H', B.h, {a: B.v.t}); go('L', B.l, {a: B.h.t});
    let mt = B['s' + FL.cur];
    if (met) {
      go('C', B.c, {a: B.a.t, dep});
      go('M', B.m, {a: B.c.t}); go('Z', B.z, {a: B.c.t, b: B.m.t}); go('T', B.t, {a: B.z.t});
      const nx = B['s' + (1 - FL.cur)]; go('S', nx, {a: B.z.t, b: B.t.t, st: mt.t}, u => { gl.uniform1f(u.keep, fresh || still || !FL.met ? 0 : Math.exp(-dt / 0.1)); gl.uniform1f(u.dt, dt); gl.uniform2f(u.vel, FL.vel[0], FL.vel[1]); }); FL.cur = 1 - FL.cur; mt = nx;
    }
    FL.met = met;
    go('F', B.out, {src: srcT, dep, cu: B.h.t, ln: B.l.t, mt: mt.t}, u => { gl.uniform1f(u.amt, Math.min(1, P.flo)); gl.uniform1f(u.t, t); gl.uniform1f(u.rise, rise * on); gl.uniform1f(u.top, top); gl.uniform1f(u.sub, sub); gl.uniform1f(u.beat, beat); gl.uniform1f(u.metal, met ? Math.min(1, P.flm) : 0); gl.uniform1f(u.fr, FL.fr % 997); gl.uniform2f(u.ms, mt.w, mt.h); gl.uniform2f(u.ce, FL.ce[0], FL.ce[1]); });
    return B.out.t;
  }
  let progAuT = null, progAut = null,''')

# the run
swap("      if (!showOrig && (P.aut || 0) > 0) {\n        // Autochrome: the plate replaces",
     "      if (!showOrig && (P.flo || 0) > 0) {\n        // Flood: the print replaces the frame. Its models run live only as often as the phone can afford\n        if (!CLO.loading && !(CLO.retry > performance.now())) sgLoad();\n"
     "        if (CLO.ready && !vf && up && CLO.want && (calm || performance.now() - CLO.lt > Math.max(90, CLO.cost * 2.2))) { CLO.want = false; CLO.fresh = calm; sgRun(up, hasVideo ? video.currentTime : 0, accFresh || !hasVideo || cutAge === 0); CLO.dirty = false; CLO.lt = performance.now(); }\n"
     "        srcNow = flDraw(srcNow, accW, accH, calm);\n        gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, srcNow);\n      }\n"
     "      if (!showOrig && (P.aut || 0) > 0) {\n        // Autochrome: the plate replaces")
swap("DA.want = FA.want = PO.want = true;", "DA.want = FA.want = PO.want = CLO.want = true;")
swap("    if (PO.dirty) { PO.dirty = false;", "    if (CLO.dirty) { CLO.dirty = false; if ((P.flo || 0) > 0 && (!hasVideo || video.paused) && !vf) { changed = true; accFresh = accFresh || !hasVideo; } }\n    if (PO.dirty) { PO.dirty = false;")
swap("    if ((P.chr || 0) > 0) { await poLoad(); await until", "    if ((P.flo || 0) > 0) { if (!CLO.ready) await sgLoad(); sgRun(up, 0, true); }\n    if ((P.chr || 0) > 0) { await poLoad(); await until")
swap("          if ((P.chr || 0) > 0) { await poLoad(); while", "          if ((P.flo || 0) > 0) { if (!CLO.ready && !CLO.failed) await sgLoad(); sgRun(frame, t, t === trimA); CLO.dirty = false; while (FL.arr && !FL.arr.done && FL.arr.length <= Math.round((t - FL.arr.t0) * 30)) await new Promise(r => setTimeout(r, 4)); }   // clothes, people and sound for every exported frame\n          if ((P.chr || 0) > 0) { await poLoad(); while")
swap("P.chr > 0 || P.aut > 0 || ", "P.chr > 0 || P.flo > 0 || P.aut > 0 || ")
swap(" + '|' + (P.chrt == null ? 0.5 : P.chrt)", " + '|' + (P.chrt == null ? 0.5 : P.chrt) + '|' + (P.flo || 0) + '|' + (P.flh || 0) + '|' + (P.flm || 0) + '|' + (P.fls || 0)")
# export: its grain and its sound
swap("Math.round((P.aut || 0) > 0 && (P.autg || 0) > 0 ?", "Math.round((P.flo || 0) > 0 || (P.aut || 0) > 0 && (P.autg || 0) > 0 ?")
swap("((P.aut || 0) > 0 && (P.autg || 0) > 0 ? 2.2 : 1)", "((P.flo || 0) > 0 || (P.aut || 0) > 0 && (P.autg || 0) > 0 ? 2.2 : 1)")
swap("      memEnvArr = null;\n      if ((P.mem || 0) > 0 && (P.memv || 0) > 0", "      memEnvArr = null; FL.arr = null;\n      if ((P.flo || 0) > 0 && (P.fls || 0) > 0 && at && await at.canDecode()) flSound(MB, at, trimA, end);\n      if ((P.mem || 0) > 0 && (P.memv || 0) > 0")
swap("wcConv = null; memEnvArr = null;", "wcConv = null; memEnvArr = null; FL.arr = null;")

# changelog
swap("      <li><b>23 Dec 2026 · Chronophotography: one shutter</b>.",
     "      <li><b>23 Dec 2026 · Flood</b>. A new Film preset: the room\u2019s light hangs in blue curtains, an orange flood climbs from the bottom of every shot and surges with the music, and clothes turn to liquid metal. Faces, hair and skin stay as filmed, only dim. <b>Flood</b> sets how high it climbs (60 stops under the shoulders, 100 swallows the picture), <b>Metal</b> how much of the clothing turns, <b>Sound</b> how hard the music pushes.</li>\n"
     "      <li><b>23 Dec 2026 · Chronophotography: one shutter</b>.")
open(dst, 'w', encoding='utf-8').write(s)
