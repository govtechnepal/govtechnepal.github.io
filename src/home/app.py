"""The head tags that make the site behave like an app on a phone. One place for the three page shells:
template.html (the hub pages), build.py (one page per office) and systems.py (one page per system).
The look is in app.css, the behaviour in app.js, the offline copy in sw.js (written by write_pwa in build.py)."""

VIEWPORT = '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'

# Runs before the first paint: the reader's dark choice with the matching bar colour, and the two marks app.css and app.js read.
_EARLY = ("(function(d,w,n){try{var r=d.documentElement,u=n.userAgent,"
          "p=/iPhone|iPad|iPod/.test(u)||(/Macintosh/.test(u)&&n.maxTouchPoints>1)?'ios':/Android/.test(u)?'android':'',"
          "s=n.standalone===true||(w.matchMedia&&w.matchMedia('(display-mode: standalone)').matches);"
          "if(localStorage.getItem('gtn-mode')==='dark'){r.setAttribute('data-gtn-theme','dark');d.querySelector('meta[name=theme-color]').content='#0B1530'}"
          "if(p)r.setAttribute('data-phone',p);"
          "if(p&&s){r.setAttribute('data-app',p);if(sessionStorage.getItem('gtn-on'))r.setAttribute('data-calm','');sessionStorage.setItem('gtn-on','1');%s}"
          "%s"
          "}catch(e){}})(document,window,navigator)")
# A page that is about to hand over to its Nepali twin is not drawn (gtnGo is set by lang_js in build.py and by _START); app.css shows it after all
# if the other page does not come. Any other page marks the visit, so the opening plays on the first page only.
_VISIT = "if(w.gtnGo)r.setAttribute('data-go','');else{var v=sessionStorage.getItem('gtn-v');sessionStorage.setItem('gtn-v','1');%s}"
# The opening on the home page: once a visit (in a browser not again within half an hour, in the app each time it is opened). Not with reduced motion,
# not for search robots and link previews, not when the address asks for a search or a card. A touch, a key or a scroll ends it.
_OPEN = ("var l=w.location,o=s&&p,t=+localStorage.getItem('gtn-intro')||0;"
         "if(!v&&(o||Date.now()-t>18e5)&&!l.hash&&!/[?&](q|d|o|p|type)=/.test(l.search)&&(o||d.referrer.indexOf(l.origin+'/')!==0)"
         "&&!w.matchMedia('(prefers-reduced-motion: reduce)').matches&&!n.webdriver&&!/bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|telegram|lighthouse/i.test(u)){"
         "localStorage.setItem('gtn-intro',String(Date.now()));r.setAttribute('data-intro',o?p:'web');if(o)r.style.setProperty('--sh',w.screen.height+'px');"
         "var K=['pointerdown','keydown','wheel','touchmove'],out=function(){if(r.hasAttribute('data-intro'))r.setAttribute('data-intro','out');off()},"
         "off=function(){K.forEach(function(k){d.removeEventListener(k,out,true)})},"
         "done=function(e){if(e&&e.animationName!=='gtn-open')return;off();d.removeEventListener('animationend',done);r.removeAttribute('data-intro')};"
         "K.forEach(function(k){d.addEventListener(k,out,{capture:true,passive:true})});d.addEventListener('animationend',done);setTimeout(done,8000)}")
# The app opens on the Nepali home page. A reader who picked English is taken there before anything is drawn.
_START = "if(/[?&]src=app\\b/.test(location.search)&&localStorage.getItem('gtn-lang')==='en'){w.gtnGo=1;location.replace('../?src=app')}"


def head(start=False, home=False):
    """Bar colour, Apple's own tags and the early script. `start` is for the page the app opens on, `home` for both home pages."""
    return ('<meta name="theme-color" content="#FFFFFF">\n'
            '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="default">'
            '<meta name="format-detection" content="telephone=no">\n'
            "<script>" + _EARLY % (_START if start else "", _VISIT % (_OPEN if home else "")) + "</script>")


def css(ab, v):
    return f'<link rel="stylesheet" href="{ab}app.css{v("app.css")}">'


COUNT = ""  # the tag of count.js, set by build.py when the anonymous counts are on


def js(ab, v):
    """Before home.js, which wires up the menu that app.js may add to a page without one."""
    return f'<script src="{ab}app.js{v("app.js")}" defer></script>' + (f'<script src="{ab}count.js{COUNT}" defer></script>' if COUNT else "")


# ---------------------------------------------------------------- the opening
# The Peak logo in the parts that move, in the units of the logo's own 100 x 100 drawing (final/peak/svg, cut to 2..98). Together they are the logo:
# compared with its file at 1920 px, no pixel differs by more than an edge's half tone. gen_app.py draws the start screens from the same parts.
BOX = "2 2 96 96"
SUN = '<circle class="{c}" cx="84.55" cy="27.56" r="6.6"/>'
HILLS = '<g clip-path="url(#in-c)"><path class="{c}" d="M10 72.03 37.22 30.94A1.6 1.6 0 0 1 39.85 30.89L51 46.5 61.37 35.68A1.6 1.6 0 0 1 63.66 35.66L90 62V100H10Z"/></g>'
RING = '<path class="{c}" pathLength="1" d="M90.193 40.721A41.25 41.25 0 1 1 74.825 17.056"/>'
CLIP = '<defs><clipPath id="in-c"><circle cx="50" cy="50" r="37"/></clipPath></defs>'


def intro():
    """First thing in the body of the home pages. Not shown (and not in the way) unless the early script has set data-intro; the look is in app.css."""
    return (f'<div class="intro" style="display:none" aria-hidden="true"><svg viewBox="{BOX}" width="104" height="104" focusable="false">{CLIP}'
            + '<g class="in-t">' + RING.format(c="in-r") + SUN.format(c="in-s") + "</g>"
            + '<circle class="in-w" cx="84.55" cy="27.56" r="6.6"/>' + SUN.format(c="in-s in-up") + HILLS.format(c="in-h") + RING.format(c="in-r in-draw") + "</svg></div>")
