"""Government systems: the Government of Nepal's own systems and apps, 67 as registered by SDOC (sdoc.gov.np/registry), the others
read on the offices' own sites. A record from the registry has its number in "sdoc"; the others have the page they were read on in "src".

data/systems.json is written by designs/govtech-nepal-systems/source/make_more.py. `site` below is build.Site for one language.
  view(site)          the list page, systems.html
  pages(site, out)    one page per system, systems/<slug>.html; the list opens the same card as a pop-up at the same address
The registry's own checks (online, certificate) change by the minute, so they are left to the registry's page."""
import html
import json
import re
from pathlib import Path

import app as APP

HERE = Path(__file__).resolve().parent
D = json.loads(next(p for p in (HERE / "data" / "systems.json", HERE.parent / "data" / "systems.json") if p.exists()).read_text(encoding="utf-8"))
SYS, SRC, MINS = D["systems"], D["source"], D["ministries"]
REG = sum(bool(x["sdoc"]) for x in SYS)  # how many are in SDOC's registry
import offices as OF  # noqa: E402  the offices' logos stand in where a system has none of its own
LG = json.loads(next(p for p in (HERE / "data" / "system-logos.json", HERE.parent / "data" / "system-logos.json") if p.exists()).read_text(encoding="utf-8"))
LOGO = {s: k for k, v in LG["logos"].items() for s in v["for"]}
# systems taken off the list, their page or app being gone: the old address leads to what is nearest
MOVED = {"moctca-app": "o/tourism", "nhrc-app": "systems/nhrc-complaint", "nwash-service-provider": "systems/nwash"}
# the systems on the home page: slug, what it is for in a word or two, and its own name
HOME = [("nagarik-app", ("Nagarik App", "नागरिक एप"), ("Services on your phone", "मोबाइलमै सरकारी सेवा")), ("camis", ("Company registration", "कम्पनी दर्ता"), ("CAMIS", "CAMIS")),
        ("taxpayer-portal", ("Tax services", "कर सेवा"), ("Taxpayer Portal", "करदाता पोर्टल")), ("shram-sansar", ("Jobs and labour", "रोजगारी र श्रम"), ("Shram Sansar", "श्रम संसार")),
        ("sosys", ("Social security", "सामाजिक सुरक्षा"), ("SOSYS", "SOSYS")), ("police-recruitment", ("Police recruitment", "प्रहरी भर्ना"), ("Nepal Police", "नेपाल प्रहरी")),
        ("rtims", ("Right to information", "सूचनाको हक"), ("RTIMS", "RTIMS")), ("sams", ("Startup loans", "स्टार्टअप कर्जा"), ("SAMS", "SAMS"))]
OFFICE = {x["slug"]: x["office"]["id"] for x in SYS}
KINDS = ["public", "office", "open"]
e = lambda s: html.escape(str(s or ""), quote=True)
W = {
    "find": ("Search systems", "प्रणाली खोज्नुहोस्"), "ph": ("Company, tax, job, office…", "कम्पनी, कर, रोजगारी, कार्यालय…"),
    "who": ("Who is it for?", "कसका लागि?"), "all": ("All", "सबै"),
    "k_public": ("For the public", "सर्वसाधारणका लागि"), "k_office": ("For office staff", "कार्यालयका कर्मचारीका लागि"), "k_open": ("Users not stated", "प्रयोगकर्ता नखुलेको"),
    "s_public": ("Public", "सर्वसाधारण"), "s_office": ("Office staff", "कार्यालय"), "s_open": ("Not stated", "नखुलेको"),
    "n": ("{n} systems", "{n} प्रणाली"), "n1": ("1 system", "१ प्रणाली"), "none": ("No system matches. Try the office's name.", "मिल्ने प्रणाली भेटिएन। कार्यालयको नामले खोज्नुहोस्।"),
    "note": ("{r} of these are in the registry of the Software Development and Operation Centre (SDOC). The other {m} were read on the offices' own websites, and each card names its source. Offices use more systems than these, so tell us what is missing. Read on {d}.",
             "यीमध्ये {r} प्रणाली सफ्टवेयर विकास तथा सञ्चालन केन्द्र (SDOC) को अभिलेखमा छन्। अरू {m} सम्बन्धित कार्यालयकै वेबसाइटमा पढिएका हुन्, स्रोत हरेक कार्डमा छ। कार्यालयले चलाउने प्रणाली यीभन्दा धेरै छन्, छुटेको भए भन्नुहोस्। पढिएको {d}। नेपाली विवरण हाम्रो अनुवाद हो।"),
    "s_app": ("Mobile apps", "मोबाइल एप"), "min": ("Ministry", "मन्त्रालय"), "any": ("All ministries", "सबै मन्त्रालय"),
    "r_app": ("Mobile app", "मोबाइल एप"), "gp": ("Google Play", "Google Play"), "as": ("App Store", "App Store"),
    "f_yet": ("Not checked yet, the office's own site leads to it", "जाँचिन बाँकी, कार्यालयकै वेबसाइटले यसमा पुर्‍याउँछ"),
    "x_url2": ("No public address is given", "सार्वजनिक ठेगाना दिइएको छैन"), "x_by2": ("Not stated", "खुलाइएको छैन"),
    "src2": ("read on {d}", "पढिएको {d}"),
    "desc2": ("{name}: {what} A system of the Government of Nepal, {office}. Read on the office's own page on {d}.", "{name}: {what} नेपाल सरकारको प्रणाली, {office}। कार्यालयकै पृष्ठबाट, {d} मा पढिएको।"),
    "v_open2": ("Its page does not say", "प्रणालीको पृष्ठमा खुलाइएको छैन"),
    "reg": ("SDOC registry", "SDOC को अभिलेख"), "tell": ("Something wrong? Tell us", "केही मिलेन? हामीलाई भन्नुहोस्"),
    "go": ("Open the system", "प्रणाली खोल्नुहोस्"), "steps": ("See the steps", "सेवाका चरण हेर्नुहोस्"), "share": ("Share", "सेयर गर्नुहोस्"), "copied": ("Link copied", "लिङ्क कपी भयो"),
    "r_for": ("For", "कसका लागि"), "r_free": ("Without signing in", "साइन इन नगरी"), "r_acc": ("Account", "खाता"), "r_off": ("Office", "कार्यालय"),
    "r_by": ("Developer or maintainer", "विकास वा मर्मत गर्ने"), "r_url": ("Address", "ठेगाना"), "r_src": ("Source", "स्रोत"),
    "v_public": ("The public, businesses or organisations", "सर्वसाधारण, व्यवसाय वा संस्था"), "v_office": ("Staff of government offices", "सरकारी कार्यालयका कर्मचारी"),
    "v_open": ("Neither the registry nor its page says", "अभिलेख वा प्रणालीको पृष्ठमा खुलाइएको छैन"),
    "f_in": ("Its front page shows only a sign-in", "पहिलो पृष्ठमा साइन इन मात्र देखिन्छ"), "f_no": ("Not checked, the page did not open for us", "जाँचिएको छैन, पृष्ठ हामीकहाँ खुलेन"),
    "a_own": ("Can be made on its page", "प्रणालीकै पृष्ठमा बनाउन मिल्छ"), "a_staff": ("Civil servants can make one on its page", "निजामती कर्मचारीले प्रणालीकै पृष्ठमा बनाउन मिल्छ"),
    "a_in": ("No way to register was seen on its page", "पृष्ठमा दर्ता गर्ने बाटो देखिएन"), "a_": ("Not stated", "खुलाइएको छैन"),
    "x_by": ("Not reported in the registry", "अभिलेखमा जानकारी छैन"), "x_url": ("Not in the registry", "अभिलेखमा छैन"),
    "src": ("read on {d}. Its current status is there.", "पढिएको {d}। अहिलेको अवस्था त्यहीँ हेर्नुहोस्।"),
    "close": ("Close", "बन्द गर्नुहोस्"), "every": ("All government systems", "सबै सरकारी प्रणाली"), "search": ("Search the directory", "निर्देशिकामा खोज्नुहोस्"),
    "desc": ("{name}: {what} A system of the Government of Nepal, {office}. From the SDOC registry, read on {d}.", "{name}: {what} नेपाल सरकारको प्रणाली, {office}। SDOC को अभिलेखबाट, {d} मा पढिएको।"),
}


def words(site):
    return lambda k: W[k][site.L]


def logo(site, slug, icon, cls, up="", named=False):
    """The system's own logo, or its office's, as its page shows it; a plain icon where there is none.
    A logo cut with its page's own coloured ground gets the class g, for a small round of the corners,
    and its width in the list and on the card, so that the round sits on the picture itself."""
    k, oid = LOGO.get(slug), OFFICE.get(slug)
    if not k and oid in OF.LOGO:
        v = OF.LOGOS[OF.LOGO[oid]]
        return f'<span class="{cls} of{" gd" if v.get("ground") else ""}"><img src="{up}{site.base}assets/off/{OF.LOGO[oid]}.webp" alt="" width="{v["w"]}" height="{v["h"]}" loading="lazy" decoding="async"></span>'
    if not k:
        return f'<span class="{cls} no">{icon("server")}</span>'
    v = LG["logos"][k]
    r = v["w"] / v["h"]
    g = f' style="--a:{min(11.5, 3.5 * r):.2f}rem;--b:{min(15, 4.5 * r):.2f}rem"' if v.get("ground") else ""
    return f'<span class="{cls}{" g" if g else ""}"{g}><img src="{up}{site.base}assets/sys/{k}.webp" alt="{e(v[site.lang]) if named else ""}" width="{v["w"]}" height="{v["h"]}" decoding="async"></span>'


def home_box(site, icon, asset_v):
    """The systems on the home page: eight that people use most, each with its logo; a tile opens the system's card in the pop-up."""
    t, known = words(site), {x["slug"] for x in SYS}
    assert all(s in known and s in LOGO for s, *_ in HOME)
    tiles = "".join(f'<a class="sv syh" data-sy-tile href="systems/{s}.html">{logo(site, s, icon, "svp flat syh-l")}<span class="sv-t"><b>{e(a[site.L])}</b><small>{e(b[site.L])}</small></span></a>' for s, a, b in HOME)
    return (f'<section class="sec s-sy" id="systems-home"><div class="wrap" data-sy data-close="{t("close")}" data-title="{site.s("sy_title")}"><div class="sv-head"><h2 class="sv-h">{site.s("sy_title")}</h2></div>'
            f'<div class="syh-row">{tiles}</div>'
            f'<p class="sv-more"><a class="btn line" data-nav="systems" href="{site.link("systems", cur="home")}">{icon("server")}{site.s("sy_all").format(n=site.num(len(SYS)))}{icon("arrow")}</a></p></div>'
            f'<script src="{site.base}systems.js?v={asset_v("systems.js")}" defer></script></section>')


def credits(site):
    """Where each logo was taken from, for the picture credits on the About page."""
    return "".join(f'<li><b>{e(v[site.lang])}</b>: <a href="{e(v["src"])}" target="_blank" rel="noopener">{e(v["src"].split("//")[-1].split("/")[0].replace("www.", ""))}</a></li>' for v in LG["logos"].values())


ALIAS = {"n-tag": ["toll", "road toll", "toll tax", "toll fee", "ntag", "entag", "antag", "fastag", "टोल", "सडक टोल", "टोल ट्याक्स", "टोल शुल्क", "एनट्याग", "एन ट्याग"],
         "rbb-digital-sansar": ["rbb", "rbb mobile banking", "digital sansar", "digitalsansar"], "ipo-result": ["ipo result", "ipo results", "आईपीओ नतिजा"]}  # the words people type for it, beside its name


def short(x):
    """The short name in brackets at the end of the registered name, or the one given in the data."""
    m = re.search(r"\(([A-Za-z][A-Za-z0-9-]{1,11})\)\s*$", x["name"])
    return x.get("short") or (m.group(1) if m else "")


def names(site, x):
    """Name to show first and the other one, each with its language. The registry keeps names in English only.
    The short name people know a system by (GIOMS, LMBIS) stays beside the Nepali name too."""
    if site.lang == "ne" and x["name_ne"]:
        c = short(x)
        return (x["name_ne"] + (f" ({c})" if c and c.lower() not in x["name_ne"].lower() else ""), "ne"), (x["name"], "en")
    return (x["name"], "en"), (x["name_ne"], "ne")


def office(site, x):
    o = x["office"]
    return (o["ne"], "ne") if site.lang == "ne" and o["ne"] else (o["en"], "en")


def tl(site, t):
    """Text with its language marked where it is not the page's."""
    return f'<span lang="{t[1]}">{e(t[0])}</span>' if t[1] != site.lang else e(t[0])


def view(site, icon, asset_v):
    t, num = words(site), site.num
    n = {k: sum(x["for"] == k for x in SYS) for k in KINDS}
    chip = lambda k, label, c, on: f'<button type="button" class="pc-chip" data-sy-pick="{k}" aria-pressed="{"true" if on else "false"}">{label} <small>{num(c)}</small></button>'
    chips = chip("", t("all"), len(SYS), True) + "".join(chip(k, t("s_" + k), n[k], False) for k in KINDS) + chip("app", t("s_app"), sum(bool(x["android"] or x["ios"]) for x in SYS), False)
    of = {m: sum(x["min"] == m for x in SYS) for m in MINS}
    pick = "".join(f'<option value="{m}">{e(site.pick(v))} ({num(of[m])})</option>' for m, v in MINS.items() if of[m])
    tiles = []
    for x in sorted(SYS, key=lambda x: KINDS.index(x["for"])):  # what people can use comes first
        a, _ = names(site, x)
        o = office(site, x)
        kw = " ".join([x["name"], x["name_ne"], x["what"]["en"], x["what"]["ne"], x["office"]["en"], x["office"]["ne"], x["kw"], x.get("short", ""), x["url"].split("//")[-1]])
        kw = " ".join([kw, x["name"].replace("-", " "), x["name"].replace("-", "")]).lower() if "-" in x["name"] else kw.lower()
        tiles.append(f'<a class="sy-tile" data-for="{x["for"]}" data-min="{x["min"]}"{" data-app" if x["android"] or x["ios"] else ""} data-s="{e(kw)}" href="systems/{x["slug"]}.html">{logo(site, x["slug"], icon, "sy-l")}<b>{tl(site, a)}</b><small>{e(site.pick(x["what"]))}</small><i>{tl(site, o)}</i></a>')
        site.index.append(["systems", a[0], o[0], x["slug"], kw, "", "|".join([x["name"], *([x["name_ne"]] if x["name_ne"] else []), *ALIAS.get(x["slug"], [])])])
    note = t("note").format(d=site.date(SRC["read_on"]), r=num(REG), m=num(len(SYS) - REG))
    src = SRC["url_ne"] if site.lang == "ne" else SRC["url"]
    base = site.base
    body = (f'<div class="wrap pb sy" data-sy data-pick="" data-n="{e(t("n"))}" data-n1="{e(t("n1"))}" data-close="{t("close")}" data-copied="{t("copied")}" data-more="{e(site.s("pl_more"))}">'
            f'<label class="sg-find">{icon("search")}<span class="sr">{t("find")}</span><input type="search" data-sy-q placeholder="{t("ph")}" autocomplete="off" spellcheck="false"></label>'
            f'<div class="pc-chips" role="group" aria-label="{t("who")}">{chips}</div>'
            f'<label class="sy-min"><span>{t("min")}</span><select data-sy-min><option value="">{t("any")}</option>{pick}</select></label>'
            f'<p class="sy-n" data-sy-n role="status">{t("n").format(n=num(len(SYS)))}</p>'
            f'<div class="sy-grid">{"".join(tiles)}</div><p class="none" data-sy-none hidden>{t("none")}</p>'
            f'<p class="sg-note">{icon("info")}<span>{e(note)}</span></p>'
            f'<p class="cta"><a class="btn line" href="{src}" target="_blank" rel="noopener">{icon("ext")}{t("reg")}</a><a class="btn line" href="{site.link("contact", cur="systems")}">{icon("chat")}{t("tell")}</a></p>')
    head = site.page_head("systems", site.s("sy_title"), site.s("sy_other"), site.s("sy_blurb"), count=len(SYS), with_filter=False)
    tail = f'<noscript><style>.sy .sy-tile{{display:flex!important}}</style></noscript><script src="{base}systems.js?v={asset_v("systems.js")}" defer></script>'
    return site.view("systems", head + body + site.more("systems") + "</div>") + tail


def card(site, x, icon, up):
    """The card, the same on the system's own page and in the pop-up. `up` leads back to the pages of this language."""
    t = words(site)
    a, b = names(site, x)
    ext = lambda u, s, cls="": f'<a{cls} href="{e(u)}" target="_blank" rel="noopener">{s}</a>'
    host = x["url"].split("//")[-1].split("/")[0]
    reg, app = bool(x["sdoc"]), x["android"] or x["ios"]
    free = e(site.pick(x["free"])) if x["free"] else (t("x_url" if reg else "x_url2") if not x["url"] else t("f_in") if x["opened"] and (reg or x["account"] == "in") else "" if x["opened"] else t("f_no" if reg else "f_yet"))
    o = tl(site, office(site, x))
    if x["office"]["id"]:
        o = f'<a href="{up}o/{x["office"]["id"]}.html">{o}</a>'
    rec = x["src"] if not reg else (SRC["url_ne"] if site.lang == "ne" else SRC["url"]) + "/" + x["sdoc"]
    none = lambda s: f'<span class="oc-none">{s}</span>'
    stores = " \u00b7 ".join(ext(x[k], t(n)) for k, n in (("android", "gp"), ("ios", "as")) if x[k])
    stores = f"<span>{stores}</span>" if stores else ""
    said = t("src") if reg else t("src2")
    rows = [("r_for", t("v_open2" if x["for"] == "open" and not reg else "v_" + x["for"])), ("r_app", stores), ("r_free", free if x["free"] else none(free) if free and (x["url"] or not app) else ""), ("r_acc", t("a_" + x["account"]) if x["account"] in ("own", "staff") else none(t("a_" + x["account"]))),
            ("r_off", o), ("r_by", tl(site, (x["by"], "en")) if x["by"] else none(t("x_by" if reg else "x_by2"))), ("r_url", ext(x["url"], e(host)) if x["url"] else "" if app else none(t("x_url" if reg else "x_url2"))),
            ("r_src", f'<span>{ext(rec, t("reg") if reg else e(rec.split("//")[-1].split("/")[0].replace("www.", "")))}, {e(said.format(d=site.date(x.get("read_on") or SRC["read_on"])))}</span>')]
    dl = "".join(f"<div><dt>{t(k)}</dt><dd>{v}</dd></div>" for k, v in rows if v)
    acts = ext(x["url"], icon("ext") + t("go"), f' class="btn {"primary" if x["for"] == "public" else "line"}"') if x["url"] else ""
    acts += "".join(ext(x[k], icon("ext") + t(n), f' class="btn {"primary" if not x["url"] else "line"}"') for k, n in (("android", "gp"), ("ios", "as")) if x[k])
    if x["service"]:
        acts += f'<a class="btn line" href="{up}{site.link("services", "svc-" + x["service"])}">{icon("list")}{t("steps")}</a>'
    acts += f'<button type="button" class="btn line" data-sy-share data-copied="{t("copied")}" hidden>{icon("share")}<span>{t("share")}</span></button>'
    return (f'<article class="oc oc-page sy-card" data-sy-card><div class="oc-static">{logo(site, x["slug"], icon, "sy-l", up, True)}<p class="oc-kind">{t("k_" + x["for"])}</p>'
            f'<h1{f""" lang="{a[1]}" """.rstrip() if a[1] != site.lang else ""}>{e(a[0])}</h1>' + (f'<p class="oc-alt" lang="{b[1]}">{e(b[0])}</p>' if b[0] else "")
            + f'<p class="sy-what">{e(site.pick(x["what"]))}</p><div class="oc-acts">{acts}</div><dl class="oc-dl">{dl}</dl></div></article>')


def pages(site, outdir, icon, asset_v, canon, live):
    """systems/<slug>.html for every system, with its own title, description and preview tags."""
    import hashlib
    s, t = site.s, words(site)
    od = outdir / "systems"
    od.mkdir(exist_ok=True)
    up, ab = "../", "../" + site.base
    v = lambda f: ("?v=" + asset_v(f)) if live else ""
    tv = "?v=" + hashlib.sha1((outdir / "o" / "t.js").read_bytes()).hexdigest()[:8]
    keep = set()
    for x in SYS:
        name = x["slug"] + ".html"
        a, b = names(site, x)
        title = f'{a[0]} · {s("title_site")}'
        desc = t("desc" if x["sdoc"] else "desc2").format(name=a[0], what=site.pick(x["what"]), office=office(site, x)[0], d=site.date(x.get("read_on") or SRC["read_on"]))
        url_en, url_ne = f"{canon}systems/{name}", f"{canon}ne/systems/{name}"
        url = url_en if site.lang == "en" else url_ne
        ld = {"@context": "https://schema.org", "@graph": [
            {"@type": "WebPage", "@id": url, "url": url, "name": a[0], "description": desc, "inLanguage": site.lang, "isPartOf": {"@id": canon + "#site"}, "dateModified": x.get("read_on") or SRC["read_on"]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": s("sy_title"), "item": canon + ("" if site.lang == "en" else "ne/") + "systems.html"}, {"@type": "ListItem", "position": 2, "name": a[0], "item": url}]}]}
        ld = json.dumps(ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        other = ("../ne/systems/" if site.lang == "en" else "../../systems/") + name + (("?lang=" + site.other) if live else "")
        doc = f'''<!DOCTYPE html>
<html lang="{site.lang}">
<head>
<meta charset="utf-8">
{APP.VIEWPORT}
{site.lang_js("../ne/systems/" + name)}<title>{e(title)}</title>
{site.social(title, desc, url, url_en, url_ne, site.og_img("systems"), "article") if live else '<meta name="robots" content="noindex">'}
<meta name="description" content="{e(desc)}">
{APP.head()}
<link rel="icon" href="{ab}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{ab}assets/apple-touch-icon.png">
<link rel="stylesheet" href="{ab}home.css{v("home.css")}">
{APP.css(ab, v)}
<link rel="stylesheet" href="{ab}systems.css{v("systems.css")}">
<script type="application/ld+json">{ld}</script>
</head>
<body data-mode="multi" data-page="system">
<a class="skip" href="#main">{s("skip")}</a>
<header class="top"><div class="wrap bar">
  <a class="brand" href="{up}" aria-label="GovTech Nepal"><img class="logo l-light" src="{ab}assets/logo-wide-colour.svg" width="156" height="36" alt="GovTech Nepal"><img class="logo l-dark" src="{ab}assets/logo-wide-reversed.svg" width="156" height="36" alt="" aria-hidden="true"></a>
  <div class="tools"><a class="home-btn" href="{up}" aria-label="{s("nav_home")}" title="{s("nav_home")}">{icon("home")}<span>{s("nav_home")}</span></a>
  <a class="lang" href="{other}" lang="{site.other}">{s("other_lang")}</a></div>
</div></header>
<main id="main"><div class="wrap op">
<p class="crumbs"><a href="{up}">{icon("home")}{s("nav_home")}</a><span aria-hidden="true">/</span><a href="{up}systems.html">{s("sy_title")}</a></p>
{card(site, x, icon, up)}
<p class="op-more"><a class="btn line" href="{up}systems.html">{icon("server")}{t("every")}</a><a class="btn line" href="{up}">{icon("search")}{t("search")}</a></p>
</div></main>
{site.footer(up, ab)}
<script src="../o/t.js{tv}"></script>
{APP.js(ab, v)}
<script src="{ab}home.js{v("home.js")}" defer></script>
<script src="{ab}systems.js{v("systems.js")}" defer></script>
</body>
</html>
'''
        assert "\u2014" not in doc[doc.index("<main"):], x["slug"]
        (od / name).write_text(doc, encoding="utf-8")
        keep.add(name)
    for old, new in MOVED.items():
        if live and old + ".html" not in keep:
            (od / (old + ".html")).write_text(f'<!DOCTYPE html><html lang="{site.lang}"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                                              f'<link rel="canonical" href="{canon}{'' if site.lang == 'en' else 'ne/'}{new}.html"><meta http-equiv="refresh" content="0; url=../{new}.html"><title>GovTech Nepal</title></head>'
                                              f'<body><p><a href="../{new}.html">{e(s("sy_title"))}</a></p></body></html>\n', encoding="utf-8")
            keep.add(old + ".html")
    for f in od.glob("*.html"):
        if f.name not in keep:
            f.unlink()
    return len(keep)
