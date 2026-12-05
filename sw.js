/* SKY DOMINANCE — PWA cache only. Pilot progress is stored by game.js
   in localStorage under sky-dominance-v1. Do not change that save key. */
const CACHE_PREFIX = 'sky-dominance-pwa-' + self.registration.scope + '-';
const CACHE = CACHE_PREFIX + 'remastered-v3'; // Increment for each release.
const ROOT = new URL('./', self.location.href);
const CORE = [
  './', './index.html', './style.css', './game.js', './aircraft.js',
  './world.js', './audio.js', './manifest.json', './assets/icon.svg',
  './assets/icon-192.png', './assets/icon-512.png',
  ...['hawk','su27','gripen','f14','su37','f22','su57'].map(id => `./assets/${id}.glb`)
];
const THREE = [
  new URL('./vendor/three.module.js', ROOT).href,
  'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js',
  'https://unpkg.com/three@0.160.0/build/three.module.js'
];

async function cacheThree(cache) {
  for (const url of THREE) {
    try {
      if (await cache.match(url)) return;
      const response = await fetch(url, {cache: 'reload'});
      if (response.ok) {
        await cache.put(url, response);
        return;
      }
    } catch { /* Try the next source. */ }
  }
}

self.addEventListener('install', event => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    await cache.addAll(CORE.map(path => new Request(new URL(path, ROOT), {cache:'reload'})));
    await cacheThree(cache);
    // Do not force a new worker into the middle of a running flight.
  })());
});

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    // Delete obsolete game asset caches only; never pilot save data.
    await Promise.all(keys.filter(key => key !== CACHE &&
      (key.startsWith(CACHE_PREFIX) || key === 'sky-dominance-v1'))
      .map(key => caches.delete(key)));
    await self.clients.claim();
  })());
});

self.addEventListener('message', event => {
  if (event.data?.type === 'CACHE_THREE') {
    event.waitUntil(caches.open(CACHE).then(cacheThree));
  }
});

self.addEventListener('fetch', event => {
  const request = event.request;
  if (request.method !== 'GET' || request.headers.has('range')) return;
  const url = new URL(request.url);
  const inGame = url.origin === ROOT.origin && url.pathname.startsWith(ROOT.pathname);
  const engine = THREE.includes(url.href);
  if (!inGame && !engine) return;
  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    // Pinned renderer versions are immutable. Prefer the cached copy.
    if (engine) {
      const hit = await cache.match(request);
      if (hit) return hit;
    }
    // Prefer current deployment online; use cached assets offline.
    try {
      const response = await fetch(request, {cache: 'no-cache'});
      if (response.ok) {
        try { await cache.put(request, response.clone()); } catch { /* Storage quota. */ }
        return response;
      }
      if (response.status < 500) return response;
    } catch { /* Offline or network failure. */ }
    const hit = await cache.match(request);
    if (hit) return hit;
    if (request.mode === 'navigate') {
      const page = await cache.match(new URL('./index.html', ROOT));
      if (page) return page;
    }
    return new Response('SKY DOMINANCE: resource unavailable offline.', {status:503});
  })());
});
