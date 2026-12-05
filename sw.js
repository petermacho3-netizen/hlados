// Hladoš – offline režim. Pri každej zmene receptov sa VERZIA mení automaticky v build.py.
const VERZIA = "hlados-5f7fa589";
const SUBORY = ["./", "index.html", "data/recepty.json", "data/suroviny.json", "icon.svg", "icon-192.png", "icon-512.png", "manifest.webmanifest"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(VERZIA).then(c => c.addAll(SUBORY)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x !== VERZIA).map(x => caches.delete(x)))).then(() => self.clients.claim()));
});
// Najprv sieť (aby boli recepty vždy čerstvé), pri výpadku z vyrovnávacej pamäte.
self.addEventListener("fetch", e => {
  if (e.request.method !== "GET" || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(
    fetch(e.request).then(r => {
      const kopia = r.clone();
      caches.open(VERZIA).then(c => c.put(e.request, kopia));
      return r;
    }).catch(() => caches.match(e.request))
  );
});
