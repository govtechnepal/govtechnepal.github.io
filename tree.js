/* The government as a chart you step through: a ministry, its departments, the district on the map, the offices there. Lines stand only
   where the data has the relation. The same offices stand in the page as plain lists: they show without scripts, or when the data does not
   open. ?of=<ministry> (on /structure), ?under=<department>, ?jilla=<district> and ?pradesh=<province> open the page at a choice. */
(function () {
  var NE = document.documentElement.lang === 'ne', BASE = NE ? '/ne/' : '/', K = NE ? 1 : 0;
  var T = function (e, n) { return NE ? n : e; };
  var num = function (n) { n = String(n).replace(/\B(?=(\d{3})+$)/g, ','); return NE ? n.replace(/\d/g, function (x) { return '०१२३४५६७८९'[x]; }) : n; };
  var calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  function el(t, c, s) { var x = document.createElement(t); if (c) x.className = c; if (s != null) x.textContent = s; return x; }
  function add(p) { for (var i = 1; i < arguments.length; i++) if (arguments[i]) p.appendChild(arguments[i]); return p; }
  var got = {}, get = function (u) { return got[u] || (got[u] = fetch(u).then(function (r) { if (!r.ok) throw r.status; return r.json(); })); };
  var W = { m: ['ministry', 'ministries', 'मन्त्रालय'], d: ['department', 'departments', 'विभाग'], o: ['office', 'offices', 'कार्यालय'], b: ['body', 'bodies', 'निकाय'], a: ['mission abroad', 'missions abroad', 'विदेशस्थित नियोग'] };
  var many = function (n, k) { return num(n) + ' ' + (NE ? W[k][2] : W[k][n === 1 ? 0 : 1]); };
  var parts = function (c, all) { if (c.m) c = { m: c.m }; var off = all - (c.m || 0) - (c.d || 0) - (c.b || 0) - (c.a || 0); return [[c.m, 'm'], [c.d, 'd'], [off, 'o'], [c.a, 'a'], [c.b, 'b']].filter(function (x) { return x[0] > 0; }).slice(0, 2).map(function (x) { return many(x[0], x[1]); }).join(', '); };
  var short = function (n) { return NE ? n.replace(/ मन्त्रालय$/, '') : n.replace(/^Ministry of (the )?/, ''); };
  var wide = function () { return innerWidth >= 900; };

  function boot() { [].forEach.call(document.querySelectorAll('[data-ch]'), function (h) { get(h.dataset.index).then(function (x) { start(h, x); }).catch(plain); }); }
  function plain(e) { if (window.console) console.warn(e); document.documentElement.classList.remove('ch-js'); }

  function start(host, IX) {
    var fixed = host.getAttribute('data-ch'), Q = new URLSearchParams(location.search);
    var S = { grp: 'f', top: fixed || '', at: [], pv: '', d: '', all: false };
    var tops = {}, data = null, nodes = {}, kids = {};
    IX.top.forEach(function (x) { tops[x[0]] = x; });
    var dn = function (d) { return IX.d[d][K]; }, pn = function (p) { return IX.pv.filter(function (x) { return x[0] === p; })[0][1 + K]; };
    if (fixed) headUp();
    if (Q.get('of') && tops[Q.get('of')]) S.top = Q.get('of');
    var home = host.getAttribute('data-at') ? host.getAttribute('data-at').split('.') : [];
    S.d = IX.d[Q.get('jilla')] ? Q.get('jilla') : ''; if (S.d) S.pv = IX.d[S.d][2]; else if (IX.pv.some(function (p) { return p[0] === Q.get('pradesh'); })) S.pv = Q.get('pradesh');
    if (S.top) S.grp = tops[S.top][1];
    open().then(function () { S.at = home.filter(function (i) { return nodes[i]; }); if (data && Q.get('under')) S.at = [],  Q.get('under').split('.').forEach(function (i) { if (nodes[i]) S.at.push(i); }); draw(); }).catch(plain);

    function headUp() { // contact details go below the chart, the name and the buttons stay on top
      var done = function () {
        var art = document.querySelector('.oc-page'), acts = art && art.querySelector('.oc-acts'); if (!acts) return false;
        var more = el('article', 'oc oc-page ch-more'), h = el('h2', '', T('Contact details', 'सम्पर्क विवरण')), inn = el('div', 'oc-in');
        add(more, h, inn); var n = acts.nextSibling; if (n && n.classList && n.classList.contains('oc-wn')) n = n.nextSibling; while (n) { var z = n.nextSibling; inn.appendChild(n); n = z; }
        host.after(more); art.classList.add('ch-head'); return true;
      };
      if (!done()) { var mo = new MutationObserver(function () { if (done()) mo.disconnect(); }); mo.observe(document.getElementById('main'), { childList: true, subtree: true }); }
    }
    function open() {
      nodes = {}; kids = {}; data = null;
      if (!S.top) return Promise.resolve();
      return get('/assets/tree/' + tops[S.top][6]).then(function (f) {
        data = f;
        f.o.forEach(function (r) { var o = { i: r[7] || r[0], page: r[0], n: tops[S.top][1] === 'p' ? r[1 + K].replace(/ \([^()]* प्रदेश\)$|, [A-Z]\w+ Province$/, '') : r[1 + K], k: r[3], d: r[4], up: r[5] || f.i, w: r[6] }; nodes[o.i] = o; (kids[o.up] = kids[o.up] || []).push(o); });
        nodes[f.i] = { i: f.i, page: f.i, n: f.n[K], k: 'm', top: 1 };
      });
    }
    function below(i) { var out = []; (kids[i] || []).forEach(function (o) { out.push(o); out = out.concat(below(o.i)); }); return out; }
    var cur = function () { return S.at[S.at.length - 1] || S.top; };
    var leaves = function (i) { return below(i).filter(function (o) { return o.d && !kids[o.i] && o.k !== 'b'; }); };
    var branch = function (i) { return (kids[i] || []).filter(function (o) { return o.k === 'm' || o.k === 'd' || o.k === 'o' && kids[o.i]; }).sort(function (a, b) { return below(b.i).length - below(a.i).length || !a.page - !b.page; }); };

    function keep() {
      var u = new URL(location.href), s = u.searchParams; ['of', 'under', 'jilla', 'pradesh'].forEach(function (k) { s.delete(k); });
      if (S.top && !fixed) s.set('of', S.top); if (S.at.join('.') !== home.join('.')) s.set('under', S.at.join('.')); if (S.d) s.set('jilla', S.d); else if (S.pv && S.top) s.set('pradesh', S.pv);
      history.replaceState(history.state, '', u.pathname + u.search);
    }
    function go(ch, focus) { for (var k in ch) S[k] = ch[k]; keep(); draw(focus); }

    /* ---- pieces ---- */
    function node(o, cls, back, label) { // a chosen step: its name, its card, and a way to choose again
      var b = el('div', 'ch-node ' + cls), a = el(o.page ? 'button' : 'span', 'ch-nm');
      add(a, el('b', '', o.n), label === 0 ? null : el('small', '', o.top ? parts(tops[S.top][5], tops[S.top][4]) : many(below(o.i).length, 'o'))); if (o.page) { a.type = 'button'; a.onclick = function () { pop(o, a); }; }
      b.appendChild(a);
      if (back) { var c = el('button', 'ch-re', T('Change', 'फेर्नुहोस्')); c.type = 'button'; c.setAttribute('aria-label', T('Change ', 'फेर्नुहोस्: ') + o.n); c.onclick = back; b.appendChild(c); }
      return b;
    }
    function tile(o, small, fn, shut) {
      var open = fn || o.page || o.w, b = el(o.w && !o.page && !fn ? 'a' : open ? 'button' : 'span', 'ch-c' + (o.page ? '' : ' off'));
      if (b.tagName === 'A') { b.href = o.w; b.rel = 'noopener'; } else if (b.tagName === 'BUTTON') { b.type = 'button'; b.onclick = fn || function () { if (shut) shut(function () { pop(o, null); }); else pop(o, b); }; }
      b.setAttribute('data-i', o.i); add(b, el('b', '', o.n)); if (!o.page && o.w && !fn) small = small || T('its website', 'आफ्नै वेबसाइट');
      if (small) b.appendChild(el('small', '', small)); return b;
    }
    function rows(cards) { // cards hanging on one trunk: pairs on a phone, one row or even rows on a computer
      var n = cards.length, c, i, box = el('div', 'ch-rows');
      if (!wide()) c = 2; else if (n <= 7) c = n; else { c = 6; [6, 4].some(function (k) { if (n % k === 0 || n % k >= k / 2) { c = k; return true; } }); }
      for (i = 0; i < n; i += c) { var part = cards.slice(i, i + c), r = el('div', 'ch-row' + (i + c >= n ? ' ch-end' : '') + (part.length === 1 ? ' ch-solo' : '')); r.style.setProperty('--n', part.length); part.forEach(function (x) { r.appendChild(x); }); box.appendChild(r); }
      if (wide()) box.classList.add('w'); return box;
    }
    function line(c) { return el('i', 'ch-ln ' + (c || '')); }
    function list(xs, small, shut) { var g = el('div', 'ch-g'); xs.forEach(function (o) { g.appendChild(tile(o, small ? small(o) : '', null, shut)); }); if (xs.length % 2) g.classList.add('odd'); return g; }

    /* ---- the map: a province first, then the district ---- */
    function map(count, title) {
      var box = el('div', 'ch-map'), hd = el('div', 'ch-mh'), hold = el('div', 'ch-sv'), sel = el('select');
      sel.setAttribute('aria-label', T('Pick a district', 'जिल्ला छान्नुहोस्')); add(sel, new Option(T('Pick a district', 'जिल्ला छान्नुहोस्'), ''));
      var pvs = {}; Object.keys(count).forEach(function (d) { var p = IX.d[d][2]; pvs[p] = (pvs[p] || 0) + count[d]; });
      var one = Object.keys(pvs).length === 1 && S.grp === 'p' ? Object.keys(pvs)[0] : '';
      IX.pv.forEach(function (p) { if (one && p[0] !== one) return; var g = el('optgroup'); g.label = p[1 + K]; Object.keys(IX.d).filter(function (d) { return IX.d[d][2] === p[0]; }).sort(function (a, b) { return dn(a).localeCompare(dn(b), NE ? 'ne' : 'en'); }).forEach(function (d) { g.appendChild(new Option(dn(d), d)); }); sel.appendChild(g); });
      sel.value = S.d; sel.onchange = function () { go({ d: sel.value, pv: sel.value ? IX.d[sel.value][2] : '' }, 1); };
      add(hd, el('p', 'ch-t', title), sel); add(box, hd, hold);
      get(host.dataset.map).then(function (m) {
        var X = 'http://www.w3.org/2000/svg', svg = document.createElementNS(X, 'svg'), P = {}, max = 1; svg.setAttribute('viewBox', '0 0 ' + m.w + ' ' + m.h); svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', title);
        Object.keys(count).forEach(function (d) { max = Math.max(max, count[d]); });
        m.d.forEach(function (x) { var p = document.createElementNS(X, 'path'); p.setAttribute('d', x[1]); p.setAttribute('data-d', x[0]); var c = count[x[0]] || 0; if (c) p.setAttribute('class', c >= max / 2 && max > 2 ? 'h2' : 'h1'); svg.appendChild(p); P[x[0]] = p; });
        var lab = el('div', 'ch-lb'), back = el('button', 'ch-all', T('All Nepal', 'पूरै नेपाल')); back.type = 'button'; add(hold, svg, lab, back);
        var bb = {}; Object.keys(P).forEach(function (d) { bb[d] = P[d].getBBox(); });
        var full = [0, 0, m.w, m.h], vb = full.slice(), area = function (p) { var a = 1e9, b = 1e9, c = 0, e = 0; Object.keys(bb).forEach(function (d) { if (IX.d[d][2] !== p) return; var z = bb[d]; a = Math.min(a, z.x); b = Math.min(b, z.y); c = Math.max(c, z.x + z.width); e = Math.max(e, z.y + z.height); }); return [a, b, c - a, e - b]; };
        function to(p) { var z = area(p), r = hold.clientWidth / hold.clientHeight, w = Math.max(z[2] * 1.08, z[3] * 1.1 * r), h = w / r; return [z[0] + z[2] / 2 - w / 2, z[1] + z[3] / 2 - h / 2, w, h]; }
        function names() {
          lab.textContent = ''; var used = [], W0 = hold.clientWidth, H0 = hold.clientHeight, put = function (x, y, t, c, cls, fn) {
            var s = el('button', cls); s.type = 'button'; s.tabIndex = -1; add(s, el('span', '', t), c ? el('b', '', num(c)) : null); s.onclick = fn; lab.appendChild(s);
            var w = s.offsetWidth, h = s.offsetHeight, cx = (x - vb[0]) / vb[2] * W0, cy = (y - vb[1]) / vb[3] * H0, m = cls.indexOf('pv') < 0 ? [[0, 0], [0, -8], [0, 8], [-9, 0], [9, 0], [-9, -8], [9, 8], [9, -8], [-9, 8]] : [[0, 0]];
            var ok = m.some(function (z) {
              var X = Math.min(W0 - w / 2 + 4, Math.max(w / 2 - 4, cx + z[0])), Y = cy + z[1], a = [X - w / 2, Y - h / 2, X + w / 2, Y + h / 2];
              if (used.some(function (u) { return a[0] < u[2] - 1 && a[2] > u[0] + 1 && a[1] < u[3] - 4 && a[3] > u[1] + 4; })) return false;
              used.push(a); s.style.left = X + 'px'; s.style.top = Y + 'px'; return true;
            });
            if (!ok) s.remove();
          };
          if (!S.pv && !one) IX.pv.forEach(function (p) { var x = 0, y = 0, w = 0; Object.keys(bb).forEach(function (d) { if (IX.d[d][2] !== p[0]) return; var z = bb[d], a = z.width * z.height; x += (z.x + z.width / 2) * a; y += (z.y + z.height / 2) * a; w += a; }); put(x / w, y / w, p[1 + K].replace(/ प्रदेश$| Province$/, ''), pvs[p[0]] || 0, 'pv', function () { zoom(p[0]); }); });
          else Object.keys(bb).filter(function (d) { return IX.d[d][2] === (S.pv || one); }).sort(function (a, b) { return (b === S.d) - (a === S.d) || (count[b] || 0) - (count[a] || 0); }).forEach(function (d) { var z = bb[d]; put(z.x + z.width / 2, z.y + z.height / 2, dn(d).replace(/ \(.*/, ''), 0, d === S.d ? 'on' : count[d] ? 'has' : '', function () { pick(d); }); });
        }
        function paint() { Object.keys(P).forEach(function (d) { P[d].classList.toggle('dim', !!(S.pv || one) && IX.d[d][2] !== (S.pv || one)); P[d].classList.toggle('on', d === S.d); }); back.hidden = !S.pv || !!one; hold.classList.toggle('near', !!(S.pv || one)); }
        function view(v, now) { var a = vb.slice(), t0 = 0; lab.textContent = ''; if (now || calm) { vb = v; svg.setAttribute('viewBox', vb.join(' ')); names(); return; }
          requestAnimationFrame(function f(t) { t0 = t0 || t; var k = Math.min(1, (t - t0) / 380), e = 1 - Math.pow(1 - k, 3); vb = a.map(function (x, i) { return x + (v[i] - x) * e; }); svg.setAttribute('viewBox', vb.join(' ')); if (k < 1) requestAnimationFrame(f); else names(); }); }
        function zoom(p) { S.pv = p; S.d = ''; paint(); view(to(p)); sel.value = ''; keep(); }
        function pick(d) { go({ d: d, pv: IX.d[d][2] }, 1); }
        back.onclick = function () { S.pv = ''; S.d = ''; paint(); view(full); sel.value = ''; keep(); };
        svg.addEventListener('click', function (e) { var d = e.target.getAttribute('data-d'); if (!d) return; if ((S.pv || one) === IX.d[d][2]) pick(d); else if (!one) zoom(IX.d[d][2]); });
        paint(); view(S.pv || one ? to(S.pv || one) : full, 1);
        if (document.fonts) document.fonts.ready.then(names);
      });
      return box;
    }
    var countOf = function (xs) { var c = {}; xs.forEach(function (o) { c[o.d] = (c[o.d] || 0) + 1; }); return c; };

    /* the offices in the chosen district, under the department each belongs to */
    function here(root) {
      var box = el('div', 'ch-here'), xs = leaves(root).filter(function (o) { return o.d === S.d; }), ids = {}, by = {}, order = [];
      xs.forEach(function (o) { ids[o.i] = 1; (by[o.up] = by[o.up] || (order.push(o.up), [])).push(o); });
      var more = []; below(root).concat([nodes[root]]).forEach(function (p) { ((data.s[p.i] || {})[S.d] || []).forEach(function (i) { if (!ids[i] && nodes[i]) { ids[i] = 1; more.push(nodes[i]); } }); });
      var h = el('div', 'ch-node red'); add(h, add(el('span', 'ch-nm'), el('b', '', dn(S.d)), el('small', '', xs.length ? many(xs.length, 'o') : '')));
      var x = el('button', 'ch-re', T('Change', 'फेर्नुहोस्')); x.type = 'button'; x.onclick = function () { go({ d: '' }); }; h.appendChild(x); box.appendChild(h);
      if (!xs.length) box.appendChild(el('p', 'ch-no', T('The official lists show no such office in ' + dn(S.d) + '.', dn(S.d) + 'मा यस निकायको कार्यालय सूचीमा छैन।')));
      if (xs.length) {
        var tree = el('div', 'ch-tree');
        order.sort(function (a, b) { return (a === root) - (b === root); }).forEach(function (u) { // one branch for each office above them
          var br = el('div', 'ch-br' + (u === root ? ' own' : '')); if (u !== root) { var a = tile(nodes[u], '', branch(root).some(function (o) { return o.i === u; }) ? function () { go({ at: S.at.concat(u) }, 1); } : null); a.classList.add('up'); br.appendChild(a); }
          var g = el('div', 'ch-lf'); by[u].forEach(function (o) { g.appendChild(tile(o, '')); }); br.appendChild(g); tree.appendChild(br);
        });
        box.appendChild(tree);
      }
      if (more.length) add(box, el('p', 'ch-t2', xs.length ? T('Also covers part of ' + dn(S.d), dn(S.d) + 'को केही भाग हेर्ने अर्को कार्यालय') : T('Covers ' + dn(S.d), dn(S.d) + ' हेर्ने कार्यालय')), list(more, function (o) { return dn(o.d) + T('', 'मा छ'); }));
      return box;
    }

    /* ---- step one on /structure ---- */
    function first() {
      var box = el('div', 'ch-first'), tabs = el('div', 'ch-tabs'), G = [['f', T('Federal', 'संघ'), 0], ['p', T('Provinces', 'प्रदेश'), 0], ['i', T('Independent', 'स्वतन्त्र निकाय'), 0]];
      G.forEach(function (g) { var b = el('button', '', g[1] + ' '); b.type = 'button'; b.setAttribute('aria-pressed', String(S.grp === g[0])); b.appendChild(el('small', '', num(IX.top.filter(function (x) { return x[1] === g[0]; }).length))); b.onclick = function () { go({ grp: g[0] }); }; tabs.appendChild(b); });
      var xs = IX.top.filter(function (x) { return x[1] === S.grp; }), val = function (x) { return x[4]; };
      var max = Math.max.apply(null, xs.map(val).concat(1)), g = el('div', 'ch-top');
      xs.sort(function (a, b) { return val(b) - val(a); });
      xs.forEach(function (x) {
        var n = x[2 + K], b = el('button', 'ch-m'); b.type = 'button'; b.setAttribute('aria-label', n);
        add(b, el('b', '', S.grp === 'p' ? n : short(n)), el('span', 'ch-q', parts(x[5], x[4]))); var bar = el('i', 'ch-bar'); bar.style.setProperty('--w', Math.max(2, val(x) / max * 100) + '%'); b.appendChild(bar);
        if (short(n).length > 44) b.classList.add('long');
        b.onclick = function () { S.top = x[0]; S.at = []; S.d = S.pv = ''; open().then(function () { go({}, 1); }).catch(plain); }; g.appendChild(b);
      });
      add(box, tabs, g); return box;
    }

    function draw(focus) {
      var fr = el('div', 'ch-f');
      steps(fr);
      host.textContent = ''; host.appendChild(fr);
      if (focus) { var tgt = fr.querySelector('.ch-node.red') || fr.querySelector('.ch-node:last-of-type') || fr, r = tgt.getBoundingClientRect(); if (r.top < 70 || r.top > innerHeight * .6) scrollTo({ top: scrollY + (S.d ? r.top - innerHeight * .42 : host.getBoundingClientRect().top - 84), behavior: calm ? 'auto' : 'smooth' }); }
    }
    function steps(fr) {
      if (!S.top) { fr.appendChild(first()); return; }
      var spine = el('div', 'ch-sp'); fr.appendChild(spine);
      spine.appendChild(node(nodes[S.top], 'top', fixed ? null : function () { go({ top: '', at: [], d: '', pv: '' }, 1); }));
      S.at.forEach(function (i, k) { add(spine, line(), node(nodes[i], 'dep', function () { go({ at: S.at.slice(0, k), d: '', pv: '' }, 1); })); });
      var c = cur(), br = branch(c), rest = (kids[c] || []).filter(function (o) { return br.indexOf(o) < 0; }), bodies = rest.filter(function (o) { return o.k === 'b'; }), mis = rest.filter(function (o) { return o.k === 'a'; }), lv = leaves(c), plain = rest.filter(function (o) { return o.k === 'o' && (!o.d || lv.length < 9 && br.length); });
      var cards = br.map(function (o) { var n = below(o.i).length; return tile(o, n ? many(n, 'o') : '', kids[o.i] ? function () { go({ at: S.at.concat(o.i), d: '', pv: '' }, 1); } : null); });
      if (bodies.length && br.length) { var o = el('button', 'ch-c ch-mo'); o.type = 'button'; add(o, el('b', '', T('Funds, boards and companies', 'कोष, बोर्ड र कम्पनी')), el('small', '', many(bodies.length, 'b'))); o.onclick = function () { sheet(nodes[c].n + ': ' + T('funds, boards and companies', 'कोष, बोर्ड र कम्पनी'), bodies, o); }; cards.push(o); }
      if (mis.length && br.length) { var o2 = el('button', 'ch-c ch-mo'); o2.type = 'button'; mis.sort(function (a, b) { return a.n.localeCompare(b.n, NE ? 'ne' : 'en'); }); add(o2, el('b', '', T('Embassies and missions', 'दूतावास र नियोग')), el('small', '', many(mis.length, 'a'))); o2.onclick = function () { sheet(T('Embassies, consulates and permanent missions', 'दूतावास, महावाणिज्य दूतावास र स्थायी नियोग'), mis, o2); }; cards.push(o2); }
      if (cards.length && !(S.d && !wide())) add(fr, line('mid'), rows(cards));
      else if (bodies.length && !br.length) add(fr, line('mid'), list(bodies));
      if (mis.length && !br.length) add(fr, line('mid'), list(mis));
      if (lv.length > 8) {
        var two = el('div', 'ch-two' + (S.d ? ' on' : '')); if (!br.length || S.d && !wide()) fr.appendChild(line('mid'));
        add(two, map(countOf(lv), br.length ? T('Its offices by district', 'जिल्लाका कार्यालय') : T('In which district?', 'कुन जिल्लामा?')));
        if (S.d) add(two, here(c)); else if (wide()) add(two, sum(c, lv)); fr.appendChild(two);
      } else if (lv.length && !br.length) add(fr, line('mid'), list(lv, function (o) { return dn(o.d); }));
      if (plain.length && !S.d) add(fr, el('p', 'ch-t2', T('Other offices', 'अन्य कार्यालय')), list(plain));
    }
    function sum(c, lv) { // beside the map before a district is chosen: the provinces with their numbers
      var b = el('div', 'ch-sum'), p = {}; lv.forEach(function (o) { var k = IX.d[o.d][2]; p[k] = (p[k] || 0) + 1; }); var max = Math.max.apply(null, Object.keys(p).map(function (k) { return p[k]; }));
      b.appendChild(el('p', 'ch-t', T(many(lv.length, 'o') + ' in the districts', 'जिल्लाका ' + many(lv.length, 'o'))));
      IX.pv.forEach(function (x) { if (!p[x[0]]) return; var r = el('div', 'ch-r'), i = el('i', 'ch-bar'); i.style.setProperty('--w', p[x[0]] / max * 100 + '%'); add(r, el('span', '', x[1 + K]), i, el('b', '', num(p[x[0]]))); b.appendChild(r); });
      return b;
    }

    /* ---- pop-up cards ---- */
    var shutNow = null; addEventListener('popstate', function () { if (shutNow) shutNow(true); });
    function dialog(title, from, addr) {
      var d = el('dialog', 'dlg ch-dlg'), bar = el('div', 'dlg-bar'), x = el('button', 'dlg-x', '×'), body = el('div', 'dlg-body'); x.type = 'button'; x.setAttribute('aria-label', T('Close', 'बन्द गर्नुहोस्'));
      add(bar, add(el('p', 'dlg-crumbs'), el('span', 'cur', title)), x); add(d, bar, body); document.body.appendChild(d); body.tabIndex = -1;
      shutNow = function (back) { shutNow = null; d.close(); d.remove(); document.body.classList.remove('dlg-on'); if (from && from.isConnected) from.focus({ preventScroll: true }); if (!back) history.back(); };
      var shut = function () { if (shutNow) shutNow(); };
      x.onclick = shut; d.addEventListener('cancel', function (e) { e.preventDefault(); shut(); }); d.addEventListener('click', function (e) { if (e.target === d) shut(); });
      history.pushState({ ch: 1 }, '', addr || location.href); d.showModal(); document.body.classList.add('dlg-on'); body.focus({ preventScroll: true }); return body;
    }
    function way2(o) { var w = [], i = o.i; while (nodes[i] && nodes[i].up) { i = nodes[i].up; w.unshift(nodes[i].n); } return w.join(' › '); }
    function pop(o, from) {
      if (!o.page) return; var u = BASE + 'o/' + o.page, b = dialog(way2(o) || T('Office', 'कार्यालय'), from, u);
      fetch(u).then(function (r) { if (!r.ok) throw r.status; return r.text(); }).then(function (t) {
        var s = new DOMParser().parseFromString(t, 'text/html').querySelector('.oc-static'); if (!s) throw 0;
        var h = s.querySelector('h1'); if (h) { var z = el('h2', 'dlg-h'); z.innerHTML = h.innerHTML; h.replaceWith(z); }
        var art = add(el('article', 'oc'), document.importNode(s, true)), a = el('a', 'btn primary', T('Open its page', 'पूरा पृष्ठ खोल्नुहोस्')); a.href = u; add(b, art, add(el('p', 'ch-pg'), a));
      }).catch(function () { location.replace(u); });
    }
    function sheet(title, xs, from) { dialog(title, from).appendChild(list(xs, null, function (then) { addEventListener('popstate', function () { setTimeout(then); }, { once: true }); shutNow(); })); }
    host.chart = { go: go };
    var w0 = wide(); addEventListener('resize', function () { if (wide() !== w0) { w0 = wide(); draw(); } });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
