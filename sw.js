// Score Hub service worker: makes the installed app work offline.
// The page is fetched network-first (so updates show up right away), everything else cache-first.
const CACHE = 'scorehub-v5';
// Icon and manifest URLs carry ?v=N: bump it in index.html, manifest.webmanifest and here whenever the icons change,
// so Safari and this cache can't keep serving an old image under the same address.
const V = '?v=2';
const CORE = ['./', 'index.html', 'manifest.webmanifest' + V, 'logo.png' + V, 'favicon-32.png' + V, 'apple-touch-icon.png' + V, 'icon-192.png' + V, 'icon-512.png' + V];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  const sameOrigin = url.origin === location.origin;
  const isFont = /fonts\.(googleapis|gstatic)\.com$/.test(url.hostname);
  if (!sameOrigin && !isFont) return;

  if (req.mode === 'navigate') {
    e.respondWith(fetch(req)
      .then(res => { const copy = res.clone(); caches.open(CACHE).then(c => c.put('index.html', copy)); return res; })
      .catch(() => caches.match('index.html')));
    return;
  }

  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res => {
    if (res.ok || res.type === 'opaque') { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
    return res;
  })));
});
