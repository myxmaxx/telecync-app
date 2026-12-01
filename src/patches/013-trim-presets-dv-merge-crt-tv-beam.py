"""013: trim presets.

- CRT Fine and CRT Heavy removed: they were CRT Lines at another line count, which the Lines control covers.
- DV and DV Cam merged into one DV: echoed over-sharpened edges, RGB split, punchy colour and tube contrast
  kept; tape static and line wobble dropped, since DV is digital tape.
- CRT TV moved onto Natural beam, with the brightness boost that made up for flat lines taken out.

Run as: python3 013-trim-presets-dv-merge-crt-tv-beam.py wip.html wip.html
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
html = open(src, encoding='utf-8').read()


def swap(old, new, count=1):
    global html
    found = html.count(old)
    if found != count:
        raise SystemExit(f'expected {count} match(es), found {found}: {old[:80]!r}')
    html = html.replace(old, new)


# 1. CRT Fine and CRT Heavy out of the preset table and the CRT group
swap(
    "    'CRT Fine':  {scan:.9,lines:480,beam:.38,beamBloom:.75,hsoft:.3,nbeam:1,bloom:.1,halation:.05,smear:.3,"
    "tube:.15,afterglow:.1,vignette:.08,bright:1.05},\n"
    "    'CRT Heavy': {scan:1,lines:160,beam:.3,beamBloom:.95,hsoft:.55,nbeam:1,bloom:.25,halation:.15,smear:.72,"
    "tube:.35,afterglow:.3,edgefocus:.3,converge:.12,vignette:.25,bright:1.2},\n",
    "")
swap(
    "CRT: ['CRT Lines', 'CRT Fine', 'CRT Heavy', 'CRT TV',",
    "CRT: ['CRT Lines', 'CRT TV',")

# 2. CRT TV on Natural beam; the 1.4 boost made up for the darkening of flat lines
swap(
    "    'CRT TV':    {scan:1,lines:240,beam:.42,beamBloom:.6,hsoft:.35,bloom:.4,bright:1.4,",
    "    'CRT TV':    {scan:1,lines:240,beam:.38,beamBloom:.8,hsoft:.4,nbeam:1,bloom:.4,bright:1.3,")

# 3. one DV: DV's base with DV Cam's edges, split and colour; no tape static or line wobble
swap(
    "    'DV':        {scan:.1,lines:480,beam:.5,beamBloom:.4,hsoft:.2,bloom:.25,vignette:.25,noise:.1,jitter:.03,"
    "sat:1.15,bright:1.1,ghost:.45,interlace:.7,soft:.3,sharpen:.9,aberr:.25,twitter:.3,sTape:.25},\n"
    "    // the social-media DV camcorder look: strong even RGB split, echoed over-sharpened edges, punchy colour, soft detail\n"
    "    'DV Cam':      {scan:.1,lines:480,beam:.5,beamBloom:.4,hsoft:.2,bloom:.2,sat:1.35,bright:1.05,tube:.35,soft:.3,"
    "sharpen:1,split:.45,echo:.5,interlace:.5,ghost:.25,noise:.06,jitter:.02,vignette:.15,smear:.45,twitter:.3,sTape:.3},\n",
    "    // MiniDV camcorder: echoed over-sharpened edges, RGB split, punchy colour and contrast, interlace, soft detail;\n"
    "    // digital tape, so no static or line wobble\n"
    "    'DV':        {scan:.1,lines:480,beam:.5,beamBloom:.4,hsoft:.2,bloom:.25,vignette:.25,sat:1.25,bright:1.1,"
    "tube:.35,ghost:.35,interlace:.6,soft:.3,sharpen:1,echo:.5,split:.45,aberr:.25,twitter:.3,sTape:.25},\n")
swap(
    "Cam: ['Cam Rip', 'Telesync', 'DV', 'DV Cam', 'VHS',",
    "Cam: ['Cam Rip', 'Telesync', 'DV', 'VHS',")

# 4. changelog entry at the top of the list
anchor = "      <li><b>30 Nov 2026 · Fix: white line down the left edge"
swap(anchor,
     "      <li><b>1 Dec 2026 · Fewer presets</b>. CRT Fine and CRT Heavy removed: they were CRT Lines at another "
     "line count, which the Lines control still sets. DV and DV Cam merged into one <b>DV</b>, keeping the echoed "
     "over-sharpened edges, RGB split and punchy colour, without tape static or line wobble, since DV is digital "
     "tape. <b>CRT TV</b> now uses Natural beam like CRT Lines, so its lines swell in bright areas instead of "
     "being made up for with extra brightness. The presets after the removed ones move up.</li>\n" + anchor)

open(dst, 'w', encoding='utf-8').write(html)
print('013 applied')
