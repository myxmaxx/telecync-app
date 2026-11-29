#!/usr/bin/env python3
"""Old TV: tape sound off (it's a TV, not a tape)."""
import sys, pathlib
p = pathlib.Path(sys.argv[1]); s = p.read_text(encoding="utf-8")
old = "purity:.35,sTube:.5,sTape:.2,abl:.65},"
if s.count(old) != 1: sys.exit("old-tv: preset not found as expected")
s = s.replace(old, "purity:.35,sTube:.5,abl:.65},")
pathlib.Path(sys.argv[2]).write_text(s, encoding="utf-8")
print("ok")
