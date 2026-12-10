/* CAS-HELM OS Service Worker v4 (Network-First Static Assets — Instant Fresh Deploys) */
const CACHE = "cas-helm-static-v10";
const STATIC_ASSETS = [
  "/static/cockpit.css?v=20261208d",
  "/static/cockpit.js?v=20261210a",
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
    fetch(ev.request)
      .then((resp) => {
        if (resp && resp.ok) {
          const copy = resp.clone();
          caches.open(CACHE).then((c) => c.put(ev.request, copy)).catch(() => {});
        }
        return resp;
      })
      .catch(() => caches.match(ev.request))
  );
});
