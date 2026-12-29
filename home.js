/* GovTech Nepal directory site. Menu, page switching, search, filters, the place picker and the office cards.
   Every entry and every office is already in the HTML, so the pages read without this script.
   Light is the default design. Dark is used only after the visitor picks it.
   Two builds share this file: "single" keeps all pages in one document and switches them by the
   address hash (#websites, #budget ...); "multi" has one document per page.
   Office cards: every office opens as a pop-up card in one format (name, location, phone, email, website,
   spokesperson, information officer, grievance contact). The cards read offices.js, loaded when first needed. */
(function () {
  'use strict';
  var T = window.GTN || {}, C = T.c || {};
  var root = document.documentElement, body = document.body;
  var MULTI = body.getAttribute('data-mode') === 'multi';
  var L = T.ne ? 1 : 0;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var NE_D = '\u0966\u0967\u0968\u0969\u096A\u096B\u096C\u096D\u096E\u096F';
  function num(n) { n = String(n); return T.ne ? n.replace(/[0-9]/g, function (d) { return NE_D.charAt(+d); }) : n; }
  function ascii(s) { return String(s || '').replace(/[\u0966-\u096F]/g, function (d) { return String(NE_D.indexOf(d)); }); }
  function fill(t, n, q) { return String(t || '').replace('{n}', num(n)).replace('{q}', q || ''); }
  function norm(s) { return String(s || '').toLowerCase().replace(/\s+/g, ' ').trim(); }
  function tokens(q) { return norm(q).split(' ').filter(Boolean); }
  function hit(text, toks) { for (var i = 0; i < toks.length; i++) { if (text.indexOf(toks[i]) < 0) return false; } return true; }
  /* Roman spelling and typos: a word is reduced to its consonants, the same way for Devanagari and Latin letters,
     so "mahanagarpalika" finds महानगरपालिका and "pasport" finds passport. Used only when the plain search finds nothing. */
  var DV = { '\u0915': 'k', '\u0916': 'k', '\u0917': 'g', '\u0918': 'g', '\u0919': 'n', '\u091A': 'C', '\u091B': 'C', '\u091C': 'j', '\u091D': 'j', '\u091E': 'n',
    '\u091F': 't', '\u0920': 't', '\u0921': 'd', '\u0922': 'd', '\u0923': 'n', '\u0924': 't', '\u0925': 't', '\u0926': 'd', '\u0927': 'd', '\u0928': 'n',
    '\u092A': 'p', '\u092B': 'p', '\u092C': 'b', '\u092D': 'b', '\u092E': 'm', '\u092F': 'y', '\u0930': 'r', '\u0932': 'l', '\u0935': 'b',
    '\u0936': 's', '\u0937': 's', '\u0938': 's', '\u0939': 'h', '\u0902': 'n', '\u0901': 'n', '\u090B': 'r', '\u0943': 'r' };
  function skel(text) {
    var src = ascii(norm(text)).replace(/\u091C\u094D\u091E/g, 'gy'), lat = '';
    for (var i = 0; i < src.length; i++) {
      var ch = src.charAt(i), code = src.charCodeAt(i);
      if (code >= 0x0900 && code <= 0x097F) { lat += '\u0001' + (DV[ch] || '') + '\u0001'; continue; }
      lat += /[a-z0-9]/.test(ch) ? ch : ' ';
    }
    /* Latin digraphs are folded only inside Latin runs; \u0001 keeps Devanagari letters from joining into one by accident */
    lat = lat.replace(/chh|ch/g, 'C').replace(/kh/g, 'k').replace(/gh/g, 'g').replace(/jh/g, 'j').replace(/th/g, 't').replace(/dh/g, 'd')
      .replace(/ph|f/g, 'p').replace(/bh/g, 'b').replace(/sh/g, 's').replace(/x/g, 'ks').replace(/[vw]/g, 'b').replace(/z/g, 'j').replace(/q/g, 'k')
      .replace(/c(?=[eiy])/g, 's').replace(/c/g, 'k').replace(/C/g, 'c').replace(/\u0001/g, '').replace(/[aeiou]/g, '').replace(/([a-z])\1+/g, '$1');
    return lat.replace(/\s+/g, ' ').trim();
  }
  var SKEL = {};
  function skelOf(text) { var k = SKEL[text]; if (k == null) k = SKEL[text] = ' ' + skel(text) + ' '; return k; }
  function hitz(text, toks) {
    var sk = null;
    for (var i = 0; i < toks.length; i++) {
      if (text.indexOf(toks[i]) >= 0) continue;
      var t = skel(toks[i]);
      if (t.length < 2 || t.indexOf(' ') >= 0) return false;
      if (sk == null) sk = skelOf(text);
      if (t.length === 2) { if (sk.indexOf(' ' + t + ' ') < 0) return false; continue; }
      if (sk.indexOf(' ' + t) < 0 && !(t.length >= 4 && sk.indexOf(t) >= 0)) return false;
    }
    return true;
  }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function icon(name, cls) {
    var NS = 'http://www.w3.org/2000/svg';
    var s = document.createElementNS(NS, 'svg'); s.setAttribute('class', cls || 'i'); s.setAttribute('aria-hidden', 'true');
    var u = document.createElementNS(NS, 'use'); u.setAttribute('href', '#i-' + name); s.appendChild(u); return s;
  }
  function btn(cls, ic, label) { var b = el('button', cls); b.type = 'button'; if (ic) b.appendChild(icon(ic)); if (label != null) b.appendChild(el('span', '', label)); return b; }
  function link(cls, ic, label, href, ext) {
    var a = el('a', cls); a.href = href; if (ext) { a.target = '_blank'; a.rel = 'noopener'; }
    if (ic) a.appendChild(icon(ic)); if (label != null) a.appendChild(el('span', '', label)); return a;
  }
  function host(u) { return String(u || '').replace(/^[a-z]+:\/\//i, '').replace(/^www\./i, '').replace(/[/?#].*$/, ''); }
  function date(iso) {
    var p = String(iso || '').split('-'); if (p.length !== 3 || !T.mon) return iso || '';
    return T.ne ? num(p[0]) + ' ' + T.mon[+p[1] - 1] + ' ' + num(+p[2]) : (+p[2]) + ' ' + T.mon[+p[1] - 1] + ' ' + p[0];
  }
  function still() { try { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); } catch (e) { return true; } }
  function param(k) { try { return new URLSearchParams(location.search).get(k) || ''; } catch (e) { return ''; } }
  /* the reader's pick of a language, made with the switch (?lang=), is kept: English pages go to Nepali unless English was picked */
  (function () { var lp = param('lang'); if (lp === 'en' || lp === 'ne') { try { localStorage.setItem('gtn-lang', lp); } catch (e) {} } })();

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

  /* menu */
  var menus = $$('details[data-menu]');
  function closeMenus(except) { menus.forEach(function (m) { if (m !== except) m.open = false; }); }
  menus.forEach(function (m) {
    m.addEventListener('toggle', function () { if (m.open) closeMenus(m); });
    $$('a', m).forEach(function (a) { a.addEventListener('click', function () { m.open = false; }); });
    $$('[data-menu-close]', m).forEach(function (b) { b.addEventListener('click', function () { m.open = false; var sm = $('summary', m); if (sm) sm.focus(); }); });
  });
  document.addEventListener('click', function (e) { menus.forEach(function (m) { if (m.open && !m.contains(e.target)) m.open = false; }); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeMenus(); });

  /* ------------------------------------------------------------------ the offices behind the cards */
  var DATA = null, waiting = [], loading = false;
  var CAT_ORDER = { federal: 0, commission: 1, authority: 2, office: 3, province: 4, district: 5, local: 6 };
  function ready() {
    var d = window.GTN_DATA;
    if (!d || DATA) return;
    var byId = {}, dBySlug = {};
    d.places.d.forEach(function (x) { dBySlug[x[0]] = x; });
    d.offices.forEach(function (x) {
      byId[x.i] = x;
      var dd = x.d ? dBySlug[x.d] : null, pi = -1, g = d.groups[x.g] || ['', '', ''];
      d.places.pv.forEach(function (p, i) { if (p[0] === x.p) pi = i; });
      x.pi = pi;
      var parts = [x.n[0], x.n[1], g[0], g[1], g[2], T.levels ? T.levels[x.c] : '', x.c, host(x.w), x.kw || '', x.a || ''];
      if (pi >= 0) parts.push(d.places.pv[pi][1], d.places.pv[pi][2]);
      if (dd) parts.push(dd[1], dd[2]);
      (x.ph || []).concat(x.tf || []).forEach(function (p) { parts.push(p[1], ascii(p[1]).replace(/[^0-9+]/g, '')); });
      (x.em || []).forEach(function (m) { parts.push(m[1]); });
      (x.pe || []).forEach(function (p) { parts.push(p.n || ''); });
      x.q = norm(parts.join(' '));
    });
    DATA = { offices: d.offices, byId: byId, pv: d.places.pv, dist: d.places.d, dBySlug: dBySlug, groups: d.groups, needs: [] };
    try { DATA.needs = prepNeeds(d.needs || []); } catch (e) {}
    var w = waiting; waiting = []; w.forEach(function (cb) { try { cb(DATA); } catch (e) {} });
  }
  function withData(cb) {
    if (DATA) { cb(DATA); return; }
    waiting.push(cb);
    if (loading) return;
    loading = true; window.GTN_onData = ready;
    if (window.GTN_DATA) { ready(); return; }
    if (!T.data) return;
    var s = document.createElement('script'); s.src = T.data; s.async = true;
    s.onerror = function () { loading = false; };
    document.head.appendChild(s);
  }
  var GENERIC = /^(Rural municipality|Municipality) in /;
  function names(x) {
    var en = x.n[0] || '', ne = x.n[1] || '', gen = GENERIC.test(en), a, b;
    if (T.ne || (gen && ne)) { a = ne || en; b = gen ? '' : en; } else { a = en || ne; b = ne; }
    return [a, b === a ? '' : b];
  }
  function pvName(i) { return i >= 0 && DATA ? DATA.pv[i][1 + L] : ''; }
  function dName(slug) { var d = DATA && DATA.dBySlug[slug]; return d ? d[1 + L] : ''; }
  function placeOf(x) { return [x.d ? dName(x.d) : '', pvName(x.pi)].filter(Boolean).join(', '); }
  function gLabel(x) { var g = DATA && DATA.groups[x.g]; return g ? g[L] : ''; }
  function kindOf(x, gl) {
    var lv = T.levels ? T.levels[x.c] : '';
    return [lv, (x.c === 'local' || x.c === 'district' || x.c === 'province' || x.c === 'office') ? gl : ''].filter(Boolean).join(' \u00B7 ');
  }
  function pageUrl(x) { return (T.share || '') + 'o/' + x.i + '.html'; }

  /* ------------------------------------------------------------------ the pop-up */
  var dlg = null, dBody, dCrumbs, dBack, stack = [], pushed = false, lastFocus = null;
  function ensureDlg() {
    if (dlg) return;
    dlg = el('dialog', 'dlg'); dlg.setAttribute('aria-modal', 'true');
    var bar = el('div', 'dlg-bar');
    dBack = btn('dlg-back', 'back', C.dlg_back); dBack.hidden = true;
    dCrumbs = el('p', 'dlg-crumbs');
    var x = btn('dlg-x', 'close'); x.setAttribute('aria-label', C.dlg_close || 'Close'); x.title = C.dlg_close || 'Close';
    bar.appendChild(dBack); bar.appendChild(dCrumbs); bar.appendChild(x);
    dBody = el('div', 'dlg-body');
    dlg.appendChild(bar); dlg.appendChild(dBody); body.appendChild(dlg);
    dBack.addEventListener('click', backDlg);
    x.addEventListener('click', function () { closeDlg(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) closeDlg(); });
    dlg.addEventListener('cancel', function (e) { e.preventDefault(); closeDlg(); });
    window.addEventListener('popstate', function () { if (dlg.hasAttribute('open')) { pushed = false; closeDlg(true); } });
  }
  function paintDlg() {
    var v = stack[stack.length - 1];
    dBody.textContent = ''; dCrumbs.textContent = '';
    (v.path || []).forEach(function (c, i) {
      if (i) dCrumbs.appendChild(el('span', 'sep', '/'));
      if (c.go) { var b = el('button', '', c.t); b.type = 'button'; b.addEventListener('click', function () { stack = []; pushView(c.go()); }); dCrumbs.appendChild(b); }
      else dCrumbs.appendChild(el('span', 'cur', c.t));
    });
    v.render(dBody);
    dBack.hidden = stack.length < 2;
    try { dBody.scrollTop = 0; } catch (e) {}
    var h = $('h2', dBody); if (h) { h.tabIndex = -1; try { h.focus({ preventScroll: true }); } catch (e) {} }
  }
  function pushView(v) { stack.push(v); paintDlg(); }
  function openDlg(v) {
    ensureDlg();
    if (!dlg.hasAttribute('open')) {
      lastFocus = document.activeElement; stack = [];
      try { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', ''); } catch (e) { dlg.setAttribute('open', ''); }
      body.classList.add('dlg-on');
      try { history.pushState({ gtnDlg: 1 }, ''); pushed = true; } catch (e) { pushed = false; }
    }
    pushView(v);
  }
  function backDlg() { if (stack.length > 1) { stack.pop(); paintDlg(); } else closeDlg(); }
  function closeDlg(fromPop) {
    if (!dlg || !dlg.hasAttribute('open')) return;
    try { if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); } catch (e) { dlg.removeAttribute('open'); }
    body.classList.remove('dlg-on'); stack = [];
    var was = pushed; pushed = false;
    if (was && !fromPop) { try { history.back(); } catch (e) {} }
    if (lastFocus && lastFocus.focus) { try { lastFocus.focus({ preventScroll: true }); } catch (e) {} }
  }

  /* ------------------------------------------------------------------ one card format for every office */
  function copyText(text, b) {
    function done() {
      if (!b) return;
      var sp = $('span', b), old = sp ? sp.textContent : '';
      if (sp) sp.textContent = C.sh_copied || 'Copied';
      b.classList.add('ok');
      window.setTimeout(function () { if (sp) sp.textContent = old; b.classList.remove('ok'); }, 1600);
    }
    function old() {
      var ta = el('textarea'); ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0';
      (dlg && dlg.hasAttribute('open') ? dlg : body).appendChild(ta); ta.select();
      try { document.execCommand('copy'); done(); } catch (e) {}
      ta.parentNode.removeChild(ta);
    }
    try { if (navigator.clipboard && navigator.clipboard.writeText) { navigator.clipboard.writeText(text).then(done, old); return; } } catch (e) {}
    old();
  }
  function personText(p) { return [p.n, p.t || p.rw, p.p, p.e].filter(Boolean).join(', '); }
  function hasRole(p, roles) { for (var i = 0; i < roles.length; i++) { if ((p.r || []).indexOf(roles[i]) >= 0) return true; } return false; }
  function complaintText(c) { return [c.l, c.p, c.e, c.u].filter(Boolean).join(', '); }
  function phoneLines(x) {
    var out = [];
    (x.ph || []).forEach(function (p) { out.push({ label: p[0], text: p[1], href: p[2] }); });
    (x.tf || []).forEach(function (p) { out.push({ label: C.c_tollfree, text: p[1], href: p[2] }); });
    if (x.fx) out.push({ label: C.c_fax, text: x.fx, href: '' });
    return out;
  }
  var PLAIN_LABEL = /^(tel|phone|phone no|telephone|email|e-mail|\u092B\u094B\u0928|\u092B\u094B\u0928 \u0928\u0902|\u0907\u092E\u0947\u0932|\u0938\u092E\u094D\u092A\u0930\u094D\u0915)[ .:]*$/i;
  function shareText(x, ctx) {
    var nm = names(x), lines = [nm[0] + (nm[1] ? ' (' + nm[1] + ')' : '')];
    var kind = kindOf(x, ctx.gl); if (kind) lines.push(kind);
    var loc = [x.a, ctx.pl].filter(Boolean).join(', '); if (loc) lines.push(C.c_location + ': ' + loc);
    var ph = phoneLines(x).map(function (p) { return (p.label && !PLAIN_LABEL.test(p.label) ? p.label + ': ' : '') + p.text; });
    if (ph.length) lines.push(C.c_phone + ': ' + ph.join('; '));
    if (x.em) lines.push(C.c_email + ': ' + x.em.map(function (m) { return m[1]; }).join(', '));
    if (x.w) lines.push(C.c_web + ': ' + x.w);
    [['c_spokes', ['spokesperson', 'assistant_spokesperson']], ['c_info', ['information_officer']], ['c_griev', ['grievance_officer']], ['c_head', ['office_head']]].forEach(function (f) {
      var got = (x.pe || []).filter(function (p) { return hasRole(p, f[1]); }).map(personText);
      if (f[0] === 'c_griev') got = got.concat((x.co || []).map(complaintText));
      if (got.length) lines.push(C[f[0]] + ': ' + got.join('; '));
    });
    lines.push(''); lines.push((C.sh_from || 'GovTech Nepal') + ': ' + pageUrl(x));
    return lines.join('\n');
  }
  function vcard(x, ctx) {
    function esc(s) { return String(s || '').replace(/\\/g, '\\\\').replace(/\n/g, '\\n').replace(/,/g, '\\,').replace(/;/g, '\\;'); }
    var nm = names(x), v = ['BEGIN:VCARD', 'VERSION:3.0', 'FN:' + esc(nm[0]), 'ORG:' + esc(nm[0]), 'N:;' + esc(nm[0]) + ';;;'];
    phoneLines(x).forEach(function (p) { if (p.href) v.push('TEL;TYPE=WORK,VOICE:' + p.href.replace('tel:', '')); });
    (x.em || []).forEach(function (m) { v.push('EMAIL;TYPE=WORK:' + m[1]); });
    if (x.w) v.push('URL:' + x.w);
    if (x.a || ctx.pl) v.push('ADR;TYPE=WORK:;;' + esc(x.a || '') + ';' + esc(x.d ? dName(x.d) || ctx.pl : ctx.pl) + ';;;Nepal');
    v.push('NOTE:' + esc((C.sh_from || 'GovTech Nepal') + ' ' + pageUrl(x)));
    v.push('END:VCARD');
    return v.join('\r\n');
  }
  function personNode(p) {
    var s = el('span', 'oc-p');
    if (p.n) s.appendChild(el('b', '', p.n));
    var role = p.t || p.rw; if (role) s.appendChild(el('span', 'oc-role', role));
    if (p.p) { if (p.th) { var a = el('a', '', p.p); a.href = p.th; s.appendChild(a); } else s.appendChild(el('span', '', p.p)); }
    if (p.e) { var m = el('a', '', p.e); m.href = 'mailto:' + p.e; s.appendChild(m); }
    return s;
  }
  function complaintNode(c) {
    var s = el('span', 'oc-p');
    if (c.l && c.u) { var a = el('a', '', c.l); a.href = c.u; a.target = '_blank'; a.rel = 'noopener'; s.appendChild(a); }
    else if (c.l) s.appendChild(el('b', '', c.l));
    else if (c.u) { var u = el('a', '', host(c.u)); u.href = c.u; u.target = '_blank'; u.rel = 'noopener'; s.appendChild(u); }
    if (c.p) s.appendChild(el('span', '', c.p));
    if (c.e) { var m = el('a', '', c.e); m.href = 'mailto:' + c.e; s.appendChild(m); }
    return s;
  }
  function cardNode(x, ctx, page) {
    var nm = names(x), box = el('div', 'oc-in');
    /* head */
    var head = el('div', 'oc-h'), ico = el('span', 'ico'); ico.appendChild(icon(x.c)); head.appendChild(ico);
    var ht = el('div', 'oc-ht');
    var kind = kindOf(x, ctx.gl); if (kind) ht.appendChild(el('p', 'oc-kind', kind));
    ht.appendChild(el(page ? 'h1' : 'h2', 'oc-name', nm[0]));
    if (nm[1]) ht.appendChild(el('p', 'oc-alt', nm[1]));
    var st = el('span', 'st st-' + x.s); st.appendChild(icon(x.s === 'live' ? 'check' : x.s === 'listed' ? 'list' : 'alert')); st.appendChild(document.createTextNode((T.st || {})[x.s] || x.s));
    ht.appendChild(st);
    head.appendChild(ht); box.appendChild(head);
    /* quick actions */
    var acts = el('div', 'oc-acts'), phones = phoneLines(x), firstTel = null;
    phones.forEach(function (p) { if (!firstTel && p.href) firstTel = p; });
    if (firstTel) acts.appendChild(link('btn primary', 'phone', C.c_call, firstTel.href));
    if (x.w) acts.appendChild(link('btn line', 'globe', C.c_site, x.w, true));
    if (x.em) acts.appendChild(link('btn line', 'mail', C.c_mail, 'mailto:' + x.em[0][1]));
    if (acts.firstChild) box.appendChild(acts);
    /* the fixed fields */
    var dl = el('dl', 'oc-dl');
    function row(label, nodes, ic) {
      var d = el('div'), dt = el('dt'); dt.appendChild(icon(ic)); dt.appendChild(el('span', '', label)); d.appendChild(dt);
      var dd = el('dd');
      if (nodes.length) nodes.forEach(function (n) { dd.appendChild(n); }); else { dd.appendChild(el('span', 'oc-none', C.c_none)); d.className = 'empty'; }
      d.appendChild(dd); dl.appendChild(d);
    }
    var loc = []; if (x.a) loc.push(el('span', 'oc-l', x.a)); if (ctx.pl) loc.push(el('span', 'oc-l', ctx.pl));
    row(C.c_location, loc, 'district');
    row(C.c_phone, phones.map(function (p) {
      var s = el('span', 'oc-l');
      if (p.label && !PLAIN_LABEL.test(p.label)) s.appendChild(el('i', '', p.label + ': '));
      if (p.href) { var a = el('a', '', p.text); a.href = p.href; s.appendChild(a); } else s.appendChild(document.createTextNode(p.text));
      return s;
    }), 'phone');
    row(C.c_email, (x.em || []).map(function (m) {
      var s = el('span', 'oc-l');
      if (m[0] && !PLAIN_LABEL.test(m[0])) s.appendChild(el('i', '', m[0] + ': '));
      var a = el('a', '', m[1]); a.href = 'mailto:' + m[1]; s.appendChild(a); return s;
    }), 'mail');
    row(C.c_web, x.w ? [link('oc-w', null, host(x.w), x.w, true)] : [], 'globe');
    var pe = x.pe || [];
    row(C.c_spokes, pe.filter(function (p) { return hasRole(p, ['spokesperson', 'assistant_spokesperson']); }).map(personNode), 'user');
    row(C.c_info, pe.filter(function (p) { return hasRole(p, ['information_officer']); }).map(personNode), 'info');
    row(C.c_griev, pe.filter(function (p) { return hasRole(p, ['grievance_officer']); }).map(personNode).concat((x.co || []).map(complaintNode)), 'chat');
    var heads = pe.filter(function (p) { return hasRole(p, ['office_head']); });
    if (heads.length) row(C.c_head, heads.map(personNode), 'users');
    var others = pe.filter(function (p) { return !hasRole(p, ['spokesperson', 'assistant_spokesperson', 'information_officer', 'grievance_officer', 'office_head']); });
    if (others.length) row(C.c_other, others.map(personNode), 'users');
    var so = x.so || {}, sk = Object.keys(so), soc = [];
    sk.forEach(function (k) { if (so[k]) soc.push(link('oc-so', null, k === 'x' ? 'X' : k.charAt(0).toUpperCase() + k.slice(1), so[k], true)); });
    [['WhatsApp', x.wa], ['Viber', x.vb]].forEach(function (s) {
      if (!s[1]) return;
      if (/^(https:\/\/|viber:\/\/)/.test(s[1])) { var a = el('a', 'oc-l', s[0]); a.href = s[1]; a.rel = 'noopener'; soc.push(a); }
      else soc.push(el('span', 'oc-l', s[0] + ': ' + s[1]));
    });
    if (soc.length) row(C.c_social, soc, 'share');
    var src = el('span', 'oc-l');
    if (x.src) { src.appendChild(link('', null, host(x.src), x.src, true)); src.appendChild(document.createTextNode(', ')); }
    src.appendChild(document.createTextNode(((T.std || {})[x.s] || '') + ', ' + (T.read || '') + ' ' + date(x.ro)));
    row(C.c_source, [src], 'check');
    if (x.nt) row(C.c_note, [el('span', 'oc-l', x.nt)], 'info');
    box.appendChild(dl);
    /* share */
    var sh = el('div', 'oc-share'); sh.appendChild(el('h3', '', C.sh_h));
    var sb = el('div', 'oc-sb'), text = shareText(x, ctx), url = pageUrl(x), enc = encodeURIComponent;
    var cp = btn('sh', 'copy', C.sh_copy); cp.addEventListener('click', function () { copyText(text, cp); }); sb.appendChild(cp);
    if (navigator.share) {
      var ns = btn('sh', 'share', C.sh_native);
      ns.addEventListener('click', function () { try { navigator.share({ title: nm[0], text: text }).catch(function () {}); } catch (e) {} });
      sb.appendChild(ns);
    }
    sb.appendChild(link('sh sh-wa', 'chat', 'WhatsApp', 'https://wa.me/?text=' + enc(text), true));
    sb.appendChild(link('sh sh-vb', 'chat', 'Viber', 'viber://forward?text=' + enc(text)));
    sb.appendChild(link('sh', 'chat', C.sh_sms, 'sms:?&body=' + enc(text)));
    sb.appendChild(link('sh', 'mail', C.sh_mail, 'mailto:?subject=' + enc(nm[0]) + '&body=' + enc(text)));
    sb.appendChild(link('sh', 'share', 'Facebook', 'https://www.facebook.com/sharer/sharer.php?u=' + enc(url), true));
    sb.appendChild(link('sh', 'share', 'X', 'https://twitter.com/intent/tweet?text=' + enc(nm[0]) + '&url=' + enc(url), true));
    var cl = btn('sh', 'link', C.sh_link); cl.addEventListener('click', function () { copyText(url, cl); }); sb.appendChild(cl);
    var vc = btn('sh', 'download', C.sh_vcard);
    vc.addEventListener('click', function () {
      try {
        var blob = new Blob([vcard(x, ctx)], { type: 'text/vcard;charset=utf-8' }), a = el('a'), u = URL.createObjectURL(blob);
        a.href = u; a.download = x.i + '.vcf'; (dlg && dlg.hasAttribute('open') ? dlg : body).appendChild(a); a.click(); a.parentNode.removeChild(a);
        window.setTimeout(function () { try { URL.revokeObjectURL(u); } catch (e) {} }, 2000);
      } catch (e) {}
    });
    sb.appendChild(vc);
    sh.appendChild(sb); box.appendChild(sh);
    /* foot */
    var foot = el('p', 'oc-foot');
    var fixBody = 'Office: ' + (x.n[0] || x.n[1]) + '\nCard: ' + url + '\nWhat should change (with the official page that shows it):';
    foot.appendChild(link('', 'plus', C.c_fix, (T.issues || '#') + '?title=' + enc('Directory: correction for ' + (x.n[0] || x.n[1])) + '&body=' + enc(fixBody), true));
    if (!page) foot.appendChild(link('', 'ext', C.c_page, (T.o || '') + x.i + '.html', !MULTI));
    box.appendChild(foot);
    box.appendChild(el('p', 'oc-format', C.c_format));
    return box;
  }
  function ctxOf(x) { return { gl: gLabel(x), pl: placeOf(x) }; }

  /* ------------------------------------------------------------------ views inside the pop-up: Nepal, a province, a district, an office */
  function nOffices(n) { return fill(n === 1 ? C.pl_n1 : C.pl_nN, n); }
  /* one photo per province, only to represent it: no label on the picture. Credits are on the About page. */
  var LAND = ['koshi', 'madhesh', 'bagmati', 'gandaki', 'lumbini', 'karnali', 'sudurpashchim'];
  var LBASE = String(T.data || 'offices.js').replace(/offices\.js.*$/, '') + 'assets/land/';
  function land(i) {
    var s = el('span', 'land pho');
    if (LAND[i]) { var im = el('img'); im.alt = ''; im.loading = 'lazy'; im.decoding = 'async'; im.width = 720; im.height = 480; im.src = LBASE + LAND[i] + '.webp'; s.appendChild(im); }
    return s;
  }
  function landHead(b, i, title, sub) {
    var box = el('div', 'land-b'), t = el('div', 'land-t');
    t.appendChild(el('h2', 'dlg-h', title)); t.appendChild(el('p', 'dlg-sub', sub));
    box.appendChild(t); if (LAND[i]) box.appendChild(land(i)); b.appendChild(box);
  }
  /* one office in a list: its name, kind and place, the contacts people need most, and the whole card opening right under it */
  function rowBtn(x) {
    var nm = names(x), ctx = ctxOf(x), r = el('div', 'pr'); r.setAttribute('data-q', x.q);
    var h = el('button', 'pr-h'); h.type = 'button'; h.setAttribute('aria-expanded', 'false');
    var ic = el('span', 'ico sm'); ic.appendChild(icon(x.c)); h.appendChild(ic);
    var t = el('span', 'pr-t'); t.appendChild(el('b', '', nm[0]));
    if (nm[1]) t.appendChild(el('span', 'pr-alt', nm[1]));
    var line = [kindOf(x, ctx.gl), x.a].filter(Boolean).join(' \u00B7 '); if (line) t.appendChild(el('small', '', line));
    h.appendChild(t); h.appendChild(icon('chev', 'i go')); r.appendChild(h);
    var c = el('div', 'pr-c'), tel = null;
    phoneLines(x).forEach(function (p) { if (!tel && p.href) tel = p; });
    if (tel) c.appendChild(link('pr-l', 'phone', tel.text, tel.href));
    if (x.em) c.appendChild(link('pr-l', 'mail', x.em[0][1], 'mailto:' + x.em[0][1]));
    if (x.w) c.appendChild(link('pr-l', 'globe', host(x.w), x.w, true));
    if (c.firstChild) r.appendChild(c); else r.classList.add('bare');
    var box = null;
    h.addEventListener('click', function () {
      var open = !r.classList.contains('open');
      $$('.pr.open', r.parentNode).forEach(function (o) { if (o !== r) { o.classList.remove('open'); var oh = $('.pr-h', o); if (oh) oh.setAttribute('aria-expanded', 'false'); } });
      if (open && !box) { box = el('div', 'pr-b'); box.appendChild(cardNode(x, ctx, false)); r.appendChild(box); }
      r.classList.toggle('open', open); h.setAttribute('aria-expanded', String(open));
      if (open) { try { r.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); } catch (e) {} }
    });
    return r;
  }
  function section(parent, title, items, cls) {
    if (!items.length) return null;
    var s = el('section', 'ps ' + (cls || '')), h = el('h3'); h.appendChild(document.createTextNode(title + ' ')); h.appendChild(el('span', 'n', num(items.length)));
    s.appendChild(h); var list = el('div', 'pr-list'); items.forEach(function (x) { list.appendChild(rowBtn(x)); }); s.appendChild(list); parent.appendChild(s); return s;
  }
  function viewNepal() {
    return { path: [{ t: C.pl_nepal }], render: function (b) {
      b.appendChild(el('h2', 'dlg-h', C.pl_pick)); b.appendChild(el('p', 'dlg-sub', C.pl_step));
      var g = el('div', 'pg');
      DATA.pv.forEach(function (p, i) {
        var nd = DATA.dist.filter(function (d) { return d[3] === i; }).length;
        var nl = DATA.offices.filter(function (x) { return x.c === 'local' && x.pi === i; }).length;
        var c = el('button', 'pc'); c.type = 'button'; c.appendChild(land(i)); c.appendChild(el('b', '', p[1 + L]));
        c.appendChild(el('small', '', fill(nd === 1 ? C.pl_d1 : C.pl_dN, nd) + ' \u00B7 ' + fill(nl === 1 ? C.pl_l1 : C.pl_lN, nl)));
        c.appendChild(icon('arrow', 'i go'));
        c.addEventListener('click', function () { pushView(viewProvince(i)); }); g.appendChild(c);
      });
      b.appendChild(g);
    } };
  }
  function viewProvince(i) {
    return { path: [{ t: C.pl_nepal, go: viewNepal }, { t: pvName(i) }], render: function (b) {
      var offs = DATA.offices.filter(function (x) { return x.c === 'province' && x.pi === i; });
      var ds = DATA.dist.filter(function (d) { return d[3] === i; }).slice().sort(function (a, c) { return a[1 + L] < c[1 + L] ? -1 : 1; });
      landHead(b, i, pvName(i), fill(ds.length === 1 ? C.pl_d1 : C.pl_dN, ds.length) + ' \u00B7 ' + nOffices(offs.length));
      var s = el('section', 'ps'), h = el('h3'); h.appendChild(document.createTextNode(C.pl_pick_d + ' ')); h.appendChild(el('span', 'n', num(ds.length))); s.appendChild(h);
      var g = el('div', 'dg');
      ds.forEach(function (d) {
        var n = DATA.offices.filter(function (x) { return x.d === d[0]; }).length;
        var c = el('button', 'dc'); c.type = 'button'; c.appendChild(el('b', '', d[1 + L])); c.appendChild(el('small', '', nOffices(n)));
        c.addEventListener('click', function () { pushView(viewDistrict(d[0])); }); g.appendChild(c);
      });
      s.appendChild(g); b.appendChild(s);
      var ps = section(b, C.pl_prov_off, offs); if (ps) ps.insertBefore(el('p', 'ps-note', C.pl_prov_note), ps.children[1]);
    } };
  }
  function viewDistrict(slug) {
    var d = DATA.dBySlug[slug];
    return { path: [{ t: C.pl_nepal, go: viewNepal }, { t: pvName(d[3]), go: function () { return viewProvince(d[3]); } }, { t: d[1 + L] }], render: function (b) {
      var all = DATA.offices.filter(function (x) { return x.d === slug; });
      var fed = all.filter(function (x) { return x.c === 'district' && DATA.groups[x.g][2] !== 'District Coordination Committee'; });
      var dcc = all.filter(function (x) { return x.c === 'district' && DATA.groups[x.g][2] === 'District Coordination Committee'; });
      var loc = all.filter(function (x) { return x.c === 'local'; }), other = all.filter(function (x) { return x.c !== 'local' && x.c !== 'district'; });
      var prov = DATA.offices.filter(function (x) { return x.c === 'province' && x.pi === d[3]; });
      landHead(b, d[3], d[1 + L], pvName(d[3]) + ' \u00B7 ' + nOffices(all.length));
      var tools = el('div', 'pt');
      var f = el('input', 'pf'); f.type = 'search'; f.placeholder = C.pl_find; f.setAttribute('aria-label', C.pl_find); f.autocomplete = 'off'; tools.appendChild(f);
      var shareUrl = (T.share || '') + 'websites.html?d=' + slug;
      var sb = btn('mini', 'link', C.sh_link); sb.addEventListener('click', function () { copyText(shareUrl, sb); }); tools.appendChild(sb);
      b.appendChild(tools);
      var chips = el('div', 'pchips'), type = '', types = [];
      loc.forEach(function (x) { if (types.indexOf(x.g) < 0) types.push(x.g); });
      b.appendChild(chips);
      section(b, C.pl_fed, fed.concat(other), 'ps-fed'); section(b, C.pl_dcc, dcc, 'ps-dcc');
      var ls = section(b, C.pl_local, loc, 'ps-loc');
      var none = el('p', 'ps-none', C.pl_none); none.hidden = true; b.appendChild(none);
      var pb = el('button', 'pc wide'); pb.type = 'button'; pb.appendChild(el('b', '', C.pl_prov_off + ': ' + pvName(d[3]))); pb.appendChild(el('small', '', nOffices(prov.length) + '. ' + C.pl_prov_note));
      pb.appendChild(icon('arrow', 'i go')); pb.addEventListener('click', function () { pushView(viewProvince(d[3])); }); b.appendChild(pb);
      function apply() {
        var toks = tokens(f.value), shown = 0, M = hit;
        function pass() { shown = 0; $$('.ps', b).forEach(function (s) {
          var n = 0, isLoc = s === ls;
          $$('.pr', s).forEach(function (r, k) {
            var ok = M(r.getAttribute('data-q') || '', toks) && (!type || !isLoc || String(loc[k].g) === type);
            r.hidden = !ok; if (ok) n++;
          });
          if (type && !isLoc) n = 0;
          s.hidden = n === 0; shown += n; var c = $('h3 .n', s); if (c) c.textContent = num(n);
        }); }
        pass(); if (toks.length && !shown) { M = hitz; pass(); }
        none.hidden = shown > 0;
      }
      if (types.length > 1) {
        var mk = function (label, val) {
          var c = el('button', 'tag', label); c.type = 'button'; c.setAttribute('aria-pressed', String(val === type));
          c.addEventListener('click', function () { type = val; $$('.tag', chips).forEach(function (o) { o.setAttribute('aria-pressed', String(o === c)); }); apply(); });
          chips.appendChild(c);
        };
        mk(C.pl_all, '');
        types.forEach(function (g) { mk(DATA.groups[g][L] + ' ' + num(loc.filter(function (x) { return x.g === g; }).length), String(g)); });
      }
      f.addEventListener('input', apply);
    } };
  }
  function viewCard(id) {
    var x = DATA.byId[id], path = [{ t: C.pl_nepal, go: viewNepal }];
    if (x.pi >= 0) path.push({ t: pvName(x.pi), go: function () { return viewProvince(x.pi); } });
    if (x.d) path.push({ t: dName(x.d), go: function () { return viewDistrict(x.d); } });
    path.push({ t: names(x)[0] });
    return { path: path, render: function (b) { var c = el('article', 'oc'); c.appendChild(cardNode(x, ctxOf(x), false)); b.appendChild(c); } };
  }
  function openCard(id) { withData(function () { if (DATA.byId[id]) openDlg(viewCard(id)); }); }
  function openDistrict(slug) { withData(function () { if (DATA.dBySlug[slug]) openDlg(viewDistrict(slug)); }); }
  function openProvince(i) { withData(function () { if (DATA.pv[i]) openDlg(viewProvince(i)); }); }

  /* a card opens from any office in a list, and from any link marked data-card */
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    var t = e.target, a = t.closest ? t.closest('[data-card]') : null, row;
    if (!a) {
      if (!t.closest || t.closest('a,button,input,select,summary,label')) return;
      row = t.closest('.o-row[data-id]'); if (!row) return;
    }
    var holder = a ? (a.hasAttribute('data-id') ? a : a.closest('[data-id]')) : row;
    if (!holder) return;
    e.preventDefault(); openCard(holder.getAttribute('data-id'));
  });

  /* the page of one office: the same card, drawn from the data the page carries */
  $$('[data-office-page]').forEach(function (art) {
    try {
      var d = JSON.parse($('#oc-data', art).textContent), x = d.o;
      x.pi = -1;
      var st = $('.oc-static', art), node = cardNode(x, { gl: d.gl, pl: d.pl }, true);
      if (st) art.replaceChild(node, st); else art.appendChild(node);
    } catch (e) {}
  });

  /* ------------------------------------------------------------------ maps and the place picker */
  function provincesFromMap(map) {
    var out = [];
    $$('.dt', map).forEach(function (d) {
      var m = /pv(\d)/.exec(d.getAttribute('class') || ''), i = m ? +m[1] - 1 : -1;
      if (i >= 0 && !out[i]) out[i] = d.getAttribute('data-prov');
    });
    return out;
  }
  function buildPicker(box, scope) {
    var pvs = provincesFromMap(scope);
    if (!pvs.length) return;
    box.appendChild(el('span', 'pk-l', C.pl_pick));
    var row = el('div', 'pk-row'); box.appendChild(row);
    pvs.forEach(function (name, i) {
      var b = el('button', 'pk'); b.type = 'button';
      b.appendChild(land(i));
      b.appendChild(el('span', 'pk-n', name));
      b.addEventListener('click', function () { openProvince(i); });
      b.addEventListener('mouseenter', function () { scope.setAttribute('data-hl', 'pv' + (i + 1)); });
      b.addEventListener('mouseleave', function () { scope.removeAttribute('data-hl'); });
      row.appendChild(b);
    });
  }
  function label(d) {
    var n = +d.getAttribute('data-n') || 0;
    return d.getAttribute('data-name') + ', ' + d.getAttribute('data-prov') + (n ? ' \u00B7 ' + fill(n === 1 ? T.map1 : T.mapN, n) : '');
  }
  $$('[data-map],[data-hmap]').forEach(function (map) {
    var pk = $('[data-picker]', map); if (pk) buildPicker(pk, map);
    var live = $('[data-hmap-live] span', map) || $('[data-map-hint] span', map), base = live ? live.textContent : '';
    var ds = $$('.dt', map), pin = $('.np-pin', map);
    ds.forEach(function (d) {
      d.setAttribute('tabindex', '0'); d.setAttribute('role', 'button');
      d.addEventListener('mouseenter', function () { if (live) live.textContent = label(d); });
      d.addEventListener('mouseleave', function () { if (live) live.textContent = base; });
      d.addEventListener('click', function () { openDistrict(d.getAttribute('data-d')); });
      d.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openDistrict(d.getAttribute('data-d')); } });
    });
    /* the home map: districts appear province by province, then a pin walks from district to district until the reader touches the map */
    if (!map.hasAttribute('data-hmap')) return;
    if (!live || ds.length < 2 || !window.setInterval || still()) return;
    map.classList.add('pre');
    window.setTimeout(function () { map.classList.add('in'); }, 60);
    var order = ds.map(function (d, i) { return i; }), timer = null, cur = null, k = 0;
    for (var i = order.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), x = order[i]; order[i] = order[j]; order[j] = x; }
    function clear() { if (cur) cur.classList.remove('tour'); cur = null; }
    function step() {
      if (document.hidden) return;
      clear(); cur = ds[order[k = (k + 1) % order.length]]; cur.classList.add('tour'); live.textContent = label(cur);
      if (pin) { pin.style.transform = 'translate(' + cur.getAttribute('data-cx') + 'px,' + cur.getAttribute('data-cy') + 'px)'; pin.setAttribute('class', 'np-pin on'); }
    }
    function start() { if (!timer) timer = window.setInterval(step, 2400); }
    function stop() { if (timer) { window.clearInterval(timer); timer = null; } clear(); live.textContent = base; if (pin) pin.setAttribute('class', 'np-pin'); }
    map.addEventListener('mouseenter', stop); map.addEventListener('focusin', stop);
    map.addEventListener('touchstart', stop, { passive: true });
    map.addEventListener('mouseleave', start);
    window.setTimeout(function () { step(); start(); }, 1500);
  });

  /* ------------------------------------------------------------------ pages */
  var views = $$('.view');
  var byId = {};
  views.forEach(function (v) { byId[v.getAttribute('data-view')] = v; });
  var navs = $$('[data-nav]');
  var groups = $$('[data-nav-group]'), frags = $$('[data-frag]');
  function setCurrent(pid) {
    navs.forEach(function (a) { if (a.getAttribute('data-nav') === pid) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
    groups.forEach(function (g) { g.classList.toggle('on', (' ' + g.getAttribute('data-nav-group') + ' ').indexOf(' ' + pid + ' ') >= 0); });
  }
  /* the Map link points into the websites page: it is the current one while the map is the target */
  function paintFrag() {
    var pid = body.getAttribute('data-page'), h = (location.hash || '').slice(1), onFrag = false;
    frags.forEach(function (a) {
      var on = a.getAttribute('data-nav-of') === pid && a.getAttribute('data-frag') === h;
      if (on) { a.setAttribute('aria-current', 'location'); onFrag = true; } else a.removeAttribute('aria-current');
    });
    $$('.nl[data-nav],.tb[data-nav]').forEach(function (a) {
      if (a.getAttribute('data-nav') !== pid) return;
      if (onFrag) a.removeAttribute('aria-current'); else a.setAttribute('aria-current', 'page');
    });
  }
  function show(pid, target) {
    if (!byId[pid]) pid = 'home';
    views.forEach(function (v) { v.hidden = v !== byId[pid]; });
    setCurrent(pid);
    body.setAttribute('data-page', pid);
    if (T.titles && T.titles[pid]) document.title = T.titles[pid];
    try { if (target && target.scrollIntoView) target.scrollIntoView(); else window.scrollTo(0, 0); } catch (e) {}
    paintFrag();
  }
  function openCat(c) { if (c && c.tagName === 'DETAILS') c.open = true; }
  function route() {
    var id = '';
    try { id = decodeURIComponent((location.hash || '').slice(1)); } catch (e) {}
    var target = id ? document.getElementById(id) : null;
    if (id && window.GTN_sp && window.GTN_sp(id)) return;   /* a service's card opens in the pop-up */
    if (MULTI) { if (target && target.tagName === 'DETAILS') { openCat(target); try { target.scrollIntoView(); } catch (e) {} } return; }
    if (!target || id === 'home') { show('home'); return; }
    if (byId[id]) { show(id); return; }
    var v = target.closest ? target.closest('.view') : null;
    if (!v) { show('home'); return; }
    openCat(target);
    show(v.getAttribute('data-view'), target);
  }
  window.addEventListener('hashchange', function () { if (dlg && dlg.hasAttribute('open')) { pushed = false; closeDlg(true); } closePop(); route(); });
  window.addEventListener('hashchange', paintFrag);
  paintFrag();
  $$('[data-open]').forEach(function (a) {
    a.addEventListener('click', function () {
      var c = document.getElementById(a.getAttribute('data-open'));
      if (!c) return;
      openCat(c);
      if (!MULTI) { var v = c.closest('.view'); if (v) show(v.getAttribute('data-view'), c); }
    });
  });

  /* each page: a filter box, tag chips, and for government websites the category list with its own filters */
  views.forEach(function (v) {
    var input = $('[data-filter]', v);
    if (!input) return;
    var line = $('[data-fline]', v), miss = $('[data-miss]', v), tagBox = $('[data-tags]', v);
    var cats = $$('details.cat', v), catsBtn = $('[data-cats-toggle]', v);
    var tag = '', stage = '', searching = false;
    var rows = $$('.o-row,.b-row[data-q]', v), cards = $$('.card:not(.add)', v);
    var F = {};   /* per category: chosen province, district and type */
    rows.forEach(function (r) { var c = r.closest ? r.closest('details.cat') : null; r._cat = c ? c.id : ''; });

    function catsLabel() {
      if (!catsBtn) return;
      var allOpen = cats.every(function (c) { return c.open; });
      catsBtn.textContent = catsBtn.getAttribute(allOpen ? 'data-close-label' : 'data-open-label');
    }
    function filtered(c) { var f = F[c.id]; return !!(f && (f.pv || f.dist || f.g)); }
    function syncCats(active) {
      if (active && !searching) cats.forEach(function (c) { c.setAttribute('data-was', c.open ? '1' : ''); });
      cats.forEach(function (c) {
        var left = 0, narrowed = active || filtered(c);
        $$('[data-sub]', c).forEach(function (sub) {
          var n = $$('.o-row', sub).filter(function (r) { return !r.hidden; }).length, cn = $('h3 .n', sub);
          sub.hidden = n === 0; left += n;
          if (cn) { if (!cn.hasAttribute('data-all')) cn.setAttribute('data-all', cn.textContent); cn.textContent = narrowed ? num(n) : cn.getAttribute('data-all'); }
        });
        c.hidden = active && left === 0;
        if (active) c.open = left > 0;
        else if (searching) c.open = c.getAttribute('data-was') === '1';
        var cnt = $('.cf-n', c); if (cnt) cnt.textContent = filtered(c) ? fill(left === 1 ? C.pl_n1 : C.pl_nN, left) : '';
        var none = $('.cf-none', c); if (none) none.hidden = left > 0;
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
      var toks = tokens(input.value), active = toks.length > 0, n = 0, M = hit;
      function pass() {
        n = 0;
        cards.forEach(function (c) {
          var ok = (!active || M(c.getAttribute('data-q') || '', toks)) && (!tag || c.getAttribute('data-tag') === tag) && (!stage || c.getAttribute('data-stage') === stage);
          c.hidden = !ok; if (ok) n++;
        });
        rows.forEach(function (r) {
          var f = F[r._cat], ok = !active || M(r.getAttribute('data-q') || '', toks);
          if (ok && f) ok = (!f.pv || r.getAttribute('data-pv') === f.pv) && (!f.dist || r.getAttribute('data-dist') === f.dist) && (!f.g || r.getAttribute('data-g') === f.g);
          r.hidden = !ok; if (ok) n++;
        });
      }
      pass(); if (active && !n) { M = hitz; pass(); }
      /* groups of the policy register: open the ones that hold a match, hide the empty ones, show how many are left */
      var narrowed = active || !!tag || !!stage;
      $$('[data-grp]', v).forEach(function (g) {
        var left = $$('.card', g).filter(function (c) { return !c.hidden; }).length, cn = $('summary .n', g);
        g.hidden = narrowed && left === 0;
        if (narrowed) { if (!g.hasAttribute('data-was')) g.setAttribute('data-was', g.open ? '1' : '0'); g.open = left > 0; }
        else if (g.hasAttribute('data-was')) { g.open = g.getAttribute('data-was') === '1'; g.removeAttribute('data-was'); }
        if (cn) { if (!cn.hasAttribute('data-all')) cn.setAttribute('data-all', cn.textContent); cn.textContent = narrowed ? num(left) : cn.getAttribute('data-all'); }
      });
      $$('[data-rest]', v).forEach(function (r) { r.hidden = active; });
      if (cats.length) syncCats(active);
      if (line) { line.hidden = !active; if (active) line.textContent = fill(n === 1 ? T.shown1 : T.shownN, n, input.value.trim()) + (M === hitz && n && C.s_fuzzy ? ' ' + C.s_fuzzy : ''); }
      if (miss) miss.hidden = !((active || tag || stage) && n === 0);
    }

    /* filters inside a category: province, then district, then type */
    var box = $('.cats', v), PV = [];
    try { PV = JSON.parse(box.getAttribute('data-pvs') || '[]'); } catch (e) {}
    cats.forEach(function (c) {
      var mine = rows.filter(function (r) { return r._cat === c.id; });
      if (!PV.length || !mine.some(function (r) { return r.hasAttribute('data-pv'); })) return;
      var types = {}, dists = {}, hasDist = false;
      try { types = JSON.parse(c.getAttribute('data-types') || '{}'); } catch (e) {}
      mine.forEach(function (r) { var d = r.getAttribute('data-dist'); if (d) { hasDist = true; dists[d] = r.getAttribute('data-pv'); } });
      var f = F[c.id] = { pv: '', dist: '', g: '' };
      var bar = el('div', 'cf'), r1 = el('div', 'cf-r'), sel = null;
      bar.setAttribute('role', 'group'); bar.setAttribute('aria-label', C.f_label);
      function chip(parent, label, key, val) {
        var b = el('button', 'tag', label); b.type = 'button'; b.setAttribute('aria-pressed', String(f[key] === val));
        b.addEventListener('click', function () {
          f[key] = val;
          if (key === 'pv') { f.dist = ''; fillDists(); }
          $$('.tag', parent).forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
          apply();
        });
        parent.appendChild(b);
      }
      function fillDists() {
        if (!sel) return;
        sel.textContent = ''; var o = el('option', '', C.f_alld); o.value = ''; sel.appendChild(o);
        var names = [];
        Object.keys(dists).forEach(function (d) { if (!f.pv || dists[d] === f.pv) { var p = $('.dt[data-d="' + d + '"]', v); names.push([p ? p.getAttribute('data-name') : d, d]); } });
        names.sort(function (a, b) { return a[0] < b[0] ? -1 : 1; }).forEach(function (n) { var op = el('option', '', n[0]); op.value = n[1]; sel.appendChild(op); });
        sel.value = f.dist;
      }
      r1.appendChild(el('span', 'cf-l', C.f_prov));
      chip(r1, C.pl_all, 'pv', ''); PV.forEach(function (p) { chip(r1, p[1], 'pv', p[0]); });
      bar.appendChild(r1);
      var r2 = el('div', 'cf-r');
      if (hasDist) {
        r2.appendChild(el('span', 'cf-l', C.f_dist));
        var wrap = el('span', 'sel'); sel = el('select'); sel.setAttribute('aria-label', C.f_dist); wrap.appendChild(sel); wrap.appendChild(icon('chev', 'i chev')); r2.appendChild(wrap);
        sel.addEventListener('change', function () { f.dist = sel.value; apply(); });
        fillDists();
      }
      var tk = Object.keys(types);
      if (tk.length > 1) {
        var r3 = el('span', 'cf-g'); r3.appendChild(el('span', 'cf-l', C.f_type));
        chip(r3, C.pl_all, 'g', ''); tk.forEach(function (k) { chip(r3, types[k], 'g', k); });
        r2.appendChild(r3);
      }
      if (r2.firstChild) bar.appendChild(r2);
      var r4 = el('div', 'cf-r cf-end'); r4.appendChild(el('span', 'cf-n'));
      var clr = btn('mini', 'close', C.f_clear);
      clr.addEventListener('click', function () {
        f.pv = f.dist = f.g = ''; fillDists();
        $$('.tag', bar).forEach(function (o, i2) { o.setAttribute('aria-pressed', 'false'); });
        $$('.cf-r,.cf-g', bar).forEach(function (g) { var first = $('.tag', g); if (first && first.parentNode === g) first.setAttribute('aria-pressed', 'true'); });
        apply();
      });
      r4.appendChild(clr); bar.appendChild(r4);
      var none = el('p', 'cf-none', C.pl_none); none.hidden = true;
      var cb = $('.cat-body', c); if (cb) { cb.insertBefore(none, cb.firstChild); cb.insertBefore(bar, cb.firstChild); }
    });

    if (tagBox) {
      var seen = [], stages = [];
      cards.forEach(function (c) {
        var t = c.getAttribute('data-tag'), sg = c.getAttribute('data-stage');
        if (t && seen.indexOf(t) < 0) seen.push(t);
        if (sg && stages.indexOf(sg) < 0) stages.push(sg);
      });
      if (seen.length > 1) seen.forEach(function (t) {
        var b = el('button', 'tag', t); b.type = 'button'; b.setAttribute('aria-pressed', 'false');
        b.addEventListener('click', function () {
          var on = tag === t; tag = on ? '' : t;
          $$('.tag:not(.sg)', tagBox).forEach(function (x) { x.setAttribute('aria-pressed', String(!on && x === b)); });
          apply();
        });
        tagBox.appendChild(b);
      });
      if (stages.length > 1) stages.forEach(function (t) {
        var b = el('button', 'tag sg', t); b.type = 'button'; b.setAttribute('aria-pressed', 'false');
        b.addEventListener('click', function () {
          var on = stage === t; stage = on ? '' : t;
          $$('.tag.sg', tagBox).forEach(function (x) { x.setAttribute('aria-pressed', String(!on && x === b)); });
          apply();
        });
        tagBox.appendChild(b);
      });
    }
    input.addEventListener('input', apply);
    v._input = input; v._apply = apply;
  });

  /* ------------------------------------------------------------------ search over everything, answered under the box on the home page */
  var q = $('#q'), form = $('#search-form'), pop = $('#s-pop');
  var INDEX = null, PAGES = T.pages || {};
  function loadIndex() {
    if (INDEX) return INDEX;
    var node = $('#gtn-index');
    try { INDEX = node ? JSON.parse(node.textContent) : []; } catch (e) { INDEX = []; }
    return INDEX;
  }
  function recent() { try { return JSON.parse(localStorage.getItem('gtn-recent') || '[]').filter(function (s) { return typeof s === 'string'; }).slice(0, 5); } catch (e) { return []; } }
  function remember(text) {
    text = String(text || '').trim(); if (text.length < 2) return;
    try { var r = recent().filter(function (s) { return s.toLowerCase() !== text.toLowerCase(); }); r.unshift(text); localStorage.setItem('gtn-recent', JSON.stringify(r.slice(0, 5))); } catch (e) {}
  }
  function closePop() { if (!pop || pop.hidden) return; pop.hidden = true; if (q) q.setAttribute('aria-expanded', 'false'); }
  function openPop() { if (!pop) return; pop.hidden = false; q.setAttribute('aria-expanded', 'true'); }
  function goFiltered(pid, text, ev) {
    remember(text);
    if (MULTI) { try { sessionStorage.setItem('gtn-q', JSON.stringify({ p: pid, q: text })); } catch (e) {} return; }
    if (ev) ev.preventDefault();
    closePop();
    var v = byId[pid];
    if (v && v._input) { v._input.value = text; v._apply(); }
    if (location.hash === '#' + pid) show(pid); else location.hash = pid;
  }
  function item(ic, title, sub, tone, href) {
    var b = el('a', 's-item'); b.href = href || '#';
    var i = el('span', 'ico sm ' + (tone || '')); i.appendChild(icon(ic)); b.appendChild(i);
    var t = el('span', 's-t'); t.appendChild(el('b', '', title)); if (sub) t.appendChild(el('small', '', sub)); b.appendChild(t);
    return b;
  }
  function group(title, n) { var h = el('p', 's-gh'); h.appendChild(el('span', '', title)); if (n != null) h.appendChild(el('i', '', num(n))); return h; }
  function idle() {
    if (!pop) return;
    pop.textContent = '';
    var r = recent();
    if (r.length) {
      var h = group(C.s_recent), clr = el('button', 's-clr', C.s_recent_clear); clr.type = 'button';
      clr.addEventListener('click', function () { try { localStorage.removeItem('gtn-recent'); } catch (e) {} idle(); try { q.focus(); } catch (e) {} });
      h.appendChild(clr); pop.appendChild(h);
      var box = el('div', 's-chips');
      r.forEach(function (s) { var c = el('button', 'tag', s); c.type = 'button'; c.addEventListener('click', function () { q.value = s; search(true); try { q.focus(); } catch (e) {} }); box.appendChild(c); });
      pop.appendChild(box);
    }
    pop.appendChild(el('p', 's-tip', C.s_tips));
    openPop();
  }
  /* ------------------------------------------------------------------ needs said in plain words
     "pay electricity bill", "nagarikta banaune" or "जन्मदर्ता" lead to the office or the service card that handles it.
     The list is hand-written (data/needs.json) and travels with the office data. A key phrase of several words counts
     only when all of its words were typed; filler words (pay, bill, garne, दर्ता) never decide a match alone. */
  var N_STOP = {}, N_WEAK = {};
  ('how do i the a an to for of in on at is are was what where which who when can could my me we you your does did much many it this that and or with from about please need want '
    + 'kasari ke ko ka ki ma ra kati kaha kun mero hamro lai ho cha chha huncha parcha paryo lagi chahiyo '
    + '\u0915\u0938\u0930\u0940 \u0915\u0947 \u0915\u094B \u0915\u093E \u0915\u0940 \u092E\u093E \u0930 \u0932\u093E\u0908 \u091B \u0939\u094B \u0915\u0924\u093F \u0915\u0939\u093E\u0901 \u0915\u0941\u0928 \u092E\u0947\u0930\u094B \u0939\u093E\u092E\u094D\u0930\u094B \u092E \u0939\u0941\u0928\u094D\u091B \u092C\u093E\u0930\u0947 \u0932\u093E\u0917\u093F \u092A\u0930\u094D\u091B \u091A\u093E\u0939\u093F\u092F\u094B')
    .split(' ').forEach(function (w) { N_STOP[w] = 1; });
  ('pay payment bill apply application form online new renew renewal make get check status register registration download office number card certificate complaint complain fee fees date time shulka miti today now aaja aja ahile \u0906\u091C \u0905\u0939\u093F\u0932\u0947 '
    + 'tirne tirnu banaune banaunu garne garnu line linu darta nabikaran bharne bharna kholne herne hernu gunaso ujuri '
    + '\u0924\u093F\u0930\u094D\u0928\u0947 \u0924\u093F\u0930\u094D\u0928\u0941 \u092C\u0928\u093E\u0909\u0928\u0947 \u092C\u0928\u093E\u0909\u0928\u0941 \u0917\u0930\u094D\u0928\u0947 \u0917\u0930\u094D\u0928\u0941 \u0932\u093F\u0928\u0947 \u0932\u093F\u0928\u0941 \u0926\u0930\u094D\u0924\u093E \u0928\u0935\u0940\u0915\u0930\u0923 \u092D\u0930\u094D\u0928\u0947 \u0916\u094B\u0932\u094D\u0928\u0947 \u0939\u0947\u0930\u094D\u0928\u0947 \u0906\u0935\u0947\u0926\u0928 \u092B\u093E\u0930\u092E \u0905\u0928\u0932\u093E\u0907\u0928 \u0928\u092F\u093E\u0901 \u092C\u093F\u0932 \u092D\u0941\u0915\u094D\u0924\u093E\u0928\u0940 \u0917\u0941\u0928\u093E\u0938\u094B \u0909\u091C\u0941\u0930\u0940 \u092A\u094D\u0930\u092E\u093E\u0923\u092A\u0924\u094D\u0930 \u0915\u093E\u0930\u094D\u092F\u093E\u0932\u092F \u0936\u0941\u0932\u094D\u0915 \u092E\u093F\u0924\u093F')
    .split(' ').forEach(function (w) { N_WEAK[w] = 1; });
  var N_SUF = ['\u0939\u0930\u0942\u0915\u094B', '\u0939\u0930\u0942', '\u0932\u093E\u0908', '\u092C\u093E\u091F', '\u0938\u0901\u0917', '\u0915\u094B', '\u0915\u093E', '\u0915\u0940', '\u092E\u093E', '\u0932\u0947'];
  function nStem(w) {
    if (!/[\u0900-\u097F]/.test(w)) return w;
    for (var i = 0; i < N_SUF.length; i++) { var x = N_SUF[i]; if (w.length > x.length + 1 && w.slice(-x.length) === x) return w.slice(0, -x.length); }
    return w;
  }
  function nWord(w) { return { w: w, s: skel(w), dv: /[\u0900-\u097F]/.test(w) }; }
  function nTokens(text) {
    return norm(String(text || '').replace(/[?!.,;:"'()\/\-+\u0964\u2019\u2018]/g, ' ')).split(' ')
      .map(nStem).filter(function (w) { return w.length > 1 && !N_STOP[w]; }).map(nWord);
  }
  /* 1 = the same word, 0.8 = the start of it, a plural or the same sound, 0 = no */
  function nMatch(t, k) {
    if (t.w === k.w) return 1;
    if (t.w === k.w + 's' || t.w === k.w + 'es') return 0.8;
    if (t.w.length >= 4 && k.w.length >= 4) {
      if (k.w.indexOf(t.w) === 0 && t.w.length / k.w.length >= 0.6) return 0.8;
      if (t.w.indexOf(k.w) === 0 && t.w.length - k.w.length <= 3) return 0.8;
    }
    if (!t.s || t.s !== k.s || t.s.indexOf(' ') >= 0) return 0;
    if (t.dv !== k.dv) return t.s.length >= 3 ? 0.8 : 0;
    return t.s.length >= 4 ? 0.8 : 0;
  }
  function prepNeeds(list) {
    return list.map(function (n) {
      n.ph = String(n.k || '').split(',').map(function (p) { return norm(p).split(' ').filter(Boolean).map(nWord); }).filter(function (p) { return p.length; });
      return n;
    });
  }
  function needsFor(text) {
    if (!DATA || !DATA.needs || !DATA.needs.length) return [];
    var toks = nTokens(text); if (!toks.length || toks.length > 12) return [];
    var content = []; toks.forEach(function (t, i) { if (!N_WEAK[t.w]) content.push(i); });
    var onlyWeak = !content.length;
    if (onlyWeak) content = toks.map(function (t, i) { return i; });
    var place = null, pi = -1;
    toks.forEach(function (t, i) { if (place) return; DATA.dist.forEach(function (d) { if (!place && (t.w === norm(d[1]) || t.w === d[0] || t.w === norm(d[2]))) { place = d; pi = i; } }); });
    var out = [];
    DATA.needs.forEach(function (n) {
      var cov = {}, bonus = 0;
      n.ph.forEach(function (ph) {
        var used = [], qual = [];
        for (var i = 0; i < ph.length; i++) {
          var f = -1, fq = 0;
          for (var j = 0; j < toks.length; j++) { if (used.indexOf(j) >= 0) continue; var m = nMatch(toks[j], ph[i]); if (onlyWeak && m < 1) m = 0; if (m > fq) { fq = m; f = j; if (m === 1) break; } }
          if (f < 0) return;
          used.push(f); qual.push(fq);
        }
        used.forEach(function (j, x) { cov[j] = Math.max(cov[j] || 0, qual[x]); });
        bonus = Math.max(bonus, (ph.length - 1) * 0.5);
      });
      var o = n.to.o ? DATA.byId[n.to.o] : null;
      if (n.to.dao && place && Object.keys(cov).length) { o = DATA.byId['dao' + place[0]] || null; if (o) cov[pi] = 1; }
      var got = 0, score = bonus, q = 0;
      content.forEach(function (j) { if (cov[j]) { got++; score += cov[j]; if (cov[j] > q) q = cov[j]; } });
      if (!got) return;
      toks.forEach(function (t, j) { if (cov[j] && content.indexOf(j) < 0) score += 0.25; });
      var c = got / content.length;
      if (c < 0.5) return;
      if (n.to.o && !o) return;
      out.push({ n: n, o: o, cov: c, score: score, q: q });
    });
    out.sort(function (a, b) { return b.cov - a.cov || b.score - a.score; });
    if (out.length && out[0].cov >= 1) out = out.filter(function (r) { return r.cov >= 1 || r.score >= out[0].score * 0.5; });
    /* a need that fits the typed words exactly wins over needs that only sound alike */
    if (out.some(function (r) { return r.cov >= 1 && r.q >= 1; })) out = out.filter(function (r) { return r.q >= 1; });
    return out.slice(0, 3);
  }
  function needGo(r) {
    var to = r.n.to;
    if (r.o) return { sub: names(r.o)[0] + (r.o.w ? ' \u00B7 ' + host(r.o.w) : ''), href: (T.o || '') + r.o.i + '.html', ic: r.o.c, card: r.o.i };
    if (to.direct) { var dp = PAGES.services; return { sub: r.n.sub ? r.n.sub[T.ne ? 1 : 0] : C.s_need_svc, href: dp ? dp.u + (MULTI ? '#dx-' + to.direct : '') : '#', ic: 'globe' }; }
    if (to.data !== undefined) { var xp = PAGES.data; return { sub: r.n.sub ? r.n.sub[T.ne ? 1 : 0] : C.s_need_data, href: xp ? xp.u + (MULTI && to.data ? '#pd-' + to.data : '') : '#', ic: 'chart' }; }
    if (to.postal) { var zp = PAGES.postal; return { sub: C.s_need_postal, href: zp ? zp.u : '#', ic: 'mail', pc: 1 }; }
    if (to.svc) { var sp = PAGES.services; return { sub: C.s_need_svc, href: sp ? sp.u + (MULTI ? '#svc-' + to.svc : '') : '#', ic: 'card' }; }
    if (to.dao || to.find) { var wp = PAGES.websites || { u: '#' }; return { sub: to.dao ? C.s_need_dao : C.s_need_find, href: wp.u, ic: 'district', find: to.find || 'District Administration Office' }; }
    var mp = PAGES.map || PAGES.websites || { u: '#' }; return { sub: C.s_need_local, href: mp.u, ic: 'district' };
  }
  function needClick(a, g, text) {
    a.addEventListener('click', function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (g.card) { e.preventDefault(); remember(text); openDlg(viewCard(g.card)); }
      else if (g.find) goFiltered('websites', g.find, e);
      else if (g.pc) goFiltered('postal', text, e);
      else remember(text);
    });
  }
  function needItem(r, text) {
    var g = needGo(r), a = item(g.ic, r.n.t[T.ne ? 1 : 0], g.sub, '', g.href);
    a.className += ' s-need'; needClick(a, g, text); return a;
  }
  window.GTN_needs = function (text) { return needsFor(text).map(function (r) { return [r.n.id, r.o ? r.o.i : '', r.cov, r.score]; }); };
  function search(keep) { return searchRun(keep, hit); }
  function searchRun(keep, M) {
    if (!q || !pop) return 0;
    var text = q.value.trim(), toks = tokens(text);
    if (!toks.length) { if (keep || document.activeElement === q) idle(); else closePop(); return 0; }
    pop.textContent = '';
    var total = 0, low = norm(text);
    var nd = DATA ? needsFor(text) : [], ndTop = nd.length && nd[0].cov >= 1;
    function showNeeds() { pop.appendChild(group(C.s_need, nd.length)); total += nd.length; nd.forEach(function (r) { pop.appendChild(needItem(r, text)); }); }
    if (ndTop) showNeeds();
    /* places */
    if (DATA) {
      var places = [];
      DATA.pv.forEach(function (p, i) { if (M(norm(p[1] + ' ' + p[2]), toks)) places.push({ t: p[1 + L], s: C.s_prov, h: '#', go: function () { openProvince(i); } }); });
      DATA.dist.forEach(function (d) {
        if (M(norm(d[1] + ' ' + d[2] + ' ' + d[0]), toks)) {
          var n = DATA.offices.filter(function (x) { return x.d === d[0]; }).length;
          places.push({ t: d[1 + L], s: C.s_dist + ', ' + DATA.pv[d[3]][1 + L] + ' \u00B7 ' + nOffices(n), h: MULTI && PAGES.websites ? PAGES.websites.u + '?d=' + d[0] : '#', go: function () { openDistrict(d[0]); } });
        }
      });
      if (places.length) {
        pop.appendChild(group(C.s_places, places.length)); total += places.length;
        places.slice(0, 4).forEach(function (p) { var b = item('district', p.t, p.s, '', p.h); b.addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); remember(text); p.go(); }); pop.appendChild(b); });
      }
      /* offices */
      var offs = DATA.offices.filter(function (x) { return M(x.q, toks); });
      if (offs.length) {
        offs.forEach(function (x) { var a = norm(x.n[0]), b = norm(x.n[1]); x._r = (a.indexOf(low) === 0 || b.indexOf(low) === 0) ? 0 : (a.indexOf(low) >= 0 || b.indexOf(low) >= 0) ? 1 : 2; });
        offs.sort(function (a, b) { return a._r - b._r || CAT_ORDER[a.c] - CAT_ORDER[b.c]; });
        total += offs.length;
        var p = PAGES.websites || { t: '', u: '#' };
        pop.appendChild(group(p.t, offs.length));
        offs.slice(0, 6).forEach(function (x) {
          var sub = [kindOf(x, gLabel(x)), placeOf(x)].filter(Boolean).join(' \u00B7 ');
          var b = item(x.c, names(x)[0], sub, '', (T.o || '') + x.i + '.html'); b.addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); remember(text); openDlg(viewCard(x.i)); }); pop.appendChild(b);
        });
        if (offs.length > 6) { var more = link('s-more', null, fill(T.seeAll || 'See all {n}', offs.length), p.u); more.appendChild(icon('arrow')); more.addEventListener('click', function (ev) { goFiltered('websites', text, ev); }); pop.appendChild(more); }
      }
    } else {
      var ld = el('p', 's-load', C.s_loading); pop.appendChild(ld);
      withData(function () { if (q.value.trim() === text) search(true); });
    }
    /* everything else: organisations, initiatives, policies, budget, open source */
    var idx = loadIndex(), groups = {};
    idx.forEach(function (r) { if (M(r[4], toks)) { (groups[r[0]] = groups[r[0]] || []).push(r); total++; } });
    Object.keys(PAGES).forEach(function (pid) {
      var rws = groups[pid]; if (!rws) return;
      var p = PAGES[pid];
      pop.appendChild(group(p.t, rws.length));
      rws.slice(0, 3).forEach(function (r) {
        var a = item(p.i, r[1], r[2], p.tone, p.u);
        a.addEventListener('click', function (ev) { goFiltered(pid, r[1], ev); });
        pop.appendChild(a);
      });
      if (rws.length > 3) { var more = link('s-more', null, fill(T.seeAll || 'See all {n}', rws.length), p.u); more.appendChild(icon('arrow')); more.addEventListener('click', function (ev) { goFiltered(pid, text, ev); }); pop.appendChild(more); }
    });
    if (!total && DATA && M === hit) return searchRun(keep, hitz);
    var plainN = total - (ndTop ? nd.length : 0);
    if (nd.length && !ndTop) showNeeds();
    if (!total && DATA) {
      var none = el('div', 's-none'); none.appendChild(el('b', '', T.noneH)); none.appendChild(el('p', '', T.noneP));
      none.appendChild(link('btn line', 'plus', T.suggest, (T.issues || '#') + '?title=' + encodeURIComponent('Suggest an entry') + '&body=' + encodeURIComponent('Searched for: ' + text + '\nOfficial page:'), true));
      pop.appendChild(none);
    }
    if (total) { var head = el('p', 's-line', fill(total === 1 ? T.result1 : T.resultN, total, text)); pop.insertBefore(head, pop.firstChild);
      if (M === hitz && C.s_fuzzy && plainN) pop.insertBefore(el('p', 's-tip s-fz', C.s_fuzzy), head.nextSibling); }
    openPop();
    return total;
  }
  if (q && pop) {
    q.addEventListener('input', function () { search(true); });
    q.addEventListener('focus', function () { withData(function () {}); search(true); });
    form.addEventListener('submit', function (e) { e.preventDefault(); remember(q.value); search(true); });
    $$('.try button').forEach(function (b) { b.addEventListener('click', function () { q.value = b.textContent; search(true); try { q.focus({ preventScroll: true }); } catch (e) {} }); });
    document.addEventListener('click', function (e) { if (!pop.hidden && !form.contains(e.target) && !(e.target.closest && e.target.closest('.try'))) closePop(); });
    form.addEventListener('keydown', function (e) {
      var items = $$('.s-item,.s-more,.s-chips .tag', pop), i = items.indexOf(document.activeElement);
      if (e.key === 'Escape') { closePop(); try { q.focus(); } catch (x) {} return; }
      if (e.key !== 'ArrowDown' && e.key !== 'ArrowUp') return;
      if (pop.hidden || !items.length) return;
      e.preventDefault();
      var n = e.key === 'ArrowDown' ? i + 1 : i - 1;
      if (n < 0) { try { q.focus(); } catch (x) {} return; }
      if (n >= items.length) n = items.length - 1;
      try { items[n].focus(); } catch (x) {}
    });
  }

  /* things handed over in the address: a filter from the home page search, ?q= a search, ?d= a district, ?o= an office */
  var handed = null;   /* what a search on another page handed over, for the blocks further down */
  if (MULTI) {
    try {
      var saved = JSON.parse(sessionStorage.getItem('gtn-q') || 'null');
      sessionStorage.removeItem('gtn-q');
      handed = saved;
      var cur = byId[body.getAttribute('data-page')], pq = param('q');
      if (saved && cur && saved.p === body.getAttribute('data-page') && cur._input) { cur._input.value = saved.q; cur._apply(); }
      else if (pq && cur && cur._input) { cur._input.value = pq; cur._apply(); }
      else if (pq && q) { q.value = pq; withData(function () { search(true); }); }
    } catch (e) {}
    if (param('d')) openDistrict(param('d'));
    if (param('o')) openCard(param('o'));
  }
  route();
  /* the office list is fetched once the page is idle, so the first card opens at once */
  if ($('.o-row,[data-hmap],[data-map]')) {
    var warm = function () { withData(function () {}); };
    if (window.requestIdleCallback) window.requestIdleCallback(warm, { timeout: 2500 }); else window.setTimeout(warm, 1200);
  }

  /* installable app, on the live site only: an offline copy, and an Install button in the menu when the browser offers one */
  if (T.sw && 'serviceWorker' in navigator) {
    window.addEventListener('load', function () { try { navigator.serviceWorker.register(T.sw, { updateViaCache: 'none' }).catch(function () {}); } catch (e) {} });
  }
  var offer = null, ibs = $$('[data-install]');
  window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); offer = e; ibs.forEach(function (b) { b.hidden = false; }); });
  window.addEventListener('appinstalled', function () { offer = null; ibs.forEach(function (b) { b.hidden = true; }); });
  ibs.forEach(function (b) {
    b.addEventListener('click', function () { if (!offer) return; try { offer.prompt(); } catch (e) {} offer = null; ibs.forEach(function (x) { x.hidden = true; }); });
  });

  /* the greeting types itself once when the home page opens */
  (function () {
    var h = $('h1[data-typed]');
    if (!h || still() || !window.setTimeout) return;
    var v = h.closest ? h.closest('.view') : null; if (v && v.hidden) return;
    var nodes = [], walk = function (n) { for (var c = n.firstChild; c; c = c.nextSibling) { if (c.nodeType === 3) nodes.push(c); else walk(c); } };
    walk(h);
    var full = nodes.map(function (n) { return n.nodeValue; }), parts = [];
    var seg = function (s) {
      try { if (window.Intl && Intl.Segmenter) { var out = [], it = new Intl.Segmenter(undefined, { granularity: 'grapheme' }).segment(s)[Symbol.iterator](), r; while (!(r = it.next()).done) out.push(r.value.segment); return out; } } catch (e) {}
      return s.match(/[\s\S][\u0900-\u0903\u093A-\u094F\u0951-\u0957\u0962\u0963\u200C\u200D]*/g) || [];
    };
    full.forEach(function (s, i) { seg(s).forEach(function (g) { parts.push([i, g]); }); });
    if (parts.length < 3) return;
    h.setAttribute('aria-label', h.textContent);
    nodes.forEach(function (n) { n.nodeValue = ''; });
    var caret = el('span', 'caret'); caret.setAttribute('aria-hidden', 'true'); h.appendChild(caret);
    h.classList.add('typing');
    var k = 0;
    (function tick() {
      if (k >= parts.length) { h.classList.remove('typing'); window.setTimeout(function () { if (caret.parentNode) caret.parentNode.removeChild(caret); }, 1800); return; }
      var p = parts[k++]; nodes[p[0]].nodeValue += p[1];
      window.setTimeout(tick, p[1] === ' ' ? 60 : 95);
    })();
  })();

  /* home numbers: the tiles rise in one after another and each number slides up into place when it comes into view. The number itself is
     always the true one, never counted up to. Off when the reader asked for less motion. */
  (function () {
    if (still() || !('IntersectionObserver' in window)) return;
    $$('.h-stats:not(.flat),[data-rise]').forEach(function (list) {
      list.classList.add('pre');
      var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { list.classList.add('in'); io.disconnect(); } }); }, { threshold: 0.12 });
      io.observe(list);
    });
  })();

  /* ------------------------------------------------------------------ the helper: answers only from what this site holds */
  (function () {
    if (!T.ask || !document.body || !C.s_ask_btn) return;
    var ASK = null, askWait = [], askLoading = false;
    function withAsk(cb) {
      if (ASK) { cb(false); return; }
      askWait.push(cb); if (askLoading) return; askLoading = true;
      function done(fail) { askLoading = false; var w = askWait; askWait = []; w.forEach(function (c) { try { c(fail); } catch (e) {} }); }
      function take() { ASK = window.GTN_ASK; ASK.faq.forEach(function (f) { f.h1 = clean(f.q[0] + ' ' + f.q[1] + ' ' + f.kw); f.h2 = ' ' + clean(f.a[0] + ' ' + f.a[1]); }); ASK.svc.forEach(function (v) { v.h1 = clean(v.t[0] + ' ' + v.t[1] + ' ' + v.kw); }); done(false); }
      if (window.GTN_ASK) { take(); return; }
      var sc = document.createElement('script'); sc.src = T.ask; sc.async = true;
      sc.onload = function () { if (window.GTN_ASK) take(); else done(true); };
      sc.onerror = function () { done(true); };
      document.head.appendChild(sc);
    }
    var STOP = {}, GEN = {};
    ('how do i the a an to for of in on at is are was what where which who when can could my me we you your get does did much many it this that and or with from about please need want '
      + 'kasari ke ko ka ki ma ra kati kaha kun mero garne line ho cha '
      + '\u0915\u0938\u0930\u0940 \u0915\u0947 \u0915\u094B \u0915\u093E \u0915\u0940 \u092E\u093E \u0930 \u0932\u093E\u0908 \u091B \u0939\u094B \u0915\u0924\u093F \u0915\u0939\u093E\u0901 \u0915\u0941\u0928 \u092E\u0947\u0930\u094B \u092E \u0917\u0930\u094D\u0928\u0947 \u0932\u093F\u0928\u0947 \u0939\u0941\u0928\u094D\u091B \u092C\u093E\u0930\u0947')
      .split(' ').forEach(function (w) { STOP[w] = 1; });
    'office offices karyalaya \u0915\u093E\u0930\u094D\u092F\u093E\u0932\u092F \u0915\u093E\u0930\u094D\u092F\u093E\u0932\u092F\u0939\u0930\u0942'.split(' ').forEach(function (w) { GEN[w] = 1; });
    var SUF = ['\u0939\u0930\u0942\u0915\u094B', '\u0939\u0930\u0942', '\u0932\u093E\u0908', '\u092C\u093E\u091F', '\u0938\u0901\u0917', '\u0915\u094B', '\u0915\u093E', '\u0915\u0940', '\u092E\u093E', '\u0932\u0947'];
    function stem(w) {
      if (!/[\u0900-\u097F]/.test(w)) return w;
      for (var i = 0; i < SUF.length; i++) { var x = SUF[i]; if (w.length > x.length + 1 && w.slice(-x.length) === x) return w.slice(0, -x.length); }
      return w;
    }
    function clean(text) { return norm(String(text || '').replace(/[?!.,;:"'()\/\u0964\u2019\u2018]/g, ' ')); }
    function words(text) { return clean(text).split(' ').filter(function (w) { return w && !STOP[w]; }).map(stem).filter(function (w) { return w && !STOP[w]; }); }
    /* a word counts when a word of the text starts with it; a short word has to be the whole word */
    function has(hay, w) { var h = ' ' + hay + ' '; if (w.length <= 3) return h.indexOf(' ' + w + ' ') >= 0; return h.indexOf(' ' + w) >= 0 || hitz(hay, [w]); }
    /* [share of the words found, how many of them in the question or its keywords]: an answer that only mentions a word is a weak match */
    function score(f, ws) { var sc = 0, top = 0; ws.forEach(function (w) { if (has(f.h1, w)) { sc += 2; top++; } else if (f.h2 && f.h2.indexOf(' ' + w) >= 0) sc += 1; }); return [sc / (2 * ws.length), top]; }

    var L2 = T.ne ? 1 : 0, open = false, greeted = false;
    var fab = el('button', 'ask-fab'); fab.type = 'button'; fab.setAttribute('aria-haspopup', 'dialog'); fab.setAttribute('aria-expanded', 'false');
    var fi = el('img'); fi.src = T.askIcon; fi.alt = ''; fi.width = 30; fi.height = 30; fab.appendChild(fi); fab.appendChild(el('span', '', C.s_ask_btn));
    var pan = el('section', 'ask-pan'); pan.hidden = true; pan.setAttribute('role', 'dialog'); pan.setAttribute('aria-label', C.s_ask_title);
    var hd = el('header', 'ask-hd'), hi = el('img'); hi.src = T.askIcon; hi.alt = ''; hi.width = 34; hi.height = 34; hd.appendChild(hi);
    var ht = el('div', 'ask-t'); ht.appendChild(el('b', '', C.s_ask_title)); ht.appendChild(el('small', '', C.s_ask_sub)); hd.appendChild(ht);
    var cls = btn('ask-x', 'close'); cls.setAttribute('aria-label', C.s_ask_close); hd.appendChild(cls); pan.appendChild(hd);
    var log = el('div', 'ask-log'); log.setAttribute('aria-live', 'polite'); pan.appendChild(log);
    var tries = el('div', 'ask-try'); (T.askTry || []).forEach(function (t) { var c = el('button', 'tag', t); c.type = 'button'; c.addEventListener('click', function () { ask(t); }); tries.appendChild(c); }); pan.appendChild(tries);
    var fm = el('form', 'ask-f'), inp = el('input'); inp.type = 'text'; inp.autocomplete = 'off'; inp.placeholder = C.s_ask_ph; inp.setAttribute('aria-label', C.s_ask_ph); inp.maxLength = 160;
    var send = btn('ask-go', 'arrow'); send.type = 'submit'; send.setAttribute('aria-label', C.s_ask_send); fm.appendChild(inp); fm.appendChild(send); pan.appendChild(fm);
    pan.appendChild(el('p', 'ask-note', C.s_ask_note));
    document.body.appendChild(fab); document.body.appendChild(pan);

    function bubble(cls2) { var b = el('div', 'ask-b ' + cls2); log.appendChild(b); return b; }
    function down(node) { try { log.scrollTop = node ? Math.max(0, node.offsetTop - 8) : log.scrollHeight; } catch (e) {} }
    function setOpen(on) {
      open = on; pan.hidden = !on; fab.hidden = on; fab.setAttribute('aria-expanded', String(on));
      if (on) { if (!greeted) { greeted = true; bubble('bot').appendChild(el('p', '', C.s_ask_hello)); } withAsk(function () {}); try { inp.focus({ preventScroll: true }); } catch (e) {} }
      else { try { fab.focus({ preventScroll: true }); } catch (e) {} }
    }
    fab.addEventListener('click', function () { setOpen(true); });
    cls.addEventListener('click', function () { setOpen(false); });
    pan.addEventListener('keydown', function (e) { if (e.key === 'Escape') { e.stopPropagation(); setOpen(false); } });
    fm.addEventListener('submit', function (e) { e.preventDefault(); ask(inp.value); });

    function svcHref(id) { var p = PAGES.services; return p ? p.u + (MULTI ? '#svc-' + id : '') : '#'; }
    function answer(text, b) {
      var ws = words(text), any = false;
      if (!ws.length) { b.appendChild(el('p', '', C.s_ask_none)); return; }
      var ws2 = ws.filter(function (w) { return !GEN[w]; }); if (!ws2.length) ws2 = ws;
      /* 1. a common question whose own words match */
      /* filler words (pay, bill, garne) do not decide which question fits; they only break a tie */
      var wsC = ws2.filter(function (w) { return !N_WEAK[w]; }); if (!wsC.length) wsC = ws2;
      var all = ASK.faq.map(function (f) { var r = score(f, wsC); return [r[0], f, r[1], score(f, ws2)[0]]; }).filter(function (r) { return r[0] >= 0.5; }).sort(function (x, y) { return y[0] - x[0] || y[3] - x[3]; });
      var ranked = all.filter(function (r) { return r[2] > 0; }), weak = all.filter(function (r) { return r[2] === 0; });
      var best = ranked.length ? ranked[0][1] : null, shownSvc = {};
      function showFaq(best, ranked) {
        any = true;
        b.appendChild(el('b', 'ask-q', best.q[L2])); b.appendChild(el('p', '', best.a[L2]));
        if (best.src && best.src.length) {
          var sp = el('p', 'ask-src', C.s_ask_src + ': ');
          best.src.forEach(function (r, i) { if (i) sp.appendChild(document.createTextNode(', ')); sp.appendChild(link('', null, r[L2] || host(r[2]), r[2], true)); });
          if (best.on) sp.appendChild(document.createTextNode('. ' + date(best.on)));
          b.appendChild(sp);
        }
        if (best.go) { shownSvc[best.go] = 1; var ln = el('p', 'ask-l'); ln.appendChild(link('btn line sm', 'card', C.s_ask_steps, svcHref(best.go))); b.appendChild(ln); }
        var also = ranked.slice(1, 3);
        if (also.length) {
          b.appendChild(el('p', 'ask-h', C.s_ask_also)); var box = el('div', 'ask-also');
          also.forEach(function (r) { var c = el('button', 'tag', r[1].q[L2]); c.type = 'button'; c.addEventListener('click', function () { ask(r[1].q[L2]); }); box.appendChild(c); });
          b.appendChild(box);
        }
      }
      if (best) showFaq(best, ranked);
      /* a need said in plain words that fits every word goes before a service card that only sounds alike */
      var nd0 = DATA ? needsFor(text) : [], needFirst = nd0.length && nd0[0].cov >= 1 && !nd0[0].n.to.svc;
      /* 2. a service card, when no question covered it */
      if (!best && !needFirst) {
        var sv = ASK.svc.map(function (v) { var n = 0; wsC.forEach(function (w) { if (has(v.h1, w)) n++; }); return [n / wsC.length, v]; }).filter(function (r) { return r[0] >= 0.5; }).sort(function (x, y) { return y[0] - x[0]; })[0];
        if (sv) { any = true; b.appendChild(el('b', 'ask-q', sv[1].t[L2])); b.appendChild(el('p', '', sv[1].s[L2])); var l2 = el('p', 'ask-l'); l2.appendChild(link('btn line sm', 'card', C.s_ask_steps, svcHref(sv[1].id))); b.appendChild(l2); }
      }
      /* 2b. a need said in plain words: the office or the service card for it */
      var needShown = false;
      if (!any && DATA) {
        nd0.slice(0, 2).forEach(function (r, i) {
          any = true; needShown = true;
          var g = needGo(r);
          b.appendChild(el(i ? 'p' : 'b', i ? 'ask-h' : 'ask-q', r.n.t[L2]));
          if (g.card) {
            if (!i) b.appendChild(el('p', '', C.s_ask_need));
            var nb = el('div', 'ask-o');
            [r.o].concat((r.n.al || []).map(function (id) { return DATA.byId[id]; })).filter(Boolean).slice(0, 3).forEach(function (x) {
              var c = el('button', 'ask-oc'); c.type = 'button'; c.appendChild(el('b', '', names(x)[0])); var sub = [kindOf(x, gLabel(x)), host(x.w)].filter(Boolean).join(' \u00B7 '); if (sub) c.appendChild(el('small', '', sub));
              c.addEventListener('click', function () { openDlg(viewCard(x.i)); }); nb.appendChild(c);
            });
            b.appendChild(nb);
          } else {
            var nl = el('p', 'ask-l'), na = link('btn line sm', g.ic === 'card' || g.ic === 'globe' ? g.ic : 'district', g.sub, g.href); needClick(na, g, text); nl.appendChild(na); b.appendChild(nl);
          }
        });
        if (needShown) b.appendChild(el('p', 'ask-src', C.s_ask_need_note));
      }
      /* 3. places and offices */
      if (DATA) {
        var place = null;
        DATA.dist.forEach(function (d) { if (place) return; var en = norm(d[1]), ne = norm(d[2]); ws2.forEach(function (w) { if (w === en || w === d[0] || w === ne || (ne.length > 2 && w.indexOf(ne) === 0)) place = d; }); });
        if (place) {
          any = true;
          var n = DATA.offices.filter(function (x) { return x.d === place[0]; }).length;
          b.appendChild(el('b', 'ask-q', place[1 + L2] + ', ' + DATA.pv[place[3]][1 + L2])); b.appendChild(el('p', '', nOffices(n)));
          var pb = btn('btn line sm', 'district', C.s_ask_place); pb.addEventListener('click', function () { openDistrict(place[0]); }); var pl = el('p', 'ask-l'); pl.appendChild(pb); b.appendChild(pl);
        }
        var offs = DATA.offices.filter(function (x) { return hit(x.q, ws2); });
        if (!offs.length && !best && !needShown) offs = DATA.offices.filter(function (x) { return hitz(x.q, ws2); });
        if (offs.length && !(place && offs.length > 12 && ws2.length === 1)) {
          any = true;
          var low = ws2.join(' ');
          offs.forEach(function (x) { var a1 = norm(x.n[0]), b1 = norm(x.n[1]); x._r = (a1.indexOf(low) === 0 || b1.indexOf(low) === 0) ? 0 : (a1.indexOf(low) >= 0 || b1.indexOf(low) >= 0) ? 1 : 2; });
          offs.sort(function (x, y) { return x._r - y._r || CAT_ORDER[x.c] - CAT_ORDER[y.c]; });
          b.appendChild(el('p', 'ask-h', C.s_ask_offices + ' \u00B7 ' + num(offs.length))); var ob = el('div', 'ask-o');
          offs.slice(0, 3).forEach(function (x) {
            var c = el('button', 'ask-oc'); c.type = 'button'; c.appendChild(el('b', '', names(x)[0])); var sub = [kindOf(x, gLabel(x)), placeOf(x)].filter(Boolean).join(' \u00B7 '); if (sub) c.appendChild(el('small', '', sub));
            c.addEventListener('click', function () { openDlg(viewCard(x.i)); }); ob.appendChild(c);
          });
          b.appendChild(ob);
        }
      }
      /* 4. nothing else: an answer that mentions the words */
      if (!any && weak.length) { showFaq(weak[0][1], weak); return; }
      if (!any) {
        b.appendChild(el('p', '', C.s_ask_none));
        var cp = PAGES.contact; if (cp) { var tl = el('p', 'ask-l'); tl.appendChild(link('btn line sm', 'plus', C.s_ask_tell, cp.u)); b.appendChild(tl); }
      }
    }
    function ask(text) {
      text = String(text || '').trim(); if (!text) return;
      if (!open) setOpen(true);
      inp.value = ''; tries.hidden = true;
      var u = bubble('me'); u.textContent = text;
      var b = bubble('bot'); b.appendChild(el('p', 'ask-wait', '\u2026'));
      down(u);
      withAsk(function (fail) {
        if (fail || !ASK) { b.textContent = ''; b.appendChild(el('p', '', C.s_ask_off)); return; }
        withData(function () { b.textContent = ''; try { answer(text, b); } catch (e) { b.appendChild(el('p', '', C.s_ask_none)); } down(u); });
      });
    }
    window.GTN_ask = ask;
  })();

  /* ------------------------------------------------------------------ direct services: two live feeds and the IMEI helper
     The reader's browser asks the source itself (Nepal Rastra Bank, the BIPAD portal); nothing passes through this site.
     Everything the feeds return is written as text, never as markup. When a feed does not answer, a link to the source shows. */
  (function () {
    var boxes = $$('[data-live]'), imei = $('[data-tool="imei"]');
    if (!boxes.length && !imei) return;
    function cacheGet(k, mins) { try { var v = JSON.parse(sessionStorage.getItem(k) || 'null'); if (v && Date.now() - v.t < mins * 60000) return v.d; } catch (e) {} return null; }
    function cacheSet(k, d) { try { sessionStorage.setItem(k, JSON.stringify({ t: Date.now(), d: d })); } catch (e) {} }
    function getJSON(url, key, mins, shape, ok, fail) {
      var c = cacheGet(key, mins); if (c) { ok(c); return; }
      if (!window.fetch) { fail(); return; }
      var done = false, timer = window.setTimeout(function () { if (!done) { done = true; fail(); } }, 15000);
      window.fetch(url, { credentials: 'omit', referrerPolicy: 'no-referrer' })
        .then(function (r) { if (!r.ok) throw new Error('status'); return r.json(); })
        .then(function (d) { var v = shape(d); if (done) return; done = true; window.clearTimeout(timer); cacheSet(key, v); ok(v); })
        .catch(function () { if (done) return; done = true; window.clearTimeout(timer); fail(); });
    }
    function failBox(box) {
      box.textContent = ''; box.appendChild(el('p', 'dx-fail', C.s_dx_fail));
      var w = el('p', 'dx-l'); w.appendChild(link('btn line sm', 'ext', C.s_dx_open_src, box.getAttribute('data-src'), true)); box.appendChild(w);
    }
    /* the calendar day in Nepal, which is 5 hours 45 minutes ahead of UTC */
    function npDay(off) { return new Date(Date.now() + (5 * 60 + 45) * 60000 + (off || 0) * 86400000).toISOString().slice(0, 10); }
    var FIRST = ['USD', 'EUR', 'GBP', 'AUD', 'INR', 'SAR', 'QAR', 'AED', 'MYR', 'KRW', 'JPY', 'CNY'];
    function rates(box) {
      var url = 'https://www.nrb.org.np/api/forex/v1/rates?page=1&per_page=10&from=' + npDay(-6) + '&to=' + npDay(0);
      getJSON(url, 'gtn-rates-' + npDay(0), 30, function (d) {
        var days = d.data.payload.filter(function (x) { return x && x.rates && x.rates.length; });
        days.sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; });
        var last = days[days.length - 1];
        return { date: String(last.date).slice(0, 10), rows: last.rates.map(function (r) { return [String(r.currency.iso3).slice(0, 3), String(r.currency.name).slice(0, 40), +r.currency.unit || 1, String(r.buy).slice(0, 12), String(r.sell).slice(0, 12)]; }) };
      }, function (v) {
        if (!/^\d{4}-\d\d-\d\d$/.test(v.date) || !v.rows.length) { failBox(box); return; }
        var rows = v.rows.slice().sort(function (a, b) { var x = FIRST.indexOf(a[0]), y = FIRST.indexOf(b[0]); return (x < 0 ? 99 : x) - (y < 0 ? 99 : y); });
        box.textContent = '';
        box.appendChild(el('p', 'dx-cap', fill(C.s_dx_asof, 0, date(v.date))));
        var tw = el('div', 'dx-tw'), tb = el('table', 'dx-tb'), th = el('thead'), hr = el('tr'), body = el('tbody');
        [C.s_dx_cur, C.s_dx_buy, C.s_dx_sell].forEach(function (h) { var c = el('th', '', h); c.setAttribute('scope', 'col'); hr.appendChild(c); });
        th.appendChild(hr); tb.appendChild(th);
        rows.forEach(function (r, i) {
          var tr = el('tr'); if (i >= 6) { tr.hidden = true; tr.className = 'dx-x'; }
          var h = el('th'); h.setAttribute('scope', 'row'); h.appendChild(document.createTextNode(r[0] + (r[2] > 1 ? ' ' + num(r[2]) : ''))); h.appendChild(el('small', '', r[1]));
          tr.appendChild(h); tr.appendChild(el('td', '', num(r[3]))); tr.appendChild(el('td', '', num(r[4]))); body.appendChild(tr);
        });
        tb.appendChild(body); tw.appendChild(tb); box.appendChild(tw);
        box.appendChild(el('p', 'dx-small', C.s_dx_npr));
        if (rows.length > 6) {
          var more = btn('btn line sm dx-more', 'list', fill(C.s_dx_all, rows.length)), open = false;
          more.setAttribute('aria-expanded', 'false');
          more.addEventListener('click', function () { open = !open; $$('.dx-x', body).forEach(function (tr) { tr.hidden = !open; }); more.lastChild.textContent = open ? C.s_dx_less : fill(C.s_dx_all, rows.length); more.setAttribute('aria-expanded', String(open)); });
          box.appendChild(more);
        }
      }, function () { failBox(box); });
    }
    function alerts(box) {
      var hz = {}; try { hz = JSON.parse(box.getAttribute('data-hz') || '{}'); } catch (e) {}
      getJSON('https://bipadportal.gov.np/api/v1/alert/?format=json&limit=8&ordering=-created_on', 'gtn-alerts', 15, function (d) {
        return d.results.filter(function (a) { return a && a['public'] !== false && a.createdOn; }).slice(0, 8).map(function (a) {
          return [String(a.title || '').slice(0, 160), String(a.titleNe || '').slice(0, 160), String(a.description || '').slice(0, 240), String(a.createdOn).slice(0, 16), a.hazard == null ? '' : String(a.hazard)];
        });
      }, function (v) {
        var since = npDay(-7), list = v.filter(function (a) { return /^\d{4}-\d\d-\d\dT\d\d:\d\d$/.test(a[3]) && a[3].slice(0, 10) >= since; }).slice(0, 5);
        box.textContent = '';
        if (!list.length) { box.appendChild(el('p', 'dx-wait', C.s_dx_none)); return; }
        var ul = el('ul', 'dx-al');
        list.forEach(function (a) {
          var li = el('li'); li.appendChild(el('b', '', (T.ne && a[1]) ? a[1] : (a[0] || a[1])));
          li.appendChild(el('small', '', [hz[a[4]] || '', date(a[3].slice(0, 10)) + ', ' + num(a[3].slice(11, 16))].filter(Boolean).join(' \u00B7 ')));
          if (a[2]) li.appendChild(el('p', '', a[2]));
          ul.appendChild(li);
        });
        box.appendChild(ul); box.appendChild(el('p', 'dx-small', C.s_dx_time));
      }, function () { failBox(box); });
    }
    boxes.forEach(function (box) { try { if (box.getAttribute('data-live') === 'rates') rates(box); else alerts(box); } catch (e) { failBox(box); } });
    /* IMEI: 15 digits whose last digit is a check digit (the Luhn sum); only a typing check, done on the device */
    if (imei) {
      var inp = $('input', imei), out = $('.dx-out', imei);
      var luhn = function (s) { var sum = 0; for (var i = 0; i < 15; i++) { var n = +s.charAt(i); if (i % 2 === 1) { n *= 2; if (n > 9) n -= 9; } sum += n; } return sum % 10 === 0; };
      var check = function () {
        var dg = ascii(inp.value).replace(/\D/g, '');
        out.className = 'dx-out';
        if (!dg.length) { out.textContent = ''; return; }
        if (dg.length !== 15) { out.textContent = fill(C.s_dx_imei_len, dg.length); out.className = 'dx-out bad'; return; }
        if (!luhn(dg)) { out.textContent = C.s_dx_imei_bad; out.className = 'dx-out bad'; return; }
        out.textContent = C.s_dx_imei_ok; out.className = 'dx-out ok';
        try { if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(dg).then(function () { out.textContent = C.s_dx_imei_ok + ' ' + C.s_dx_copied; }, function () {}); } catch (e) {}
      };
      imei.addEventListener('submit', function (e) { e.preventDefault(); check(); });
    }
  })();

  /* Ctrl K or Cmd K jumps to the search of the page; a page without one goes to the home page's search */
  document.addEventListener('keydown', function (e) {
    if (!(e.ctrlKey || e.metaKey) || e.altKey || e.shiftKey || String(e.key).toLowerCase() !== 'k') return;
    var t = null, hv = q && q.closest ? q.closest('.view') : null;
    if (q && !(hv && hv.hidden)) t = q;
    if (!t) t = $$('main input[type=search]').filter(function (i) { var w = i.closest ? i.closest('[hidden]') : null; return !w; })[0] || null;
    e.preventDefault();
    if (t) { try { t.focus(); if (t.select) t.select(); } catch (x) {} return; }
    var home = $('a.brand');
    if (home && home.getAttribute('href')) location.href = home.getAttribute('href').replace(/[?#].*$/, '') + '?k=1';
  });
  if (q && param('k') === '1') { try { q.focus(); } catch (x) {} }

  /* the search box types example searches until the reader uses it; "/" jumps to it */
  (function () {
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
    if (words.length < 2 || !window.setTimeout || still()) return;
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
    function start() { if (on || q.value) return; on = true; n = 0; dir = 1; timer = window.setTimeout(tick, 2600); }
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
    if (fx.length < 2 || still()) return;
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

  /* ------------------------------------------------------------------ services page: tiles that open a service's card in the pop-up
     The cards are written into the page, for readers without scripts and for search engines. Here they are taken out of the flow and
     shown one at a time. An address that ends in #svc-<id> or #dx-<id>, on this page or from another, opens that card. */
  (function () {
    var stores = $$('[data-sp-store]');
    if (!stores.length) return;
    var SV = {}, AT = {}, last = null;   /* AT: where a card came from: its store, the view it belongs to and the word before its name */
    stores.forEach(function (st) {
      var v = st.closest ? st.closest('.view') : null;
      $$('.sp', st).forEach(function (n) { SV[n.id] = n; AT[n.id] = { store: st, view: v, crumb: st.getAttribute('data-sp-store') || C.s_sp_crumb }; });
      if (st.parentNode) st.parentNode.removeChild(st);
    });
    function openSvc(id) {
      var n = SV[id];
      if (!n) return false;
      if (dlg && dlg.hasAttribute('open')) stack = [];   /* from one card to the next: in its place, not on top of it */
      openDlg({ path: [{ t: AT[id].crumb }, { t: n.getAttribute('data-sp-t') }], render: function (b) {
        if (last && last !== n && !last.parentNode) AT[last.id].store.appendChild(last);
        last = n; b.appendChild(n);
        var cur = $('.pd-pick [aria-current]', n), row = cur && cur.parentNode;
        if (row) row.scrollLeft = Math.max(0, cur.offsetLeft - row.offsetLeft - 40);
      } });
      var first = $('[data-first]', n);   /* a card that is a search: ready to type in, except where that would raise a phone's keyboard */
      if (first && window.matchMedia && window.matchMedia('(hover:hover)').matches) { try { first.focus({ preventScroll: true }); } catch (e) {} }
      return true;
    }
    var tiles = $$('.sg [data-sp]'), fi = $('[data-sp-filter]'), none = $('.sg-none'), grps = $$('.sg-grp');
    document.addEventListener('click', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('[data-sp],[data-copy-link],[data-share-link]') : null;
      if (!a || e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      if (a.hasAttribute('data-copy-link')) { copyText(a.getAttribute('data-copy-link'), a); return; }
      if (a.hasAttribute('data-share-link')) { try { navigator.share({ title: a.getAttribute('data-share-t'), url: a.getAttribute('data-share-link') }).catch(function () {}); } catch (x) {} return; }
      if (openSvc(a.getAttribute('data-sp'))) e.preventDefault();
    });
    if (navigator.share) Object.keys(SV).forEach(function (k) { $$('[data-share-link]', SV[k]).forEach(function (b) { b.hidden = false; }); });
    window.GTN_sp = function (id) { if (!SV[id]) return false; if (!MULTI && AT[id].view) show(AT[id].view.getAttribute('data-view')); openSvc(id); return true; };
    window.GTN_svc = { ids: Object.keys(SV), node: function (id) { return SV[id]; }, open: openSvc };
    /* the box above the tiles: plain words first, then by sound for a typo or Roman spelling */
    function applyF() {
      var toks = tokens(fi.value), n = 0, M = hit;
      function pass() { n = 0; tiles.forEach(function (a) { var on = !toks.length || M(a._q || (a._q = norm(a.getAttribute('data-q'))), toks); a.hidden = !on; if (on) n++; }); }
      pass();
      if (!n && toks.length) { M = hitz; pass(); }
      grps.forEach(function (g) { g.hidden = !$$('[data-sp]', g).some(function (a) { return !a.hidden; }); });
      if (none) none.hidden = n > 0;
    }
    if (fi) {
      fi.addEventListener('input', applyF);
      fi.addEventListener('keydown', function (e) {
        if (e.key !== 'Enter') return;
        var f = tiles.filter(function (a) { return !a.hidden; });
        if (f.length === 1) { e.preventDefault(); openSvc(f[0].getAttribute('data-sp')); }
      });
    }
    /* arriving with a card's address, or from a search result on another page */
    var h = '';
    try { h = decodeURIComponent((location.hash || '').slice(1)); } catch (e) {}
    if (SV[h]) window.GTN_sp(h);
    else if (handed && (handed.p === 'services' || handed.p === 'data')) {
      var one = Object.keys(SV).filter(function (k) { return SV[k].getAttribute('data-sp-t') === handed.q; })[0];
      if (one) openSvc(one); else if (fi) { fi.value = handed.q; applyF(); }
    }
  })();
  /* ------------------------------------------------------------------ Postal codes: how a search is read, shared by the page and the home page's box */
  var PCS = (function () {
    /* words of the question itself, not of a place */
    var STOP = {}; 'postal post code codes postcode zip pin pincode of ko for the new hulak number'.split(' ').concat(['हुलाक', 'कोड', 'को', 'पोस्टल', 'पोस्ट', 'जिप', 'पिन', 'नयाँ']).forEach(function (w) { STOP[w] = 1; });
    function latin(t) { return String(t).replace(/[\u0966-\u096F]/g, function (c) { return String(c.charCodeAt(0) - 0x0966); }); }
    return {
      latin: latin,
      toks: function (v) { return tokens(latin(v)).filter(function (t) { return !STOP[t]; }); },
      find: function (cards, toks) {
        var list = cards.filter(function (c) { return hit(c.k, toks); }), near = false;
        if (!list.length && !toks.some(function (t) { return /\d/.test(t); })) { list = cards.filter(function (c) { return hitz(c.k, toks); }); near = list.length > 0; }
        return { list: list, near: near };
      }
    };
  })();
  /* the postal code card (home page and Services page): the codes come with the first use of the box, and the first three answers show in place */
  (function () {
    var pn = window.GTN_svc && window.GTN_svc.node('dx-postal'), f = pn && $('[data-pch]', pn); if (!f || !T.postal) return;
    var fi = $('input', f), out = $('[data-pch-out]', f), line = $('[data-pch-line]', f), all = $('.pch-all', f), SHOW = 3;
    var cards = null, wait = [], loading = false, seq = 0;
    var L = function (k) { return f.getAttribute('data-l-' + k) || ''; };
    var W = T.ne ? 1 : 0;
    function take() {
      cards = window.GTN_POSTAL.map(function (r) {
        var tw = r[5] || ['', ''];
        return { r: r, k: [r[6], r[3][0], r[3][1], r[4][0], r[4][1], tw[0], tw[1], r[1], r[0]].join(' ').toLowerCase().replace(/[\u00B7,]/g, ' ') };
      });
    }
    function withCodes(cb) {
      if (!cards && window.GTN_POSTAL) take();
      if (cards) { cb(true); return; }
      wait.push(cb); if (loading) return; loading = true;
      function done(ok) { loading = false; var w = wait; wait = []; w.forEach(function (c) { c(ok); }); }
      var sc = document.createElement('script'); sc.src = T.postal; sc.async = true;
      sc.onload = function () { if (window.GTN_POSTAL) take(); done(!!cards); };
      sc.onerror = function () { done(false); };
      document.head.appendChild(sc);
    }
    function card(r) {
      var a = el('article', 'pzc'), t = el('div', 'pc-t'); a.setAttribute('data-pc', r[0]);
      t.appendChild(el('b', '', r[3][W])); t.appendChild(el('span', '', r[4][W])); a.appendChild(t);
      if (r[5]) { var p = el('p', 'pc-town'), ps = el('span'); p.appendChild(icon('district')); ps.appendChild(el('b', '', r[5][W])); ps.appendChild(document.createTextNode(' ')); ps.appendChild(el('small', '', C.s_pc_worked)); p.appendChild(ps); a.appendChild(p); }
      var c = el('p', 'pc-code'), n = el('span', 'pc-num', r[0].slice(0, 5)); n.setAttribute('aria-label', C.s_pc_code + ' ' + r[0]); n.appendChild(el('i', '', r[0].slice(5))); c.appendChild(n);
      var b = el('button', 'pc-copy'); b.type = 'button'; b.setAttribute('data-copy', r[0]); b.setAttribute('aria-label', C.s_pc_copy + ' ' + r[0]); b.appendChild(icon('copy')); b.appendChild(el('span', '', C.s_pc_copy));
      b.addEventListener('click', function () { copyText(r[0], b); }); c.appendChild(b); a.appendChild(c);
      var m = el('p', 'pc-meta', C.s_pc_lcode + ' '); m.appendChild(el('b', '', r[1])); m.appendChild(document.createTextNode(' \u00B7 ' + C.s_pc_ward + ' ')); m.appendChild(el('b', '', r[2])); a.appendChild(m);
      if (r[7]) { var g = el('p', 'pc-flag'); g.appendChild(icon('info')); g.appendChild(el('span', '', C.s_pc_flag)); a.appendChild(g); }
      return a;
    }
    function link(text) { all.firstChild.nodeValue = text; }
    function apply() {
      var toks = PCS.toks(fi.value), my = ++seq;
      if (!toks.length || toks.join('').length < 2) { out.textContent = ''; out.hidden = true; line.hidden = true; link(L('every')); return; }
      withCodes(function (ok) {
        if (my !== seq || !ok) return;
        var res = PCS.find(cards, toks), list = res.list;
        out.textContent = ''; list.slice(0, SHOW).forEach(function (c) { out.appendChild(card(c.r)); }); out.hidden = !list.length;
        line.textContent = !list.length ? L('none') : res.near ? L('near') : L('n').replace('{n}', num(list.length)); line.hidden = false;
        link(list.length > SHOW ? L('all').replace('{n}', num(list.length)) : L('every'));
      });
    }
    fi.addEventListener('focus', function () { withCodes(function () {}); });
    fi.addEventListener('input', apply);
    fi.addEventListener('search', apply);
    f.addEventListener('submit', function (e) {
      if (cards || window.GTN_POSTAL) { e.preventDefault(); apply(); return; }
      if (!MULTI) goFiltered('postal', fi.value, e);
    });
    all.addEventListener('click', function (e) { if (PCS.toks(fi.value).length) goFiltered('postal', fi.value, e); });
    window.GTN_pch = { shown: function () { return $$('.pzc', out).map(function (n) { return n.getAttribute('data-pc'); }); } };
  })();
  /* ------------------------------------------------------------------ Postal codes: a finder over the list's rows.
     The cards are in the page for readers without scripts; here they move into a store and show on a search or a pick. */
  (function () {
    var root = $('[data-pc-root]'); if (!root) return;
    var store = $('[data-pc-store]', root), fi = $('[data-pc-filter]', root), out = $('[data-pc-out]', root), line = $('[data-pc-line]', root);
    var browse = $('[data-pc-browse]', root), dsWrap = $('[data-pc-dists]', root);
    if (!store || !fi || !out || !line || !browse) return;
    var pvs = $$('[data-pc-pv]', root), ds = $$('[data-pc-d]', root);
    var cards = $$('.pzc', store).map(function (n) { return { n: n, k: n.getAttribute('data-k') || '', d: n.getAttribute('data-d') }; });
    if (store.parentNode) store.parentNode.removeChild(store);
    browse.hidden = false;
    var LIMIT = 30, L = function (k) { return root.getAttribute('data-l-' + k) || ''; };
    var latin = PCS.latin;
    function fill(t, o) { return t.replace(/\{(\w)\}/g, function (m, k) { return o[k] != null ? o[k] : m; }); }
    function say(text) { line.textContent = text; line.hidden = !text; }
    function paint(list) { out.textContent = ''; list.slice(0, LIMIT).forEach(function (c) { out.appendChild(c.n); }); out.hidden = !list.length; }
    function press(btns, attr, val) { btns.forEach(function (b) { b.setAttribute('aria-pressed', val && b.getAttribute(attr) === val ? 'true' : 'false'); }); }
    function pickPv(pv) {
      press(pvs, 'data-pc-pv', pv); press(ds, 'data-pc-d', '');
      ds.forEach(function (b) { b.hidden = b.getAttribute('data-pv') !== pv; });
      dsWrap.hidden = !pv; paint([]); say(pv ? L('pick') : '');
    }
    function pickD(b) {
      var d = b.getAttribute('data-pc-d'), list = cards.filter(function (c) { return c.d === d; });
      press(ds, 'data-pc-d', d); paint(list);
      say(fill(L('in'), { d: b.firstChild ? b.firstChild.textContent : '', n: num(list.length) }));
    }
    function apply() {
      var toks = PCS.toks(fi.value);
      pickPv('');
      if (!toks.length) return;
      var res = PCS.find(cards, toks), list = res.list, near = res.near;
      paint(list);
      say(!list.length ? L('none') : near ? L('near') : list.length > LIMIT ? fill(L('more'), { n: num(LIMIT), m: num(list.length) }) : fill(L('n'), { n: num(list.length) }));
    }
    fi.addEventListener('input', apply);
    fi.addEventListener('search', apply);
    pvs.forEach(function (b) { b.addEventListener('click', function () { fi.value = ''; pickPv(b.getAttribute('aria-pressed') === 'true' ? '' : b.getAttribute('data-pc-pv')); }); });
    ds.forEach(function (b) { b.addEventListener('click', function () { pickD(b); }); });
    root.addEventListener('click', function (e) {
      var b = e.target && e.target.closest ? e.target.closest('.pc-copy') : null;
      if (b) copyText(b.getAttribute('data-copy'), b);
    });
    var view = byId.postal; if (view) { view._input = fi; view._apply = apply; }
    window.GTN_pc = { n: cards.length, shown: function () { return $$('.pzc', out).map(function (n) { return n.getAttribute('data-pc'); }); } };
    var first = (handed && handed.p === 'postal' && handed.q) || (body.getAttribute('data-page') === 'postal' && param('q')) || '';
    if (first) { fi.value = first; apply(); }
  })();
})();
