"""Makes the finished pages easy for search engines to find and read. The last step of the build, after clean_urls.py:

    python3 src/seo.py <site root>

It changes only the built pages (and writes districts/, offices/, the per-form data files, the home page's search index file and the
sitemaps). Running it twice changes nothing more. Needs home.js and forms.js with the changes of patch_js.py. Standard library only.

What it does, in order:
  own_cards    services/<id>, services/<id>/<kind>, data/<id>: the card is the page, under its own heading
  forms        forms/<id>: that form's own words, office, law and source, and only that form's data
  offices      o/<id>: title that says what the page has, way back up, other names people use, offices nearby and of the same kind
  systems      systems/<id>: title and description
  places       districts, districts/<slug>, offices, offices/<kind>: new pages, from the same data as the cards
  tops         main pages: titles, descriptions, lists of links to the new pages
  common       every page: English stays English for a reader who comes from a search or from the site itself; old copies point to the new page
  sitemaps     sitemap.xml (an index) and one sitemap for each kind of page, with the day each page's text last changed
"""
import collections
import datetime
import hashlib
import html
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seo_text as X  # noqa: E402
import tree  # noqa: E402  (which office works under which)
import look  # noqa: E402  (the calmer look; its first lines say how to go back)

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
LIVE = "https://govtechnepal.com"
LANGS = ("en", "ne")
esc = lambda s: html.escape(str(s), quote=True)
NEP = str.maketrans("0123456789", "०१२३४५६७८९")
B = {"en": "/", "ne": "/ne/"}
L = {"en": 0, "ne": 1}
SEP = '<span aria-hidden="true">/</span>'
asset_v = lambda name: hashlib.sha1((ROOT / name).read_bytes()).hexdigest()[:8]  # the same tag as asset_v() in home/build.py
sha = lambda b: hashlib.sha256(b if isinstance(b, bytes) else b.encode("utf-8")).hexdigest()


def num(n, lang):
    s = f"{n:,}" if isinstance(n, int) else str(n)
    return s.translate(NEP) if lang == "ne" else s


def T(lang, en, ne):
    return ne if lang == "ne" else en


def folder(lang):
    return ROOT / B[lang][1:]


def read(p):
    return p.read_text(encoding="utf-8")


def write(p, t):
    p.parent.mkdir(parents=True, exist_ok=True)
    if not p.exists() or p.read_text(encoding="utf-8") != t:
        p.write_text(t, encoding="utf-8")


def words(x):
    x = re.sub(r"<(script|style|svg)\b.*?</\1>", "", x, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip()


def cut(s, n=158):
    """Whole sentences while they fit, else whole words."""
    s = s.strip()
    if len(s) <= n:
        return s
    ends = [m.end() for m in re.finditer(r"[.।](?=\s)", s[:n + 1])]
    if ends and ends[-1] > n * .55:
        return s[:ends[-1]]
    return s[:n].rsplit(" ", 1)[0].rstrip(" ,;:।.(") + "…"


# ------------------------------------------------------------------ the head of a page
def split(t):
    i = t.index("</head>")
    return t[:i], t[i:]


def get(head, what):
    m = re.search(r"<title>(.*?)</title>" if what == "title" else r'<meta name="description" content="([^"]*)"', head, re.S)
    return html.unescape(m.group(1)) if m else ""


def set_title(t, new):
    head, body = split(t)
    old = get(head, "title")
    head = re.sub(r"<title>.*?</title>", lambda m: f"<title>{esc(new)}</title>", head, count=1, flags=re.S)
    head = re.sub(r'(<meta (?:property="og:title"|name="twitter:title"|property="og:image:alt"|name="twitter:image:alt") content=")[^"]*"', lambda m: m.group(1) + esc(new) + '"', head)
    # the scripts put this title back when a pop-up closes
    a, b = json.dumps(old, ensure_ascii=False), json.dumps(new, ensure_ascii=False)
    return head + "" + re.sub(r'("cl": \{[^{}]*?"t": )' + re.escape(a), lambda m: m.group(1) + b, body, count=1)


def set_desc(t, new):
    head, body = split(t)
    head = re.sub(r'(<meta (?:property="og:description"|name="twitter:description"|name="description") content=")[^"]*"', lambda m: m.group(1) + esc(new) + '"', head)
    return head + body


def set_ld(t, graph):
    head, body = split(t)
    s = '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"
    if "application/ld+json" in head:
        head = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: s, head, count=1, flags=re.S)
    else:
        head += s + "\n"
    return head + body


def brand(title, lang, most=66):
    """The site's name after the title where there is room; search results show the site's name above the title anyway."""
    full = f"{title} · {X.SITE[L[lang]]}"
    return full if len(full) <= most else title


def crumbs_ld(items):
    """items: (name, address from the root) from the home page down to the page itself."""
    return {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": LIVE + a} for i, (n, a) in enumerate(items)]}


def web_page(addr, title, desc, lang, kind="WebPage", **more):
    return {"@type": kind, "@id": LIVE + addr, "url": LIVE + addr, "name": title, "description": desc, "inLanguage": lang, "isPartOf": {"@id": LIVE + "/#site"}, **more}


def css(t):
    """pages.css on the pages that need it."""
    if "/pages.css" in t:
        return re.sub(r"/pages\.css\?v=\w+", f"/pages.css?v={CSSV}", t)
    return t.replace("</head>", f'<link rel="stylesheet" href="/pages.css?v={CSSV}">\n</head>', 1)


def home_name(lang):
    return T(lang, "Home", "गृहपृष्ठ")


def crumbs_html(items):
    home = '<svg class="i" aria-hidden="true" focusable="false"><use href="#i-home"/></svg>'
    return '<p class="crumbs">' + SEP.join(f'<a href="{esc(a)}">{home if a in B.values() else ""}{esc(n)}</a>' if a else f"<span>{esc(n)}</span>" for n, a in items) + "</p>"


# ------------------------------------------------------------------ cards that are a page: services and figures
def own_cards(lang):
    d, base, n = folder(lang), B[lang], 0
    for sub in ("services", "data"):
        up = T(lang, {"services": "Services", "data": "Public data"}[sub], {"services": "सेवा", "data": "तथ्याङ्क"}[sub])
        for f in sorted((d / sub).rglob("*.html")):
            t = read(f)
            key = str(f.relative_to(d / sub))[:-5].replace("\\", "/")
            addr = f"{base}{sub}/{key}"
            if "data-sp-one" not in t:
                t = one_card(t, lang, sub, key, addr, up)
            t = card_head(t, lang, sub, key, addr, up)
            write(f, t)
            n += 1
    return n


def one_card(t, lang, sub, key, addr, up):
    a, b = t.index('<main id="main">') + len('<main id="main">'), t.index("</main>")
    main = t[a:b]
    st = main.index('<div class="sp-store" data-sp-store')
    art = re.search(r'<article class="sp[^"]*".*?</article>', main[st:], re.S)
    store = re.match(r'<div class="sp-store" (data-sp-store(?:="[^"]*")?)>', main[st:]).group(1)
    card = art.group(0)
    kind = key.split("/")[1] if "/" in key else ""
    name = html.unescape(re.search(r'data-sp-t="([^"]*)"', card).group(1))
    if kind:
        name = html.unescape(re.search(rf'data-o="{re.escape(kind)}" data-op-t="([^"]*)"', card).group(1))
    if "dlg-h" not in card:  # the look-ups have a heading of their own form
        card = re.sub(r"<h3>(.*?)</h3>", r'<h2 class="dlg-h">\1</h2>', card, count=1, flags=re.S)
    assert card.count('<h2 class="dlg-h"') == 1, key
    card = re.sub(r'<h2 class="dlg-h"([^>]*)>.*?</h2>', lambda m: f'<h1 class="dlg-h"{m.group(1)}>{esc(name)}</h1>', card, count=1, flags=re.S)
    if sub == "services":
        groups = "".join(re.findall(r'<section class="sg-grp">.*?</section>', main[:st], re.S))
        assert groups
        rest = f'<div class="wrap pb one-more"><h2 class="one-h">{T(lang, "Other services", "अरू सेवा")}</h2>{groups}</div>'
    else:
        rest = f'<div class="wrap pb one-more"><p class="cta"><a class="btn line" href="{B[lang]}data">{T(lang, "All public figures", "सबै सार्वजनिक तथ्याङ्क")}</a></p></div>'
    trail = [(home_name(lang), B[lang]), (up, f"{B[lang]}{sub}")]
    if kind:
        trail.append((html.unescape(re.search(r'data-sp-t="([^"]*)"', card).group(1)), f"{B[lang]}{sub}/{key.split('/')[0]}"))
    trail.append((name if not kind else html.unescape(re.search(rf'data-o="{re.escape(kind)}" data-op-t="[^"]*"[^>]*>\s*<h3[^>]*>(.*?)</h3>', card, re.S).group(1)), ""))
    new = f'\n<div class="wrap one">{crumbs_html(trail)}<div class="sp-one" {store} data-sp-one>{card}</div></div>\n{rest}\n'
    return css(t[:a] + new + t[b:])


NOT_PUB = ("Not published", "प्रकाशित छैन", "तोकिएको छैन", "उल्लेख छैन")


def card_head(t, lang, sub, key, addr, up):
    card = re.search(r'<article class="sp[^"]*".*?</article>', t, re.S).group(0)
    h1 = words(re.search(r'<h1 class="dlg-h"[^>]*>(.*?)</h1>', card, re.S).group(1))
    office = re.search(r'<p class="(?:dlg-sub|pd-of)">(.*?)</p>|<span class="dx-t">.*?<small>(.*?)</small>', card, re.S)
    office = words(re.sub(r'<a class="pd-oc".*?</a>', "", office.group(1) or office.group(2), flags=re.S)) if office else ""
    trail = [(home_name(lang), B[lang]), (up, f"{B[lang]}{sub}")]
    if "/" in key:
        trail.append((html.unescape(re.search(r'data-sp-t="([^"]*)"', card).group(1)), f"{B[lang]}{sub}/{key.split('/')[0]}"))
    trail.append((h1, addr))
    li = lambda x: [words(z) for z in re.findall(r"<li\b[^>]*>(.*?)</li>", x, re.S)]
    if sub == "services":
        tt = (X.SERVICES.get(key) or (None, None))[L[lang]] or h1
        if "/" in key:
            o = key.split("/")[1]
            pan = re.search(rf'<section class="op-p" data-o="{re.escape(o)}".*?</section>', card, re.S).group(0)
            facts = [(words(a), words(b)) for a, b in re.findall(r"<dt>(.*?)</dt><dd><b>(.*?)</b>", pan, re.S)]
            facts = [f"{a}: {b}" for a, b in facts if b not in NOT_PUB]
            s = T(lang, ". ", "। ")
            desc = s.join([h1] + facts) + T(lang, ".", "।") + " " + " ".join(li(pan))
            m = re.search(r'<p class="svc-sum"[^>]*>(.*?)</p>', card, re.S)
            if len(desc) < 110 and m:
                desc += " " + words(m.group(1))
            desc = desc.replace("?.", "?").replace("?।", "?")
        else:
            m = re.search(r'<p class="(?:svc-sum|dx-sum)"[^>]*>(.*?)</p>', card, re.S)
            ps = [w for w in (words(z) for z in re.findall(r"<p\b(?! class=\"(?:dlg-sub|op-q))[^>]*>(.*?)</p>", card, re.S)) if len(w) > 30]
            lead = words(m.group(1)) if m else (ps[0] if ps else get(split(t)[0], "desc"))
            kinds = re.findall(r'<a class="[^"]*op-a"[^>]*><b>(.*?)</b><small>(.*?)</small>', card, re.S)
            kinds = [f"{words(a)} ({words(b)})" for a, b in kinds if words(b) and not any(q in words(b) for q in NOT_PUB)]
            desc = lead + (" " + T(lang, "", "") + "; ".join(kinds[:3]) + T(lang, ".", "।") if kinds else " " + " ".join(li("".join(re.findall(r'<ul class="svc-list[^"]*">.*?</ul>', card, re.S)))[:2]))
        extra = {"@type": "GovernmentService", "@id": LIVE + addr + "#service", "name": h1, "areaServed": {"@type": "Country", "name": "Nepal"}, "mainEntityOfPage": LIVE + addr}
        if office:
            extra["provider"] = {"@type": "GovernmentOrganization", "name": office}
    else:
        tt = (X.DATA.get(key) or (None, None))[L[lang]] or h1 + X.DATA_TAIL[L[lang]]
        when = re.search(r'<span class="pd-when">(.*?)</span>', card, re.S)
        when = words(when.group(1)) if when else ""
        big = [f"{words(a)}: {words(b)}" for b, a in re.findall(r"<li><b>(.*?)</b><span>(.*?)</span>", card, re.S)]
        desc = f"{h1}: " + "; ".join(big[:2]) + (T(lang, ". ", "। ") if big else "") + ", ".join(v for v in (office, when) if v) + T(lang, ". With the source and exact figures.", "। स्रोत र ठ्याक्कै अङ्कसहित।")
        src = re.search(r'<p class="pd-src">.*?<a href="([^"]+)"', card, re.S)
        extra = {"@type": "Dataset", "@id": LIVE + addr + "#data", "name": tt, "description": cut(desc, 400) if len(desc) >= 50 else desc, "url": LIVE + addr, "inLanguage": lang, "isAccessibleForFree": True, "creator": {"@type": "Organization", "name": office}}
        if when:
            extra["temporalCoverage"] = when
        if src:
            extra["isBasedOn"] = html.unescape(src.group(1))
    desc = cut(re.sub(r"\s+", " ", desc))
    t = set_desc(set_title(t, brand(tt, lang)), desc)
    t = set_ld(t, [web_page(addr, tt, desc, lang, mainEntity={"@id": extra["@id"]}), extra, crumbs_ld(trail)])
    if (sub, key) == ("services", "postal"):  # the same finder as the postal codes page, which has every code
        t = t.replace(f'<link rel="canonical" href="{LIVE}{addr}">', f'<link rel="canonical" href="{LIVE}{B[lang]}postal">')
    return t


# ------------------------------------------------------------------ forms
TOK = re.compile(r"\[(#?[a-z~][a-z0-9]*)\|([^\]|]*)(?:\|([^\]|]*))?(?:\|([^\]]*))?\]|\{([^}]+)\}|\*\*|__")


def form_line(s):
    m = re.match(r"([a-z]+)([\d.]*)(?:>([\d.]+))?: ?", s)
    fl, s = (m.group(1), s[m.end():]) if m else ("l", s)

    def tok(m):
        k = m.group(1)
        if m.group(5):
            return m.group(5)
        if not k:
            return ""
        if k == "x":
            return "☐"
        if k == "o":
            return "☐ " + (m.group(3) or "")
        return "…………"
    x = re.sub(r"\s+", " ", TOK.sub(tok, s)).strip()
    if not x or x == "…………":
        return ""
    return f'<p{" class=c" if "c" in fl else ""}>{"<b>" if "b" in fl else ""}{esc(x)}{"</b>" if "b" in fl else ""}</p>'


def form_body(b, lang, office):
    out = []
    for x in b:
        if isinstance(x, str):
            out.append("" if x == "---" else form_line(x))
        elif isinstance(x, dict):
            if "bar" in x:
                out.append(f"<p class=c><b>{esc(x['bar'])}</b></p>")
            for k in ("office", "box"):
                if k in x:
                    out.append(form_body(x[k], lang, office))
            for c in x.get("cols", []):
                out.append(form_body(c[1], lang, office))
            for r in x.get("table", {}).get("rows", []):
                for c in r:
                    out.append(form_body([c] if isinstance(c, str) else c.get("c", []) if isinstance(c, dict) else c, lang, office))
    return "".join(out)


FORM_KIND = {}


def forms(lang):
    d, base = folder(lang), B[lang]
    F = json.loads(read(ROOT / "src/home/data/forms/forms.json"))
    raw = read(ROOT / "assets/forms/forms-data.js")
    D, _ = json.JSONDecoder().raw_decode(raw[raw.index("{"):])
    slim = {f["id"]: f for f in D["forms"]}
    offs = {o["id"]: o for o in F["offices"]}
    by = collections.defaultdict(list)
    for f in F["forms"]:
        by[f["group"]].append(f)
    for f in F["forms"]:
        p = d / "forms" / (f["id"] + ".html")
        t = read(p)
        k, name, addr = L[lang], f["title"][lang], f"{base}forms/{f['id']}"
        js = "window.GTNFormsData=" + json.dumps({"read": D.get("read", {}), "offices": [o for o in D["offices"] if o["id"] in f["offices"]], "forms": [slim[f["id"]]]}, ensure_ascii=False, separators=(",", ":")) + ";\n"
        write(ROOT / "assets/forms/d" / (f["id"] + ".js"), js)
        office = f["office_name"][lang] if f.get("office_name") else ", ".join(offs[o][lang] for o in f["offices"])
        where = office if f.get("office_name") else ", ".join(f'<a href="{base}offices/{FORM_KIND[o]}">{esc(offs[o][lang])}</a>' if o in FORM_KIND else esc(offs[o][lang]) for o in f["offices"])
        rows = [(T(lang, "Goes to", "बुझाउने ठाउँ"), where)]
        for key, lab in (("law", ("Law", "कानून")), ("clause", ("Format", "ढाँचा")), ("version", ("Version", "संस्करण"))):
            if f.get(key):
                rows.append((lab[k], esc(f[key][lang])))
        if f.get("official"):
            rows.append((T(lang, "Source", "स्रोत"), f'<a href="{esc(f["official"]["url"])}" rel="noopener" target="_blank">{esc(f["official"]["host"][lang])}</a>'))
        rel = [g for g in by[f["group"]] if g["id"] != f["id"]]
        i = [g["id"] for g in by[f["group"]]].index(f["id"])
        rel = (rel[i:] + rel[:i])[:8]
        gname = F["groups"].get(f["group"], {}).get(lang, "")
        other = T(lang, "ne", "en")
        relh = (f'<nav class="wrap ff-rel" data-rel aria-label="{T(lang, "Related forms", "सम्बन्धित फाराम")}"><h2>{T(lang, "Related forms", "सम्बन्धित फाराम")}</h2><ul class="lk">'
                + "".join(f'<li><a href="{base}forms/{g["id"]}">{esc(g["title"][lang])}</a></li>' for g in rel) + f'</ul><p class="cta"><a class="btn line" href="{base}forms">{T(lang, "All forms", "सबै फाराम")}</a></p></nav>')
        v = re.search(r'data-forms data-lang="\w+" data-assets="/assets/" data-v="(\w*)"', t) or re.search(r'data-v="(\w*)" data-one', t)
        body = (f'<div class="wrap op fs" data-forms data-lang="{lang}" data-assets="/assets/" data-v="{v.group(1)}" data-one>'
                + crumbs_html([(home_name(lang), base), (T(lang, "Application forms", "निवेदन फाराम"), base + "forms"), (name, "")])
                + f'<h1>{esc(name)}</h1><p class="oc-alt" lang="{other}">{esc(f["title"][other])}</p><p class="fs-use">{esc(f["use"][lang])}</p>'
                + f'<p class="op-more"><a class="btn primary" href="/assets/forms/blank/{f["id"]}.pdf">{T(lang, "Empty form (PDF)", "खाली फाराम (PDF)")}</a></p>'
                + '<dl class="oc-dl">' + "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows) + "</dl>"
                + (f'<p class="fs-note">{esc(f["note"][lang])}</p>' if f.get("note") else "")
                + (f'<p class="op-more"><a class="btn line" href="{f["go"]["u"][lang]}">{esc(f["go"]["t"][lang])}</a></p>' if f.get("go") else "")
                + f'<h2>{T(lang, "What the form says", "फाराममा लेखिएको कुरा")}</h2><div class="fs-sheet" lang="ne">{form_body(f["body"], lang, False)}</div></div>{relh}')
        a, b = t.index('<main id="main">') + len('<main id="main">'), t.index("</main>")
        run = "".join(re.findall(r'<script src="/(?:assets/forms/|forms\.js)[^>]*></script>', t[a:b]))
        assert run.count("<script") == 2, addr
        t = t[:a] + "\n" + body + "\n" + run + "\n" + t[b:]
        t = re.sub(r'src="/assets/forms/(?:forms-data|d/[a-z0-9-]+)\.js\?v=\w+"', f'src="/assets/forms/d/{f["id"]}.js?v={sha(js)[:8]}"', t)
        has = re.search("निवेदन|फाराम|दरखास्त|अनुसूची|फारम", name) if lang == "ne" else re.search(r"form|application", name, re.I)
        tt = name + ("" if len(name) > 52 else T(lang, ": form to fill in, PDF" if not has else ": fill in online, PDF", ": फाराम र PDF" if not has else ": ढाँचा र PDF"))
        s = T(lang, ". ", "। ")
        desc = cut(s.join(x.rstrip(" .।") for x in (f["use"][lang], office, T(lang, "Fill it in here, then print it or save it as PDF or Word", "यहीँ भरेर छाप्न वा PDF र Word मा राख्न मिल्छ"))) + s.strip())
        t = set_desc(set_title(t, brand(tt, lang)), desc)
        t = set_ld(t, [web_page(addr, name, desc, lang, dateModified=f.get("read") or F["updated"]), crumbs_ld([(home_name(lang), base), (T(lang, "Application forms", "निवेदन फाराम"), base + "forms"), (name, addr)])])
        write(p, css(t))
    return len(F["forms"])


# ------------------------------------------------------------------ the offices, from the data behind the cards
def load():
    s = read(ROOT / "offices.js")
    a = "window.GTN_DATA="
    return json.JSONDecoder().raw_decode(s[s.index(a) + len(a):])[0]


GENERIC = re.compile(r"(Rural municipality|Municipality) in ")
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


class Dir:
    def __init__(self):
        D = load()
        self.off, self.groups = D["offices"], D["groups"]
        self.under = D.get("under", {}).get("u", {})  # what stands under an office, counted by tree.py
        self.d = {x[0]: x for x in D["places"]["d"]}
        self.pv = D["places"]["pv"]
        self.pvi = {p[0]: i for i, p in enumerate(self.pv)}
        self.kind = {}      # number of the group -> slug, for the groups with a page
        self.kinds = {}     # slug -> group number
        n = collections.Counter(o["g"] for o in self.off)
        for i, g in enumerate(self.groups):
            if g[0] in X.KINDS and n[i] >= 3:
                k = g[4] if len(g) > 4 else slug(g[0])
                self.kind[i], self.kinds[k] = k, i
                if X.KINDS[g[0]][2]:
                    FORM_KIND[X.KINDS[g[0]][2]] = k
        self.byd, self.byk = collections.defaultdict(list), collections.defaultdict(list)
        rank = lambda o: (self.groups[o["g"]][3] if len(self.groups[o["g"]]) > 3 else -1 if o["c"] == "local" else 99, o["n"][0])
        for o in sorted(self.off, key=rank):
            if o.get("d"):
                self.byd[o["d"]].append(o)
            if o["g"] in self.kind:
                self.byk[o["g"]].append(o)
        for v in self.byk.values():
            v.sort(key=lambda o: (self.pvi.get(o.get("p"), 9), self.d[o["d"]][1] if o.get("d") else "", o["n"][0]))

    def names(self, o, lang):
        en, ne = o["n"][0] or "", o["n"][1] or ""
        gen = bool(GENERIC.match(en))
        a, b = ((ne or en), ("" if gen else en)) if lang == "ne" or (gen and ne) else ((en or ne), ne)
        return a, ("" if a == b else b)

    def dname(self, s, lang):
        return self.d[s][1 + L[lang]]

    def pname(self, p, lang):
        return self.pv[self.pvi[p]][1 + L[lang]] if p in self.pvi else ""

    def kname(self, g, lang):
        return X.KINDS[self.groups[g][0]][0][L[lang]]


host = lambda u: re.sub(r"^www\.", "", re.sub(r"^[a-z]+://", "", u).split("/")[0])
# "also called" stands on an office's own page only where every office of the kind really goes by that name
AKA = {"District Administration Office", "Area Administration Office", "District Coordination Committee", "Customs Office", "Inland Revenue Office", "District Treasury and Controller Office",
       "Land Administration Office", "Survey Office", "Transport Management Office", "Prison Office", "Immigration Office", "Post Office", "Electricity Office", "Nepal Telecom Office"}


def has_what(o, lang):
    """What the page has, for its title."""
    w = [T(lang, e, n) for k, e, n in (("ph", "phone", "फोन"), ("em", "email", "इमेल"), ("w", "website", "वेबसाइट")) if o.get(k)]
    if not w:
        return T(lang, "contact", "सम्पर्क") if o.get("pe") or o.get("co") or o.get("tf") else ""
    if len(w) == 1:
        return T(lang, "phone number" if o.get("ph") else w[0], "फोन नम्बर" if o.get("ph") else w[0])
    return (", ".join(w[:-1])) + T(lang, " and ", " र ") + w[-1]


def bare(o):
    return not any(o.get(k) for k in ("ph", "em", "w", "pe", "co", "tf", "a"))


def date(o, lang):
    y, m, d = o["ro"].split("-")
    M = T(lang, "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec", "जनवरी फेब्रुअरी मार्च अप्रिल मे जुन जुलाई अगस्ट सेप्टेम्बर अक्टोबर नोभेम्बर डिसेम्बर").split()
    return f"{int(d)} {M[int(m) - 1]} {y}" if lang == "en" else f"{y} {M[int(m) - 1]} {int(d)}".translate(NEP)


def around(lst, o, n):
    """The next n of a list after o, going round: so every office is linked from others of its list."""
    i = next(i for i, x in enumerate(lst) if x["i"] == o["i"])
    return (lst[i + 1:] + lst[:i])[:n]


def offices(lang, D):
    d, base, k = folder(lang) / "o", B[lang], L[lang]
    seen = collections.Counter(D.names(o, lang)[0] for o in D.off)
    done = set()
    n = 0
    for o in D.off:
        p = d / (o["i"] + ".html")
        t = read(p)
        name, alt = D.names(o, lang)
        dn = D.dname(o["d"], lang) if o.get("d") else ""
        pn = D.pname(o.get("p"), lang)
        addr = f"{base}o/{o['i']}"
        kd = D.kind.get(o["g"])
        # the way up
        trail = [(home_name(lang), base)]
        if dn:
            trail.append((dn, f"{base}districts/{o['d']}"))
        if kd:
            trail.append((D.kname(o["g"], lang), f"{base}offices/{kd}"))
        if len(trail) == 1:
            trail += [(T(lang, "Offices and map", "कार्यालय र नक्सा"), base + "websites")]
        if dn or kd:
            t = re.sub(r'<p class="crumbs">.*?</p>', lambda m: crumbs_html(trail), t, count=1, flags=re.S)
        # title: the name, its place where the name alone could be another office's, and what the page has
        full = name
        if seen[name] > 1:
            extra = next((v for v in (dn, pn) if v and v not in name), "") or (alt if alt and lang == "en" else "") or (host(o["w"]) if o.get("w") else "")
            full = f"{name}, {extra}" if extra else name
            if full in done:
                full = f"{full} ({host(o['w']) if o.get('w') else o['i']})"
        done.add(full)
        what = has_what(o, lang)
        tt = brand(f"{full}: {what}" if what else full, lang)
        bits = [v for v in (f"{T(lang, 'phone', 'फोन')} {o['ph'][0][1]}" if o.get("ph") else "", f"{T(lang, 'email', 'इमेल')} {o['em'][0][1]}" if o.get("em") else "", f"{T(lang, 'website', 'वेबसाइट')} {host(o['w'])}" if o.get("w") else "") if v]
        where = ", ".join(v for v in (dn if dn not in name else "", pn if pn not in name else "") if v)
        aka = X.KINDS[D.groups[o["g"]][0]][1][k] if D.groups[o["g"]][0] in AKA else ""
        ne_aka = X.KINDS[D.groups[o["g"]][0]][1][1] if D.groups[o["g"]][0] in AKA else ""
        s = T(lang, ". ", "। ")
        desc = name + (", " + where if where else "") + ((": " + ", ".join(bits)) if bits else "") + s
        desc += (T(lang, f"Also called {aka}", f"अर्को नाम: {aka}") + s) if aka else ""
        desc += T(lang, f"From an official source, read on {date(o, lang)}.", f"आधिकारिक स्रोतबाट, {date(o, lang)} मा पढिएको।")
        desc = cut(desc)
        t = set_desc(set_title(t, tt), desc)
        # other names, offices nearby and of the same kind
        rel = ""
        if aka:
            both = f"{aka}, {ne_aka}" if lang == "en" and ne_aka else aka
            rel += f'<p class="rel-aka">{T(lang, "Also called", "अर्को नाम")}: {esc(both)}</p>'
        lk = lambda xs: '<ul class="lk">' + "".join(f'<li><a href="{base}o/{x["i"]}">{esc(D.names(x, lang)[0])}</a></li>' for x in xs) + "</ul>"
        if dn:
            xs = D.byd[o["d"]]
            if len(xs) > 1:
                rel += f'<h2>{T(lang, f"More offices in {dn}", f"{dn}का अरू कार्यालय")}</h2>' + lk(around(xs, o, 8))
                rel += f'<p class="cta"><a class="btn line sm" href="{base}districts/{o["d"]}">{T(lang, f"All {num(len(xs), lang)} offices in {dn}", f"{dn}का सबै {num(len(xs), lang)} कार्यालय")}</a></p>'
        if kd:
            xs = D.byk[o["g"]]
            rel += f'<h2>{T(lang, "More", "अरू")} {esc(D.kname(o["g"], lang) if lang == "ne" else D.kname(o["g"], lang)[0].lower() + D.kname(o["g"], lang)[1:])}</h2>' + lk(around(xs, o, 6))
            rel += f'<p class="cta"><a class="btn line sm" href="{base}offices/{kd}">{T(lang, f"All {num(len(xs), lang)} in one list", f"सबै {num(len(xs), lang)} एउटै सूचीमा")}</a></p>'
        else:
            xs = [x for x in D.off if x["g"] == o["g"]]
            if len(xs) > 1:
                rel += f'<h2>{T(lang, "Related offices", "सम्बन्धित कार्यालय")}</h2>' + lk(around(xs, o, 8))
        block = f'<section class="rel" data-rel-off>{rel}</section>' if rel else ""
        t = re.sub(r'<section class="rel" data-rel-off>.*?</section>', "", t, flags=re.S)
        t = t.replace("</article>", "</article>" + block, 1)
        head, body = split(t)
        old = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', head, re.S).group(1))
        ld = next(x for x in old.get("@graph", [old]) if x["@type"] == "GovernmentOffice")
        ld.pop("@context", None)
        ld["@id"] = LIVE + addr + "#office"
        ld["mainEntityOfPage"] = LIVE + addr
        t = set_ld(t, [web_page(addr, full, desc, lang, dateModified=o["ro"], mainEntity={"@id": ld["@id"]}), ld, crumbs_ld(trail + [(name, addr)])])
        rb = "noindex,follow" if bare(o) else "index,follow,max-image-preview:large"  # a page with no contact at all has nothing to offer yet
        t = re.sub(r'<meta name="robots" content="[^"]*">', f'<meta name="robots" content="{rb}">', t, count=1)
        write(p, css(t))
        n += 1
    return n


def systems(lang):
    base, n = B[lang], 0
    fs = [f for f in sorted((folder(lang) / "systems").glob("*.html")) if 'http-equiv="refresh"' not in read(f)]  # an old address that only leads on is left alone
    seen = collections.Counter(words(re.search(r"<h1[^>]*>(.*?)</h1>", read(f), re.S).group(1)) for f in fs)
    for f in fs:
        t = read(f)
        h = words(re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S).group(1))
        dd = dict((words(a), words(b)) for a, b in re.findall(r"<dt>(.*?)</dt><dd>(.*?)</dd>", t, re.S))
        office = dd.get(T(lang, "Office", "कार्यालय"), "")
        what = re.search(r'<p class="sy-what">(.*?)</p>', t, re.S)
        what = words(what.group(1)) if what else ""
        tt = f"{h}, {office}" if seen[h] > 1 and office else h
        if "btn primary" in t.split("<main", 1)[1] and len(tt) < 44:
            tt += T(lang, (": official link" if "Nepal" in tt else " (Nepal): official link"), ": आधिकारिक लिङ्क")
        s = T(lang, ". ", "। ")
        desc = cut(s.join(x.rstrip(" .।") for x in (f"{h}: {what}" if what else h, T(lang, f"Run by {office}", f"सञ्चालक: {office}") if office else "", T(lang, "With the official address and source", "आधिकारिक ठेगाना र स्रोतसहित")) if x) + s.strip())
        t = set_desc(set_title(t, brand(tt, lang)), desc)
        addr = f"{base}systems/{f.stem}"
        old = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S).group(1))
        pg = next(x for x in old["@graph"] if x["@type"] == "WebPage")
        pg.update(name=h, description=desc)
        t = set_ld(t, [pg, crumbs_ld([(home_name(lang), base), (T(lang, "Government systems", "सरकारी प्रणाली"), base + "systems"), (h, addr)])])
        write(f, t)
        n += 1
    return n


# ------------------------------------------------------------------ new pages: districts and kinds of offices
def shell(lang, path, title, desc, main, graph):
    """A new page in the frame of the offices page: same head, menus and footer."""
    base = B[lang]
    t = read(folder(lang) / "websites.html")
    t = t.split("<!--places-->")[0] + t.split("<!--/places-->")[1] if "<!--places-->" in t else t
    a, b = t.index('<main id="main">') + len('<main id="main">'), t.index("</main>")
    t = t[:a] + "\n" + main + "\n" + t[b:]
    head, body = split(t)
    for l in LANGS:
        head = head.replace(f'"{LIVE}{B[l]}websites"', f'"{LIVE}{B[l]}{path}"')
    head = re.sub(r'<link rel="stylesheet" href="/places\.css[^>]*>\n?', "", head.replace("/assets/og/websites-", "/assets/og/map-"))
    head = head.replace('location.replace("/ne/websites"+', f'location.replace("/ne/{path}"+')
    t = head + body
    other = T(lang, "ne", "en")
    t = re.sub(r'(<a class="lang" href=")[^"]*(")', rf'\g<1>{B[other]}{path}\2', t)
    t = t.replace('data-page="websites"', 'data-page="places"', 1).replace(' aria-current="page"', "")
    i = t.index("window.GTN=") + len("window.GTN=")
    G, n = json.JSONDecoder().raw_decode(t[i:])
    G["cl"] = {"b": base, "v": G["cl"]["v"], "p": f"{base}{path}", "t": title}
    t = t[:i] + json.dumps(G, ensure_ascii=False).replace("</", "<\\/") + t[i + n:]
    t = set_ld(set_desc(set_title(t, title), desc), graph)
    write(folder(lang) / (path + ".html"), css(t))


def told(d, name):
    """Whether the name already says the district, in whatever spelling the office uses."""
    f = lambda s: re.sub("(.)\\1", r"\1", re.sub("[\u200b-\u200d\u093c\u094d]", "", s.split(" (")[0].lower()).translate(str.maketrans("ीूशषवईऊणञँ", "िुससबइउननं")).replace("ङग", "ङ"))
    d, name = f(d), f(name)
    return d in name or d[:max(3, len(d) - 2)] in name


def row(o, D, lang, place=False):
    """One office in a list: its name, phone and website."""
    name = D.names(o, lang)[0]
    ph = next((x for x in o.get("ph", []) if x[1]), None) or next((x for x in o.get("tf", []) if x[1]), None)
    s = f'<li><a href="{B[lang]}o/{o["i"]}">{esc(name)}</a>'
    if place and o.get("d") and not told(D.dname(o["d"], lang), name):
        s += f' <small>{esc(D.dname(o["d"], lang))}</small>'
    if o["i"] in D.under:
        g = D.under[o["i"]]
        s += f' <a class="pl-u" href="{B[lang]}structure?{esc(g["at"])}">{esc(tree.said(g["n"], lang, lambda x: num(x, lang)))}</a>'
    if ph:
        ph = [ph[0], str(ph[1]).translate(str.maketrans("0123456789", "०१२३४५६७८९") if lang == "ne" else str.maketrans("०१२३४५६७८९", "0123456789")), ph[2]]
        s += f' <a class="pl-t" href="{esc(ph[2])}">{esc(ph[1])}</a>' if ph[2] else f' <span class="pl-t">{esc(ph[1])}</span>'
    if o.get("w"):
        s += f' <a class="pl-w" href="{esc(o["w"])}" rel="noopener{" nofollow" if o.get("wn") else ""}">{esc(host(o["w"]))}{" *" if o.get("wn") else ""}</a>'
        if o.get("wn"):
            s += f' <small class="oc-wn">* {esc(o["wn"][lang == "ne"])}</small>'
    return s + "</li>"


# short numbers for the phone list: office, number, and what answers there in the office's own words (empty: the office itself). A number the data no longer has is left out
SHORT = (("hello-sarkar", "1111", "Complaints about government services", "सरकारी सेवाबारे गुनासो"), ("police", "100", "Police control room", "प्रहरी कन्ट्रोल"), ("kathmandu", "101", "Fire brigade, Kathmandu", "दमकल, काठमाडौँ"),
         ("kathmandu", "102", "Ambulance, Kathmandu", "एम्बुलेन्स, काठमाडौँ"), ("pol-traffic-kathmandu-valley", "103", "Traffic police control, Kathmandu Valley", "ट्राफिक प्रहरी कन्ट्रोल, काठमाडौँ उपत्यका"),
         ("o-ncrc", "104", "Missing children", "बालबालिका खोजतलास"), ("ciaa", "107", "", ""), ("o-ncrc", "1098", "Child helpline", "बाल हेल्पलाइन"), ("nwc", "1145", "", ""), ("moha", "1112", "", ""), ("ndrrma", "1234", "", ""),
         ("o-apf", "1114", "", ""), ("ecn", "1102", "", ""), ("donidcr", "1147", "", ""), ("o-dohs", "1115", "", ""), ("o-dofe", "1140", "", ""), ("o-nepalconsular", "1152", "", ""), ("moewri", "1151", "", ""), ("erc", "1162", "", ""),
         ("o-doc", "1137", "", ""), ("ssf", "1116", "", ""), ("o-narc", "1135", "", ""), ("madhesi", "1148", "", ""), ("kathmandu", "1180", "Call centre, Kathmandu Metropolitan City", "कल सेन्टर, काठमाडौँ महानगरपालिका"))


PHONES = True  # the phone list and the poll of the year


def poll():
    """The yearly question. The voters' link is form_url in data/poll.json (a Google Form of NB's); while it is empty there is no poll on the site."""
    if not PHONES:
        return None
    p = ROOT / "src/home/data/poll.json"
    d = json.loads(read(p)) if p.exists() else {}
    return d if str(d.get("form_url") or "").startswith("https://docs.google.com/forms/d/e/") and "/edit" not in d["form_url"] else None


def poll_card(d, lang, full=False):
    qn = d["question" if lang == "en" else "question_ne"]
    how = T(lang, "The button opens Google Forms.", "बटनले गुगल फाराम खोल्छ।") + ("" if d.get("sign_in") else " " + T(lang, "No sign-in needed.", "साइन इन चाहिँदैन।"))
    btn = f'<a class="btn line" href="{esc(d["form_url"])}" rel="noopener" target="_blank">{T(lang, "Answer the question", "मत दिनुहोस्")}</a>'
    if not full:
        return (f'<!--poll--><section class="sec s-poll"><div class="wrap"><div class="poll"><div><h2>{T(lang, "Your turn", "तपाईंको मत")}</h2><p class="poll-q"><a href="{B[lang]}poll">{esc(qn)}</a></p><p class="poll-h">{how}</p></div>{btn}</div></div></section><!--/poll-->')
    return (f'<p class="pl-lead">{T(lang, "One question with these choices:", "एउटा प्रश्न, यी विकल्पसहित:")}</p><ul class="poll-l">' + "".join(f'<li>{esc(o["label" if lang == "en" else "label_ne"])}</li>' for o in d["options"])
            + f'</ul><p class="op-more">{btn}</p><p class="poll-h">{how} {T(lang, "No count is shown on this site.", "यस साइटमा मत सङ्ख्या देखाइँदैन।")}</p>')


def places(lang, D):
    base, k, made = B[lang], L[lang], []
    q = lambda n: num(n, lang)
    H = (home_name(lang), base)
    note = f'<p class="pl-note">{T(lang, "Phone numbers and websites come from official sources; each office page names its source and the day it was read. Some offices are not in yet.", "फोन नम्बर र वेबसाइट आधिकारिक स्रोतबाट लिइएका हुन्; हरेक कार्यालयको पृष्ठमा स्रोत र पढिएको मिति छ। केही कार्यालय आउन बाँकी छन्।")}</p>'
    DI, OI = (T(lang, "Districts", "जिल्ला"), base + "districts"), (T(lang, "Kinds of offices", "कार्यालयका किसिम"), base + "offices")

    def page(path, h1, title, desc, trail, inner, items):
        addr = base + path
        main = f'<div class="wrap op pl">{crumbs_html(trail[:-1] + [(trail[-1][0], "")])}<h1>{esc(h1)}</h1>{inner}{note}</div>'
        graph = [web_page(addr, h1, desc, lang, kind="CollectionPage", mainEntity={"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": LIVE + u, "name": n} for i, (n, u) in enumerate(items[:100])]}), crumbs_ld(trail)]
        shell(lang, path, brand(title, lang), cut(desc), main, graph)
        made.append(addr)

    # one page for each district
    for s, x in D.d.items():
        xs, dn, pn = D.byd[s], x[1 + k], D.pv[x[3]][1 + k]
        ph = sum(bool(o.get("ph")) for o in xs)
        secs, jump = "", ""
        groups = collections.OrderedDict()
        for o in xs:
            groups.setdefault("local" if o["c"] == "local" else o["g"], []).append(o)
        for g, os_ in groups.items():
            gn = T(lang, "Local levels", "स्थानीय तह") if g == "local" else D.kname(g, lang) if g in D.kind else D.groups[g][k]
            link = f'<a href="{base}offices/{D.kind[g]}">{esc(gn)}</a>' if g in D.kind else esc(gn)
            secs += f'<section><h2>{link} <span class="count">{q(len(os_))}</span></h2><ul class="pl-l">' + "".join(row(o, D, lang) for o in os_) + "</ul></section>"
        near = [y for y in D.d.values() if y[3] == x[3] and y[0] != s]
        inner = (f'<p class="pl-lead">{T(lang, f"{dn} is a district of {pn}. This page lists {q(len(xs))} government offices and local levels in it, {q(ph)} of them with a phone number.", f"{dn} {pn}को जिल्ला हो। यहाँ {dn}का {q(len(xs))} सरकारी कार्यालय र स्थानीय तह छन्, तीमध्ये {q(ph)} को फोन नम्बर छ।")}</p>'
                 f'<p class="op-more"><a class="btn line" href="{base}websites?d={s}">{T(lang, "See it on the map", "नक्सामा हेर्नुहोस्")}</a><a class="btn line" href="{base}forms">{T(lang, "Application forms", "निवेदन फाराम")}</a></p>{secs}'
                 f'<section><h2>{T(lang, f"Other districts of {pn}", f"{pn}का अरू जिल्ला")}</h2><ul class="lk">' + "".join(f'<li><a href="{base}districts/{y[0]}">{esc(y[1 + k])}</a></li>' for y in near) + "</ul></section>")
        page(f"districts/{s}", T(lang, f"Government offices in {dn}", f"{dn}का सरकारी कार्यालय"), T(lang, f"Government offices in {dn}, Nepal: phone numbers", f"{dn}का सरकारी कार्यालय: फोन नम्बर र वेबसाइट"),
             T(lang, f"{q(len(xs))} government offices and local levels in {dn} district, {pn}, with phone numbers and websites: district administration, land, survey, transport, tax, courts, police, health and more.",
               f"{pn}को {dn} जिल्लाका {q(len(xs))} सरकारी कार्यालय र स्थानीय तहको फोन नम्बर र वेबसाइट: जिल्ला प्रशासन, मालपोत, नापी, यातायात, कर, अदालत, प्रहरी, स्वास्थ्य र अन्य।"),
             [H, DI, (dn, f"{base}districts/{s}")], inner, [(D.names(o, lang)[0], f"{base}o/{o['i']}") for o in xs])

    # one page for each kind of office
    forms_of = {v: f for f, v in FORM_KIND.items()}
    F = json.loads(read(ROOT / "src/home/data/forms/forms.json"))
    nf = collections.Counter(o for f in F["forms"] for o in f["offices"])
    for s, g in D.kinds.items():
        xs, kn = D.byk[g], D.kname(g, lang)
        aka = X.KINDS[D.groups[g][0]][1][k]
        ph = sum(bool(o.get("ph")) for o in xs)
        pvs = collections.OrderedDict()
        for o in xs:
            pvs.setdefault(o.get("p") or "", []).append(o)
        secs = "".join(f'<section><h2>{esc(D.pname(p, lang) or T(lang, "Other places", "अन्य ठाउँ"))} <span class="count">{q(len(v))}</span></h2><ul class="pl-l">' + "".join(row(o, D, lang, True) for o in v) + "</ul></section>" for p, v in pvs.items())
        fo = forms_of.get(s)
        web = sum(bool(o.get("w")) for o in xs)
        some = [v for v in (T(lang, f"{q(ph)} with a phone number", f"{q(ph)} को फोन नम्बर") if ph else "", T(lang, f"{q(web)} with a website", f"{q(web)} को वेबसाइट") if web else "") if v]
        lead = T(lang, f"{q(len(xs))} {kn[0].lower() + kn[1:]} by province and district" + (", " + " and ".join(some) if some else "") + ".", f"प्रदेश र जिल्लाअनुसार {q(len(xs))} {kn}" + (", " + " र ".join(some) + "सहित" if some else "") + "।")
        what = T(lang, ": phone numbers" if ph * 2 >= len(xs) else ": websites" if web * 2 >= len(xs) else ", by district", "को फोन नम्बर, जिल्लाअनुसार" if ph * 2 >= len(xs) else "को वेबसाइट, जिल्लाअनुसार" if web * 2 >= len(xs) else "को सूची, जिल्लाअनुसार")
        lead += (" " + T(lang, f"People also call them: {aka}.", f"यसलाई {aka} पनि भनिन्छ।")) if aka else ""
        btn = f'<a class="btn line" href="{base}forms?office={fo}">{T(lang, f"{q(nf[fo])} forms for this office", f"यस कार्यालयका {q(nf[fo])} फाराम")}</a>' if fo and nf[fo] else ""
        rest = [(D.kname(i, lang), f"{base}offices/{z}") for z, i in D.kinds.items() if z != s]
        inner = (f'<p class="pl-lead">{esc(lead)}</p>' + (f'<p class="op-more">{btn}</p>' if btn else "") + secs
                 + f'<section><h2>{T(lang, "Other kinds of offices", "अरू किसिमका कार्यालय")}</h2><ul class="lk">' + "".join(f'<li><a href="{u}">{esc(n)}</a></li>' for n, u in rest) + "</ul></section>")
        page(f"offices/{s}", T(lang, f"{kn} in Nepal", f"नेपालका {kn}"), T(lang, f"{kn} in Nepal", kn) + what,
             lead + " " + T(lang, "Each has its own page with the source.", "हरेकको स्रोतसहित आफ्नै पृष्ठ छ।"), [H, OI, (kn, f"{base}offices/{s}")], inner, [(D.names(o, lang)[0], f"{base}o/{o['i']}") for o in xs])

    # the two lists of lists
    secs = ""
    for i, p in enumerate(D.pv):
        ds = [x for x in D.d.values() if x[3] == i]
        secs += f'<section><h2>{esc(p[1 + k])}</h2><ul class="lk">' + "".join(f'<li><a href="{base}districts/{x[0]}">{esc(x[1 + k])}</a> <small>{q(len(D.byd[x[0]]))}</small></li>' for x in ds) + "</ul></section>"
    page("districts", T(lang, f"All {q(len(D.d))} districts of Nepal", f"नेपालका सबै {q(len(D.d))} जिल्ला"), T(lang, f"Districts of Nepal: government offices in all {q(len(D.d))}", f"{q(len(D.d))} जिल्लाका सरकारी कार्यालय: फोन र वेबसाइट"),
         T(lang, f"The {q(len(D.d))} districts of Nepal by province. Pick one to see its government offices and local levels with phone numbers and websites.", f"प्रदेशअनुसार नेपालका {q(len(D.d))} जिल्ला। जिल्ला छान्नुहोस् र त्यहाँका सरकारी कार्यालय र स्थानीय तहको फोन नम्बर र वेबसाइट हेर्नुहोस्।"),
         [H, DI], f'<p class="pl-lead">{T(lang, "The number is how many offices are listed in each district.", "अङ्कले हरेक जिल्लाका सूचीकृत कार्यालयको सङ्ख्या देखाउँछ।")}</p>' + secs, [(x[1 + k], f"{base}districts/{x[0]}") for x in D.d.values()])
    page("offices", T(lang, "Kinds of government offices in Nepal", "नेपालका सरकारी कार्यालय, किसिमअनुसार"), T(lang, "Government offices of Nepal by kind: phone numbers", "किसिमअनुसार सरकारी कार्यालय: फोन नम्बरको सूची"),
         T(lang, "Lists of government offices of one kind in all of Nepal, with phone numbers: district administration, land (Malpot), survey, transport, tax, police, courts, hospitals and more.", "नेपालभरका एउटै किसिमका सरकारी कार्यालयको फोन नम्बरसहितको सूची: जिल्ला प्रशासन, मालपोत, नापी, यातायात, कर, प्रहरी, अदालत, अस्पताल र अन्य।"),
         [H, OI], '<ul class="lk lk-k">' + "".join(f'<li><a href="{base}offices/{s}">{esc(D.kname(g, lang))}</a> <small>{q(len(D.byk[g]))}</small></li>' for s, g in D.kinds.items()) + "</ul>", [(D.kname(g, lang), f"{base}offices/{s}") for s, g in D.kinds.items()])
    if PHONES:
        # the phone list: short numbers, the way to a district's list, and the offices of the whole country and the provinces
        by = {o["i"]: o for o in D.off}
        west = str.maketrans("०१२३४५६७८९", "0123456789")
        sh = ""
        for i, n, en, ne in SHORT:
            o = by.get(i)
            if o and any(str(x[1]).translate(west).strip() == n for x in o.get("tf", []) + o.get("ph", [])):
                sh += f'<li><a class="ph-n" href="tel:{n}">{q(n)}</a><a class="ph-o" href="{base}o/{i}">{esc(T(lang, en, ne) or D.names(o, lang)[0])}</a></li>'
        secs, shown = "", []
        CAT = {"federal": ("President, Prime Minister, ministries and courts", "राष्ट्रपति, प्रधानमन्त्री, मन्त्रालय र अदालत"), "commission": ("Commissions", "आयोग"), "authority": ("Authorities, regulators and public companies", "प्राधिकरण, नियामक र सार्वजनिक संस्थान"),
               "office": ("Departments and offices", "विभाग र कार्यालय"), "province": ("Provinces", "प्रदेश")}
        for c, tt in CAT.items():
            xs = [o for o in D.off if o["c"] == c and (o.get("ph") or o.get("tf"))]
            if c == "province":
                xs.sort(key=lambda o: D.pvi.get(o.get("p"), 9))
            shown += xs
            secs += f'<section><h2>{tt[k]} <span class="count">{q(len(xs))}</span></h2><ul class="pl-l">' + "".join(row(o, D, lang) for o in xs) + "</ul></section>"
        ph = sum(bool(o.get("ph") or o.get("tf")) for o in D.off)
        PI = (T(lang, "Phone list", "टेलिफोन सूची"), base + "phones")
        page("phones", PI[0], T(lang, "Phone numbers of government offices in Nepal", "नेपालका सरकारी कार्यालयको फोन नम्बर"),
             T(lang, f"Phone numbers of {q(ph)} government offices in Nepal: short numbers, ministries, departments, commissions, provinces, and district offices and local levels by district.", f"नेपालका {q(ph)} सरकारी कार्यालयको फोन नम्बर: छोटा नम्बर, मन्त्रालय, विभाग, आयोग, प्रदेश, र जिल्लाअनुसार जिल्ला कार्यालय र स्थानीय तह।"),
             [H, PI], f'<p class="pl-lead">{T(lang, f"Phone numbers of {q(ph)} offices. Open an office for its other numbers, email and officers.", f"{q(ph)} कार्यालयको फोन नम्बर। अरू नम्बर, इमेल र अधिकारीका लागि कार्यालय खोल्नुहोस्।")}</p>'
             f'<p class="op-more"><a class="btn line" href="{base}websites">{T(lang, "Search an office by name", "नामबाट कार्यालय खोज्नुहोस्")}</a><a class="btn line" href="{base}offices">{T(lang, "Offices by kind", "किसिमअनुसार कार्यालय")}</a></p>'
             f'<section class="one"><h2>{T(lang, "Short numbers", "छोटा नम्बर")}</h2><ul class="ph-l">{sh}</ul></section>'
             f'<section class="one"><h2>{T(lang, "District offices and local levels: pick a district", "जिल्लाका कार्यालय र स्थानीय तह: जिल्ला छान्नुहोस्")}</h2><ul class="lk lk-s">' + "".join(f'<li><a href="{base}districts/{x[0]}">{esc(x[1 + k])}</a></li>' for x in sorted(D.d.values(), key=lambda x: x[1 + k])) + f"</ul></section>{secs}",
             [(D.names(o, lang)[0], f"{base}o/{o['i']}") for o in shown])
    # the question of the year, on a page of its own so that it can be shared
    pd = poll()
    f = folder(lang) / "poll.html"
    if pd:
        qn = pd["question" if lang == "en" else "question_ne"]
        keep, note = note, ""
        page("poll", qn, T(lang, "Poll: the most helpful digital service of 2026", "मत: २०२६ को सबैभन्दा उपयोगी डिजिटल सेवा"), qn, [H, (T(lang, "Poll", "मत"), base + "poll")], poll_card(pd, lang, True), [])
        note = keep
    elif f.exists():
        f.unlink()
    # pages of a district or kind that the data no longer has
    for sub in ("districts", "offices"):
        for f in (folder(lang) / sub).glob("*.html"):
            if f"{base}{sub}/{f.stem}" not in made:
                f.unlink()
    return made


def tops(lang, D):
    d, base, k = folder(lang), B[lang], L[lang]
    nums = {"offices": num(len(D.off), lang), "forms": num(len(json.loads(read(ROOT / "src/home/data/forms/forms.json"))["forms"]), lang)}
    for name, tt in X.TOP.items():
        p = d / (name + ".html")
        if p.exists():
            title = tt[k].format(**nums)
            write(p, set_title(read(p), title if name == "index" else brand(title, lang)))
    p = d / "holidays.html"
    t = read(p)
    m = re.search(r"(\d{4}) BS \((\d{4}/\d{2})\)", read(ROOT / "holidays.html"))
    if m:
        write(p, set_title(t, brand(X.HOLIDAYS[k].format(bs=num(m.group(1), lang), ad=m.group(2)), lang)))
    # home page: description, the site's other names, and the search index in a file of its own
    p = d / "index.html"
    t = set_desc(read(p), X.HOME_DESC[k].format(**nums))
    t = re.sub(r'("@type":"WebPage","@id":"[^"]*","url":"[^"]*","name":)"(?:[^"\\]|\\.)*","description":"(?:[^"\\]|\\.)*"', lambda m: m.group(1) + json.dumps(X.TOP["index"][k], ensure_ascii=False) + ',"description":' + json.dumps(X.HOME_DESC[k].format(**nums), ensure_ascii=False), t, count=1)
    t = t.replace('"@id":"https://govtechnepal.com/#site","url":"https://govtechnepal.com/","name":"GovTech Nepal","inLanguage"', '"@id":"https://govtechnepal.com/#site","url":"https://govtechnepal.com/","name":"GovTech Nepal","alternateName":["गभटेक नेपाल","GovTechNepal","govtechnepal.com"],"inLanguage"')
    m = re.search(r'<script type="application/json" id="gtn-index">(.*?)</script>\n?', t, re.S)
    if m and "withIndex" in read(ROOT / "home.js"):
        js = "window.GTN_INDEX=" + m.group(1) + ";\n"
        write(d / "home-index.js", js)
        t = t[:m.start()] + t[m.end():]
        t = t.replace("window.GTN={", f'window.GTN={{"ix": "{base}home-index.js?v={sha(js)[:8]}", ', 1)
    t = re.sub(r"<!--poll-->.*?<!--/poll-->", "", t, flags=re.S)
    if poll():
        assert t.count('<section class="sec s-faq">') == 1
        t = t.replace('<section class="sec s-faq">', poll_card(poll(), lang) + '<section class="sec s-faq">', 1)
    write(p, t)
    # links to the new pages from the offices page
    phones = f'<a class="btn line" href="{base}phones">{T(lang, "Phone list", "टेलिफोन सूची")}</a>' if PHONES else ""
    btns = (f'<p class="op-more"><a class="btn line" href="{base}districts">{T(lang, "Offices by district", "जिल्लाअनुसार कार्यालय")}</a>'
            f'<a class="btn line" href="{base}offices">{T(lang, "Offices by kind", "किसिमअनुसार कार्यालय")}</a><a class="btn line" href="{base}structure">{T(lang, "By ministry and province", "मन्त्रालय र प्रदेशअनुसार")}</a>{phones}</p>')
    names = (f'<h2>{T(lang, "Go straight to a district", "सिधै जिल्लामा जानुहोस्")}</h2><ul class="lk lk-s">'
             + "".join(f'<li><a href="{base}districts/{x[0]}">{esc(x[1 + k])}</a></li>' for x in sorted(D.d.values(), key=lambda x: x[1 + k])) + "</ul>")
    for name in ("websites",):
        p = d / (name + ".html")
        t = re.sub(r"<!--places-->.*?<!--/places-->", "", read(p), flags=re.S)
        t = re.sub(r'(<a class="dc" data-kind="([a-z0-9-]+)" href=")[^"]*"', lambda m: f'{m.group(1)}{base}offices/{m.group(2)}"' if m.group(2) in D.kinds else m.group(0), t)
        block = f'<!--places--><section class="wrap pl-x">{btns + names}</section><!--/places-->'
        write(p, css(t.replace("</main>", block + "</main>", 1)))


SEARCH = r"(^|\.)(google|bing|duckduckgo|yahoo|yandex|ecosia|brave|baidu|qwant|startpage|perplexity|chatgpt|openai|claude|copilot)\."
LANG_JS = ("(function(){try{var k='gtn-lang',m=/[?&]lang=(en|ne)(?:&|$)/.exec(location.search),v=m?m[1]:localStorage.getItem(k),r=document.referrer,a=r&&/^[a-z-]+:\\/\\/([^\\/?#]+)/.exec(r),h=a?a[1]:'';"
           "if(m)localStorage.setItem(k,v);"
           "if(h===location.host||/" + SEARCH.replace("/", "\\/") + "/.test(h)||/googlequicksearchbox/.test(h))v='en';")


def common():
    """Every page. Returns how many changed."""
    skip = ("src/", "assets/", "feed/", "downloads/", "demo/", ".git/")
    n = 0
    stamp = {x: asset_v(x) for x in ("home.js", "forms.js")}
    old_js = "(function(){try{var k='gtn-lang',m=/[?&]lang=(en|ne)(?:&|$)/.exec(location.search),v=m?m[1]:localStorage.getItem(k);if(m)localStorage.setItem(k,v);"
    for f in ROOT.rglob("*.html"):
        rel = str(f.relative_to(ROOT)).replace("\\", "/")
        if rel.startswith(skip):
            continue
        t = u = read(f)
        # an English page stays English for a reader who comes from a search result or from another page of the site
        u = u.replace(old_js, LANG_JS)
        # the language switch: the plain address (home.js and the line above keep the pick)
        u = re.sub(r'(<a class="lang" href="[^"?]*)\?lang=(?:en|ne)"', r'\1"', u)
        for name, v in stamp.items():
            u = re.sub(rf'src="/{name}\?v=\w+"', f'src="/{name}?v={v}"', u)
        if u != t:
            f.write_text(u, encoding="utf-8")
            n += 1
    # the first About pages, from before the directory: their address leads to the page of today
    for lang in LANGS:
        b = B[lang]
        icons = "\n".join(re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', split(read(folder(lang) / "about.html"))[0]))
        # a folder with an index.json (policies/) has to have a page too: GitHub Pages shows the raw file at the folder's own address
        for key in ("about", "policies"):
            write(folder(lang) / f"{key}/index.html", f'<!DOCTYPE html>\n<html lang="{lang}"><head><meta charset="utf-8">{icons}<script>(function(l){{l.replace("{b}{key}"+l.search+l.hash)}})(location)</script><meta http-equiv="refresh" content="0; url={b}{key}"><link rel="canonical" href="{LIVE}{b}{key}"><title>{X.SITE[L[lang]]}</title></head><body><p><a href="{b}{key}">{html.escape(re.search(r"<title>(.*?)</title>", read(folder(lang) / f"{key}.html"), re.S)[1] if key != "about" else X.TOP["about"][L[lang]], quote=False)}</a></p></body></html>\n')
    return n


# ------------------------------------------------------------------ sitemaps
OLD = ("projects/", "nepalos/", "lipi/", "contribute/", "demo/")   # pages from before the directory: open, not promoted


MOVED_PAGES = {"map": ("websites", "Offices and map", "कार्यालय र नक्सा"), "organisations": ("websites?type=tech", "Tech organisations", "प्रविधि निकाय"), "highlighted": ("initiatives", "Government initiatives", "सरकारी पहल")}


def old_pages():
    """Pages that became a part of another one: /map on 31 December 2026, /organisations and /highlighted on 1 January 2027. The old address leads on, with everything after the ? and in the reader's language."""
    for lang in LANGS:
        b = B[lang]
        top = split(read(folder(lang) / "websites.html"))[0]
        icons = "\n".join(re.findall(r'<link rel="(?:icon|apple-touch-icon)"[^>]*>', top))
        pick = re.search(r"<script>\(function\(\)\{try\{var k='gtn-lang'.*?</script>", top, re.S)
        pick = pick[0].replace("location.replace(", "window.GTN_go=1,location.replace(") if pick else ""   # an English address opened by a reader of Nepali
        assert lang == "ne" or "GTN_go" in pick
        for old, (to, en, ne) in MOVED_PAGES.items():
            go = json.dumps(b + to) + ("+l.search.replace('?','&')" if "?" in to else "+l.search") + "+l.hash"
            write(folder(lang) / (old + ".html"), f'<!DOCTYPE html>\n<html lang="{lang}"><head><meta charset="utf-8">{icons}{pick}<script>window.GTN_go||(function(l){{l.replace({go})}})(location)</script>'
                  f'<noscript><meta http-equiv="refresh" content="0; url={b}{to}"></noscript><link rel="canonical" href="{LIVE}{b}{to.split("?")[0]}"><title>{T(lang, en, ne)}</title></head>'
                  f'<body><p><a href="{b}{to}">{T(lang, en, ne)}</a></p></body></html>\n')


def sitemaps(today):
    state = ROOT / "src/seo-dates.json"
    was = json.loads(read(state)) if state.exists() else {}
    now, sets = {}, collections.OrderedDict((k, []) for k in ("main", "services", "forms", "places", "offices", "systems", "policies"))
    for f in sorted(ROOT.rglob("*.html")):
        rel = str(f.relative_to(ROOT)).replace("\\", "/")
        if rel.startswith(("src/", "assets/", "feed/", "downloads/", ".git/")) or rel == "404.html":
            continue
        own = rel[3:] if rel.startswith("ne/") else rel
        if own.startswith(OLD):
            continue
        t = read(f)
        url = LIVE + "/" + re.sub(r"\.html$", "", re.sub(r"(^|/)index\.html$", r"\1", rel))
        c = re.search(r'<link rel="canonical" href="([^"]*)"', t)
        r = re.search(r'<meta name="robots" content="([^"]*)"', t)
        if 'http-equiv="refresh"' in t or (r and "noindex" in r.group(1)) or (c and c.group(1) != url):
            continue
        m = re.search(r'<main id="main">(.*?)</main>', t, re.S)
        x = re.sub(r'<section class="rel" data-rel-off>.*?</section>|<!--places-->.*?<!--/places-->', "", m.group(1) if m else t, flags=re.S)
        h = sha(get(t, "title") + words(x))[:8]
        key = url[len(LIVE):]
        ro = re.search(r'"dateModified":"(\d{4}-\d\d-\d\d)"', t) if own.startswith("o/") else None
        w = was.get(key)
        now[key] = [h, w[1] if w and w[0] == h else (today if w or not ro else ro.group(1))]
        top = own.split("/")[0] if "/" in own else re.sub(r"\.html$", "", own)
        kind = {"services": "services", "data": "services", "forms": "forms", "districts": "places", "offices": "places", "o": "offices", "systems": "systems", "policies": "policies"}.get(top, "main")
        sets[kind].append((url, now[key][1]))
    head = '<?xml version="1.0" encoding="UTF-8"?>\n'
    idx = []
    for k, us in sets.items():
        p = ROOT / f"sitemap-{k}.xml"
        if not us:
            p.unlink(missing_ok=True)
            continue
        p.write_text(head + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{esc(u)}</loc><lastmod>{d}</lastmod></url>\n" for u, d in us) + "</urlset>\n", encoding="utf-8")
        idx.append(f"<sitemap><loc>{LIVE}/sitemap-{k}.xml</loc><lastmod>{max(d for _, d in us)}</lastmod></sitemap>\n")
    (ROOT / "sitemap.xml").write_text(head + '<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(idx) + "</sitemapindex>\n", encoding="utf-8")
    state.write_text("{\n" + ",\n".join(f"{json.dumps(k, ensure_ascii=False)}:{json.dumps(v)}" for k, v in sorted(now.items())) + "\n}\n", encoding="utf-8")
    return {k: len(v) for k, v in sets.items()}


def offline():
    """The offline copy (sw.js) keeps the two new shared files too, and a change in this step is a new version of it, so a phone with the site saved takes the new pages whole."""
    p = ROOT / "sw.js"
    s = read(p)
    m = re.search(r"const CORE = (\[.*?\]);\n", s)
    core = [x for x in json.loads(m[1]) if not re.match(r"(pages\.css|calm\.css|(ne/)?home-index\.js)\?", x)]
    core += [f"{x}?v={asset_v(x)}" for x in ("pages.css", "home-index.js", "ne/home-index.js", *(["calm.css"] if look.LOOK else []))]
    s = s.replace(m[0], f"const CORE = {json.dumps(core)};\n")
    h = hashlib.sha1(re.sub(r"'gtn-[0-9a-f]{10}'", "", s).encode())
    for x in ("src/seo.py", "src/seo_text.py", "src/clean_urls.py", "src/look.py", "src/tree.py", "src/home/data/office-links.json", "tree.css", "tree.js", "index.html", "ne/index.html"):
        h.update(re.sub(rb"gtn-[0-9a-f]{10}", b"", (ROOT / x).read_bytes()))
    was = re.search(r"const CACHE = '(gtn-[0-9a-f]{10})';", s)[1]
    tag = f"gtn-{h.hexdigest()[:10]}"
    p.write_text(s.replace(was, tag), encoding="utf-8")
    # the pages name the version they belong to ("v", written by clean_urls.py)
    for f in [*(x for x in ROOT.rglob("*.html") if ".git" not in x.parts and "src" not in x.parts), ROOT / "o/t.js", ROOT / "ne/o/t.js"]:
        t = f.read_bytes()
        if was.encode() in t and was != tag:
            f.write_bytes(t.replace(was.encode(), tag.encode()))


def main():
    global CSSV
    for f in ("home.js", "forms.js"):
        assert ("data-sp-one" if f == "home.js" else "data-one") in read(ROOT / f), f + ": run patch_js.py first"
    CSSV = sha((ROOT / "pages.css").read_bytes())[:8]
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=45))).date().isoformat()
    D = Dir()
    out = {}
    for lang in LANGS:
        out[lang] = dict(cards=own_cards(lang), forms=forms(lang), offices=offices(lang, D), systems=systems(lang), places=len(places(lang, D)))
        tops(lang, D)
    out["common"] = common()
    out["office links"] = tree.apply(ROOT, D, globals())
    old_pages()
    out["sitemaps"] = sitemaps(today)
    out["calm look"] = look.apply(ROOT)
    offline()
    print("seo:", json.dumps(out))


if __name__ == "__main__":
    main()
