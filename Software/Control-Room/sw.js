// @ts-check
// Offline support: every file the app fetches (its own pages, the mapping Python files,
// robot profiles, and Pyodide from its CDN) is kept in a cache. Network first, so changes
// show up straight away; the cache when there's no connection.
const CACHE = "robot-control-room-v4";   // v4: the Roost and the robot pages (proposal 0047)
/** This file runs as a service worker, not a page. */
const worker = /** @type {ServiceWorkerGlobalScope} */ (/** @type {unknown} */ (self));

worker.addEventListener("install", () => worker.skipWaiting());
worker.addEventListener("activate", e => e.waitUntil((async () => {
  for (const k of await caches.keys()) if (k !== CACHE) await caches.delete(k);   // an older version's cache
  await worker.clients.claim();
})()));

worker.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  const ours = url.origin === worker.location.origin;
  const pyodide = url.hostname === "cdn.jsdelivr.net" && url.pathname.startsWith("/pyodide/");
  if (!ours && !pyodide) return;
  if (ours && url.pathname.startsWith("/api/")) return;    // the server's answers are live: never kept for offline
  e.respondWith((async () => {
    const cache = await caches.open(CACHE);
    try {
      // our own files: always ask the server if they changed (a static host's caching would
      // otherwise mix an old module with new ones after an update); unchanged ones are a quick 304
      // (by address: a page load's own request can't take options, and would throw)
      const res = await (ours ? fetch(req.url, { cache: "no-cache", credentials: "same-origin" }) : fetch(req));
      if (res.ok || res.type === "opaque") cache.put(req, res.clone());
      return res;
    } catch (err) {
      const hit = await cache.match(req);
      if (hit) return hit;
      throw err;
    }
  })());
});
