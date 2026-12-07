/* CAS-HELM OS Service Worker (Static Assets Only — Never Caches Pages or API Responses) */
const CACHE = "cas-helm-static-v3";
const STATIC_ASSETS = [
  "/static/cockpit.css",
  "/static/cockpit.js",
  "/manifest.webmanifest"
];

self.addEventListener("install", (ev) => {
  ev.waitUntil(
    caches.open(CACHE).then((c) => c.addAll(STATIC_ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (ev) => {
  ev.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    ).then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (ev) => {
  const url = new URL(ev.request.url);
  if (ev.request.method !== "GET" || (!url.pathname.startsWith("/static/") && url.pathname !== "/manifest.webmanifest")) {
    return;
  }
  ev.respondWith(
    caches.match(ev.request).then((hit) => hit || fetch(ev.request))
  );
});
