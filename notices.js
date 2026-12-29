/* GovTech Nepal, public notices: what is still current by the date in Nepal, days left, filters, share. Nothing chosen here leaves the device. */
(function () {
  'use strict';
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); }, $ = function (s, r) { return (r || document).querySelector(s); };
  var src = $('[data-nt-data]'); if (!src) return;
  var D = JSON.parse(src.textContent), W = D.w;
  var num = function (n) { return D.ne ? String(n).replace(/\d/g, function (d) { return '\u0966\u0967\u0968\u0969\u096A\u096B\u096C\u096D\u096E\u096F'.charAt(+d); }) : String(n); };
  function today() { return new Date(Date.now() + 345 * 60000).toISOString().slice(0, 10); }   /* Nepal is 5 hours 45 minutes ahead of UTC all year */
  var now = today();
  function marks() {
    $$('[data-nt-due]').forEach(function (x) {
      var n = Math.round((Date.parse(x.getAttribute('data-u')) - Date.parse(now)) / 864e5), on = x.getAttribute('data-k') === 'exam';
      $('[data-nt-left]', x).textContent = n < 0 ? W.over : n === 0 ? (on ? W.today : W.last) : n === 1 ? (on ? W.tomorrow : W.one) : (on ? W['in'] : W.left).replace('{n}', num(n));
      x.classList.toggle('soon', n >= 0 && n <= 3); x.classList.toggle('over', n < 0);
    });
  }
  function home() {
    var box = $('[data-nt-home]'), n = 0; if (!box) return;
    $$('li', box).forEach(function (x) { var on = x.getAttribute('data-z') >= now && n < 3; x.hidden = !on; if (on) n++; });
    box.parentNode.hidden = !n;                       /* nothing current: the whole section steps aside */
  }
  $$('[data-nt-go]').forEach(function (a) { a.addEventListener('click', function () { try { sessionStorage.setItem('gtn-nt', a.getAttribute('data-nt-go')); } catch (e) {} }); });
  marks(); home();
  var list = null;
  document.addEventListener('visibilitychange', function () { var d = today(); if (!document.hidden && d !== now) { now = d; marks(); home(); if (list) list(); } });

  var root = $('[data-nt]'); if (!root) return;
  var items = $$('.nt-i', root), q = $('[data-nt-q]', root), chips = $$('[data-nt-pick]', root), past = $('[data-nt-past]', root), none = $('[data-nt-none]', root), pick = '', old = false;
  var norm = function (s) { return String(s).toLowerCase().normalize('NFC').replace(/[\u200B-\u200D]/g, '').replace(/[.,;:()?\/-]+/g, ' ').replace(/[\u0966-\u096F]/g, function (d) { return d.charCodeAt(0) - 0x966; }).replace(/\s+/g, ' ').trim(); };
  items.forEach(function (x) { x._s = norm(x.getAttribute('data-s')); });
  list = function () {
    var w = norm(q.value).split(' ').filter(Boolean), n = 0, gone = 0;
    items.forEach(function (x) {
      var on = w.length ? w.every(function (k) { return x._s.indexOf(k) >= 0; }) : (!pick || x.getAttribute('data-p') === pick), done = x.getAttribute('data-z') < now;
      if (on && done && !w.length) { gone++; if (!old) on = false; }
      x.hidden = !on; if (on) n++;
    });
    chips.forEach(function (c) { c.setAttribute('aria-pressed', String(!w.length && c.getAttribute('data-nt-pick') === pick)); });
    none.hidden = n > 0; past.hidden = !gone; past.setAttribute('aria-pressed', String(old));
  };
  q.addEventListener('input', list);
  chips.forEach(function (c) { c.addEventListener('click', function () { pick = c.getAttribute('data-nt-pick'); q.value = ''; list(); }); });
  past.addEventListener('click', function () { old = !old; list(); });
  $$('[data-nt-share]', root).forEach(function (b) {
    b.hidden = false;
    b.addEventListener('click', function () {
      var c = b.closest('.nt-i'), d = $('[data-nt-due]', c), t = $('.nt-t', c).textContent, sp = $('span', b), was = sp.textContent, u = $('a.btn', c).href;
      var text = t + '\n' + $('.nt-o', c).firstChild.textContent + (d ? '\n' + d.firstChild.textContent : '');
      if (navigator.share) { navigator.share({ title: t, text: text, url: u }).catch(function () {}); return; }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text + '\n' + u).then(function () { sp.textContent = W.copied; setTimeout(function () { sp.textContent = was; }, 1600); }, function () { window.prompt('', u); });
      else window.prompt('', u);
    });
  });
  /* a notice picked in the site's search, or on the home page */
  try { var g = JSON.parse(sessionStorage.getItem('gtn-q') || 'null'); if (g && g.p === 'notices') { sessionStorage.removeItem('gtn-q'); q.value = g.q || ''; } } catch (e) {}
  list();
  try {
    var id = sessionStorage.getItem('gtn-nt'); sessionStorage.removeItem('gtn-nt');
    var c = id && items.filter(function (x) { return x.getAttribute('data-id') === id && !x.hidden; })[0];
    if (c) { c.classList.add('at'); if (c.scrollIntoView) c.scrollIntoView({ block: 'center' }); }
  } catch (e) {}
})();
