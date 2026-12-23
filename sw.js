/* =========================================================================
   KIVINOS — Service worker (mode hors ligne)
   - Met en cache l'interface (index.html, app.js, manifeste, icône) et pdf.js.
   - Pages : réseau d'abord (pour recevoir les mises à jour), cache si hors ligne.
   - Fichiers de l'application : réseau d'abord, cache si hors ligne ; pdf.js : cache d'abord.
   - Ne touche JAMAIS aux appels vers d'autres domaines (API d'IA, webhooks, MCP) :
     ils partent toujours directement sur le réseau et ne sont jamais mis en cache.
   Pour publier une nouvelle version, incrémentez VERSION.
   ========================================================================= */
const VERSION = "kivinos-v2.6.0";
const SHELL_CACHE = `${VERSION}-shell`;

const SHELL_FILES = [
  "./",
  "./index.html",
  "./app.js",
  "./manifest.webmanifest",
  "./icon.svg",
  "./vendor/pdfjs/pdf.min.js",
  "./vendor/pdfjs/pdf.worker.min.js"
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(SHELL_CACHE).then((cache) => cache.addAll(SHELL_FILES))
  );
  // Pas de skipWaiting automatique : l'utilisateur choisit quand recharger
  // (bouton « Mettre à jour »), pour ne jamais couper une action en cours.
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(
        keys.filter((k) => k.startsWith("kivinos-") && k !== SHELL_CACHE).map((k) => caches.delete(k))
      ))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "SKIP_WAITING") self.skipWaiting();
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return; // API externes : jamais interceptées

  // Navigation (ouverture d'une page) : réseau d'abord, cache en secours.
  if (req.mode === "navigate") {
    event.respondWith(
      fetch(req)
        .then((res) => {
          if (res.ok) {
            const copy = res.clone();
            caches.open(SHELL_CACHE).then((c) => c.put(req, copy));
          }
          return res;
        })
        .catch(async () => {
          const cached = await caches.match(req, { ignoreSearch: true });
          if (cached) return cached;
          const scopePath = new URL(self.registration.scope).pathname;
          if (url.pathname === scopePath || url.pathname.endsWith("/index.html")) {
            return (await caches.match("./index.html")) || (await caches.match("./"));
          }
          return new Response("KIVINOS est hors ligne et cette page n'est pas en cache.", {
            status: 503,
            headers: { "Content-Type": "text/plain; charset=utf-8" }
          });
        })
    );
    return;
  }

  // pdf.js (dossier versionné, ne change jamais) : cache d'abord.
  if (url.pathname.includes("/vendor/")) {
    event.respondWith(
      caches.match(req, { ignoreSearch: true }).then((cached) => cached || fetch(req).then((res) => {
        if (res.ok) {
          const copy = res.clone();
          caches.open(SHELL_CACHE).then((c) => c.put(req, copy));
        }
        return res;
      }))
    );
    return;
  }

  // Autres fichiers de l'application (app.js, icône, manifeste) : réseau d'abord,
  // pour que index.html et app.js soient toujours de la même version ; cache si hors ligne.
  event.respondWith(
    fetch(req)
      .then((res) => {
        if (res.ok && res.type === "basic") {
          const copy = res.clone();
          caches.open(SHELL_CACHE).then((c) => c.put(req, copy));
        }
        return res;
      })
      .catch(async () => (await caches.match(req, { ignoreSearch: true })) || new Response("", { status: 504, statusText: "Hors ligne" }))
  );
});
