"""101 · Trim without playing.
The user: Start and End only work once the video has played ("Been a clear problem since the beginning"). The trim keys
read the video's own clock (video.currentTime). On a phone a clip that has not played yet often doesn't take a seek
from the position slider, so its clock stays at the start and End is refused ("End needs to come after Start").
- The place the user drags the position slider to is kept (posT) and is what Start and End take, played or not.
- The clock and the bar show that place while the clip is paused.
- When the clip plays, it starts from that place (the seek is made again if the phone ignored it), and posT is dropped
  once the video's own clock has caught up.

usage: python3 101-trim-without-playing.py in.html out.html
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


# where the user put the playhead, whether or not the video has taken the seek yet
swap("  let seeking = false;\n  $('seek').addEventListener('input', e => { seeking = true; if (video.duration) video.currentTime = e.target.value/1000 * video.duration; });",
     "  let seeking = false, posT = null;   // posT: where the slider was put, until the video's own clock has caught up\n"
     "  function nowT(){ return posT !== null ? posT : video.currentTime; }\n"
     "  $('seek').addEventListener('input', e => { seeking = true; if (video.duration) { posT = e.target.value/1000 * video.duration; video.currentTime = posT; } });")
# on play, start from the chosen place even if the seek was ignored; drop posT once the clock agrees
swap("  video.addEventListener('play', () => { $('playLbl').textContent = 'Pause'; $('play').classList.add('on'); });",
     "  video.addEventListener('play', () => { $('playLbl').textContent = 'Pause'; $('play').classList.add('on');\n"
     "    if (posT !== null && Math.abs(video.currentTime - posT) > 0.15) video.currentTime = posT; });\n"
     "  video.addEventListener('playing', () => { if (posT !== null && Math.abs(video.currentTime - posT) > 0.15) video.currentTime = posT; });\n"
    "  video.addEventListener('timeupdate', () => { if (posT !== null && !video.paused && !video.seeking && Math.abs(video.currentTime - posT) < 0.5) posT = null; });\n"
     "  video.addEventListener('seeked', () => { if (posT !== null && Math.abs(video.currentTime - posT) < 0.05) posT = null; });")
# the clock and bar follow the chosen place while paused
swap("    const ct = vf ? vf.t : video.currentTime; // during fast export",
     "    const ct = vf ? vf.t : nowT(); // during fast export")
# trim keys take the chosen place
swap("  $('tIn').onclick = () => { trimA = video.currentTime;",
     "  $('tIn').onclick = () => { trimA = nowT();")
swap("  $('tOut').onclick = () => { const t = video.currentTime;",
     "  $('tOut').onclick = () => { const t = nowT();")
# a new clip starts with no chosen place
swap("    trimA = 0; trimB = null; showTrim(); primeAvg = true; $('fpsBox').hidden = false;",
     "    trimA = 0; trimB = null; posT = null; showTrim(); primeAvg = true; $('fpsBox').hidden = false;")

# a realtime export seeks to Start itself: the chosen place must not pull it back
swap("    video.currentTime = trimA;", "    posT = null; video.currentTime = trimA;")

# ---- changelog ----
swap("      <li><b>18 Dec 2026 · Caravaggio: no echo on the eyes</b>",
     "      <li><b>18 Dec 2026 · Trim without playing</b>. <b>Start</b> and <b>End</b> now take the place you drag the "
     "position bar to, even if the clip hasn't been played yet (on a phone an unplayed clip often ignored the bar, so End "
     "was refused). Playing starts from that place too.</li>\n"
     "      <li><b>18 Dec 2026 · Caravaggio: no echo on the eyes</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok', dst)
