/* The offices under an office: pick a district or a province, on a list or on the map. The offices stand in the page as plain lists;
   this shows the ones asked for. ?jilla=<district> or ?pradesh=<province> in the address opens the page at that choice. */
(function () {
  var NE = document.documentElement.lang === 'ne', BASE = NE ? '/ne/' : '/';
  var num = function (n) { return NE ? String(n).replace(/\d/g, function (x) { return '०१२३४५६७८९'[x]; }) : String(n); };
  var el = function (t, c, s) { var x = document.createElement(t); if (c) x.className = c; if (s != null) x.textContent = s; return x; };
  var maps = {};
  function get(u) { return maps[u] || (maps[u] = fetch(u).then(function (r) { if (!r.ok) throw r.status; return r.json(); })); }
  function boot() {
    var go = document.querySelector('[data-tr-go]'), sec = document.querySelector('[data-tr]');
    if (go && sec) { go.hidden = false; go.onclick = function () { sec.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); }; }
    if (go) { // beside the card's own buttons, once the page's script has drawn them
      var put = function () { var a = document.querySelector('.oc-page .oc-acts'); if (!a) return false; go.className = 'btn line'; a.appendChild(go); return true; };
      if (!put() && window.MutationObserver) { var mo = new MutationObserver(function () { if (put()) mo.disconnect(); }); mo.observe(document.getElementById('main'), { childList: true, subtree: true }); setTimeout(function () { mo.disconnect(); }, 15000); }
    }
    [].forEach.call(document.querySelectorAll('.tr-pick'), pick);
  }
  function pick(box) {
    var sec = box.closest('.tr'), out = box.nextElementSibling, sel = box.querySelector('[data-d-sel]'), tiles = [].slice.call(box.querySelectorAll('button[data-pv]'));
    var names = {}, prov = {}, has = {}, svg = null, serves = {}, note = null;
    box.getAttribute('data-has').split(' ').forEach(function (d) { has[d] = 1; });
    [].forEach.call(sel.querySelectorAll('optgroup'), function (g) { [].forEach.call(g.children, function (o) { names[o.value] = o.textContent; prov[o.value] = g.getAttribute('data-pv'); }); });
    var S = sec.querySelector('[data-tr-s]'); if (S && !box.dataset.src) serves = JSON.parse(S.textContent);
    // the offices: from the lists in the page, or from the ministry's file
    var load = box.dataset.src ? null : Promise.resolve([].map.call(sec.querySelectorAll('.tr-all li'), function (li) {
      var a = li.querySelector('a'); return { i: li.dataset.i || '', w: a && !li.dataset.i ? a.href : '', d: li.dataset.d, p: li.closest('[data-pv]').getAttribute('data-pv'), n: li.querySelector('b').textContent };
    }));
    function offices() {
      return load || (load = get(box.dataset.src).then(function (f) {
        serves = f.s || {};
        return f.o.map(function (r) { return { i: r[0], n: r[NE ? 2 : 1], d: r[3], p: r[4], u: r[5] ? f.p[r[5]][NE ? 1 : 0] : '', w: r[6] }; });
      }, function (e) { load = null; throw e; }));
    }
    function card(o, d) {
      var li = el('li'), a = el(o.i || o.w ? 'a' : 'span', o.i ? 'tr-c' : 'tr-c off'); if (o.i) a.href = BASE + 'o/' + o.i; else if (o.w) { a.href = o.w; a.rel = 'noopener'; }
      a.appendChild(el('b', '', o.n));
      var s = [];
      if (o.u) s.push(o.u);
      if (d !== o.d && names[o.d]) s.push(d ? (NE ? names[o.d] + 'मा छ' : 'in ' + names[o.d]) : names[o.d]);
      if (!o.i && o.w) s.push(NE ? 'आफ्नै वेबसाइट' : 'its website');
      if (s.length) a.appendChild(el('small', '', s.join(', ')));
      li.appendChild(a); return li;
    }
    function show(kind, key, move) {
      tiles.forEach(function (b) { b.setAttribute('aria-pressed', String(kind === 'p' && b.getAttribute('data-pv') === key)); });
      sel.value = kind === 'd' ? key : '';
      if (svg) [].forEach.call(svg.querySelectorAll('path'), function (p) { var d = p.getAttribute('data-d'); p.classList.toggle('on', kind === 'd' && d === key); p.classList.toggle('in', kind === 'p' && !!has[d] && prov[d] === key); });
      var u = new URL(location.href); u.searchParams.delete('jilla'); u.searchParams.delete('pradesh'); if (key) u.searchParams.set(kind === 'd' ? 'jilla' : 'pradesh', key);
      history.replaceState(history.state, '', u.pathname + u.search);
      out.hidden = !key; if (!key) return;
      offices().then(function (all) {
        out.textContent = '';
        var own, more = [], place = kind === 'd' ? names[key] : tiles.filter(function (b) { return b.getAttribute('data-pv') === key; })[0].querySelector('b').textContent;
        if (kind === 'p') own = all.filter(function (o) { return o.p === key; });
        else {
          own = all.filter(function (o) { return o.d === key; });
          var ids = {}; own.forEach(function (o) { if (o.i) ids[o.i] = 1; });
          more = (serves[key] || []).filter(function (i) { return !ids[i]; }).map(function (i) { return all.filter(function (o) { return o.i === i; })[0]; }).filter(Boolean);
        }
        if (own.length || !more.length) {
          var h = el('h3', '', place + ' '); h.appendChild(el('small', '', num(own.length) + (NE ? ' कार्यालय' : own.length === 1 ? ' office' : ' offices'))); out.appendChild(h);
          if (!own.length) out.appendChild(el('p', '', NE ? place + 'मा यस निकायको कार्यालय सूचीमा छैन।' : 'The official lists show no such office in ' + place + '.'));
        }
        if (own.length) { var ul = el('ul', 'tr-k'); own.forEach(function (o) { ul.appendChild(card(o, kind === 'd' ? key : '')); }); out.appendChild(ul); }
        if (more.length) {
          out.appendChild(el('h3', '', own.length ? (NE ? place + 'को केही भाग हेर्ने अर्को कार्यालय' : 'Also covers part of ' + place) : (NE ? place + ' हेर्ने कार्यालय' : 'Covers ' + place)));
          var u2 = el('ul', 'tr-k'); more.forEach(function (o) { u2.appendChild(card(o, key)); }); out.appendChild(u2);
        }
        if (move) { var r = out.getBoundingClientRect(); if (r.top > innerHeight - 140 || r.top < 0) out.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); }
      }).catch(function (e) { if (window.console) console.warn(e); out.textContent = ''; out.appendChild(el('p', '', NE ? 'सूची खुलेन। इन्टरनेट जाँचेर फेरि छान्नुहोस्।' : 'The list did not open. Check the connection and pick again.')); });
    }
    sel.onchange = function () { show('d', sel.value, 1); };
    tiles.forEach(function (b) { b.onclick = function () { var on = b.getAttribute('aria-pressed') === 'true'; show('p', on ? '' : b.getAttribute('data-pv'), 1); }; });
    box.hidden = false; sec.classList.add('tr-on');
    var q = new URLSearchParams(location.search), d0 = q.get('jilla'), p0 = q.get('pradesh');
    if (names[d0]) show('d', d0); else if (p0 && tiles.some(function (b) { return b.getAttribute('data-pv') === p0 && !b.disabled; })) show('p', p0);
    // the map comes when the picker comes near the screen
    var hold = box.querySelector('[data-tr-map]');
    function draw() {
      get(box.dataset.map).then(function (m) {
        var X = 'http://www.w3.org/2000/svg', one; one = box.hasAttribute('data-one'); svg = document.createElementNS(X, 'svg');
        svg.setAttribute('viewBox', '0 0 ' + m.w + ' ' + m.h); svg.setAttribute('role', 'img'); svg.setAttribute('aria-label', NE ? 'नेपालको नक्सा, जिल्लाअनुसार' : 'Map of Nepal by district');
        m.d.forEach(function (x) { var p = document.createElementNS(X, 'path'); p.setAttribute('d', x[1]); p.setAttribute('data-d', x[0]); if (has[x[0]]) p.setAttribute('class', 'has'); if (!one || prov[x[0]]) svg.appendChild(p); });
        note = el('p'); var rest = function () { note.textContent = ''; note.appendChild(el('i')); note.appendChild(document.createTextNode(NE ? 'कार्यालय भएका जिल्ला' : 'Districts with an office')); };
        rest(); hold.appendChild(svg); hold.appendChild(note);
        if (one) { var bb = svg.getBBox(); svg.setAttribute('viewBox', [bb.x - 6, bb.y - 6, bb.width + 12, bb.height + 12].join(' ')); svg.classList.add('one'); svg.setAttribute('aria-label', NE ? 'प्रदेशको नक्सा, जिल्लाअनुसार' : 'Map of the province by district'); }
        svg.addEventListener('click', function (e) { var d = e.target.getAttribute('data-d'); if (d) show('d', d, 1); });
        svg.addEventListener('mouseover', function (e) { var d = e.target.getAttribute('data-d'); if (d) note.textContent = names[d] || ''; });
        svg.addEventListener('mouseleave', rest);
        var on = sel.value, pv = tiles.filter(function (b) { return b.getAttribute('aria-pressed') === 'true'; })[0];
        if (on || pv) [].forEach.call(svg.querySelectorAll('path'), function (p) { var d = p.getAttribute('data-d'); p.classList.toggle('on', d === on); p.classList.toggle('in', !!pv && !!has[d] && prov[d] === pv.getAttribute('data-pv')); });
      }, function () { hold.hidden = true; });
    }
    if ('IntersectionObserver' in window) { var io = new IntersectionObserver(function (e) { if (e[0].isIntersecting) { io.disconnect(); draw(); } }, { rootMargin: '300px' }); io.observe(hold); } else draw();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})();
