"""Clean addresses for the live site: no '#', no '.html'. Run last, on the built site:  python3 src/clean_urls.py <site root>

The builder writes the pages with plain relative links (that is what the browser extension's feed and the checks read). This
step then
  - turns every address of the site inside the pages into its clean form, from the root: /ne/services, /ne/o/moha, /ne/map
  - gives every service, look-up, data card and form a page of its own: services/<id>, data/<id>, forms/<id>, and the places
    people link to on a page: about/method, about/photos, get-involved/next
  - tells the scripts (GTN.cl) and the offline copy about it, and writes the sitemap again.
The files keep their names (GitHub Pages serves services.html at /services), so every old address goes on working; a short
script at the top of each page takes '.html' out of the address bar, and home.js and forms.js do the same for the '#' ones.
Running it twice changes nothing more.
"""
import html
import json
import os
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sitekit import LIVE, clean  # noqa: E402

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
SPOTS = {"about": ["method", "photos"] + ["counts"] * ('id="counts"' in (ROOT / "about.html").read_text(encoding="utf-8")), "get-involved": ["next"]}
STRIP = ("<script>(function(l){try{if(/\\.html$/.test(l.pathname))history.replaceState(history.state,'',"
         "l.pathname.replace(/(index)?\\.html$/,'')+l.search+l.hash)}catch(e){}})(location)</script>\n")
# an address typed or shared with a slash at its end (/systems/) reaches 404.html on GitHub Pages: when the page without it is there, go to it,
# with everything after the ? and #. The page is looked for first, so nothing can go round in a circle; the address always stays on this site.
SLASH = ("<script>(function(l,d){try{if(!/[^\\/]\\/+$/.test(l.pathname))return;var q='/'+l.pathname.replace(/^\\/+|\\/+$/g,'').replace(/(\\/index)?\\.html$/,''),r=d.documentElement,"
         "show=function(){r.style.visibility=''};r.style.visibility='hidden';setTimeout(show,4000);"
         "fetch(q+'.html',{method:'HEAD'}).then(function(a){if(a.ok)l.replace(q+l.search+l.hash);else show()}).catch(show)}catch(e){}})(location,document)</script>\n")
REFRESH = re.compile(r'<meta http-equiv="refresh" content="0; url=([^"]*)">')


def carry(text):
    """a page that only leads on takes what follows the ? along (?lang=en among it)"""
    return REFRESH.sub(lambda m: "<script>(function(l,u){l.replace(u+(u.indexOf('?')<0?l.search:'')+(u.indexOf('#')<0?l.hash:''))})(location," + json.dumps(html.unescape(m.group(1))).replace("</", "<\\/") + ")</script>" + m.group(0), text, count=1)


ICON = "p1"  # the icon set's tag: raise it when the pictures change, so browsers fetch them again
LOGO = "p1"  # the same for the logo files
ICONS = "".join(f'<link rel="{r}" href="/{p}?v={ICON}"{t}>\n' for r, p, t in (
    ("icon", "favicon.ico", ' sizes="48x48"'),
    *(("icon", f"assets/favicon-{n}.png", f' type="image/png" sizes="{n}x{n}"') for n in (16, 32, 48, 96)),
    ("icon", "assets/favicon.svg", ' type="image/svg+xml" sizes="any"'),
    ("apple-touch-icon", "assets/apple-touch-icon.png", ' sizes="180x180"')))
esc = lambda s: html.escape(s, quote=True)


def resolve(url, here):
    """A link as written on the page at folder `here` ('' or 'ne/o/') -> its clean address from the root; other sites unchanged."""
    if url.startswith(LIVE):
        return clean(url)
    if not url or re.match(r"[a-z][a-z0-9+.-]*:|//|#", url, re.I):
        return url
    path, rest = re.match(r"([^?#]*)(.*)$", url, re.S).groups()
    full = path if path.startswith("/") else "/" + os.path.normpath(here + path).replace("\\", "/").lstrip("/")
    if (path == "" or path.endswith(("/", ".", ".."))) and not full.endswith("/"):
        full += "/"
    full = "/" if full in ("/.", "/./") else full
    return clean(LIVE + full[1:] + rest)[len(LIVE) - 1:]


def page(text, here, own):
    """All addresses of one page. own: the page's own clean address, e.g. /ne/services."""
    def attr(m):
        v = html.unescape(m.group(3))
        if v.startswith("#"):
            if m.group(1) != "a" or v == "#main" or v == "#":
                return m.group(0)
            new = clean(LIVE + own[1:] + v)[len(LIVE) - 1:]
            return m.group(0) if "#" in new else f"{m.group(0)[:m.start(3) - m.start(0)]}{esc(new)}\""
        return f"{m.group(0)[:m.start(3) - m.start(0)]}{esc(resolve(v, here))}\""

    # tag by tag: links, pictures, scripts, styles
    def tag(m):
        t = m.group(0)
        name = m.group(1)
        t = re.sub(r'(\s)(href|src|action|data-assets|poster)="([^"]*)"', lambda k: k.group(0) if name == "use" else attr(FakeMatch(name, k)), t)
        return re.sub(r'(\ssrcset=")([^"]*)"', lambda k: k.group(1) + ", ".join(" ".join([resolve(w.split()[0], here)] + w.split()[1:]) for w in k.group(2).split(",")) + '"', t)

    parts = re.split(r"(<script\b[^>]*>.*?</script>)", text, flags=re.S)
    for i, p in enumerate(parts):
        if i % 2:
            head, body, end = re.match(r"(<script\b[^>]*>)(.*?)(</script>)$", p, re.S).groups()
            head = re.sub(r"<([a-z]+)\b[^>]*>", tag, head)
            body = re.sub(r'location\.replace\("([^"]*)"\+', lambda m: f'location.replace("{resolve(m.group(1), here)}"+', body)
            parts[i] = head + body + end
        else:
            p = re.sub(r"<([a-zA-Z][a-zA-Z0-9]*)\b(?:[^>\"]|\"[^\"]*\")*>", tag, p)
            parts[i] = re.sub(r'(http-equiv="refresh" content="0; url=)([^"]*)"', lambda m: f'{m.group(1)}{esc(resolve(html.unescape(m.group(2)), here))}"', p)
    text = "".join(parts)
    # full addresses of the site, wherever they stand: canonical, previews, structured data, share buttons
    return re.sub(re.escape(LIVE) + r"[^\"'<>\\\s)]*", lambda m: esc(clean(html.unescape(m.group(0)))) if "&" in m.group(0) else clean(m.group(0)), text)


def icons(text):
    """The same icon links on every page, before its title; pictures of the icon carry the tag too."""
    text = re.sub(r'<link rel="(?:shortcut icon|icon|apple-touch-icon)"[^>]*>\n?', "", text)
    assert "<title>" in text.split("</head>")[0]
    text = text.replace("<title>", ICONS + "<title>", 1)
    text = re.sub(r'href="/site\.webmanifest(?:\?v=\w+)?"', f'href="/site.webmanifest?v={ICON}"', text)
    text = re.sub(r'(src="/assets/(?:brand/govtechnepal-mark(?:-dark)?|logo-(?:live|wide)-(?:colour|reversed))\.svg)(?:\?v=\w+)?"', rf'\1?v={LOGO}"', text)
    return re.sub(r'(<img src="/assets/(?:favicon\.svg|icon-192\.png))(?:\?v=\w+)?"', rf'\1?v={ICON}"', text)


class FakeMatch:
    """The attribute's match, with the tag's name as group 1."""

    def __init__(self, name, m):
        self.name, self.m = name, m

    def group(self, i):
        return self.name if i == 1 else self.m.group(i)

    def start(self, i):
        return self.m.start(i)


def config(text, own, here, base, title, spots, ver):
    """window.GTN of the page: its addresses, and what the scripts need to write clean ones."""
    a = "window.GTN="
    if a not in text:
        return text
    i = text.index(a) + len(a)
    T, n = json.JSONDecoder().raw_decode(text[i:])
    for x in T.get("pages", {}).values():
        x["u"] = resolve(x["u"], here)
    for k in ("data", "ask", "postal", "askIcon", "sw", "o"):
        if T.get(k):
            T[k] = resolve(T[k], here)
    if T.get("o") and not T["o"].endswith("/"):
        T["o"] += "/"
    T["askIcon"] = f"/assets/favicon.svg?v={ICON}"
    T["cl"] = {"b": base, "v": ver}
    if own:
        T["cl"].update(p=own, t=title)
    if spots:
        T["cl"]["s"] = spots
    out = json.dumps(T, ensure_ascii=False).replace("</", "<\\/")
    return text[:i] + out + text[i + n:]


def words(x):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def cut(s, n=158):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(" ,;:।.") + "…"


def own_page(text, lst, addr, title, desc, crumb, up):
    """A list page's text as the page of one of its cards: its own title, description, address and structured data."""
    ne = lst.startswith("/ne/")
    brand = "गभटेक नेपाल" if ne else "GovTech Nepal"
    old = re.search(r"<title>(.*?)</title>", text, re.S).group(1)
    old_d = re.search(r'<meta name="description" content="([^"]*)">', text).group(1)
    i = text.index("<body")
    head, body = text[:i], text[i:]
    head = head.replace(f'content="{old}"', f'content="{esc(title + " · " + brand)}"').replace(f"<title>{old}</title>", f"<title>{esc(title + ' · ' + brand)}</title>")
    head = head.replace(f'content="{old_d}"', f'content="{esc(desc)}"')
    both = lambda p: (LIVE + p.replace("/ne/", "/", 1)[1:], LIVE + "ne/" + p.replace("/ne/", "/", 1)[1:])
    for a, b in zip(both(lst), both(addr)):
        head = head.replace(f'"{a}"', f'"{b}"')
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": LIVE + addr[1:], "url": LIVE + addr[1:], "name": title, "description": desc, "inLanguage": "ne" if ne else "en", "isPartOf": {"@id": LIVE + "#site"}},
        {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": n + 1, "name": t, "item": LIVE + u[1:]} for n, (t, u) in enumerate(((up, "/ne/" if ne else "/"), (crumb, lst), (title, addr)))]}]}
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: '<script type="application/ld+json">' + json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>", head, count=1, flags=re.S)
    other = lambda m: m.group(0).replace(esc(both(lst)[0 if ne else 1][len(LIVE) - 1:]) + "?lang=", esc(both(addr)[0 if ne else 1][len(LIVE) - 1:]) + "?lang=")
    body = re.sub(r"<a\b[^>]*\?lang=(?:en|ne)[^>]*>", other, body)
    head = re.sub(r'location\.replace\("([^"]*)"\+', lambda m: f'location.replace("{both(addr)[1][len(LIVE) - 1:]}"+', head)
    return head + body


def chosen(card, cid, o):
    """A service's card with one of its kinds chosen, for readers without scripts: the same rule as setOpt() in home.js."""
    def part(m):
        l, tag = m.group(1), m.group(0).replace(" hidden", "")
        return tag if l == "*" or o in l.split() else tag[:-1] + " hidden>"
    card = re.sub(r'<(?:p|div|span|section)\b[^>]*? data-o="([^"]*)"[^>]*>', part, card)
    card = card.replace('<nav class="op"', '<nav class="op on"', 1)
    n = card.count(f'data-sp="{cid}/{o}"')
    assert n == 1, (cid, o, n)
    return card.replace(f'data-sp="{cid}/{o}"', f'data-sp="{cid}/{o}" aria-current="true"')


def cards(text):
    """(id, title, the card's text) of every card in a page's store."""
    return [(m.group(1), html.unescape(m.group(2)), m.group(0)) for m in re.finditer(r'<article class="sp[^"]*" id="((?:svc|dx|pd)-[^"]+)" data-sp-t="([^"]*)".*?</article>', text, re.S)]


def item_pages(lang):
    """The pages of single cards and forms, from the finished list pages. Returns their addresses."""
    base, ne, made = "/ne/" if lang == "ne" else "/", lang == "ne", []
    d = ROOT / base[1:]
    home = "गृहपृष्ठ" if ne else "Home"
    title_of = lambda t: html.unescape(re.search(r"<title>(.*?)</title>", t, re.S).group(1)).split(" · ")[0]

    def write(sub, name, text):
        (d / sub).mkdir(parents=True, exist_ok=True)
        (d / sub / (name + ".html")).write_text(text, encoding="utf-8")

    for sub in ("services", "data", "forms"):
        if (d / sub).exists():
            for f in (d / sub).rglob("*.html"):
                f.unlink()
    for sub in ("services", "data"):
        text = (d / (sub + ".html")).read_text(encoding="utf-8")
        cs, crumb, seen = cards(text), title_of(text), set()
        assert len(cs) == text.count('<article class="sp') and cs
        for cid, title, body in cs:
            name = cid.split("-", 1)[1]
            assert name not in seen, name
            seen.add(name)
            t = text
            for c2, _, b2 in cs:  # the page holds its own card; the others are one tap away at their own address
                if c2 != cid:
                    t = t.replace(b2, "", 1)
            ps = [w for w in (words(x) for x in re.findall(r"<p\b[^>]*>(.*?)</p>", body, re.S)) if w]
            steps = [w for w in (words(x) for x in re.findall(r"<li\b[^>]*>(.*?)</li>", body, re.S)) if w]
            if cid.startswith("svc-"):
                desc = f"{ps[0]}: " + " ".join(steps[:3])
            elif cid.startswith("pd-"):
                when = re.search(r'<span class="pd-when">.*?</svg>(.*?)</span>', body, re.S)
                desc = f"{title}: {ps[0]}" + (f", {words(when.group(1))}" if when else "")
            else:
                desc = ps[0] if ps and len(ps[0]) > 30 else words(re.search(r'name="description" content="([^"]*)"', (d / "postal.html").read_text(encoding="utf-8")).group(1))
            addr = f"{base}{sub}/{name}"
            write(sub, name, own_page(t, base + sub, addr, title, cut(desc), crumb, home))
            made.append(addr)
            for o, ot in re.findall(r'<section class="op-p" data-o="([^"]+)" data-op-t="([^"]*)"', body):  # one page for each kind of the service, opened at it
                ot, b2 = html.unescape(ot), chosen(body, cid, o)
                pan = re.search(rf'<section class="op-p" data-o="{re.escape(o)}".*?</section>', b2, re.S).group(0)
                li = [words(z) for z in re.findall(r"<li\b[^>]*>(.*?)</li>", pan, re.S)]
                f = [re.sub(r"\s+", " ", words(z)) for z in re.findall(r"<dt>(?:<svg.*?</svg>)(.*?)</dt>", pan, re.S)]
                v = [words(z) for z in re.findall(r"<dd><b>(.*?)</b>", pan, re.S)]
                a2 = f"{addr}/{o}"
                write(f"{sub}/{name}", o, own_page(t.replace(body, b2, 1), base + sub, a2, ot, cut(f"{ot}. ".replace(". ", "। ") + "। ".join(f"{q}: {w}" for q, w in zip(f, v)) + "। " + " ".join(li[:2]) if ne else f"{ot}. " + ". ".join(f"{q}: {w}" for q, w in zip(f, v)) + ". " + " ".join(li[:2])), crumb, home))
                made.append(a2)
    text = (d / "forms.html").read_text(encoding="utf-8")
    F = json.loads((ROOT / "src/home/data/forms/forms.json").read_text(encoding="utf-8"))
    crumb = title_of(text)
    offices = {o["id"]: o[lang] for o in F["offices"]}
    for f in F["forms"]:
        addr = f"{base}forms/{f['id']}"
        assert f'href="{addr}"' in text, addr
        office = f["office_name"][lang] if f.get("office_name") else ", ".join(offices[o] for o in f["offices"])
        tail = "यहीँ भरेर छाप्न वा PDF र Word मा राख्न मिल्छ।" if ne else "Fill it in here, then print it or save it as PDF or Word."
        desc = f"{f['use'][lang]}। {office}। {tail}" if ne else f"{f['use'][lang]}. {office}. {tail}"
        t = own_page(text, base + "forms", addr, f["title"][lang], cut(desc, 200), crumb, home)
        blank = f'<noscript><p class="wrap"><a href="/assets/forms/blank/{f["id"]}.pdf">{esc(f["title"][lang])} (PDF)</a></p></noscript>'
        t = t.replace('<main id="main">', '<main id="main">' + blank, 1)
        write("forms", f["id"], t)
        made.append(addr)
    for p, spots in SPOTS.items():
        text = (d / (p + ".html")).read_text(encoding="utf-8")
        for x in spots:
            assert f'id="{x}"' in text
            write(p, x, text)  # the same page, opened at that place; its canonical address is the page's own
    return made


def not_found():
    """404.html, shown for any address that does not exist: the site's own header, menu and footer (from the Contact page), both languages, no address of its own."""
    t = (ROOT / "ne/contact.html").read_text(encoding="utf-8")
    ic = lambda n: f'<svg class="i" aria-hidden="true" focusable="false"><use href="#i-{n}"/></svg>'
    head, rest = t[:t.index("<body")], t[t.index("<body"):]
    old = re.search(r"<title>(.*?)</title>", head, re.S).group(1)
    head = re.sub(r'<link rel="(?:canonical|alternate|image_src)"[^>]*>|<meta (?:property="og:|name="(?:twitter:|robots|description))[^>]*>\n?|<script type="application/ld\+json">.*?</script>', "", head, flags=re.S)
    head = head.replace(STRIP, "").replace(f"<title>{old}</title>", '<title>पृष्ठ भेटिएन · Page not found · GovTech Nepal</title>\n<meta name="robots" content="noindex">')
    head = head.replace("<head>", "<head>\n" + SLASH.strip(), 1)
    links = (("/ne/", "home", "गृहपृष्ठ"), ("/ne/services", "card", "सेवा"), ("/ne/forms", "doc", "निवेदन फाराम"), ("/ne/websites", "federal", "सरकारी कार्यालय"))
    main = ('<main id="main">\n<section class="view" data-view="404"><header class="ph"><div class="wrap ph-in"><div class="ph-t">'
            '<h1><span>पृष्ठ भेटिएन</span></h1><p class="ph-ne" lang="en">Page not found</p>'
            '<p class="ph-blurb">यो ठेगानामा कुनै पृष्ठ छैन। ठेगाना फेरिएको वा गलत टाइप भएको हुन सक्छ।</p>'
            '<p class="ph-ne" lang="en">There is no page at this address. <a href="/?lang=en">Go to the English home page</a>.</p></div></div></header>'
            '<div class="wrap pb"><p class="cta">' + "".join(f'<a class="btn line" href="{u}">{ic(n)}{w}</a>' for u, n, w in links) + "</p></div></section>\n")
    a, b = rest.index("<main"), rest.index("</main>")
    rest = rest[:a] + main + rest[b:]
    rest = rest.replace(' aria-current="page"', "").replace('class="mega on"', 'class="mega"').replace('class="sheet on"', 'class="sheet"').replace('data-page="contact"', 'data-page="404"', 1).replace('href="/contact?lang=en"', 'href="/?lang=en"')
    new = icons(head + rest)
    i = new.index("window.GTN=") + len("window.GTN=")
    T, n = json.JSONDecoder().raw_decode(new[i:])
    T["cl"] = {k: v for k, v in T["cl"].items() if k in ("b", "v")}
    new = new[:i] + json.dumps(T, ensure_ascii=False).replace("</", "<\\/") + new[i + n:]
    assert "/ne/contact\"" not in new.split("<body")[0] and "epalOS" not in new and "\u2014" not in main
    (ROOT / "404.html").write_text(new, encoding="utf-8")


def main():
    skip = ("extension/", "demo/", "src/", "assets/", "downloads/", "feed/")
    files = [f for f in ROOT.rglob("*.html") if not str(f.relative_to(ROOT)).replace("\\", "/").startswith(skip) and ".git" not in f.parts]
    made_dirs = tuple(f"{l}{s}/" for l in ("", "ne/") for s in ("services", "data", "forms")) + tuple(f"{l}{p}/{x}.html" for l in ("", "ne/") for p, xs in SPOTS.items() for x in xs)
    # the version every page carries: the offline copy's name, new with every change of the pages (see home.js)
    ver = re.search(r"const CACHE = '(gtn-[0-9a-f]+)';", (ROOT / "sw.js").read_text(encoding="utf-8")).group(1)
    n = 0
    f = ROOT / "extension/privacy/index.html"  # the extension's privacy page keeps its words and address; only the icon links change
    f.write_text(icons(f.read_text(encoding="utf-8")), encoding="utf-8")
    for f in files:
        rel = str(f.relative_to(ROOT)).replace("\\", "/")
        if rel.startswith(made_dirs):
            continue
        text = f.read_text(encoding="utf-8")
        here = rel.rsplit("/", 1)[0] + "/" if "/" in rel else ""
        own = clean(LIVE + rel)[len(LIVE) - 1:]
        base = "/ne/" if rel.startswith("ne/") else "/"
        new = page(text, here, own)
        if "forms.html" in rel and rel in ("forms.html", "ne/forms.html"):  # a form's tile opens the form; without scripts its page has the empty PDF
            new = re.sub(r'(data-form="([a-z0-9-]+)"[^>]*? href=")/assets/forms/blank/\2\.pdf"', lambda m: f'{m.group(1)}{base}forms/{m.group(2)}"', new)
        title = html.unescape(re.search(r"<title>(.*?)</title>", new, re.S).group(1)) if "<title>" in new else ""
        new = config(new, own, here, base, title, SPOTS.get(own[len(base):]), ver)
        new = icons(new)
        if "l.replace(u+" not in new:
            new = carry(new)
        if STRIP.strip() not in new and "<head>" in new and rel != "404.html":
            new = new.replace("<head>\n", "<head>\n" + STRIP, 1) if "<head>\n" in new else new.replace("<head>", "<head>" + STRIP.strip(), 1)
        if new != text:
            f.write_text(new, encoding="utf-8")
            n += 1
    for f, base in ((ROOT / "o/t.js", "/"), (ROOT / "ne/o/t.js", "/ne/")):
        if f.exists():
            text = f.read_text(encoding="utf-8")
            f.write_text(config(text, "", base[1:] + "o/", base, "", None, ver), encoding="utf-8")
    items = item_pages("en") + item_pages("ne")

    m = ROOT / "site.webmanifest"  # the app's shortcuts
    w = json.loads(m.read_text(encoding="utf-8"))
    for s in w.get("shortcuts", []):
        s["url"] = resolve(s["url"], "")
        for i in s.get("icons", []):
            i["src"] = "/" + i["src"].lstrip("/")
    w["icons"] = [{"src": f"/assets/icon-{k}{z}.png?v={ICON}", "sizes": f"{z}x{z}", "type": "image/png", "purpose": p} for k, p in (("", "any"), ("maskable-", "maskable")) for z in (192, 512)]
    m.write_text(json.dumps(w, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    sm = ROOT / "sitemap.xml"
    urls = [clean(u) for u in re.findall(r"<loc>(.*?)</loc>", sm.read_text(encoding="utf-8"))]
    urls = list(dict.fromkeys(urls + [LIVE + a[1:] for a in items]))
    sm.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    print("clean addresses:", n, "pages,", len(items), "pages of cards and forms,", len(urls), "in the sitemap")


main()
not_found()
