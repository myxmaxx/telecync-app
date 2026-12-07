"""053 · Start-up update: press the words UPDATE or DISMISS.

The user found UP disappeared too fast. Now, when the start-up check finds an update, UP stays until a choice is made,
with two words under the icon: DISMISS on the left, under the dash, and UPDATE on the right, under the dot, in the
display's typeface. Each word is a large, fingertip-sized button. Pressing one lights its mark: UPDATE makes the dot
glow bright, DISMISS lights the dash red, and the phone gives a light tick; on release a firmer press-and-
release tap. UPDATE reloads into the new version (the display flashes 88); DISMISS returns to "24" and opens this
version, and the next start asks again. While waiting, the dot blinks. The display itself no longer reacts to a tap.

usage: python3 053-startup-update-words.py in.html out.html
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


# the dash gets an id, and the two words sit under the icon
swap('<rect x="112" y="398" width="132" height="12" rx="6" fill="#2a2d27"/></svg></button></div>',
     '<rect id="bootDash" x="112" y="398" width="132" height="12" rx="6" fill="#2a2d27"/></svg></button>'
     '<div id="bootAsk" hidden><button id="bootNo" type="button">DISMISS</button><button id="bootYes" type="button">UPDATE</button></div></div>')
swap("  document.getElementById('bootBtn').style.top = dy + 'px';",
     "  document.getElementById('bootBtn').style.top = dy + 'px';\n"
     "  document.getElementById('bootAsk').style.top = 'calc(50% + ' + (dy + 112) + 'px)';")
swap("#boot.ask #bootBtn{cursor:pointer}\n"
     "#boot.ask.down #bootBtn{transform:scale(.95)}\n"
     "#boot.ask.down #bootBtn svg{filter:brightness(.6)}\n"
     "#boot.ask #bootDot{animation:bootBlink .5s steps(1) infinite}\n",
     "#bootAsk{position:absolute;left:50%;transform:translateX(-50%);width:300px;display:flex;justify-content:space-between}\n"
     "#bootAsk button{background:none;border:0;padding:16px 18px;font:13px 'Share Tech Mono',ui-monospace,monospace;letter-spacing:.16em;cursor:pointer;-webkit-tap-highlight-color:transparent;transition:color .08s,text-shadow .08s}\n"
     "#bootNo{color:#8a8d86}\n"
     "#bootYes{color:#9cff7a}\n"
     "#bootNo.down{color:#ff5a48;text-shadow:0 0 10px #ff5a48}\n"
     "#bootYes.down{text-shadow:0 0 10px #9cff7a}\n"
     "#boot.ask #bootDash{fill:#4a4d47}\n"
     "#boot.ask #bootDot{animation:bootBlink .5s steps(1) infinite}\n"
     "#boot.yes #bootDot{animation:none;opacity:1;filter:url(#bootGlow)}\n"
     "#boot.no #bootDash{fill:#ff5a48;filter:url(#bootGlow)}\n")

# the choice waits for the user
swap("""      show('UP'); boot.classList.add('ask');
      const btn = $('bootBtn');
      let pressed = false;
      btn.addEventListener('pointerdown', () => { boot.classList.add('down'); try { navigator.vibrate(8); } catch (e) {} });
      btn.addEventListener('pointerleave', () => boot.classList.remove('down'));
      btn.addEventListener('pointercancel', () => boot.classList.remove('down'));
      btn.addEventListener('click', () => {
        if (pressed) return; pressed = true;
        try { navigator.vibrate([10, 45, 18]); } catch (e) {}   // press and release, like a real button
        TCL.add('update', 'start-up: pressed, reloading');
        show('88'); setTimeout(() => location.reload(), 160);
      });
      await wait(2200);
      if (pressed) return;
      TCL.add('update', 'start-up: not pressed, opened this version');
      boot.classList.remove('ask', 'down'); show('24'); await wait(120);
      done();
    })();
  })();""",
     """      show('UP'); boot.classList.add('ask'); $('bootAsk').hidden = false;
      let chosen = false;
      // each word lights its mark while pressed: UPDATE the dot, DISMISS the dash
      const press = (el, cls) => {
        el.addEventListener('pointerdown', () => { if (chosen) return; el.classList.add('down'); boot.classList.add(cls); try { navigator.vibrate(8); } catch (e) {} });
        const off = () => { if (chosen) return; el.classList.remove('down'); boot.classList.remove(cls); };
        el.addEventListener('pointerleave', off); el.addEventListener('pointercancel', off);
      };
      press($('bootYes'), 'yes'); press($('bootNo'), 'no');
      $('bootYes').addEventListener('click', () => {
        if (chosen) return; chosen = true; boot.classList.add('yes');
        try { navigator.vibrate([10, 45, 18]); } catch (e) {}   // press and release, like a real button
        TCL.add('update', 'start-up: UPDATE pressed, reloading');
        show('88'); setTimeout(() => location.reload(), 160);
      });
      $('bootNo').addEventListener('click', async () => {
        if (chosen) return; chosen = true; boot.classList.add('no');
        try { navigator.vibrate([10, 45, 18]); } catch (e) {}
        TCL.add('update', 'start-up: DISMISS pressed, opened this version');
        await wait(120); $('bootAsk').hidden = true; boot.classList.remove('ask', 'no'); show('24'); await wait(120);
        done();
      });
    })();
  })();""")

swap("      <li><b>7 Dec 2026 · Start-up screen lined up again</b>",
     "      <li><b>7 Dec 2026 · Start-up update: UPDATE or DISMISS</b>. When the start-up screen finds an update, UP now waits for you, with two words under it: press <b>UPDATE</b> (the dot lights up) to reload into the new version, or <b>DISMISS</b> (the dash lights up red) to carry on as you are.</li>\n"
     "      <li><b>7 Dec 2026 · Start-up screen lined up again</b>")

open(dst, 'w', encoding='utf-8').write(s)
print('ok')
