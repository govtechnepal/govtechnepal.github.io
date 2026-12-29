/* GovTech Nepal: an offline copy of the directory pages. Written by src/home/build.py, do not edit by hand. */
const CACHE = 'gtn-5fd3d4279b-c';
const CORE = ["./", "ne/", "home.css?v=0e62d78f", "home.js?v=612d48fa", "offices.js?v=9ee13532", "forms.css?v=14cbeeb8", "forms.js?v=b6cd59e6", "systems.css?v=3bf5163d", "systems.js?v=3617ab19", "assets/forms/forms-data.js?v=09513f39", "site.webmanifest?v=a1", "assets/favicon.svg?v=a1", "assets/logo-wide-colour.svg", "assets/logo-wide-reversed.svg", "assets/logo-live-colour.svg", "assets/logo-live-reversed.svg", "assets/icon-192.png?v=a1", "assets/icon-512.png?v=a1", "assets/fonts/Khand-Medium.woff2", "assets/fonts/Mukta-Bold.woff2", "assets/fonts/Mukta-Medium.woff2", "assets/fonts/Mukta-Regular.woff2", "assets/fonts/Mukta-SemiBold.woff2", "assets/fonts/inter-latin-wght-normal.woff2", "assets/fonts/khand-devanagari-600-normal.woff2", "assets/fonts/khand-devanagari-700-normal.woff2", "assets/fonts/khand-latin-600-normal.woff2", "assets/fonts/khand-latin-700-normal.woff2", "assets/logos/nta.png", "assets/logos/ntc.png", "assets/logos/oss-bijak.svg", "assets/logos/oss-gati.png", "assets/logos/oss-know-nepal.png", "assets/logos/oss-nepal-compliance.svg", "assets/logos/oss-neptype.png", "assets/logos/oss-open-knowledge-nepal.png", "assets/logos/oss-rasuwa-flood-bulletin.png", "assets/logos/sdoc.png"];
const PAGES = { '': ["services", "forms", "systems", "directory", "websites", "map", "organisations", "initiatives", "policies", "highlighted", "budget", "data", "postal", "open-source", "get-involved", "about", "impact", "contact", "brand"], 'ne/': ["ne/services", "ne/forms", "ne/systems", "ne/directory", "ne/websites", "ne/map", "ne/organisations", "ne/initiatives", "ne/policies", "ne/highlighted", "ne/budget", "ne/data", "ne/postal", "ne/open-source", "ne/get-involved", "ne/about", "ne/impact", "ne/contact", "ne/brand"] };
const fresh = (u) => new Request(u, { cache: 'no-cache' });
const put = (req, res) => { if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then((c) => c.put(req, copy)); } return res; };
const warm = (lang) => caches.open(CACHE).then((c) => Promise.all(PAGES[lang].map((u) => c.match(u).then((m) => m || c.add(fresh(u)).catch(() => {})))));
self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE.map(fresh))).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.indexOf('gtn-') === 0 && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (req.mode === 'navigate') {
    const home = new URL('./', self.registration.scope).pathname;
    const rest = (url.pathname.indexOf(home) === 0 ? url.pathname.slice(home.length) : '').replace(/\.html$/, '');  // clean addresses; an old one means the same page
    const hub = rest === '' || rest === 'ne/' || PAGES[''].indexOf(rest) >= 0 || PAGES['ne/'].indexOf(rest) >= 0;
    if (hub) e.waitUntil(warm(rest.indexOf('ne/') === 0 ? 'ne/' : ''));
    e.respondWith(fetch(req, { cache: 'no-cache' }).then((res) => (hub ? put(req, res) : res))
      .catch(() => caches.match(req, { ignoreSearch: true })
        .then((m) => m || caches.match(rest, { ignoreSearch: true }))                       // the page itself
        .then((m) => m || (/\/(services|data|about|get-involved)\/|^(services|data|about|get-involved)\//.test('/' + rest) || /forms\//.test(rest) ? caches.match(rest.replace(/\/[^/]*$/, ''), { ignoreSearch: true }) : null))  // a card's page: its list, which opens the card
        .then((m) => m || caches.match(rest.indexOf('ne/') === 0 ? 'ne/' : './'))));
    return;
  }
  if (req.destination === 'style' || req.destination === 'script') {
    e.respondWith(fetch(req, { cache: 'no-cache' }).then((res) => put(req, res)).catch(() => caches.match(req).then((m) => m || caches.match(req, { ignoreSearch: true }))));
    return;
  }
  e.respondWith(caches.match(req).then((m) => { const net = fetch(req).then((res) => put(req, res)).catch(() => m); return m || net; }));
});
