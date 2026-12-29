/* The phone design (phone.css): search that fills the screen, one kind of office at a time, Back and Share in the top bar.
   Runs after home.js and uses its search, its cards and its words. On anything wider than a phone it only serves the search button in the bar below. */
(function () {
  'use strict';
  var d = document, w = window, root = d.documentElement, body = d.body, T = w.GTN || {}, NE = root.lang === 'ne', L = NE ? 1 : 0;
  if (!w.matchMedia || !w.matchMedia('(max-width:759.98px)').matches) {   /* a tablet has the same bar below: its search button leads to the field on the home page */
    var q0 = d.getElementById('q');
    if (q0) {
      if (/[?&]k=1\b/.test(w.location.search)) { try { w.history.replaceState(null, '', w.location.pathname); } catch (e) {} q0.focus(); }
      d.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('[data-m-search]'); if (a && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); q0.focus(); } });
    }
    return;
  }
  var page = body.getAttribute('data-page') || '';
  var W = { all: ['All', 'सबै'], pop: ['People search for', 'धेरैले खोज्ने'], ask: ['Ask', 'सोध्नुहोस्'], askS: ['Answers from this site only', 'यही साइटका विवरणबाट मात्र उत्तर'],
    back: ['Back', 'पछाडि'], faq: ['All questions', 'सबै प्रश्न'], home: ['Home', 'गृहपृष्ठ'], svc: ['Services', 'सेवा'], find: ['Search', 'खोज'], forms: ['Forms', 'निवेदन'], menu: ['Menu', 'मेनु'], nav: ['Quick navigation', 'छिटो नेभिगेसन'] };
  function $(s, r) { return (r || d).querySelector(s); }
  function all(s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); }
  function mk(tag, cls, text) { var e = d.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function icon(n) { var s = d.createElementNS('http://www.w3.org/2000/svg', 'svg'), u = d.createElementNS('http://www.w3.org/2000/svg', 'use'); s.setAttribute('class', 'i'); s.setAttribute('aria-hidden', 'true'); u.setAttribute('href', '#i-' + n); s.appendChild(u); return s; }
  function top() { try { w.scrollTo(0, 0); } catch (e) {} }
  function state() { try { return w.history.state || {}; } catch (e) { return {}; } }
  root.classList.add('m-js');

  /* ---------------------------------------------------------------- the bottom bar on the pages that carry none (one office, one system) */
  if (!$('nav.tabbar') && T.pages && T.pages.home && T.pages.home.u != null) {
    var P = T.pages, bar = mk('nav', 'tabbar'), h = P.home.u;
    bar.setAttribute('aria-label', W.nav[L]);
    [['home', h, W.home], ['card', P.services.u, W.svc], ['search', h + (h.indexOf('?') < 0 ? '?k=1' : '&k=1'), W.find], ['doc', P.forms.u, W.forms], ['grid', P.directory.u, W.menu]].forEach(function (x, i) {
      var a = mk('a', 'tb' + (i === 2 ? ' tb-s' : '')), s = mk('span', 'tb-i'); a.href = x[1]; s.appendChild(icon(x[0])); a.appendChild(s); a.appendChild(mk('span', '', x[2][L]));
      bar.appendChild(a);
    });
    body.appendChild(bar);
  }

  /* ---------------------------------------------------------------- the top bar */
  function sameSiteBefore() {   /* is the entry before this one a page of this site? */
    var n = w.navigation;
    try { if (n && n.entries && n.currentEntry) return n.currentEntry.index > 0; } catch (e) {}
    try { return !!d.referrer && new URL(d.referrer).origin === w.location.origin && w.history.length > 1; } catch (e) { return false; }
  }
  var bk = $('.m-back'), tt = $('.m-t'), t0 = tt ? tt.textContent : '';
  if (bk) bk.addEventListener('click', function (e) {
    if (e.ctrlKey || e.metaKey || e.shiftKey) return;
    if (root.classList.contains('m-cat') && !state().gtnCat) { e.preventDefault(); leaveCat(); return; }   /* came straight to one kind of office: Back shows the kinds */
    if (sameSiteBefore()) { e.preventDefault(); w.history.back(); }
  });
  var shr = $('[data-m-share]');
  if (shr) shr.addEventListener('click', function () {
    var c = $('link[rel=canonical]'), u = c && page !== 'websites' ? c.href : w.location.href.replace(/#.*$/, ''), t = d.title;
    if (w.navigator.share) { try { w.navigator.share({ title: t, url: u }).catch(function () {}); } catch (e) {} return; }
    try { w.navigator.clipboard.writeText(u).then(function () { var o = shr.getAttribute('data-ok'); if (tt) { var was = tt.textContent; tt.textContent = o; w.setTimeout(function () { tt.textContent = was; }, 1600); } }); } catch (e) {}
  });

  /* ---------------------------------------------------------------- search fills the screen */
  var q = $('#q'), form = $('#search-form'), pop = $('#s-pop');
  function searchOn() { return root.classList.contains('m-s'); }
  function openSearch() {
    if (!q || searchOn()) return;
    root.classList.add('m-s');
    try { w.history.pushState({ gtnS: 1 }, ''); } catch (e) {}
    if (d.activeElement !== q) { try { q.focus({ preventScroll: true }); } catch (e) {} }
  }
  function shutSearch() {
    if (!searchOn()) return;
    root.classList.remove('m-s'); root.style.removeProperty('--m-kb');
    q.blur(); if (pop) pop.hidden = true; q.setAttribute('aria-expanded', 'false');
  }
  if (q && form && pop) {
    var x = mk('button', 'm-back m-s-x'); x.type = 'button'; x.setAttribute('aria-label', W.back[L]);
    x.innerHTML = '<svg class="i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 4.500 7.500 12l7.500 7.500"/></svg>';
    form.insertBefore(x, form.firstChild);
    x.addEventListener('click', function () { if (state().gtnS) w.history.back(); else shutSearch(); });
    q.addEventListener('focus', openSearch);
    w.addEventListener('popstate', function () { if (!state().gtnS && !state().gtnDlg) shutSearch(); });
    d.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('[data-m-search]'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); openSearch(); });
    if (/[?&]k=1\b/.test(w.location.search)) { try { w.history.replaceState(null, '', w.location.pathname); } catch (e) {} openSearch(); }
    pop.addEventListener('scroll', function () { if (d.activeElement === q && w.navigator.maxTouchPoints) q.blur(); }, { passive: true });   /* the keyboard makes room for the results */
    if (w.visualViewport) w.visualViewport.addEventListener('resize', function () { if (searchOn()) root.style.setProperty('--m-kb', Math.max(0, w.innerHeight - w.visualViewport.height) + 'px'); });
    var kind = '';
    var dress = function () {
      if (pop.querySelector('.m-idle,.m-chips') || !pop.firstChild) return;
      pop.classList.remove('m-one');
      var heads = all('.s-gh', pop), line = $('.s-line', pop);
      if (!line && !q.value.trim()) {   /* nothing typed yet: what others look for, and the helper */
        var tip = $('.s-tip', pop); if (tip) tip.parentNode.removeChild(tip);
        var tries = all('.try button'), hd = mk('p', 's-gh'), ul = mk('ul', 'm-idle'); hd.appendChild(mk('span', '', W.pop[L]));
        tries.slice(0, 7).forEach(function (b) { var li = mk('li'), c = mk('button'); c.type = 'button'; c.appendChild(icon('search')); c.appendChild(mk('span', '', b.textContent)); c.addEventListener('click', function () { q.value = b.textContent; q.dispatchEvent(new Event('input', { bubbles: true })); }); li.appendChild(c); ul.appendChild(li); });
        pop.appendChild(hd); pop.appendChild(ul);
        if (T.ask) {
          var ak = mk('button', 'm-ask'), sp = mk('span'); ak.type = 'button'; ak.appendChild(icon('chat')); sp.appendChild(mk('b', '', W.ask[L])); sp.appendChild(mk('small', '', W.askS[L])); ak.appendChild(sp);
          ak.addEventListener('click', function () { if (w.GTN_ask) w.GTN_ask(''); }); pop.appendChild(ak);
        }
        return;
      }
      var part = null, parts = [];
      Array.prototype.forEach.call(pop.children, function (n) { if (n.classList.contains('s-gh')) { part = { h: n, n: [n] }; parts.push(part); } else if (part) part.n.push(n); });
      parts.forEach(function (p) { var it = p.n.filter(function (n) { return n.classList.contains('s-item'); }).pop(); if (it) it.classList.add('m-last'); });
      if (parts.length < 2) return;
      var row = mk('div', 'm-chips'); row.setAttribute('role', 'group');
      function pick(name) {
        kind = name;
        parts.forEach(function (p) { var off = !!name && p.name !== name; p.n.forEach(function (n) { n.classList.toggle('m-off', off); }); });
        pop.classList.toggle('m-one', !!name);
        all('button', row).forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-k') === name)); });
      }
      function chip(name, n) { var b = mk('button', '', name || W.all[L]); b.type = 'button'; b.setAttribute('data-k', name); if (n) { b.appendChild(d.createTextNode(' ')); b.appendChild(mk('small', '', n)); } b.addEventListener('click', function () { pick(name); }); row.appendChild(b); }
      chip('', '');
      parts.forEach(function (p) { var s = $('span', p.h), i = $('i', p.h); p.name = s ? s.textContent : ''; chip(p.name, i ? i.textContent : ''); });
      pop.insertBefore(row, pop.firstChild);
      pick(parts.some(function (p) { return p.name === kind; }) ? kind : '');
    };
    if (w.MutationObserver) new MutationObserver(function () { if (searchOn()) dress(); }).observe(pop, { childList: true });
    w.GTN_dress = dress;
  }

  /* ---------------------------------------------------------------- offices: one kind at a time */
  var view = page === 'websites' ? $('[data-view=websites]') : null, base = w.location.pathname;
  function leaveCat() {
    root.classList.remove('m-cat'); all('.cat.m-on').forEach(function (c) { c.classList.remove('m-on'); });
    if (tt) tt.textContent = t0;
    if (/[?&]type=/.test(w.location.search)) { try { w.history.replaceState(null, '', base); } catch (e) {} }
    top();
  }
  function enterCat(id, push, href) {
    var c = d.getElementById('cat-' + id); if (!c) return false;
    all('.cat.m-on').forEach(function (o) { o.classList.remove('m-on'); });
    c.classList.add('m-on'); c.open = true; root.classList.add('m-cat');
    var b = $('.c-t b', c); if (tt && b) tt.textContent = b.firstChild.nodeValue.trim();
    if (push) { try { w.history.pushState({ gtnCat: id }, '', href); } catch (e) {} }
    top(); return true;
  }
  if (view) {
    var kindOf = function () { var m = /[?&]type=([a-z]+)/.exec(w.location.search); return m ? m[1] : ''; };
    view.addEventListener('click', function (e) {
      var a = e.target.closest('.lv[data-open]'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (enterCat(a.getAttribute('data-open').replace('cat-', ''), true, a.getAttribute('href'))) { e.preventDefault(); e.stopPropagation(); }
    }, true);
    w.addEventListener('popstate', function () { if (state().gtnDlg) return; var k = kindOf(); if (k) { if (!root.classList.contains('m-cat')) enterCat(k); } else if (root.classList.contains('m-cat')) leaveCat(); });
    if (kindOf()) enterCat(kindOf());
    var f = $('[data-filter]', view);
    if (f) { var sync = function () { root.classList.toggle('m-q', !!f.value.trim()); }; f.addEventListener('input', sync); sync(); }
  }

  /* ---------------------------------------------------------------- home: the first questions, the rest on a tap */
  var fq = $('.s-faq');
  if (fq) {
    var qs = all('.fq', fq);
    if (qs.length > 5) {
      qs.forEach(function (x, i) { if (i > 3) x.hidden = true; });
      var mb = mk('button', 'm-more', W.faq[L]); mb.type = 'button';
      mb.addEventListener('click', function () { qs.forEach(function (x) { x.hidden = false; }); mb.parentNode.removeChild(mb); });
      qs[qs.length - 1].parentNode.appendChild(mb);
    }
  }
})();
