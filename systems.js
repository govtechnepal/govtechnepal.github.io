/* GovTech Nepal, government systems: search and filter of the list, the card as a pop-up (from the list and from the home page) at the system's own address, sharing. */
(function () {
  'use strict';
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); }, $ = function (s, r) { return (r || document).querySelector(s); };
  function share(root, url) {
    var b = $('[data-sy-share]', root); if (!b) return;
    b.hidden = false;
    b.addEventListener('click', function () {
      var sp = $('span', b), old = sp.textContent, u = url.split(/[?#]/)[0];
      function ok() { sp.textContent = b.getAttribute('data-copied'); setTimeout(function () { sp.textContent = old; }, 1600); }
      if (navigator.share) { navigator.share({ title: $('h1,h2', root).textContent, url: u }).catch(function () {}); return; }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(ok, function () { window.prompt('', u); }); else window.prompt('', u);
    });
  }
  var own = $('main [data-sy-card]'); if (own) share(own, location.href);
  var root = $('[data-sy]'); if (!root) return;

  /* search and filter */
  var q = $('[data-sy-q]', root), chips = $$('[data-sy-pick]', root), tiles = $$('.sy-tile', root), count = $('[data-sy-n]', root), none = $('[data-sy-none]', root);
  var ne = document.documentElement.lang === 'ne', pick = '', sel = $('[data-sy-min]', root), min = '', STEP = 60, max = STEP, more = null;
  var num = function (n) { return ne ? String(n).replace(/\d/g, function (d) { return '\u0966\u0967\u0968\u0969\u096A\u096B\u096C\u096D\u096E\u096F'.charAt(+d); }) : String(n); };
  var norm = function (s) { return String(s).toLowerCase().normalize('NFC').replace(/[\u200B-\u200D]/g, '').replace(/[.,;:()\/-]+/g, ' ').replace(/\s+/g, ' ').trim(); };
  tiles.forEach(function (t) { t._s = norm(t.getAttribute('data-s')); });
  if (!q) tiles = $$('[data-sy-tile]', root);                      /* the home page has the tiles alone */
  function list() {
    var w = norm(q.value).split(' ').filter(Boolean), n = 0;
    root.setAttribute('data-pick', w.length ? '' : pick);          /* a search looks through every system */
    tiles.forEach(function (t) {
      var on = w.length ? w.every(function (x) { return t._s.indexOf(x) >= 0; }) : (!pick || (pick === 'app' ? t.hasAttribute('data-app') : t.getAttribute('data-for') === pick)) && (!min || t.getAttribute('data-min') === min);
      if (on) n++; t.hidden = !on || n > max;
    });
    chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c.getAttribute('data-sy-pick') === (w.length ? '' : pick))); });
    count.textContent = n === 1 ? root.getAttribute('data-n1') : root.getAttribute('data-n').replace('{n}', num(n)); none.hidden = n > 0;
    if (more) { more.hidden = n <= max; more.textContent = root.getAttribute('data-more').replace('{n}', num(n - max)); }
  }
  function fresh() { max = STEP; list(); }
  if (q) q.addEventListener('input', function () { if (sel && q.value) { sel.value = ''; min = ''; } fresh(); });
  if (q) {
    more = document.createElement('button'); more.type = 'button'; more.className = 'btn line sy-more'; more.hidden = true;
    more.addEventListener('click', function () { var f = tiles.filter(function (t) { return !t.hidden; }).length; max += STEP; list(); var t = tiles.filter(function (x) { return !x.hidden; })[f]; if (t) t.focus({ preventScroll: true }); });
    none.parentNode.insertBefore(more, none);
  }
  chips.forEach(function (c) { c.addEventListener('click', function () { pick = c.getAttribute('data-sy-pick'); q.value = ''; fresh(); }); });
  if (sel) sel.addEventListener('change', function () { min = sel.value; q.value = ''; fresh(); });

  /* the card: read from the system's own page, so there is one copy of it; if that fails the link simply opens */
  var kept = {}, dlg = null, box, last = null, home = location.href;
  function get(u) {
    if (!kept[u]) kept[u] = fetch(u).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (h) {
      var d = new DOMParser().parseFromString(h, 'text/html'), c = d.querySelector('[data-sy-card]'); if (!c) throw 0;
      $$('a[href]', c).forEach(function (a) { a.setAttribute('href', new URL(a.getAttribute('href'), u).href); });
      $$('img[src]', c).forEach(function (i) { i.setAttribute('src', new URL(i.getAttribute('src'), u).href); });
      return { card: c, title: d.title };
    });
    kept[u].catch(function () { delete kept[u]; });
    return kept[u];
  }
  function shell() {
    if (dlg) return;
    dlg = document.createElement('dialog'); dlg.className = 'dlg'; dlg.setAttribute('aria-modal', 'true');
    var bar = document.createElement('div'), p = document.createElement('p'), x = document.createElement('button');
    bar.className = 'dlg-bar'; p.className = 'dlg-crumbs'; p.textContent = root.getAttribute('data-title') || ($('.ph .crumbs span:last-child') || {}).textContent || '';
    x.type = 'button'; x.className = 'dlg-x'; x.setAttribute('aria-label', root.getAttribute('data-close'));
    x.innerHTML = '<svg class="i" aria-hidden="true" focusable="false"><use href="#i-close"/></svg>';
    box = document.createElement('div'); box.className = 'dlg-body';
    bar.appendChild(p); bar.appendChild(x); dlg.appendChild(bar); dlg.appendChild(box); document.body.appendChild(dlg);
    x.addEventListener('click', leave);
    dlg.addEventListener('click', function (ev) { if (ev.target === dlg) leave(); });
    dlg.addEventListener('cancel', function (ev) { ev.preventDefault(); leave(); });
  }
  var title = document.title;
  function open(u, o) {
    shell(); box.textContent = ''; var c = document.importNode(o.card, true); box.appendChild(c); share(c, u);
    if (!dlg.hasAttribute('open')) { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', ''); }
    document.body.classList.add('dlg-on'); document.title = o.title; dlg.scrollTop = box.scrollTop = 0;
    var h = $('h1', c); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); }
  }
  function shut() {
    if (!dlg || !dlg.hasAttribute('open')) return;
    if (dlg.close) dlg.close(); else dlg.removeAttribute('open');
    document.body.classList.remove('dlg-on'); document.title = title; if (last) last.focus({ preventScroll: true });
  }
  function leave() { if (history.state && history.state.sy) history.back(); else shut(); }
  tiles.forEach(function (t) {
    var u = t.href;                                                /* full address, taken before any address change */
    ['pointerenter', 'focus', 'touchstart'].forEach(function (k) { t.addEventListener(k, function () { get(u).catch(function () {}); }, { passive: true }); });
    t.addEventListener('click', function (ev) {
      if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button) return;
      ev.preventDefault(); last = t;
      get(u).then(function (o) { history.pushState({ sy: u }, '', u); open(u, o); }, function () { location.href = u; });
    });
  });
  window.addEventListener('popstate', function () {
    var u = history.state && history.state.sy;
    if (u) get(u).then(function (o) { open(u, o); }, function () { location.href = u; }); else shut();
  });
  if (history.state && history.state.sy) history.replaceState(null, '', home);
  if (!q) return;
  /* words searched on another page come in the browser's own memory, never in the address */
  try { q.value = new URLSearchParams(location.search).get('q') || ''; } catch (e) {}      /* a shared address with ?q=word opens the list with that search */
  try { var g = JSON.parse(sessionStorage.getItem('gtn-q') || 'null'); if (g && g.p === 'systems') { sessionStorage.removeItem('gtn-q'); q.value = g.q || ''; } } catch (e) {}
  list();
})();
