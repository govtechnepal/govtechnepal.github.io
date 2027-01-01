/* GovTech Nepal: anonymous counts. Written into count.js by src/home/build.py from data/count.json, only when an address is set there.
   Sends one word at a time: which service, form, system or office was opened, which button of a service was pressed, or which words were searched. No cookies, no
   ids, no visitor's address sent on purpose, and nothing at all when the browser asks not to be tracked.
   It only watches: the site does not wait for it, and works the same without it. The browser extension does not take this file. */
(function () {
  'use strict';
  var TO = 'https://govtech-count.nirajbhusal.workers.dev', CF = '1cc5f1c6fa814dcaace43443a2f9b4cf', d = document, n = navigator, HOST = 'govtechnepal.com';
  if (location.hostname !== HOST || n.globalPrivacyControl || n.doNotTrack === '1' || window.doNotTrack === '1' || n.webdriver || !window.fetch) return;
  var KIND = { services: 's', forms: 'f', systems: 'y', o: 'o' }, seen = {};

  /* Cloudflare gives a fixed number of answers a day. When the counter has had its part it says stop, and this browser asks no more until the
     next day there (00:00 UTC). Only that date is kept on the device, and only on such a day. After any failure this page asks no more either. */
  var OFF = 'gtn-count-off', off = 0, left = 30;   /* left: at most so many counts from one page */
  function day() { return new Date().toISOString().slice(0, 10); }
  function stopped() { if (off) return true; try { var x = localStorage.getItem(OFF); if (x && x !== day()) localStorage.removeItem(OFF); return x === day(); } catch (e) { return false; } }
  function stop(today) { off = 1; if (today) try { localStorage.setItem(OFF, day()); } catch (e) {} }

  function send(k, v, z, p) {   /* z: the search found nothing. p: the first press on this service since it was opened */
    if (stopped() || left < 1) return;
    var id = k + ' ' + v; if (seen[id]) return; seen[id] = 1; left--;   /* once for each page that is opened */
    try { fetch(TO + '/c', { method: 'POST', body: JSON.stringify(z ? { k: k, v: v, z: 1 } : p ? { k: k, v: v, p: 1 } : { k: k, v: v }), keepalive: true, credentials: 'omit', referrerPolicy: 'no-referrer' }).then(function (r) { if (!r.ok) stop(r.status === 429); }, function () { stop(); }); } catch (e) {}
  }

  /* what is open now: the page's own address, or a card's, which the site puts in the address bar */
  function look() {
    var p = location.pathname.replace(/^\/ne(?=\/|$)/, '').replace(/\.html$/, ''), m = /^\/(services|forms|systems|o)\/([a-z0-9][a-z0-9-]{1,59})(?:\/|$)/.exec(p);
    if (m) send(KIND[m[1]], m[2]); else if (/^\/postal\/?$/.test(p) || d.querySelector('dialog[open] #dx-postal')) send('s', 'postal');
    if ((m && m[1] === 'o') || /^\/structure\/?$/.test(p)) {   /* a ministry or department chosen on the chart (tree.js): the office opened, as before */
      var q = new URLSearchParams(location.search), u = (q.get('under') || q.get('of') || '').split('.').pop();
      if (/^(?!x-)[a-z0-9][a-z0-9-]{1,59}$/.test(u)) send('o', u);
    }
  }
  function later() { setTimeout(look, 400); }
  look();
  d.addEventListener('click', later, true);
  d.addEventListener('keydown', function (e) { if (e.key === 'Enter') later(); }, true);

  /* what is pressed on a service: which of its buttons, by a fixed name, and whether anything was pressed since it was opened here.
     Openings less openings with a press are those left without one, so nobody has to be watched leaving. Known only to this open page. */
  function name(a) {
    var t = a.getAttribute('data-sp'), h = a.getAttribute('href') || '', o = a.closest('.op-p'), m;
    if (t) return 'kind-' + t.split('/')[1];
    if (/^tel:/.test(h)) return 'phone';
    if ((m = /\/forms\/([a-z0-9-]+)/.exec(h)) && !/^http/.test(h)) return 'form-' + m[1];
    if (a.closest('.svc-src')) return 'source';
    if (a.closest('.svc-go')) return 'open' + (o ? '-' + o.getAttribute('data-o') : '');
    if (/^https?:\/\/edlvrs\./.test(h)) return 'province';   /* never which one */
    return /^http/.test(h) ? 'link-' + a.pathname.replace(/\/$/, '').split('/').pop().replace(/\.\w+$/, '').replace(/%../g, '') : 'other';
  }
  function press(e) {
    var a = e.button < 2 && e.target && e.target.closest ? e.target.closest('a,button') : null, n = a && a.closest('.sp[id^="svc-"]');
    if (!n) return;
    var id = n.id.slice(4), w = name(a).toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40).replace(/-$/, '');
    send('s', id);   /* the opening first, if it has not gone yet */
    if (seen['s ' + id]) { send('b', id + '.' + w, 0, !seen['p ' + id]); seen['p ' + id] = 1; }
  }
  d.addEventListener('click', press, true);
  d.addEventListener('auxclick', press, true);

  /* the words of a search, when it has settled. Numbers, emails and addresses are not sent; postal codes are not either */
  function words(t) {
    t = String(t || '').trim().toLowerCase(); if (t.normalize) t = t.normalize('NFC');
    if (t.length < 3 || t.length > 40 || /@|:\/\/|www\.|\.(com|np|org|net)\b/.test(t) || (t.match(/[0-9\u0966-\u096f]/g) || []).length > 2 || t.split(/\s+/).length > 6) return '';
    return t.replace(/\s+/g, ' ');
  }
  function found(i) {   /* the home page's search says when nothing matched; the other boxes only filter a list */
    var pop = i.id === 'q' && d.getElementById('s-pop'); if (!pop || pop.hidden) return true;
    return !(pop.querySelector('.s-none') || (pop.querySelector('.s-fz') && !pop.querySelector('.s-line')));
  }
  function asked(i) { var w = words(i.value); if (w) send('q', w, !found(i)); }
  var wait = 0, box = null;
  function settle() { clearTimeout(wait); if (box) { var b = box; box = null; asked(b); } }
  d.addEventListener('input', function (e) {
    var i = e.target; if (!i || i.type !== 'search' || i.id === 'pch-q' || !i.closest('main') || i.closest('dialog,.pc')) return;
    if (/^(postal|forms|websites)$/.test(d.body.getAttribute('data-page'))) return;   /* those three pages say that nothing typed is sent */
    box = i; clearTimeout(wait); wait = setTimeout(settle, 4000);
  }, true);
  d.addEventListener('submit', settle, true);
  d.addEventListener('click', function (e) { if (box && e.target.closest && e.target.closest('a,button')) settle(); }, true);

  /* the most used services first, on the home page: quietly, before the reader gets there, and never while they look at it */
  function first() {
    var row = d.querySelector('#services-home .sv-row'); if (!row || stopped()) return;
    fetch(TO + '/top', { credentials: 'omit', referrerPolicy: 'no-referrer' }).then(function (r) { if (!r.ok) stop(r.status === 429); return r.ok ? r.json() : null; }).then(function (j) {
      if (j && j.stop) stop(true);
      var o = j && j.order, b = row.getBoundingClientRect(); if (!o || !o.length || (b.top < window.innerHeight && b.bottom > 0) || row.contains(d.activeElement)) return;
      var more = d.getElementById('sv-other'), had = [].slice.call(row.children), room = had.length, by = {};
      had.concat(more ? [].slice.call(more.content.children) : []).forEach(function (a) { by[a.getAttribute('href').replace(/[?#].*$/, '').split('/').pop()] = a; });
      var now = o.filter(function (id) { return by[id]; }).map(function (id) { return by[id]; });
      had.forEach(function (a) { if (now.indexOf(a) < 0) now.push(a); });
      now = now.slice(0, room);
      had.forEach(function (a) { if (now.indexOf(a) < 0) row.removeChild(a); });
      now.forEach(function (a) { row.appendChild(a); });
      void row.offsetWidth; row.scrollLeft = 0;   /* on a phone the row would stay at the tile that was first before */
    }).catch(function () { stop(); });
  }
  if (window.requestIdleCallback) requestIdleCallback(first, { timeout: 1500 }); else setTimeout(first, 300);

  /* Cloudflare Web Analytics: how many visits, which pages, from which site and country. No cookies */
  if (CF) { var s = d.createElement('script'); s.type = 'module'; s.src = 'https://static.cloudflareinsights.com/beacon.min.js'; s.setAttribute('data-cf-beacon', JSON.stringify({ token: CF })); d.body.appendChild(s); }
})();
