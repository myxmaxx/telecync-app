# Stage 10: a "?" on each control opens a drawer under it with a short explanation; it turns into ×. python3 stage10.py in out
import sys, json
HELP = {
 'bright': "Overall brightness of the picture. <b>Raise it first on a dark clip.</b>",
 'sat': "How strong the colours are. <b>Lift it a little on dark or faded footage.</b>",
 'sepia': "Tints the picture brown like an old photograph.",
 'soft': "Blurs fine detail, as an old lens or a low-resolution source would.",
 'static': "", 'noise': "Fine moving snow over the picture, from a weak signal.",
 'vignette': "Darkens the corners and edges.",
 'scan': "How dark the gaps between the TV's lines are. <b>0 hides the lines.</b>",
 'lines': "How many lines make up the picture. Fewer lines look coarser and older.",
 'beam': "How thick each line is drawn.",
 'beamBloom': "Bright parts of a line swell thicker and dark parts thin out, as on a real tube.",
 'hsoft': "Softens each line along its length.",
 'nbeam': "Gives each line a rounded, glowing profile instead of a flat stripe.",
 'interlace': "Draws odd and even lines on alternate frames, so moving edges comb.",
 'twitter': "Fine horizontal detail flickers between lines, as on interlaced TV.",
 'crawl': "The lines slowly creep up the screen.",
 'pitch': "Size of the red, green and blue dots or stripes, in pixels on a 1080p screen.",
 'gap': "How much black sits between the coloured dots or stripes.",
 'dotGlow': "How much each coloured dot glows into its neighbours.",
 'mask': "How visible the fine dot or stripe pattern is.",
 'mbloom': "Bright areas glow over the pattern, so it fades where the picture is brightest.",
 'curve': "Bulges the picture like a curved glass tube.",
 'cyl': "Curves the screen side to side only, like a Trinitron.",
 'tilt': "Turns the picture slightly, as on a set that's out of adjustment.",
 'corner': "Rounds the corners of the picture.",
 'overscan': "Crops the edges, as TVs hid the edges of the picture behind the bezel.",
 'edgefocus': "Blurs the picture towards the edges, where an old tube loses focus.",
 'rbloom': "Bright scenes make the whole picture swell slightly larger.",
 'purity': "Faint patches of wrong colour, from a magnetised tube.",
 'frame': "Shows the edge of the screen as seen by a camcorder filming it.",
 'bloom': "Bright areas glow softly into their surroundings.",
 'halation': "A wide, faint glow round bright areas, from light scattering in the glass.",
 'afterglow': "Bright things leave a short fading trail as they move.",
 'tube': "Deepens the shadows and brightens the highlights. <b>Lower it if the shadows go black.</b>",
 'abl': "Bright scenes are dimmed overall, as a tube limits its own power. <b>Lower it if the shadows go black.</b>",
 'cool': "Makes white slightly blue, like older sets.",
 'aberr': "Coloured edges where red, green and blue don't line up, towards the sides.",
 'split': "Shifts red and blue sideways across the whole picture.",
 'echo': "A faint copy of every edge just to the right, from a reflection in the cable.",
 'sharpen': "A bright and dark outline along edges, from an over-sharpened signal.",
 'chroma': "Colour spreads sideways past the edges of things.",
 'smear': "Detail smears along each line, as on a soft analogue signal.",
 'converge': "The three colours don't quite land in the same place, so edges look doubled.",
 'ghost': "Moving things leave a faint trail.",
 'dotcrawl': "Crawling dots along colour edges and rainbows on fine detail, from composite video.",
 'pal': "Averages each line's colour with the one above, as PAL sets did.",
 'tracking': "The bottom few lines skew, and a band of torn, snowy picture drifts up and down.",
 'dropout': "Short white streaks where the tape's coating is missing.",
 'jitter': "Each line wobbles slightly sideways.",
 'roll': "A slightly brighter band drifts down the picture, shifting it sideways a little.",
 'flicker': "The brightness flickers.",
 'shutter': "A brighter band rolls through, as when a camera films a TV out of sync.",
 'bend': "Bursts of slipping blocks, shifting colour and rainbow bands, like circuit-bent video.",
 'vchroma': "Blotchy moving colour noise, worst in flat areas, as on VHS.",
 'vcol': "Colour sits slightly to the right of the detail and looks painted on loosely.",
 'vstreak': "Short horizontal streaks of noise.",
 'gen': "A copy of a copy: softer, faded colour, lifted blacks and more noise.",
 'flag': "The top of the picture bends sideways, as on a worn VHS.",
 'wob': "The whole picture sways gently from side to side, from an unsteady tape.",
 'clog': "Now and then the picture breaks into snow for a moment, then recovers.",
 'dline': "Thin bright lines where the tape is creased or flaked, a few frames at a time.",
 'tstart': "The start of the clip is crowded with dropouts and settles down after a few seconds, like a much-played tape.",
 'tloss': "Now and then the picture rolls, breaks up, loses colour and recovers, like a VCR losing tracking.",
 'haze': "A haze over everything in the colour of what's on screen. <b>Lower it for deeper, cleaner blacks.</b>",
 'tone': "Shadows lean teal and highlights amber. <b>Lower it if the picture looks cyan.</b>",
 'clip': "Bright areas burn out to flat colour.",
 'hotspot': "The middle of the picture is brighter than the edges, as on a cinema screen.",
 'expo': "Slowly brightens and darkens after cuts, like a camcorder adjusting. <b>Turn it down on dark clips.</b>",
 'drift': "Handheld sway and small shakes, with the focus sometimes hunting.",
 'keystone': "The picture is slightly skewed, as if filmed from off to one side.",
 'judder': "Movement stutters, as when 24 fps film is recorded at 25 or 30 fps.",
 'comp': "Flat dark areas break into blocks and bands, as in a small file.",
 'grain': "Film grain that changes every frame, strongest in the midtones.",
 'gsize': "From fine 35mm grain to clumpy Super 8.",
 'stock': "A drained film palette: steel blues, olive greens, cool shadows, cream highlights.",
 'reds': "Lets strong reds through the film colour.",
 'rolloff': "Highlights fade softly to white instead of clipping.",
 'fcon': "Contrast of the film.",
 'fhal': "A red-orange glow round bright areas, from light bouncing inside the film.",
 'weave': "The picture drifts slightly in the projector gate.",
 'dens': "The brightness flickers slightly from frame to frame.",
 'mono': "Black and white, with film's own balance of tones.",
 'rev': "A harsher black-and-white curve, like reversal film.",
 'bwfilt': "Darkens blue skies, like a yellow, orange or red filter on the lens.",
 'sTape': "Tape hiss and the hum of the machine.",
 'sRoom': "The echo of a cinema around the sound.",
 'sFilm': "The whirr and clatter of a projector.",
 'sTube': "The high whine and low hum of a TV tube.",
}
HELP.pop('static')
js = "  const HELP = " + json.dumps(HELP, ensure_ascii=False) + ";\n"
R = [
 ("  // keep Sound last in the tab strip\n", js + "  let helpOpen = null;   // the one open explanation, if any\n  // keep Sound last in the tab strip\n"),
 ('d.innerHTML = `<span class="k">${shortLbl[label] || label}</span><input',
  'd.innerHTML = `<span class="kw"><span class="k">${shortLbl[label] || label}</span>${HELP[k] ? `<button class="pm hq" aria-label="What ${label} does" aria-expanded="false">?</button>` : \'\'}</span><input'),
 ("      inputs[k] = inp; page.appendChild(d);\n",
  "      inputs[k] = inp; page.appendChild(d);\n"
  "      const hq = d.querySelector('.hq');\n"
  "      if (hq) {\n"
  "        const dr = document.createElement('div'); dr.className = 'hdraw'; dr.hidden = true; dr.innerHTML = HELP[k]; page.appendChild(dr);\n"
  "        const shut = () => { dr.hidden = true; hq.textContent = '?'; hq.setAttribute('aria-expanded', 'false'); hq.setAttribute('aria-label', `What ${label} does`); };\n"
  "        hq.onclick = () => {\n"
  "          if (!dr.hidden) { shut(); helpOpen = null; return; }\n"
  "          if (helpOpen) helpOpen();\n"
  "          dr.hidden = false; hq.textContent = '×'; hq.setAttribute('aria-expanded', 'true'); hq.setAttribute('aria-label', 'Close'); helpOpen = shut;\n"
  "        };\n"
  "      }\n"),
 (".row .k{font-size:13px;color:var(--mid);",
  ".row .kw{display:flex;align-items:center;gap:6px;min-width:0}.row .kw .k{flex:1 1 auto;min-width:0}\n"
  ".pm.hq{flex:0 0 auto;width:24px;height:24px;font-size:13px;margin-right:2px}\n"
  ".hdraw{font-size:12px;color:var(--mid);line-height:1.5;padding:2px 0 10px;border-bottom:1px solid var(--line);margin-bottom:2px}.hdraw b{color:inherit;font-weight:inherit}\n"
  ".row .k{font-size:13px;color:var(--mid);"),
]
s = open(sys.argv[1]).read()
for a, b in R:
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
open(sys.argv[2], 'w').write(s)
