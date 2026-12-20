// BPE Simulator : copie locale du jeu pour qu'il s'ouvre sans réseau (mode avion).
// La page passe d'abord par le réseau (mises à jour immédiates) puis par la copie si hors ligne ;
// bibliothèques, polices et icônes viennent de la copie (elles changent rarement) et sont rafraîchies en arrière-plan.
const CACHE = "bpe-simulator-v4";
const FICHIERS = [
  "./",
  "index.html",
  "manifest.webmanifest",
  "bpe-icone-180.png?v=5",
  "bpe-icone-192.png?v=5",
  "bpe-icone-512.png?v=5",
  "lib/react.production.min.js",
  "lib/react-dom.production.min.js",
  "polices/PixelifySans-variable-latin.woff2",
  "polices/PixelifySans-variable-latin-ext.woff2",
  "polices/SpaceMono-400-latin.woff2",
  "polices/SpaceMono-400-latin-ext.woff2",
  "polices/SpaceMono-400-italique-latin.woff2",
  "polices/SpaceMono-400-italique-latin-ext.woff2",
  "polices/SpaceMono-700-latin.woff2",
  "polices/SpaceMono-700-latin-ext.woff2",
];

self.addEventListener("install", (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => c.addAll(FICHIERS)).then(() => self.skipWaiting()));
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches
      .keys()
      .then((ks) => Promise.all(ks.filter((k) => k.startsWith("bpe-simulator-") && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (e) => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  // classement en ligne (Supabase) et autres sites : jamais mis en copie
  if (url.origin !== self.location.origin) return;
  // le fichier de réglages de l'appli (plein écran, icône…) : toujours celui du site, la copie seulement hors ligne
  if (url.pathname.endsWith(".webmanifest")) {
    e.respondWith(fetch(req.url, { cache: "no-cache", credentials: "same-origin" }).catch(() => caches.match(req, { ignoreSearch: true })));
    return;
  }
  if (req.mode === "navigate") {
    // la page : réseau d'abord (dernière version), copie si hors ligne
    e.respondWith(
      // « no-cache » : on demande toujours au site sa dernière version (sans la copie de 10 minutes du navigateur)
      fetch(req.url, { cache: "no-cache", credentials: "same-origin" })
        .then((r) => {
          if (r.ok) {
            const copie = r.clone();
            caches.open(CACHE).then((c) => c.put("index.html", copie));
          }
          return r;
        })
        .catch(() => caches.match("index.html", { ignoreSearch: true }).then((r) => r || caches.match("./"))),
    );
    return;
  }
  // le reste : copie d'abord, rafraîchie en arrière-plan
  e.respondWith(
    caches.match(req, { ignoreSearch: true }).then((enCache) => {
      const reseau = fetch(req)
        .then((r) => {
          if (r.ok) {
            const copie = r.clone();
            caches.open(CACHE).then((c) => c.put(req, copie));
          }
          return r;
        })
        .catch(() => enCache);
      return enCache || reseau;
    }),
  );
});
