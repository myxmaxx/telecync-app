// Service worker: works offline, and receives files from the Android share menu.
const VERSION = '1e3f6eee556e';
const APP = 'tc-app-' + VERSION;
const FONTS = 'tc-fonts';
const SHARE = 'tc-share';
const CORE = ['./', 'index.html', 'manifest.webmanifest',
  'icon.svg', 'icon-192.png', 'icon-512.png', 'maskable-512.png'];

self.addEventListener('install', e => {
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

  // Google Fonts: keep a copy so the app looks right offline.
  if (url.hostname === 'fonts.googleapis.com' || url.hostname === 'fonts.gstatic.com') {
    e.respondWith(caches.open(FONTS).then(async c => {
      const hit = await c.match(req);
      const net = fetch(req).then(r => { if (r.ok || r.type === 'opaque') c.put(req, r.clone()).catch(() => {}); return r; }).catch(() => hit || Response.error());
      return hit || net;
    }));
    return;
  }

  if (url.origin !== location.origin) return;

  // The page: network first so updates arrive, cached copy when offline.
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(r => {
      if (r.ok) { const copy = r.clone(); caches.open(APP).then(c => c.put('index.html', copy)); }
      return r;
    }).catch(() => caches.match('index.html', {ignoreSearch: true})));
    return;
  }

  // Everything else: cache first.
  e.respondWith(caches.match(req, {ignoreSearch: true}).then(hit => hit || fetch(req)));
});
