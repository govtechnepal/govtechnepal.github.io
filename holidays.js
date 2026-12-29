/* GovTech Nepal, public holidays: the next one by the date in Nepal, the filters of the list, share and print. Nothing chosen here leaves the device. */
(function () {
  'use strict';
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); }, $ = function (s, r) { return (r || document).querySelector(s); };
  var root = $('[data-hl]'), src = root && $('[data-hl-data]', root); if (!src) return;
  var D = JSON.parse(src.textContent), W = D.w;
  var num = function (n) { return D.ne ? String(n).replace(/\d/g, function (d) { return '\u0966\u0967\u0968\u0969\u096A\u096B\u096C\u096D\u096E\u096F'.charAt(+d); }) : String(n); };
  /* the date in Nepal, whatever the clock's own zone: 5 hours 45 minutes ahead of UTC all year */
  function today() { return new Date(Date.now() + 345 * 60000).toISOString().slice(0, 10); }
  function apart(a, b) { return Math.round((Date.parse(b) - Date.parse(a)) / 864e5); }
  var box = $('[data-hl-next]', root), now = today(), at = null;
  function put(k, v) { var x = $('[data-hl-' + k + ']', box); if (x) x.textContent = v; }
  function next(l) {
    at = l.filter(function (x) { return x[1] >= now; })[0] || null;
    var acts = $('.hl-acts', box); if (acts) acts.hidden = !at;
    if (!at) { put('k', W.next); put('n', W.over); ['bs', 'ad', 'f', 's'].forEach(function (k) { put(k, ''); }); return; }
    var n = apart(now, at[0]);
    put('k', n <= 0 ? W.today : n === 1 ? W.tomorrow : W['in'].replace('{n}', num(n)));
    put('n', at[2]); put('bs', at[3]); put('ad', at[4]); put('f', at[5]); put('s', at[7] ? W.open : '');
    var c = $('[data-hl-cal]', box); if (c) c.setAttribute('href', c.getAttribute('href').replace(/[^\/]+\.ics$/, at[6] + '.ics'));
  }
  next(D.l.filter(function (x) { return x[8]; }));
  /* a page left open past midnight in Nepal names the right day when it is looked at again */
  document.addEventListener('visibilitychange', function () { var d = today(); if (!document.hidden && d !== now) { now = d; if (list) list(); else next(D.l.filter(function (x) { return x[8]; })); } });

  var items = $$('.hl-i', root), list = null; if (!items.length) return;
  var q = $('[data-hl-q]', root), chips = $$('[data-hl-pick]', root), dist = $('[data-hl-dist]', root), grp = $('[data-hl-group]', root), past = $('[data-hl-past]', root), none = $('[data-hl-none]', root);
  var pick = 'wide', old = false;
  var norm = function (s) { return String(s).toLowerCase().normalize('NFC').replace(/[\u200B-\u200D]/g, '').replace(/[.,;:()\/-]+/g, ' ').replace(/[\u0966-\u096F]/g, function (d) { return d.charCodeAt(0) - 0x966; }).replace(/\s+/g, ' ').trim(); };
  items.forEach(function (x) { x._s = norm(x.getAttribute('data-s')); });
  var has = function (x, k, v) { return (' ' + (x.getAttribute(k) || '') + ' ').indexOf(' ' + v + ' ') >= 0; };
  /* does this holiday concern the reader's choice? A nationwide one does, unless it is on another day in the chosen district */
  function mine(x) {
    if (!pick) return true;
    if (x.hasAttribute('data-work')) return false;
    var d = dist.value, g = grp.value;
    if (x.hasAttribute('data-all')) return !d || !x.hasAttribute('data-d') || has(x, 'data-d', d);
    return !!(d && has(x, 'data-d', d)) || !!(g && has(x, 'data-g', g));
  }
  list = function () {
    var w = norm(q.value).split(' ').filter(Boolean), n = 0, gone = 0;
    items.forEach(function (x) {
      var on = w.length ? w.every(function (k) { return x._s.indexOf(k) >= 0; }) : mine(x), done = x.getAttribute('data-b') < now;
      if (on && done && !w.length) { gone++; if (!old) on = false; }
      x.hidden = !on; x.classList.toggle('done', done); if (on) n++;
    });
    $$('.hl-m', root).forEach(function (m) { m.hidden = !$('.hl-i:not([hidden])', m); });
    chips.forEach(function (c) { c.setAttribute('aria-pressed', String(!w.length && c.getAttribute('data-hl-pick') === pick)); });
    none.hidden = n > 0; past.hidden = !gone || !!w.length; past.setAttribute('aria-pressed', String(old));
    /* the card on top follows the choice of district and group too */
    var ids = {}; items.forEach(function (x) { if (pick ? mine(x) : x.hasAttribute('data-all')) ids[x.getAttribute('data-id')] = 1; });
    next(D.l.filter(function (x) { return ids[x[6]]; }));
  };
  q.addEventListener('input', list);
  chips.forEach(function (c) { c.addEventListener('click', function () { pick = c.getAttribute('data-hl-pick'); q.value = ''; if (!pick) { dist.value = ''; grp.value = ''; } list(); }); });
  [dist, grp].forEach(function (s) { s.addEventListener('change', function () { pick = 'wide'; q.value = ''; list(); }); });
  past.addEventListener('click', function () { old = !old; list(); });
  var pr = $('[data-hl-print]', root); if (window.print) { pr.hidden = false; pr.addEventListener('click', function () { window.print(); }); }
  var sh = $('[data-hl-share]', root);
  if (sh) {
    sh.hidden = false;
    sh.addEventListener('click', function () {
      if (!at) return;
      var u = location.href.split(/[?#]/)[0], text = at[2] + '\n' + at[3] + ' (' + at[4] + ')\n' + at[5], sp = $('span', sh), was = sp.textContent;
      if (navigator.share) { navigator.share({ title: at[2], text: text, url: u }).catch(function () {}); return; }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text + '\n' + u).then(function () { sp.textContent = W.copied; setTimeout(function () { sp.textContent = was; }, 1600); }, function () { window.prompt('', u); });
      else window.prompt('', u);
    });
  }
  /* a holiday picked in the site's search */
  try { var g = JSON.parse(sessionStorage.getItem('gtn-q') || 'null'); if (g && g.p === 'holidays') { sessionStorage.removeItem('gtn-q'); var ho = $('.ho-t', root); if (ho && ho.textContent === g.q) window.gtnHo = 1; else q.value = g.q || ''; } } catch (e) {}
  list();
})();

/* offices that stay open on public holidays: which day comes next for each, the filters, and the first few before "show all" */
(function () {
  'use strict';
  var root = document.querySelector('[data-ho]'); if (!root) return;
  var $$ = function (s, r) { return [].slice.call((r || root).querySelectorAll(s)); };
  var W = JSON.parse(root.getAttribute('data-ho-w')), first = +root.getAttribute('data-ho-first'), kind = '', all = false;
  if (window.matchMedia && window.matchMedia('(max-width:679px)').matches) first = Math.ceil(first / 2);
  var items = $$('.ho-i'), chips = $$('[data-ho-k]'), dist = root.querySelector('[data-ho-dist]'), more = root.querySelector('[data-ho-all]'), none = root.querySelector('[data-ho-none]');
  function day(n) { return new Date(Date.now() + 345 * 60000 + (n || 0) * 864e5).toISOString().slice(0, 10); }
  function draw() {
    var now = day(), next = day(1), n = 0, hid = 0, whole = all || kind || dist.value;
    $$('[data-ho-b]').forEach(function (s) { s.hidden = s.getAttribute('data-ho-b') < now; });
    items.forEach(function (x) {
      var ds = x.getAttribute('data-days').split(' ').filter(function (d) { return d && d >= now; }), daily = x.hasAttribute('data-daily'), p = x.querySelector('[data-ho-p]');
      if (!daily) { p.textContent = ds[0] === now ? W.today : ds[0] === next ? W.tomorrow : ''; }
      var on = (daily || ds.length || x.querySelector('.ho-d span:not([data-ho-b])')) && (!kind || x.getAttribute('data-k') === kind) && (!dist.value || x.getAttribute('data-d') === dist.value);
      if (on && !whole && n >= first) { on = false; hid++; }
      x.hidden = !on; if (on) n++;
    });
    chips.forEach(function (c) { c.setAttribute('aria-pressed', String(c.getAttribute('data-ho-k') === kind)); });
    more.hidden = !hid; none.hidden = n > 0;
  }
  chips.forEach(function (c) { c.addEventListener('click', function () { kind = c.getAttribute('data-ho-k'); if (!kind) dist.value = ''; draw(); }); });
  dist.addEventListener('change', function () { kind = ''; draw(); });
  more.addEventListener('click', function () { all = true; draw(); });
  document.addEventListener('visibilitychange', function () { if (!document.hidden) draw(); });
  window.addEventListener('beforeprint', function () { all = true; draw(); });
  draw();
  if (window.gtnHo && root.scrollIntoView) root.scrollIntoView();
})();
