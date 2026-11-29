#!/usr/bin/env python3
"""Draw the app icon: black Braun-style body, recessed screen, green seven-segment numerals.

    python3 make_icons.py app
"""
import pathlib, subprocess, sys

PHOS = "#9cff7a"
OFF = "#17200f"

# Seven-segment layout in a 100 x 180 cell.
W, H, T = 100, 180, 18          # width, height, stroke thickness
def seg(name):
    t, h = T, T / 2
    m = H / 2
    horiz = lambda y: [(h + 3, y), (t + 3, y - h), (W - t - 3, y - h), (W - h - 3, y), (W - t - 3, y + h), (t + 3, y + h)]
    vert = lambda x, y0, y1: [(x, y0 + 3), (x + h, y0 + h + 3), (x + h, y1 - h - 3), (x, y1 - 3), (x - h, y1 - h - 3), (x - h, y0 + h + 3)]
    return {
        "a": horiz(h), "g": horiz(m), "d": horiz(H - h),
        "f": vert(h, h, m), "b": vert(W - h, h, m),
        "e": vert(h, m, H - h), "c": vert(W - h, m, H - h),
    }[name]

DIGITS = {"2": "abged", "4": "fgbc"}

def digit(ch, x, y, s):
    out = []
    for n in "abcdefg":
        pts = " ".join(f"{x + px * s:.1f},{y + py * s:.1f}" for px, py in seg(n))
        lit = n in DIGITS[ch]
        out.append(f'<polygon points="{pts}" fill="{PHOS if lit else OFF}"{" class=\"lit\"" if lit else ""}/>')
    return "\n".join(out)

def svg(maskable=False):
    # maskable: full-bleed body, artwork inside the central 80% safe zone
    body = '<rect width="512" height="512" fill="#0e0f0d"/>' if maskable else \
        '<rect x="16" y="16" width="480" height="480" rx="108" fill="#0e0f0d"/>' \
        '<rect x="16.5" y="16.5" width="479" height="479" rx="107.5" fill="none" stroke="#2a2d27"/>'
    k = 0.84 if maskable else 1.0
    o = 256 * (1 - k)
    s = 0.95
    dw, gap = W * s, 26
    x0 = 256 - (2 * dw + gap) / 2
    y0 = 236 - H * s / 2
    digits = digit("2", x0, y0, s) + "\n" + digit("4", x0 + dw + gap, y0, s)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
<defs>
  <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="7" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0b0e09"/><stop offset="1" stop-color="#040503"/>
  </linearGradient>
</defs>
{body}
<g transform="translate({o:.1f} {o:.1f}) scale({k})">
  <rect x="96" y="112" width="320" height="248" rx="34" fill="url(#glass)" stroke="#262a22" stroke-width="3"/>
  <g filter="url(#glow)">
{digits}
  </g>
  <circle cx="384" cy="404" r="11" fill="{PHOS}" opacity=".9"/>
  <rect x="112" y="398" width="132" height="12" rx="6" fill="#2a2d27"/>
</g>
</svg>
'''

def main(out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    (out / "icon.svg").write_text(svg())
    (out / "maskable.svg").write_text(svg(True))
    for size in (192, 512):
        subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", str(out / f"icon-{size}.png"), str(out / "icon.svg")], check=True)
    subprocess.run(["rsvg-convert", "-w", "512", "-h", "512", "-o", str(out / "maskable-512.png"), str(out / "maskable.svg")], check=True)
    print("icons written to", out)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "app")
