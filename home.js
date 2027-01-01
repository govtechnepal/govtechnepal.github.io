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
  /* Clean addresses, on the live site only: GTN.cl = {b: '/' or '/ne/', p: the address of the page itself, t: its title}. There every card,
     office and form has an address without '#' or '.html'; an old address is turned into the new one when it is opened. */
  var CL = T.cl || null, EXT = CL ? '' : '.html', BASE_T = CL && CL.t ? CL.t : document.title;
  function addrOf(id) { var m = /^(svc|dx|pd)-(.+)$/.exec(id || ''); return CL && m ? CL.b + (m[1] === 'pd' ? 'data/' : 'services/') + m[2] : ''; }
  function cardUrl(u, id) { return addrOf(id) || u + '#' + id; }
  function setUrl(u, st) { try { if (location.pathname + location.search + location.hash !== u || st !== undefined) history.replaceState(st === undefined ? history.state : st, '', u); } catch (e) {} }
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
      if (ch === '\u092E' && src.charAt(i + 1) === '\u094D' && /[\u092A-\u092D\u0935]/.test(src.charAt(i + 2))) { lat += '\u0001n\u0001'; continue; }  /* m before p, b, v sounds like the dot of an anusvara */
      if (code >= 0x0900 && code <= 0x097F) { lat += '\u0001' + (DV[ch] || '') + '\u0001'; continue; }
      lat += /[a-z0-9]/.test(ch) ? ch : ' ';
    }
    lat = lat.replace(/m(?=[pbvwf])/g, 'n');
    /* Latin digraphs are folded only inside Latin runs; \u0001 keeps Devanagari letters from joining into one by accident */
    lat = lat.replace(/chh|ch/g, 'C').replace(/kh/g, 'k').replace(/gh/g, 'g').replace(/jh/g, 'j').replace(/th/g, 't').replace(/dh/g, 'd')
      .replace(/ph|f/g, 'p').replace(/bh/g, 'b').replace(/sh/g, 's').replace(/x/g, 'ks').replace(/[vw]/g, 'b').replace(/z/g, 'j').replace(/q/g, 'k')
      .replace(/c(?=[eiy])/g, 's').replace(/c/g, 'k').replace(/C/g, 'c').replace(/\u0001/g, '').replace(/[aeiou]/g, '').replace(/([a-z])\1+/g, '$1');
    return lat.replace(/\s+/g, ' ').trim();
  }
  /* The words of a text, each with its sound (s: the consonants) and its reading (z: the Latin spelling with long and short vowels,
     v and b, sh and s, and a silent last a made equal). The same sound counts only when the readings are close too: "mausam" and
     "museum" share their consonants and are not one word. Everything here runs on the reader's own device. */
  var DVV = { '\u093E': 'a', '\u093F': 'i', '\u0940': 'i', '\u0941': 'u', '\u0942': 'u', '\u0943': 'ri', '\u0947': 'e', '\u0948': 'ai', '\u094B': 'o', '\u094C': 'au',
    '\u0905': 'a', '\u0906': 'a', '\u0907': 'i', '\u0908': 'i', '\u0909': 'u', '\u090A': 'u', '\u090B': 'ri', '\u090F': 'e', '\u0910': 'ai', '\u0913': 'o', '\u0914': 'au' };
  function reading(w) {
    var src = w.replace(/\u091C\u094D\u091E/g, '\u0917\u094D\u092F'), out = '', i, ch, nx;
    if (/[\u0900-\u097F]/.test(src)) {
      for (i = 0; i < src.length; i++) {
        ch = src.charAt(i); nx = src.charAt(i + 1);
        if (DVV[ch]) { out += DVV[ch]; continue; }
        if (!DV[ch]) { if (/[a-z0-9]/.test(ch)) out += ch; continue; }
        out += ch === '\u092E' && nx === '\u094D' && /[\u092A-\u092D\u0935]/.test(src.charAt(i + 2)) ? 'n' : DV[ch].toLowerCase();
        if (ch !== '\u0902' && ch !== '\u0901' && ch !== '\u090B' && ch !== '\u0943' && nx !== '\u094D' && !/[\u093E-\u094C]/.test(nx)) out += 'a';
      }
    } else {
      out = src.replace(/chh|ch/g, 'C').replace(/([kgjtdb])h/g, '$1').replace(/ph|f/g, 'p').replace(/sh/g, 's').replace(/x/g, 'ks').replace(/[vw]/g, 'b').replace(/z/g, 'j')
        .replace(/q/g, 'k').replace(/c(?=[eiy])/g, 's').replace(/c/g, 'k').replace(/C/g, 'c').replace(/m(?=[pb])/g, 'n');
    }
    out = out.replace(/ee|ii/g, 'i').replace(/oo|uu/g, 'u').replace(/([a-z])\1+/g, '$1');
    return out.length > 3 ? out.replace(/a$/, '') : out;
  }
  function apart(a, b, max) {   /* how many letters two spellings differ by, counted no further than max */
    if (a === b) return 0;
    if (Math.abs(a.length - b.length) > max) return max + 1;
    var prev = [], cur, i, j, low;
    for (j = 0; j <= b.length; j++) prev[j] = j;
    for (i = 1; i <= a.length; i++) {
      cur = [i]; low = i;
      for (j = 1; j <= b.length; j++) { cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a.charAt(i - 1) === b.charAt(j - 1) ? 0 : 1)); if (cur[j] < low) low = cur[j]; }
      if (low > max) return max + 1;
      prev = cur;
    }
    return prev[b.length];
  }
  var WORDS = {}, SPLIT = {};
  function word(w) { return WORDS['_' + w] || (WORDS['_' + w] = { w: w, s: skel(w), z: reading(w), dv: /[\u0900-\u097F]/.test(w) }); }
  function wordsOf(text) { return SPLIT[text] || (SPLIT[text] = norm(text).split(/[^a-z0-9\u0900-\u0963\u0966-\u097F]+/).filter(Boolean).map(word)); }
  /* 0.9 the same reading, 0.8 the same sound and a close reading, 0.7 the same but for a y (shiksha, shikshya), 0.6 one letter off, 0 another word */
  function alike(t, k) {
    if (/\d/.test(t.w) || /\d/.test(k.w)) return 0;
    if (t.z === k.z && t.z.length > 2) return 0.9;
    var n = Math.max(t.z.length, k.z.length), max = n <= 5 || Math.min(t.s.length, k.s.length) <= 3 ? 1 : 2;
    if (t.s.length >= 3 && k.s.length >= 3) {
      if (t.s === k.s && apart(t.z, k.z, max) <= max) return 0.8;
      if (t.s.charAt(0) === k.s.charAt(0) && t.s.replace(/y/g, '') === k.s.replace(/y/g, '') && t.s.replace(/y/g, '').length >= 3 && apart(t.z, k.z, max) <= max) return 0.7;
    }
    if (!t.dv && !k.dv && t.w.length >= 6 && k.w.length >= 5 && t.w.charAt(0) === k.w.charAt(0) && apart(t.w, k.w, 1) <= 1) return 0.6;
    return 0;
  }
  function hitz(text, toks) {
    var ws = null, all = null;
    for (var i = 0; i < toks.length; i++) {
      if (text.indexOf(toks[i]) >= 0) continue;
      if (/\d/.test(ascii(toks[i]))) return false;
      var t = word(toks[i]), ok = false;
      if (t.s.length < 2 || t.s.indexOf(' ') >= 0) return false;
      if (!ws) ws = wordsOf(text);
      for (var j = 0; j < ws.length && !ok; j++) {
        var k = ws[j];
        ok = (t.s === k.s && t.s.length === 2 && t.z === k.z) || alike(t, k) > 0
          || (t.s.length >= 4 && k.s.length > t.s.length && k.s.indexOf(t.s) >= 0 && (k.s.indexOf(t.s) > 0 || apart(t.z, k.z.slice(0, t.z.length), 2) <= 2));
      }
      /* two words typed as one, or one as two: kisansuchikaran */
      if (!ok && t.s.length >= 6) { if (all == null) all = ws.map(function (x) { return x.s; }).join(''); ok = all.indexOf(t.s) >= 0; }
      if (!ok) return false;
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
  /* an address with a line of its own beside it (data/website-notes.json): a * on the link, and the line where there is room */
  function star(x) { return x.wn ? ' *' : ''; }
  function webNote(x, l) { return x.wn ? el('small', 'oc-wn', '* ' + x.wn[l == null ? (T.ne ? 1 : 0) : l]) : null; }
  function host(u) { return String(u || '').replace(/^[a-z]+:\/\//i, '').replace(/^www\./i, '').replace(/[/?#].*$/, ''); }
  function date(iso) {
    var p = String(iso || '').split('-'); if (p.length !== 3 || !T.mon) return iso || '';
    return T.ne ? num(p[0]) + ' ' + T.mon[+p[1] - 1] + ' ' + num(+p[2]) : (+p[2]) + ' ' + T.mon[+p[1] - 1] + ' ' + p[0];
  }
  function still() { try { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); } catch (e) { return true; } }
  function param(k) { try { return new URLSearchParams(location.search).get(k) || ''; } catch (e) { return ''; } }
  /* the reader's pick of a language, made with the switch (?lang=), is kept: English pages go to Nepali unless English was picked */
  (function () { var lp = param('lang'); if (lp === 'en' || lp === 'ne') { try { localStorage.setItem('gtn-lang', lp); } catch (e) {} } })();

  document.addEventListener('click', function (e) { var a = e.target && e.target.closest ? e.target.closest('a.lang') : null, l = a && a.getAttribute('lang'); if (l === 'en' || l === 'ne') { try { localStorage.setItem('gtn-lang', l); } catch (x) {} } }, true);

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
      if (x.c === 'local') parts.push(/^rural/i.test(g[0]) ? 'gaupalika gaunpalika gaupaalika' : 'nagarpalika nagar palika');   // how people type the kind in Roman letters
      x.q = norm(parts.join(' '));
    });
    DATA = { offices: d.offices, byId: byId, pv: d.places.pv, dist: d.places.d, dBySlug: dBySlug, groups: d.groups, needs: [], under: (d.under || {}).u || {}, mid: (d.under || {}).x || {} };
    try { DATA.needs = prepNeeds((d.needs || []).concat(d.needsx || [])); } catch (e) {}
    var w = waiting; waiting = []; w.forEach(function (cb) { try { cb(DATA); } catch (e) {} });
  }
  var ixOn = false;
  function withIndex() {
    if (!T.ix || ixOn || window.GTN_INDEX) return; ixOn = true;
    var s = document.createElement('script'); s.src = T.ix; s.async = true;
    s.onload = function () { NEAR = null; if (q && pop && !pop.hidden && q.value.trim()) search(true); };
    s.onerror = function () { ixOn = false; };
    document.head.appendChild(s);
  }
  function withData(cb) {
    withIndex();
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
  function pageUrl(x) { return (T.share || '') + 'o/' + x.i + EXT; }

  /* ------------------------------------------------------------------ the pop-up */
  var dlg = null, dBody, dCrumbs, dBack, stack = [], pushed = false, lastFocus = null;
  var under = '', SEEN = {};   /* clean addresses: the address under the pop-up, and the cards already shown, by address */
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
    if (!CL) window.addEventListener('popstate', function () { if (dlg.hasAttribute('open')) { pushed = false; closeDlg(true); } });
  }
  if (CL) window.addEventListener('popstate', function (e) {
    var s = e.state;
    if (s && s.gtnDlg && s.u) { if (SEEN[s.u]) openDlg(SEEN[s.u], 'again'); else location.reload(); return; }   /* forward again to a card */
    if (dlg && dlg.hasAttribute('open')) { pushed = false; closeDlg(true); }
  });
  function paintDlg() {
    var v = stack[stack.length - 1];
    if (CL) {
      if (v.u) SEEN[v.u] = v;
      setUrl(v.u || under, { gtnDlg: 1, u: v.u || '' });
      document.title = v.u && v.path && v.path.length ? v.path[v.path.length - 1].t + ' \u00B7 ' + (T.ne ? 'गभटेक नेपाल' : 'GovTech Nepal') : BASE_T;
    }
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
    function up() { try { dBody.scrollTop = 0; dlg.scrollTop = 0; } catch (e) {} }
    up(); if (window.requestAnimationFrame) window.requestAnimationFrame(up);
  }
  function pushView(v) { stack.push(v); paintDlg(); }
  function openDlg(v, how) {   /* how: 'again' by the Forward button, or the page's own address when the page was opened at the card's address */
    ensureDlg();
    if (!dlg.hasAttribute('open')) {
      lastFocus = document.activeElement; stack = [];
      try { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', ''); } catch (e) { dlg.setAttribute('open', ''); }
      body.classList.add('dlg-on');
      if (CL && how) { pushed = how === 'again'; under = pushed ? CL.p || location.pathname : how; }
      else {
        under = CL ? location.pathname + location.search : '';
        try { history.pushState({ gtnDlg: 1 }, ''); pushed = true; } catch (e) { pushed = false; }
      }
    } else if (how) stack = [];
    pushView(v);
  }
  function backDlg() { if (stack.length > 1) { stack.pop(); paintDlg(); } else closeDlg(); }
  function closeDlg(fromPop) {
    if (!dlg || !dlg.hasAttribute('open')) return;
    try { if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); } catch (e) { dlg.removeAttribute('open'); }
    body.classList.remove('dlg-on'); stack = [];
    var was = pushed; pushed = false;
    if (CL) document.title = BASE_T;
    if (was && !fromPop) { try { history.back(); } catch (e) {} }
    else if (CL && !fromPop) setUrl(under, null);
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
    (x.ph || []).forEach(function (p) { out.push({ label: p[0], text: digits(p[1]), href: p[2] }); });
    (x.tf || []).forEach(function (p) { out.push({ label: C.c_tollfree, text: digits(p[1]), href: p[2] }); });
    if (x.fx) out.push({ label: C.c_fax, text: digits(x.fx), href: '' });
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
    if (x.w) lines.push(C.c_web + ': ' + x.w + star(x)); if (x.wn) lines.push('* ' + x.wn[T.ne ? 1 : 0]);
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
  function digits(s) { return T.ne ? String(s).replace(/\d/g, function (d) { return String.fromCharCode(0x966 + +d); }) : String(s).replace(/[\u0966-\u096F]/g, function (d) { return String(d.charCodeAt(0) - 0x966); }); }
  function personNode(p) {
    var s = el('span', 'oc-p');
    if (p.n) s.appendChild(el('b', '', p.n));
    var role = p.t || (p.n || (p.r || []).length !== 1 ? p.rw : ''); if (role) s.appendChild(el('span', 'oc-role', role));   /* without a name the row already says what the number is */
    if (p.p) { if (p.th) { var a = el('a', '', digits(p.p)); a.href = p.th; s.appendChild(a); } else s.appendChild(el('span', '', digits(p.p))); }
    if (p.e) { var m = el('a', '', p.e); m.href = 'mailto:' + p.e; s.appendChild(m); }
    return s;
  }
  function complaintNode(c) {
    var s = el('span', 'oc-p');
    if (c.l && c.u) { var a = el('a', '', c.l); a.href = c.u; a.target = '_blank'; a.rel = 'noopener'; s.appendChild(a); }
    else if (c.l && c.l !== c.e) s.appendChild(el('b', '', c.l));
    else if (c.u) { var u = el('a', '', host(c.u)); u.href = c.u; u.target = '_blank'; u.rel = 'noopener'; s.appendChild(u); }
    if (c.p) s.appendChild(el('span', '', digits(c.p)));
    if (c.e) { var m = el('a', '', c.e); m.href = 'mailto:' + c.e; s.appendChild(m); }
    return s;
  }
  /* the blue tick beside a name: the details were matched with the office's own website, and when. A button where it stands alone,
     a plain picture inside a link or a button. The words come up on tap, hover or focus (tkShow). */
  function tick(on, plain, page) {
    var t = el(plain ? 'span' : 'button', 'tk'); if (plain) t.setAttribute('role', 'img'); else t.type = 'button';
    t.setAttribute('aria-label', String((page ? C['tk_t' + page] : C.tk_t) || '').replace('{date}', date(on))); t.appendChild(icon('tick')); return t;
  }
  function addTick(b, x, plain) { if (b && x.k) { b.appendChild(document.createTextNode(' ')); b.appendChild(tick(x.ro, plain, x.k === 2 ? x.kt || 'p' : '')); } }
  var tkB = null, tkOf = null, tkPin = false;
  function tkHide() { if (tkB && tkB.parentNode) tkB.parentNode.removeChild(tkB); tkB = tkOf = null; tkPin = false; }
  function tkShow(t) {
    if (tkOf === t) return; tkHide(); tkOf = t;
    var home = t.closest('dialog,.ask-pan') || body, W = document.documentElement.clientWidth, r = t.getBoundingClientRect(), lim = home === body ? { left: 0, right: W, bottom: window.innerHeight } : home.getBoundingClientRect();
    tkB = el('span', 'tk-b', t.getAttribute('aria-label')); tkB.setAttribute('aria-hidden', 'true'); home.appendChild(tkB);
    var z = tkB.getBoundingClientRect(), x = Math.max(lim.left + 10, Math.min(r.left + r.width / 2 - z.width / 2, Math.min(lim.right, W) - z.width - 10)), y = r.bottom + 7;
    if (y + z.height > Math.min(lim.bottom, window.innerHeight) - 8) y = r.top - z.height - 7;
    tkB.style.left = Math.round(x - z.left) + 'px'; tkB.style.top = Math.round(y - z.top) + 'px';
  }
  function tkAt(e) { return e.target && e.target.closest ? e.target.closest('.tk[aria-label]') : null; }
  document.addEventListener('click', function (e) {
    var t = tkAt(e); if (!t || t.tagName !== 'BUTTON') { tkHide(); return; }
    e.preventDefault(); e.stopPropagation(); if (tkPin && tkOf === t) tkHide(); else { tkShow(t); tkPin = true; }
  }, true);
  document.addEventListener('mouseover', function (e) { var t = tkAt(e); if (t) { t.removeAttribute('title'); tkShow(t); } else if (tkB && !tkPin) tkHide(); });
  document.addEventListener('focusin', function (e) { var t = tkAt(e), v = false; try { v = t && t.matches(':focus-visible'); } catch (x) {} if (v) tkShow(t); else if (!t) tkHide(); });
  document.addEventListener('scroll', function () { if (tkB) tkHide(); }, true);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && tkB) { e.preventDefault(); e.stopPropagation(); tkHide(); } }, true);
  $$('.o-row[data-k]').forEach(function (r) { var b = $('.o-name b', r); if (b) addTick(b, { k: r.hasAttribute('data-kp') ? 2 : 1, kt: r.getAttribute('data-kp'), ro: r.getAttribute('data-k') }); });

  /* the office's own logo, or the sign of its kind where there is none; a picture that fails gives way to the sign */
  var OBASE = String(T.data || 'offices.js').replace(/offices\.js.*$/, '') + 'assets/off/';
  function offIco(x, cls) {
    var s = el('span', cls); if (!x.lg) { s.appendChild(icon(x.c)); return s; }
    var m = el('img'); m.alt = ''; m.loading = 'lazy'; m.decoding = 'async'; s.className += x.lw ? ' lgo w' : ' lgo';
    m.addEventListener('error', function () { s.className = cls; s.textContent = ''; s.appendChild(icon(x.c)); });
    m.src = OBASE + x.lg + '.webp'; s.appendChild(m); return s;
  }

  /* what stands under an office and above it. The numbers are made once, by src/tree.py, for the chart, the lists and the cards alike. l: 0 English, 1 Nepali */
  var UW = { m: ['ministry', 'ministries', '\u092E\u0928\u094D\u0924\u094D\u0930\u093E\u0932\u092F'], d: ['department', 'departments', '\u0935\u093F\u092D\u093E\u0917'], o: ['office', 'offices', '\u0915\u093E\u0930\u094D\u092F\u093E\u0932\u092F'], a: ['mission abroad', 'missions abroad', '\u0935\u093F\u0926\u0947\u0936\u0938\u094D\u0925\u093F\u0924 \u0928\u093F\u092F\u094B\u0917'], b: ['body', 'bodies', '\u0928\u093F\u0915\u093E\u092F'] };
  var UT = { dep: ['Departments and offices', 'विभाग र कार्यालय'], min: ['Ministries and offices', 'मन्त्रालय र कार्यालय'], off: ['Offices under it', 'मातहतका कार्यालय'], own: ['Its own offices', 'आफ्नै कार्यालय'], bod: ['Funds, boards and companies', 'कोष, बोर्ड र कम्पनी'],
    go: ['See them by district', 'जिल्लाअनुसार हेर्नुहोस्'], all: ['See the chart', 'संरचना हेर्नुहोस्'], x: ['{n} of these have no card here yet.', 'यीमध्ये {n} को कार्ड यहाँ आउन बाँकी छ।'], x1: ['1 of these has no card here yet.', 'यीमध्ये १ को कार्ड यहाँ आउन बाँकी छ।'],
    up: ['Works under', 'कसको मातहत'], upb: ['Answers to', 'सम्बद्ध निकाय'], upm: ['Province government', 'प्रदेश सरकार'] };
  function numIn(n, l) { return l ? String(n).replace(/[0-9]/g, function (d) { return NE_D.charAt(+d); }) : String(n); }
  function underOf(x) { return DATA && DATA.under[x.i]; }
  function underText(x, l) { var g = underOf(x); if (l == null) l = L; return g ? g.n.map(function (n) { return numIn(n[1], l) + ' ' + UW[n[0]][l ? 2 : n[1] === 1 ? 0 : 1]; }).join(', ') : ''; }
  function chartUrl(g) { return (T.o || '').replace(/o\/$/, '') + 'structure' + (CL || /^https:/.test(T.o || '') ? '' : '.html') + '?' + g.at; }
  function inPv(x, t) { return /-ocmcm$/.test(x.i) ? t.replace(/ \([^()]* \u092A\u094D\u0930\u0926\u0947\u0936\)$|, [A-Z]\w+ Province$/, '') : t; }   /* under its province a ministry's name needs no province */
  function underNode(x, l, told) {   /* the departments of a ministry with the number of their offices; each opens its own card, the button leads to the chart */
    var g = underOf(x); if (!g) return null; if (l == null) l = L;
    var s = el('section', 'un'), pv = g.n[0][0] === 'm', h = el('h3', '', UT[g.k ? pv ? 'min' : 'dep' : 'off'][l]);
    s.appendChild(h); if (!told) s.appendChild(el('p', 'un-n', underText(x, l)));
    if (g.k) {
      var d = el('div', 'dg');
      g.k.forEach(function (k) {
        var o = k[0] ? DATA.byId[k[0]] : null, nm = o ? (l ? o.n[1] || o.n[0] : o.n[0] || o.n[1]) : l ? k[3] || k[2] : k[2] || k[3], b;
        if (o) { b = el('button', 'dc'); b.type = 'button'; b.addEventListener('click', function () { openDlg(viewCard(o.i)); }); }
        else { b = el(k[4] ? 'a' : 'span', 'dc off'); if (k[4]) { b.href = k[4]; b.rel = 'noopener'; b.target = '_blank'; } }
        b.appendChild(el('b', '', inPv(x, nm))); if (k[1]) b.appendChild(el('small', '', numIn(k[1], l) + ' ' + UW.o[l ? 2 : k[1] === 1 ? 0 : 1])); d.appendChild(b);
      });
      var more = function (t, n, w) { var b = el(w ? 'a' : 'span', 'dc off'); if (w) b.href = chartUrl(g); b.appendChild(el('b', '', t)); b.appendChild(el('small', '', n)); d.appendChild(b); };
      if (g.s) more(UT.own[l], numIn(g.s, l) + ' ' + UW.o[l ? 2 : g.s === 1 ? 0 : 1]);
      if (g.b) more(UT.bod[l], numIn(g.b, l) + ' ' + UW.b[l ? 2 : g.b === 1 ? 0 : 1], true);
      s.appendChild(d);
    }
    var far = g.n.some(function (n) { return n[0] === 'o'; }), p = el('p', 'un-go'); p.appendChild(link('btn line sm', 'federal', UT[far ? 'go' : 'all'][l], chartUrl(g))); s.appendChild(p);
    if (g.x) s.appendChild(el('p', 'un-x', UT[g.x === 1 ? 'x1' : 'x'][l].replace('{n}', numIn(g.x, l))));
    return s;
  }
  function upNode(x) {   /* the line up: Ministry of Finance > Department of Customs */
    if (!DATA || !x.up) return null;
    var way = [], i = x.up, n = 0; while (i && n++ < 9) { var o = DATA.byId[i], m = DATA.mid[i]; if (!o && !m) break; way.unshift([i, o, m]); i = o ? o.up : m[2]; }
    if (!way.length) return null;
    var p = el('p', 'oc-up'); p.appendChild(el('span', '', UT[x.uk === 'b' ? 'upb' : x.uk === 'm' ? 'upm' : 'up'][L] + ': '));
    way.forEach(function (w, k) {
      if (k) p.appendChild(el('i', '', ' \u203A '));
      if (!w[1]) { p.appendChild(el('b', '', w[2][L] || w[2][1 - L])); return; }
      var b = el('button', '', names(w[1])[0]); b.type = 'button'; b.addEventListener('click', function () { openDlg(viewCard(w[0])); }); p.appendChild(b);
    });
    return p;
  }
  function cardNode(x, ctx, page) {
    var nm = names(x), box = el('div', 'oc-in');
    /* head */
    var head = el('div', 'oc-h'); head.appendChild(offIco(x, 'ico'));
    var ht = el('div', 'oc-ht');
    var kind = kindOf(x, ctx.gl); if (kind) ht.appendChild(el('p', 'oc-kind', kind));
    var hn = el(page ? 'h1' : 'h2', 'oc-name', nm[0]); addTick(hn, x); ht.appendChild(hn);
    if (nm[1]) ht.appendChild(el('p', 'oc-alt', nm[1]));
    if (x.s !== 'live') { var st = el('span', 'st st-' + x.s); st.appendChild(icon(x.s === 'listed' ? 'list' : 'alert')); st.appendChild(document.createTextNode((T.st || {})[x.s] || x.s)); ht.appendChild(st); }
    var upn = page ? null : upNode(x); if (upn) ht.appendChild(upn);
    head.appendChild(ht); box.appendChild(head);
    /* quick actions */
    var acts = el('div', 'oc-acts'), phones = phoneLines(x), firstTel = null;
    phones.forEach(function (p) { if (!firstTel && p.href) firstTel = p; });
    if (firstTel) acts.appendChild(link('btn primary', 'phone', C.c_call, firstTel.href));
    if (x.w) acts.appendChild(link('btn line', 'globe', C.c_site + star(x), x.w, true));
    if (x.em) acts.appendChild(link('btn line', 'mail', C.c_mail, 'mailto:' + x.em[0][1]));
    var fp = (T.pages || {}).forms; if (fp && /^District Administration Office/.test(x.n[0] || '')) acts.appendChild(link('btn line', 'doc', C.c_forms, fp.u + (CL ? '?office=dao' : '#o=dao')));
    if (acts.firstChild) box.appendChild(acts);
    if (x.wn) box.appendChild(webNote(x));
    if (!page) { var un = underNode(x); if (un) box.appendChild(un); }   /* an office's own page has the chart */
    /* the fixed fields */
    var dl = el('dl', 'oc-dl');
    function row(label, nodes, ic) {
      var d = el('div'), dt = el('dt'); dt.appendChild(icon(ic)); dt.appendChild(el('span', '', label)); d.appendChild(dt);
      var dd = el('dd');
      if (nodes.length) nodes.forEach(function (n) { dd.appendChild(n); }); else { dd.appendChild(el('span', 'oc-none', C.c_none)); d.className = 'empty'; }
      d.appendChild(dd); dl.appendChild(d);
    }
    var loc = []; if (x.a) loc.push(el('span', 'oc-l', x.a)); if (ctx.pl) loc.push(el('span', 'oc-l', ctx.pl));
    if (x.ab) {   /* the tech organisations: what the office does, and where that was read */
      var n1 = T.ne ? 1 : 0, as = el('small', 'oc-as', C.c_source + ': '); as.appendChild(link('', null, x.ab[2][n1], x.ab[2][2], true));
      row(C.c_about, [el('span', 'oc-l', x.ab[n1])].concat(x.ab[4].map(function (l) { return link('oc-l', null, l[n1], l[2], true); }), [as]), 'info');
    }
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
    row(C.c_web, x.w ? [link('oc-w', null, host(x.w) + star(x), x.w, true)] : [], 'globe');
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
    if (x.src) { src.appendChild(link('', null, host(x.src) + star(x), x.src, true)); src.appendChild(document.createTextNode(', ')); }
    src.appendChild(document.createTextNode(((T.std || {})[x.pl] || (T.std || {})[x.s] || '') + ', ' + (T.read || '') + ' ' + date(x.ro)));
    row(C.c_source, [src], 'check');
    var nt = x.nt && x.pl ? x.nt.replace(/The [a-z, ]+ on this card comes? from the (parent office's|official) list\./, '').trim() : x.nt; // the source line says it, in the page's language
    if (nt) row(C.c_note, [el('span', 'oc-l', nt)], 'info');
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
    if (!page) foot.appendChild(link('', 'ext', C.c_page, (T.o || '') + x.i + EXT, !MULTI));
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
  function rowBtn(x, pop, place) {   /* pop: on a page, not in a pop-up, so the card opens as one */
    var nm = names(x), ctx = ctxOf(x), r = el('div', 'pr'); r.setAttribute('data-q', x.q);
    var h = el('button', 'pr-h'); h.type = 'button'; h.setAttribute('aria-expanded', 'false');
    h.appendChild(offIco(x, 'ico sm'));
    var t = el('span', 'pr-t'), tb = el('b', '', nm[0]); addTick(tb, x, true); t.appendChild(tb);
    if (nm[1]) t.appendChild(el('span', 'pr-alt', nm[1]));
    var line = [underText(x), place ? placeOf(x) : kindOf(x, ctx.gl), x.a].filter(Boolean).join(' \u00B7 '); if (line) t.appendChild(el('small', '', line));
    h.appendChild(t); h.appendChild(icon('chev', 'i go')); r.appendChild(h);
    var c = el('div', 'pr-c'), tel = null;
    phoneLines(x).forEach(function (p) { if (!tel && p.href) tel = p; });
    if (tel) c.appendChild(link('pr-l', 'phone', tel.text, tel.href));
    if (x.em) c.appendChild(link('pr-l', 'mail', x.em[0][1], 'mailto:' + x.em[0][1]));
    if (x.w) { c.appendChild(link('pr-l', 'globe', host(x.w) + star(x), x.w, true)); if (x.wn) c.appendChild(webNote(x)); }
    if (c.firstChild) r.appendChild(c); else r.classList.add('bare');
    var box = null;
    h.addEventListener('click', function () {
      if (pop) { openCard(x.i); return; }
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
  function pvSlug(i) { return DATA.pv[i][1].toLowerCase().replace(/ province$/, '').replace(/[^a-z]+/g, '-'); }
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
    return { u: CL ? CL.b + 'websites?p=' + pvSlug(i) : '', path: [{ t: C.pl_nepal, go: viewNepal }, { t: pvName(i) }], render: function (b) {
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
    return { u: CL ? CL.b + 'websites?d=' + slug : '', path: [{ t: C.pl_nepal, go: viewNepal }, { t: pvName(d[3]), go: function () { return viewProvince(d[3]); } }, { t: d[1 + L] }], render: function (b) {
      var all = DATA.offices.filter(function (x) { return x.d === slug; });
      var fed = all.filter(function (x) { return x.c === 'district' && DATA.groups[x.g][2] !== 'District Coordination Committee'; });
      var dcc = all.filter(function (x) { return x.c === 'district' && DATA.groups[x.g][2] === 'District Coordination Committee'; });
      var loc = all.filter(function (x) { return x.c === 'local'; }), other = all.filter(function (x) { return x.c !== 'local' && x.c !== 'district'; });
      var prov = DATA.offices.filter(function (x) { return x.c === 'province' && x.pi === d[3]; });
      landHead(b, d[3], d[1 + L], pvName(d[3]) + ' \u00B7 ' + nOffices(all.length));
      var tools = el('div', 'pt');
      var f = el('input', 'pf'); f.type = 'search'; f.placeholder = C.pl_find; f.setAttribute('aria-label', C.pl_find); f.autocomplete = 'off'; tools.appendChild(f);
      var shareUrl = (T.share || '') + (CL ? 'websites?d=' : 'websites.html?d=') + slug;
      var sb = btn('mini', 'link', C.sh_link); sb.addEventListener('click', function () { copyText(shareUrl, sb); }); tools.appendChild(sb);
      b.appendChild(tools);
      var chips = el('div', 'pchips'), type = '', types = [];
      loc.forEach(function (x) { if (types.indexOf(x.g) < 0) types.push(x.g); });
      b.appendChild(chips);
      /* the administration offices first, then the others in the order people need them; a long list opens with the first few,
         one button for the rest and a menu of the kinds of office */
      var gk = function (g) { return DATA.groups[g][3]; };
      fed.sort(function (x, y) { return gk(x.g) - gk(y.g); });
      var here = fed.concat(other), FEW = 6, cut = here.length > FEW + 2, moreB = null, kind = '', kSel = null;
      if (cut) {
        var kn = {}, ks = []; here.forEach(function (x) { if (!kn[x.g]) { kn[x.g] = 0; ks.push(x.g); } kn[x.g]++; });
        var kw = el('label', 'pk-s'), kh = el('span', 'sel'); kw.appendChild(el('span', '', C.pl_kind)); kSel = el('select');
        kSel.appendChild(new Option(C.pl_allk, '')); ks.forEach(function (g) { kSel.appendChild(new Option(DATA.groups[g][L] + ' (' + num(kn[g]) + ')', g)); });
        kh.appendChild(kSel); kh.appendChild(icon('chev', 'i chev')); kw.appendChild(kh); b.insertBefore(kw, chips);
        kSel.addEventListener('change', function () { kind = kSel.value; if (kind && type) { type = ''; $$('.tag', chips).forEach(function (o, j) { o.setAttribute('aria-pressed', String(!j)); }); } apply(); });
      }
      var fs = section(b, C.pl_fed, here, 'ps-fed'); section(b, C.pl_dcc, dcc, 'ps-dcc');
      if (cut) { moreB = el('button', 'btn line sm ps-more', C.pl_allof.replace('{n}', num(here.length))); moreB.type = 'button'; moreB.addEventListener('click', function () { cut = false; apply(); }); fs.appendChild(moreB); }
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
            if (kind) ok = ok && s === fs && String(here[k].g) === kind;
            r.hidden = !ok || (cut && s === fs && !toks.length && !kind && k >= FEW); if (ok) n++;
          });
          if (type && !isLoc) n = 0;
          s.hidden = n === 0; shown += n; var c = $('h3 .n', s); if (c) c.textContent = num(n);
        }); }
        if (moreB) moreB.hidden = !cut || toks.length > 0 || !!kind;
        pass(); if (toks.length && !shown) { M = hitz; pass(); }
        none.hidden = shown > 0;
      }
      if (types.length > 1) {
        var mk = function (label, val) {
          var c = el('button', 'tag', label); c.type = 'button'; c.setAttribute('aria-pressed', String(val === type));
          c.addEventListener('click', function () { type = val; if (val && kSel) kind = kSel.value = ''; $$('.tag', chips).forEach(function (o) { o.setAttribute('aria-pressed', String(o === c)); }); apply(); });
          chips.appendChild(c);
        };
        mk(C.pl_all, '');
        types.forEach(function (g) { mk(DATA.groups[g][L] + ' ' + num(loc.filter(function (x) { return x.g === g; }).length), String(g)); });
      }
      f.addEventListener('input', apply); if (cut) apply();
    } };
  }
  /* one kind of office in all the districts: a box to find a place, a menu of districts, and the offices a few at a time */
  function viewKind(slug) {
    var g = -1; DATA.groups.forEach(function (x, i) { if (x[4] === slug) g = i; });
    if (g < 0) return null;
    return { u: CL ? CL.b + 'websites?kind=' + slug : '', path: [{ t: C.pl_nepal, go: viewNepal }, { t: DATA.groups[g][L] }], render: function (b) {
      var at = {}, all; DATA.dist.forEach(function (d, i) { at[d[0]] = i; });
      all = DATA.offices.filter(function (x) { return x.g === g; }).map(function (x, i) { return [x.pi < 0 ? 99 : x.pi, x.d ? at[x.d] : -1, i, x]; }).sort(function (a, c) { return a[0] - c[0] || a[1] - c[1] || a[2] - c[2]; }).map(function (a) { return a[3]; });
      var h = el('div', 'land-b'), t = el('div', 'land-t'); t.appendChild(el('h2', 'dlg-h', DATA.groups[g][L])); t.appendChild(el('p', 'dlg-sub', nOffices(all.length))); h.appendChild(t); b.appendChild(h);
      var tools = el('div', 'pt'), f = el('input', 'pf'); f.type = 'search'; f.placeholder = C.pl_find; f.setAttribute('aria-label', C.pl_find); f.autocomplete = 'off'; tools.appendChild(f);
      var sb = btn('mini', 'link', C.sh_link), url = (T.share || '') + (CL ? 'websites?kind=' : 'websites.html?kind=') + slug; sb.addEventListener('click', function () { copyText(url, sb); }); tools.appendChild(sb); b.appendChild(tools);
      var dn = {}, sel = null, PAGE = 20, shown = PAGE; all.forEach(function (x) { if (x.d) dn[x.d] = (dn[x.d] || 0) + 1; });
      if (all.length > 8) {
        var kw = el('label', 'pk-s'), kh = el('span', 'sel'); kw.appendChild(el('span', '', C.f_dist)); sel = el('select'); sel.appendChild(new Option(C.f_alld, ''));
        DATA.pv.forEach(function (p, i) {
          var og = el('optgroup'); og.label = pvName(i);
          DATA.dist.filter(function (d) { return d[3] === i && dn[d[0]]; }).sort(function (a, c) { return a[1 + L] < c[1 + L] ? -1 : 1; }).forEach(function (d) { og.appendChild(new Option(d[1 + L] + ' (' + num(dn[d[0]]) + ')', d[0])); });
          if (og.firstChild) sel.appendChild(og);
        });
        kh.appendChild(sel); kh.appendChild(icon('chev', 'i chev')); kw.appendChild(kh); b.appendChild(kw);
        sel.addEventListener('change', function () { shown = PAGE; draw(); });
      }
      var list = el('div', 'pr-list'), none = el('p', 'ps-none', C.pl_none), more = el('button', 'btn line sm ps-more'); more.type = 'button';
      more.addEventListener('click', function () { shown += PAGE; draw(true); }); b.appendChild(list); b.appendChild(none); b.appendChild(more);
      function draw(add) {
        var toks = tokens(f.value), hits = function (M) { return all.filter(function (x) { return (!sel || !sel.value || x.d === sel.value) && (!toks.length || M(x.q, toks)); }); }, r = hits(hit);
        if (toks.length && !r.length) r = hits(hitz);
        if (!add) list.textContent = '';
        r.slice(list.children.length, shown).forEach(function (x) { list.appendChild(rowBtn(x, false, true)); });
        none.hidden = r.length > 0; more.hidden = r.length <= shown; more.textContent = C.pl_more.replace('{n}', num(r.length - shown));
      }
      f.addEventListener('input', function () { shown = PAGE; draw(); }); draw();
    } };
  }
  function openKind(slug, how) { withData(function () { var v = viewKind(slug); if (v) openDlg(v, how); }); }
  document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest ? e.target.closest('a[data-kind]') : null; if (!a) return;
    e.preventDefault(); openKind(a.getAttribute('data-kind'));
  });
  function viewCard(id) {
    var x = DATA.byId[id], path = [{ t: C.pl_nepal, go: viewNepal }];
    if (x.pi >= 0) path.push({ t: pvName(x.pi), go: function () { return viewProvince(x.pi); } });
    if (x.d) path.push({ t: dName(x.d), go: function () { return viewDistrict(x.d); } });
    path.push({ t: names(x)[0] });
    return { u: CL ? CL.b + 'o/' + x.i : '', path: path, render: function (b) { var c = el('article', 'oc'); c.appendChild(cardNode(x, ctxOf(x), false)); b.appendChild(c); } };
  }
  function openCard(id, how) { withData(function () { if (DATA.byId[id]) openDlg(viewCard(id), how); }); }
  function openDistrict(slug, how) { withData(function () { if (DATA.dBySlug[slug]) openDlg(viewDistrict(slug), how); }); }
  window.GTN_ui = { T: T, C: C, L: L, CL: CL, el: el, icon: icon, btn: btn, link: link, num: num, ascii: ascii, norm: norm, tokens: tokens, hit: hit, hitz: hitz, names: names, pvName: pvName, pvSlug: pvSlug, land: land, rowBtn: rowBtn,
    copyText: copyText, withData: withData, data: function () { return DATA; }, openCard: openCard, openDistrict: function (s) { openDistrict(s); }, openProvince: function (i) { openProvince(i); } };   /* for places.js */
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
    if (pk && root.classList.contains('q') && map.hasAttribute('data-hmap')) map.parentNode.insertBefore(pk, map.nextSibling);   /* calm.css: the provinces have a row of their own under the search and the map */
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
  /* a place on a page has an address too: websites?type=local, about/method. Going there from the page itself moves the page, nothing loads again. */
  function spotUrl(id) {
    var c = /^cat-(.+)$/.exec(id); if (c) return CL.p + '?type=' + c[1];
    return (CL.s || []).indexOf(id) >= 0 ? CL.p + '/' + id : CL.p;
  }
  function toSpot(id) {
    var t = id && document.getElementById(id); if (!t) return false;
    openCat(t); try { t.scrollIntoView(); } catch (e) {}
    if (!t.hasAttribute('tabindex')) t.tabIndex = -1; try { t.focus({ preventScroll: true }); } catch (e) {}
    return true;
  }
  if (CL) document.addEventListener('click', function (e) {
    if (e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null, h = a && a.getAttribute('href'); if (!h || !CL.p) return;
    if (h.charAt(0) === '#') { if (h.length > 1) { if (toSpot(h.slice(1))) e.preventDefault(); } return; }
    if (h.indexOf(CL.p + '?type=') === 0 && toSpot('cat-' + h.split('type=')[1])) { e.preventDefault(); setUrl(h); }
    else if (h.indexOf(CL.p + '/') === 0 && (CL.s || []).indexOf(h.slice(CL.p.length + 1)) >= 0 && toSpot(h.slice(CL.p.length + 1))) { e.preventDefault(); setUrl(h); }
  });
  function route() {
    var id = '';
    try { id = decodeURIComponent((location.hash || '').slice(1)); } catch (e) {}
    var target = id ? document.getElementById(id.split('/')[0]) : null;   /* svc-passport/renewal: a card and one of its kinds */
    if (id && window.GTN_sp && window.GTN_sp(id)) return;   /* a service's card opens in the pop-up */
    if (id && addrOf(id)) { if (!target) { if (body.getAttribute('data-page') === 'home') location.replace(addrOf(id)); else setUrl(CL.p); } return; }   /* the cards' own block, further down, opens it */
    if (MULTI) {
      if (target && target.tagName === 'DETAILS') { openCat(target); try { target.scrollIntoView(); } catch (e) {} }
      if (CL && CL.p && location.hash) { if (target && (CL.s || []).indexOf(id) >= 0) toSpot(id); setUrl(target ? spotUrl(id) : location.pathname + location.search); }   /* an old address with '#' */
      return;
    }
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
    var kd = $('[data-kinds]', v), kdC = kd && kd.closest('details.cat'), kdL = null, kdB = null, kdN = 0, kdMax = 24;   /* the offices in the districts come from the data, a few at a time */
    function kinds(toks, M) {
      if (!kd) return 0;
      kdN = 0; kd.hidden = toks.length > 0; if (kdL) { kdL.textContent = ''; kdB.hidden = true; }
      if (!toks.length) return 0;
      if (!DATA) { withData(function () { apply(); }); return 0; }
      if (!kdL) {
        kdL = el('div', 'pr-list'); kdB = el('button', 'btn line sm ps-more'); kdB.type = 'button'; kd.parentNode.appendChild(kdL); kd.parentNode.appendChild(kdB);
        kdB.addEventListener('click', function () { kdMax += 24; apply(); });
      }
      var r = DATA.offices.filter(function (x) { return x.c === 'district' && M(x.q, toks); }); kdN = r.length;
      r.slice(0, kdMax).forEach(function (x) { kdL.appendChild(rowBtn(x, true)); });
      kdB.hidden = r.length <= kdMax; kdB.textContent = C.pl_more.replace('{n}', num(r.length - kdMax)); return kdN;
    }
    var F = {};   /* per category: chosen province, district and type */
    rows.forEach(function (r) { var c = r.closest ? r.closest('details.cat') : null; r._cat = c ? c.id : ''; });

    function catsLabel() {
      if (!catsBtn) return;
      var allOpen = cats.every(function (c) { return c.open; });
      catsBtn.textContent = catsBtn.getAttribute(allOpen ? 'data-close-label' : 'data-open-label');
    }
    function filtered(c) { var f = F[c.id]; return !!(f && (f.pv || f.dist || f.g)); }
    /* a long list opens sixty at a time, so the page stays quick */
    var FEW = 60;
    function few(c) {
      var mine = rows.filter(function (r) { return r._cat === c.id; }), n = 0;
      if (mine.length <= FEW) return;
      if (!c._few) c._few = FEW;
      mine.forEach(function (r) { if (!r.hidden) n++; r.classList.toggle('xs', !r.hidden && n > c._few); });
      $$('[data-sub]', c).forEach(function (s) { s.classList.toggle('xs', !s.hidden && !$('.o-row:not([hidden]):not(.xs)', s)); });
      if (!c._more) {
        c._more = el('button', 'btn line few-more'); c._more.type = 'button';
        c._more.addEventListener('click', function () { c._few += FEW; few(c); });
        ($('.cat-body', c) || c).appendChild(c._more);
      }
      c._more.hidden = n <= c._few; c._more.textContent = C.pl_more.replace('{n}', num(n - c._few));
    }
    function syncCats(active) {
      if (active && !searching) cats.forEach(function (c) { c.setAttribute('data-was', c.open ? '1' : ''); });
      cats.forEach(function (c) {
        var left = 0, narrowed = active || filtered(c);
        $$('[data-sub]', c).forEach(function (sub) {
          var n = $$('.o-row', sub).filter(function (r) { return !r.hidden; }).length, cn = $('h3 .n', sub);
          sub.hidden = n === 0; left += n;
          if (cn) { if (!cn.hasAttribute('data-all')) cn.setAttribute('data-all', cn.textContent); cn.textContent = narrowed ? num(n) : cn.getAttribute('data-all'); }
        });
        if (c === kdC) left = kdN;
        c.hidden = active && left === 0;
        if (active) c.open = left > 0;
        else if (searching) c.open = c.getAttribute('data-was') === '1';
        var rst = $('.cf-end', c); if (rst) rst.hidden = !filtered(c);
        var cnt = $('.cf-n', c); if (cnt) cnt.textContent = filtered(c) ? fill(left === 1 ? C.pl_n1 : C.pl_nN, left) : '';
        var none = $('.cf-none', c); if (none) none.hidden = left > 0;
        few(c);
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
        n += kinds(toks, M);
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
      $$('[data-hold]', v).forEach(function (r) { r.hidden = (active || !!tag) && !$$('.card:not(.add)', r).some(function (c) { return !c.hidden; }); });   /* a part with nothing left of it goes */
      if (cats.length) syncCats(active);
      if (line) { line.hidden = !active; if (active) line.textContent = fill(n === 1 ? T.shown1 : T.shownN, n, input.value.trim()) + (M === hitz && n && C.s_fuzzy ? ' ' + C.s_fuzzy : ''); }
      if (miss) miss.hidden = !((active || tag || stage) && n === 0);
      v.setAttribute('data-found', !active ? '' : !n ? 'none' : M === hitz ? 'near' : 'yes');
    }

    /* filters inside a category: province, then district, then type */
    var box = $('.cats', v), PV = [], DN = {};
    try { DN = JSON.parse(box.getAttribute('data-dn') || '{}'); } catch (e) {}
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
        Object.keys(dists).forEach(function (d) { if (!f.pv || dists[d] === f.pv) { names.push([DN[d] || d, d]); } });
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
      var r4 = el('div', 'cf-r cf-end'); r4.hidden = true; r4.appendChild(el('span', 'cf-n'));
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

    cats.forEach(few);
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
          $$('.tag:not(.stg)', tagBox).forEach(function (x) { x.setAttribute('aria-pressed', String(!on && x === b)); });
          apply();
        });
        tagBox.appendChild(b);
      });
      if (stages.length > 1) stages.forEach(function (t) {
        var b = el('button', 'tag stg', t); b.type = 'button'; b.setAttribute('aria-pressed', 'false');
        b.addEventListener('click', function () {
          var on = stage === t; stage = on ? '' : t;
          $$('.tag.stg', tagBox).forEach(function (x) { x.setAttribute('aria-pressed', String(!on && x === b)); });
          apply();
        });
        tagBox.appendChild(b);
      });
    }
    input.addEventListener('input', function () { kdMax = 24; apply(); });
    v._input = input; v._apply = apply;
  });

  /* ------------------------------------------------------------------ search over everything, answered under the box on the home page */
  var q = $('#q'), form = $('#search-form'), pop = $('#s-pop');
  var INDEX = null, PAGES = T.pages || {};
  function loadIndex() {
    if (INDEX) return INDEX;
    if (T.ix) return window.GTN_INDEX ? (INDEX = window.GTN_INDEX) : [];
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
  function goFiltered(pid, text, ev) {   /* the words go to the next page in the browser's own memory, never in an address */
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
  var KEYW = {};
  function nStem(w) {
    if (!/[\u0900-\u097F]/.test(w) || KEYW['_' + w]) return w;   /* the last letters of a key word are not an ending: the last part of the word for insurance */
    for (var i = 0; i < N_SUF.length; i++) { var x = N_SUF[i]; if (w.length > x.length + 1 && w.slice(-x.length) === x) return w.slice(0, -x.length); }
    return w;
  }
  function nWord(w) { return word(w); }
  function nTokens(text) {
    return norm(String(text || '').replace(/\be[\s-]visa\b/gi, 'evisa').replace(/\u0908[\s-]?(?=\u092D\u093F\u0938\u093E)/g, '\u0908').replace(/[?!.,;:"'()\/\-+\u0964\u2019\u2018]/g, ' ')).split(' ')
      .map(nStem).filter(function (w) { return w.length > 1 && !N_STOP[w]; }).map(nWord);
  }
  /* 1 = the same word, 0.8 = the start of it, a plural or the same sound, 0 = no */
  var NAMEW = null;
  function nameWord(w) {
    if (!DATA) return false;
    if (!NAMEW) { NAMEW = {}; DATA.offices.forEach(function (x) { norm(x.n[0] + ' ' + x.n[1]).split(/[^a-z0-9\u0900-\u0963]+/).forEach(function (y) { NAMEW['_' + y] = 1; }); }); }
    return !!NAMEW['_' + w];
  }
  function nMatch(t, k) {
    if (t.w === k.w) return 1;
    if (t.w === k.w + 's' || t.w === k.w + 'es') return 0.8;
    if (t.w.length >= 4 && k.w.length >= 4) {
      if (k.w.indexOf(t.w) === 0 && t.w.length / k.w.length >= 0.6) return 0.8;
      if (t.w.indexOf(k.w) === 0 && t.w.length - k.w.length <= 3) return 0.8;
    }
    /* a word that is itself a key word, or part of an office's name, is not taken for another that only sounds like it: voter is not water, Butwal is not a bill */
    if (KEYW['_' + t.w] || nameWord(t.w)) return t.z === k.z && t.dv !== k.dv ? 0.9 : 0;
    return alike(t, k);
  }
  /* in a search these words never decide alone either: the subject is the farmer in "farmer id card", the teacher in "teacher licence" */
  var S_WEAK = {}, S_FILL = {};
  ('open start kholna kholnu licence license lisence laisens anumati anumatipatra permit parichaya patra parichayapatra pramanpatra pramanit identity id exam vacancy price mulya bhau daam rate board ayog bibhag vibhag karyakram program programme number list service services karyalaya karyalay station '
    + '\u0932\u093E\u0907\u0938\u0947\u0928\u094D\u0938 \u0905\u0928\u0941\u092E\u0924\u093F\u092A\u0924\u094D\u0930 \u092A\u0930\u093F\u091A\u092F\u092A\u0924\u094D\u0930 \u092A\u094D\u0930\u092E\u093E\u0923\u093F\u0924 \u0906\u092F\u094B\u0917 \u0935\u093F\u092D\u093E\u0917 \u092C\u094B\u0930\u094D\u0921 \u0915\u093E\u0930\u094D\u092F\u0915\u094D\u0930\u092E \u0938\u0947\u0935\u093E')
    .split(' ').forEach(function (w) { S_WEAK[w] = 1; });
  ('nepal nepali nepalma nepalko government sarkar sarkari jane janu garna garnu gareko garera banauna linu lina parne ani aayena aaena gayo bhayo bhaeko bhako kahile kasto naam name bhayena chaina harayo bigriyo payena payeko paina pauna print printed phone contact address thegana samparka chaiyo chahinchha milcha paincha thau sahayog help find search '
    + '\u0928\u0947\u092A\u093E\u0932 \u0928\u0947\u092A\u093E\u0932\u0940 \u0938\u0930\u0915\u093E\u0930\u0940 \u0917\u0930\u094D\u0928 \u0917\u0930\u094D\u0928\u0941 \u092C\u0928\u093E\u0909\u0928 \u0932\u093F\u0928 \u092A\u0930\u094D\u0928\u0947 \u092B\u094B\u0928 \u0920\u0947\u0917\u093E\u0928\u093E \u0938\u092E\u094D\u092A\u0930\u094D\u0915')
    .split(' ').forEach(function (w) { S_FILL[w] = 1; });
  function joined(a, b) { if (a === b) return 1; if (a.length < 7 || Math.abs(a.length - b.length) > 8) return 0; a = word(a); b = word(b); return a.z === b.z ? 0.9 : a.s.length > 3 && a.s === b.s && apart(a.z, b.z, 2) <= 2 ? 0.8 : 0; }
  function prepNeeds(list) {
    return list.map(function (n) {
      n.jo = {};
      n.ph = String(n.k || '').split(',').map(function (p) { return norm(p).split(' ').filter(Boolean).map(function (w) { KEYW['_' + w] = 1; return nWord(w); }); }).filter(function (p) { return p.length; });
      return n;
    });
  }
  /* the kinds of a service (first, renewal, lost ...): the one the typed words name, or none. Each kind is [id, title, key words, weight, ...];
     a key word also finds the words that start with it, except a short Latin one. When two kinds are named, the weightier one wins. */
  function optOf(op, text) {
    var c = ' ' + norm(String(text || '').replace(/[?!.,;:"'()\/\-+\u0964\u2019\u2018]/g, ' ')) + ' ', best = null, words = {};
    (op || []).forEach(function (o) {
      var got = false;
      o[2].split(',').forEach(function (p) {
        p = norm(p); if (!p) return;
        var i = c.indexOf(' ' + p + (p.length <= 4 && !/[\u0900-\u097F]/.test(p) ? ' ' : '')); if (i < 0) return;
        got = true; c.slice(i + 1).split(' ').slice(0, p.split(' ').length).forEach(function (w) { words['_' + w] = 1; });
      });
      if (got && (!best || o[3] > best[3])) best = o;
    });
    return best && { o: best, words: words };
  }
  function needsFor(text) {
    if (!DATA || !DATA.needs || !DATA.needs.length) return [];
    var toks = nTokens(text); if (!toks.length || toks.length > 12) return [];
    var content = []; toks.forEach(function (t, i) { if (!N_WEAK[t.w] && !S_WEAK[t.w] && !S_FILL[t.w]) content.push(i); });
    if (!content.length) toks.forEach(function (t, i) { if (!N_WEAK[t.w] && !S_FILL[t.w]) content.push(i); });
    var onlyWeak = !content.length;
    if (onlyWeak) content = toks.map(function (t, i) { return i; });
    if (onlyWeak && toks.some(function (t) { return !S_FILL[t.w]; })) content = content.filter(function (i) { return !S_FILL[toks[i].w]; });
    var place = null, pi = -1;
    toks.forEach(function (t, i) { if (place) return; DATA.dist.forEach(function (d) { if (!place && (t.w === norm(d[1]) || t.w === d[0] || t.w === norm(d[2]))) { place = d; pi = i; } }); });
    var out = [];
    DATA.needs.forEach(function (n) {
      var cov = {}, bonus = 0;
      n.ph.forEach(function (ph, pn) {
        var used = [], qual = [];
        /* one word typed as two (khane pani, lok sewa) or two as one (kisansuchikaran, basaisarai) */
        if (toks.length > 1 && ph.length === 1 && ph[0].w.length > 5) {
          for (var a = 0; a + 1 < toks.length; a++) { var jq = joined(toks[a].w + toks[a + 1].w, ph[0].w); if (jq) { cov[a] = Math.max(cov[a] || 0, jq); cov[a + 1] = Math.max(cov[a + 1] || 0, jq); bonus = Math.max(bonus, 0.5); } }
        }
        if (ph.length > 1 && ph.length < 4) {
          var one = n.jo[pn] || (n.jo[pn] = ph.map(function (x) { return x.w; }).join(''));
          for (var c1 = 0; c1 < toks.length; c1++) { var oq = toks[c1].w.length > 5 ? joined(toks[c1].w, one) : 0; if (oq) { cov[c1] = Math.max(cov[c1] || 0, oq); bonus = Math.max(bonus, 0.5); } }
        }
        for (var i = 0; i < ph.length; i++) {
          var f = -1, fq = 0;
          for (var j = 0; j < toks.length; j++) { if (used.indexOf(j) >= 0) continue; var m = nMatch(toks[j], ph[i]); if (onlyWeak && m < 1) m = 0; if (m > fq) { fq = m; f = j; if (m === 1) break; } }
          if (f < 0) return;
          used.push(f); qual.push(fq);
        }
        used.forEach(function (j, x) { cov[j] = Math.max(cov[j] || 0, qual[x]); });
        bonus = Math.max(bonus, (ph.length - 1) * 0.5);
      });
      var o = n.to.o ? DATA.byId[n.to.o] : null, kind = null;
      if (n.op && Object.keys(cov).length) { kind = optOf(n.op, text); if (kind) toks.forEach(function (t, j) { if (!cov[j] && (kind.words['_' + t.w] || Object.keys(kind.words).some(function (w) { return nStem(w.slice(1)) === t.w; }))) cov[j] = 0.9; }); }
      if (n.to.dao && place && Object.keys(cov).length) { o = DATA.byId['dao' + place[0]] || null; if (o) cov[pi] = 1; }
      var got = 0, score = bonus, q = 0;
      content.forEach(function (j) { if (cov[j]) { got++; score += cov[j]; if (cov[j] > q) q = cov[j]; } });
      if (!got) return;
      toks.forEach(function (t, j) { if (cov[j] && content.indexOf(j) < 0) score += 0.25; });
      var c = got / content.length;
      if (c < 0.5) return;
      if (n.to.o && !o) return;
      out.push({ n: n, o: o, op: kind && kind.o, cov: c, score: score, q: q, left: content.filter(function (j) { return !cov[j]; }).map(function (j) { return toks[j].w; }) });
    });
    out.sort(function (a, b) { return b.cov - a.cov || b.score - a.score; });
    if (out.length && out[0].cov >= 1) out = out.filter(function (r) { return r.cov >= 1 || r.score >= out[0].score * 0.5; });
    /* a need that fits the typed words exactly wins over needs that only sound alike */
    if (out.some(function (r) { return r.q >= 1; })) out = out.filter(function (r) { return r.q >= 1; });
    return out.slice(0, 3);
  }
  function needGo(r) {
    var to = r.n.to;
    if (r.o) return { sub: names(r.o)[0] + (r.o.w ? ' \u00B7 ' + host(r.o.w) + star(r.o) : ''), href: (T.o || '') + r.o.i + EXT, ic: r.o.c, card: r.o.i };
    if (to.direct) { var dp = PAGES.services; return { sub: r.n.sub ? r.n.sub[T.ne ? 1 : 0] : C.s_need_svc, href: dp ? (MULTI ? cardUrl(dp.u, 'dx-' + to.direct) : dp.u) : '#', ic: 'globe' }; }
    if (to.data !== undefined) { var xp = PAGES.data; return { sub: r.n.sub ? r.n.sub[T.ne ? 1 : 0] : C.s_need_data, href: xp ? (MULTI && to.data ? cardUrl(xp.u, 'pd-' + to.data) : xp.u) : '#', ic: 'chart' }; }
    if (to.postal) { var zp = PAGES.postal; return { sub: C.s_need_postal, href: zp ? zp.u : '#', ic: 'mail', pc: 1 }; }
    if (to.form) { var fp = PAGES.forms; return { sub: C.s_need_form, href: fp ? formUrl(fp, to.form) : '#', ic: 'doc' }; }
    if (to.page) { var gp = PAGES[to.page]; return { sub: C.s_need_page, href: gp ? gp.u : '#', ic: gp ? gp.i : 'info' }; }
    if (to.u) return { sub: to.site[T.ne ? 1 : 0] + ' \u00B7 ' + host(to.u), href: to.u, ic: 'globe', ext: 1 };
    if (to.ask) return { sub: C.s_need_ask, href: '#', ic: 'chat', ask: to.ask };
    if (to.svc) {
      var sp = PAGES.services, W = T.ne ? 1 : 0, op = r.op, ln = op ? op[4][W] : r.n.ln ? r.n.ln[W] : '';
      return { t: op ? r.n.n[W] + ': ' + op[1][W] : '', sub: ln || C.s_need_svc, href: sp ? (MULTI ? cardUrl(sp.u, 'svc-' + to.svc + (op ? '/' + op[0] : '')) : sp.u) : '#', ic: 'card' };
    }
    if (to.dao || to.find) { var wp = PAGES.websites || { u: '#' }; return { sub: to.dao ? C.s_need_dao : C.s_need_find, href: wp.u, ic: 'district', find: to.find || 'District Administration Office' }; }
    var mp = PAGES.map || PAGES.websites || { u: '#' }; return { sub: C.s_need_local, href: mp.u, ic: 'district' };
  }
  /* the address of one form, in this one place */
  function formUrl(p, id) { return p.u + (id ? (CL ? '/' : '#f=') + id : ''); }
  function needClick(a, g, text) {
    a.addEventListener('click', function (e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      if (g.card) { e.preventDefault(); remember(text); openDlg(viewCard(g.card)); }
      else if (g.ask) { e.preventDefault(); if (window.GTN_ask) { remember(text); closePop(); window.GTN_ask(g.ask); } }
      else if (g.find) goFiltered('websites', g.find, e);
      else if (g.pc) goFiltered('postal', text, e);
      else remember(text);
    });
  }
  function needItem(r, text) {
    var g = needGo(r), a = item(g.ic, g.t || r.n.t[T.ne ? 1 : 0], g.sub, '', g.href);
    a.className += ' s-need'; if (g.ext) { a.target = '_blank'; a.rel = 'noopener'; }
    needClick(a, g, text); return a;
  }
  window.GTN_find = { tokens: tokens, hit: hit, hitz: hitz };        /* policies.js searches with the same ear */
  window.GTN_needs = function (text) { return needsFor(text).map(function (r) { return [r.n.id, r.o ? r.o.i : '', r.cov, r.score, r.op ? r.op[0] : '']; }); };
  /* the nearest results: when nothing holds every word typed, what holds the words that tell most. A word found in many entries counts
     little, one found in few counts much; a word in a name counts more than one in a description. */
  var NEAR = null;
  function nearIndex() {
    if (NEAR) return NEAR;
    var rows = [], post = {}, list = [];
    function add(row, name, more) {
      var n = rows.push(row) - 1, seen = {};
      [[name, 1], [more, 0.45]].forEach(function (p) {
        wordsOf(p[0] || '').forEach(function (k) {
          if (seen['_' + k.w] || k.w.length < 2 || N_STOP[k.w]) return; seen['_' + k.w] = 1;
          var x = post['_' + k.w]; if (!x) { x = post['_' + k.w] = { k: k, at: [] }; list.push(x); }
          x.at.push([n, p[1]]);
        });
      });
    }
    DATA.offices.forEach(function (x) { add({ o: x }, x.n[0] + ' ' + x.n[1], gLabel(x) + ' ' + placeOf(x)); });
    loadIndex().forEach(function (r) { add({ r: r }, r[1], r[4]); });
    NEAR = { rows: rows, list: list }; return NEAR;
  }
  function nearest(list, max, text) {
    var toks = list.map(word).filter(function (t) { return t.w.length > 1 && !N_STOP[t.w] && !S_FILL[t.w]; });
    var strong = toks.filter(function (t) { return !N_WEAK[t.w] && !S_WEAK[t.w]; }); if (strong.length) toks = strong;
    if (!toks.length) return [];
    var ix = nearIndex(), got = {}, total = ix.rows.length, palika = /palika|municipality|\u092A\u093E\u0932\u093F\u0915\u093E/.test(norm(text));
    toks.forEach(function (t) {
      var best = {}, n = 0;
      ix.list.forEach(function (x) {
        var m = nMatch(t, x.k); if (!m) return;
        x.at.forEach(function (p) { var v = m * p[1]; if (v < 0.4) return; if (!best[p[0]]) n++; if (!(best[p[0]] >= v)) best[p[0]] = v; });
      });
      if (!n || n > total * 0.25) return;
      var w = Math.log(1 + total / n);
      Object.keys(best).forEach(function (i) { got[i] = (got[i] || 0) + best[i] * w; });
    });
    var out = Object.keys(got).map(function (i) { var o = ix.rows[i].o; return { row: ix.rows[i], v: got[i] * (palika && o && o.c === 'local' ? 2 : 1) }; }).sort(function (a, b) { return b.v - a.v; });
    return out.filter(function (x) { return x.v >= out[0].v * 0.6; }).slice(0, max);
  }
  function resultHref(pid, p, r) {
    if (r[5] && MULTI) return cardUrl(p.u, r[5]);   /* a service or a set of figures: its own card */
    return pid === 'systems' || pid === 'policies' ? p.u.replace(/(systems|policies)(\.html)?$/, '$1/') + r[3] + EXT : pid === 'forms' ? formUrl(p, r[3]) : p.u;
  }
  function nearRows(list, text, max) {
    var rows = nearest(list, max, text); if (!rows.length) return 0;
    pop.appendChild(group(C.s_near));
    rows.forEach(function (x) {
      var b, o = x.row.o, r = x.row.r;
      if (o) {
        b = item(o.c, names(o)[0], [kindOf(o, gLabel(o)), placeOf(o)].filter(Boolean).join(' \u00B7 '), '', (T.o || '') + o.i + EXT);
        addTick($('b', b), o, true); if (o.lg) b.replaceChild(offIco(o, 'ico sm'), b.firstChild);
        b.addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); remember(text); openDlg(viewCard(o.i)); });
      } else {
        var p = PAGES[r[0]]; if (!p) return;
        b = item(p.i, r[1], r[2], p.tone, resultHref(r[0], p, r));
        if (r[0] !== 'systems' && r[0] !== 'policies' && r[0] !== 'forms' && !(r[5] && MULTI)) b.addEventListener('click', function (ev) { goFiltered(r[0], r[1], ev); });
      }
      pop.appendChild(b);
    });
    return rows.length;
  }
  function howLink() { var hp = PAGES['how-search-works']; if (!hp) return null; var a = link('s-more', null, hp.t, hp.u); a.appendChild(icon('arrow')); return a; }
  /* a word at the start of a word comes before the same letters inside one: "mal" is not looked for in "normal" first */
  function starts(text, toks) { for (var i = 0; i < toks.length; i++) { if ((' ' + text).search(new RegExp('[^a-z0-9\\u0900-\\u097F]' + toks[i].replace(/[^a-z0-9\u0900-\u097F]/g, '\\$&'))) < 0) return false; } return true; }
  /* "krishnapur nagarpalika": the name without the kind of local level, so that the municipality itself leads and not an office with that address */
  var LG_KIND = /^(rural|municipality|mun|sub-?metropolitan|metropolitan|city|palika|gaupalika|gaunpalika|gaupaalika|nagar|nagarpalika|mahanagarpalika|upamahanagarpalika|\u0917\u093E\u0909\u0901\u092A\u093E\u0932\u093F\u0915\u093E|\u0928\u0917\u0930\u092A\u093E\u0932\u093F\u0915\u093E)$/;
  function lgCore(text) { var t = tokens(text), c = t.filter(function (w) { return !LG_KIND.test(w); }); return c.length && c.length < t.length ? c : null; }
  function lgNamed(x, core) { if (x.c !== 'local') return false; for (var k = 0; k < 2; k++) { var w = norm(x.n[k]).replace(/[,()]/g, ' ').split(/\s+/); if (w[0] === core[0] && core.every(function (c) { return w.indexOf(c) >= 0 || norm(x.q).indexOf(c) >= 0; })) return true; } return false; }
  /* a system typed by its own name, or by the word people use for it: "namaste pay", "mero sadak", "toll" */
  function sysKey(s) { return norm(String(s || '').replace(/\([^)]*\)/g, ' ')).replace(/[^a-z0-9\u0900-\u097F]+/g, ' ').trim().replace(/ (mobile )?(app|\u090F\u092A)$/, ''); }
  function sysNamed(names, key) { return !!names && names.split('|').some(function (n) { return sysKey(n) === key; }); }
  function search(keep) { return searchRun(keep, hit); }
  function plainer(toks) { var out = toks.filter(function (w) { return !N_STOP[w] && !S_FILL[w]; }); return out.length && out.length < toks.length ? out : null; }
  function searchRun(keep, M, less) {
    if (!q || !pop) return 0;
    var text = q.value.trim(), toks = less || tokens(text);
    if (!toks.length) { if (keep || document.activeElement === q) idle(); else closePop(); return 0; }
    pop.textContent = '';
    var total = 0, low = norm(text);
    var nd = DATA ? needsFor(text) : [], ndTop = nd.length && (nd[0].cov >= 1 || (nd[0].cov >= 0.5 && toks.length > 2 && !DATA.offices.some(function (x) { return M(x.q, toks); })));  /* a need that fits most of a longer sentence leads too */
    if (ndTop && DATA.offices.some(function (x) { return norm(x.n[0]) === low || norm(x.n[1]) === low; })) ndTop = false;   /* the full name of an office leads to the office */
    var idx = loadIndex(), sk = sysKey(text), lead = sk.length > 2 && M === hit ? idx.filter(function (r) { return r[0] === 'systems' && sysNamed(r[6], sk); })[0] : null;
    if (lead && (!PAGES.systems || (DATA && DATA.offices.some(function (x) { return sysKey(x.n[0]) === sk || sysKey(x.n[1]) === sk; })) || nd.some(function (r) { return r.n.to.svc && r.n.t.some(function (z) { return sysKey(z).indexOf(sk) >= 0; }); }))) lead = null;
    if (lead) { var lp = PAGES.systems, la = item(lp.i, lead[1], lead[2], lp.tone, resultHref('systems', lp, lead)); pop.appendChild(group(lp.t, 1)); pop.appendChild(la); total++; }
    function showNeeds() { pop.appendChild(group(C.s_need, nd.length)); total += nd.length; nd.forEach(function (r) { pop.appendChild(needItem(r, text)); }); }
    if (ndTop) showNeeds();
    /* places */
    if (DATA) {
      var places = [];
      DATA.pv.forEach(function (p, i) { if (M(norm(p[1] + ' ' + p[2]), toks)) places.push({ t: p[1 + L], s: C.s_prov, h: '#', go: function () { openProvince(i); } }); });
      DATA.dist.forEach(function (d) {
        if (M(norm(d[1] + ' ' + d[2] + ' ' + d[0]), toks)) {
          var n = DATA.offices.filter(function (x) { return x.d === d[0]; }).length;
          places.push({ t: d[1 + L], s: C.s_dist + ', ' + DATA.pv[d[3]][1 + L] + ' \u00B7 ' + nOffices(n), h: CL ? CL.b + 'websites?d=' + d[0] : MULTI && PAGES.websites ? PAGES.websites.u + '?d=' + d[0] : '#', go: function () { openDistrict(d[0]); } });
        }
      });
      if (places.length) {
        pop.appendChild(group(C.s_places, places.length)); total += places.length;
        places.slice(0, 4).forEach(function (p) { var b = item('district', p.t, p.s, '', p.h); b.addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); remember(text); p.go(); }); pop.appendChild(b); });
      }
      /* offices */
      var offs = DATA.offices.filter(function (x) { return M(x.q, toks); });
      if (offs.length) {
        offs.forEach(function (x) { var a = norm(x.n[0]), b = norm(x.n[1]); x._r = (a.indexOf(low) === 0 || b.indexOf(low) === 0) ? 0 : (a.indexOf(low) >= 0 || b.indexOf(low) >= 0) ? (M === hit && !starts(a + ' ' + b, toks) ? 1.5 : 1) : M === hit && !starts(x.q, toks) ? 3 : 2; });
        var core = lgCore(text); if (core) offs.forEach(function (x) { if (lgNamed(x, core)) x._r = -1; });
        offs.sort(function (a, b) { return a._r - b._r || CAT_ORDER[a.c] - CAT_ORDER[b.c]; });
        total += offs.length;
        var p = PAGES.websites || { t: '', u: '#' };
        pop.appendChild(group(p.t, offs.length));
        offs.slice(0, 6).forEach(function (x) {
          var sub = [underText(x) || kindOf(x, gLabel(x)), placeOf(x)].filter(Boolean).join(' \u00B7 ');
          var b = item(x.c, names(x)[0], sub, '', (T.o || '') + x.i + EXT); addTick($('b', b), x, true); if (x.lg) b.replaceChild(offIco(x, 'ico sm'), b.firstChild); b.addEventListener('click', function (e) { if (e.ctrlKey || e.metaKey || e.shiftKey) return; e.preventDefault(); remember(text); openDlg(viewCard(x.i)); }); pop.appendChild(b);
        });
        if (offs.length > 6) { var more = link('s-more', null, fill(T.seeAll || 'See all {n}', offs.length), p.u); more.appendChild(icon('arrow')); more.addEventListener('click', function (ev) { goFiltered('websites', text, ev); }); pop.appendChild(more); }
      }
    } else {
      var ld = el('p', 's-load', C.s_loading); pop.appendChild(ld);
      withData(function () { if (q.value.trim() === text) search(true); });
    }
    /* everything else: initiatives, policies, budget, open source */
    var groups = {};
    var shown = {}; nd.forEach(function (r) { shown[needGo(r).href] = 1; });   /* what stands under the need is not listed a second time */
    idx.forEach(function (r) { if (r !== lead && M(r[4], toks) && !((r[5] || r[0] === 'forms' || r[0] === 'postal') && PAGES[r[0]] && shown[resultHref(r[0], PAGES[r[0]], r)])) { (groups[r[0]] = groups[r[0]] || []).push(r); total++; } });
    Object.keys(PAGES).forEach(function (pid) {
      var rws = groups[pid]; if (!rws) return;
      var p = PAGES[pid];
      pop.appendChild(group(p.t, rws.length));
      rws.slice(0, 3).forEach(function (r) {
        var a = item(p.i, r[1], r[2], p.tone, p.u);
        if (pid === 'systems' || pid === 'policies' || pid === 'forms' || (r[5] && MULTI)) a.href = resultHref(pid, p, r);  /* every system, form, service and set of figures has an address of its own */
        else a.addEventListener('click', function (ev) { goFiltered(pid, r[1], ev); });
        pop.appendChild(a);
      });
      if (rws.length > 3) { var more = link('s-more', null, fill(T.seeAll || 'See all {n}', rws.length), p.u); more.appendChild(icon('arrow')); if (pid !== 'forms') more.addEventListener('click', function (ev) { goFiltered(pid, text, ev); }); pop.appendChild(more); }
    });
    if (!total && DATA && M === hit) { var pl = less ? null : plainer(toks); return pl ? searchRun(keep, hit, pl) : searchRun(keep, hitz, less); }
    var plainN = total - (ndTop ? nd.length : 0);
    if (nd.length && !ndTop) showNeeds();
    /* part of the words matched a need: the nearest entries for the rest of them (a place, say). Nothing matched: the nearest for all */
    var near = 0;
    if (DATA && nd.length && nd[0].cov < 1 && total === nd.length && nd[0].left.length) near = nearRows(nd[0].left, text, 3);
    else if (DATA && !total) near = nearRows(nTokens(text).map(function (t) { return t.w; }), text, 6);
    if (near) {
      if (!total) { pop.insertBefore(el('p', 's-tip s-fz', C.s_near_tip), pop.firstChild); var hw = howLink(); if (hw) pop.appendChild(hw); }
    } else if (!total && DATA) {
      var none = el('div', 's-none'); none.appendChild(el('b', '', T.noneH)); none.appendChild(el('p', '', T.noneP));
      if (T.ask && C.s_ask_btn) { var ak = btn('btn primary', 'chat', C.s_ask_btn); ak.addEventListener('click', function () { closePop(); window.GTN_ask(text); }); none.appendChild(ak); none.appendChild(document.createTextNode(' ')); }
      none.appendChild(link('btn line', 'plus', T.suggest, (T.issues || '#') + '?title=' + encodeURIComponent('Suggest an entry') + '&body=' + encodeURIComponent('Searched for: ' + text + '\nOfficial page:'), true));
      pop.appendChild(none); var how = howLink(); if (how) pop.appendChild(how);
    }
    if (total) { var head = el('p', 's-line', fill(total === 1 ? T.result1 : T.resultN, total, text)); pop.insertBefore(head, pop.firstChild);
      if (M === hitz && C.s_fuzzy && plainN) pop.insertBefore(el('p', 's-tip s-fz', C.s_fuzzy), head.nextSibling); }
    openPop();
    return total + near;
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
      if (!saved || (saved.p !== 'systems' && saved.p !== 'policies' && saved.p !== 'holidays' && saved.p !== 'notices')) sessionStorage.removeItem('gtn-q');   /* those two pages have a script of their own that takes it */
      handed = saved;
      var cur = byId[body.getAttribute('data-page')], pq = param('q');
      if (saved && cur && saved.p === body.getAttribute('data-page') && cur._input) { cur._input.value = saved.q; cur._apply(); }
      else if (pq && cur && cur._input) { cur._input.value = pq; cur._apply(); }
      else if (pq && q) { q.value = pq; withData(function () { search(true); }); }
    } catch (e) {}
    var MAP = $('[data-pl]');   /* on the offices page the map takes ?d= and ?p= (places.js) */
    if (param('d') && !MAP) openDistrict(param('d'), CL && CL.p);
    if (param('kind')) openKind(param('kind'), CL && CL.p);
    if (param('o')) openCard(param('o'), CL && CL.p);
    if (CL && param('p') && !MAP) withData(function () { DATA.pv.forEach(function (x, i) { if (pvSlug(i) === param('p')) openDlg(viewProvince(i), CL.p); }); });
    if (CL && CL.p && param('type')) toSpot('cat-' + param('type'));
    if (CL && CL.p && location.pathname.indexOf(CL.p + '/') === 0 && (CL.s || []).indexOf(location.pathname.slice(CL.p.length + 1)) >= 0) toSpot(location.pathname.slice(CL.p.length + 1));
  }
  route();
  /* the office list is fetched once the page is idle, so the first card opens at once */
  if ($('.o-row,[data-hmap],[data-map]')) {
    var warm = function () { withData(function () {}); };
    var WAKE = ['pointerdown', 'touchstart', 'wheel', 'scroll', 'keydown', 'pointermove', 'focusin'], woke = function (e) {
      if (e.type === 'scroll' && e.target !== document) return; /* a row of tiles that places itself */
      WAKE.forEach(function (n) { window.removeEventListener(n, woke, true); });
      if (window.requestIdleCallback) window.requestIdleCallback(warm, { timeout: 1500 }); else window.setTimeout(warm, 60);
    };
    WAKE.forEach(function (n) { window.addEventListener(n, woke, { capture: true, passive: true }); });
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
    if (!h || still() || root.hasAttribute('data-calm') || !window.setTimeout) return;   /* in the app: once each time it is opened */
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
    function tick() {
      if (k >= parts.length) { h.classList.remove('typing'); window.setTimeout(function () { if (caret.parentNode) caret.parentNode.removeChild(caret); }, 1800); return; }
      var p = parts[k++]; nodes[p[0]].nodeValue += p[1];
      window.setTimeout(tick, p[1] === ' ' ? 60 : 95);
    }
    /* behind the opening logo (app.css) the greeting waits until the page is open */
    if (!root.hasAttribute('data-intro') || !window.MutationObserver) { tick(); return; }
    var mo = new MutationObserver(function () { if (!root.hasAttribute('data-intro')) { mo.disconnect(); tick(); } });
    mo.observe(root, { attributes: true, attributeFilter: ['data-intro'] });
  })();

  /* home numbers: the tiles rise in one after another and each number slides up into place when it comes into view. The number itself is
     always the true one, never counted up to. Off when the reader asked for less motion. */
  (function () {
    if (still() || root.hasAttribute('data-calm') || !('IntersectionObserver' in window)) return;
    $$('.h-stats:not(.flat),[data-rise]').forEach(function (list) {
      list.classList.add('pre');
      var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { list.classList.add('in'); io.disconnect(); } }); }, { threshold: 0.12 });
      io.observe(list);
    });
  })();

  var loadRates = null;   /* today's rates from Nepal Rastra Bank, shared by the Services page and the helper */
  /* ------------------------------------------------------------------ the helper: answers only from what this site holds.
     Not an AI model: the words typed are matched, on the reader's own device, with topics written into ask.js by scripts/ask_kb.py,
     with the offices of the directory and with the list of policies and projects. Nothing typed is sent or kept anywhere.
     A question is read as a subject (passport), what is asked about it (the fee) and sometimes a place (Palpa); the subject is
     remembered inside the open panel, so "and how long does it take?" is still about the passport. */
  (function () {
    if (!T.ask || !document.body || !C.s_ask_btn) return;
    var A = null, U = null, TOP = {}, askWait = [], askLoading = false;
    function words(s) { return nTokens(s); }
    function phrases(k) { return String(k || '').split(',').map(function (p) { return words(p); }).filter(function (p) { return p.length; }); }
    function withAsk(cb) {
      if (A) { cb(false); return; }
      askWait.push(cb); if (askLoading) return; askLoading = true;
      function done(fail) { askLoading = false; var w = askWait; askWait = []; w.forEach(function (c) { try { c(fail); } catch (e) {} }); }
      function take() {
        A = window.GTN_ASK; U = A.ui;
        A.top.forEach(function (t) { TOP[t.id] = t; t.ph = phrases(t.k); t.A = t.A || {}; (t.sp || []).forEach(function (s) { s.ph = phrases(s.k); }); });
        done(false);
      }
      if (window.GTN_ASK) { take(); return; }
      var sc = document.createElement('script'); sc.src = T.ask; sc.async = true;
      sc.onload = function () { if (window.GTN_ASK) take(); else done(true); };
      sc.onerror = function () { done(true); };
      document.head.appendChild(sc);
    }

    /* ---- words */
    function set(s) { var o = {}; s.split(' ').forEach(function (w) { o[w] = 1; }); return o; }
    /* said often, never the subject */
    var FILL = set('ani pani tara le dincha dinchha dinxa offices karyalaya karyalayaharu \u0915\u093E\u0930\u094D\u092F\u093E\u0932\u092F\u0939\u0930\u0942 want go going get give tell show please also both know about need new old near nearest my me can online nepal nepali latest current today now here there much k gare garera garna garnu parne parcha milcha paincha pauna bhayo thiyo yo tyo ek euta malai tapai bhanne janna manchu hola sir dai didi hajur and or then any some one use using make made made do done find search see look has have had been will would should first just so if im id2 '
      + 'lagcha lagchha lagne lagla nepalma nepalko sakincha sakinchha chha banaunu banauna banaune linu lina line dinu dine bharne bhar jane janu aaucha aauchha payo paye payeko payeka gate hernu herne kina kaam kam sewa service services info information details list '
      + '\u0928\u0947\u092A\u093E\u0932 \u0928\u0947\u092A\u093E\u0932\u0940 \u0905\u0928\u093F \u092A\u0928\u093F \u092F\u094B \u0924\u094D\u092F\u094B \u092E\u0932\u093E\u0908 \u092D\u092F\u094B \u0917\u0930\u094D\u0928 \u092C\u0928\u093E\u0909\u0928 \u0932\u093F\u0928 \u092A\u093E\u0907\u0928\u094D\u091B \u092E\u093F\u0932\u094D\u091B \u0938\u0947\u0935\u093E \u091C\u093E\u0928\u0947 \u0906\u0909\u0901\u091B \u0935\u093F\u0935\u0930\u0923 \u0932\u093E\u0917\u094D\u091B \u0939\u094B\u0932\u093E \u0917\u0930\u0947\u0915\u094B \u092A\u093E\u090F\u0915\u094B \u092A\u093E\u0909\u0928 \u092E\u093E\u0917\u0947 \u0939\u0941\u0928\u0947 \u092D\u0928\u0947\u0915\u094B');
    /* what is asked about the subject; the first that fits decides */
    var ASP = [
      ['time', 'how long|how many days|kati din|kati samaya|processing time|\u0915\u0924\u093F \u0926\u093F\u0928|\u0915\u0924\u093F \u0938\u092E\u092F|last date|closing date|deadline|antim miti|\u0905\u0928\u094D\u0924\u093F\u092E \u092E\u093F\u0924\u093F'],
      ['lost', 'lost|haray|harau|harae|stolen|chori|damaged|bigri|\u0939\u0930\u093E|\u091A\u094B\u0930\u0940|\u092C\u093F\u0917\u094D\u0930'],
      ['password', 'password|\u092A\u093E\u0938\u0935\u0930\u094D\u0921'],
      ['banks', 'which bank|kun bank|kun kun bank|\u0915\u0941\u0928 \u092C\u0948\u0902\u0915|\u0915\u0941\u0928 \u0915\u0941\u0928 \u092C\u0948\u0902\u0915'],
      ['offline', 'offline|at a bank|bank ma tir|\u092C\u0948\u0902\u0915\u092E\u093E \u0924\u093F\u0930'],
      ['who', 'spokesperson|pravakta|prabakta|\u092A\u094D\u0930\u0935\u0915\u094D\u0924\u093E|information officer|suchana adhikari|\u0938\u0942\u091A\u0928\u093E \u0905\u0927\u093F\u0915\u093E\u0930\u0940|grievance officer|gunaso adhikari|who is|\u0915\u094B \u0939\u094B|\u0915\u094B \u0939\u0941\u0928|mayor|\u092E\u0947\u092F\u0930'],
      ['hours', 'opening hour|office hour|working hour|office time|open time|opening time|what time|kati baje|\u0915\u0924\u093F \u092C\u091C\u0947|khulcha|khulchha|\u0916\u0941\u0932\u094D\u091B|\u0915\u093E\u0930\u094D\u092F\u093E\u0932\u092F \u0938\u092E\u092F|hours'],
      ['limit', 'limit|maximum|how much can|kati samma|\u0915\u0924\u093F\u0938\u092E\u094D\u092E|\u0938\u0940\u092E\u093E'],
      ['status', 'status|track|ready|sthiti|\u0938\u094D\u0925\u093F\u0924\u093F|tayar|\u0924\u092F\u093E\u0930'],
      ['count', 'how many|kati jana|kati ota|kati wata|kati bhayo|kati chan|kati chhan|number of|total|sankhya|\u0915\u0924\u093F \u091C\u0928\u093E|\u0915\u0924\u093F \u0935\u091F\u093E|\u0915\u0924\u093F \u091B\u0928\u094D|\u0915\u0924\u093F\u0932\u0947|\u0938\u0902\u0916\u094D\u092F\u093E|\u0938\u0919\u094D\u0916\u094D\u092F\u093E|statistics|\u0915\u0924\u093F \u092D\u092F\u094B|distributed'],
      ['child', 'child|kid|kids|baby|minor|bachha|baccha|bachcha|chhora|chhori|\u092C\u091A\u094D\u091A\u093E|\u092C\u093E\u0932|\u0928\u093E\u092C\u093E\u0932|\u091B\u094B\u0930\u093E|\u091B\u094B\u0930\u0940'],
      ['fee', 'fee|fees|cost|price|charge|paisa|paise|shulka|sulka|\u0936\u0941\u0932\u094D\u0915|\u092A\u0948\u0938\u093E|\u0926\u0938\u094D\u0924\u0941\u0930|dastur|how much|kati parcha|kati lagcha|kati lagchha|kati ho|\u0915\u0924\u093F \u0932\u093E\u0917\u094D\u091B|\u0915\u0924\u093F \u092A\u0930\u094D\u091B|\u0915\u0924\u093F \u0939\u094B|amount|rakam|\u0930\u0915\u092E|kharcha|\u0916\u0930\u094D\u091A'],
      ['renew', 'renew|renwal|nabikaran|nawikaran|\u0928\u0935\u0940\u0915\u0930\u0923|expire|\u092E\u094D\u092F\u093E\u0926'],
      ['docs', 'document|docs|kagaj|\u0915\u093E\u0917\u091C|papers|chahinch|chahinx|\u091A\u093E\u0939\u093F\u0928\u094D\u091B|\u091A\u093E\u0939\u093F\u0928\u0947|requirement|required|do i need|to bring'],
      ['time', 'kahile|\u0915\u0939\u093F\u0932\u0947|when'],
      ['download', 'download|\u0921\u093E\u0909\u0928\u0932\u094B\u0921'],
      ['check', 'my name|mero naam|mero nam|\u092E\u0947\u0930\u094B \u0928\u093E\u092E'],
      ['source', 'source|srot|\u0938\u094D\u0930\u094B\u0924|come from'],
      ['contact', 'phone|telephone|contact|number|helpline|hotline|call|email|sampark|\u092B\u094B\u0928|\u0938\u092E\u094D\u092A\u0930\u094D\u0915|\u0928\u092E\u094D\u092C\u0930|\u0907\u092E\u0947\u0932'],
      ['website', 'website|web site|link|\u0935\u0947\u092C\u0938\u093E\u0907\u091F|\u0932\u093F\u0919\u094D\u0915'],
      ['where', 'where|kaha|address|thegana|location|\u0915\u0939\u093E\u0901|\u0915\u0939\u093E\u0902|\u0920\u0947\u0917\u093E\u0928\u093E'],
      ['how', 'how to|how do|how can|how|kasari|\u0915\u0938\u0930\u0940|apply|process|prakriya|\u092A\u094D\u0930\u0915\u094D\u0930\u093F\u092F\u093E|steps|register|registration|form|forms|pharam|faram|fharam|nibedan|nivedan|niwedan|anusuchi|\u092B\u093E\u0930\u093E\u092E|\u092B\u093E\u0930\u092E|\u0928\u093F\u0935\u0947\u0926\u0928|\u0922\u093E\u0901\u091A\u093E|\u0905\u0928\u0941\u0938\u0942\u091A\u0940|\u0926\u0930\u094D\u0924\u093E|darta']
    ].map(function (a) { return [a[0], a[1].split('|')]; });
    var FM = /(^| )(form|forms|pharam|faram|fharam|nibedan|nivedan|niwedan|anusuchi|dhacha|dhancha|\u092B\u093E\u0930\u093E\u092E|\u092B\u093E\u0930\u092E|\u0928\u093F\u0935\u0947\u0926\u0928|\u0922\u093E\u0901\u091A\u093E|\u0905\u0928\u0941\u0938\u0942\u091A\u0940)/;   /* the paper form itself is asked for */
    var LIKE_OFFICE = { contact: 1, website: 1, where: 1, who: 1, hours: 1 };
    var RO = set('kasari kati kaha kahile kun ko ke lai garne garna banaune banauna banaunu tirne tirna lagcha lagchha cha chha chaina ho hoina haru mero hamro harayo chahincha chahinchha paincha parcha huncha bhayo aaja aaucha herne kina ani pani gareko malai jane nagarikta rahadani bhau payo payeko line lina ma bharne darta gunaso ujuri jana ghus nabikaran samma');
    var EN = set('how what where when which who why is are do does can the an i my of for to in and need much many did get tell with on from cost renew tomorrow today want');
    var INST = /(ministry|mantralaya|department|vibhag|bibhag|commission|ayog|aayog|authority|pradhikaran|board|council|embassy|metropolitan|academy|corporation|\u092E\u0928\u094D\u0924\u094D\u0930\u093E\u0932\u092F|\u0935\u093F\u092D\u093E\u0917|\u0906\u092F\u094B\u0917|\u092A\u094D\u0930\u093E\u0927\u093F\u0915\u0930\u0923|\u092C\u094B\u0930\u094D\u0921|\u092E\u0939\u093E\u0928\u0917\u0930)/;
    function clean(text) { return ' ' + norm(String(text || '').replace(/[?!.,;:"'()\/\-\u0964\u2019\u2018]/g, ' ')) + ' '; }
    function langOf(text) {
      if (/[\u0900-\u097F]/.test(text)) return 1;
      var r = 0, e = 0; clean(text).split(' ').forEach(function (w) { if (RO[w]) r++; if (EN[w]) e++; });
      return r > e ? 1 : e ? 0 : -1;
    }
    /* every aspect asked for, each with the words that said so */
    function aspects(text) {
      var c = clean(text), out = [], seen = {};
      ASP.forEach(function (a) {
        a[1].forEach(function (p) {
          var i = c.indexOf(' ' + p + (p.length <= 4 && !/[\u0900-\u097F]/.test(p) ? ' ' : ''));
          if (i < 0) return;
          var ws = p.split(' ').length, got = c.slice(i + 1).split(' ').slice(0, ws).map(nStem);
          if (seen[a[0]]) { seen[a[0]].w = seen[a[0]].w.concat(got); return; }
          out.push(seen[a[0]] = { a: a[0], w: got });
        });
      });
      return out;
    }

    /* ---- numbers, dates and names in the language of the question */
    var MON = { 0: 'January February March April May June July August September October November December'.split(' '), 1: '\u091C\u0928\u0935\u0930\u0940 \u092B\u0947\u092C\u094D\u0930\u0941\u0905\u0930\u0940 \u092E\u093E\u0930\u094D\u091A \u0905\u092A\u094D\u0930\u093F\u0932 \u092E\u0947 \u091C\u0941\u0928 \u091C\u0941\u0932\u093E\u0908 \u0905\u0917\u0938\u094D\u091F \u0938\u0947\u092A\u094D\u091F\u0947\u092E\u094D\u092C\u0930 \u0905\u0915\u094D\u091F\u094B\u092C\u0930 \u0928\u094B\u092D\u0947\u092E\u094D\u092C\u0930 \u0921\u093F\u0938\u0947\u092E\u094D\u092C\u0930'.split(' ') };
    var lang = L;   /* of the answer being written */
    function P(pair) { return pair ? pair[lang] : ''; }
    function dg(n) { n = String(n); return lang ? n.replace(/[0-9]/g, function (d) { return NE_D.charAt(+d); }) : ascii(n); }
    function day(iso) { var p = String(iso || '').split('-'); if (p.length !== 3) return ''; return lang ? '\u0938\u0928\u094D ' + dg(p[0]) + ' ' + MON[1][+p[1] - 1] + ' ' + dg(+p[2]) : (+p[2]) + ' ' + MON[0][+p[1] - 1] + ' ' + p[0]; }
    function say(k, o) { var s = P(U[k]); Object.keys(o || {}).forEach(function (x) { s = s.split('{' + x + '}').join(o[x]); }); return s; }
    function nm(x) { var en = x.n[0] || '', ne = x.n[1] || ''; return lang || (GENERIC.test(en) && ne) ? ne || en : en || ne; }
    function where(x) { return [x.d && DATA.dBySlug[x.d] ? DATA.dBySlug[x.d][1 + lang] : '', x.pi >= 0 ? DATA.pv[x.pi][1 + lang] : ''].filter(Boolean).join(', '); }

    /* ---- finding the subject */
    function read(text) {
      var toks = words(text), asp = aspects(text), aw = {};
      asp.forEach(function (a) { a.w.forEach(function (w) { aw[w] = 1; }); });
      toks.forEach(function (t) { t.k = !(aw[t.w] || FILL[t.w] || N_WEAK[t.w]); });
      return { text: text, toks: toks, asp: asp, key: toks.filter(function (t) { return t.k; }) };
    }
    function fits(ph, toks) {
      var used = [], sc = 0, key = 0;
      for (var i = 0; i < ph.length; i++) {
        var f = -1, fq = 0;
        for (var j = 0; j < toks.length; j++) { if (used.indexOf(toks[j]) >= 0) continue; var m = nMatch(toks[j], ph[i]); if (m > fq) { fq = m; f = j; if (m === 1) break; } }
        if (f < 0) return null;
        used.push(toks[f]); sc += fq * (toks[f].k ? 1 : 0.35); if (toks[f].k) key++;
      }
      if (!key && ph.length < 2) return null;
      return { used: used, sc: sc + 0.5 * (ph.length - 1), key: key };
    }
    function subjects(r) {
      var out = [];
      A.top.forEach(function (t, order) {
        var best = null, cov = [];
        t.ph.forEach(function (ph) { var f = fits(ph, r.toks); if (!f) return; f.used.forEach(function (u) { if (cov.indexOf(u) < 0) cov.push(u); }); if (!best || f.sc > best.sc) best = f; });
        if (!best) return;
        var key = cov.filter(function (u) { return u.k; }).length;
        out.push({ t: t, sc: best.sc + 0.2 * Math.max(0, key - best.key), used: cov, key: key, o: order });
      });
      return out.sort(function (a, b) { return b.sc - a.sc || b.key - a.key || a.o - b.o; });
    }
    /* a district, a local level or a province named in the question */
    var LOCAL = null;
    function localKeys() {
      if (LOCAL) return LOCAL;
      LOCAL = [];
      DATA.offices.forEach(function (x) {
        if (x.c !== 'local') return;
        var ne = norm(x.n[1]).replace(/,.*$/, '').replace(/(\u092E\u0939\u093E\u0928\u0917\u0930\u092A\u093E\u0932\u093F\u0915\u093E|\u0909\u092A\u092E\u0939\u093E\u0928\u0917\u0930\u092A\u093E\u0932\u093F\u0915\u093E|\u0928\u0917\u0930\u092A\u093E\u0932\u093F\u0915\u093E|\u0917\u093E\u0909\u0901\u092A\u093E\u0932\u093F\u0915\u093E|\u0917\u093E\u0909\u0902\u092A\u093E\u0932\u093F\u0915\u093E|\u0917\u093E\u0901\u0909\u092A\u093E\u0932\u093F\u0915\u093E|\u092A\u093E\u0932\u093F\u0915\u093E).*$/, '').replace(/\s/g, '');
        var en = host(x.w).split('.')[0].replace(/(mun|municipality|metro)$/i, '');
        LOCAL.push({ x: x, ne: ne, en: en, s: skel(ne) });
      });
      return LOCAL;
    }
    function near(a, b, sa, sb) { return a === b || (sa.length >= 3 && sa === sb && (/[\u0900-\u097F]/.test(a) !== /[\u0900-\u097F]/.test(b) || a.charAt(0) === b.charAt(0))); }
    function places(toks) {
      var out = { used: [] }, ws = toks.map(function (t) { return { w: t.w, s: t.s, u: [t] }; });
      for (var i = 0; i + 1 < toks.length; i++) ws.push({ w: toks[i].w + toks[i + 1].w, s: skel(toks[i].w + toks[i + 1].w), u: [toks[i], toks[i + 1]] });
      function mark(w) { w.u.forEach(function (u) { if (out.used.indexOf(u) < 0) out.used.push(u); }); }
      ws.forEach(function (w) {
        if (w.w.length < 3) return;
        DATA.pv.forEach(function (p, i) { if (out.p != null) return; if (near(w.w, norm(p[0]), w.s, skel(p[0])) || w.w === norm(p[2]).split(' ')[0]) { out.p = i; mark(w); } });
        DATA.dist.forEach(function (d) { if (out.d) return; if (w.w === d[0] || near(w.w, norm(d[1]), w.s, skel(d[1])) || w.w === norm(d[2])) { out.d = d; mark(w); } });
        if (!out.lg) localKeys().some(function (k) {
          if (w.w === k.en || w.w === k.ne || (w.w.length >= 5 && w.s.length >= 4 && w.s === k.s)) { out.lg = k.x; mark(w); return true; }
          return false;
        });
      });
      return out;
    }
    /* offices whose own name holds every word that counts */
    function nameTokens(x) { if (!x._nt) { x._nt = words([x.n[0], x.n[1], x.kw || '', x.c === 'local' ? host(x.w).split('.')[0].replace(/mun$/, '') : ''].join(' ')); x._nl = words(x.n[0]).length || words(x.n[1]).length; } return x._nt; }
    function offices(keys) {
      if (!keys.length) return [];
      var out = [];
      DATA.offices.forEach(function (x) {
        var nt = nameTokens(x), sc = 0;
        for (var i = 0; i < keys.length; i++) { var b = 0; for (var j = 0; j < nt.length; j++) { var m = nMatch(keys[i], nt[j]); if (m > b) b = m; if (b === 1) break; } if (b < 0.8) return; sc += b; }
        out.push({ x: x, sc: sc / keys.length - 0.03 * Math.max(0, x._nl - keys.length) - 0.01 * CAT_ORDER[x.c] });
      });
      return out.sort(function (a, b) { return b.sc - a.sc || CAT_ORDER[a.x.c] - CAT_ORDER[b.x.c]; });
    }
    function listed(keys) {
      if (!keys.length) return [];
      return A.lst.map(function (e) {
        if (!e.t) { e.t = words(e[1] + ' ' + e[2]); e.l = words(e[1]).length; }
        var sc = 0;
        for (var i = 0; i < keys.length; i++) { var b = 0; for (var j = 0; j < e.t.length; j++) { var m = nMatch(keys[i], e.t[j]); if (m > b) b = m; } if (b < 0.8) return null; sc += b; }
        return { e: e, sc: sc / keys.length - 0.03 * Math.max(0, e.l - keys.length) - (e[0] === 'policies' ? 0.01 : 0) };
      }).filter(Boolean).sort(function (a, b) { return b.sc - a.sc; });
    }

    /* ---- the panel */
    var open = false, ctx = {}, small = window.matchMedia ? window.matchMedia('(max-width:640px)') : { matches: false }, fine = window.matchMedia ? window.matchMedia('(hover:hover)') : { matches: true };
    var fab = el('button', 'ask-fab'); fab.type = 'button'; fab.setAttribute('aria-haspopup', 'dialog'); fab.setAttribute('aria-expanded', 'false');
    var fi = el('img'); fi.src = T.askIcon; fi.alt = ''; fi.width = 30; fi.height = 30; fab.appendChild(fi); fab.appendChild(el('span', '', C.s_ask_btn));
    var pan = el('section', 'ask-pan'); pan.hidden = true; pan.tabIndex = -1; pan.setAttribute('role', 'dialog'); pan.setAttribute('aria-label', C.s_ask_title);
    var hd = el('header', 'ask-hd'), hi = el('img'); hi.src = T.askIcon; hi.alt = ''; hi.width = 34; hi.height = 34; hd.appendChild(hi);
    var ht = el('div', 'ask-t'); ht.appendChild(el('b', '', C.s_ask_title)); ht.appendChild(el('small', '', C.s_ask_sub)); hd.appendChild(ht);
    var again = btn('ask-x ask-new', 'plus', C.s_ask_new); again.hidden = true; hd.appendChild(again);
    var cls = btn('ask-x', 'close'); cls.setAttribute('aria-label', C.s_ask_close); hd.appendChild(cls); pan.appendChild(hd);
    var log = el('div', 'ask-log'); log.setAttribute('role', 'log'); log.setAttribute('aria-live', 'polite'); log.tabIndex = 0; log.setAttribute('aria-label', C.s_ask_log); pan.appendChild(log);
    var fm = el('form', 'ask-f'), inp = el('input'); inp.type = 'text'; inp.autocomplete = 'off'; inp.enterKeyHint = 'send'; inp.placeholder = C.s_ask_ph; inp.setAttribute('aria-label', C.s_ask_ph); inp.maxLength = 160;
    var send = btn('ask-go', 'arrow'); send.type = 'submit'; send.setAttribute('aria-label', C.s_ask_send); fm.appendChild(inp); fm.appendChild(send); pan.appendChild(fm);
    pan.appendChild(el('p', 'ask-note', C.s_ask_note));
    document.body.appendChild(fab); document.body.appendChild(pan);
    /* on a phone the button is a small round one while the page is read, so it hides less of it */
    fab.setAttribute('aria-label', C.s_ask_btn);
    (function () { var on = false; function f() { var x = (window.scrollY || 0) > 160; if (x !== on) { on = x; fab.classList.toggle('fab-s', on); } } window.addEventListener('scroll', f, { passive: true }); f(); })();

    function welcome() {
      var w = el('div', 'ask-w'); w.appendChild(el('h2', '', C.s_ask_hello)); w.appendChild(el('p', '', C.s_ask_hello2));
      var s = el('div', 'ask-try'); (T.askTry || []).forEach(function (t) { var c = el('button', 'ask-s'); c.type = 'button'; c.appendChild(el('span', '', t[1])); c.appendChild(icon('arrow')); c.addEventListener('click', function () { ask(t[1], t[0]); }); s.appendChild(c); });
      w.appendChild(s); log.appendChild(w);
    }
    function reset() { log.textContent = ''; ctx = {}; again.hidden = true; welcome(); }
    /* on a phone the panel fills what the keyboard leaves free */
    function fit() {
      var v = window.visualViewport;
      if (!v || !open || !small.matches) { pan.style.height = ''; pan.style.top = ''; return; }
      pan.style.height = Math.round(v.height) + 'px'; pan.style.top = Math.round(v.offsetTop) + 'px';
    }
    if (window.visualViewport) { window.visualViewport.addEventListener('resize', fit); window.visualViewport.addEventListener('scroll', fit); }
    function setOpen(on) {
      open = on; pan.hidden = !on; fab.hidden = on; fab.setAttribute('aria-expanded', String(on)); body.classList.toggle('ask-on', on);
      if (on) {
        if (small.matches) pan.setAttribute('aria-modal', 'true'); else pan.removeAttribute('aria-modal');
        if (!log.firstChild) welcome();
        withAsk(function () {}); withData(function () {}); fit();
        try { (fine.matches ? inp : pan).focus({ preventScroll: true }); } catch (e) {}
      } else { fit(); try { fab.focus({ preventScroll: true }); } catch (e) {} }
    }
    fab.addEventListener('click', function () { setOpen(true); });
    cls.addEventListener('click', function () { setOpen(false); });
    again.addEventListener('click', function () { reset(); try { (fine.matches ? inp : pan).focus({ preventScroll: true }); } catch (e) {} });
    pan.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.stopPropagation(); setOpen(false); return; }
      if (e.key !== 'Tab' || !small.matches) return;
      var f = $$('button,a[href],input,summary,[tabindex="0"]', pan).filter(function (n) { return !n.hidden && n.offsetParent !== null; }), a = document.activeElement;
      if (!f.length) return;
      if (e.shiftKey && (a === f[0] || a === pan)) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && a === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    });
    fm.addEventListener('submit', function (e) { e.preventDefault(); if (!fine.matches) inp.blur(); ask(inp.value); });

    /* ---- the pieces of an answer */
    function acts(b) { var x = $('.ask-l', b); if (!x) { x = el('div', 'ask-l'); b.appendChild(x); } return x; }
    function chips(b, list, max) {
      list = list.filter(Boolean).slice(0, max || 4); if (!list.length) return;
      var box = el('div', 'ask-n'); list.forEach(function (c) { var n = el('button', 'tag', c.t); n.type = 'button'; n.addEventListener('click', function () { if (c.f) c.f(); else ask(c.t, c.go, c.pl); }); box.appendChild(n); }); b.appendChild(box);
    }
    function table(b, tb) {
      var t = el('table', 'ask-tb'), body2 = el('tbody');
      if (tb[0]) { var h = el('thead'), hr = el('tr'); hr.appendChild(el('td')); tb[0].forEach(function (c) { var x = el('th', '', P(c)); x.setAttribute('scope', 'col'); hr.appendChild(x); }); h.appendChild(hr); t.appendChild(h); }
      tb[1].forEach(function (r) { var tr = el('tr'), th = el('th', '', P(r[0])); th.setAttribute('scope', 'row'); tr.appendChild(th); r[1].forEach(function (v) { tr.appendChild(el('td', '', P(v))); }); body2.appendChild(tr); });
      t.appendChild(body2); b.appendChild(t);
    }
    function fold(b, label, fill2) { var d = el('details', 'ask-d'), s = el('summary', '', label); s.appendChild(icon('chev')); d.appendChild(s); var i = el('div'); fill2(i); d.appendChild(i); b.appendChild(d); }
    function part(b, a) {
      if (a.p) b.appendChild(el('p', '', P(a.p)));
      if (a.tb) table(b, a.tb);
      if (a.li) { var u = el('ul'); a.li.forEach(function (x) { u.appendChild(el('li', '', P(x))); }); b.appendChild(u); }
    }
    function source(b, src, on, note, pub) {
      if (!src || !src.length) return;
      var s = el('p', 'ask-src', P(U.src) + ': ');
      src.slice(0, 3).forEach(function (r, i) { if (i) s.appendChild(document.createTextNode(', ')); s.appendChild(link('', null, P(r), r[2], true)); });
      if (on) s.appendChild(document.createTextNode(', ' + say(pub ? 'pub' : 'read', { d: day(on) })));
      if (note) s.appendChild(document.createTextNode((lang ? '\u0964 ' : '. ') + P(note)));
      b.appendChild(s);
    }
    function hashUrl(u, h) {
      if (!h) return u;
      if (!CL) return u + '#' + h;
      var f = /^([fo])=(.+)$/.exec(h), c = /^cat-(.+)$/.exec(h);
      return addrOf(h) || u + (f ? (f[1] === 'f' ? '/' : '?office=') + f[2] : c ? '?type=' + c[1] : '/' + h);
    }
    function pageLink(cls2, ic, label, id, hash) {
      var p = PAGES[id], fm2 = id === 'forms', a = link(cls2, ic, label, hashUrl(p ? p.u : fm2 ? 'https://govtechnepal.com/' + (L ? 'ne/' : '') + 'forms.html' : '#', hash && (MULTI || fm2) ? hash : ''), fm2 && !p);
      if (fm2) { a.addEventListener('click', function () { if (body.getAttribute('data-page') === 'forms') setOpen(false); }); return a; }
      a.addEventListener('click', function (e) {
        if (e.ctrlKey || e.metaKey || e.shiftKey) return;
        if (hash && window.GTN_svc && window.GTN_svc.node(hash)) { e.preventDefault(); window.GTN_svc.open(hash); return; }
        if (!MULTI && typeof show === 'function') { e.preventDefault(); setOpen(false); show(id); }
      });
      return a;
    }
    function go(b, g, second) {
      if (!g) return; var cl = 'btn sm ' + (second || $('.btn.primary', b) ? 'line' : 'primary'), n;
      if (g[0] === 'u') n = link(cl, 'ext', P(g[2]) || P(U.off), g[1], true);
      else if (g[0] === 'pair') n = link(cl, 'ext', P(g[2]) || P(U.off), g[1][lang], true);
      else if (g[0] === 'svc') n = pageLink(cl, 'card', P(U.all), 'services', 'svc-' + g[1]);
      else if (g[0] === 'data') n = pageLink(cl, 'chart', P(g[2]), 'data', g[1] ? 'pd-' + g[1] : '');
      else if (g[0] === 'page') n = pageLink(cl, 'arrow', P(g[2]), g[1], g[3] || '');
      if (n) acts(b).appendChild(n);
    }
    function tel(b, t) { var n = P(t); acts(b).appendChild(link('btn sm ' + ($('.btn.primary', b) ? 'line' : 'primary'), 'phone', say('call', { n: dg(n) }), 'tel:' + ascii(n).replace(/[^0-9+]/g, ''))); }
    function phones(x) { return (x.tf || []).map(function (p) { return ['tf', p[1], p[2]]; }).concat((x.ph || []).map(function (p) { return ['phone', p[1], p[2]]; })); }
    /* a number as the card prints it, without the words around it */
    function short(v) { var m = /^[^(,;]*[0-9\u0966-\u096F]{2,}[^(,;]*/.exec(v.replace(/^\s*(\([^)]*\))/, function (z) { return z.replace(/[()]/g, ''); })); m = (m ? m[0] : v).trim(); return lang ? m : ascii(m); }
    /* an official form: a tap opens it, ready to fill in */
    function formCard(b, f) { var a = pageLink('ask-oc ask-ob', null, '', 'forms', 'f=' + f[0]); a.textContent = ''; a.appendChild(el('b', '', P(f[1]))); a.appendChild(el('small', '', P(f[2]))); a.appendChild(icon('arrow')); b.appendChild(a); }
    /* an office: its name opens the full card; under it the phone and the website */
    function officeCard(b, x, brief) {
      var c = el('div', 'ask-oc'), n = el('button', 'ask-ob'), bn = el('b', '', nm(x)); n.type = 'button'; addTick(bn, x, true); n.appendChild(bn);
      var sub = [underText(x, lang) || P(DATA.groups[x.g]), where(x)].filter(Boolean).join(' \u00B7 '); if (sub) n.appendChild(el('small', '', sub)); n.appendChild(icon('arrow'));
      n.addEventListener('click', function () { openDlg(viewCard(x.i)); }); c.appendChild(n);
      if (!brief) {
        var r = el('div', 'ask-or');
        phones(x).slice(0, 2).forEach(function (p) { var h = p[2], a = h ? link('', 'phone', short(p[1]), h) : el('span'); if (!h) { a.appendChild(icon('phone')); a.appendChild(el('span', '', short(p[1]))); } r.appendChild(a); });
        if (!phones(x).length && x.em) r.appendChild(link('', 'mail', x.em[0][1], 'mailto:' + x.em[0][1]));
        if (x.w) r.appendChild(link('', 'globe', host(x.w) + star(x), x.w, true));
        if (r.firstChild) c.appendChild(r);
        if (x.wn) c.appendChild(webNote(x, lang ? 1 : 0));
      }
      b.appendChild(c);
    }
    function eyebrow(b, t) { b.appendChild(el('p', 'ask-e', t)); }
    function lead(b, t) { b.appendChild(el('p', 'ask-p', t)); }
    function topicChip(ref) { var id = ref.split(':'), t = TOP[id[0]]; return t && { t: id[1] && A.asp[id[1]] && id[1] !== 'contact' ? P(t.n) + ': ' + label(t, id[1]) : P(t.n), go: ref }; }

    function noAns(a, x) { return say('no_a', { x: P(A.noun[a] || A.noun['']) }).replace(/^[a-z]/, function (c) { return c.toUpperCase(); }) + (x ? ' ' + say('no_ask', { o: nm(x) }) : ''); }
    function label(t, a) { return P(t.lb && t.lb[a] || A.asp[a]); }
    /* ---- answers */
    function sayOffice(b, x, as, keepTopic) {
      var a = as[0] || '', ph = phones(x), nam = nm(x);
      if (!keepTopic) { ctx.t = null; } ctx.o = x; ctx.a = a;
      eyebrow(b, nam);
      var ps = x.pe || [], role = null;
      if (a === 'who') {
        role = /spokes|pravakta|prabakta|\u092A\u094D\u0930\u0935\u0915\u094D\u0924\u093E/.test(ctx.q) ? ['spokesperson', 'sp'] : /information|suchana|\u0938\u0942\u091A\u0928\u093E/.test(ctx.q) ? ['information_officer', 'io'] : /griev|gunaso|\u0917\u0941\u0928\u093E\u0938\u094B/.test(ctx.q) ? ['grievance_officer', 'gr'] : ['office_head', 'head'];
        var pp = ps.filter(function (p) { return (p.r || []).indexOf(role[0]) >= 0 && p.n; })[0];
        if (pp) { lead(b, P(U[role[1]]) + ': ' + pp.n); if (pp.p) b.appendChild(el('p', '', P(U.phone) + ': ' + (lang ? pp.p : ascii(pp.p)).replace(/,(?=\S)/g, ', '))); if (pp.e) b.appendChild(el('p', '', P(U.mail) + ': ' + pp.e)); }
        else lead(b, P(U.noperson));
      } else if (a === 'where') { lead(b, x.a || where(x) || P(U.no_a)); }
      else if (a === 'website') { lead(b, x.w ? host(x.w) + star(x) : P(U.no_a)); }
      else if (a === 'hours') { lead(b, P(U.nohours) + ' ' + say('no_ask', { o: nam })); }
      else if (ph.length && (a === 'contact' || !a)) lead(b, P(U[ph[0][0]]) + ': ' + short(ph[0][1]));
      else if (a === 'contact') lead(b, P(U.nophone));
      else if (!a) lead(b, x.w ? P(U.web) + ': ' + host(x.w) + star(x) : P(DATA.groups[x.g]));
      else lead(b, noAns(a, x));
      officeCard(b, x); var un = underNode(x, lang); if (un) b.appendChild(un);
      source(b, [[host(x.src || x.w) + star(x), host(x.src || x.w) + star(x), x.src || x.w]], x.ro);
      var ex = [];
      if (a !== 'who' && ps.some(function (p) { return (p.r || []).indexOf('spokesperson') >= 0 && p.n; })) ex.push({ t: P(U.sp), f: function () { ask(P(U.sp), null, null, { o: x, a: 'who', q: 'spokesperson' }); } });
      if (a !== 'where' && x.a) ex.push({ t: P(U.addr), f: function () { ask(P(U.addr), null, null, { o: x, a: 'where' }); } });
      if (a && a !== 'contact') ex.push({ t: P(U.phone), f: function () { ask(P(U.phone), null, null, { o: x, a: 'contact' }); } });
      chips(b, ex);
    }
    function nextOf(t, a, pl) {
      var l = (t.nx || []).filter(function (x) { return x !== a; }).map(function (x) { return { t: label(t, x), go: t.id + ':' + x, pl: pl }; }).slice(0, 3);
      (t.rel || []).forEach(function (r) { if (l.length < 4) l.push(topicChip(r)); });
      if (t.o && !t.of && a !== 'contact' && l.length < 3 && (t.nx || []).indexOf('contact') < 0) l.push({ t: P(A.asp.contact), go: t.id + ':contact' });
      return l;
    }
    function province(pl) { return pl.p != null ? pl.p : pl.d ? pl.d[3] : pl.lg ? pl.lg.pi : null; }
    function dao(d) { return DATA.byId['dao' + d[0]] || DATA.offices.filter(function (x) { return x.d === d[0] && /^District Administration Office/.test(x.n[0]); })[0]; }
    function withPostal(cb) {
      if (window.GTN_POSTAL) { cb(window.GTN_POSTAL); return; }
      if (!T.postal) { cb(null); return; }
      var sc = document.createElement('script'); sc.src = T.postal; sc.async = true; sc.onload = function () { cb(window.GTN_POSTAL || null); }; sc.onerror = function () { cb(null); }; document.head.appendChild(sc);
    }
    function sayPostal(b, t, toks, done) {
      withPostal(function (rows) {
        eyebrow(b, P(t.n));
        var got = [];
        if (rows) {
          var cards = rows.map(function (r) { var tw = r[5] || ['', '']; return { r: r, k: [r[6], r[3][0], r[3][1], r[4][0], r[4][1], tw[0], tw[1]].join(' ').toLowerCase().replace(/[\u00B7,]/g, ' ') }; });
          got = PCS.find(cards, toks.map(function (x) { return x.w; })).list;
          got.sort(function (x, y) { function z(c) { var tw = c.r[5] ? norm(c.r[5].join(' ')) : ''; return toks.some(function (q) { return tw.split(/[\s,\/]+/).indexOf(q.w) >= 0; }) ? 0 : 1; } return z(x) - z(y); });
        }
        if (!got.length) { ctx.slot = 'postal'; lead(b, rows ? P(U.slot_no) : C.s_ask_off); done(); return; }
        function name(r) { return r[5] ? P(r[5]) : P(r[3]); }
        if (got.length === 1 || got[0].r[5]) lead(b, name(got[0].r) + ': ' + dg(got[0].r[0])); else lead(b, say('pcn', { t: toks.map(function (x) { return x.w; }).join(' ') }));
        var rest = got.length > 1 ? got.slice(got[0].r[5] ? 1 : 0).slice(0, 4) : [];
        if (rest.length) table(b, [null, rest.map(function (c) { var n = name(c.r); return [[n, n], [[c.r[0], ascii(c.r[0]).replace(/[0-9]/g, function (d) { return NE_D.charAt(+d); })]]]; })]);
        acts(b).appendChild(pageLink('btn sm line', 'mail', P(U.pcgo), 'postal', ''));
        b.appendChild(el('p', 'ask-src', P(U.pcsrc))); ctx.slot = 'postal'; done();
      });
    }
    function embassy(b, t, keys) {
      var got = DATA.offices.filter(function (x) { return /embassy|consulate|permanent mission|\u0926\u0942\u0924\u093E\u0935\u093E\u0938/i.test(x.n[0] + x.n[1]) && hit(x.q, keys.map(function (k) { return k.w; })); });
      if (!keys.length || !got.length) { eyebrow(b, P(t.n)); lead(b, keys.length ? P(U.none) : P(t.A.about.p)); ctx.slot = 'embassy'; return; }
      if (got.length === 1) { sayOffice(b, got[0], [], true); return; }
      eyebrow(b, P(t.n)); lead(b, say('many', { n: dg(got.length) })); got.slice(0, 4).forEach(function (x) { officeCard(b, x, true); });
    }
    /* one kind of a service: price and time first, as the office states them, then what is special about it */
    var KIND = { renew: 'renewal', lost: 'lost', child: 'child' }, NOKIND = { status: 1, check: 1, password: 1, download: 1, docs: 1, child_docs: 1, count: 1, contact: 1, who: 1, hours: 1, website: 1, source: 1, offline: 1, banks: 1, limit: 1 };
    function kindOfT(t, as, r, was) {
      if (!t.op) return null;
      var by = function (id) { return t.op.filter(function (o) { return o[0] === id; })[0] || null; }, a = as[0] || '';
      if (a.charAt(0) === '@') return by(a.slice(1));
      if (NOKIND[a]) return null;
      var f = r ? optOf(t.op, ctx.q) : null; if (f) return f.o;
      for (var i = 0; i < as.length; i++) if (KIND[as[i]] && by(KIND[as[i]])) return by(KIND[as[i]]);
      return was && (a === 'fee' || a === 'time' || a === 'how') ? by(was) : null;
    }
    function kindChips(t, not) { return (t.op || []).filter(function (o) { return o !== not; }).map(function (o) { return { t: P(o[1]), go: t.id + ':@' + o[0] }; }); }
    function sayKind(b, t, o, pl) {
      var x = o[5]; ctx.op = o[0]; ctx.a = 'kind';
      eyebrow(b, P(t.n) + ': ' + P(o[1]));
      if (x.f) {
        lead(b, P(U.price) + ': ' + P(x.f[0]) + (lang ? '\u0964 ' : '. ') + P(U.takes) + ': ' + P(x.f[2]) + (lang ? '\u0964' : '.'));
        [x.f[1], x.f[3]].forEach(function (y) { if (y) b.appendChild(el('p', '', P(y))); });
      }
      if (x.li.length) { var ul = el('ul'); x.li.forEach(function (y) { ul.appendChild(el('li', '', P(y))); }); b.appendChild(ul); }
      if (x.fm) formCard(b, x.fm);
      if (x.st && t.A.how && t.A.how.ol) fold(b, say('steps', { n: dg(t.A.how.ol.length) }), function (i) { var l = el('ol'); t.A.how.ol.forEach(function (y) { l.appendChild(el('li', '', P(y))); }); i.appendChild(l); });
      var pv = x.pv != null && t.pv ? province(pl || {}) : null;
      if (pv != null) acts(b).appendChild(link('btn sm primary', 'ext', say('pvgo', { p: DATA.pv[pv][1 + lang] }), t.pv[pv] + x.pv, true));
      acts(b).appendChild(pageLink('btn sm ' + (pv != null ? 'line' : 'primary'), 'card', P(U.card), 'services', 'svc-' + t.svc + '/' + o[0]));
      if (x.go) go(b, x.go, true); else if (x.st && t.go && t.go[0] === 'u') go(b, t.go, true);
      source(b, x.src, x.on);
      chips(b, kindChips(t, o), 6);
    }
    function saySubject(b, t, as, r, pl, done) {
      done = done || function () {}; as = as.slice(); pl = pl || {};
      if (t.fg && r && FM.test(ctx.q)) t = TOP[t.fg];
      if (t.kd && r && !FM.test(ctx.q) && !NOKIND[as[0]]) { as = [t.kd[1]]; t = TOP[t.kd[0]]; }
      var toks = r ? r.toks : [], keys = r ? r.key.filter(function (k) { return !(r.used || []).some(function (u) { return u === k; }); }) : [];
      /* after "if it is lost", "how much?" is the price of a new one */
      if ((ctx.a === 'lost' || ctx.a === 'child') && ctx.t === t && as[0] !== ctx.a && t.A[ctx.a + '_' + as[0]]) as.unshift(ctx.a + '_' + as[0]);
      if (as.indexOf('child') >= 0 && ctx.t === t && ctx.a && t.A['child_' + ctx.a]) as.unshift('child_' + ctx.a);
      if (t.op && as.indexOf('docs') > 0 && t.A.docs && as.indexOf('child') < 0) as.unshift('docs');
      if (as.length > 1 && t.A[as[0] + '_' + as[1]]) as.unshift(as[0] + '_' + as[1]);
      var was = ctx.t === t ? ctx.op : ''; ctx.t = t; ctx.o = null; ctx.slot = ''; ctx.op = '';
      if (t.live) { sayRates(b, t, done); return; }
      if (t.slot === 'postal') { var w = toks.filter(function (k) { return (pl.used || []).indexOf(k) >= 0; }); if (!w.length) w = keys; if (w.length) { sayPostal(b, t, w, done); return; } }
      if (t.slot === 'embassy') { embassy(b, t, keys); done(); return; }
      var office = t.o && DATA.byId[t.o], a = '', ans = null, sp = null;
      (t.sp || []).forEach(function (s) { if (!sp && s.ph.some(function (ph) { return fits(ph, toks) || (ph.length === 1 && toks.some(function (k) { return nMatch(k, ph[0]) === 1; })); })) sp = s; });
      var kd = sp && !sp.no ? null : kindOfT(t, as, r, was); if (kd) { ctx.t0 = t; sayKind(b, t, kd, pl); done(); return; }
      if (sp) { ans = sp; a = sp.a || ''; }
      else {
        as.some(function (x) { if (t.A[x]) { a = x; ans = t.A[x]; } else if (t.no && t.no[x]) { a = x; ans = { p: t.no[x], no: 1 }; } else if (LIKE_OFFICE[x] && office) { a = x; } else return false; return true; });
        if (!a && as.length && as[0] !== 'how' && !LIKE_OFFICE[as[0]]) { a = as[0]; ans = { t: noAns(a, office), no: 1 }; }
      }
      if (t.of && a === 'where' && !/address|thegana|location|\u0920\u0947\u0917\u093E\u0928\u093E/.test(ctx.q)) { var on2 = office && nameTokens(office); if (!(r && r.key.length > 1 && r.key.every(function (k) { return on2.some(function (z) { return nMatch(k, z) === 1; }); }))) a = ''; }
      if (LIKE_OFFICE[a] && t.al && r) { var ax = t.al.map(function (i) { return DATA.byId[i]; }).filter(function (x2) { return x2 && r.key.length && r.key.every(function (k) { return nameTokens(x2).some(function (z) { return nMatch(k, z) === 1; }); }); })[0]; if (ax) office = ax; }
      if (!ans && LIKE_OFFICE[a] && office && !t.A[a]) { sayOffice(b, office, [a], true); ctx.t = t; done(); return; }
      if (!ans && !t.of) { a = 'about'; ans = t.A.about; }
      ctx.a = a;
      /* a place answers it at once */
      if (t.slot === 'dao' && !pl.d && !pl.lg && ctx.d && ctx.t0 === t) pl = { d: ctx.d };
      ctx.t0 = t;
      if (t.slot === 'dao' && (pl.d || pl.lg)) { var d = pl.d || DATA.dBySlug[pl.lg.d], x = dao(d); if (x && ans && ans.pt) { ctx.o = x; ctx.d = d; eyebrow(b, P(t.n)); lead(b, P(ans.p)); officeCard(b, x); done(); return; } if (x) { sayOffice(b, x, LIKE_OFFICE[as[0]] ? [as[0]] : [], true); ctx.t = t; ctx.d = d; done(); return; } }
      if (t.slot === 'local' && (pl.lg || pl.d)) {
        var lg = pl.lg; if (lg) { sayOffice(b, lg, LIKE_OFFICE[as[0]] ? as : [], true); done(); return; }
        ctx.slot = 'local'; eyebrow(b, pl.d[1 + lang]); lead(b, P(t.A.about.p)); acts(b).appendChild(distBtn(pl.d)); done(); return;
      }
      if (t.slot) ctx.slot = t.slot;
      eyebrow(b, P(t.n));
      if (t.of && !ans) {
        lead(b, say('ofc', { o: nm(office) })); officeCard(b, office); b.appendChild(el('p', 'ask-src', P(U.ofc_no)));
        chips(b, nextOf(t, a)); done(); return;
      }
      var pv = province(pl);
      if (ans.pvn && pv != null) { lead(b, say('pvn', { p: DATA.pv[pv][1 + lang], v: P(ans.pvn[pv]) })); }
      lead(b, (ans.t || P(ans.p)) + (ans.q ? ' ' + P(ans.q) : ''));
      if (ans.tb) table(b, ans.tb);
      if (ans.li) { var ul = el('ul'); ans.li.forEach(function (x2) { ul.appendChild(el('li', '', P(x2))); }); b.appendChild(ul); }
      if (ans.fl) ans.fl.forEach(function (f) { formCard(b, f); });
      if (ans.ol) fold(b, say('steps', { n: dg(ans.ol.length) }), function (i) { var o = el('ol'); ans.ol.forEach(function (x2) { o.appendChild(el('li', '', P(x2))); }); i.appendChild(o); if (t.nt) i.appendChild(el('p', 'ask-src', P(t.nt))); });
      if (ans.more) fold(b, P(ans.more[0]), function (i) { part(i, ans.more[1]); });
      if (ans.pv && t.pv) {
        if (pv != null) acts(b).appendChild(link('btn sm primary', 'ext', say('pvgo', { p: DATA.pv[pv][1 + lang] }), t.pv[pv] + (ans.pv === 1 ? '' : ans.pv), true));
        else { b.appendChild(el('p', 'ask-h', P(U.pv))); var box = el('div', 'ask-n pv'); t.pv.forEach(function (u, i) { u += ans.pv === 1 ? '' : ans.pv; box.appendChild(link('tag', null, DATA.pv[i][1 + lang].replace(/ Province$| \u092A\u094D\u0930\u0926\u0947\u0936$/, ''), u, true)); }); b.appendChild(box); }
      }
      if (ans.no || ans.ct || ans.of) { var ox = ans.of ? DATA.byId[ans.of] : office; if (ans.go) go(b, ans.go); if (ox && !ans.nc) officeCard(b, ox); else if (t.go && !ans.nc) go(b, t.go); }
      else {
        if (ans.tel) tel(b, ans.tel);
        if (!ans.pv && !t.slot) go(b, ans.go || t.go);
        if (ans.go2) go(b, ans.go2, true);
        if (t.svc && ans.ol && !(t.go && t.go[0] === 'svc')) acts(b).appendChild(pageLink('ask-a', null, P(U.card), 'services', 'svc-' + t.svc));
        source(b, ans.src || (t.slot ? null : t.src), ans.pub || (ans.on != null ? ans.on : t.on), ans.ol ? null : t.nt, ans.pub);
      }
      var more = (r && r.other ? [topicChip(r.other)] : []).map(function (c) { return c && { t: say('also', { t: c.t }), go: c.go }; });
      if (t.op && (a === 'about' || a === 'fee' || a === 'time' || a === 'how')) chips(b, more.concat(kindChips(t)), 6); else chips(b, more.concat(nextOf(t, a, null)));
      done();
    }
    function distBtn(d) { var p = btn('btn sm primary', 'district', P(U.distgo)); p.addEventListener('click', function () { openDistrict(d[0]); }); return p; }
    function sayDistrict(b, d) {
      var n = DATA.offices.filter(function (x) { return x.d === d[0]; }).length; ctx.t = TOP.dao; ctx.a = ''; ctx.slot = ''; ctx.o = null;
      eyebrow(b, d[1 + lang]); lead(b, say('dist', { t: d[1 + lang] + ', ' + DATA.pv[d[3]][1 + lang], n: dg(n) }));
      var x = dao(d); if (x) { ctx.o = x; officeCard(b, x); } acts(b).appendChild(distBtn(d));
    }
    function sayRates(b, t, done) {
      ctx.a = 'about'; eyebrow(b, P(t.n));
      function fail() { lead(b, P(t.A.about.p)); go(b, t.go); source(b, t.src, t.on); done(); }
      if (!loadRates) { fail(); return; }
      loadRates(function (v) {
        var u = v.rows.filter(function (r) { return r[0] === 'USD'; })[0]; if (!u || !/^\d{4}-\d\d-\d\d$/.test(v.date)) { fail(); return; }
        lead(b, say('rate', { b: dg(u[3]), s: dg(u[4]) }));
        var ot = ['INR', 'EUR', 'GBP', 'AED', 'QAR', 'SAR', 'MYR', 'KRW', 'JPY', 'AUD'].map(function (k) { return v.rows.filter(function (r) { return r[0] === k; })[0]; }).filter(Boolean).slice(0, 6);
        function two(z) { z = String(z); return [z, z.replace(/[0-9]/g, function (d) { return NE_D.charAt(+d); })]; }
        table(b, [[U.buy, U.sell], ot.map(function (r) { var q = two(r[2]); return [[q[0] + ' ' + r[0], q[1] + ' ' + r[0]], [two(r[3]), two(r[4])]]; })]);
        go(b, t.go); b.appendChild(el('p', 'ask-src', P(U.src) + ': ' + say('rated', { d: day(v.date) }) + (lang ? '\u0964 ' : '. ') + P(t.nt))); done();
      }, fail);
    }
    function sayListed(b, got) {
      ctx.t = null; ctx.o = null; ctx.a = '';
      var top = got[0].e; got = got.filter(function (g) { return g.sc >= got[0].sc - 0.35; });
      eyebrow(b, top[1 + lang]); lead(b, got.length === 1 && top[6 + lang] ? top[6 + lang] : got.length === 1 ? P(U.docs_1) : say('docs_f', { n: dg(got.length) }));
      got.slice(0, 3).forEach(function (g) { var a = el('a', 'ask-oc ask-ob'); a.href = g.e[5]; a.target = '_blank'; a.rel = 'noopener'; a.appendChild(el('b', '', g.e[1 + lang])); if (g.e[3 + lang]) a.appendChild(el('small', '', g.e[3 + lang])); a.appendChild(icon('ext')); b.appendChild(a); });
      var pg = { policies: 1, initiatives: 1, 'open-source': 1, systems: 1 }[top[0]] && PAGES[top[0]] ? top[0] : null;
      if (pg && got.length > 3) acts(b).appendChild(pageLink('btn sm line', 'policy', P(U.distgo), pg, ''));
    }
    /* nothing else has it: the words a system is also looked for by */
    function byWords(keys) {
      if (!keys.length) return [];
      return A.lst.filter(function (e) {
        if (!e[9]) return false; if (!e.k) e.k = words(e[9] + ' ' + e[1] + ' ' + e[2] + ' ' + e[3] + ' ' + e[4]);
        return keys.every(function (k) { return e.k.some(function (z) { return nMatch(k, z) >= 0.9; }); });
      }).map(function (e) { return { e: e, sc: 0.8 }; });
    }
    function sayNone(b, cand) {
      var c = (cand || []).slice(0, 3).map(function (x) { return { t: P(x.t.n), go: x.t.id }; });
      lead(b, c.length ? P(U.near) : P(U.none));
      chips(b, c.length ? c : A.start.slice(0, 3).map(function (s) { return { t: P(s[1]), go: s[0] }; }));
      var cp = PAGES.contact; if (cp) { var tl = el('p', 'ask-src'); tl.appendChild(pageLink('', null, P(U.tell), 'contact', '')); b.appendChild(tl); }
    }
    function askBack(b, m) { lead(b, P(m.q)); chips(b, m.o.map(function (o) { var c = topicChip(o); return c && { t: P(TOP[o.split(':')[0]].n), go: o }; })); }

    function talk(b, text) {
      var c = clean(text).trim(), n = c.split(' ').length;
      function one(k, ch) { lead(b, P(U[k])); if (ch) chips(b, A.start.slice(0, 3).map(function (s) { return { t: P(s[1]), go: s[0] }; })); return true; }
      if (n <= 3 && /^(hi+|hello|hey|namaste|namaskar|\u0928\u092E\u0938\u094D\u0924\u0947|\u0928\u092E\u0938\u094D\u0915\u093E\u0930|\u0939\u0947\u0932\u094B|good (morning|evening|afternoon))( (dai|didi|sir|there|hajur))?$/.test(c)) return one('hi', 1);
      if (n <= 5 && /(^| )(thanks|thank you|thankyou|dhanyabad|dhanyawad|\u0927\u0928\u094D\u092F\u0935\u093E\u0926)( |$)/.test(c)) return one('ty');
      if (n <= 2 && /^(bye|goodbye|good bye|ok|okay|thik cha|hunchha|\u0920\u0940\u0915 \u091B|\u0939\u0941\u0928\u094D\u091B)$/.test(c)) return one(/bye/.test(c) ? 'bye' : 'ty');
      if (/(^| )(are you|r u|timi|tapai|\u0924\u092A\u093E\u0908\u0902|\u0924\u092A\u093E\u0908\u0901|\u0924\u093F\u092E\u0940)( | .* )(ai|a robot|robot|bot|human|manche|real|\u090F\u0906\u0908|\u092E\u093E\u0928\u094D\u091B\u0947|chatgpt|gpt)( |$)/.test(' ' + c + ' ') || /^(who are you|what are you|chatgpt|timi ko ho|\u0924\u092A\u093E\u0908\u0902 \u0915\u094B)/.test(c)) return one('ai');
      if (/(^| )(joke|chutkila|\u091A\u0941\u091F\u094D\u0915\u093F\u0932\u093E)( |$)/.test(c)) return one('joke');
      if (/(^| )(who|whose|kasle|kasko|\u0915\u0938\u0932\u0947|\u0915\u0938\u0915\u094B)( | .* )(made|make|built|runs|behind|website|site|banay|\u092C\u0928\u093E|\u0938\u093E\u0907\u091F|\u0935\u0947\u092C\u0938\u093E\u0907\u091F)/.test(c) && !/ministry|\u092E\u0928\u094D\u0924\u094D\u0930\u093E\u0932\u092F/.test(c)) { saySubject(b, TOP.site, [], null, {}); return true; }
      if (/^(help|help me|madat|\u092E\u0926\u094D\u0926\u0924|\u092E\u0926\u0924|what can you do|what can i ask|k garna sakchau)$/.test(c)) return one('help', 1);
      return false;
    }
    /* "departments of the Ministry of Finance", "अर्थ मन्त्रालयका विभाग": an office named in full (or a ministry by its short name) and a word for what stands under it */
    function askedUnder(b, text) {
      var t = clean(text), best = null, at = 0, rest;
      DATA.offices.forEach(function (x) {
        if (!underOf(x)) return;
        [x.n[0], x.n[1]].forEach(function (n) { n = clean(n).trim(); if (n.length > at && t.indexOf(' ' + n) >= 0) { best = x; at = n.length; rest = t.replace(' ' + n, ' '); } });
      });
      if (!best) { var m = / ([a-z]+) mantrala?ya? ?(ka|ko|antargat)? /.exec(t); if (m) DATA.offices.forEach(function (x) { if (!best && x.c === 'federal' && underOf(x) && (' ' + (x.kw || '') + ' ').indexOf(' ' + m[1] + ' ') >= 0) { best = x; rest = t.replace(m[0], ' '); } }); }
      if (!best || !/ (departments?|divisions?|offices?|ministries|under|bibhaa?g|bivag|karyalaya?|matahat|antargat)(haru)? |विभाग|कार्यालय|मातहत|अन्तर्गत|महाशाखा| मन्त्रालय/.test(rest)) return false;
      if (Object.keys(DATA.dBySlug).some(function (d) { var z = DATA.dBySlug[d]; return rest.indexOf(' ' + norm(z[1]) + ' ') >= 0 || rest.indexOf(' ' + z[2]) >= 0; })) return false;   /* a district is named too: the office there is the answer */
      ctx.t = null; ctx.o = best; ctx.a = ''; eyebrow(b, nm(best)); lead(b, underText(best, lang)); b.appendChild(underNode(best, lang, true)); officeCard(b, best);
      source(b, [[host(best.src || best.w) + star(best), host(best.src || best.w) + star(best), best.src || best.w]], best.ro); return true;
    }
    function answer(text, b, done) {
      if (talk(b, text)) { done(); return; }
      if (askedUnder(b, text)) { done(); return; }
      text = clean(text).replace(/ (ai|a i|\u090F\u0906\u0908|\u090F\u0906\u0907|\u0915\u0943\u0924\u094D\u0930\u093F\u092E \u092C\u0941\u0926\u094D\u0927\u093F\u092E\u0924\u094D\u0924\u093E) /, ' artificial intelligence ').trim(); ctx.q = text;
      var r = read(text); if (FM.test(text)) { r.toks.forEach(function (t) { if (/^(format|paper|chaiyo|template)$/.test(t.w)) t.k = false; }); r.key = r.toks.filter(function (t) { return t.k; }); }
      var cand = subjects(r), as = r.asp.map(function (x) { return x.a; }), conj = /^(and|ani|\u0905\u0928\u093F|what about|how about|or)( |$)/.test(text);
      var kw = cand[0] && cand[0].key && cand[0].t.op && optOf(cand[0].t.op, text);
      if (kw) { r.toks.forEach(function (t) { if (cand[0].used.indexOf(t) < 0 && (Object.keys(kw.words).some(function (w) { return nStem(w.slice(1)) === t.w; }) || /^(ki|ke|card|\u0915\u093E\u0930\u094D\u0921|chaina|chhaina|xaina|bhayena|bhaena|aayena|aaena|banena|thaha|\u0915\u093F|\u091B\u0948\u0928|\u092D\u090F\u0928|\u0906\u090F\u0928|\u092C\u0928\u0947\u0928|\u0925\u093E\u0939\u093E|\u092A\u093E\u0909\u0928\u0947)$/.test(t.w))) t.k = false; }); r.key = r.toks.filter(function (t) { return t.k; }); }
      if (cand[0] && cand[0].t.id === 'levels') { var p0 = places(r.key.filter(function (k) { return cand[0].used.indexOf(k) < 0; })); if (p0.used.length) { cand[0].used.forEach(function (u) { u.k = false; }); r.key = r.toks.filter(function (t) { return t.k; }); cand = cand.slice(1); } }
      var top = cand[0], pl = places(r.key.filter(function (k) { return !top || top.used.indexOf(k) < 0 || /[\u0900-\u097F]/.test(k.w) === false && !top.key; }));
      var rest = r.key.filter(function (k) { return pl.used.indexOf(k) < 0; });
      /* a word that is part of the subject's own name is not a question about it, unless the subject has that answer */
      if (top) as = r.asp.filter(function (x) { return top.t.A[x.a] || (top.t.no && top.t.no[x.a]) || x.w.some(function (w) { return !top.used.some(function (u) { return u.w === w; }); }); }).map(function (x) { return x.a; });
      if (as[0] === 'who' && /who is|\u0915\u094B \u0939/.test(text) && !INST.test(text) && top && top.key) as.shift();

      /* waiting for a place: "Kaski" */
      if (ctx.slot && (!top || !top.key || (top.t.slot && top.t.slot === ctx.slot)) && (pl.d || pl.lg || (rest.length && (ctx.slot === 'postal' || ctx.slot === 'embassy')))) {
        var st = ctx.t && ctx.t.slot === ctx.slot ? ctx.t : A.top.filter(function (t) { return t.slot === ctx.slot; })[0];
        r.used = []; saySubject(b, st, as.length ? as : [ctx.a || 'about'], r, pl, done); return;
      }
      var keys = r.key, offs = offices(keys), lst = listed(keys);
      /* a system asked for by its own name */
      var sk = sysKey(text), own = sk.length > 2 && !DATA.offices.some(function (x) { return sysKey(x.n[0]) === sk || sysKey(x.n[1]) === sk; }) && !(top && top.t.svc && top.t.n.some(function (z) { return sysKey(z).indexOf(sk) >= 0; })) && A.lst.filter(function (e) { return e[0] === 'systems' && sysNamed(e[8], sk); })[0];
      if (own) { sayListed(b, [{ e: own, sc: 1 }]); done(); return; }
      /* one common word inside a long title is not an answer */
      if (keys.length === 1) { lst = lst.filter(function (g) { return g.sc >= 0.8; }); if (offs.length > 12 && offs[0].sc < 0.9 && !INST.test(text)) offs = []; }
      var nOff = offs.length ? keys.length : 0, nLst = lst.length ? keys.length : 0, nTop = top ? top.key + (top.t.slot || top.t.pv || top.t.id === 'voter' ? pl.used.length : 0) : 0;
      /* nothing new named: a question about what we were talking of */
      var byPv = ctx.t && pl.p != null && !rest.length && !(top && top.key) && (ctx.t.pv || (ctx.t.A.count && ctx.t.A.count.pvn));
      if (!keys.length && FM.test(text) && !(ctx.t && (ctx.t.fg || ctx.t.A.how))) { saySubject(b, TOP.forms, ['about'], r, pl, done); return; }
      if (ctx.t && ctx.t.op && r.toks.length < 5 && !(top && (top.key || top.t.kd)) && optOf(ctx.t.op, text)) { saySubject(b, ctx.t, as.length ? as : ['about'], r, pl, done); return; }   /* another kind of the same service: "and for a child?" */
      if (!keys.length || byPv) {
        var amb = A.amb.filter(function (m) { var ks = m.k.split(' '); return r.toks.some(function (t) { return ks.some(function (k) { return nMatch(t, nWord(k)) === 1 || t.w === nStem(k); }); }); })[0];
        var has = ctx.t && as.some(function (x) { return ctx.t.A[x] || (ctx.t.no && ctx.t.no[x]) || LIKE_OFFICE[x]; });
        if (top && !top.key && top.used.length > 1) { saySubject(b, top.t, as, r, pl, done); return; }
        if (ctx.o && as.length && (LIKE_OFFICE[as[0]] || !ctx.t)) { sayOffice(b, ctx.o, as, !!ctx.t); done(); return; }
        if (ctx.t && (has || (as.length && r.toks.length + as.length > 1 && !(amb && r.toks.length <= 1)) || byPv)) { saySubject(b, ctx.t, as.length ? as : [ctx.t.pv ? (ctx.op ? '@' + ctx.op : ctx.a) : 'count'], r, pl, done); return; }
        if (amb) { askBack(b, amb); done(); return; }
        if (!pl.d && !pl.lg && as[0] === 'contact') { saySubject(b, TOP.site, ['contact'], null, {}); done(); return; }
        if (!pl.d && !pl.lg) { sayNone(b); done(); return; }
      }
      var sec = top && cand.filter(function (c) { return c.key && c !== top && c.used.every(function (u) { return top.used.indexOf(u) < 0 || !u.k; }); })[0];
      if (sec && nTop + sec.key > nOff) nTop += sec.key;
      if (top && top.key && nTop >= nOff && nTop >= nLst && nTop / Math.max(1, keys.length) >= 0.5) {
        r.used = top.used;
        if (sec) r.other = sec.t.id + (as[0] && sec.t.A[as[0]] ? ':' + as[0] : '');
        if (!as.length && conj && ctx.a && (top.t.A[ctx.a] || (top.t.no && top.t.no[ctx.a]))) as = [ctx.a];
        saySubject(b, top.t, as, r, pl, done); return;
      }
      /* a place alone, or a place with nothing but filler around it */
      if (pl.p != null && !pl.d && !rest.length && !/palika|\u092A\u093E\u0932\u093F\u0915\u093E/.test(text)) {
        var pn = DATA.pv[pl.p][1 + lang], nd = DATA.dist.filter(function (d) { return d[3] === pl.p; }).length, no = DATA.offices.filter(function (x) { return x.pi === pl.p; }).length;
        eyebrow(b, pn); lead(b, say('pvall', { p: pn, n: dg(nd), o: dg(no) })); var pb = btn('btn sm primary', 'district', P(U.distgo)); pb.addEventListener('click', function () { openProvince(pl.p); }); acts(b).appendChild(pb); done(); return;
      }
      if ((pl.d || pl.lg) && !rest.length) {
        if (pl.lg && (as.length || !pl.d)) { sayOffice(b, pl.lg, as); done(); return; }
        if (pl.d && as.length && LIKE_OFFICE[as[0]] && !pl.lg) { sayOffice(b, dao(pl.d), as); done(); return; }
        if (pl.d) { sayDistrict(b, pl.d); if (pl.lg) chips(b, [{ t: nm(pl.lg), f: function () { ask(nm(pl.lg), null, null, { o: pl.lg, a: 'contact' }); } }]); done(); return; }
      }
      if (nLst && nLst > nOff || (nLst && nLst === nOff && lst[0].sc > offs[0].sc)) { sayListed(b, lst); done(); return; }
      if (nOff) {
        var close = offs.filter(function (o) { return o.sc >= offs[0].sc - 0.02; });
        if (!(keys.length === 1 && INST.test(keys[0].w)) && (close.length === 1 || offs[0].sc >= 0.92)) { sayOffice(b, offs[0].x, as); done(); return; }
        ctx.t = null; lead(b, say('many', { n: dg(offs.length) })); offs.slice(0, 4).forEach(function (o) { officeCard(b, o.x, true); }); done(); return;
      }
      ctx.slot = '';
      if (as[0] === 'contact' && !keys.length) { saySubject(b, TOP.site, ['contact'], null, {}); done(); return; }
      var bw = byWords(keys); if (bw.length) { sayListed(b, bw); done(); return; }
      sayNone(b, cand.filter(function (c) { return c.key && c.sc >= 0.8; })); done();
    }

    /* go: "topic:aspect" when a button was pressed, so its words need no reading */
    function ask(text, goTo, pl, office) {
      text = String(text || '').trim(); if (!text) return;
      if (!open) setOpen(true);
      inp.value = ''; again.hidden = false; var w = $('.ask-w', log); if (w) log.removeChild(w);
      var turn = el('div', 'ask-turn'), u = el('p', 'ask-me', text), b = el('div', 'ask-b bot'); turn.appendChild(u); turn.appendChild(b); log.appendChild(turn);
      b.appendChild(el('p', 'ask-wait', '\u2026'));
      /* the newest question sits at the top of the panel, its answer under it */
      $$('.ask-turn', log).forEach(function (x) { x.style.minHeight = ''; }); if (log.children.length > 1) turn.style.minHeight = Math.max(0, log.clientHeight - 40) + 'px';
      function down() { try { log.scrollTop = Math.max(0, turn.offsetTop - 10); } catch (e) {} }
      down();
      withAsk(function (fail) {
        if (fail || !A) { b.textContent = ''; b.appendChild(el('p', '', C.s_ask_off)); return; }
        withData(function () {
          var g = goTo || office ? -1 : langOf(text); lang = g >= 0 ? g : ctx.l != null && (goTo || office || !/[a-z]{3}/i.test(text) || log.children.length > 1) ? ctx.l : L; ctx.l = lang;
          var f = el('div'); b.setAttribute('lang', lang ? 'ne' : 'en');
          function done() { b.textContent = ''; while (f.firstChild) b.appendChild(f.firstChild); down(); }
          try {
            if (office) { ctx.q = office.q || ''; sayOffice(f, office.o, [office.a], !!ctx.t); done(); }
            else if (goTo) { var p = goTo.split(':'); ctx.q = ''; if (TOP[p[0]] !== ctx.t) ctx.a = ''; else if (p[1] === 'fee') ctx.a = ''; saySubject(f, TOP[p[0]], p[1] ? [p[1]] : [], null, pl, done); }
            else answer(text, f, done);
          } catch (e) { if (window.GTN_ask_debug) throw e; b.textContent = ''; sayNone(b); }
        });
      });
    }
    window.GTN_ask = ask;
  })();

  /* ------------------------------------------------------------------ direct services: two live feeds and the IMEI helper
     The reader's browser asks the source itself (Nepal Rastra Bank, the BIPAD portal); nothing passes through this site.
     Everything the feeds return is written as text, never as markup. When a feed does not answer, a link to the source shows. */
  (function () {
    var boxes = $$('[data-live]'), imei = $('[data-tool="imei"]');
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
    loadRates = function (ok, fail) {
      var url = 'https://www.nrb.org.np/api/forex/v1/rates?page=1&per_page=10&from=' + npDay(-6) + '&to=' + npDay(0);
      getJSON(url, 'gtn-rates-' + npDay(0), 30, function (d) {
        var days = d.data.payload.filter(function (x) { return x && x.rates && x.rates.length; });
        days.sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; });
        var last = days[days.length - 1];
        return { date: String(last.date).slice(0, 10), rows: last.rates.map(function (r) { return [String(r.currency.iso3).slice(0, 3), String(r.currency.name).slice(0, 40), +r.currency.unit || 1, String(r.buy).slice(0, 12), String(r.sell).slice(0, 12)]; }) };
      }, ok, fail);
    };
    function rates(box) {
      loadRates(function (v) {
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

  /* A newer version of the site comes by itself: the next page a reader opens is the new one (sw.js), and a page left for a minute or more is
     renewed when the reader comes back to it. Never when something was typed or chosen on it or is open over it, and never after the first touch:
     then the next page does it. Nothing is shown. Only the site's own version file is read; nothing of the reader's is sent. */
  if (CL && CL.v && window.fetch && body) (function () {
    var AT = 'gtn-at', DONE = 'gtn-new', left = 0, used = false, touched = false, busy = false;
    function get(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }
    function set(k, v) { try { if (v == null) sessionStorage.removeItem(k); else sessionStorage.setItem(k, v); return true; } catch (e) { return false; } }
    /* back to the place on the page */
    (function () {
      var a; try { a = JSON.parse(get(AT) || 'null'); } catch (e) {}
      set(AT); if (!a || a.p !== location.pathname + location.search || !(a.y > 0)) return;
      function go() { window.scrollTo(0, a.y); }
      if (document.readyState === 'complete') go(); else window.addEventListener('load', function () { setTimeout(go, 60); });
    })();
    ['input', 'change'].forEach(function (t) { document.addEventListener(t, function () { used = true; }, true); });   /* typed or chosen: this page is never renewed */
    ['pointerdown', 'touchstart', 'wheel', 'keydown'].forEach(function (t) { window.addEventListener(t, function () { touched = true; }, { capture: true, passive: true }); });
    function free() {
      return !used && !touched && !document.hidden && !(window.GTN_typed && window.GTN_typed()) && !root.classList.contains('ff-on') && !body.classList.contains('ask-on') && !body.classList.contains('dlg-on') &&
        !$('dialog[open],details.sheet[open],details.mega[open]') && !$$('textarea,input').some(function (i) { return /^(text|search|email|tel|number|date|textarea)$/.test(i.type) && i.value && i.value !== i.defaultValue; });
    }
    function version() {   /* the address changes every minute, so no saved copy answers */
      return fetch(T.sw + '?n=' + Math.floor(Date.now() / 60000), { cache: 'no-store' }).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (t) { var m = /CACHE = '([^']+)'/.exec(t); return m ? m[1] : ''; });
    }
    function renew(v) {
      var sw = navigator.serviceWorker;
      if (sw && sw.getRegistration) sw.getRegistration().then(function (r) { if (r) r.update().catch(function () {}); }).catch(function () {});   /* the offline copy renews behind the page */
      if (!free() || get(DONE) === v || !set(DONE, v)) return;   /* once for each version */
      set(AT, JSON.stringify({ p: location.pathname + location.search, y: Math.round(window.pageYOffset || 0) }));
      location.reload();   /* sw.js answers a page that is loaded again from the internet */
    }
    document.addEventListener('visibilitychange', function () {
      if (document.hidden) { left = Date.now(); return; }
      touched = false;
      if (busy || !left || Date.now() - left < 60000) return;
      busy = true;
      version().then(function (v) { busy = false; if (v && v !== CL.v) renew(v); }).catch(function () { busy = false; });
    });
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

  /* ------------------------------------------------------------------ services page: tiles that open a service's card in the pop-up
     The cards are written into the page, for readers without scripts and for search engines. Here they are taken out of the flow and
     shown one at a time. An address that ends in #svc-<id> or #dx-<id>, on this page or from another, opens that card. */
  (function () {
    var stores = $$('[data-sp-store]');
    if (!stores.length) return;
    var ONE = '', SV = {}, AT = {}, last = null;   /* ONE: the card that is this page (data-sp-one) */   /* AT: where a card came from: its store, the view it belongs to and the word before its name */
    stores.forEach(function (st) {
      var v = st.closest ? st.closest('.view') : null;
      $$('.sp', st).forEach(function (n) { SV[n.id] = n; AT[n.id] = { store: st, view: v, crumb: st.getAttribute('data-sp-store') || C.s_sp_crumb }; });
      if (st.hasAttribute('data-sp-one')) { ONE = $('.sp', st).id; return; }
      if (st.parentNode) st.parentNode.removeChild(st);
    });
    /* one kind of the service (…/renewal): its price, time and own points show, and the parts that do not belong to it step back */
    function setOpt(n, o) {
      $$('[data-o]', n).forEach(function (x) { var l = x.getAttribute('data-o'); x.hidden = o ? l !== '*' && l.split(' ').indexOf(o) < 0 : !x.hasAttribute('data-b'); });
      $$('.op-a', n).forEach(function (a) { if (o && a.getAttribute('data-sp') === n.id + '/' + o) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
      var g = $('.op', n); if (g) g.classList.toggle('on', !!o);
    }
    function openSvc(full, how) {
      var id = full.split('/')[0], o = full.slice(id.length + 1), n = SV[id], pan = null;
      if (!n) return false;
      if (o) pan = $$('.op-p', n).filter(function (x) { return x.getAttribute('data-o') === o; })[0];
      if (!pan) o = '';
      if (ONE && id === ONE) {   /* the page itself turns to that kind */
        setOpt(n, o); if (how) return true;
        var tt = pan ? pan.getAttribute('data-op-t') : n.getAttribute('data-sp-t'), hh = $('.dlg-h', n), to = addrOf(id + (o ? '/' + o : ''));
        if (hh) hh.textContent = tt;
        document.title = tt + ' \u00B7 ' + (T.ne ? 'गभटेक नेपाल' : 'GovTech Nepal'); BASE_T = document.title;
        if (to && location.pathname !== to) { try { history.pushState(null, '', to); } catch (x) {} }
        var lg = $('a.lang'); if (lg && CL) lg.setAttribute('href', to.indexOf('/ne/') === 0 ? to.slice(3) : '/ne' + to);
        if (pan) { try { (pan.closest('.op-p') || pan).scrollIntoView({ block: 'nearest', behavior: still() ? 'auto' : 'smooth' }); } catch (x) {} }
        return true;
      }
      if (dlg && dlg.hasAttribute('open')) stack = [];   /* from one card to the next: in its place, not on top of it */
      openDlg({ u: addrOf(id + (o ? '/' + o : '')), path: [{ t: AT[id].crumb }, { t: pan ? pan.getAttribute('data-op-t') : n.getAttribute('data-sp-t') }], render: function (b) {
        if (last && last !== n && !last.parentNode) AT[last.id].store.appendChild(last);
        last = n; setOpt(n, o); b.appendChild(n);
        var cur = $('.pd-pick [aria-current]', n), row = cur && cur.parentNode;
        if (row) row.scrollLeft = Math.max(0, cur.offsetLeft - row.offsetLeft - 40);
      } }, how);
      var first = $('[data-first]', n);   /* a card that is a search: ready to type in, except where that would raise a phone's keyboard */
      if (first && window.matchMedia && window.matchMedia('(hover:hover)').matches) { try { first.focus({ preventScroll: true }); } catch (e) {} }
      return true;
    }
    (function () { var c = $('.sp-one .pd-pick [aria-current]'), r = c && c.parentNode; if (r) r.scrollLeft = Math.max(0, c.offsetLeft - r.offsetLeft - 40); })();
    var tiles = $$('.sg [data-sp]'), fi = $('[data-sp-filter]'), none = $('.sg-none'), grps = $$('.sg-grp');
    document.addEventListener('click', function (e) {
      var a = e.target && e.target.closest ? e.target.closest('[data-sp],[data-copy-link],[data-share-link]') : null;
      if (!a || e.defaultPrevented || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      if (a.hasAttribute('data-copy-link')) { copyText(a.getAttribute('data-copy-link'), a); return; }
      if (a.hasAttribute('data-share-link')) { try { navigator.share({ title: a.getAttribute('data-share-t'), url: a.getAttribute('data-share-link') }).catch(function () {}); } catch (x) {} return; }
      if (openSvc(a.getAttribute('data-sp'))) e.preventDefault();
    });
    if (navigator.share) Object.keys(SV).forEach(function (k) { $$('[data-share-link]', SV[k]).forEach(function (b) { b.hidden = false; }); });
    window.GTN_sp = function (full) { var id = full.split('/')[0]; if (!SV[id]) return false; if (!MULTI && AT[id].view) show(AT[id].view.getAttribute('data-view')); openSvc(full); return true; };
    window.GTN_svc = { ids: Object.keys(SV), node: function (id) { return SV[String(id).split('/')[0]]; }, open: openSvc };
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
    var here = CL && Object.keys(SV).filter(function (k) { return (location.pathname + '/').indexOf(addrOf(k) + '/') === 0; })[0];
    if (ONE && here) window.addEventListener('popstate', function () { if (!(dlg && dlg.hasAttribute('open')) && location.pathname.indexOf(addrOf(ONE)) === 0) openSvc(ONE + location.pathname.slice(addrOf(ONE).length)); });
    if (here) openSvc(here + location.pathname.slice(addrOf(here).length), CL.p);   /* the page was opened at the card's own address */
    else if (CL && SV[h.split('/')[0]]) openSvc(h, CL.p);
    else if (SV[h.split('/')[0]]) window.GTN_sp(h);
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
