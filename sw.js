/* GovTech Nepal: an offline copy of the directory pages. Written by src/home/build.py, do not edit by hand.
   In a browser a page always comes from the internet first, the saved copy only when there is none.
   In the installed app the saved copy opens at once and the newest one is fetched behind it, so nothing can stay
   old for more than one look. Pages are kept by their clean addresses: /ne/services.html and /ne/services are one page. Each build has its own cache: a new one replaces the whole old copy, never a part of it.
   A style or script is asked for by its own version (?v=), so a kept one is always the right one. Those of the build before stay for
   the pages that are still open: old and new files never mix on one page. */
const CACHE = 'gtn-e98683ba9b';
const CORE = ["./", "ne/", "home.css?v=e78cb474", "home.js?v=0128cf23", "app.css?v=b7a53f25", "app.js?v=cf0d6284", "offices.js?v=e5e7c1b5", "forms.css?v=430ee5cf", "forms.js?v=344d4145", "systems.css?v=1fe5c8c3", "policies.css?v=fd2441f8", "policies.js?v=a4bb3d62", "systems.js?v=048e2128", "assets/forms/forms-data.js?v=688515f1", "site.webmanifest?v=p1", "assets/favicon.svg?v=p1", "assets/logo-wide-colour.svg?v=p1", "assets/logo-wide-reversed.svg?v=p1", "assets/logo-live-colour.svg?v=p1", "assets/logo-live-reversed.svg?v=p1", "assets/icon-192.png?v=p1", "assets/icon-512.png?v=p1", "assets/fonts/Khand-Medium.woff2", "assets/fonts/Mukta-Bold.woff2", "assets/fonts/Mukta-Medium.woff2", "assets/fonts/Mukta-Regular.woff2", "assets/fonts/Mukta-SemiBold.woff2", "assets/fonts/inter-latin-wght-normal.woff2", "assets/fonts/khand-devanagari-600-normal.woff2", "assets/fonts/khand-devanagari-700-normal.woff2", "assets/fonts/khand-latin-600-normal.woff2", "assets/fonts/khand-latin-700-normal.woff2", "assets/logos/nta.png", "assets/logos/ntc.png", "assets/logos/oss-bijak.svg", "assets/logos/oss-gati.png", "assets/logos/oss-know-nepal-w.png", "assets/logos/oss-know-nepal.png", "assets/logos/oss-nepal-compliance.svg", "assets/logos/oss-neptype.png", "assets/logos/oss-open-knowledge-nepal-w.png", "assets/logos/oss-open-knowledge-nepal.png", "assets/logos/oss-rasuwa-flood-bulletin.png", "assets/logos/sdoc.png", "holidays.css?v=95af51e6", "holidays.js?v=9a35dcf1", "notices.css?v=184f3cf8", "notices.js?v=08089280", "places.css?v=e44825ff", "places.js?v=e13d5ad7", "pages.css?v=b86bda05", "home-index.js?v=2ce7a579", "ne/home-index.js?v=7ff11377"];
const PAGES = {"": ["services", "forms", "notices", "holidays", "systems", "directory", "websites", "organisations", "initiatives", "policies", "highlighted", "budget", "data", "postal", "open-source", "get-involved", "about", "impact", "contact", "brand", "how-search-works"], "ne/": ["ne/services", "ne/forms", "ne/notices", "ne/holidays", "ne/systems", "ne/directory", "ne/websites", "ne/organisations", "ne/initiatives", "ne/policies", "ne/highlighted", "ne/budget", "ne/data", "ne/postal", "ne/open-source", "ne/get-involved", "ne/about", "ne/impact", "ne/contact", "ne/brand", "ne/how-search-works"]};
const FLAG = 'gtnapp', MARK = new URL('__app', self.registration.scope).href;   /* set by app.js when it runs as an app; not a gtn- cache, so it outlives a new build */
const CODE = /\.(css|js)\?v=[^&]+$/;   /* a style or script with its version */
const SEEN = 60;   /* pages outside PAGES (one office, one system) kept after they were opened */
const NEVER = /^(downloads|extension|feed)\/|^sw\.js$/;   /* large files, the extension's own feed, and this file: home.js reads the site's version in it */
const scope = new URL('./', self.registration.scope).pathname;
const plain = (path) => path.replace(/(index)?\.html$/, '');
const rel = (url) => (url.pathname.indexOf(scope) === 0 ? plain(url.pathname.slice(scope.length)) : '');
const fresh = (u) => new Request(u, { cache: 'no-cache' });
const good = (res) => !!res && res.ok && !res.redirected && res.type === 'basic';
const isPage = (res) => good(res) && /text\/html/.test(res.headers.get('content-type') || '');
const isHub = (rest) => rest === '' || rest === 'ne/' || PAGES[''].indexOf(rest) >= 0 || PAGES['ne/'].indexOf(rest) >= 0;
const ln = (rest) => (rest.indexOf('ne/') === 0 ? 'ne/' : '');

let app = null;
const inApp = () => (app !== null ? Promise.resolve(app) : caches.open(FLAG).then((c) => c.match(MARK)).then((m) => (m ? m.text() : 0)).then((t) => (app = Date.now() - Number(t) < 60 * 864e5), () => false));
const now = (u, o) => caches.open(CACHE).then((c) => c.match(u, o));
const save = (key, res) => { const copy = res.clone(); return caches.open(CACHE).then((c) => c.put(key, copy)).catch(() => {}); };
const warm = (lang) => {
  if (self.navigator.connection && self.navigator.connection.saveData) return Promise.resolve();
  return caches.open(CACHE).then((c) => Promise.all(PAGES[lang].map((u) => c.match(u).then((m) => m || c.add(fresh(u)).catch(() => {})))));
};
const trim = () => caches.open(CACHE).then((c) => c.keys().then((ks) => {
  const extra = ks.filter((k) => { const u = new URL(k.url); return !/\.[a-z0-9]+$/.test(u.pathname) && !isHub(rel(u)); });
  return Promise.all(extra.slice(0, Math.max(0, extra.length - SEEN)).map((k) => c.delete(k)));
}));

self.addEventListener('install', (e) => { e.waitUntil(caches.open(CACHE).then((c) => c.addAll(CORE.map(fresh))).then(() => self.skipWaiting())); });
self.addEventListener('activate', (e) => {
  /* the build before this one keeps its styles and scripts, everything older goes */
  e.waitUntil(caches.keys().then((ks) => {
    const old = ks.filter((k) => k.indexOf('gtn-') === 0 && k !== CACHE), last = old.pop();
    const trimmed = last ? caches.open(last).then((c) => c.keys().then((qs) => Promise.all(qs.filter((q) => !CODE.test(q.url)).map((q) => c.delete(q))))) : 0;
    return Promise.all(old.map((k) => caches.delete(k)).concat(trimmed));
  }).then(() => self.clients.claim()));
});
self.addEventListener('message', (e) => {
  if (!e.data || e.data.gtn !== 'app') return;
  app = true;
  e.waitUntil(caches.open(FLAG).then((c) => c.put(MARK, new Response(String(Date.now())))));
});

/* a card's own page, never opened before: its list opens the card */
const list = (rest) => { const m = /^((?:ne\/)?(?:services|data|forms|about|get-involved))\//.exec(rest); return m ? m[1] : ''; };
/* one copy of each page, whatever follows the ? in its address */
function page(e, url) {
  const key = url.origin + plain(url.pathname), rest = rel(url), hub = isHub(rest);
  const net = fetch(e.request, { cache: 'no-cache' }).then((res) => {
    if (isPage(res)) e.waitUntil(save(key, res).then(() => (hub ? 0 : trim())));
    else if (res && (res.status === 404 || res.status === 410)) e.waitUntil(caches.open(CACHE).then((c) => c.delete(key)));
    return res;
  });
  if (hub) e.waitUntil(net.then(() => warm(ln(rest))).catch(() => {}));
  const kept = () => caches.open(CACHE).then((c) => c.match(key));
  const without = () => kept().then((m) => m || (list(rest) ? now(list(rest)) : null)).then((m) => m || now(ln(rest) || './')).then((m) => m || Response.error());
  const again = e.request.cache === 'reload' || e.request.cache === 'no-cache';   /* loaded again: the newest one */
  return inApp().then((on) => (on && !again ? kept() : null)).then((m) => {
    if (m) { e.waitUntil(net.catch(() => {})); return m; }
    return net.catch(without);
  });
}

self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || req.headers.has('range')) return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin || NEVER.test(rel(url))) return;
  if (req.mode === 'navigate') { e.respondWith(page(e, url)); return; }
  const own = CODE.test(url.href), code = own || req.destination === 'style' || req.destination === 'script';
  const net = () => fetch(req, code ? { cache: 'no-cache' } : {}).then((res) => { if (good(res)) e.waitUntil(save(req, res)); return res; });
  if (own) {   /* the exact version, from this build or the one before; another version only when there is no internet */
    e.respondWith(caches.match(req).then((m) => m || net().catch(() => now(req, { ignoreSearch: true }).then((x) => x || Response.error()))));
    return;
  }
  const got = net();
  e.respondWith((code ? inApp() : Promise.resolve(true)).then((first) => (first ? now(req) : null)).then((m) => {
    if (m) { e.waitUntil(got.catch(() => {})); return m; }
    return got.catch(() => now(req, code ? { ignoreSearch: true } : {}).then((x) => x || Response.error()));
  }));
});
