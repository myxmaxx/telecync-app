// Service worker: works offline, and receives files from the Android share menu.
const VERSION = '__VERSION__';
const APP = 'tc-app-' + VERSION;
const FONTS = 'tc-fonts';
const SHARE = 'tc-share';
// the page and its own files; build.py adds Memory's plates (plates/*.jpg) when they are in src/plates
const CORE = ['./', 'index.html', 'manifest.webmanifest',
  'icon.svg', 'icon-192.png', 'icon-512.png', 'maskable-512.png'].concat(__PLATES__);

// the export library (Mediabunny, pinned) comes from jsDelivr; fetch it at install so export works offline too
const LIB = 'https://cdn.jsdelivr.net/npm/mediabunny@1.66.0/dist/bundles/mediabunny.min.mjs';

self.addEventListener('install', e => {
  caches.open(FONTS).then(c => c.match(LIB).then(hit => hit || c.add(LIB))).catch(() => {});
  e.waitUntil(caches.open(APP).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith('tc-app-') && k !== APP).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request, url = new URL(req.url);

  // Share target: park the files, then open the app, which picks them up.
  if (req.method === 'POST' && url.pathname.endsWith('/share-target')) {
    e.respondWith((async () => {
      try {
        const form = await req.formData(), c = await caches.open(SHARE);
        for (const k of await c.keys()) await c.delete(k);
        let i = 0;
        for (const f of form.getAll('media')) {
          if (!(f instanceof File)) continue;
          await c.put(new Request('shared/' + (i++)), new Response(f, {
            headers: {'content-type': f.type || 'application/octet-stream', 'x-name': encodeURIComponent(f.name || 'shared')}
          }));
        }
      } catch (err) {}
      return Response.redirect(new URL('./?share=1', self.registration.scope).href, 303);
    })());
    return;
  }

  if (req.method !== 'GET') return;

  // Google Fonts and the export library: keep a copy so the app looks right and exports offline.
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com' || url.hostname === 'cdn.jsdelivr.net') {
    e.respondWith(caches.open(FONTS).then(async c => {
      const hit = await c.match(req);
      const net = fetch(req).then(r => { if (r.ok || r.type === 'opaque') c.put(req, r.clone()).catch(() => {}); return r; }).catch(() => hit || Response.error());
      return hit || net;
    }));
    return;
  }

  if (url.origin !== location.origin) return;

  // The page's own update check asks for a fresh copy: let it go straight to the network.
  if (req.cache === 'no-store') return;

  // The page: network first (revalidated, not the browser's 10-minute copy) so updates arrive. Offline, or if the
  // connection hasn't answered in 3 seconds, the saved copy opens; a late answer still refreshes it for next time.
  if (req.mode === 'navigate') {
    const saved = () => caches.match('index.html', {ignoreSearch: true});
    const net = fetch(new Request(req, {cache: 'no-cache'})).then(async r => {
      if (r.ok) { const copy = r.clone(), c = await caches.open(APP); c.put('index.html', copy); }
      return r;
    });
    e.waitUntil(net.catch(() => {}));
    e.respondWith(Promise.race([
      net.catch(async () => (await saved()) || Response.error()),
      new Promise(r => setTimeout(r, 3000)).then(async () => (await saved()) || net),
    ]));
    return;
  }

  // Everything else: cache first.
  e.respondWith(caches.match(req, {ignoreSearch: true}).then(hit => hit || fetch(req)));
});
