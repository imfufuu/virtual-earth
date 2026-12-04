const CACHE_NAME = 'hephaestus-v1';

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));

self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || url.origin !== location.origin) return;
  // Manifest and hash-busted update downloads always go to the network.
  if (url.searchParams.has('h') || url.pathname.endsWith('/assets/manifest.json')) return;
  // Navigation requests always resolve to the cached index.html so the
  // hash-based updater can refresh the app shell atomically.
  if (event.request.mode === 'navigate') {
    event.respondWith(
      caches.open(CACHE_NAME).then(async cache => {
        const hit = await cache.match('index.html');
        if (hit) return hit;
        const response = await fetch(event.request);
        if (response.ok) cache.put('index.html', response.clone());
        return response;
      }).catch(() => fetch(event.request))
    );
    return;
  }
  event.respondWith(
    caches.open(CACHE_NAME).then(async cache => {
      const hit = await cache.match(event.request);
      if (hit) return hit;
      const response = await fetch(event.request);
      if (response.ok) cache.put(event.request, response.clone());
      return response;
    }).catch(() => fetch(event.request))
  );
});
