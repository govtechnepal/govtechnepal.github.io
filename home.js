/* GovTech Nepal directory site. Menu, page switching, search and filters.
   Every entry and every office is already in the HTML, so the pages read without this script.
   Light is the default design. Dark is used only after the visitor picks it.
   Two builds share this file: "single" keeps all pages in one document and switches them by the
   address hash (#websites, #budget ...); "multi" has one document per page. */
(function () {
  'use strict';
  var T = window.GTN || {};
  var root = document.documentElement, body = document.body;
  var MULTI = body.getAttribute('data-mode') === 'multi';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  function num(n) { n = String(n); return T.ne ? n.replace(/[0-9]/g, function (d) { return '०१२३४५६७८९'.charAt(+d); }) : n; }
  function fill(t, n, q) { return String(t || '').replace('{n}', num(n)).replace('{q}', q || ''); }
  function norm(s) { return String(s || '').toLowerCase().replace(/\s+/g, ' ').trim(); }
  function tokens(q) { return norm(q).split(' ').filter(Boolean); }
  function hit(text, toks) { for (var i = 0; i < toks.length; i++) { if (text.indexOf(toks[i]) < 0) return false; } return true; }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function icon(name, cls) {
    var NS = 'http://www.w3.org/2000/svg';
    var s = document.createElementNS(NS, 'svg'); s.setAttribute('class', cls || 'i'); s.setAttribute('aria-hidden', 'true');
    var u = document.createElementNS(NS, 'use'); u.setAttribute('href', '#i-' + name); s.appendChild(u); return s;
  }

  /* theme: light unless the visitor chose dark here */
  var tbs = $$('[data-theme-set]');
  function isDark() { return root.getAttribute('data-gtn-theme') === 'dark'; }
  function paintTheme() { tbs.forEach(function (b) { b.setAttribute('aria-pressed', String((b.getAttribute('data-theme-set') === 'dark') === isDark())); }); }
  paintTheme();
  tbs.forEach(function (b) {
    b.addEventListener('click', function () {
      var dark = b.getAttribute('data-theme-set') === 'dark';
      if (dark) root.setAttribute('data-gtn-theme', 'dark'); else root.removeAttribute('data-gtn-theme');
      paintTheme();
      try { localStorage.setItem('gtn-mode', dark ? 'dark' : 'light'); } catch (e) {}
    });
  });

  /* menus: the Explore panel on wide screens, the menu sheet on phones */
  var menus = $$('details[data-menu]');
  function closeMenus(except) { menus.forEach(function (m) { if (m !== except) m.open = false; }); }
  menus.forEach(function (m) {
    m.addEventListener('toggle', function () { if (m.open) closeMenus(m); });
    $$('a', m).forEach(function (a) { a.addEventListener('click', function () { m.open = false; }); });
    $$('[data-menu-close]', m).forEach(function (b) { b.addEventListener('click', function () { m.open = false; var sm = $('summary', m); if (sm) sm.focus(); }); });
  });
  document.addEventListener('click', function (e) { menus.forEach(function (m) { if (m.open && !m.contains(e.target)) m.open = false; }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenus(); });

  /* district map: tap a district, or pick it from the list, to see its offices as cards */
  $$('[data-map]').forEach(function (map) {
    var scope = map.closest ? (map.closest('.view') || document) : document;
    var sel = $('[data-map-select]', map), res = $('[data-map-res]', map), list = $('[data-map-list]', map);
    var title = $('[data-map-title]', map), sub = $('[data-map-sub]', map), none = $('[data-map-none]', map), hint = $('[data-map-hint]', map);
    var dts = $$('.dt', map);
    function pick(slug, fromMap) {
      var cur = null;
      dts.forEach(function (d) {
        var on = !!slug && d.getAttribute('data-d') === slug;
        d.setAttribute('class', d.getAttribute('class').replace(/ on$/, '') + (on ? ' on' : ''));
        if (on) { cur = d; if (d.parentNode && d.parentNode.lastChild !== d) { var dots = $('.np-dots', map); d.parentNode.insertBefore(d, dots); } }
      });
      if (sel) sel.value = cur ? slug : '';
      list.textContent = '';
      if (!cur) { res.hidden = true; if (hint) hint.hidden = false; return; }
      var rows = $$('.o-row[data-dist="' + slug + '"]', scope).filter(function (r) { return !r.hasAttribute('data-clone'); });
      rows.forEach(function (r) {
        var c = r.cloneNode(true); c.hidden = false; c.setAttribute('data-clone', ''); c.removeAttribute('data-q');
        $$('details', c).forEach(function (x) { x.open = false; });
        list.appendChild(c);
      });
      title.textContent = cur.getAttribute('data-name');
      sub.textContent = cur.getAttribute('data-prov') + (rows.length ? ' · ' + fill(rows.length === 1 ? T.map1 : T.mapN, rows.length) : '');
      none.hidden = rows.length > 0;
      res.hidden = false; if (hint) hint.hidden = true;
      if (fromMap) { try { res.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } catch (e) {} }
    }
    dts.forEach(function (d) { d.addEventListener('click', function () { pick(d.getAttribute('data-d'), true); }); });
    if (sel) sel.addEventListener('change', function () { pick(sel.value, false); });
    $$('[data-map-clear]', map).forEach(function (b) { b.addEventListener('click', function () { pick('', false); }); });
    window.GTNpick = pick;
    /* a district handed over in the address (websites.html?d=kaski#map), as the map on the home page does */
    if (MULTI) { try { var want = new URLSearchParams(location.search).get('d'); if (want) pick(want, false); } catch (e) {} }
  });

  /* the map on the home page: hovering names a district, a tap or the list opens its offices on the websites page */
  $$('[data-hmap]').forEach(function (hm) {
    var live = $('[data-hmap-live] span', hm), base = live ? live.textContent : '', sel = $('[data-hmap-select]', hm);
    function label(d) {
      var n = +d.getAttribute('data-n') || 0;
      return d.getAttribute('data-name') + ', ' + d.getAttribute('data-prov') + (n ? ' · ' + fill(n === 1 ? T.map1 : T.mapN, n) : '');
    }
    function go(slug) {
      if (!slug) return;
      if (!MULTI && window.GTNpick) { location.hash = '#map'; window.GTNpick(slug, false); return; }
      var href = hm.getAttribute('data-go') || '', i = href.indexOf('#');
      location.href = (i < 0 ? href : href.slice(0, i)) + '?d=' + encodeURIComponent(slug) + (i < 0 ? '' : href.slice(i));
    }
    $$('.dt', hm).forEach(function (d) {
      d.addEventListener('mouseenter', function () { if (live) live.textContent = label(d); });
      d.addEventListener('mouseleave', function () { if (live) live.textContent = base; });
      d.addEventListener('click', function () { go(d.getAttribute('data-d')); });
    });
    /* while nobody touches the map it walks through the districts, one every few seconds */
    (function () {
      var ds = $$('.dt', hm), timer = null, cur = null, k = 0;
      if (!live || ds.length < 2 || !window.setInterval) return;
      try { if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return; } catch (e) { return; }
      var order = ds.map(function (d, i) { return i; });
      for (var i = order.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), x = order[i]; order[i] = order[j]; order[j] = x; }
      function clear() { if (cur) cur.classList.remove('tour'); cur = null; }
      function step() {
        if (document.hidden) return;
        clear(); cur = ds[order[k = (k + 1) % order.length]]; cur.classList.add('tour'); live.textContent = label(cur);
      }
      function start() { if (!timer) timer = window.setInterval(step, 2400); }
      function stop() { if (timer) { window.clearInterval(timer); timer = null; } clear(); live.textContent = base; }
      hm.addEventListener('mouseenter', stop); hm.addEventListener('focusin', stop);
      hm.addEventListener('touchstart', stop, { passive: true });
      hm.addEventListener('mouseleave', start);
      start();
    })();
    if (sel) sel.addEventListener('change', function () { var v = sel.value; sel.value = ''; go(v); });
  });

  /* pages */
  var views = $$('.view');
  var byId = {};
  views.forEach(function (v) { byId[v.getAttribute('data-view')] = v; });
  var navs = $$('[data-nav]');
  function setCurrent(pid) {
    navs.forEach(function (a) { if (a.getAttribute('data-nav') === pid) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
  }
  function show(pid, target) {
    if (!byId[pid]) pid = 'home';
    views.forEach(function (v) { v.hidden = v !== byId[pid]; });
    setCurrent(pid);
    body.setAttribute('data-page', pid);
    if (T.titles && T.titles[pid]) document.title = T.titles[pid];
    try { if (target && target.scrollIntoView) target.scrollIntoView(); else window.scrollTo(0, 0); } catch (e) {}
  }
  function openCat(c) { if (c && c.tagName === 'DETAILS') c.open = true; }
  function route() {
    var id = '';
    try { id = decodeURIComponent((location.hash || '').slice(1)); } catch (e) {}
    var target = id ? document.getElementById(id) : null;
    if (MULTI) { if (target && target.tagName === 'DETAILS') { openCat(target); try { target.scrollIntoView(); } catch (e) {} } return; }
    if (!target || id === 'home') { show('home'); return; }
    if (byId[id]) { show(id); return; }
    var v = target.closest ? target.closest('.view') : null;
    if (!v) { show('home'); return; }
    openCat(target);
    show(v.getAttribute('data-view'), target);
  }
  window.addEventListener('hashchange', route);
  $$('[data-open]').forEach(function (a) {
    a.addEventListener('click', function () {
      var c = document.getElementById(a.getAttribute('data-open'));
      if (!c) return;
      openCat(c);
      if (!MULTI) { var v = c.closest('.view'); if (v) show(v.getAttribute('data-view'), c); }
    });
  });

  /* each page: a filter box, tag chips, and for government websites the category list */
  views.forEach(function (v) {
    var input = $('[data-filter]', v);
    if (!input) return;
    var line = $('[data-fline]', v), miss = $('[data-miss]', v), tagBox = $('[data-tags]', v);
    var cats = $$('details.cat', v), catsBtn = $('[data-cats-toggle]', v);
    var tag = '', searching = false;

    function catsLabel() {
      if (!catsBtn) return;
      var allOpen = cats.every(function (c) { return c.open; });
      catsBtn.textContent = catsBtn.getAttribute(allOpen ? 'data-close-label' : 'data-open-label');
    }
    function syncCats(active) {
      if (active && !searching) cats.forEach(function (c) { c.setAttribute('data-was', c.open ? '1' : ''); });
      cats.forEach(function (c) {
        var left = 0;
        $$('[data-sub]', c).forEach(function (sub) {
          var n = $$('.o-row', sub).filter(function (r) { return !r.hidden; }).length;
          sub.hidden = n === 0; left += n;
        });
        c.hidden = active && left === 0;
        if (active) c.open = left > 0;
        else if (searching) c.open = c.getAttribute('data-was') === '1';
      });
      searching = active;
      if (catsBtn) catsBtn.hidden = active;
      catsLabel();
    }
    if (catsBtn) {
      catsBtn.hidden = false;
      catsBtn.addEventListener('click', function () {
        var allOpen = cats.every(function (c) { return c.open; });
        cats.forEach(function (c) { c.open = !allOpen; });
        catsLabel();
      });
      cats.forEach(function (c) { c.addEventListener('toggle', catsLabel); });
    }

    function apply() {
      var toks = tokens(input.value), active = toks.length > 0, n = 0;
      $$('.card:not(.add)', v).forEach(function (c) {
        var ok = (!active || hit(c.getAttribute('data-q') || '', toks)) && (!tag || c.getAttribute('data-tag') === tag);
        c.hidden = !ok; if (ok) n++;
      });
      $$('.o-row:not([data-clone]),.b-row[data-q]', v).forEach(function (r) {
        var ok = !active || hit(r.getAttribute('data-q') || '', toks);
        r.hidden = !ok; if (ok) n++;
      });
      $$('[data-rest]', v).forEach(function (r) { r.hidden = active; });
      if (cats.length) syncCats(active);
      if (line) { line.hidden = !active; if (active) line.textContent = fill(n === 1 ? T.shown1 : T.shownN, n, input.value.trim()); }
      if (miss) miss.hidden = !((active || tag) && n === 0);
    }

    if (tagBox) {
      var seen = [];
      $$('.card[data-tag]', v).forEach(function (c) { var t = c.getAttribute('data-tag'); if (t && seen.indexOf(t) < 0) seen.push(t); });
      if (seen.length > 1) seen.forEach(function (t) {
        var b = el('button', 'tag', t); b.type = 'button'; b.setAttribute('aria-pressed', 'false');
        b.addEventListener('click', function () {
          var on = tag === t; tag = on ? '' : t;
          $$('.tag', tagBox).forEach(function (x) { x.setAttribute('aria-pressed', String(!on && x === b)); });
          apply();
        });
        tagBox.appendChild(b);
      });
    }
    input.addEventListener('input', apply);
    v._input = input; v._apply = apply;
  });

  /* search over everything, on the home page */
  var q = $('#q'), form = $('#search-form'), results = $('#results'), rlist = $('#r-list'), rline = $('#result-line');
  var none = $('#no-results'), rest = $('[data-home-rest]'), clear = $('#r-clear');
  var INDEX = null, PAGES = T.pages || {};
  function loadIndex() {
    if (INDEX) return INDEX;
    var node = $('#gtn-index');
    try { INDEX = node ? JSON.parse(node.textContent) : []; } catch (e) { INDEX = []; }
    return INDEX;
  }
  function goFiltered(pid, text, ev) {
    if (MULTI) { try { sessionStorage.setItem('gtn-q', JSON.stringify({ p: pid, q: text })); } catch (e) {} return; }
    if (ev) ev.preventDefault();
    var v = byId[pid];
    if (v && v._input) { v._input.value = text; v._apply(); }
    if (location.hash === '#' + pid) show(pid); else location.hash = pid;
  }
  function search() {
    if (!q || !results) return 0;
    var toks = tokens(q.value);
    if (!toks.length) { results.hidden = true; if (rest) rest.hidden = false; return 0; }
    var idx = loadIndex(), groups = {}, total = 0, text = q.value.trim();
    idx.forEach(function (r) { if (hit(r[4], toks)) { (groups[r[0]] = groups[r[0]] || []).push(r); total++; } });
    while (rlist.firstChild) rlist.removeChild(rlist.firstChild);
    Object.keys(PAGES).forEach(function (pid) {
      var rows = groups[pid]; if (!rows) return;
      var p = PAGES[pid], g = el('div', 'r-group'), h = el('div', 'r-gh');
      var ico = el('span', 'ico sm ' + (p.tone || '')); ico.appendChild(icon(p.i)); h.appendChild(ico);
      h.appendChild(el('b', '', p.t)); h.appendChild(el('span', 'n', num(rows.length))); g.appendChild(h);
      rows.slice(0, 6).forEach(function (r) {
        var row = el('div', 'r-row'), b = el('b');
        if (r[3]) { var a = el('a', '', r[1]); a.href = r[3]; a.target = '_blank'; a.rel = 'noopener'; a.appendChild(icon('ext')); b.appendChild(a); }
        else b.textContent = r[1];
        row.appendChild(b); if (r[2]) row.appendChild(el('span', '', r[2])); g.appendChild(row);
      });
      var more = el('a', 'r-more', fill(T.seeAll || 'See all {n}', rows.length) + ' ');
      more.href = p.u; more.appendChild(icon('arrow'));
      more.addEventListener('click', function (ev) { goFiltered(pid, text, ev); });
      g.appendChild(more); rlist.appendChild(g);
    });
    rline.textContent = fill(total === 1 ? T.result1 : T.resultN, total, text);
    none.hidden = total > 0; results.hidden = false; if (rest) rest.hidden = true;
    return total;
  }
  function toResults() { try { if (results && results.scrollIntoView) results.scrollIntoView({ block: 'start' }); } catch (e) {} }
  if (q) q.addEventListener('input', search);
  if (form) form.addEventListener('submit', function (e) { e.preventDefault(); search(); toResults(); });
  $$('.try button').forEach(function (b) { b.addEventListener('click', function () { q.value = b.textContent; search(); toResults(); }); });
  if (clear) clear.addEventListener('click', function () { q.value = ''; search(); try { q.focus(); } catch (e) {} });

  /* a filter handed over from the home page search (multi-file build) */
  if (MULTI) {
    try {
      var saved = JSON.parse(sessionStorage.getItem('gtn-q') || 'null');
      sessionStorage.removeItem('gtn-q');
      var cur = byId[body.getAttribute('data-page')];
      if (saved && cur && saved.p === body.getAttribute('data-page') && cur._input) { cur._input.value = saved.q; cur._apply(); }
    } catch (e) {}
  }
  route();

  /* installable app, on the live site only: an offline copy, and an Install button in the menu when the browser offers one */
  if (T.sw && 'serviceWorker' in navigator) {
    window.addEventListener('load', function () { try { navigator.serviceWorker.register(T.sw).catch(function () {}); } catch (e) {} });
  }
  var offer = null, ibs = $$('[data-install]');
  window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); offer = e; ibs.forEach(function (b) { b.hidden = false; }); });
  window.addEventListener('appinstalled', function () { offer = null; ibs.forEach(function (b) { b.hidden = true; }); });
  ibs.forEach(function (b) {
    b.addEventListener('click', function () { if (!offer) return; try { offer.prompt(); } catch (e) {} offer = null; ibs.forEach(function (x) { x.hidden = true; }); });
  });
  /* home numbers: the tiles rise in one after another and count up when they come into view, unless the reader asked for less motion */
  (function () {
    var els = $$('[data-count]'), list = $('.h-stats');
    if (!els.length || !window.requestAnimationFrame) return;
    try { if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return; } catch (e) { return; }
    var ne = document.documentElement.lang === 'ne', D = '\u0966\u0967\u0968\u0969\u096A\u096B\u096C\u096D\u096E\u096F';
    function fmt(n) { var s = String(n); return ne ? s.replace(/[0-9]/g, function (d) { return D.charAt(+d); }) : s; }
    var t0 = null, dur = 1100, done = false;
    function step(ts) {
      if (t0 === null) t0 = ts;
      var p = Math.min(1, (ts - t0) / dur), k = 1 - Math.pow(1 - p, 3);
      els.forEach(function (b) { b.textContent = fmt(Math.round(+b.getAttribute('data-count') * k)); });
      if (p < 1) window.requestAnimationFrame(step);
    }
    function run() { if (done) return; done = true; if (list) list.classList.add('in'); window.requestAnimationFrame(step); }
    if (list && 'IntersectionObserver' in window) {
      list.classList.add('pre');
      els.forEach(function (b) { b.textContent = fmt(0); });
      var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { run(); io.disconnect(); } }); }, { threshold: 0.2 });
      io.observe(list);
    } else run();
  })();

  /* the search box types example searches until the reader uses it; "/" jumps to it */
  (function () {
    var q = $('#q');
    if (!q) return;
    document.addEventListener('keydown', function (e) {
      if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey) return;
      var a = document.activeElement, tag = a && a.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (a && a.isContentEditable)) return;
      var home = q.closest ? q.closest('.view') : null;
      if (home && home.hidden) return;
      e.preventDefault(); try { q.focus(); } catch (x) {}
    });
    var words = $$('.try button').map(function (b) { return b.textContent; });
    if (words.length < 2 || !window.setTimeout) return;
    try { if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return; } catch (e) { return; }
    var base = q.getAttribute('placeholder') || '', w = 0, n = 0, dir = 1, timer = null, on = false;
    function chars(s) { return Array.from ? Array.from(s) : s.split(''); }
    function tick() {
      if (!on) return;
      var c = chars(words[w]);
      n += dir;
      q.setAttribute('placeholder', c.slice(0, n).join('') + (dir > 0 && n < c.length ? '\u258F' : ''));
      var wait = dir > 0 ? 95 : 40;
      if (dir > 0 && n >= c.length) { dir = -1; wait = 1500; }
      else if (dir < 0 && n <= 0) { dir = 1; w = (w + 1) % words.length; wait = 350; }
      timer = window.setTimeout(tick, wait);
    }
    function start() { if (on || q.value) return; on = true; n = 0; dir = 1; timer = window.setTimeout(tick, 1200); }
    function stop() { on = false; if (timer) window.clearTimeout(timer); timer = null; q.setAttribute('placeholder', base); }
    q.addEventListener('focus', stop);
    q.addEventListener('blur', function () { start(); });
    start();
  })();
  /* key figures above the greeting: the next one slides in every few seconds; it waits while the pointer or the keyboard is on it */
  (function () {
    var box = $('[data-facts]');
    if (!box) return;
    var fx = $$('.fx', box), i = 0, hold = false;
    if (fx.length < 2) return;
    try { if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return; } catch (e) { return; }
    ['mouseenter', 'focusin'].forEach(function (n) { box.addEventListener(n, function () { hold = true; }); });
    ['mouseleave', 'focusout'].forEach(function (n) { box.addEventListener(n, function () { hold = false; }); });
    window.setInterval(function () {
      if (hold || document.hidden) return;
      var a = fx[i], b = fx[i = (i + 1) % fx.length];
      a.classList.remove('on'); a.classList.add('out');
      b.classList.remove('out'); b.classList.add('on');
      window.setTimeout(function () { a.classList.remove('out'); }, 600);
    }, 3200);
  })();
})();
