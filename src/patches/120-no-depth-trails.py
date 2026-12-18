"""120 · No depth trails (Caravaggio ghosting).
7451 (7343, a light wall close behind her): "Some sort of ghosting." Cause: each new depth map (every third frame) was
blended with the last (30% old, or 60% at one a frame) to stop it flickering, so a moving hand left a fading depth
trail; Caravaggio kept it as her, and the real wall showed through where the hand had just been. Shown on 7350 as she
sweeps her hair back (depth-trail.mp4). The user: "Go".
- Where the depth has changed by more than 0.08, the new depth is taken at once; only still areas are blended. Still
  areas stay calm; moving things leave no trail. Depth of field and Rayograph use the same depth and gain the same.
- A cut still restarts the depth (the frame-wide change test above is unchanged).

usage: python3 120-no-depth-trails.py in.html out.html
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


swap("        if (df < 0.2) for (let i = 0; i < n; i++) d[i] = DA.prev[i] * (1 - kw) + d[i] * kw;",
     "        // (only where it barely changed: where something moved the new depth is taken at once, so a moving hand\n"
     "        // leaves no trail of itself behind)\n"
     "        if (df < 0.2) for (let i = 0; i < n; i++) { const p = DA.prev[i]; if (Math.abs(d[i] - p) < 0.08) d[i] = p * (1 - kw) + d[i] * kw; }")

# ---- changelog ----
swap("      <li><b>19 Dec 2026 · Caravaggio: no second jaw</b>",
     "      <li><b>19 Dec 2026 · No ghosting</b>. A moving hand no longer leaves a see-through ghost of itself behind in "
     "Caravaggio (most visible against a light wall). The depth is still smoothed where nothing moves, so it stays "
     "calm; Depth of field and Rayograph benefit too.</li>\n"
     "      <li><b>19 Dec 2026 · Caravaggio: no second jaw</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
