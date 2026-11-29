#!/usr/bin/env python3
"""Apply any patches in src/patches that haven't been applied yet to src/wip.html, in name order.

Each patch is a script run as:  python3 NNN-name.py wip.html wip.html
Applied patch names are listed in src/patches/applied.txt, so each runs once.
"""
import pathlib, subprocess, sys

src = pathlib.Path(__file__).resolve().parent
pdir = src / "patches"
log = pdir / "applied.txt"
done = set(log.read_text().split()) if log.exists() else set()
for p in sorted(pdir.glob("*.py")):
    if p.name in done:
        continue
    subprocess.run([sys.executable, str(p), str(src / "wip.html"), str(src / "wip.html")], check=True)
    done.add(p.name)
    print("applied", p.name)
log.write_text("".join(n + "\n" for n in sorted(done)))
