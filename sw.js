/* D3M13N Message-Box Emulator service worker.
   Scope: relative to this file, so it works under the GitHub Pages project
   subpath /D3M13N-PORTAL-ISLAND/ (not assumed domain root).
   Shell: stale-while-revalidate, versioned cache. Ledger: network-first,
   X-Ledger-Source: network|cache drives the OFFLINE — LAST SEEN chip. */
const VERSION = "mbe-shell-v1";
const SHELL = ["emulator.html", "manifest.webmanifest", "icon.svg", "accessibility.css"];
self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(keys =>
    Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const url = new URL(e.request.url);
  if (url.pathname.endsWith("objectives.json") || url.pathname.endsWith("public-ledger.json")) {
    e.respondWith(fetch(e.request).then(r => {
      const copy = r.clone();
      caches.open(VERSION).then(c => c.put(e.request, copy));
      const h = new Headers(r.headers); h.set("X-Ledger-Source", "network");
      return new Response(r.body, {status: r.status, headers: h});
    }).catch(async () => {
      const hit = await caches.match(e.request);
      if (!hit) return new Response("{}", {status: 503, headers: {"X-Ledger-Source": "unavailable"}});
      const h = new Headers(hit.headers); h.set("X-Ledger-Source", "cache");
      return new Response(hit.body, {status: 200, headers: h});
    }));
    return;
  }
  if (e.request.method === "GET" && url.origin === location.origin) {
    e.respondWith(caches.match(e.request).then(hit => {
      const net = fetch(e.request).then(r => {
        if (r.ok) { const copy = r.clone(); caches.open(VERSION).then(c => c.put(e.request, copy)); }
        return r;
      }).catch(() => hit);
      return hit || net;
    }));
  }
});
