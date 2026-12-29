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
          "}catch(e){}})(document,window,navigator)")
# The app opens on the Nepali home page. A reader who picked English is taken there before anything is drawn.
_START = "if(/[?&]src=app\\b/.test(location.search)&&localStorage.getItem('gtn-lang')==='en')location.replace('../?src=app')"


def head(start=False):
    """Bar colour, Apple's own tags and the early script. `start` is for the page the app opens on."""
    return ('<meta name="theme-color" content="#FFFFFF">\n'
            '<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="default">'
            '<meta name="format-detection" content="telephone=no">\n'
            "<script>" + _EARLY % (_START if start else "") + "</script>")


def css(ab, v):
    return f'<link rel="stylesheet" href="{ab}app.css{v("app.css")}">'


def js(ab, v):
    """Before home.js, which wires up the menu that app.js may add to a page without one."""
    return f'<script src="{ab}app.js{v("app.js")}" defer></script>'
