/* GovTech Nepal, policies: search and filters over every document, a document as a pop-up at its own address, sharing. */
(function () {
  'use strict';
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); }, $ = function (s, r) { return (r || document).querySelector(s); };
  function share(root, url) {
    var b = $('[data-pshare]', root); if (!b) return;
    b.hidden = false;
    b.addEventListener('click', function () {
      var sp = $('span', b), old = sp.textContent, u = url.split(/[?#]/)[0];
      function ok() { sp.textContent = b.getAttribute('data-copied'); setTimeout(function () { sp.textContent = old; }, 1600); }
      if (navigator.share) { navigator.share({ title: $('h1', root).textContent, url: u }).catch(function () {}); return; }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(ok, function () { window.prompt('', u); }); else window.prompt('', u);
    });
  }
  var root = $('[data-pol]'), own = $('main [data-pcard]');
  if (own) share(own, location.href);
  if (!root) return;                                                /* a document's own page: its links simply lead on */
  var T = JSON.parse(root.getAttribute('data-t')), ne = document.documentElement.lang === 'ne', EXT = /\.html$/;
  var num = function (n) { return ne ? String(n).replace(/\d/g, function (d) { return '\u0966\u0967\u0968\u0969\u096A\u096B\u096C\u096D\u096E\u096F'.charAt(+d); }) : String(n); };

  /* ---- search and filters */
  var form = $('[data-pb]'), q = $('[data-pq]'), sel = {}, box = $('[data-pr]', root), map = $('[data-pmap]', root), list = $('[data-pls]', root), count = $('[data-pn]', root), none = $('[data-pnone]', root);
  $$('[data-pf]', form).forEach(function (s) { sel[s.getAttribute('data-pf')] = s; });
  var here = root.getAttribute('data-topic'), IX = null, wait = null;
  var ext = EXT.test(($('[data-pm]') || { href: '' }).getAttribute('href') || '') ? '.html' : '', base = new URL(($('[data-pm]') || document.createElement('a')).href || 'policies/x', location.href).href.replace(/[^\/]*$/, '');
  var norm = function (s) {
    return String(s).toLowerCase().normalize('NFC').replace(/[\u0966-\u096F]/g, function (d) { return d.charCodeAt(0) - 0x966; }).replace(/[\u200B-\u200D]/g, '').replace(/[.,;:()"\u201C\u201D\/-]+/g, ' ').replace(/\s+/g, ' ').trim();
  };
  function load() {
    if (!wait) wait = fetch(root.getAttribute('data-ix')).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) {
      IX = d; d.rows.forEach(function (r) { r.w = norm(r[10]); r.n = norm(r[1] + ' ' + r[2]); r.s = norm(r[3]); }); return d;
    });
    wait.catch(function () { wait = null; });
    return wait;
  }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function row(r) {
    var g = T.grp[r[5]], li = el('li'), a = el('a', 'pm-l g-' + g), t = el('span', 't');
    a.href = base + r[0] + ext;
    a.appendChild(el('span', 'y', r[7] || '\u00A0')); t.appendChild(el('b', '', r[1]));
    var st = T.g[r[5]], meta = r[8].split(' \u00B7 ');
    if (g !== 'now' && meta[0] !== st) meta.splice(1, 0, st);
    t.appendChild(el('small', '', meta.join(' \u00B7 '))); if (r[9]) t.appendChild(el('span', 'up', r[9]));
    a.appendChild(t); li.appendChild(a); return li;
  }
  /* how well a row answers: the short name, the start of the name, a word of the name, anything else; what is in force comes first */
  function score(r, w, whole) {
    var s = 0, sp = ' ' + r.n;
    if (r.s && (r.s === whole || (' ' + r.s + ' ').indexOf(' ' + whole + ' ') >= 0)) s += 9;
    if (r.n.indexOf(whole) === 0) s += 6; else if (sp.indexOf(' ' + whole) >= 0) s += 4;
    w.forEach(function (x) { if (sp.indexOf(' ' + x) >= 0) s += 2; else if (r.n.indexOf(x) >= 0) s += 1; });
    var g = T.grp[r[5]]; return s + (g === 'now' ? 1.5 : g === 'new' ? 0.7 : 0) + (/^(Act|\u0910\u0928)( |$)/.test(r[8]) ? 0.6 : 0);  /* of two equal answers, the act before its rules */
  }
  var last = '';
  function run() {
    var v = norm(q.value), w = v.split(' ').filter(Boolean), tp = sel.topic.value, st = sel.stage.value, yr = sel.year.value, on = !!(w.length || st || yr || (tp && tp !== here));
    for (var k in sel) sel[k].parentNode.classList.toggle('on', !!sel[k].value && !(k === 'topic' && sel[k].value === here));
    if (!on && !tp && here) on = true;                              /* "all subjects" picked on a subject's page */
    last = v + '|' + tp + '|' + st + '|' + yr;
    if (!on) { box.hidden = true; map.hidden = false; keep(false); return; }
    var mark = last;
    load().then(function (d) {
      if (mark !== last) return;
      var ti = d.topics.indexOf(tp), F = window.GTN_find, sound = false;
      function pick(test, anyTopic) { return d.rows.filter(function (r) { return (anyTopic || ti < 0 || r[4] === ti) && (!st || T.grp[r[5]] === st) && (!yr || String(r[6]) === yr) && test(r); }); }
      function plain(r) { return w.every(function (x) { return r.w.indexOf(x) >= 0; }); }
      var got = pick(plain);
      if (!got.length && w.length && F && F.hitz) { got = pick(function (r) { return F.hitz(r.w, w); }); sound = got.length > 0; }
      if (w.length) { got.forEach(function (r) { r.k = score(r, w, v) + (sound && F.hitz(r.n, w) ? 5 : 0); }); got.sort(function (a, b) { return b.k - a.k || b[6] - a[6]; }); }
      else got = got.slice().sort(function (a, b) { return b[6] - a[6]; });
      list.textContent = ''; got.forEach(function (r) { list.appendChild(row(r)); });
      count.textContent = (got.length === 1 ? T.n1 : T.n.replace('{n}', num(got.length))) + (sound ? (ne ? '\u0964 ' : '. ') + T.sound : '');
      var c = el('button', '', T.clear); c.type = 'button'; c.addEventListener('click', clear); count.appendChild(c);
      none.hidden = got.length > 0; none.textContent = '';
      if (!got.length) {
        var more = tp ? pick(plain, true).length : 0;
        none.appendChild(document.createTextNode(more ? T.none_sub + ' ' : T.none));
        if (more) { var b = el('button', 'btn line sm', T['else'] + ' (' + num(more) + ')'); b.type = 'button'; b.addEventListener('click', function () { sel.topic.value = ''; run(); }); none.appendChild(b); }
      }
      map.hidden = true; box.hidden = false; keep(true);
    }, function () { box.hidden = true; map.hidden = false; });
  }
  function clear() { q.value = ''; sel.topic.value = here; sel.stage.value = ''; sel.year.value = ''; run(); q.focus({ preventScroll: true }); }
  /* what was searched stays in this tab, never in the address, so that going back finds it again */
  function keep(on) { try { if (on) sessionStorage.setItem('gtn-pol', JSON.stringify([location.pathname, q.value, sel.topic.value, sel.stage.value, sel.year.value])); else sessionStorage.removeItem('gtn-pol'); } catch (e) {} }
  var timer = 0;
  q.addEventListener('focus', load); q.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(run, 60); });
  Object.keys(sel).forEach(function (k) {
    sel[k].addEventListener('change', function () {
      var tp = sel.topic.value;                                    /* a subject picked by itself opens the subject's own map; with words, a status or a year it narrows the list */
      if (k === 'topic' && tp !== here && !norm(q.value) && !sel.stage.value && !sel.year.value) { location.href = tp ? base + tp + ext : base.replace(/\/$/, '') + ext; return; }
      run();
    });
  });
  window.addEventListener('pageshow', function (ev) { if (ev.persisted && box.hidden) sel.topic.value = here; });
  form.addEventListener('submit', function (ev) { ev.preventDefault(); q.blur(); });

  /* ---- a document as a pop-up: read from its own page, so there is one copy of it; its links lead from one document to the next inside it */
  var kept = {}, dlg = null, body, crumb, backB, from = null, home = location.href, title = document.title, depth = 0;
  function get(u) {
    if (!kept[u]) kept[u] = fetch(u).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (h) {
      var d = new DOMParser().parseFromString(h, 'text/html'), c = d.querySelector('[data-pcard]'); if (!c) throw 0;
      $$('a[href]', c).forEach(function (a) { a.setAttribute('href', new URL(a.getAttribute('href'), u).href); });
      var cr = $$('.crumbs a', d).pop(); return { card: c, title: d.title, topic: cr ? cr.textContent : '' };
    });
    kept[u].catch(function () { delete kept[u]; });
    return kept[u];
  }
  function sign(name) { return '<svg class="i" aria-hidden="true" focusable="false"><use href="#i-' + name + '"/></svg>'; }
  function shell() {
    if (dlg) return;
    dlg = el('dialog', 'dlg pm-dlg'); dlg.setAttribute('aria-modal', 'true');
    var bar = el('div', 'dlg-bar'), x = el('button', 'dlg-x'); crumb = el('p', 'dlg-crumbs'); backB = el('button', 'dlg-back');
    backB.type = x.type = 'button'; x.setAttribute('aria-label', T.close); x.innerHTML = sign('close'); backB.innerHTML = sign('back') + '<span></span>'; $('span', backB).textContent = T.back; backB.setAttribute('aria-label', T.back);
    body = el('div', 'dlg-body'); bar.appendChild(backB); bar.appendChild(crumb); bar.appendChild(x); dlg.appendChild(bar); dlg.appendChild(body); document.body.appendChild(dlg);
    x.addEventListener('click', leave); backB.addEventListener('click', function () { history.back(); });
    dlg.addEventListener('click', function (ev) {
      if (ev.target === dlg) { leave(); return; }
      var a = ev.target.closest && ev.target.closest('a[data-pm]'); if (a) go(ev, a);
    });
    dlg.addEventListener('cancel', function (ev) { ev.preventDefault(); leave(); });
  }
  function open(u, o) {
    shell(); body.textContent = ''; var c = document.importNode(o.card, true); body.appendChild(c); share(c, u); crumb.textContent = o.topic; backB.hidden = depth < 2;
    if (!dlg.hasAttribute('open')) { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', ''); }
    document.body.classList.add('dlg-on'); document.title = o.title; body.scrollTop = 0;
    var h = $('h1', c); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); }
  }
  function shut() {
    if (!dlg || !dlg.hasAttribute('open')) return;
    if (dlg.close) dlg.close(); else dlg.removeAttribute('open');
    document.body.classList.remove('dlg-on'); document.title = title; depth = 0; if (from) from.focus({ preventScroll: true });
  }
  function leave() { if (depth > 0) history.go(-depth); else shut(); }
  function go(ev, a) {
    if (ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey || ev.button) return;
    ev.preventDefault(); var u = a.href; if (!dlg || !dlg.hasAttribute('open')) from = a;
    get(u).then(function (o) { depth++; history.pushState({ pm: u, n: depth }, '', u); open(u, o); }, function () { location.href = u; });
  }
  root.addEventListener('click', function (ev) { var a = ev.target.closest('a[data-pm],a.pm-l'); if (a) go(ev, a); });
  ['pointerover', 'focusin', 'touchstart'].forEach(function (k) { root.addEventListener(k, function (ev) { var a = ev.target.closest && ev.target.closest('a[data-pm],a.pm-l'); if (a) get(a.href).catch(function () {}); }, { passive: true }); });
  window.addEventListener('popstate', function () {
    var s = history.state;
    if (s && s.pm) { depth = s.n || 1; get(s.pm).then(function (o) { open(s.pm, o); }, function () { location.href = s.pm; }); } else shut();
  });
  if (history.state && history.state.pm) history.replaceState(null, '', home);

  /* on a phone the subjects are one row: the open one is brought into it */
  var cur = $('.pm-nav a[aria-current]'), strip = cur && cur.closest('ul');
  if (strip && strip.scrollWidth > strip.clientWidth) strip.scrollLeft = cur.offsetLeft - strip.offsetLeft - 18;

  /* words searched on another page, or here a moment ago */
  try {
    var g = JSON.parse(sessionStorage.getItem('gtn-q') || 'null'), m = JSON.parse(sessionStorage.getItem('gtn-pol') || 'null');
    if (g && g.p === 'policies') { sessionStorage.removeItem('gtn-q'); q.value = g.q || ''; }
    else if (m && m[0] === location.pathname) { q.value = m[1]; sel.topic.value = m[2]; sel.stage.value = m[3]; sel.year.value = m[4]; }
  } catch (e) {}
  run();
})();
