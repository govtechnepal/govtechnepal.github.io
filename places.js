/* GovTech Nepal, "Offices and map": the map from the country to a ward, places in the page's search, and today's ward of an old address.
   Everything is worked out on the reader's own device from files of this site (assets/map/): a district's file is fetched when the district is
   opened, the old addresses when one is looked for. Nothing that is typed or chosen here is sent. */
(function () {
  'use strict';
  var HOME = ((document.currentScript || {}).src || '').replace(/places\.js.*$/, '');   /* taken now: the address can move to an office's own before the files are asked for */
  if (window.GTN_ui) start(); else document.addEventListener('DOMContentLoaded', start);   /* home.js runs after this file, before that event */
  function start() {
    var U = window.GTN_ui, root = document.querySelector('[data-pl]'); if (!U || !root) return;
    var el = U.el, icon = U.icon, num = U.num, C = U.C, L = U.L, W = JSON.parse(root.getAttribute('data-words')), AT = HOME + 'assets/map/', V = '?v=' + root.getAttribute('data-v');
    var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
    var fig = $('[data-pl-fig]', root), svg = $('svg', fig), side = $('[data-pl-side]', root), bar = $('[data-pl-bar]', root), NS = 'http://www.w3.org/2000/svg', Z = 100;
    var still = function () { return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches; };
    var fill = function (t, o) { return String(t).replace(/\{(\w)\}/g, function (m, k) { return o[k]; }); };
    var full = svg.getAttribute('viewBox').split(' ').map(Number), files = {}, at = { p: -1, d: '', l: '', w: 0 }, box = null, run = 0;
    var dts = $$('.dt', svg), dOf = {}; dts.forEach(function (p) { dOf[p.getAttribute('data-d')] = p; p.removeAttribute('tabindex'); var t = $('title', p); if (t) p.removeChild(t); });
    var pvOf = function (p) { return +/pv(\d)/.exec(p.getAttribute('class'))[1] - 1; };

    /* ------------------------------------------------------------ files */
    function get(name) {   /* one fetch for each file; a failed one can be tried again */
      if (!files[name]) files[name] = fetch(AT + name + '.json' + V).then(function (r) { if (!r.ok) throw 0; return r.json(); }).catch(function (e) { delete files[name]; throw e; });
      return files[name];
    }
    function sorry(where, again) {
      where.textContent = ''; where.appendChild(el('p', 'pl-care', W.fail)); var b = U.btn('btn line sm', null, W.again); b.addEventListener('click', again); where.appendChild(b);
    }
    var STOP = L ? '\u0964 ' : '. ', PLACES = null; function places() { return get('places').then(function (p) { PLACES = p; return p; }); }

    /* ------------------------------------------------------------ names */
    function lname(id) {   /* "Kirtipur Municipality", without the district that the directory writes behind it */
      var x = U.data().byId[id]; return x ? U.names(x)[0].split(',')[0].replace(/\s*(नगर|गाउँ) कार्यपालिकाको कार्यालय.*$/, '').trim() : id;
    }
    function shortName(id) { return lname(id).replace(/\s*(उप-?महा|महा)?नगरपालिका$|\s*(गाउँ+पालिका|गाउंपालिका|गाँउपालिका)$/, '').replace(/\s+(Rural Municipality|Sub-?Metropolitan City|Metropolitan City|Metropolitan|Municipality|Ga(un?|a)n?palika|Nagarpalika|Upamahanagarpalika)\b.*$/i, '').trim(); }
    function dname(s) { var d = U.data().dBySlug[s]; return d ? d[1 + L] : s; }
    function ward(n) { return fill(W.ward, { n: num(n) }); }
    function here(l, w) { return lname(l) + (w ? ', ' + ward(w) : '') + ', ' + dname(PLACES[l][0]); }

    /* ------------------------------------------------------------ the picture */
    function mk(tag, a, parent) { var n = document.createElementNS(NS, tag); Object.keys(a).forEach(function (k) { n.setAttribute(k, a[k]); }); if (parent) parent.appendChild(n); return n; }
    var gBase = mk('g', { 'class': 'pl-base' }); dts.forEach(function (p) { gBase.appendChild(p); }); svg.textContent = ''; svg.appendChild(gBase);
    var gD = mk('g', { 'class': 'pl-dist', transform: 'scale(' + 1 / Z + ')' }, svg), gT = mk('g', { 'class': 'pl-names', 'aria-hidden': 'true' }, svg);
    svg.setAttribute('preserveAspectRatio', 'xMidYMid meet');
    function fit(b, pad) {   /* a box of the map, widened to the shape of the frame */
      var w = b[2] - b[0], h = b[3] - b[1], fw = fig.clientWidth || 600, fh = fig.clientHeight || 360, r = fw / fh, k = 1 + 2 * pad;
      w = Math.max(w * k, h * k * r, .6); h = w / r;
      return [(b[0] + b[2]) / 2 - w / 2, (b[1] + b[3]) / 2 - h / 2, w, h];
    }
    function look(to, done) {
      var from = box || to, t0 = 0, me = ++run; box = to;
      function set(v) { svg.setAttribute('viewBox', v.map(function (x) { return +x.toFixed(3); }).join(' ')); }
      gT.textContent = '';
      if (still() || from === to || !window.requestAnimationFrame || document.hidden) { set(to); done(); return; }
      requestAnimationFrame(function go(t) {
        if (me !== run) return; t0 = t0 || t; var k = Math.min(1, (t - t0) / 420), q = 1 - Math.pow(1 - k, 3);
        set(from.map(function (a, i) { return a + (to[i] - a) * q; })); if (k < 1) requestAnimationFrame(go); else done();
      });
    }
    /* names on the map: the widest places first, and none over another; a name that does not fit stays in the list beside the map */
    function write(list, px, must) {
      gT.textContent = ''; var u = box[2] / (fig.clientWidth || 600), done = [];   /* u: map units in one pixel */
      list.slice().sort(function (a, b) { return b.r - a.r; }).forEach(function (n) {
        var len = n.t.replace(/[\u093A-\u094F\u0900-\u0903\u200B-\u200D]/g, '').length, w = len * px * (L ? .66 : .56) + 6, h = px * 1.35;
        var x = must ? Math.max(box[0] / u + w / 2, Math.min((box[0] + box[2]) / u - w / 2, n.x / u)) : n.x / u;   /* a province's name stays inside the frame */
        var b = [x - w / 2, n.y / u - h / 2, x + w / 2, n.y / u + h / 2];
        if (!must && w > n.r / u * 3.1 + 10) return;
        if (done.some(function (o) { return b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]; })) return;
        done.push(b); mk('text', { x: (x * u).toFixed(3), y: (n.y + px * .34 * u).toFixed(3), 'font-size': (px * u).toFixed(4), 'stroke-width': (3 * u).toFixed(4) }, gT).textContent = n.t;
      });
    }
    var PV = [[882, 455], [668, 491], [657, 386], [490, 294], [348, 351], [303, 135], [108, 190]];
    function boxOf(paths) {
      var b = [1e9, 1e9, -1e9, -1e9];
      paths.forEach(function (p) { (p.getAttribute('d').match(/-?[\d.]+,-?[\d.]+/g) || []).forEach(function (s) { var q = s.split(','), x = +q[0], y = +q[1]; if (x < b[0]) b[0] = x; if (y < b[1]) b[1] = y; if (x > b[2]) b[2] = x; if (y > b[3]) b[3] = y; }); });
      return b;
    }
    function scaled(b) { return b.map(function (v) { return v / Z; }); }
    var drawn = '';
    function paint() {   /* draws the state `at` */
      var lev = at.l ? 3 : at.d ? 2 : at.p >= 0 ? 1 : 0; root.setAttribute('data-lev', lev);
      dts.forEach(function (p) { p.classList.toggle('off', lev === 1 && pvOf(p) !== at.p); });
      if (lev < 2) {
        gD.textContent = ''; drawn = '';
        var mine = dts.filter(function (p) { return lev === 0 || pvOf(p) === at.p; });
        look(fit(lev ? boxOf(mine) : [0, 0, full[2], full[3]], lev ? .05 : .01), function () {
          if (lev) write(mine.map(function (p) { return { t: p.getAttribute('data-name'), x: +p.getAttribute('data-cx'), y: +p.getAttribute('data-cy'), r: Math.sqrt(Math.max(1, area(p)) / 3.14) }; }), 12.5);
          else {
            var small = fig.clientWidth < 480, pv = function (short) { write(PV.map(function (q, i) { return { t: short ? U.pvName(i).replace(/ (प्रदेश|Province)$/, '') : U.pvName(i), x: q[0], y: q[1], r: 60 - i }; }), small ? Math.min(12, fig.clientWidth / 27) : 14, true); };
            pv(small); if (!small && gT.childNodes.length < PV.length) pv(true);   /* all seven names, or the short ones */
          }
        });
        return Promise.resolve();
      }
      var d = at.d, me = JSON.stringify(at);
      return get(d).then(function (f) {
        if (JSON.stringify(at) !== me) return;
        if (drawn !== d) {
          gD.textContent = ''; drawn = d; mk('path', { 'class': 'pl-out', d: f.o }, gD);
          f.l.forEach(function (l, i) { mk('path', { 'class': 'lv' + i % 3, d: l[1], 'data-l': l[0] }, gD); });
        }
        $$('[data-w]', gD).forEach(function (p) { gD.removeChild(p); });
        var one = at.l && f.l.filter(function (l) { return l[0] === at.l; })[0];
        $$('[data-l]', gD).forEach(function (p) { var on = p.getAttribute('data-l') === at.l; p.classList.toggle('off', !!one && !on); p.classList.toggle('open', !!one && on); });
        if (one) one[7].forEach(function (w, i) { mk('path', { 'class': 'w' + i % 3 + (at.w === i + 1 ? ' on' : ''), d: w[0], 'data-w': i + 1 }, gD); });
        var on = $('.on', gD); if (on) gD.appendChild(on);
        look(fit(scaled(one ? one[5] : f.b), one ? .06 : .04), function () {
          if (one) write(one[7].map(function (w, i) { return { t: num(i + 1), x: w[1] / Z, y: w[2] / Z, r: w[3] / Z }; }), 13);
          else write(f.l.map(function (l) { return { t: shortName(l[0]), x: l[2] / Z, y: l[3] / Z, r: l[4] / Z }; }), 12.5);
        });
        return one;
      });
    }
    var AREA = {};
    function area(p) { var k = p.getAttribute('data-d'); if (!AREA[k]) { var s = 0; p.getAttribute('d').split('Z').forEach(function (r) { var q = (r.match(/-?[\d.]+,-?[\d.]+/g) || []).map(function (x) { return x.split(',').map(Number); }), a = 0; q.forEach(function (v, i) { var n = q[(i + 1) % q.length]; a += v[0] * n[1] - n[0] * v[1]; }); s += Math.abs(a / 2); }); AREA[k] = s; } return AREA[k]; }

    /* ------------------------------------------------------------ the words beside the map */
    function crumbs() {
      bar.textContent = ''; var c = [[C.pl_nepal, { p: -1 }]], D = U.data();
      if (at.p >= 0) c.push([U.pvName(at.p), { p: at.p }]);
      if (at.d) c.push([dname(at.d), { d: at.d }]);
      if (at.l) c.push([shortName(at.l), { l: at.l }]);
      if (at.w) c.push([ward(at.w), null]);
      if (c.length > 1) { var b = U.btn('pl-back', 'arrow', W.back); b.addEventListener('click', function () { go(c[c.length - 2][1], 1); }); bar.appendChild(b); }
      var n = el('nav', 'pl-cr'); c.forEach(function (x, i) { if (i) n.appendChild(el('span', 'sep', '/')); if (i === c.length - 1) { n.appendChild(el('b', '', x[0])); return; } var a = el('button', '', x[0]); a.type = 'button'; a.addEventListener('click', function () { go(x[1], 1); }); n.appendChild(a); });
      bar.appendChild(n); try { n.scrollLeft = 1e4; } catch (e) {}
      return D;
    }
    function head(t, sub) { var h = el('h2', 'pl-h', t); h.tabIndex = -1; side.appendChild(h); if (sub) side.appendChild(el('p', 'pl-sub', sub)); }
    function tools() { var p = el('p', 'pl-t'); [].slice.call(arguments).forEach(function (b) { if (b) p.appendChild(b); }); side.appendChild(p); return p; }
    function share() { var b = U.btn('btn line sm', 'link', W.copy); b.addEventListener('click', function () { U.copyText((U.T.share || location.origin + '/') + url(at).replace(/^.*?(?=websites)/, ''), b); }); return b; }
    function tile(t, sub, key, val, to) {
      var b = el('button', 'dc'); b.type = 'button'; b.appendChild(el('b', '', t)); if (sub) b.appendChild(el('small', '', sub));
      b.addEventListener('click', function () { go(to, 1); });
      ['mouseenter', 'focus'].forEach(function (e) { b.addEventListener(e, function () { lit(key, val, true); }); }); ['mouseleave', 'blur'].forEach(function (e) { b.addEventListener(e, function () { lit(key, val, false); }); });
      b.setAttribute('data-for', val); return b;
    }
    function lit(key, val, on) { $$('[data-' + key + '="' + val + '"]', svg).forEach(function (p) { p.classList.toggle('hot', on); }); var t = $('[data-for="' + val + '"]', side); if (t) t.classList.toggle('hot', on); }
    var count = function (n, a, b) { return fill(n === 1 ? a : b, { n: num(n) }); };
    function tell(one) {
      var D = crumbs(), g = el('div', 'dg'); side.textContent = '';
      if (at.p < 0) {
        head($('[data-pl-tap]') ? '' : root.getAttribute('data-tap'));
        var row = el('div', 'pk-row art');
        D.pv.forEach(function (p, i) {
          var b = el('button', 'pk'); b.type = 'button'; b.appendChild(U.land(i)); b.appendChild(el('span', 'pk-n', U.pvName(i))); b.addEventListener('click', function () { go({ p: i }, 1); });
          b.addEventListener('mouseenter', function () { root.setAttribute('data-hl', 'pv' + (i + 1)); }); b.addEventListener('mouseleave', function () { root.removeAttribute('data-hl'); }); row.appendChild(b);
        });
        side.appendChild(row); return;
      }
      if (!at.d) {
        var ds = D.dist.filter(function (d) { return d[3] === at.p; }).sort(function (a, b) { return a[1 + L] < b[1 + L] ? -1 : 1; }), po = D.offices.filter(function (x) { return x.c === 'province' && x.pi === at.p; }).length;
        head(U.pvName(at.p), count(ds.length, C.pl_d1, C.pl_dN) + STOP + C.pl_pick_d);
        ds.forEach(function (d) { g.appendChild(tile(d[1 + L], '', 'd', d[0], { d: d[0] })); }); side.appendChild(g);
        var b1 = U.btn('btn line sm', 'federal', fill(W.all_p, { n: num(po) })); b1.addEventListener('click', function () { U.openProvince(at.p); }); tools(b1); return;
      }
      if (!at.l) {
        var ls = Object.keys(PLACES).filter(function (l) { return PLACES[l][0] === at.d; }).sort(function (a, b) { return shortName(a) < shortName(b) ? -1 : 1; }), n = D.offices.filter(function (x) { return x.d === at.d; }).length;
        head(dname(at.d), count(ls.length, C.pl_l1, C.pl_lN) + STOP + W.pick_l);
        var b2 = U.btn('btn primary sm', 'federal', fill(W.all_d, { n: num(n) })); b2.addEventListener('click', function () { U.openDistrict(at.d); }); tools(b2, share());
        ls.forEach(function (l) { g.appendChild(tile(shortName(l), fill(W.wards, { n: num(PLACES[l][1]) }), 'l', l, { l: l })); }); side.appendChild(g); return;
      }
      if (!at.w) {
        head(lname(at.l), dname(at.d) + ', ' + U.pvName(at.p));
        var x = D.byId[at.l]; if (x) { var c = el('div', 'pr-list pl-card'); c.appendChild(U.rowBtn(x, true)); side.appendChild(c); }
        side.appendChild(el('h3', 'pl-h3', W.pick_w));
        var r = el('div', 'pl-ws'); for (var i = 1; i <= PLACES[at.l][1]; i++) (function (i) {
          var b = el('button', '', num(i)); b.type = 'button'; b.setAttribute('aria-label', ward(i)); b.setAttribute('data-for', i); b.addEventListener('click', function () { go({ l: at.l, w: i }, 1); });
          b.addEventListener('mouseenter', function () { lit('w', i, true); }); b.addEventListener('mouseleave', function () { lit('w', i, false); }); r.appendChild(b);
        })(i);
        side.appendChild(r); if (one && one[6]) side.appendChild(el('p', 'pl-care', at.d === 'darchula' && one[6] > 20 ? W.byans : /susta/.test(at.l) ? W.susta : W.free));
        tools(share()); return;
      }
      head(ward(at.w), here(at.l));
      var cb = U.btn('btn primary sm', 'card', W.card), cp = U.btn('btn line sm', 'copy', W.copy_a), li = at.l, wi = at.w;
      cb.addEventListener('click', function () { U.openCard(li); }); cp.addEventListener('click', function () { U.copyText(here(li, wi) + ', ' + U.pvName(at.p), cp); }); tools(cb, cp, share());
      var was = el('div', 'pl-was'); side.appendChild(was); was.appendChild(el('h3', 'pl-h3', W.was)); was.appendChild(el('p', 'pl-sub', W.wait));
      (function fetchOld() {
        olds().then(function (O) {
          if (at.l !== li || at.w !== wi) return; was.removeChild(was.lastChild);
          var ul = el('ul', 'pl-list'); O.forEach(function (u) {
            if (u.y === 1) return; var w = []; u.w.forEach(function (t, k) { if (t.some(function (q) { return q[0] === li && q[1] === wi; })) w.push(k + 1); }); if (!w.length) return;
            var l = el('li'), b = el('button', '', u.t); b.type = 'button'; b.addEventListener('click', function () { openOld(u, w.length === 1 ? w[0] : 0, true); }); l.appendChild(b); l.appendChild(el('small', '', u.kind + ', ' + fill(W.was_w, { n: runs(w) }))); ul.appendChild(l);
          });
          was.appendChild(ul.firstChild ? ul : el('p', 'pl-sub', W.was_no));
        }).catch(function () { sorry(was, function () { was.textContent = ''; was.appendChild(el('p', 'pl-sub', W.wait)); fetchOld(); }); });
      })();
    }
    function runs(w) { var o = []; w.forEach(function (x) { var l = o[o.length - 1]; if (l && l[1] === x - 1) l[1] = x; else o.push([x, x]); }); return o.map(function (r) { return num(r[0]) + (r[1] > r[0] ? '\u2013' + num(r[1]) : ''); }).join(', '); }

    /* ------------------------------------------------------------ going from place to place; each has an address */
    function url(s) { var b = (U.CL ? U.CL.b : '') + 'websites' + (U.CL ? '' : '.html'), q = s.l ? 'l=' + s.l + (s.w ? '&w=' + s.w : '') : s.d ? 'd=' + s.d : s.p >= 0 ? 'p=' + U.pvSlug(s.p) : ''; return b + (q ? '?' + q : ''); }
    function read() {
      var q = new URLSearchParams(location.search), D = U.data(), s = { p: -1, d: '', l: '', w: 0 }, l = q.get('l'), d = q.get('d');
      if (l && PLACES[l]) { s.l = l; var w = +q.get('w'); s.w = w >= 1 && w <= PLACES[l][1] ? Math.floor(w) : 0; } else if (d && D.dBySlug[d]) s.d = d; else D.pv.forEach(function (x, i) { if (U.pvSlug(i) === q.get('p')) s.p = i; });
      return s;
    }
    function go(to, how) {   /* how 1: by the reader's hand, so the address moves and the words get the focus; 2: from the search or an old address, the map comes into view */
      var D = U.data(), s = { p: to.p === undefined ? -1 : to.p, d: to.d || '', l: to.l || '', w: to.w || 0 };
      if (s.l) s.d = PLACES[s.l][0]; if (s.d) s.p = D.dBySlug[s.d][3];
      at = s; if (how) try { if (url(s) !== location.pathname + location.search) history.pushState({ gtnPl: 1 }, '', url(s)); } catch (e) {}
      if (how === 2) try { root.scrollIntoView({ block: 'start', behavior: still() ? 'auto' : 'smooth' }); } catch (e) {}
      tell(); if (how) { var h = $('.pl-h', side); if (h) try { h.focus({ preventScroll: true }); } catch (e) {} }
      return paint().then(function (one) { if (one && one[6] && !s.w && at === s) tell(one); }).catch(function () { if (at === s) sorry(side, function () { go(to, how); }); });
    }
    window.addEventListener('popstate', function (e) { if (e.state && e.state.gtnDlg || !U.data() || !PLACES) return; var s = read(); if (url(s) !== url(at)) go(s); });
    function target(e) { var p = e.target.closest ? e.target.closest('path') : null; return p && svg.contains(p) ? p : null; }
    svg.addEventListener('click', function (e) {
      var p = target(e); if (!p || !PLACES) return;
      if (p.hasAttribute('data-w')) go({ l: at.l, w: +p.getAttribute('data-w') }, 1); else if (p.hasAttribute('data-l')) go({ l: p.getAttribute('data-l') }, 1);
      else if (p.hasAttribute('data-d')) { if (at.p >= 0 && pvOf(p) === at.p) go({ d: p.getAttribute('data-d') }, 1); else go({ p: pvOf(p) }, 1); }
    });
    ['mouseover', 'mouseout'].forEach(function (ev) { svg.addEventListener(ev, function (e) {
      var p = target(e), on = ev === 'mouseover'; if (!p) return;
      if (at.p < 0) { if (on) root.setAttribute('data-hl', 'pv' + (pvOf(p) + 1)); else root.removeAttribute('data-hl'); return; }
      ['w', 'l', 'd'].some(function (k) { var v = p.getAttribute('data-' + k); if (v) lit(k, v, on); return !!v; });
    }); });
    var rs = 0; window.addEventListener('resize', function () { clearTimeout(rs); rs = setTimeout(function () { if (PLACES && U.data()) { box = null; paint(); } }, 180); });

    /* ------------------------------------------------------------ old addresses */
    var OLD = null, oldR = $('[data-pl-old]'), sd = $('[data-pl-d]'), su = $('[data-pl-u]'), sw = $('[data-pl-w]'), now = $('[data-pl-now]');
    function olds() {
      if (OLD) return Promise.resolve(OLD);
      return Promise.all([get('old'), places()]).then(function (r) {
        var o = r[0], read1 = function (s, base) {
          var out = []; s.split(',').forEach(function (part) {
            var m = /^(.*?)(?:\*(\d+))?$/.exec(part), t = m[1] ? m[1].split('+').map(function (x) { var q = x.split('.'); return [o.l[+q[0]], +q[1]]; }) : [];
            for (var i = 0; i < +(m[2] || 1); i++) out.push(t);
          }); return out;
        };
        OLD = o.u.map(function (u, i) {
          var nap = u[3] & 1, d = o.d[u[0]];
          return { i: i, d: u[0], dn: d[1 + L], ds: d[0], en: u[1], ne: u[2], t: L ? u[2] || u[1] : u[1], kind: nap ? W.nap : W.vdc, y: u[3] >> 1 === 2 ? 1 : u[3] >> 1 === 1 ? 2 : 0, w: read1(u[4]), a: u[5] ? read1(u[5]) : [], q: U.norm(u[1] + ' ' + u[2] + ' ' + d[1] + ' ' + d[2]), qn: U.norm(u[1] + ' ' + u[2]) };
        });
        OLD.changed = o.c || []; return OLD;
      });
    }
    function opt(s, t, v) { var o = el('option', '', t); o.value = v; s.appendChild(o); }
    function fillU(ds) {
      su.textContent = ''; opt(su, W.pick0, ''); var xs = OLD.filter(function (u) { return u.ds === ds; }), seen = {}; xs.forEach(function (u) { var k = u.t + u.kind; seen[k] = (seen[k] || 0) + 1; });
      xs.sort(function (a, b) { return a.t < b.t ? -1 : 1; }).forEach(function (u) { opt(su, u.t + (u.kind === W.nap ? ' ' + W.nap : '') + (seen[u.t + u.kind] > 1 && u.y ? ' (' + (u.y === 1 ? W.y1 : W.y2) + ')' : ''), u.i); });
      su.disabled = false; sw.textContent = ''; sw.disabled = true; now.hidden = true;
    }
    function fillW(u) { sw.textContent = ''; opt(sw, W.pick0, ''); u.w.forEach(function (t, i) { opt(sw, num(i + 1), i + 1); }); sw.disabled = false; now.hidden = true; }
    function openOld(u, w, move) {
      olds().then(function () {
        sd.value = u.ds; fillU(u.ds); su.value = u.i; fillW(u); if (w && w <= u.w.length) { sw.value = w; answer(); }
        if (move) { try { oldR.scrollIntoView({ block: 'center', behavior: still() ? 'auto' : 'smooth' }); } catch (e) {} try { (w ? now : sw).focus({ preventScroll: true }); } catch (e) {} }
      });
    }
    function answer() {
      var u = OLD[+su.value], k = +sw.value, t = u.w[k - 1] || [], a = (u.a[k - 1] || []); now.textContent = ''; now.hidden = false; now.tabIndex = -1;
      now.appendChild(el('p', 'pl-k', u.t + ' ' + u.kind + ', ' + fill(W.was_w, { n: num(k) }) + ' \u2192 ' + W.today));
      if (!t.length) now.appendChild(el('p', 'pl-ans', W.none));
      t.forEach(function (q) {
        var r = el('div', 'pl-r'); r.appendChild(el('p', 'pl-ans', here(q[0], q[1]))); var p = el('p', 'pl-t');
        if (!q[1]) r.appendChild(el('p', 'pl-care', W.gone));
        var m = U.btn('btn primary sm', 'province', W.on_map); m.addEventListener('click', function () { go({ l: q[0], w: q[1] }, 2); }); p.appendChild(m);
        var c = U.btn('btn line sm', 'copy', W.copy_a); c.addEventListener('click', function () { U.copyText(here(q[0], q[1]), c); }); p.appendChild(c); r.appendChild(p); now.appendChild(r);
      });
      if (t.length > 1) now.appendChild(el('p', 'pl-care', W.two));
      if (a.length) now.appendChild(el('p', 'pl-care', fill(W.alt, { t: a.map(function (q) { return here(q[0], q[1]); }).join('; ') })));
      if (t.some(function (q) { return OLD.changed.indexOf(q[0]) >= 0; })) now.appendChild(el('p', 'pl-care', W.changed));
      now.appendChild(el('p', 'pl-src', W.care));
    }
    if (sd) {
      W.pick0 = sd.options[0].textContent;
      sd.addEventListener('change', function () { if (!sd.value) { su.disabled = sw.disabled = true; now.hidden = true; return; } var v = sd.value; olds().then(function () { if (sd.value === v) fillU(v); }).catch(function () { now.hidden = false; sorry(now, function () { now.hidden = true; sd.dispatchEvent(new Event('change')); }); }); });
      su.addEventListener('change', function () { if (su.value) fillW(OLD[+su.value]); else { sw.disabled = true; now.hidden = true; } });
      sw.addEventListener('change', function () { if (sw.value) answer(); else now.hidden = true; });
    }

    /* ------------------------------------------------------------ the page's search: places first, then the offices (home.js filters those) */
    var q = $('.pl-top [data-filter]') || $('[data-filter]'), page = root.closest('[data-view]') || document.body, hits = $('[data-pl-hits]'), miss = $('[data-miss]'), line = $('[data-fline]'), first = null, turn = 0;
    var KIND = /^(ward|wada|no\.?|number|vdc|gabisa|gavisa|sabik|old|वडा|नं\.?|न\.?|नम्बर|गाविस|गा\.वि\.स\.?|साविक)$/;
    function find() {
      var text = q.value.trim(), me = ++turn; if (!text) { hits.hidden = true; hits.textContent = ''; first = null; page.classList.remove('pl-exact'); return; }
      U.withData(function (D) { places().then(function () {
        if (me !== turn) return;
        var toks = U.tokens(U.ascii(text).replace(/[-,\/]+/g, ' ')).filter(function (t) { return !KIND.test(t); }), wn = 0; if (toks.length > 1 && /^\d{1,2}$/.test(toks[toks.length - 1])) wn = +toks.pop();
        if (!toks.length || toks.join('').length < 2) { show([], []); return; }
        function where(M) {
          var out = [], key = toks.join(' '), rank = function (a) { a = U.norm(a); return a === key ? 0 : a.indexOf(key) === 0 ? 1 : 2; };
          if (!wn) D.pv.forEach(function (p, i) { if (M(U.norm(p[1] + ' ' + p[2]), toks)) out.push([rank(p[1 + L]), 0, p[1 + L], C.s_prov, { p: i }]); });
          if (!wn) D.dist.forEach(function (d) { if (M(U.norm(d[1] + ' ' + d[2]), toks)) out.push([Math.min(rank(d[1]), rank(d[2])), 1, d[1 + L], C.s_dist + ', ' + U.pvName(d[3]), { d: d[0] }]); });
          Object.keys(PLACES).forEach(function (l) {
            var x = D.byId[l]; if (!x || (wn && wn > PLACES[l][1])) return; var a = x.n[0].split(',')[0], b = x.n[1].split(',')[0];
            if (M(U.norm(x.n[0] + ' ' + x.n[1] + ' ' + dname(x.d)), toks) && (M(U.norm(a + ' ' + b), [toks[0]]) || toks.length > 1 && M(U.norm(a + ' ' + b), [toks[1]]))) out.push([Math.min(rank(a), rank(b)), 2, lname(l) + (wn ? ', ' + ward(wn) : ''), dname(PLACES[l][0]), { l: l, w: wn }]);
          });
          return out.sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
        }
        var here1 = where(U.hit), exact = here1.length > 0; if (exact) show(here1, [], wn, true);
        olds().then(function (O) {
          if (me !== turn) return; var key = toks.join(' ');
          function got(M) { return O.filter(function (u) { return (!wn || wn <= u.w.length) && M(u.q, toks) && toks.some(function (t) { return M(u.qn, [t]); }); }); }
          var g = got(U.hit); exact = exact || g.length > 0; if (!exact) { here1 = where(U.hitz); g = got(U.hitz); }   /* near spellings only where nothing is written that way */
          g.sort(function (a, b) { var r = function (u) { return U.norm(u.en).indexOf(key) === 0 || (u.ne && u.ne.indexOf(key) === 0) ? 0 : 1; }; return r(a) - r(b) || (a.t < b.t ? -1 : 1); }); show(here1, g, wn, exact);
        }).catch(function () { if (me === turn && !exact) show(where(U.hitz), [], wn); });
      }).catch(function () {}); });
    }
    function show(ps, os, wn, exact) {
      hits.textContent = ''; first = null; page.classList.toggle('pl-exact', !!exact);
      function group(t, list) { if (!list.length) return; hits.appendChild(el('h2', 'pl-g', t)); var d = el('div', 'pl-hl'); list.forEach(function (x) { d.appendChild(x); }); hits.appendChild(d); }
      function hit1(ic, t, sub, f) { var b = el('button', 'pl-hit'); b.type = 'button'; var i = el('span', 'ico sm'); i.appendChild(icon(ic)); b.appendChild(i); var s = el('span'); s.appendChild(el('b', '', t)); s.appendChild(el('small', '', sub)); b.appendChild(s); b.addEventListener('click', f); if (!first) first = f; return b; }
      function leave() { q.value = ''; q.dispatchEvent(new Event('input', { bubbles: true })); q.blur(); }
      group(W.places, ps.slice(0, 6).map(function (p) { return hit1(p[1] === 2 ? 'local' : p[1] ? 'district' : 'province', p[2], p[3], function () { leave(); go(p[4], 2); }); }));
      group(W.olds, os.slice(0, 6).map(function (u) { return hit1('clock', u.t + (wn ? ', ' + fill(W.was_w, { n: num(wn) }) : ''), fill(W.old_sub, { k: u.kind, d: u.dn }) + (u.y === 1 ? ' (' + W.y1 + ')' : ''), function () { leave(); openOld(u, wn || 0, true); }); }));
      if (os.length > 6) hits.appendChild(el('p', 'pl-sub', fill(W.more_o, { n: num(os.length - 6) })));
      hits.hidden = !hits.firstChild; if (!hits.hidden && miss && !miss.hidden) { miss.hidden = true; if (line) line.hidden = true; }
    }
    if (q && hits) {
      q.addEventListener('input', find); q.addEventListener('keydown', function (e) { if (e.key === 'Enter' && first) { e.preventDefault(); first(); } });
      if (q.value) find();
    }

    /* ------------------------------------------------------------ start */
    root.setAttribute('data-tap', ($('.pl-h', side) || {}).textContent || '');
    root.classList.add('ready'); box = fit([0, 0, full[2], full[3]], .01); svg.setAttribute('viewBox', box.join(' '));
    U.withData(function () { places().then(function () { go(read()); }).catch(function () { sorry(side, function () { location.reload(); }); }); });
    window.GTN_pl = { at: function () { return at; }, go: go, old: olds };
  }
})();
