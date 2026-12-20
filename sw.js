// Score Hub no longer stores anything on the phone, including an offline copy of the app.
// Phones that installed the old offline worker pick up this file, which deletes its caches and removes itself.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const k of await caches.keys()) await caches.delete(k);
  await self.registration.unregister();
})()));
