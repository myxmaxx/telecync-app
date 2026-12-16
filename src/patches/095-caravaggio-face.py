"""095 · Caravaggio from the face and the footage's own light.
Relighting from the depth could not shade a face (bands of light, muddy wash; 7292/7293/7294, "no where even close").
The colour-kept face-mesh mock (mesh/car4.py, the user: "It's better"), tried on 7342 and 7343 beside the app (the user:
go for all), replaces it:
- one broad light across the figure: from the subject's own box (depth split), the side away from the light and the
  lower body fall away (Light from still sets the side, measured from the way the face turns);
- form from the footage: its own shading against a wide local mean (rings at 4% and 8% of the width, inside the
  figure), shadows deepened (^2.2), lights eased (^0.6);
- the face shaded from its real shape: the face model's mesh (MediaPipe Face Landmarker, the same model as eye focus,
  094) drawn as triangles with outward vertex normals into a small texture (R = Lambert, soft, relative to the face's
  80th percentile; G = coverage), blended in over the face; the head lifted a little against the body;
  Hard light sets how quickly the face turns from light to shadow;
- the footage's own colours (cool hues held down, a touch of warm varnish, no blue sheen), exposure set from the lit
  face, a shoulder, near-black floor. The room, the lost edges, the hair rim and the glow beside the figure are as 083.
Without a face (none found, or the model not ready) the light and form alone carry it.
The face model starts when Caravaggio is on; live about ten times a second; exports run it every frame.

usage: python3 095-caravaggio-face.py in.html out.html
"""
import hashlib, sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f'expected {count} of: {old[:80]!r}, found {n}')
    s = s.replace(old, new)


TRI = '0,11,37,0,11,267,0,37,164,0,164,267,1,4,44,1,4,274,1,19,44,1,19,274,2,94,141,2,94,370,2,97,141,2,97,167,2,164,167,2,164,393,2,326,370,2,326,393,3,51,195,3,51,236,3,195,197,3,196,197,3,196,236,4,5,51,4,5,281,4,44,45,4,45,51,4,274,275,4,275,281,5,51,195,5,195,281,6,122,168,6,122,196,6,168,351,6,196,197,6,197,419,6,351,419,7,25,33,7,25,110,7,110,163,8,9,55,8,9,285,8,55,193,8,168,193,8,168,417,8,285,417,9,55,107,9,107,108,9,108,151,9,151,337,9,285,336,9,336,337,10,109,151,10,151,338,11,12,72,11,12,302,11,37,72,11,267,302,12,13,38,12,13,268,12,38,72,12,268,302,13,38,82,13,268,312,14,15,86,14,15,316,14,86,87,14,316,317,15,16,85,15,16,315,15,85,86,15,315,316,16,17,85,16,17,315,17,18,83,17,18,313,17,83,84,17,84,85,17,313,314,17,314,315,18,83,201,18,200,201,18,200,421,18,313,421,19,44,125,19,94,141,19,94,370,19,125,141,19,274,354,19,354,370,20,60,99,20,60,166,20,79,166,20,79,238,20,99,242,20,238,242,21,54,68,21,68,71,21,71,162,22,23,145,22,23,230,22,26,154,22,26,231,22,145,153,22,153,154,22,230,231,23,24,144,23,24,229,23,144,145,23,229,230,24,110,144,24,110,228,24,228,229,25,31,226,25,31,228,25,33,130,25,110,228,25,130,226,26,112,155,26,112,232,26,154,155,26,231,232,27,28,159,27,28,222,27,29,160,27,29,223,27,159,160,27,222,223,28,56,157,28,56,221,28,157,158,28,158,159,28,221,222,29,30,160,29,30,224,29,223,224,30,160,161,30,161,247,30,224,225,30,225,247,31,111,117,31,111,226,31,117,228,32,140,171,32,140,211,32,171,208,32,194,201,32,194,211,32,201,208,33,130,247,33,246,247,34,127,139,34,127,234,34,139,156,34,143,156,34,143,227,34,227,234,35,111,143,35,111,226,35,113,124,35,113,226,35,124,143,36,100,101,36,100,142,36,101,205,36,142,203,36,203,206,36,205,206,37,39,72,37,39,167,37,164,167,38,41,72,38,41,81,38,81,82,39,40,73,39,40,92,39,72,73,39,92,165,39,165,167,40,73,74,40,74,185,40,92,186,40,185,186,41,42,74,41,42,81,41,72,73,41,73,74,42,74,184,42,80,81,42,80,183,42,183,184,43,57,61,43,57,202,43,61,146,43,91,106,43,91,146,43,106,204,43,202,204,44,45,220,44,125,237,44,220,237,45,51,134,45,134,220,46,53,63,46,53,225,46,63,70,46,70,156,46,113,124,46,113,225,46,124,156,47,100,121,47,100,126,47,114,128,47,114,217,47,121,128,47,126,217,48,49,64,48,49,131,48,64,235,48,115,131,48,115,219,48,219,235,49,64,102,49,64,129,49,102,129,49,129,209,49,131,209,50,101,118,50,101,205,50,117,118,50,117,123,50,123,187,50,187,205,51,134,236,52,53,63,52,53,223,52,63,105,52,65,66,52,65,222,52,66,105,52,222,223,53,223,224,53,224,225,54,68,104,54,103,104,55,65,107,55,65,221,55,189,193,55,189,221,56,157,173,56,173,190,56,190,221,57,61,185,57,185,186,57,186,212,57,202,212,58,132,177,58,172,215,58,177,215,59,75,166,59,75,235,59,166,219,59,219,235,60,75,166,60,75,240,60,99,240,61,76,146,61,76,184,61,184,185,62,76,77,62,76,183,62,77,96,62,78,96,62,78,191,62,183,191,63,68,71,63,68,104,63,70,71,63,104,105,64,98,129,64,98,240,64,102,129,64,235,240,65,66,107,65,221,222,66,69,105,66,69,107,67,69,104,67,69,108,67,103,104,67,108,109,69,104,105,69,107,108,70,71,139,70,139,156,71,139,162,74,184,185,75,235,240,76,77,146,76,183,184,77,90,91,77,90,96,77,91,146,78,95,96,79,166,218,79,218,237,79,237,239,79,238,239,80,183,191,83,84,181,83,181,182,83,182,201,84,85,180,84,180,181,85,86,179,85,179,180,86,87,178,86,178,179,88,89,96,88,89,179,88,95,96,88,178,179,89,90,96,89,90,180,89,179,180,90,91,181,90,180,181,91,106,182,91,181,182,92,165,206,92,186,216,92,206,216,93,132,137,93,137,227,93,227,234,97,98,99,97,98,165,97,99,242,97,141,242,97,165,167,98,99,240,98,129,203,98,165,203,100,101,120,100,120,121,100,126,142,101,118,119,101,119,120,106,182,194,106,194,204,108,109,151,110,144,163,111,116,123,111,116,143,111,117,123,112,133,155,112,133,243,112,232,233,112,233,244,112,243,244,113,225,247,113,226,247,114,128,188,114,174,188,114,174,217,115,131,220,115,218,219,115,218,220,116,123,137,116,137,227,116,143,227,117,118,229,117,228,229,118,119,230,118,229,230,119,120,230,120,121,232,120,230,231,120,231,232,121,128,232,122,168,193,122,188,196,122,188,245,122,193,245,123,137,177,123,147,177,123,147,187,124,143,156,125,141,241,125,237,241,126,129,142,126,129,209,126,209,217,127,139,162,128,188,245,128,232,233,128,233,245,129,142,203,130,226,247,131,134,198,131,134,220,131,198,209,132,137,177,133,173,190,133,190,243,134,198,236,135,136,138,135,136,150,135,138,192,135,150,169,135,169,214,135,192,214,136,138,172,138,172,215,138,192,213,138,213,215,140,148,171,140,148,176,140,170,176,140,170,211,141,241,242,147,177,215,147,187,213,147,213,215,148,152,175,148,171,175,149,150,170,149,170,176,150,169,170,151,337,338,152,175,377,161,246,247,164,267,393,165,203,206,166,218,219,168,351,417,169,170,211,169,210,211,169,210,214,171,175,199,171,199,208,174,188,196,174,196,236,174,217,236,175,199,396,175,377,396,182,194,201,186,212,216,187,192,213,187,192,214,187,205,207,187,207,214,189,190,221,189,190,243,189,193,244,189,243,244,193,244,245,194,204,211,195,197,248,195,248,281,197,248,419,198,209,217,198,217,236,199,200,208,199,200,428,199,396,428,200,201,208,200,421,428,202,204,210,202,210,214,202,212,214,204,210,211,205,206,216,205,207,216,207,212,214,207,212,216,218,220,237,233,244,245,237,239,241,238,239,241,238,241,242,248,281,456,248,419,456,249,255,263,249,255,339,249,339,390,250,290,328,250,290,392,250,309,392,250,309,459,250,328,462,250,458,459,250,458,462,251,284,298,251,298,301,251,301,389,252,253,374,252,253,450,252,256,381,252,256,451,252,374,380,252,380,381,252,450,451,253,254,373,253,254,449,253,373,374,253,449,450,254,339,373,254,339,448,254,448,449,255,261,446,255,261,448,255,263,359,255,339,448,255,359,446,256,341,382,256,341,452,256,381,382,256,451,452,257,258,386,257,258,442,257,259,387,257,259,443,257,386,387,257,442,443,258,286,384,258,286,441,258,384,385,258,385,386,258,441,442,259,260,387,259,260,444,259,443,444,260,387,388,260,388,466,260,444,445,260,445,467,260,466,467,261,340,346,261,340,446,261,346,448,262,369,396,262,369,431,262,396,428,262,418,421,262,418,431,262,421,428,263,359,467,263,466,467,264,356,368,264,356,454,264,368,383,264,372,383,264,372,447,264,447,454,265,340,372,265,340,446,265,342,353,265,342,446,265,353,372,266,329,330,266,329,371,266,330,425,266,371,423,266,423,426,266,425,426,267,269,302,267,269,393,268,271,302,268,271,311,268,311,312,269,270,303,269,270,322,269,302,303,269,322,391,269,391,393,270,303,304,270,304,409,270,322,410,270,409,410,271,272,304,271,272,311,271,302,303,271,303,304,272,304,408,272,310,311,272,310,407,272,407,408,273,287,291,273,287,422,273,291,375,273,321,335,273,321,375,273,335,424,273,422,424,274,275,440,274,354,457,274,440,457,275,281,363,275,363,440,276,283,293,276,283,445,276,293,300,276,300,383,276,342,353,276,342,445,276,353,383,277,329,350,277,329,355,277,343,357,277,343,437,277,350,357,277,355,437,278,279,294,278,279,360,278,294,455,278,344,360,278,344,439,278,439,455,279,294,331,279,294,358,279,331,358,279,358,429,279,360,429,280,330,347,280,330,425,280,346,347,280,346,352,280,352,411,280,411,425,281,363,456,282,283,293,282,283,443,282,293,334,282,295,296,282,295,442,282,296,334,282,442,443,283,443,444,283,444,445,284,298,333,284,332,333,285,295,336,285,295,441,285,413,417,285,413,441,286,384,398,286,398,414,286,414,441,287,291,409,287,409,410,287,410,432,287,422,432,288,361,401,288,397,435,288,401,435,289,290,305,289,290,392,289,305,455,289,392,439,289,439,455,290,305,460,290,328,460,291,306,375,291,306,408,291,408,409,292,306,307,292,306,407,292,307,325,292,308,325,292,308,415,292,407,415,293,298,301,293,298,333,293,300,301,293,333,334,294,327,358,294,327,460,294,331,358,294,455,460,295,296,336,295,441,442,296,299,334,296,299,336,297,299,333,297,299,337,297,332,333,297,337,338,299,333,334,299,336,337,300,301,368,300,368,383,301,368,389,304,408,409,305,455,460,306,307,375,306,407,408,307,320,321,307,320,325,307,321,375,308,324,325,309,392,438,309,438,457,309,457,459,310,407,415,313,314,405,313,405,406,313,406,421,314,315,404,314,404,405,315,316,403,315,403,404,316,317,402,316,402,403,318,319,325,318,319,403,318,324,325,318,402,403,319,320,325,319,320,404,319,403,404,320,321,405,320,404,405,321,335,406,321,405,406,322,391,426,322,410,436,322,426,436,323,361,366,323,366,447,323,447,454,326,327,328,326,327,391,326,328,462,326,370,462,326,391,393,327,328,460,327,358,423,327,391,423,329,330,349,329,349,350,329,355,371,330,347,348,330,348,349,335,406,418,335,418,424,339,373,390,340,345,352,340,345,372,340,346,352,341,362,382,341,362,463,341,452,453,341,453,464,341,463,464,342,445,467,342,446,467,343,357,412,343,399,412,343,399,437,344,360,440,344,438,439,344,438,440,345,352,366,345,366,447,345,372,447,346,347,449,346,448,449,347,348,450,347,449,450,348,349,450,349,350,452,349,450,451,349,451,452,350,357,452,351,412,419,351,412,465,351,417,465,352,366,401,352,376,401,352,376,411,353,372,383,354,370,461,354,457,461,355,358,371,355,358,429,355,429,437,356,368,389,357,412,465,357,452,453,357,453,465,358,371,423,359,446,467,360,363,420,360,363,440,360,420,429,361,366,401,362,398,414,362,414,463,363,420,456,364,365,367,364,365,379,364,367,416,364,379,394,364,394,434,364,416,434,365,367,397,367,397,435,367,416,433,367,433,435,369,377,396,369,377,400,369,395,400,369,395,431,370,461,462,376,401,435,376,411,433,376,433,435,378,379,395,378,395,400,379,394,395,391,423,426,392,438,439,394,395,431,394,430,431,394,430,434,399,412,419,399,419,456,399,437,456,406,418,421,410,432,436,411,416,433,411,416,434,411,425,427,411,427,434,413,414,441,413,414,463,413,417,464,413,463,464,417,464,465,418,424,431,420,429,437,420,437,456,422,424,430,422,430,434,422,432,434,424,430,431,425,426,436,425,427,436,427,432,434,427,432,436,438,440,457,453,464,465,457,459,461,458,459,461,458,461,462'
if hashlib.sha256(TRI.encode()).hexdigest() != 'c85996f918fe369fd438594645f81951c9b0341b6402f6a79c28676901764477' or len(TRI.split(',')) != 2562:
    raise SystemExit('the face mesh triangles did not copy correctly')

# ---- the shader ----
swap("""  uniform float foc, asp, hasDep, amt, thr, hrd, lfrom;
  uniform vec2 ins;
  vec2 C(vec2 q){ return clamp(q, ins, 1.0 - ins); }
  float L(vec2 q){""",
     """  uniform float foc, asp, hasDep, amt, thr, hrd, lfrom, hasFace, fw, expo;
  uniform vec2 ins, fcen;
  uniform vec4 bb;
  uniform sampler2D faceT, lowT;
  vec2 C(vec2 q){ return clamp(q, ins, 1.0 - ins); }
  float LL(vec2 q){ return dot(texture2D(lowT, vec2(q.x, 1.0 - q.y)).rgb, vec3(0.299, 0.587, 0.114)); }   // the small soft copy (stored flipped)
  float L(vec2 q){""")
swap("""    // the shape: slopes of the smoothed depth (a jump at an object's edge is rolled off, not a cliff)
    vec2 e = vec2(0.04, 0.04 * asp);
    float z = DS(q);
    float gx = 0.28 * (DS(q + vec2(e.x, 0.0)) - DS(q - vec2(e.x, 0.0))) / (2.0 * e.x);
    float gy = 0.28 * (DS(q + vec2(0.0, e.y)) - DS(q - vec2(0.0, e.y))) / (2.0 * e.y) / asp;
    float gm = length(vec2(gx, gy)); float kk = 1.0 / (1.0 + gm * gm / 0.49); gx *= kk; gy *= kk;
    vec3 n = normalize(vec3(-gx, -gy, 1.0));
    // the lamp: Light from swings it from the left, over the top, to the right
    float a = 3.14159 * (1.0 + lfrom);
    vec3 lp = vec3(0.5 + 0.95 * cos(a), 0.25 + 0.4 * sin(a), 0.9);
    vec3 d = lp - vec3(q.x, q.y / asp * 0.0 + q.y, z * 0.6);
    float dl = length(d);
    float lam = clamp(dot(n, d) / dl, 0.0, 1.0);
    // soft (Judith) to hard (David): where the light gives way, how sharply, and how dark the shadow side stays
    float st = mix(0.40, 0.45, hrd), wd = mix(0.16, 0.06, hrd), fill = mix(0.36, 0.20, hrd);
    float hs = smoothstep(st, st + wd, lam);
    float sh = (0.12 * lam + 0.88 * hs) * (5.6 / (1.0 + 2.2 * dl * dl));
    sh = fill + (1.0 - fill) * sh;
    // what is behind the subject sinks to black
    float keep = KP(q);""",
     """    // the lamp (Light from swings it from the left, over the top, to the right): only its side is used here
    float a = 3.14159 * (1.0 + lfrom);
    vec3 lp = vec3(0.5 + 0.95 * cos(a), 0.25 + 0.4 * sin(a), 0.9);
    // what is behind the subject sinks to black
    float keep = KP(q);
    // one broad light across the figure: the side away from it and the lower body fall away
    float bu = (q.x - bb.x) / max(0.05, bb.y - bb.x), bv = (q.y - bb.z) / max(0.05, bb.w - bb.z);
    float tt = mix(bu, 1.0 - bu, lfrom) * 0.8 + bv * 0.6;
    float sh = (1.0 - 0.75 * smoothstep(0.25, 1.05, tt)) * (1.0 - 0.55 * smoothstep(0.6, 1.05, bv));
    // form from the footage: its own shading against a wide mean inside the figure, shadows deepened, lights eased
    // (the wide mean from the small soft copy, steady taps: per-pixel turned taps print a diagonal pattern here)
    float l0 = L(q), sl = LL(q) * keep, sk = keep;
    for (int i = 0; i < 12; i++) { float an = float(i) * 1.0472 + (i < 6 ? 0.0 : 0.5236); vec2 o = vec2(cos(an), sin(an) * asp) * (i < 6 ? 0.04 : 0.08);
      float k = KP(q + o); sl += LL(q + o) * k; sk += k; }
    float fm = clamp(l0 / max(0.02, sl / max(sk, 1e-3)), 0.2, 1.6);
    sh *= fm < 1.0 ? pow(fm, 2.2) : pow(fm, 0.6);
    // the face from its real shape (the face model's mesh, drawn into faceT: R = light, G = coverage)
    if (hasFace > 0.5) {
      // the face's light carried a little past the mesh (temples, hairline), so its edge never shows
      vec2 fq = clamp(q, vec2(0.0), vec2(1.0)); vec4 f0 = texture2D(faceT, fq); float sr = 2.0 * f0.r, sg = 2.0 * f0.g;
      for (int i = 0; i < 16; i++) { float an = float(i) * 0.785398 + (i < 8 ? 0.3 : 0.7); vec4 f = texture2D(faceT, clamp(q + vec2(cos(an), sin(an) * asp) * (i < 8 ? 0.05 : 0.12) * fw, vec2(0.0), vec2(1.0))); sr += f.r; sg += f.g; }
      float fmk = smoothstep(0.0, 0.7, sg / 18.0), rel = 1.1 * sr / max(sg, 1e-3);
      sh *= 1.0 + (clamp(rel, 0.25, 1.1) - 1.0) * fmk;
      // the face is the brightest flesh: the head lifted a little against the body
      vec2 dd = vec2(q.x - fcen.x, (q.y - fcen.y) / asp);
      sh *= 0.85 + 0.25 * exp(-dot(dd, dd) / (2.0 * 1.44 * fw * fw));
    }""")
swap("""    // the surface colour: half the picture as it is, half with its own lighting flattened
    float lb = 0.0; vec2 r7 = vec2(0.07, 0.07 * asp);
    for (int i = 0; i < 8; i++) { float an = float(i) * 0.785398; lb += L(q + vec2(cos(an), sin(an)) * r7); }
    lb = (lb + L(q)) / 9.0;
    vec3 alb = 0.5 * pic + 0.5 * pic / (lb + 0.2) * 0.62;
    // greens and blues held down, everything a little less saturated
    vec3 h = rgb2hsv(clamp(alb, 0.0, 1.0));
    float cool = clamp(1.0 - abs(mod(h.x * 360.0 - 190.0 + 180.0, 360.0) - 180.0) / 110.0, 0.0, 1.0); // greens, blues and violets
    h.y *= (1.0 - 0.65 * cool) * 0.85;
    alb = hsv2rgb(h) * max(1.0, max(alb.r, max(alb.g, alb.b)));
    // graded: the shadow side towards Judith's warm brown, the lit side towards her golden skin
    float lit = clamp(sh / 1.2, 0.0, 1.0);
    vec3 tint = mix(vec3(1.3, 0.82, 0.42), vec3(1.1, 1.04, 0.88), lit);""",
     """    // the footage's own colours: cool hues held down, a touch of warm varnish, no blue sheen (sky light in hair)
    vec3 h = rgb2hsv(clamp(pic, 0.0, 1.0));
    float cool = clamp(1.0 - abs(mod(h.x * 360.0 - 190.0 + 180.0, 360.0) - 180.0) / 110.0, 0.0, 1.0); // greens, blues and violets
    h.y = min(1.0, h.y * (1.0 - 0.45 * cool) * 1.08);
    vec3 alb = hsv2rgb(h) * vec3(1.06, 1.0, 0.9);
    alb *= 1.0 - 0.65 * smoothstep(0.0, 0.06, pic.b - pic.r);
    float lit = clamp(sh, 0.0, 1.0);
    vec3 tint = vec3(1.0);""")
swap("""    vec3 col = alb * sh * km * (1.0 - 0.97 * melt) * 1.05 * tint;""",
     """    vec3 col = alb * sh * km * (1.0 - melt) * expo * tint;""")
swap("""    // tone: near-black floor (Jerome, Narcissus), a cream ceiling, a shoulder
    vec3 l = col / (1.0 + 0.35 * col);
    l = pow(clamp(l, 0.0, 1.0), vec3(1.15));
    vec3 fl = vec3(12.0, 9.0, 10.0) / 255.0, ce = vec3(240.0, 223.0, 200.0) / 255.0;
    vec3 o = fl + l * (ce - fl) / 0.75;""",
     """    // tone: a shoulder for the highlights, a near-black floor
    vec3 l = col / (1.0 + 0.25 * col);
    l = pow(clamp(l, 0.0, 1.0), vec3(1.1));
    vec3 fl = vec3(10.0, 8.0, 8.0) / 255.0;
    vec3 o = fl + l * (1.0 - fl) * 1.12;""")
swap("""    return smoothstep(thr - 0.12, thr + 0.06, d); }
  vec3 rgb2hsv(vec3 c){""",
     """    float m = smoothstep(thr - 0.12, thr + 0.06, d);
    // a face found by the face model always stays (the depth split can cut through a turned face's far cheek)
    if (hasFace > 0.5) m = max(m, texture2D(faceT, clamp(q, vec2(0.0), vec2(1.0))).g);
    return m; }
  vec3 rgb2hsv(vec3 c){""")
swap("""    float melt = clamp((1.0 - lit) * 1.4, 0.0, 1.0) * smoothstep(0.0, 0.35, ed);
    melt = max(melt, clamp((0.32 - la) / 0.2, 0.0, 1.0) * smoothstep(0.05, 0.35, ed));""",
     """    // only what is truly in shadow melts (a lit cheek or temple near the outline stays)
    float melt = 0.8 * (1.0 - smoothstep(0.12, 0.45, lit)) * clamp(ed / 0.35, 0.0, 1.0);""")
swap("UCa = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr','hrd','lfrom'].forEach(",
     "UCa = {}; ['src','dep','foc','asp','hasDep','amt','ins','thr','hrd','lfrom','hasFace','fw','expo','fcen','bb','faceT','lowT'].forEach(")

# ---- the face mesh, drawn with its normals ----
swap("  let progCar = null, UCa = null, carFB = null, carW = 0, carH = 0, carSS = null, carThr = null, carFace = 0, carPrev = null; // Caravaggio",
     """  let progCar = null, UCa = null, carFB = null, carW = 0, carH = 0, carSS = null, carThr = null, carFace = 0, carPrev = null; // Caravaggio
  // Caravaggio's face: the face model's mesh (its 854 triangles), drawn with outward normals and lit
  const CAR_TRI = '""" + TRI + """'.split(',').map(Number);
  let progFN = null, UFN = null, fnFB = null, fnW = 0, fnH = 0, fnBuf = null, quadBuf = null, carBox = [0.2, 0.8, 0.1, 0.95], carExpo = 1.25, carExpoSrc = null;
  function mkFaceProg(){
    const v = `attribute vec2 p; attribute vec3 nrm; varying vec3 n; void main(){ n = nrm; gl_Position = vec4(p, 0.0, 1.0); }`;
    const f = `precision highp float; varying vec3 n; uniform vec3 ld; uniform vec2 e01; uniform float p80;
      void main(){ float shf = 0.25 + 0.75 * smoothstep(e01.x, e01.y, dot(normalize(n), ld));
        gl_FragColor = vec4(clamp(shf / p80, 0.25, 1.1) / 1.1, 1.0, 0.0, 1.0); }`;
    const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, v)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, f));
    gl.bindAttribLocation(pr, 0, 'p'); gl.bindAttribLocation(pr, 1, 'nrm'); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) { const m = gl.getProgramInfoLog(pr); TCL.add('gpu', 'face link failed: ' + m); throw new Error(m); }
    UFN = {ld: gl.getUniformLocation(pr, 'ld'), e01: gl.getUniformLocation(pr, 'e01'), p80: gl.getUniformLocation(pr, 'p80')};
    return pr;
  }
  // draws every face into fnFB; returns the largest face's centre and width (0..1 of the frame), or null
  function carFaceDraw(asp, lfromEff, hrd){
    if (!FA || !FA.faces.length || !progFN) return null;
    const ldx = (2 * lfromEff - 1) * 0.6, ln = Math.hypot(ldx, 0.55, 0.58), ld = [ldx / ln, 0.55 / ln, 0.58 / ln];
    const e0 = -0.05 + 0.15 * hrd, e1 = 0.35 - 0.15 * hrd, sm = x => { const t = Math.min(1, Math.max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
    const data = [], shfAll = []; let best = null, bw = 0;
    FA.faces.forEach(f => {
      if (!f[0] || f[0].length < 3 || f.length < 468) return;
      const P = f.map(p => [p[0] * asp, -p[1], -(p[2] || 0) * asp]);
      let x0 = 9, x1 = -9, cx = 0, cy = 0, cz = 0; P.forEach(p => { if (p[0] < x0) x0 = p[0]; if (p[0] > x1) x1 = p[0]; cx += p[0]; cy += p[1]; cz += p[2]; });
      const n = P.length, w = x1 - x0, ctr = [cx / n, cy / n, cz / n - 0.6 * w];
      const vn = P.map(() => [0, 0, 0]);
      for (let t = 0; t < CAR_TRI.length; t += 3) {
        const a = P[CAR_TRI[t]], b = P[CAR_TRI[t + 1]], c = P[CAR_TRI[t + 2]];
        const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], v = [c[0] - a[0], c[1] - a[1], c[2] - a[2]];
        let tn = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
        const o = [(a[0] + b[0] + c[0]) / 3 - ctr[0], (a[1] + b[1] + c[1]) / 3 - ctr[1], (a[2] + b[2] + c[2]) / 3 - ctr[2]];
        if (tn[0] * o[0] + tn[1] * o[1] + tn[2] * o[2] < 0) tn = [-tn[0], -tn[1], -tn[2]];
        for (let k = 0; k < 3; k++) { const q = vn[CAR_TRI[t + k]]; q[0] += tn[0]; q[1] += tn[1]; q[2] += tn[2]; }
      }
      vn.forEach(q => { const l = Math.hypot(q[0], q[1], q[2]) || 1; q[0] /= l; q[1] /= l; q[2] /= l; shfAll.push(0.25 + 0.75 * sm(q[0] * ld[0] + q[1] * ld[1] + q[2] * ld[2])); });
      for (let t = 0; t < CAR_TRI.length; t++) { const i = CAR_TRI[t]; data.push(2 * f[i][0] - 1, 2 * f[i][1] - 1, vn[i][0], vn[i][1], vn[i][2]); }
      if (w / asp > bw) { bw = w / asp; best = [cx / n / asp, -cy / n, w / asp]; }
    });
    if (!best) return null;
    shfAll.sort((a, b) => a - b); const p80 = Math.max(0.3, shfAll[Math.floor(shfAll.length * 0.8)]);
    const L = 256, W = asp >= 1 ? L : Math.max(16, Math.round(L * asp)), H = asp >= 1 ? Math.max(16, Math.round(L / asp)) : L;
    if (!fnFB || fnW !== W || fnH !== H) { fnFB = mkFB(W, H); fnW = W; fnH = H; }
    if (!fnBuf) fnBuf = gl.createBuffer();
    gl.useProgram(progFN); gl.bindFramebuffer(gl.FRAMEBUFFER, fnFB.f); gl.viewport(0, 0, W, H);
    gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.uniform3f(UFN.ld, ld[0], ld[1], ld[2]); gl.uniform2f(UFN.e01, e0, e1); gl.uniform1f(UFN.p80, p80);
    gl.bindBuffer(gl.ARRAY_BUFFER, fnBuf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(data), gl.DYNAMIC_DRAW);
    gl.enableVertexAttribArray(1);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 20, 0); gl.vertexAttribPointer(1, 3, gl.FLOAT, false, 20, 8);
    gl.drawArrays(gl.TRIANGLES, 0, data.length / 5);
    // back to the full-screen quad every other pass draws with
    gl.disableVertexAttribArray(1); gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    return best;
  }
  // the subject's box (from the depth split) and the exposure from the lit face (the face model's picture)
  function carMeasure(thr){
    if (DA && DA.prev) {
      const d = DA.prev, w = DA.pw, h = DA.ph; let x0 = w, x1 = 0, y0 = h, y1 = 0;
      for (let y = 0; y < h; y += 2) for (let x = 0; x < w; x += 2) if (d[y * w + x] > thr) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      if (x1 > x0 && y1 > y0) carBox = [x0 / w, (x1 + 1) / w, y0 / h, (y1 + 1) / h];
    }
    if (FA && FA.faces.length && FA.c.width && FA.faces !== carExpoSrc) {
      carExpoSrc = FA.faces;
      try {
        const W = FA.c.width, H = FA.c.height, px = FA.x.getImageData(0, 0, W, H).data, v = [];
        FA.faces.forEach(f => [50, 280, 101, 330, 151, 9, 4, 199].forEach(k => { if (!f[k]) return; const x = Math.min(W - 1, Math.max(0, Math.round(f[k][0] * W))), y = Math.min(H - 1, Math.max(0, Math.round(f[k][1] * H))), i = (y * W + x) * 4;
          v.push((0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2]) / 255); }));
        v.sort((a, b) => a - b); if (v.length) carExpo = 0.85 / Math.max(0.1, v[Math.floor(v.length * 0.9)]);
      } catch (e) {}
    }
  }""")
swap("    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf);\n",
     "    const buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); quadBuf = buf;\n")
swap("progCar = mkProg(fsCar); carFB = null;",
     "progCar = mkProg(fsCar); carFB = null; try { progFN = mkFaceProg(); } catch (e) { progFN = null; } fnFB = null; fnBuf = null;")

# ---- the Caravaggio pass ----
swap("""        const foc = hd ? Math.max(0.5, DA.focus) : 0.86, thr = hd && carThr != null ? Math.min(carThr, foc - 0.12) : 0.48;
        gl.useProgram(progCar); gl.bindFramebuffer(gl.FRAMEBUFFER, carFB.f); gl.viewport(0, 0, accW, accH);""",
     """        const foc = hd ? Math.max(0.5, DA.focus) : 0.86, thr = hd && carThr != null ? Math.min(carThr, foc - 0.12) : 0.48;
        // the face: the face model, started the first time; live about ten times a second (exports run it every frame)
        if (FA && !FA.loading) faLoad();
        if (FA && FA.lm && !vf && up && !FA.busy && performance.now() - FA.lt > 90) { FA.lt = performance.now(); faRun(up); }
        if (hd && DA.prev && DA.prev !== carPrev) { carPrev = DA.prev; const fc = carFacing(DA.prev, DA.pw, DA.ph, thr);
          carFace = (accFresh || vf) ? fc : carFace * 0.85 + fc * 0.15; }
        const cl0 = P.carl == null ? 0.15 : P.carl, mir0 = hd ? Math.min(1, Math.max(0, (carFace + 0.15) / 0.3)) : 0, lfe = cl0 * (1 - mir0) + (1 - cl0) * mir0;
        carMeasure(thr);
        const fcInfo = carFaceDraw(accW / Math.max(1, accH), lfe, P.carh == null ? 0.3 : P.carh);
        bokLow(srcNow, accW, accH);   // the small soft copy, for the footage's own form
        gl.useProgram(progCar); gl.bindFramebuffer(gl.FRAMEBUFFER, carFB.f); gl.viewport(0, 0, accW, accH);
        gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, bkLow.t); gl.uniform1i(UCa.lowT, 1);
        if (fcInfo) { gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, fnFB.t); }
        gl.uniform1i(UCa.faceT, 3); gl.uniform1f(UCa.hasFace, fcInfo ? 1 : 0);
        gl.uniform2f(UCa.fcen, fcInfo ? fcInfo[0] : 0.5, fcInfo ? fcInfo[1] : 0.3); gl.uniform1f(UCa.fw, fcInfo ? fcInfo[2] : 0.3);
        gl.uniform4f(UCa.bb, carBox[0], carBox[1], carBox[2], carBox[3]);
        // exposure: the lit face lands near 0.85 (its skin, times the broad light where the face is)
        let shF = 1;
        if (fcInfo) { const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
          const bu = (fcInfo[0] - carBox[0]) / Math.max(0.05, carBox[1] - carBox[0]), bv = (fcInfo[1] - carBox[2]) / Math.max(0.05, carBox[3] - carBox[2]);
          const tt = (bu * (1 - lfe) + (1 - bu) * lfe) * 0.8 + bv * 0.6;
          shF = (1 - 0.75 * ss(0.25, 1.05, tt)) * (1 - 0.55 * ss(0.6, 1.05, bv)) * 1.1; }
        gl.uniform1f(UCa.expo, Math.min(2.2, Math.max(0.9, carExpo / Math.max(0.3, shF))));""")
swap("""        // Light from is measured from the side the face turns towards (eased, so it never flips)
        if (hd && DA.prev && DA.prev !== carPrev) { carPrev = DA.prev; const fc = carFacing(DA.prev, DA.pw, DA.ph, thr);
          carFace = (accFresh || vf) ? fc : carFace * 0.85 + fc * 0.15; }
        const cl = P.carl == null ? 0.15 : P.carl, mir = hd ? Math.min(1, Math.max(0, (carFace + 0.15) / 0.3)) : 0;
        gl.uniform1f(UCa.amt, Math.min(1, P.car)); gl.uniform1f(UCa.hrd, P.carh == null ? 0.3 : P.carh); gl.uniform1f(UCa.lfrom, cl * (1 - mir) + (1 - cl) * mir);""",
     """        // Light from is measured from the side the face turns towards (eased, so it never flips)
        gl.uniform1f(UCa.amt, Math.min(1, P.car)); gl.uniform1f(UCa.hrd, P.carh == null ? 0.3 : P.carh); gl.uniform1f(UCa.lfrom, lfe);""")
# the face points keep their depth (for the mesh's shape)
swap("""      FA.faces = ((r && r.faceLandmarks) || []).map(f => f.map(p => [p.x, p.y]));
      FA.dirty = true;""",
     """      FA.faces = ((r && r.faceLandmarks) || []).map(f => f.map(p => [p.x, p.y, p.z]));
      FA.dirty = true;
      // no face: look again a few times (a still is not redrawn on its own, and a first look can miss)
      if (FA.faces.length) FA.miss = 0; else if ((FA.miss = (FA.miss || 0) + 1) <= 3) setTimeout(() => { FA.lt = 0; FA.dirty = true; }, 300);""")
# redraws and exports
swap("    if (FA && FA.dirty) { FA.dirty = false; if ((P.tdof || 0) > 0 && (!hasVideo || video.paused) && !vf) changed = true; }",
     "    if (FA && FA.dirty) { FA.dirty = false; if (((P.tdof || 0) > 0 || (P.car || 0) > 0) && (!hasVideo || video.paused) && !vf) changed = true; }")
swap("          if ((P.tdof || 0) > 0) { await faLoad();",
     "          if ((P.tdof || 0) > 0 || (P.car || 0) > 0) { await faLoad();")

# ---- help, privacy, changelog ----
swap("Warm golden skin, warm brown shadows, greens and blues held down. <b>Matched to six of his paintings. Uses the depth model from Depth of field: the first time it downloads (about 30 to 50 MB), then works offline, on your device.</b>",
     "The footage keeps its own colours, with greens and blues held down; the face is shaded from its real shape. <b>Matched to six of his paintings. Uses the depth model from Depth of field (about 30 to 50 MB the first time) and a small face model (about 4 MB), then works offline, on your device.</b>")
swap("      <li>Only when you turn on Depth of field: the same MediaPipe, and its face model (about 4 MB) from Google (storage.googleapis.com), to focus on the eyes.</li>\n",
     "      <li>Only when you turn on Depth of field or use Caravaggio: the same MediaPipe, and its face model (about 4 MB) from Google (storage.googleapis.com), to focus on the eyes and to shade the face.</li>\n")
swap("      <li><b>17 Dec 2026 · Eye focus</b>.",
     "      <li><b>17 Dec 2026 · Caravaggio, from the face</b>. Caravaggio no longer relights from the depth (the bands of light are gone). One broad light falls across the figure, the footage's own shading is deepened, and the face is shaded from its real shape, found by the face model. The footage keeps its own colours.</li>\n"
     "      <li><b>17 Dec 2026 · Eye focus</b>.")
open(dst, 'w', encoding='utf-8').write(s)
print('ok')
