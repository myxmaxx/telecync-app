# Patch 012: the white strip down the left. The shader's random numbers came from sin() of large values, and phone
# graphics chips lose precision there as the clock grows (a few minutes in). The Tape dropouts then fired on every
# line at the same spot, the left edge, drawing a grainy white strip on VHS and VHS Archive. Desktop chips are
# accurate, which is why it never showed in testing. Now the random numbers come from a hash without sin(), and the
# clock handed to the shader wraps every 10 minutes so its values stay small. python3 patch.py in out
import sys
R = [
 ("  float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))) * 43758.5453); }",
  "  // no sin(): phone GPUs lose precision on sin() of large values, which made the random numbers repeat\n"
  "  float hash(vec2 p){ vec3 p3 = fract(vec3(p.xyx) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); return fract((p3.x + p3.y) * p3.z); }"),
 ("    gl.uniform1f(U.time, (now - t0) / 1000);",
  "    gl.uniform1f(U.time, ((now - t0) / 1000) % 600);   // wraps every 10 minutes, so values in the shader stay small"),
]
s = open(sys.argv[1]).read()
for a, b in R:
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
open(sys.argv[2], 'w').write(s)
