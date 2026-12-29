/* GovTech Nepal on a phone, and as an installed app. Runs before home.js. Every part looks for what it needs and
   stays out of the way when it is missing; without this file the site works as before.
   Closing a card or the menu always goes through the site's own close button, so the history stays in one place (home.js). */
(function () {
  'use strict';
  var d = document, w = window, n = navigator, root = d.documentElement, body = d.body;
  var phone = root.getAttribute('data-phone'), app = root.getAttribute('data-app');
  if (!phone) return;
  var NE = root.lang === 'ne', L = NE ? 1 : 0;
  var SAY = {
    back: ['Back', 'पछाडि'],
    off: ['No internet. Showing the saved copy.', 'इन्टरनेट छैन। सेभ भएको प्रति देखाइएको छ।'],
    on: ['Back online', 'इन्टरनेट फेरि जोडियो']
  };
  function $(s, r) { return (r || d).querySelector(s); }
  function all(s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); }
  function mk(tag, cls, text) { var e = d.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function get(store, k) { try { return w[store].getItem(k); } catch (e) { return null; } }
  function set(store, k, v) { try { w[store].setItem(k, v); } catch (e) {} }
  function media(q) { return !!(w.matchMedia && w.matchMedia(q).matches); }
  function still() { return media('(prefers-reduced-motion: reduce)'); }
  function svg(path) { var t = mk('span'); t.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">' + path + '</svg>'; return t.firstChild; }
  function narrow() { return media('(max-width:1023.98px)'); }
  var pid = body.getAttribute('data-page') || '';
  /* something lies over the page, or a form is being filled in */
  function covered() { return body.classList.contains('dlg-on') || body.classList.contains('ask-on') || !!$('.ffv,details.sheet[open],dialog[open]'); }

  /* an empty touch listener lets an iPhone show the pressed state at once */
  d.addEventListener('touchstart', function () {}, { passive: true });

  /* ------------------------------------------------------------------ the bar colour round the page */
  var tc = $('meta[name=theme-color]');
  function tint() {
    if (!tc) return;
    var dark = root.getAttribute('data-gtn-theme') === 'dark', c = dark ? '#0B1530' : '#FFFFFF';
    if (!dark && app === 'android') c = body.classList.contains('dlg-on') ? '#797E8D' : $('details.sheet[open]:not(.out)') ? '#989DA8' : c;   /* the page under a sheet is dimmed, so is the bar */
    if (tc.content !== c) tc.content = c;
  }
  if (w.MutationObserver) {
    new MutationObserver(tint).observe(root, { attributes: true, attributeFilter: ['data-gtn-theme'] });
    new MutationObserver(tint).observe(body, { attributes: true, attributeFilter: ['class'] });
  }

  /* ------------------------------------------------------------------ pages without the bottom bar (one office, one system) get it in the app */
  (function () {
    if (!app) return;
    var key = 'gtn-bar-' + root.lang, bar = $('nav.tabbar');
    if (bar) {
      var c = bar.cloneNode(true);
      all('a[href]', c).forEach(function (a, i) { a.setAttribute('href', all('a[href]', bar)[i].href); a.removeAttribute('aria-current'); });
      all('details', c).forEach(function (x) { x.removeAttribute('open'); x.classList.remove('on'); });
      set('localStorage', key, c.innerHTML);
      return;
    }
    var html = get('localStorage', key), main = $('#main');
    if (!html || !main || (pid !== 'office' && pid !== 'system')) return;
    bar = mk('nav', 'tabbar'); bar.innerHTML = html;
    var cur = $('.tb[data-nav="' + (pid === 'office' ? 'websites' : 'systems') + '"]', bar);
    if (cur) cur.setAttribute('aria-current', 'location');
    main.parentNode.insertBefore(bar, main);
  })();

  /* ------------------------------------------------------------------ the top bar of the app: back, and the page's name once its heading has left */
  function goBack() {
    var nav = w.navigation, from = '';
    try { from = d.referrer && new URL(d.referrer).origin; } catch (e) {}
    if (nav && typeof nav.canGoBack === 'boolean' ? nav.canGoBack : (w.history.length > 1 && from === w.location.origin)) w.history.back();
    else { var b = $('.top .brand'); w.location.href = b ? b.href : './'; }
  }
  (function () {
    var top = $('header.top'), bar = $('header.top .bar'), brand = $('header.top .brand');
    if (!app || !bar || !brand) return;
    var tab = $('nav.tabbar>a.tb[data-nav="' + pid + '"]');
    if (!tab) {
      var b = mk('button', 'ab-back'); b.type = 'button'; b.setAttribute('aria-label', SAY.back[L]);
      b.appendChild(svg(app === 'ios' ? '<path d="M15 4.5L7.5 12l7.5 7.5"/>' : '<path d="M20 12H4.5"/><path d="M11 5l-7 7 7 7"/>'));
      b.addEventListener('click', goBack);
      bar.insertBefore(b, brand);
    }
    var HEAD = '#main h1,#main .oc-page h2', h = pid === 'home' ? null : $(HEAD), sc = false, tt = false;
    if (h) { var t = mk('b', 'ab-t', h.textContent.replace(/\s+/g, ' ').trim()); t.setAttribute('aria-hidden', 'true'); if (h.lang) t.lang = h.lang; bar.insertBefore(t, brand.nextSibling); }
    function line() {
      var on = (w.scrollY || w.pageYOffset || 0) > 4, x = t && $(HEAD), past = !!x && on && x.getBoundingClientRect().bottom < 56;   /* asked each time: home.js draws the office's card again */
      if (on !== sc) { sc = on; top.classList.toggle('sc', on); }
      if (past !== tt) { tt = past; top.classList.toggle('tt', past); }
    }
    w.addEventListener('scroll', line, { passive: true }); line();
  })();

  /* the button of the page one is on goes back to its top, as in other apps */
  d.addEventListener('click', function (e) {
    var a = app && e.target.closest && e.target.closest('.tabbar>a.tb[aria-current="page"]');
    if (!a || e.metaKey || e.ctrlKey || a.pathname !== w.location.pathname) return;
    e.preventDefault();
    try { w.scrollTo({ top: 0, behavior: still() ? 'auto' : 'smooth' }); } catch (x) { w.scrollTo(0, 0); }
  });
  /* the mark the app starts with is not part of the page's address */
  if (/[?&]src=app\b/.test(w.location.search)) {
    try { w.history.replaceState(w.history.state, '', w.location.pathname + w.location.search.replace(/([?&])src=app(&|$)/, function (m, a, b) { return b ? a : ''; }) + w.location.hash); } catch (e) {}
  }

  /* ------------------------------------------------------------------ the search and the keyboard */
  (function () {
    var v = w.visualViewport, box = $('.search .s-box'), inp = box && $('input', box);
    if (!inp || !v) return;
    function fit() {
      if (d.activeElement !== inp) { root.style.removeProperty('--vvh'); return; }
      root.style.setProperty('--vvh', Math.round(v.height) + 'px');
    }
    inp.addEventListener('focus', function () {
      if (!narrow()) return;
      fit();
      w.setTimeout(function () {   /* the keyboard is up by now: bring the box under the top bar so the answers show between the two */
        if (d.activeElement !== inp) return;
        var y = box.getBoundingClientRect().top + (w.scrollY || 0) - (app ? 68 : 12);
        try { w.scrollTo({ top: y, behavior: still() ? 'auto' : 'smooth' }); } catch (e) { w.scrollTo(0, y); }
      }, 320);
    });
    inp.addEventListener('blur', fit);
    v.addEventListener('resize', fit);
  })();

  /* ------------------------------------------------------------------ sheets: drag down to close, and the phone's back button */
  function out(m) {   /* the menu slides away, then closes */
    if (!m.open || m.classList.contains('out')) return;
    if (still()) { m.open = false; return; }
    m.classList.add('out');
    w.setTimeout(function () { m.open = false; m.classList.remove('out'); tint(); }, 165);
    tint();
  }
  var menu = $('details.sheet');
  if (menu) {
    menu.addEventListener('click', function (e) {
      if (!menu.open || !narrow()) return;
      if (e.target.closest('[data-menu-close]') || e.target.closest('summary') === $('summary', menu)) { e.preventDefault(); e.stopPropagation(); out(menu); }
    }, true);
    menu.addEventListener('toggle', tint);
  }
  /* Chrome on Android gives the back button to whatever is on top. Cards already do this in home.js through the history. */
  function onBack(isOpen, watch, close) {
    if (!('CloseWatcher' in w)) return;
    var cw = null;
    watch(function () {
      if (isOpen() && !cw) { try { cw = new w.CloseWatcher(); cw.onclose = function () { cw = null; close(); }; } catch (e) { cw = null; } }
      else if (!isOpen() && cw) { var c = cw; cw = null; c.onclose = null; try { c.destroy(); } catch (e) {} }
    });
  }
  if (menu) onBack(function () { return menu.open && narrow(); }, function (f) { menu.addEventListener('toggle', f); }, function () { out(menu); });
  if (w.MutationObserver) onBack(function () { return body.classList.contains('ask-on') && narrow(); },
    function (f) { new MutationObserver(f).observe(body, { attributes: true, attributeFilter: ['class'] }); },
    function () { var x = all('.ask-pan .ask-hd .ask-x').pop(); if (x) x.click(); });

  function pull(host, panel, ok, close) {
    var y0 = 0, x0 = 0, t0 = 0, dy = 0, live = false, on = false, sc = null;
    function end() {
      if (!on) { live = false; return; }
      var fast = dy / Math.max(1, Date.now() - t0) > 0.55, go = dy > Math.min(150, panel.offsetHeight * 0.3) || (fast && dy > 40);
      live = on = false;
      panel.style.transition = 'transform ' + (go ? '.16s ease-in' : '.24s cubic-bezier(.2,.8,.2,1)');
      host.classList.remove('drag');
      panel.style.transform = go ? 'translateY(100%)' : 'none'; host.style.setProperty('--bk', go ? '0' : '1');
      w.setTimeout(function () {
        if (go) close();
        w.setTimeout(function () { panel.style.transform = panel.style.transition = ''; host.style.removeProperty('--bk'); }, go ? 230 : 0);
      }, still() ? 0 : go ? 165 : 245);
    }
    panel.addEventListener('touchstart', function (e) {
      live = false;
      if (e.touches.length !== 1 || !ok() || /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)) return;
      sc = e.target;
      while (sc && sc !== panel && !(sc.scrollHeight > sc.clientHeight + 1 && /auto|scroll/.test(w.getComputedStyle(sc).overflowY))) sc = sc.parentNode;
      sc = sc || panel; x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; live = true; on = false; dy = 0;
    }, { passive: true });
    panel.addEventListener('touchmove', function (e) {
      if (!live) return;
      var y = e.touches[0].clientY - y0, x = e.touches[0].clientX - x0;
      if (!on) {
        if (Math.abs(x) > 12 && Math.abs(x) > Math.abs(y) || y < -4 || sc.scrollTop > 0) { live = false; return; }
        if (y < 8) return;
        on = true; y0 += y; y = 0; t0 = Date.now(); host.classList.add('drag');
      }
      if (e.cancelable) e.preventDefault();
      dy = Math.max(0, y);
      panel.style.transform = 'translateY(' + dy + 'px)';
      host.style.setProperty('--bk', String(Math.max(0, 1 - dy / panel.offsetHeight)));
    }, { passive: false });
    panel.addEventListener('touchend', end); panel.addEventListener('touchcancel', end);
  }
  if (menu && $('.sheet-panel', menu)) pull(menu, $('.sheet-panel', menu), narrow, function () { menu.open = false; });
  function dlg(x) {
    if (x.nodeName !== 'DIALOG' || !x.classList.contains('dlg') || x.gtnPull) return;
    x.gtnPull = true;
    pull(x, x, function () { return media('(max-width:559px)'); }, function () { var c = $('.dlg-x', x); if (c) c.click(); });
  }
  all('dialog').forEach(dlg);
  if (w.MutationObserver) new MutationObserver(function (ms) { ms.forEach(function (m) { Array.prototype.forEach.call(m.addedNodes, dlg); }); }).observe(body, { childList: true });

  /* ------------------------------------------------------------------ pull down to refresh: Android has its own, an iPhone app has none */
  (function () {
    if (app !== 'ios') return;
    var i = mk('span', 'ab-pull'), ready = false, touch = false;
    i.appendChild(svg('<path d="M20 12a8 8 0 1 1-2.4-5.7"/><path d="M20 3.5V8h-4.5"/>')); body.appendChild(i);
    d.addEventListener('touchstart', function () { touch = true; }, { passive: true });
    w.addEventListener('scroll', function () {
      var y = w.scrollY || 0; if (y > 0 && !ready || i.classList.contains('go')) return;
      var k = covered() || !touch ? 0 : Math.min(1, Math.max(0, -y - 12) / 70);
      i.style.opacity = k; i.style.transform = 'rotate(' + Math.round(k * 270) + 'deg)'; ready = k === 1;
    }, { passive: true });
    d.addEventListener('touchend', function () {
      touch = false; if (!ready) { i.style.opacity = 0; return; }
      ready = false; i.classList.add('go'); i.style.opacity = 1; w.setTimeout(function () { w.location.reload(); }, 250);
    }, { passive: true });
  })();

  /* ------------------------------------------------------------------ without internet */
  var said = null, saidT = 0, off = false;
  function say(t, ms) {
    root.classList.toggle('ab-saying', !!t);
    if (said) { said.parentNode && said.parentNode.removeChild(said); said = null; }
    w.clearTimeout(saidT);
    if (!t) return;
    said = mk('p', 'ab-say', t); said.setAttribute('role', 'status'); body.appendChild(said);
    if (ms) saidT = w.setTimeout(function () { say(''); }, ms);
  }
  function offline() { off = true; say(SAY.off[L], 5000); }
  w.addEventListener('offline', offline);
  w.addEventListener('online', function () { if (!off) return; off = false; say(SAY.on[L], 1800); });
  if (n.onLine === false) offline();

  /* ------------------------------------------------------------------ the newest version, quietly */
  (function () {
    var sw = n.serviceWorker;
    if (!app || !sw) return;
    var had = !!sw.controller, newer = false, touched = false, born = Date.now(), left = 0, asked = Date.now();
    sw.ready.then(function (r) { if (r.active) r.active.postMessage({ gtn: 'app' }); }).catch(function () {});   /* pages may now open from the saved copy first, see sw.js */
    function busy() { var a = d.activeElement; return covered() || (a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) && !!a.value); }
    function renew() {
      if (!newer || busy() || n.onLine === false) return;
      if (Date.now() - (+get('sessionStorage', 'gtn-new') || 0) < 300000) return;   /* never twice in five minutes */
      set('sessionStorage', 'gtn-new', String(Date.now())); w.location.reload();
    }
    ['touchstart', 'keydown'].forEach(function (k) { w.addEventListener(k, function () { touched = true; }, { passive: true, once: true }); });
    sw.addEventListener('controllerchange', function () {
      if (!had) { had = true; return; }
      newer = true;   /* the next page is new in any case; this one is renewed only while nobody is using it */
      if (!touched && Date.now() - born < 10000) renew();
    });
    d.addEventListener('visibilitychange', function () {
      if (d.visibilityState === 'hidden') { left = Date.now(); return; }
      if (left && Date.now() - left > 60000) renew();
      if (Date.now() - asked > 1800000) { asked = Date.now(); sw.getRegistration().then(function (r) { if (r) r.update().catch(function () {}); }).catch(function () {}); }
    });
  })();

  /* ------------------------------------------------------------------ put it on the home screen: one small card, once or twice, and a guide in the menu */
  (function () {
    var KEY = 'gtn-inst', btns = all('[data-install]'), offer = false;
    var base = (function () { var x = $('script[src*="app.js"]'); return x ? x.src.replace(/app\.js.*$/, '') : '/'; })();
    if (app) { btns.forEach(function (b) { b.hidden = true; }); set('localStorage', KEY, 'yes'); return; }
    /* the start screen an iPhone shows while the app opens; it is read when the site is added to the home screen */
    var START = '1320x2868 1206x2622 1290x2796 1179x2556 1170x2532 1284x2778 1260x2736 1125x2436 1242x2688 828x1792 1242x2208 750x1334', STARTV = 'a1';   /* drawn by src/home/gen_app.py */
    if (phone === 'ios' && w.screen) {
      var k = w.devicePixelRatio || 1, a = Math.min(screen.width, screen.height) * k, b = Math.max(screen.width, screen.height) * k;
      if (START.split(' ').indexOf(a + 'x' + b) >= 0) { var ln = mk('link'); ln.rel = 'apple-touch-startup-image'; ln.href = base + 'assets/start/' + a + 'x' + b + '.png?v=' + STARTV; d.head.appendChild(ln); }
    }
    if (/FBAN|FBAV|Instagram|Line\/|Viber|MicroMessenger|musical_ly|Bytedance|TikTok|Twitter|LinkedInApp|; wv\)/i.test(n.userAgent)) return;   /* a page inside another app cannot be put on the home screen */
    var byHand = phone === 'ios' ? 'ios' : /Firefox|SamsungBrowser/i.test(n.userAgent) ? 'menu' : '';
    var W = {
      h: ['Keep it on your phone', 'फोनमा एपजस्तै राख्नुहोस्'], p: ['Opens without internet too.', 'इन्टरनेट नहुँदा पनि खुल्छ।'],
      go: ['Add', 'राख्नुहोस्'], no: ['Not now', 'अहिले होइन'], x: ['Close', 'बन्द गर्नुहोस्'], g: ['Add to your home screen', 'होम स्क्रिनमा राख्नुहोस्'], ok: ['Got it', 'बुझेँ']
    };
    var SHARE = '<path d="M12 15V3.5"/><path d="M8 7l4-3.8L16 7"/><path d="M8.5 10H6.5A1.5 1.5 0 0 0 5 11.5v7.5A1.5 1.5 0 0 0 6.5 20.5h11A1.5 1.5 0 0 0 19 19v-7.5A1.5 1.5 0 0 0 17.5 10h-2"/>',
      ADD = '<rect x="4" y="4" width="16" height="16" rx="4.5"/><path d="M12 8.5v7M8.5 12h7"/>', DOTS = '<path d="M6 12h.01M12 12h.01M18 12h.01"/>', APPS = '<rect x="6" y="2.5" width="12" height="19" rx="3"/><path d="M10.5 18.5h3"/>';
    var STEPS = {
      ios: [[SHARE, ['Tap <b>Share</b>. If you do not see it, tap <b>•••</b> first.', '<b>Share</b> थिच्नुहोस्। नदेखिए पहिले <b>•••</b> थिच्नुहोस्।']],
        [ADD, ['Choose <b>Add to Home Screen</b>.', '<b>Add to Home Screen</b> छान्नुहोस्।']],
        [APPS, ['Leave <b>Open as Web App</b> on, then tap <b>Add</b>.', '<b>Open as Web App</b> खुलै राखेर <b>Add</b> थिच्नुहोस्।']]],
      menu: [[DOTS, ['Open the browser menu.', 'ब्राउजरको मेनु खोल्नुहोस्।']],
        [ADD, ['Choose <b>Add to Home screen</b> or <b>Install</b>.', '<b>Add to Home screen</b> वा <b>Install</b> छान्नुहोस्।']],
        [APPS, ['Open it from your home screen.', 'होम स्क्रिनबाट खोल्नुहोस्।']]]
    };
    function guide() {
      var g = mk('dialog', 'dlg gi'), bar = mk('div', 'dlg-bar'), t = mk('b', 'dlg-crumbs gi-t', W.g[L]), x = mk('button', 'dlg-x'), bd = mk('div', 'dlg-body'), ol = mk('ol', 'gi-s'), ok = mk('button', 'btn primary gi-ok', W.ok[L]);
      g.setAttribute('aria-label', W.g[L]); x.type = ok.type = 'button'; x.setAttribute('aria-label', W.x[L]); x.appendChild(svg('<path d="M6 6l12 12M18 6L6 18"/>'));
      STEPS[byHand || 'menu'].forEach(function (s) { var li = mk('li'), i = mk('span', 'gi-i'), p = mk('p'); i.appendChild(svg(s[0])); p.innerHTML = s[1][L]; li.appendChild(i); li.appendChild(p); ol.appendChild(li); });
      t.tabIndex = -1; t.setAttribute('autofocus', '');
      bar.appendChild(t); bar.appendChild(x); bd.appendChild(ol); bd.appendChild(ok); g.appendChild(bar); g.appendChild(bd); body.appendChild(g);
      function shut() { if (g.open) g.close(); }
      x.addEventListener('click', shut); ok.addEventListener('click', shut);
      g.addEventListener('click', function (e) { if (e.target === g) shut(); });
      g.addEventListener('close', function () { w.setTimeout(function () { if (g.parentNode) g.parentNode.removeChild(g); }, 300); });
      if (g.showModal) g.showModal(); else g.setAttribute('open', '');
      set('localStorage', KEY, 'seen');
    }
    function start() { hide(); if (byHand) guide(); else { var b = btns[0]; if (b) b.click(); set('localStorage', KEY, 'asked'); } }   /* home.js holds Chrome's own prompt behind the menu button */
    var card = null;
    function hide() { if (card && card.parentNode) card.parentNode.removeChild(card); card = null; root.removeAttribute('data-inst'); }
    function show() {
      if (card || covered() || get('localStorage', KEY) || n.onLine === false || !narrow() || (d.activeElement && /^(INPUT|TEXTAREA)$/.test(d.activeElement.tagName))) return;
      var times = +get('localStorage', KEY + '-n') || 0; if (times >= 2) return;
      set('localStorage', KEY + '-n', String(times + 1));
      card = mk('aside', 'ab-inst'); card.setAttribute('aria-label', W.h[L]);
      var im = mk('img'), tx = mk('p'), go = mk('button', 'btn sm primary ab-go', W.go[L]), x = mk('button', 'ab-x');
      im.src = base + 'assets/favicon.svg?v=' + STARTV; im.alt = ''; im.width = im.height = 40;
      tx.appendChild(mk('b', '', W.h[L])); tx.appendChild(mk('span', '', W.p[L]));
      go.type = x.type = 'button'; x.setAttribute('aria-label', W.no[L]); x.appendChild(svg('<path d="M6 6l12 12M18 6L6 18"/>'));
      go.addEventListener('click', start); x.addEventListener('click', function () { set('localStorage', KEY, 'no'); hide(); });
      card.appendChild(im); card.appendChild(tx); card.appendChild(go); card.appendChild(x); body.appendChild(card); root.setAttribute('data-inst', '');
    }
    if (byHand) btns.forEach(function (b) { b.hidden = false; b.addEventListener('click', function () { if (menu) menu.open = false; guide(); }); });
    w.addEventListener('appinstalled', function () { set('localStorage', KEY, 'yes'); hide(); });
    var pages = (+get('localStorage', 'gtn-pages') || 0) + 1; if (pages < 100) set('localStorage', 'gtn-pages', String(pages));
    if (pages < 3) return;   /* not before the third page: the site first, the app after */
    if (byHand) w.setTimeout(show, 3000);
    else w.addEventListener('beforeinstallprompt', function () { if (!offer) { offer = true; w.setTimeout(show, 1500); } });
  })();
})();
